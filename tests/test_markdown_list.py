"""Tests for markdown module."""

import pytest

from tests.markdown_script import md

fix_metadata_blocks = md.fix_metadata_blocks
fix_warning_lines = md.fix_warning_lines
process_lines = md.process_lines


def test_fix_warning_lines_handles_checkmark_emoji() -> None:
    """Test: fix_warning_lines converts consecutive ✅ lines to list."""
    input_lines = [
        "✅ Issue #1: XPASS tests visible\n",
        "✅ Issue #2: Setup failures captured\n",
    ]
    expected = [
        "- ✅ Issue #1: XPASS tests visible\n",
        "- ✅ Issue #2: Setup failures captured\n",
    ]
    assert fix_warning_lines(input_lines) == expected


def test_fix_warning_lines_handles_cross_emoji() -> None:
    """Test: fix_warning_lines converts consecutive ❌ lines to list."""
    input_lines = [
        "❌ Failed test 1\n",
        "❌ Failed test 2\n",
    ]
    expected = [
        "- ❌ Failed test 1\n",
        "- ❌ Failed test 2\n",
    ]
    assert fix_warning_lines(input_lines) == expected


def test_fix_warning_lines_handles_mixed_emoji_prefix() -> None:
    """Test: fix_warning_lines converts mixed ✅/❌ lines to list."""
    input_lines = [
        "✅ Issue #1: XPASS tests visible\n",
        "✅ Issue #2: Setup failures captured\n",
        "❌ Issue #3: Not fixed yet\n",
    ]
    expected = [
        "- ✅ Issue #1: XPASS tests visible\n",
        "- ✅ Issue #2: Setup failures captured\n",
        "- ❌ Issue #3: Not fixed yet\n",
    ]
    assert fix_warning_lines(input_lines) == expected


def test_fix_warning_lines_skips_existing_lists() -> None:
    """Test: fix_warning_lines skips lines already formatted as lists."""
    input_lines = [
        "- ✅ Issue #1: Already a list\n",
        "- ✅ Issue #2: Already a list\n",
    ]
    expected = input_lines.copy()
    assert fix_warning_lines(input_lines) == expected


def test_fix_warning_lines_skips_single_line() -> None:
    """Test: fix_warning_lines skips single line with emoji prefix."""
    input_lines = [
        "✅ Only one line\n",
        "\n",
        "Some other content\n",
    ]
    expected = input_lines.copy()
    assert fix_warning_lines(input_lines) == expected


def test_fix_warning_lines_handles_bracket_and_colon_prefix() -> None:
    """Test: fix_warning_lines handles [TODO] and NOTE: patterns."""
    input_lines = [
        "[TODO] Implement feature X\n",
        "[TODO] Write tests\n",
        "\n",
        "NOTE: This is important\n",
        "NOTE: Remember this\n",
    ]
    expected = [
        "- [TODO] Implement feature X\n",
        "- [TODO] Write tests\n",
        "\n",
        "- NOTE: This is important\n",
        "- NOTE: Remember this\n",
    ]
    assert fix_warning_lines(input_lines) == expected


def test_fix_warning_lines_keeps_the_runs_indent() -> None:
    """Test: an indented run becomes list items at the run's first indent."""
    input_lines = [
        "- item\n",
        "  ✅ a\n",
        "  ✅ b\n",
    ]
    expected = [
        "- item\n",
        "  - ✅ a\n",
        "  - ✅ b\n",
    ]
    assert fix_warning_lines(input_lines) == expected


def test_warning_run_in_a_list_item_stays_in_it() -> None:
    """The converted run stays inside its list item through process_lines."""
    text = "- item\n\n  ✅ a\n  ❌ b\n\n- Next\n"
    expected = "- item\n\n  - ✅ a\n  - ❌ b\n\n- Next\n"
    assert "".join(process_lines(text.splitlines(keepends=True))) == expected


