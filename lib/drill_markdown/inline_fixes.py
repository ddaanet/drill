"""Inline markdown fixes for backticks and references.

Handles escaping runs of three or more backticks in inline text and wrapping
dunder references in backticks.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterator
from typing import Final

from drill_markdown.fence_lines import strip_quote
from drill_markdown.fences import iter_fence_state


def fix_dunder_references(line: str) -> str:
    """Wrap __name__.py in backticks within headings."""
    if line.startswith("#"):
        # Negative lookbehind/lookahead to avoid double-wrapping
        line = re.sub(r"(?<!`)(__[A-Za-z0-9_]+__(\.py)?)(?!`)", r"`\1`", line)
    return line


def find_inline_code_spans(line: str) -> list[tuple[int, int]]:
    """Find all inline code spans according to CommonMark specification.

    Returns list of (start, end) tuples marking protected regions.

    DESIGN DECISION (2026-01-06):
    A span delimited by runs of one or two backticks is protected. Runs of
    three or more delimit a span only when _is_long_run_span says so;
    otherwise the opening run is IGNORED, so it stays escapable.

    Rationale:
    - Single/double backtick spans like `code` and ``code`` are legitimate
      inline code that should be preserved
    - Runs of three or more like ```python or ```` are fence markers that
      should be escaped by escape_inline_backticks() to prevent them from
      being interpreted as block delimiters
    - A long-run span with tight content, or padded to show a backtick, is
      valid inline code and passes through unchanged

    CommonMark inline code span rules:
    - A backtick string is a run of one or more backtick characters
    - An opening delimiter is a backtick string not followed by another backtick
    - A closing delimiter is a backtick string not preceded by another backtick
    - A code span begins with opening delimiter and ends with closing delimiter
      of equal length
    - Backtick strings are atomic and cannot be split
    """
    spans = []
    i = 0

    while i < len(line):
        # A backslash-escaped backtick is literal, not a delimiter
        if line[i] == "\\":
            i += 2
            continue
        if line[i] != "`":
            i += 1
            continue

        # Count the opening backtick string
        start_pos = i
        while i < len(line) and line[i] == "`":
            i += 1
        delimiter_len = i - start_pos

        # Search for closing backtick string of EXACT same length
        close_end = _find_closing_delimiter(line, i, delimiter_len)
        if close_end is not None and (
            delimiter_len < 3 or _is_long_run_span(line, i, close_end, delimiter_len)
        ):
            spans.append((start_pos, close_end))
            i = close_end
        # Otherwise the opening backticks are literal text, and i is already
        # past them (CommonMark: backtick strings are atomic)

    return spans


def _is_long_run_span(
    line: str, content_start: int, close_end: int, length: int
) -> bool:
    """Tell a span delimited by 3+ backtick runs from two fence markers in prose.

    No alphanumeric follows the closing run, and the content either has no
    whitespace at its edges, backticks inside allowed, or is padded with a
    space inside each run to show a backtick. In runs of 3 the backtick is
    next to one of those spaces, as in ``` `` ```; in longer runs it is
    anywhere, as in ```` a ``` b ````. A line break counts as a space, as in
    CommonMark; the indent and quote markers of the next line are not content.
    ```inline``` is a span; ```python and ```javascript, or ```` to open and
    ````, are two markers.
    """
    content = re.sub(r"\n[ \t>]*", " ", line[content_start : close_end - length])
    if line[close_end : close_end + 1].isalnum():
        return False
    if content == content.strip():
        return True
    if not (content.startswith(" ") and content.endswith(" ")):
        return False
    if length == 3:
        return content.startswith(" `") or content.endswith("` ")
    return "`" in content


def _find_closing_delimiter(line: str, pos: int, length: int) -> int | None:
    """Return the end of the first backtick run of exactly length from pos."""
    while pos < len(line):
        if line[pos] != "`":
            pos += 1
            continue
        run_start = pos
        while pos < len(line) and line[pos] == "`":
            pos += 1
        if pos - run_start == length:
            return pos
    return None


