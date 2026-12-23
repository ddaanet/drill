"""Fence lines: reading them through containers, and where a block ends."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Final, Literal, NamedTuple


def find_block_end(lines: list[str], start_idx: int, opener: Fence) -> FencedBlock:
    """Find where the block opened at start_idx ends.

    CommonMark 0.31.2 §4.5: on a bare fence of the opener's character and at
    least its length, indented up to three columns in the opener's container;
    else where that container ends. Any other fence line is content.

    Beyond CommonMark, a block cut short by a line indented less than its list
    item, as a heredoc body often is, runs to its closer when one follows.
    """
    block = _find_commonmark_end(lines, start_idx, opener)
    if block.closed:
        return block
    closer = _find_closer_past_item(lines, block)
    return block if closer is None else FencedBlock(opener, closer + 1, closed=True)


def _find_closer_past_item(lines: list[str], block: FencedBlock) -> int | None:
    """Find the closer of a block that its list item's end cut short.

    A fence of the other character, or shorter than the opener, is content. The
    closer is the next other fence, if it is bare and sits in the opener's column,
    unless it opens a block of its own in a list item begun since. Deep fences in
    other columns are passed over, and so are list markers: code holds both. The
    search ends with any block quote around the opener.
    """
    opener = block.opener
    quotes = len(opener.containers)
    while quotes and opener.containers[quotes - 1].width is not None:
        quotes -= 1
    column = re.sub(r"[^ >]", " ", _expand_tabs(opener.prefix))
    containers = opener.containers
    for i in range(block.end, len(lines)):
        containers, fence = read_line(lines[i], containers)
        if left_containers(containers, opener.containers[:quotes]):
            return None
        # Not Fence.may_close: the closer's column and container are not the
        # opener's own here, and a closer with an info string makes it open one
        if not fence or not fence.fits(opener):
            continue
        if _expand_tabs(fence.prefix) == column:
            in_new_item = not set(containers) <= set(opener.containers)
            opens = fence.info or (in_new_item and _opens_block(lines, i, fence))
            return None if opens else i
        if not fence.deep:
            return None
    return None


def _opens_block(lines: list[str], i: int, fence: Fence) -> bool:
    """Tell whether the bare fence at i opens a block rather than closes one.

    It opens one if a fence closes it in its container, and no fence of its
    character with an info string lies between: that one opens the block closed.
    """
    for k in range(i + 1, len(lines)):
        step = _read_block_line(lines[k], fence)
        if step != "content":
            return step == "closer"
        _, inner = read_line(lines[k], fence.containers)
        if inner and inner.info and inner.char == fence.char:
            return False
    return False


def _find_commonmark_end(
    lines: list[str], start_idx: int, opener: Fence
) -> FencedBlock:
    """Find the closer in the opener's container, else that container's end."""
    for i in range(start_idx + 1, len(lines)):
        step = _read_block_line(lines[i], opener)
        if step == "closer":
            return FencedBlock(opener, i + 1, closed=True)
        if step == "ended":
            return FencedBlock(opener, i, closed=False)
    return FencedBlock(opener, len(lines), closed=False)


def _read_block_line(line: str, opener: Fence) -> Literal["content", "closer", "ended"]:
    """Tell what a line after the opener is: its closer, its content, or past it.

    Not ``Fence.may_close``: the line is read as text against the containers the
    opener's own continue, not as a fence that may open containers of its own.
    """
    text = _expand(line)
    matched, column = _match_containers(text, opener.containers)
    if matched < len(opener.containers):
        return "ended"
    marker = text[column:].lstrip(" ")
    if (
        len(text) - column - len(marker) <= _MAX_INDENT
        and _fits(opener, marker[:1], len(marker))
        and not marker.strip(opener.char)
    ):
        return "closer"
    return "content"


def read_line(
    line: str, containers: tuple[Container, ...], *, strict: bool = True
) -> tuple[tuple[Container, ...], Fence | None]:
    """Read a line that is not inside a fenced block.

    Args:
        line: The line, a whole one, its container prefixes included
        containers: The block quotes and list items open before it, outermost first
        strict: Whether a backtick in a backtick fence's info string bars the fence

    Returns:
        (containers open after the line, the fence it holds, if any)

    Containers follow CommonMark 0.31.2 §5.1 and §5.2, less what needs paragraph
    state: a lazy continuation line ends its containers, and any list marker
    opens an item, even one that may not interrupt a paragraph.
    """
    text = _expand(line)
    matched, column = _match_containers(text, containers)
    opened = list(containers[:matched])
    while True:
        start = _skip_spaces(text, column)
        if start - column > _MAX_INDENT:
            break
        if text.startswith(">", start):
            opened.append(Container(None))
            column = start + 1 + text.startswith(" ", start + 1)
            continue
        item = _LIST_MARKER.match(text, start)
        if not item or _THEMATIC_BREAK.match(text, start):
            break
        # Content past four spaces is indented code, one space into the item
        content = _skip_spaces(text, item.end())
        if content == len(text) or content - item.end() > _MAX_INDENT + 1:
            content = item.end() + 1
        opened.append(Container(content - column))
        column = content

    deep = start - column > _MAX_INDENT
    if deep:
        # Indented code may show a quoted fence: read it behind its `>` markers
        while text.startswith(">", start):
            start = _skip_spaces(text, start + 1)
    fence = _FENCE.match(text, start)
    if not fence:
        return tuple(opened), None
    marker, info = fence.groups()
    # CommonMark §4.5 bars a backtick from a backtick fence's info string. A deep
    # fence line is code, left as written
    if strict and marker[0] == "`" and "`" in info and not deep:
        return tuple(opened), None
    return tuple(opened), Fence(
        containers=tuple(opened),
        prefix=line[: line.index(marker)],
        char=marker[0],
        length=len(marker),
        info=info.strip() or None,
        deep=deep,
    )


def left_containers(
    containers: tuple[Container, ...], outer: tuple[Container, ...]
) -> bool:
    """Tell whether a container of outer has ended: containers lack it as a start."""
    return containers[: len(outer)] != outer


def _match_containers(text: str, containers: tuple[Container, ...]) -> tuple[int, int]:
    """Match a line against open containers, outermost first.

    Returns:
        (number of containers the line continues, column their content starts at)
    """
    column = 0
    for matched, container in enumerate(containers):
        start = _skip_spaces(text, column)
        if container.width is None:
            if start - column > _MAX_INDENT or not text.startswith(">", start):
                return matched, column
            column = start + 1 + text.startswith(" ", start + 1)
        elif start == len(text):
            column = start
        elif start - column >= container.width:
            column += container.width
        else:
            return matched, column
    return len(containers), column


def _expand(line: str) -> str:
    """Expand a line's tabs so that an index is a column; drop trailing space."""
    return _expand_tabs(line).rstrip()


