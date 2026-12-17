"""List-related markdown fixes.

Handles metadata blocks, numbered list spacing, warning lines, nested lists and
backtick spaces.
"""

from __future__ import annotations

import re
from dataclasses import replace
from typing import TYPE_CHECKING, Final

from drill_markdown.fences import Segment, iter_fence_state
from drill_markdown.inline_fixes import (
    find_inline_code_spans,
    map_outside_wrapped,
)
from drill_markdown.parsing import flatten_segments

if TYPE_CHECKING:
    from collections.abc import Callable

# Characters that indicate tree diagrams
_TREE_CHARS: Final = ["├", "└", "│"]


def _should_skip_prefix_extraction(stripped: str) -> bool:
    """Check if line should be skipped during prefix extraction."""
    if not stripped:
        return True
    if re.match(r"^[-*]|^\d+\.", stripped):
        return True
    if stripped.startswith("|") and stripped.count("|") >= 2:
        return True
    if stripped.startswith(">"):
        return True
    return any(sym in stripped[:3] for sym in _TREE_CHARS)


def _extract_prefix(line: str) -> str | None:
    """Extract non-markup prefix from line.

    Returns None if line is empty, is already a list item, or has no clear
    prefix. Returns prefix string (e.g., "✅", "[TODO]", "NOTE:") if found.

    ONLY matches:
    - Emoji (see _EMOJI_BLOCKS) followed by text; other
      symbols and punctuation are prose or markdown or shell syntax (`—`, `→`,
      `#`, `+`, `$`, `©`, `──`)
    - Bracketed text [like this]
    - Uppercase words ending with colon (NOTE:, WARNING:, TODO:)
    """
    stripped = line.strip()

    if _should_skip_prefix_extraction(stripped):
        return None

    # Try each pattern in order
    symbol_prefix = _symbol_prefix(stripped)
    if symbol_prefix:
        return symbol_prefix

    bracket_match = re.match(r"^(\[[^\]]+\])(\s|$)", stripped)
    if bracket_match:
        return bracket_match.group(1)

    colon_match = re.match(r"^([A-Z][A-Z0-9_]*:)\s", stripped)
    if colon_match:
        return colon_match.group(1)

    return None


def _symbol_prefix(stripped: str) -> str | None:
    """Return the leading emoji run when text follows it.

    The first character must be an emoji; ZWJ, variation selectors, skin-tone
    modifiers and further emoji (flag pairs) may follow inside the run. One
    colon may follow the run directly. Whitespace and further text must come
    next: a line holding only the run has no prefix.
    """
    if not _is_emoji_char(stripped[0]):
        return None
    end = 1
    while end < len(stripped) and (
        _is_emoji_char(stripped[end]) or stripped[end] in _JOINERS
    ):
        end += 1
    rest = stripped[end:].removeprefix(":")
    if not rest[:1].isspace():
        return None
    return stripped[:end]


def _is_emoji_char(char: str) -> bool:
    """Check if char is in a block holding emoji, and not a plain symbol."""
    return any(low <= char <= high for low, high in _EMOJI_BLOCKS)


# Emoji from Misc Technical and Misc Symbols and Arrows picked one by one: the
# whole blocks hold plain symbols (⌘ ⏎ ⏺ ⎿ ←) that are not emoji. Taken from the
# Unicode emoji data (emoji-data.txt, Emoji_Presentation=Yes or an emoji with
# text-default presentation in common use): ⌚⌛, ⏩-⏳ (⏩ ⏪ ⏫ ⏬ ⏭ ⏮ ⏯ ⏰ ⏱ ⏲
# ⏳), ⏸ ⏹, ⬅ ⬆ ⬇, ⬛ ⬜, ⭐, ⭕. ⏺ (U+23FA, Emoji_Presentation=No) is the
# Claude Code transcript glyph and stays out. Then Misc Symbols and Dingbats
# (✅ ❌ ⚠) whole, and the supplementary blocks from Mahjong and the regional
# indicators (flags) through Enclosed Ideographic (🆕 🆗) and on to U+1FAFF
_EMOJI_BLOCKS: Final = [
    ("\u231a", "\u231b"),
    ("\u23e9", "\u23f3"),
    ("\u23f8", "\u23f9"),
    ("\u2600", "\u27bf"),
    ("\u2b05", "\u2b07"),
    ("\u2b1b", "\u2b1c"),
    ("\u2b50", "\u2b50"),
    ("\u2b55", "\u2b55"),
    ("\U0001f000", "\U0001faff"),
]

# ZWJ and the emoji and text variation selectors; skin-tone modifiers
# (U+1F3FB-1F3FF) already fall in the emoji range
_JOINERS: Final = "\u200d\ufe0f\ufe0e"


