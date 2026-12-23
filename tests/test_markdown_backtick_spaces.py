"""Tests for quoting the spaced edges of backtick spans."""

import pytest

from tests.markdown_script import md

fix_backtick_spaces = md.fix_backtick_spaces
process_lines = md.process_lines


def test_fix_backtick_spaces_quotes_trailing_space() -> None:
    """Test 13: Quote backticks with trailing space.

    When inline code has trailing whitespace, it's ambiguous in documentation.
    Quote the content to make the space explicit.
    """
    input_line = "`blah ` text\n"
    expected = '`"blah "` text\n'
    result = fix_backtick_spaces([input_line])
    assert result == [expected]


def test_fix_backtick_spaces_quotes_leading_space() -> None:
    """Test 14: Quote backticks with leading space.

    When inline code has leading whitespace, quote it to make it explicit.
    """
    input_line = "` blah` text\n"
    expected = '`" blah"` text\n'
    result = fix_backtick_spaces([input_line])
    assert result == [expected]


def test_fix_backtick_spaces_quotes_both_spaces() -> None:
    """Test 15: Quote backticks with both leading and trailing space.

    When inline code has both leading and trailing whitespace, quote both.
    """
    input_line = "` | ` text\n"
    expected = '`" | "` text\n'
    result = fix_backtick_spaces([input_line])
    assert result == [expected]


def test_fix_backtick_spaces_skips_code_without_spaces() -> None:
    """Test 16: Skip backticks without leading/trailing spaces.

    Backticks without whitespace should remain unchanged.
    """
    input_line = "`code` text\n"
    expected = "`code` text\n"
    result = fix_backtick_spaces([input_line])
    assert result == [expected]


@pytest.mark.parametrize(
    "line",
    [
        "Use ` `` ` as the delimiter.\n",
        "Start fence with ` ``` ` and close ` ``` `.\n",
        "stray ` tick, then `` x `` and ` y ` end\n",
        "- Regex-insert `→ \\`slug\\`` after `**name**` on first line\n",
    ],
)
def test_fix_backtick_spaces_skips_a_line_with_a_spaced_backtick_run(line: str) -> None:
    """Edge spaces there are delimiter padding, or prose between mispaired ticks."""
    assert process_lines([line]) == [line]


def test_fix_backtick_spaces_via_segment_processing() -> None:
    """Test 17: Apply via segment-aware processing.

    When content is mixed (plain text + ```python block):
    - Plain text backticks with spaces should be quoted
    - Content inside ```python block should be unchanged
    """
    input_lines = [
        "This code ` has spaces ` in it.\n",
        "\n",
        "```python\n",
        "# This ` has spaces ` but should not be quoted\n",
        "text = '` also ` spaces'\n",
        "```\n",
    ]
    expected = [
        'This code `" has spaces "` in it.\n',
        "\n",
        "```python\n",
        "# This ` has spaces ` but should not be quoted\n",
        "text = '` also ` spaces'\n",
        "```\n",
    ]
    result = process_lines(input_lines)
    assert result == expected


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("The prefix `- `, then.\n", 'The prefix `"- "`, then.\n'),
        ("A marker (` M`) here\n", 'A marker (`" M"`) here\n'),
        ('Say "`x `".\n', 'Say "`"x "`".\n'),
        ("Use key=`x ` here.\n", 'Use key=`"x "` here.\n'),
    ],
)
def test_fix_backtick_spaces_quotes_a_span_hugged_by_punctuation(
    line: str, expected: str
) -> None:
    """Punctuation may touch a spaced edge, and any text the unspaced one."""
    assert fix_backtick_spaces([line]) == [expected]