def test_metadata_list_indentation_works_with_metadata_blocks() -> None:
    """Test labels converted, following list indented, single label not."""
    input_lines = [
        "**File:** `role.md`\n",
        "**Model:** Sonnet\n",
        "\n",
        "**Plan Files:**\n",
        "- `plans/phase-1.md`\n",
        "- `plans/phase-2.md`\n",
    ]
    expected = [
        "- **File:** `role.md`\n",
        "- **Model:** Sonnet\n",
        "\n",
        "**Plan Files:**\n",
        "- `plans/phase-1.md`\n",
        "- `plans/phase-2.md`\n",
    ]
    lines = fix_metadata_blocks(input_lines, frozenset())
    assert lines == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "- S:\n\n  ```markdown\n  **File:** a\n  **Model:** b\n  ```\n",
            "- S:\n\n  ```markdown\n  - **File:** a\n  - **Model:** b\n  ```\n",
        ),
        (
            "- S:\n\n  **File:** a\n  **Model:** b\n  - c\n",
            "- S:\n\n  - **File:** a\n  - **Model:** b\n    - c\n",
        ),
        (
            "- S:\n\n  **File:** a\n  **Model:** b\n\n- Next\n",
            "- S:\n\n  - **File:** a\n  - **Model:** b\n\n- Next\n",
        ),
    ],
    ids=["fence", "following-list", "sibling-item"],
)
def test_metadata_block_in_a_list_item_stays_in_it(text: str, expected: str) -> None:
    """A converted block and its list stay in the item; a sibling stays out."""
    assert "".join(process_lines(text.splitlines(keepends=True))) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "**File:** a\n  **Model:** b\n",
            "- **File:** a\n- **Model:** b\n",
        ),
        (
            "- S:\n\n  **File:** a\n**Model:** b\n",
            "- S:\n\n  - **File:** a\n  - **Model:** b\n",
        ),
        (
            "- S:\n\n  **File:** a\n  **Model:** b\n"
            "  - first that\n    wraps\n  - second\n",
            "- S:\n\n  - **File:** a\n  - **Model:** b\n"
            "    - first that\n      wraps\n    - second\n",
        ),
        (
            "**File:** a\n**Model:** b\n- c\n  - d\n    wraps\n- e\n",
            "- **File:** a\n- **Model:** b\n  - c\n    - d\n      wraps\n  - e\n",
        ),
        (
            "**File:** a\n**Model:** b\n\n- c\n\n  more\n\n- d\n\nafter\n",
            "- **File:** a\n- **Model:** b\n\n  - c\n\n    more\n\n  - d\n\nafter\n",
        ),
        (
            "**File:** a\n**Model:** b\n- c\n\n  **Rule:** d\n  **Test:** e\n",
            "- **File:** a\n- **Model:** b\n  - c\n\n"
            "    - **Rule:** d\n    - **Test:** e\n",
        ),
    ],
    ids=[
        "deeper-label",
        "shallower-label",
        "wrapped-item",
        "nested-items",
        "blank-lines",
        "labels-under-item",
    ],
)
def test_metadata_labels_align_and_list_moves_whole(text: str, expected: str) -> None:
    """Labels take the first's indent; the list keeps its relative indentation."""
    assert "".join(process_lines(text.splitlines(keepends=True))) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "**File:** a\n**Model:** b\n- c\n\n  ```python\n  x = 1\n  ```\n\n- d\n",
            "- **File:** a\n- **Model:** b\n  - c\n\n    ```python\n    x = 1\n"
            "    ```\n\n  - d\n",
        ),
        (
            "**File:** a\n**Model:** b\n- c\n  ```python\n  x = 1\n  ```\n- d\n",
            "- **File:** a\n- **Model:** b\n  - c\n    ```python\n    x = 1\n"
            "    ```\n  - d\n",
        ),
        (
            "**File:** a\n**Model:** b\n\n- c\n\n  ```\n  x\n  ```\n  more\n- d\n",
            "- **File:** a\n- **Model:** b\n\n  - c\n\n    ```\n    x\n    ```\n"
            "    more\n  - d\n",
        ),
        (
            "**File:** a\n**Model:** b\n- c\n\n```python\nx = 1\n```\n",
            "- **File:** a\n- **Model:** b\n  - c\n\n```python\nx = 1\n```\n",
        ),
        (
            "**File:** a\n**Model:** b\n- c\n  ```markdown\n  **Rule:** x\n"
            "  **Test:** y\n  ```\n",
            "- **File:** a\n- **Model:** b\n  - c\n    ```markdown\n"
            "    - **Rule:** x\n    - **Test:** y\n    ```\n",
        ),
    ],
    ids=["blank-around", "tight", "text-after", "outside-item", "markdown-fence"],
)
def test_fence_under_a_moved_item_moves_with_it(text: str, expected: str) -> None:
    """A fence in a shifted item shifts with it; a fence outside the list stays."""
    assert "".join(process_lines(text.splitlines(keepends=True))) == expected