def escape_inline_backticks(lines: list[str]) -> list[str]:
    """Escape runs of 3+ backticks when they appear inline in text.

    Wraps ```language and ``` with double backticks (`` ``` ``) to prevent
    them from being interpreted as code fence markers by markdown parsers.

    - Skips fence lines (backtick or tilde, also inside block quotes)
    - Skips content inside code blocks
    - Protects content inside inline code spans (`` `...` `` and ``` ``...`` ```),
      including spans wrapped across lines
    - Idempotent: won't re-escape already escaped backticks
    """
    fence_state = list(iter_fence_state(lines))
    escaped = [
        line
        for paragraph in _paragraphs(fence_state)
        for line in re.findall(
            r"[^\n]*\n|[^\n]+", _escape_outside_spans("".join(paragraph))
        )
    ]
    return [
        line if fenced else new for (line, fenced), new in zip(fence_state, escaped)
    ]


def map_outside_wrapped(
    fence_state: list[tuple[str, bool]], fn: Callable[[str], str]
) -> list[str]:
    """Apply fn to each line's text outside spans wrapped across lines.

    fence_state is ``iter_fence_state`` of the lines. fn must return "" for "".
    """
    return [
        "".join(text if wrapped else fn(text) for text, wrapped in pieces)
        for pieces in split_wrapped_spans(fence_state)
    ]


def _escape_outside_spans(text: str) -> str:
    """Escape runs of 3+ backticks in text, leaving its inline code spans intact.

    A run is left as written when its wrapper would not read back as a span: it
    touches another run, or pairs with a `` run already there. Wrapping starts
    over after each success, so a second pass finds nothing more to wrap.
    """
    while True:
        spans = find_inline_code_spans(text)
        for runs in _marker_groups(text, spans):
            wrapped = _wrap_runs(text, spans, runs)
            if wrapped is not None:
                text = wrapped
                break
        else:
            return text


def _marker_groups(
    text: str, spans: list[tuple[int, int]]
) -> list[list[tuple[int, int]]]:
    r"""Group the runs of 3+ backticks outside spans that are wrapped together.

    Two consecutive runs of one length go together when no word follows either:
    they may be meant as a span, and wrapping one would break it. Any other run,
    as in ```python, is on its own.

    A backslash-escaped backtick is literal, as find_inline_code_spans reads
    it, so it never counts toward a run: \```python is left as written.
    """
    groups: list[list[tuple[int, int]]] = []
    unpaired: dict[int, list[tuple[int, int]]] = {}
    gap_starts = [0, *(end for _, end in spans)]
    gap_ends = [*(start for start, _ in spans), len(text)]
    for gap_start, gap_end in zip(gap_starts, gap_ends):
        for m in re.finditer(r"\\.|(`{3,})(\w*)", text[gap_start:gap_end]):
            if not m.group(1):  # Backslash escape
                continue
            run = (gap_start + m.start(), gap_start + m.end())
            length = len(m.group(1))
            opener = unpaired.pop(length, None)
            if opener is not None and not m.group(2):
                opener.append(run)
                continue
            groups.append([run])
            if not m.group(2):
                unpaired[length] = groups[-1]
    return groups


def _wrap_runs(
    text: str, spans: list[tuple[int, int]], runs: list[tuple[int, int]]
) -> str | None:
    """Wrap runs in double backticks, or return None if that changes the spans."""
    parts = []
    expected = []
    pos = 0
    for start, end in sorted([*spans, *runs]):
        span = text[start:end]
        if (start, end) in runs:
            span = f"`` {span} ``"
        parts += [text[pos:start], span]
        expected.append(span)
        pos = end
    wrapped = "".join([*parts, text[pos:]])
    found = [wrapped[start:end] for start, end in find_inline_code_spans(wrapped)]
    return wrapped if found == expected else None


