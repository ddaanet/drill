"""Fence reading: where fenced blocks open and close, through containers."""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass
from heapq import heappop, heappush

from drill_markdown.fence_lines import (
    Container,
    Fence,
    FencedBlock,
    _opens_block,
    find_block_end,
    left_containers,
    read_line,
)


def iter_fence_state(lines: list[str]) -> Iterator[tuple[str, bool]]:
    """Yield each line with whether a fix must leave it as it is.

    That is a line that opens, closes or lies inside a fenced block, and a deep
    fence line that pairs with nothing and follows no paragraph text:
    indented code, as CommonMark reads it. After a text line, a deep fence line
    goes on with its paragraph, and stays a marker in prose to escape.
    """
    blocks = find_fenced_blocks(lines)
    containers: tuple[Container, ...] = ()
    end = 0
    paragraph = False
    for i, line in enumerate(lines):
        if i in blocks:
            end = blocks[i].end
            containers, _ = read_line(line, containers)
        if i < end:
            paragraph = False
            yield line, True
            continue
        containers, fence = read_line(line, containers)
        code = bool(fence and fence.deep) and not paragraph
        paragraph = bool(line.strip()) and not code
        yield line, code


def find_fenced_blocks(
    lines: list[str], containers: tuple[Container, ...] = ()
) -> dict[int, FencedBlock]:
    """Find the fenced blocks of a document, by the index of their opening line.

    A fence indented up to three columns in its container opens a block, as
    CommonMark says. One indented deeper is indented code, or text, unless it
    pairs with a closer (see ``_pair_deep_fences``). YAML prologs hold no fence.
    """
    blocks: dict[int, FencedBlock] = {}
    deep: list[tuple[int, Fence]] = []
    i = 0
    while i < len(lines):
        containers, fence = read_opener(lines, i, containers)
        end = i + 1
        if lines[i].strip() == "---":
            prolog, prolog_end = _try_parse_yaml_prolog(lines, i)
            end = prolog_end if prolog else end
        elif fence and fence.deep:
            deep.append((i, fence))
        elif fence:
            if not _flush_deep_fences(blocks, lines, deep, (i, fence)):
                blocks[i] = find_block_end(lines, i, fence)
                end = blocks[i].end
            deep.clear()
        i = end
    _flush_deep_fences(blocks, lines, deep)
    return blocks


def _flush_deep_fences(
    blocks: dict[int, FencedBlock],
    lines: list[str],
    deep: list[tuple[int, Fence]],
    next_fence: tuple[int, Fence] | None = None,
) -> bool:
    """Add the blocks the deep fences make, when a fence or the end follows them.

    A list marker in a deep block's content seems to open an item around the
    block's closer. The next fence is that closer if it closes the last deep
    fence, unless it opens a block of its own.

    Returns:
        Whether the next fence closed a deep block, so that it opens none
    """
    if deep and next_fence:
        i, fence = next_fence
        outer = deep[-1][1].containers
        if not left_containers(fence.containers, outer):
            closed = _pair_deep_fences(
                lines, [*deep, (i, fence._replace(containers=outer))]
            )
            closed_here = any(block.end == i + 1 for block in closed.values())
            if closed_here and not _opens_block(lines, i, fence):
                blocks.update(closed)
                return True
    blocks.update(_pair_deep_fences(lines, deep))
    return False


def _pair_deep_fences(
    lines: list[str], deep: list[tuple[int, Fence]]
) -> dict[int, FencedBlock]:
    """Pair the deep fences found between two blocks into blocks of their own.

    A deep fence opens a block when a bare one closes it later, behind the very
    same line prefix. So a fence pair indented by a tab stays protected, and an
    unpaired `~~~~~~^^^` traceback line stays text. A bare fence closes the
    pending openers no longer than it that ``_containers_closed_by`` names. It
    stays pending in turn, in its own container, and the outermost of the
    blocks that overlap wins.
    """
    closers: dict[int, int] = {}
    # Openers still to close, shortest first, by what their closer must share
    pending: dict[tuple[Container | None, str, str], list[tuple[int, int]]] = {}
    # Openers that follow a blank line, latest last
    code: list[tuple[int, Fence]] = []
    for i, fence in deep:
        if fence.info is None:
            code = [(k, opener) for k, opener in code if k not in closers]
            for containers in _containers_closed_by(fence, code):
                key = _pairing_key(fence._replace(containers=containers))
                openers = pending.get(key, [])
                while openers and openers[0][0] <= fence.length:
                    closers[heappop(openers)[1]] = i
        heappush(pending.setdefault(_pairing_key(fence), []), (fence.length, i))
        if i > 0 and not lines[i - 1].strip():
            code.append((i, fence))

    blocks: dict[int, FencedBlock] = {}
    end = 0
    for i, fence in deep:
        if i >= end and i in closers:
            end = closers[i] + 1
            blocks[i] = FencedBlock(fence, end, closed=True)
    return blocks


def _containers_closed_by(
    bare: Fence, code: list[tuple[int, Fence]]
) -> list[tuple[Container, ...]]:
    """Tell in which containers a bare deep fence closes the openers it fits.

    In its own, and in a list item it lies outside of when the latest pending
    opener behind its prefix that follows a blank line sits there and it fits
    that opener. After a blank line, a deep fence is a line of indented code,
    not text going on from a paragraph. Its content may be indented less than
    it, as a heredoc body often is, and end its item: then the bare fence
    outside the item may close it.
    """
    latest = next(
        (
            opener
            for _, opener in reversed(code)
            if (opener.prefix, opener.char) == (bare.prefix, bare.char)
        ),
        None,
    )
    if (
        latest
        and bare.fits(latest)
        and len(bare.containers) < len(latest.containers)
        and not left_containers(latest.containers, bare.containers)
    ):
        return [bare.containers, latest.containers]
    return [bare.containers]


def _pairing_key(fence: Fence) -> tuple[Container | None, str, str]:
    """Return what a closer must share with the fence: container, prefix, char."""
    container = fence.containers[-1] if fence.containers else None
    return container, fence.prefix, fence.char


def read_opener(
    lines: list[str], i: int, containers: tuple[Container, ...]
) -> tuple[tuple[Container, ...], Fence | None]:
    """Read the line at i, not inside a fenced block, as ``read_line`` does.

    Beyond CommonMark §4.5, a backtick fence line whose info string holds a
    backtick opens a block when a closer follows: an agent writing one means a
    fence. An unpaired one stays text, and so does one whose info string holds a
    run as long as its marker: that run closes a code span the marker opens.
    """
    opened, fence = read_line(lines[i], containers)
    if fence:
        return opened, fence
    _, ticked = read_line(lines[i], containers, strict=False)
    if (
        not ticked
        or ticked.deep
        or re.search(rf"(?<!`)`{{{ticked.length}}}(?!`)", ticked.info or "")
        or not find_block_end(lines, i, ticked).closed
    ):
        return opened, None
    return opened, ticked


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