def test_fix_warning_lines_skips_table_rows() -> None:
    """Test: Tables should not be converted to lists by fix_warning_lines."""
    input_lines = [
        "| Header 1 | Header 2 |\n",
        "| -------- | -------- |\n",
        "| Value 1  | Value 2  |\n",
        "\n",
    ]
    result = fix_warning_lines(input_lines)
    assert result == input_lines


def test_integration_yaml_prolog_protection() -> None:
    """Integration: YAML prologs are protected and not processed."""
    input_lines = [
        "---\n",
        "author_model: claude-sonnet\n",
        "semantic_type: guide\n",
        "---\n",
        "\n",
        "Content starts here.\n",
    ]
    result = process_lines(input_lines)
    # YAML prolog should remain unchanged
    assert result[0] == "---\n"
    assert result[1] == "author_model: claude-sonnet\n"
    assert result[2] == "semantic_type: guide\n"
    assert result[3] == "---\n"


def test_integration_plain_text_still_processes() -> None:
    """Integration: Plain text (not in fences) is still processed correctly."""
    input_lines = [
        "Some content\n",
        "\n",
        "✅ Task 1\n",
        "✅ Task 2\n",
    ]
    result = process_lines(input_lines)
    # Plain text emoji lines SHOULD be converted to list items
    assert result[2] == "- ✅ Task 1\n"
    assert result[3] == "- ✅ Task 2\n"


def test_nested_python_block_in_markdown_no_blank_line() -> None:
    """Test: Nested ```python block inside ```markdown doesn't get blank line.

    When ```python block appears inside ```markdown block, fix_markdown_code_blocks
    should NOT insert a blank line after the ```python fence (Bug #2 regression test).
    Requires recursive parsing to work correctly.
    """
    input_lines = [
        "````markdown\n",
        "# Example\n",
        "\n",
        "```python\n",
        "code_here\n",
        "```\n",
        "\n",
        "````\n",
    ]

    # Process the lines
    result = process_lines(input_lines)

    # Find the ```python fence in the output
    python_fence_idx = None
    for i, line in enumerate(result):
        if line.strip() == "```python":
            python_fence_idx = i
            break

    assert python_fence_idx is not None, "```python fence not found"

    # Verify next line is NOT blank (Bug #2 would insert a blank line here)
    assert python_fence_idx + 1 < len(result), "No line after python fence"
    next_line = result[python_fence_idx + 1]
    assert next_line.strip() != "", (
        f"Unexpected blank line after ```python fence: {next_line!r}"
    )
    assert next_line == "code_here\n", f"Expected code line, got: {next_line!r}"