def split_wrapped_spans(
    fence_state: list[tuple[str, bool]],
) -> list[list[tuple[str, bool]]]:
    """Cut each line where a code span wrapped across lines starts or ends.

    Returns, per line, its pieces in order, each flagged True when it lies
    inside a span that crosses a line break. Spans pair within a paragraph,
    which ends at a blank line, a fence, or a line that interrupts it under
    CommonMark rules.
    """
    pieces: list[list[tuple[str, bool]]] = []
    for paragraph in _paragraphs(fence_state):
        text = "".join(paragraph)
        if "`" not in text:
            pieces.extend([(line, False)] for line in paragraph)
            continue
        wrapped = [
            (start, end)
            for start, end in find_inline_code_spans(text)
            if "\n" in text[start:end]
        ]
        offset = 0
        for line in paragraph:
            end_of_line = offset + len(line)
            inner = {p for span in wrapped for p in span if offset < p < end_of_line}
            cuts = sorted({offset, end_of_line, *inner})
            pieces.append(
                [
                    (text[a:b], any(s <= a < e for s, e in wrapped))
                    for a, b in zip(cuts, cuts[1:])
                ]
            )
            offset = end_of_line
    return pieces


def _paragraphs(fence_state: list[tuple[str, bool]]) -> Iterator[list[str]]:
    """Group lines into runs a code span may wrap across.

    A line a fix leaves as it is, in or at a fenced block or a deep fence line
    of indented code, is a run of its own.
    """
    group: list[str] = []
    for line, fenced in fence_state:
        if fenced or (group and _breaks_paragraph(group, line)):
            if group:
                yield group
            group = []
        if fenced:
            yield [line]
        else:
            group.append(line)
    if group:
        yield group


def _breaks_paragraph(group: list[str], line: str) -> bool:
    """Tell whether line starts a new run after the lines of group.

    An unquoted or less-quoted line after quoted paragraph text is a lazy
    continuation of it. An ordered item interrupts a paragraph only when
    numbered 1, unless the run opened with a list item.
    """
    previous_depth, previous_content = strip_quote(group[-1])
    depth, content = strip_quote(line)
    if not previous_content.strip() or not content.strip():
        return True
    if _SINGLE_LINE_BLOCK.match(previous_content) or _INTERRUPTER.match(content):
        return True
    if _ORDERED_ITEM.match(content) and _LIST_ITEM.match(strip_quote(group[0])[1]):
        return True
    return depth > previous_depth


# Heading, table row, setext underline or thematic break: a following line
# cannot continue it
_SINGLE_LINE_BLOCK: Final = re.compile(
    r"\s*(?:#{1,6}(?:\s|$)|\||(?:=+|-+|(?:-\s*){3,}|(?:\*\s*){3,}|(?:_\s*){3,})\s*$)"
)
_HTML_BLOCK_NAMES: Final = (
    "address|article|aside|base|basefont|blockquote|body|caption|center|col"
    "|colgroup|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure"
    "|footer|form|frame|frameset|h[1-6]|head|header|hr|html|iframe|legend|li"
    "|link|main|menu|menuitem|nav|noframes|ol|optgroup|option|p|param|search"
    "|section|summary|table|tbody|td|tfoot|th|thead|title|tr|track|ul"
)
# HTML block start of CommonMark types 1-6, the ones that interrupt a paragraph
_HTML_BLOCK_START: Final = (
    r"\s{0,3}<(?:(?:script|pre|style|textarea)(?:\s|>|$)|!--|\?|![A-Za-z]"
    rf"|!\[CDATA\[|/?(?:{_HTML_BLOCK_NAMES})(?:\s|/?>|$))"
)
# Bullet item, ordered item numbered 1, HTML block, or a single-line block:
# each interrupts a paragraph
_INTERRUPTER: Final = re.compile(
    rf"\s*(?:[-*+]|1[.)])\s|{_HTML_BLOCK_START}|{_SINGLE_LINE_BLOCK.pattern}",
    re.IGNORECASE,
)
_ORDERED_ITEM: Final = re.compile(r"\s*\d+[.)]\s")
_LIST_ITEM: Final = re.compile(r"\s*(?:[-*+]|\d+[.)])\s")