def _is_bracket_prefix(prefix: str) -> bool:
    """Check if prefix is bracketed text."""
    return prefix.startswith("[")


def _is_colon_prefix(prefix: str) -> bool:
    """Check if prefix ends with colon."""
    return prefix.endswith(":")


def _is_similar_prefix(p1: str | None, p2: str | None) -> bool:
    """Check if two prefixes are similar (emoji, bracket, colon types)."""
    if p1 is None or p2 is None:
        return False
    if p1 == p2:
        return True
    return (
        (_is_emoji_char(p1[0]) and _is_emoji_char(p2[0]))
        or (_is_bracket_prefix(p1) and _is_bracket_prefix(p2))
        or (_is_colon_prefix(p1) and _is_colon_prefix(p2))
    )


def _collect_metadata_block(
    lines: list[str], start_idx: int, pattern: str, fenced: frozenset[int]
) -> tuple[list[str], int, bool]:
    """Collect consecutive metadata lines and check for trailing blank.

    A line whose index is in fenced ends the block: fenced lines are never
    read as labels.

    Returns:
        (metadata_lines, next_idx, has_blank_line_after)
    """
    metadata_lines = [lines[start_idx]]
    j = start_idx + 1
    found_blank = False
    while j < len(lines):
        next_line = lines[j]
        if j in fenced:
            break
        if re.match(pattern, next_line.strip()):
            metadata_lines.append(next_line)
            j += 1
        elif next_line.strip() == "":
            found_blank = True
            j += 1
            break
        else:
            break
    return metadata_lines, j, found_blank


def _indent_following_list(
    lines: list[str], start_idx: int, indent: str, fenced: frozenset[int]
) -> None:
    """Move the list at start_idx under a metadata block indented by indent.

    The list moves as one unit, in place: later items, and any line indented
    more than the first item, keep their indentation relative to it. A first
    item indented less than the block lies outside its container and stays.
    The unit ends at a line indented less than the first item, and at an item
    of the other kind (bullet or ordered) straight after a blank line: that
    one opens a separate list. A fenced block that opens inside the unit moves
    through its closing line, lines left of the first item's column included.
    """
    if start_idx >= len(lines):
        return
    first = _indent_of(lines[start_idx])
    if len(first) < len(indent) or not _is_list_item(lines[start_idx][len(first) :]):
        return
    bullet = _is_bullet(lines[start_idx][len(first) :])
    delta = len(indent) + 2 - len(first)
    in_fence = False
    after_blank = False
    for j in range(start_idx, len(lines)):
        line = lines[j]
        in_fence = in_fence and j in fenced
        if not line.strip():
            after_blank = True
            continue
        if in_fence:
            lines[j] = _shift(line, first, indent, delta)
            continue
        rest = line.removeprefix(first)
        outside = not line.startswith(first)
        if outside or not (rest[0].isspace() or _is_list_item(rest)):
            break
        if _is_list_item(rest) and after_blank and _is_bullet(rest) != bullet:
            break
        after_blank = False
        in_fence = j in fenced
        lines[j] = f"{indent}  {rest}"


def _shift(line: str, first: str, indent: str, delta: int) -> str:
    """Shift a line of a fenced block by the move of the list around it."""
    if line.startswith(first):
        return f"{indent}  {line.removeprefix(first)}"
    if delta >= 0:
        return " " * delta + line
    return line.removeprefix(" " * -delta)


def _is_bullet(text: str) -> bool:
    """Tell whether a list item's marker is a bullet rather than a number."""
    return text[0] in "-*"


def _is_list_item(text: str) -> bool:
    """Tell whether text starts with a list marker."""
    return bool(re.match(r"[-*] |\d+\. ", text))


def fix_metadata_blocks(lines: list[str], fenced: frozenset[int]) -> list[str]:
    """Convert **Label:** lines to list items, indent following lists.

    The labels of a block all take the first one's indent. Also indents the
    list that follows the block, fenced lines (the indexes in fenced) included:
    a fenced block under a moved item moves with it, whole, or stays when the
    list ends before it. Fenced lines are never read as labels.
    """
    lines = list(lines)
    result = []
    i = 0
    pattern = r"^\*\*[A-Za-z][^*]+:\*\*|^\*\*[A-Za-z][^*]+\*\*:"

    while i < len(lines):
        line = lines[i]
        if i not in fenced and re.match(pattern, line.strip()):
            metadata_lines, j, found_blank = _collect_metadata_block(
                lines, i, pattern, fenced
            )
            if len(metadata_lines) >= 2:
                indent = _marker_indent(lines, i, fenced)
                for meta_line in metadata_lines:
                    stripped = meta_line.strip()
                    if stripped:
                        result.append(f"{indent}- {stripped}\n")
                if found_blank:
                    result.append("\n")
                # The moved lines are read next: they may hold further blocks
                _indent_following_list(lines, j, indent, fenced)
                i = j
                continue
        result.append(line)
        i += 1
    return result


