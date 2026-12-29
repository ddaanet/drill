"""Fence reading by column: where fenced blocks and YAML prologs are."""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Final, NamedTuple


def iter_fence_state(lines: list[str]) -> Iterator[tuple[str, bool]]:
    """Yield each line with whether it opens, closes or lies in a fenced block."""
    blocks = find_fenced_blocks(lines)
    end = 0
    for i, line in enumerate(lines):
        if i in blocks:
            end = blocks[i].end
        yield line, i < end


def find_fenced_blocks(lines: list[str]) -> dict[int, FencedBlock]:
    """Find the fenced blocks of a document, by the index of their opening line.

    YAML prologs hold no fence.
    """
    blocks: dict[int, FencedBlock] = {}
    i = 0
    while i < len(lines):
        end = i + 1
        if lines[i].strip() == "---":
            prolog, prolog_end = _try_parse_yaml_prolog(lines, i)
            end = prolog_end if prolog else end
        elif fence := read_fence(lines[i]):
            blocks[i] = find_block(lines, i, fence)
            end = blocks[i].end
        i = end
    return blocks


def find_block(lines: list[str], start_idx: int, opener: Fence) -> FencedBlock:
    """Find the block the fence at start_idx opens.

    A bare fence in the opener's column closes it, if it has the opener's
    character and at least its length. A quoted block also ends with its quote.
    An unclosed block runs to the end.
    """
    quotes = opener.column.count(">")
    end = len(lines)
    for i in range(start_idx + 1, len(lines)):
        if strip_quote(lines[i])[0] < quotes:
            end = i
            break
        fence = read_fence(lines[i])
        if (
            fence
            and not fence.info
            and fence.fits(opener)
            and fence.column == opener.column
            and not fence.prefix.strip(" \t>")
        ):
            return FencedBlock(opener, i + 1, closed=True)
    return FencedBlock(opener, end, closed=False)


def read_fence(line: str) -> Fence | None:
    """Read the fence a line holds, after any quote and list markers."""
    match = _FENCE.match(line)
    if not match:
        return None
    prefix = match["prefix"]
    return Fence(
        prefix=prefix,
        column=re.sub(r"[^>]", " ", prefix.expandtabs(4)),
        char=match["marker"][0],
        length=len(match["marker"]),
        info=match["info"].strip() or None,
    )


@dataclass
class Segment:
    """A segment of markdown document (processable or protected)."""

    processable: bool
    language: str | None
    lines: list[str]
    start_line: int


def _try_parse_yaml_prolog(
    lines: list[str], start_idx: int
) -> tuple[Segment | None, int]:
    """Try to parse YAML prolog starting at index.

    Returns:
        (segment or None, new_index)
    """
    prolog_lines = [lines[start_idx]]
    j = start_idx + 1
    has_key_value = False
    found_closing = False

    # Check if next line exists and is not blank (immediate content required)
    if not (j < len(lines) and lines[j].strip()):
        return None, start_idx

    while j < len(lines):
        current_line = lines[j]
        current_stripped = current_line.strip()

        if not current_stripped:
            # Blank line inside - not a valid prolog
            return None, start_idx

        if current_stripped == "---":
            prolog_lines.append(current_line)
            found_closing = True
            j += 1
            break

        if re.match(r"^[a-zA-Z_][\w-]*:", current_stripped):
            has_key_value = True

        prolog_lines.append(current_line)
        j += 1

    if found_closing and has_key_value:
        return (
            Segment(
                processable=False,
                language="yaml-prolog",
                lines=prolog_lines,
                start_line=start_idx,
            ),
            j,
        )
    return None, start_idx


def strip_quote(line: str) -> tuple[int, str]:
    """Split a line into its block-quote depth and the content after the markers."""
    content = _QUOTE_PREFIX.sub("", line, count=1)
    return line[: len(line) - len(content)].count(">"), content


class Fence(NamedTuple):
    """A fence line: the text before its marker, its character, length and info.

    ``column`` is the prefix as columns: its quote markers, the rest blanked.
    """

    prefix: str
    column: str
    char: str
    length: int
    info: str | None

    def fits(self, opener: Fence) -> bool:
        """Tell whether the fence has the opener's character and enough length."""
        return self.char == opener.char and self.length >= opener.length


class FencedBlock(NamedTuple):
    """A fenced block: its opener, the index after it, whether a fence closed it."""

    opener: Fence
    end: int
    closed: bool


_QUOTE_PREFIX: Final = re.compile(r"^(?:[ \t]*>)*")
# A backtick fence's info string holds no backtick (CommonMark §4.5), and a
# tilde run followed by carets is a traceback's underline
_FENCE: Final = re.compile(
    r"(?P<prefix>(?:[ \t]*>)*[ \t]*(?:(?:[-+*]|\d{1,9}[.)])[ \t]+)*)"
    r"(?P<marker>`{3,}(?=[^`]*$)|~{3,}(?![~^]))(?P<info>.*)"
)