def test_integration_nested_fences_in_markdown_block() -> None:
    """Integration test: Bare ``` fence inside ````markdown block.

    Tests Bug #1 fix: Bare ``` fences inside ````markdown blocks should be
    protected from processing. Emoji lines inside the bare fence should NOT
    be converted to list items.
    """
    input_lines = [
        "````markdown\n",
        "## Markdown Cleanup Examples\n",
        "\n",
        "### Checklist Detection\n",
        "\n",
        "**Input:**\n",
        "\n",
        "```\n",
        "✅ Issue #1: XPASS tests visible\n",
        "✅ Issue #2: Setup failures captured\n",
        "❌ Issue #3: Not fixed yet\n",
        "```\n",
        "\n",
        "````\n",
    ]

    result = process_lines(input_lines)

    # Find the bare fence content
    bare_fence_start = None
    bare_fence_end = None
    for i, line in enumerate(result):
        stripped = line.strip()
        if stripped == "```":
            if bare_fence_start is None:
                bare_fence_start = i
            else:
                bare_fence_end = i
                break

    assert bare_fence_start is not None, "Opening bare fence not found"
    assert bare_fence_end is not None, "Closing bare fence not found"

    # Verify emoji lines inside bare fence were NOT converted to list items
    content_inside_fence = result[bare_fence_start + 1 : bare_fence_end]
    assert len(content_inside_fence) == 3, (
        f"Expected 3 lines, got {len(content_inside_fence)}"
    )

    # These lines should be unchanged (not prefixed with "- ")
    assert content_inside_fence[0] == "✅ Issue #1: XPASS tests visible\n"
    assert content_inside_fence[1] == "✅ Issue #2: Setup failures captured\n"
    assert content_inside_fence[2] == "❌ Issue #3: Not fixed yet\n"


def _processed(text: str) -> str:
    """Run process_lines over exact file contents."""
    return "".join(process_lines(text.splitlines(keepends=True)))


def test_moved_list_does_not_take_in_a_list_of_another_kind() -> None:
    """A numbered list after a blank line stays out of the moved bullet list."""
    text = (
        "**File:** x\n**Model:** y\n\n- note one\n- note two\n\n"
        "1. First step\n2. Second step\n"
    )
    expected = (
        "- **File:** x\n- **Model:** y\n\n  - note one\n  - note two\n\n"
        "1. First step\n2. Second step\n"
    )
    assert _processed(text) == expected


def test_moved_list_keeps_its_own_kind_across_a_blank_line() -> None:
    """Items of the same kind after a blank line move with the list."""
    text = "**File:** x\n**Model:** y\n\n- one\n\n- two\n"
    expected = "- **File:** x\n- **Model:** y\n\n  - one\n\n  - two\n"
    assert _processed(text) == expected


def test_fenced_block_under_moved_item_shifts_through_its_closer() -> None:
    """A column-0 heredoc body does not split the fence from its closer."""
    text = (
        "- parent\n  **File:** x\n  **Model:** y\n\n  - sub\n    ```sh\n"
        "    cat <<EOF\nbody at col 0\nEOF\n    ```\n  - sub2\n"
    )
    expected = (
        "- parent\n  - **File:** x\n  - **Model:** y\n\n    - sub\n      ```sh\n"
        "      cat <<EOF\n  body at col 0\n  EOF\n      ```\n    - sub2\n"
    )
    assert _processed(text) == expected