def fix_metadata_segments(segments: list[Segment]) -> list[Segment]:
    """Apply fix_metadata_blocks across the segments, as one document.

    A list moved after a metadata block runs on through protected segments, so
    the fenced blocks of its items move with them.
    """
    return _across_segments(segments, fix_metadata_blocks)


def fix_warning_segments(segments: list[Segment]) -> list[Segment]:
    """Apply fix_warning_lines across the segments, as one document.

    A run's look-back for its list item reads past protected segments.
    """
    return _across_segments(segments, fix_warning_lines)


def _across_segments(
    segments: list[Segment],
    fix: Callable[[list[str], frozenset[int]], list[str]],
) -> list[Segment]:
    """Apply fix to the lines of all segments, the protected ones fenced.

    The fix keeps the line count: it converts and indents lines, and never
    adds or removes one, so each segment takes back its own span.
    """
    lines = flatten_segments(segments)
    fenced: set[int] = set()
    start = 0
    for segment in segments:
        if not segment.processable:
            fenced.update(range(start, start + len(segment.lines)))
        start += len(segment.lines)
    fixed = fix(lines, frozenset(fenced))
    result = []
    start = 0
    for segment in segments:
        end = start + len(segment.lines)
        result.append(replace(segment, lines=fixed[start:end]))
        start = end
    return result


def _marker_indent(lines: list[str], idx: int, fenced: frozenset[int]) -> str:
    """Return the indent a list made of the run at idx may take.

    Four spaces or more outside a list item make indented code, which reads no
    marker: the list then sits at column 0. The look-back climbs to each
    nearest earlier line indented less than the last, through continuation
    lines, to the item whose marker ends left of the run, or to column 0. Of
    the fenced lines (the indexes in fenced) it reads only the fences. An item
    a line after a blank line ended, by starting left of its content, is
    climbed past. A run under four columns past the item's content column
    keeps its indent. Short of it, or four or more past it, the run continues
    a paragraph straight after one, and moves to the content column; after a
    blank or a fence it is code, and the list sits at column 0.
    """
    indent = _indent_of(lines[idx])
    if len(indent) < 4:
        return indent
    level = len(indent)
    in_paragraph = bool(lines[idx - 1].strip()) and idx - 1 not in fenced
    ended_left_of = len(lines[idx]) if in_paragraph else level
    for j in range(idx - 1, -1, -1):
        line = lines[j]
        text = line.lstrip()
        if not text or (j in fenced and not text.startswith(("```", "~~~"))):
            continue
        width = len(line) - len(text)
        if width < level and _is_list_item(text):
            marker = text.index(" ")
            rest = text[marker:]
            gap = len(rest) - len(rest.lstrip(" "))
            content = width + marker + (gap if gap <= 4 and rest.strip() else 1)
            past = width + marker < len(indent) + in_paragraph
            if past and content <= ended_left_of:
                if 0 <= len(indent) - content < 4:
                    return indent
                return " " * content if in_paragraph else ""
        if j > 0 and not lines[j - 1].strip():
            ended_left_of = min(ended_left_of, width)
        if width >= level:
            continue
        if width == 0:
            return ""
        level = width
    return ""


def _indent_of(line: str) -> str:
    """Return the whitespace a line starts with."""
    return line[: len(line) - len(line.lstrip())]


def fix_numbered_list_spacing(lines: list[str]) -> list[str]:
    """Ensure numbered lists have proper blank line spacing.

    Rules:
    1. Add blank line before a numbered list when it follows non-list content
    2. Add blank line after **Label:** when followed by a numbered list
    3. Do NOT add blank lines within a numbered list (between items or continuations)
    """
    result: list[str] = []
    numbered_list_pattern = r"^[0-9]+\. \S"
    bullet_list_pattern = r"^[*+-] \S"
    label_pattern = r"^\*\*[^*]+:\*\*\s*$"

    in_numbered_list = False

    for i, line in enumerate(lines):
        stripped = line.strip()
        is_numbered_item = bool(
            re.match(numbered_list_pattern, stripped)
        ) and not line.startswith("   ")
        is_blank = stripped == ""
        is_continuation = in_numbered_list and line.startswith("   ") and not is_blank

        # Update list context BEFORE processing
        if is_blank:
            in_numbered_list = False
        elif is_numbered_item:
            # Check if we should add blank before this list item
            if not in_numbered_list and len(result) > 0:
                prev = result[-1].strip()
                # Add blank only if prev is not blank, not a list item, not **Label:**
                if (
                    prev != ""
                    and not re.match(numbered_list_pattern, prev)
                    and not re.match(bullet_list_pattern, prev)
                    and not re.match(label_pattern, prev)
                ):
                    result.append("\n")
            in_numbered_list = True
        elif not is_continuation:
            # Non-blank, non-numbered, non-continuation exits list context
            in_numbered_list = False

        result.append(line)

        # Add blank line after **Label:** ONLY if next line is a numbered list
        if re.match(label_pattern, stripped) and i + 1 < len(lines):
            next_line = lines[i + 1]
            next_stripped = next_line.strip()
            if re.match(
                numbered_list_pattern, next_stripped
            ) and not next_line.startswith("   "):
                result.append("\n")

    return result