def _expand_tabs(text: str) -> str:
    """Expand text's tabs to four-column stops, so that an index is a column."""
    return text.expandtabs(4)


def _skip_spaces(text: str, column: int) -> int:
    """Return the column of the first non-space at or after column."""
    while text.startswith(" ", column):
        column += 1
    return column


def strip_quote(line: str) -> tuple[int, str]:
    """Split a line into its block-quote depth and the content after the markers."""
    content = _QUOTE_PREFIX.sub("", line, count=1)
    return line[: len(line) - len(content)].count(">"), content


_QUOTE_PREFIX: Final = re.compile(r"^(?:[ \t]*>)*")
_FENCE: Final = re.compile(r"(`{3,}|~{3,})(.*)")
_LIST_MARKER: Final = re.compile(r"(?:[-+*]|\d{1,9}[.)])(?= |$)")
_THEMATIC_BREAK: Final = re.compile(r"([-*_])(?: *\1){2,} *$")
# Columns a block may be indented by in its container; more is indented code
_MAX_INDENT: Final = 3


@dataclass(frozen=True, eq=False)
class Container:
    """An open block quote or list item, distinct from any other like it.

    ``width`` is the columns a list item's content is indented by in the
    item's own container, None for a block quote.
    """

    width: int | None


class Fence(NamedTuple):
    """A fence line: the containers it sits in, marker character and length, info.

    ``prefix`` is the text before the marker. ``deep`` tells a fence indented
    past the three columns CommonMark allows.
    """

    containers: tuple[Container, ...]
    prefix: str
    char: str
    length: int
    info: str | None
    deep: bool

    def fits(self, opener: Fence) -> bool:
        """Tell whether the fence has the opener's character and enough length."""
        return _fits(opener, self.char, self.length)

    def may_close(self, opener: Fence) -> bool:
        """Tell whether the fence, if bare, could close the opener's block.

        It must sit in the opener's own containers, indented up to three columns.
        """
        in_opener_containers = self.containers == opener.containers
        return in_opener_containers and not self.deep and self.fits(opener)


class FencedBlock(NamedTuple):
    """A fenced block: its opener, the index after it, whether a fence closed it."""

    opener: Fence
    end: int
    closed: bool


def _fits(opener: Fence, char: str, length: int) -> bool:
    """Tell whether a fence run of this character and length could close opener."""
    return char == opener.char and length >= opener.length