@pytest.mark.parametrize(
    "text",
    [
        "Results:\n    ✅ a\n    ❌ b\n",
        "- item\n  continuation\n      ✅ a\n      ❌ b\n",
        "- item\n\n      **File:** x\n      **Model:** y\n",
        "Results:\n    **File:** x\n    **Model:** y\n",
    ],
    ids=["warning", "warning-in-item", "labels-in-item", "labels"],
)
def test_run_indented_four_spaces_is_left_as_written(text: str) -> None:
    """Four spaces make indented code or paragraph text, never a list."""
    assert _processed(text) == text


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "**Aa:** 1\n**Bb:** 2\n\n+ x\n+ y\n",
            "- **Aa:** 1\n- **Bb:** 2\n\n  + x\n  + y\n",
        ),
        (
            "**Aa:** 1\n**Bb:** 2\n\n1) x\n2) y\n",
            "- **Aa:** 1\n- **Bb:** 2\n\n  1) x\n  2) y\n",
        ),
        (
            "**Aa:** 1\n**Bb:** 2\n\n+ x\n\n- y\n\n1) z\n",
            "- **Aa:** 1\n- **Bb:** 2\n\n  + x\n\n  - y\n\n1) z\n",
        ),
    ],
    ids=["plus", "paren", "kinds"],
)
def test_moved_list_may_use_plus_or_paren_markers(text: str, expected: str) -> None:
    """`+` is a bullet and `N)` a number: such lists move like any other."""
    assert _processed(text) == expected


@pytest.mark.parametrize(
    ("opener", "closer"),
    [("```", "```"), ("~~~", "~~~"), ("````", "`````")],
    ids=["backtick", "tilde", "longer"],
)
def test_fence_after_a_closed_one_ends_the_moved_list(opener: str, closer: str) -> None:
    """A column-0 block right after an item's block ends the list."""
    head = "**Aa:** 1\n**Bb:** 2\n\n- x\n"
    block = f"  {opener}\n  a\n  {closer}\n"
    rest = f"{opener}\nb\n{closer}\n- y\n"
    expected = (
        f"- **Aa:** 1\n- **Bb:** 2\n\n  - x\n    {opener}\n    a\n    {closer}\n{rest}"
    )
    assert _processed(head + block + rest) == expected


def test_blank_line_inside_a_fence_does_not_separate_the_lists() -> None:
    """An ordered item straight after the block stays in the moved bullet list."""
    text = "**Aa:** 1\n**Bb:** 2\n\n- x\n  ```\n  a\n\n  b\n  ```\n1. y\n"
    expected = (
        "- **Aa:** 1\n- **Bb:** 2\n\n  - x\n    ```\n    a\n\n    b\n    ```\n  1. y\n"
    )
    assert _processed(text) == expected


def test_blank_line_ending_an_unclosed_fence_separates_the_lists() -> None:
    """A blank line that closes an unclosed fence still ends the list."""
    text = "**Aa:** 1\n**Bb:** 2\n\n- x\n  ```\n  a\n\n1. y\n"
    assert _processed(text).endswith("\n1. y\n")


@pytest.mark.parametrize(
    ("body", "moved"),
    [
        ("```python\ncode\n```\n", "  ```python\n  code\n  ```\n"),
        ("\n```python\ncode\n```\n", "\n  ```python\n  code\n  ```\n"),
        ("text\n\nmore\n", "  text\n\n  more\n"),
    ],
    ids=["nested-fence", "blank-then-fence", "text"],
)
def test_markdown_block_under_moved_item_moves_whole(body: str, moved: str) -> None:
    """A markdown block moves through its closer, whatever its content holds."""
    text = f"**Aa:** 1\n**Bb:** 2\n\n- x\n  ````markdown\n{body}  ````\n- y\n"
    expected = (
        f"- **Aa:** 1\n- **Bb:** 2\n\n  - x\n    ````markdown\n{moved}    ````\n  - y\n"
    )
    assert _processed(text) == expected


def test_fence_after_a_closed_one_in_a_markdown_block_ends_the_list() -> None:
    """A list in a markdown block moves its fence whole, not the next one."""
    head = "````markdown\n**Aa:** 1\n**Bb:** 2\n\n- x\n"
    block = "  ```\na\n  ```\n"
    rest = "```\nb\n```\n- y\n````\n"
    expected = (
        "````markdown\n- **Aa:** 1\n- **Bb:** 2\n\n  - x\n"
        f"    ```\n  a\n    ```\n{rest}"
    )
    assert _processed(head + block + rest) == expected