def fix_warning_lines(
    lines: list[str], fenced: frozenset[int] = frozenset()
) -> list[str]:
    """Convert to list items lines with consistent non-markup prefixes.

    Claude often generates consecutive lines with emoji or symbol prefixes
    that should be formatted as lists. This detects patterns like:
    - ✅ Task completed
    - ❌ Task failed
    - ⚠️ Warning message
    - [TODO] Action item

    Only converts groups of 2+ lines with similar prefix patterns.
    Skips lines already formatted as lists (-, *, numbered), and fenced lines
    (the indexes in fenced).
    """
    result: list[str] = []
    i = 0

    while i < len(lines):
        line = lines[i]
        prefix = None if i in fenced else _extract_prefix(line)

        if prefix:
            prefixed_lines = [line]
            j = i + 1
            while j < len(lines) and j not in fenced:
                next_prefix = _extract_prefix(lines[j])
                if _is_similar_prefix(prefix, next_prefix):
                    prefixed_lines.append(lines[j])
                    j += 1
                else:
                    break

            if len(prefixed_lines) >= 2:
                indent = _marker_indent(lines, i, fenced)
                result.extend(
                    f"{indent}- {pline.strip()}\n" for pline in prefixed_lines
                )
                i = j
                continue

        result.append(line)
        i += 1

    return result


def fix_nested_lists(lines: list[str]) -> list[str]:
    """Convert lettered sub-items (a., b., c.) to numbered lists."""
    result = []
    for line in lines:
        stripped = line.strip()
        match = re.match(r"^([a-z])\.\s+(.+)$", stripped)
        if match:
            letter = match.group(1)
            content = match.group(2)
            num = ord(letter) - ord("a") + 1  # a=1, b=2, etc.
            indent = _indent_of(line)
            result.append(f"{indent}{num}. {content}\n")
        else:
            result.append(line)
    return result


def fix_backtick_spaces(lines: list[str]) -> list[str]:
    """Quote content in backticks when it has leading/trailing spaces.

    Makes whitespace explicit in inline code, preventing ambiguity when
    documenting strings with intentional leading/trailing spaces.

    Examples:
        `` `blah ` `` → `` `"blah "` `` (trailing space now visible)
        `` ` blah` `` → `` `" blah"` `` (leading space now visible)
        `` `code` `` → `` `code` `` (unchanged if no spaces)

    Skips a line with a backtick run next to a space, or with a spaced edge
    that touches outside text: its spans may be mispaired.
    """
    quoted = map_outside_wrapped(list(iter_fence_state(lines)), _quote_spans)
    # Agents write \` inside a code span, which closes it early, so the prose after
    # it pairs up as spans. A run next to a space is the sign of such a line.
    return [
        line if "`` " in line or " ``" in line else new
        for line, new in zip(lines, quoted)
    ]


def _quote_spans(text: str) -> str:
    """Quote the content of each single-backtick span in text."""
    spans = find_inline_code_spans(text)
    if any(_is_mispaired(text, start, end) for start, end in spans):
        return text
    parts = []
    pos = 0
    for start, end in spans:
        parts.append(text[pos:start])
        parts.append(_quote_span(text[start:end]))
        pos = end
    parts.append(text[pos:])
    return "".join(parts)


def _quote_span(span: str) -> str:
    """Quote a single-backtick span's content when it has an edge space."""
    content = span[1:-1]
    if (
        not span.startswith("``")
        and content
        and (content[0] == " " or content[-1] == " ")
    ):
        return f'`"{content}"`'
    return span


def _is_mispaired(text: str, start: int, end: int) -> bool:
    """Tell whether a span has outside text against its spaced edge.

    A tick with a space inside and text outside reads as the other delimiter:
    in `a `b` c`, the ticks around "a " are not a pair. Brackets, quotes,
    emphasis markers and sentence punctuation may touch a span.
    """
    span = text[start:end]
    before = text[:start].rstrip("([{\"'*_")
    after = text[end:].lstrip(",.;:!?)]}\"'*_")
    return (span[1] == " " and before[-1:].strip() != "") or (
        span[-2] == " " and after[:1].strip() != ""
    )
