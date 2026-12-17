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


def test_text_run_indented_four_spaces_becomes_a_column_zero_list() -> None:
    """Four spaces outside a list would hide the marker: the list sits at 0."""
    text = "Results:\n    ✅ a\n    ❌ b\n"
    assert _processed(text) == "Results:\n- ✅ a\n- ❌ b\n"


def test_label_run_indented_four_spaces_becomes_a_column_zero_list() -> None:
    """The same holds for metadata labels."""
    text = "Results:\n    **File:** x\n    **Model:** y\n"
    assert _processed(text) == "Results:\n- **File:** x\n- **Model:** y\n"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "- item\n  continuation\n      **File:** x\n      **Model:** y\n",
            "- item\n  continuation\n  - **File:** x\n  - **Model:** y\n",
        ),
        (
            "- item\n  continuation\n      ✅ a\n      ❌ b\n",
            "- item\n  continuation\n  - ✅ a\n  - ❌ b\n",
        ),
        (
            "- item\n  ```\n  code\n  ```\n      ✅ a\n      ❌ b\n",
            "- item\n  ```\n  code\n  ```\n- ✅ a\n- ❌ b\n",
        ),
        (
            "- item\n  ```\nbody at col 0\n  ```\n      ✅ a\n      ❌ b\n",
            "- item\n  ```\nbody at col 0\n  ```\n- ✅ a\n- ❌ b\n",
        ),
        (
            "- item\n  ```\n  code\n  ```\n    ✅ a\n    ❌ b\n",
            "- item\n  ```\n  code\n  ```\n    - ✅ a\n    - ❌ b\n",
        ),
        (
            "- item\n  ```\nbody at col 0\n  ```\n    ✅ a\n    ❌ b\n",
            "- item\n  ```\nbody at col 0\n  ```\n    - ✅ a\n    - ❌ b\n",
        ),
        (
            "- item\n\n```\ncode\n```\n    ✅ a\n    ❌ b\n",
            "- item\n\n```\ncode\n```\n- ✅ a\n- ❌ b\n",
        ),
    ],
    ids=[
        "label-continuation",
        "warning-continuation",
        "fence",
        "fence-body-0",
        "fence-shallow",
        "fence-body-0-shallow",
        "out",
    ],
)
def test_deep_run_in_an_item_takes_its_column(text: str, expected: str) -> None:
    """A continuation moves to the content column, code past a fence to 0."""
    assert _processed(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("- a\n\n- b\n    ✅ x\n    ✅ y\n", "- a\n\n- b\n    - ✅ x\n    - ✅ y\n"),
        (
            "- a\n\n- b\n    **File:** x\n    **Model:** y\n",
            "- a\n\n- b\n    - **File:** x\n    - **Model:** y\n",
        ),
        (
            "- a\n  - b\n\n  - c\n      ✅ x\n      ✅ y\n",
            "- a\n  - b\n\n  - c\n      - ✅ x\n      - ✅ y\n",
        ),
        (
            "-   item\n    para\n         ✅ a\n         ❌ b\n",
            "-   item\n    para\n    - ✅ a\n    - ❌ b\n",
        ),
        (
            "1.  item\n    para\n        ✅ a\n        ❌ b\n",
            "1.  item\n    para\n    - ✅ a\n    - ❌ b\n",
        ),
    ],
    ids=["loose", "loose-labels", "loose-nested", "wide-bullet", "wide-ordered"],
)
def test_deep_run_finds_a_loose_or_wide_item(text: str, expected: str) -> None:
    """A blank before the item does not end it; wide markers set the column."""
    assert _processed(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("-    foo\n    ✅ a\n    ❌ b\n", "-    foo\n     - ✅ a\n     - ❌ b\n"),
        ("-    foo\n\n    ✅ a\n    ❌ b\n", "-    foo\n\n- ✅ a\n- ❌ b\n"),
        (
            "1.  one\n10.  ten\n    ✅ a\n    ❌ b\n",
            "1.  one\n10.  ten\n     - ✅ a\n     - ❌ b\n",
        ),
        ("   -  foo\n    ✅ a\n    ❌ b\n", "   -  foo\n      - ✅ a\n      - ❌ b\n"),
        (
            "- x\n  -    foo\n\n    ✅ a\n    ❌ b\n",
            "- x\n  -    foo\n\n    - ✅ a\n    - ❌ b\n",
        ),
        (
            "- x\n\n  -    foo\n\n    ✅ a\n    ❌ b\n",
            "- x\n\n  -    foo\n\n    - ✅ a\n    - ❌ b\n",
        ),
    ],
    ids=[
        "lazy",
        "after-blank",
        "aligned-ordered",
        "indented-marker",
        "outer-item",
        "outer-loose",
    ],
)
def test_deep_run_short_of_a_wide_content_column(text: str, expected: str) -> None:
    """A lazy line short of the content moves to it; after a blank it is code."""
    assert _processed(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "1. item\n\n  para\n\n    ✅ a\n    ❌ b\n",
            "1. item\n\n  para\n\n- ✅ a\n- ❌ b\n",
        ),
        (
            "- item one\n\n    text\n\n        ⚠️ first\n        ⚠️ second\n",
            "- item one\n\n    text\n\n- ⚠️ first\n- ⚠️ second\n",
        ),
    ],
    ids=["item-ended", "code-in-item"],
)
def test_deep_run_outside_a_live_item_becomes_a_column_zero_list(
    text: str, expected: str
) -> None:
    """An ended item, or code inside one, holds no list: the run goes to 0."""
    assert _processed(text) == expected
