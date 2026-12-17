"""Fences in list items, deep fences and unclosed blocks (CommonMark §4.5)."""

import pytest

from tests.markdown_script import block_ends, md

process_lines = md.process_lines


@pytest.mark.parametrize(
    "text",
    [
        # The unclosed fence of the first item ends with that item
        "- a\n\n    ```\n\n- b\n\n    ```\n    ✅ one\n    ✅ two\n    ```\n",
        "1. a\n\n    ```\n\n2. b\n\n    > ```python\n    > ✅ one\n    > ```\n\n"
        "    ```\n    ✅ one\n    ✅ two\n    ```\n",
        # A quoted line inside a quoted block's item is the block's content
        "> 1. Example:\n>\n>     ~~~\n>     > ```\n>     echo ` x `\n>     ~~~\n",
    ],
)
def test_fence_belongs_to_its_list_item(text: str) -> None:
    """A fence is read from its item's content column and ends with the item."""
    lines = text.splitlines(keepends=True)
    assert process_lines(lines) == lines


def test_fence_on_list_marker_line_opens_a_block() -> None:
    """`- ```bash` opens a block in the item, closed at the content column."""
    lines = ["- ```bash\n", "  echo ` x `\n", "  ```\n", "\n", "Text ` y ` z.\n"]
    assert process_lines(lines) == [*lines[:4], 'Text `" y "` z.\n']


def test_nested_markdown_block_in_a_list_item_is_read_from_its_column() -> None:
    """A ```markdown block's fence lines stay, and its content is fixed in place."""
    lines = [
        "- a\n",
        "  - b\n",
        "\n",
        "    ```markdown\n",
        "    ` y `\n",
        "    ~~~\n",
        "    ` z `\n",
        "     ~~~\n",
        "    ```\n",
    ]
    assert process_lines(lines) == [*lines[:4], '    `" y "`\n', *lines[5:]]


def test_inline_code_after_a_list_marker_opens_no_block() -> None:
    """A backtick run whose line holds more backticks is code in the item's text."""
    lines = ["- ```x``` is code\n", "  Text ` y ` z.\n"]
    assert process_lines(lines) == [lines[0], '  Text `" y "` z.\n']


def test_last_line_of_an_unclosed_markdown_block_is_content() -> None:
    """The last line is fixed with the lines before it, not as a closing fence."""
    lines = ["```markdown\n", "**File:** a\n", "**Model:** b\n"]
    assert process_lines(lines) == [
        lines[0],
        "- **File:** a\n",
        "- **Model:** b\n",
    ]


def test_block_after_a_fence_in_a_list_item_reads_from_the_item() -> None:
    """The nesting repair skips a bare block nested in a list item whole."""
    lines = [
        "- a\n",
        "  - b\n",
        "\n",
        "    ~~~\n",
        "    ```python\n",
        "    ```text\n",
        "    ```\n",
        "    ```\n",
        "    ~~~\n",
    ]
    assert process_lines(lines) == lines


@pytest.mark.parametrize(
    "block",
    [
        # A heredoc, its body and terminator at column 0
        "1. Run:\n\n   ```bash\n   cat <<EOF\n✅ one\n✅ two\nEOF\n"
        "   echo ` x `\n   ```\n",
        "1. Run:\n\n   ```bash\n   cat <<EOF\nhello\nEOF\n   ```\n",
        "1. Run:\n\n   ```bash\n   cat <<EOF\n- ` x `\n- b\nEOF\n   ```\n",
        "1. a\n   - b:\n\n     ```bash\n     cat <<EOF\n✅ one\n✅ two\nEOF\n"
        "     ```\n",
        # A list marker right before the closer, which then reads as in that item
        "1. File:\n\n   ```yaml\n- ` x `\n- b\n   ```\n",
        # A traceback's carets are no fence that opens a block
        "- ```\nTraceback:\n    ` x `\n    ~~~^^^\n✅ one\n✅ two\n  ```\n",
        "> - a\n>\n>   ```\n> ` x `\n>   ```\n",
        # A shorter fence, or one of the other character, cannot close the block
        "1. Write:\n\n   ````bash\n   cat > R.md <<'EOF'\n# T\n\n```bash\nmake\n```\n"
        "\n` x `\nEOF\n   ````\n",
        "10. Fails:\n\n    ```\nTraceback:\n    foo(` x `)\n    ~~~^^^\nErr\n    ```\n",
        # A fence pair indented by a tab, or by four spaces, outside any list
        "\t```yaml\n- ✅ x\n\t```\n",
        "    ```yaml\n    a:\n\n- ` x `\n    ```\n",
        "\t```yaml\n- ✅ x\n\t```\n\n` ``` `\n\n\t```yaml\n- ✅ y\n\t```\n",
        "\t```yaml\n- ` x `\n\t```\n\n\t```sh\n\tls\n\t```\n",
    ],
)
def test_block_with_under_indented_content_runs_to_its_closer(block: str) -> None:
    """Content left of the block's item is code, and the text after it is fixed."""
    lines = block.splitlines(keepends=True)
    text = ["\n", "Text ` y ` z.\n"]
    assert process_lines([*lines, *text]) == [*lines, "\n", 'Text `" y "` z.\n']


def test_under_indented_list_does_not_take_the_next_block_as_its_own() -> None:
    """The text between two blocks of one step is fixed, and neither block is."""
    block = ["1. File:\n", "\n", "   ```yaml\n", "- ` x `\n", "   ```\n", "\n"]
    after = ["\n", "   ```sh\n", "   echo ` z `\n", "   ```\n"]
    fixed = process_lines([*block, "   Then ` y `:\n", *after])
    assert fixed == [*block, '   Then `" y "`:\n', *after]


@pytest.mark.parametrize(
    ("lines", "ends"),
    [
        # The next fence opens a block: it has an info string
        (["- a\n", "  ```\n", "b\n", "  ```sh\n", "  ```\n"], {1: 2, 3: 5}),
        (
            ["1. a\n", "   - ```\n", "b\n", "     ```sh\n", "c\n", "     ```\n"],
            {1: 2, 3: 6},
        ),
        # or it is indented otherwise
        (["- a\n", "  ```\n", "b\n", "```\n", "x\n", "```\n"], {1: 2, 3: 6}),
        # or a closer follows it in its own list item
        (["    ```\n", "- b\n", "    ```\n", "    x\n", "    ```\n"], {2: 5}),
        # The block quote around the item ends
        (["> - ```\n", "b\n", ">   ```\n"], {0: 1, 2: 3}),
        # The fence is shorter than the opener, or of the other character
        (["- ````\n", "b\n", "  ```\n"], {0: 1, 2: 3}),
        (["- ~~~\n", "b\n", "  ```\n"], {0: 1, 2: 3}),
        # The item around an indented fence has ended
        (["- a\n", "      ~~~\n", "10.   b\n", "      ~~~\n"], {3: 4}),
        # An indented pair is closed already
        (["    ~~~\n", "    ~~~\n", "- ```\n", "  x\n"], {0: 2, 2: 4}),
    ],
)
def test_later_fence_does_not_close_an_unclosed_block(
    lines: list[str], ends: dict[int, int]
) -> None:
    """A fence that opens a block of its own does not close an earlier one."""
    assert block_ends(lines) == ends


def test_next_step_block_does_not_hide_an_under_indented_closer() -> None:
    """A fence outside any new item closes, though a later bare one follows it."""
    lines = ["- ```\n", "b\n", "  ```\n", "- c\n", "  ```\n", "  x\n", "  ```\n"]
    assert block_ends(lines) == {0: 3, 4: 7}


def test_deep_fence_block_outlives_its_item_after_a_blank_line() -> None:
    """A deep fence after a blank line is code: under-indented lines are its content.

    The content line ends the item, so the closer sits outside it, behind the
    opener's very prefix.
    """
    lines = ["- Config:\n", "\n", "      ```yaml\n", "key: ` x `\n", "      ```\n"]
    assert block_ends(lines) == {2: 5}
    assert process_lines(lines) == lines


def test_quoted_fence_in_indented_code_stays_unchanged() -> None:
    """A `>` fence pair indented four spaces is indented code, kept literal."""
    text = "Example:\n\n    > ```bash\n    > ls ` x `\n    > ```\n"
    lines = text.splitlines(keepends=True)
    assert process_lines(lines) == lines


def test_deep_fence_closed_in_its_item_takes_no_later_closer() -> None:
    """Once closed, a deep block in an item leaves a later pair outside it alone."""
    text = (
        "- Item:\n\n      ```\n      x\n      ```\n\nText.\n\n"
        "      ```yaml\n      y: ` z `\n      ```\n"
    )
    lines = text.splitlines(keepends=True)
    assert process_lines(lines) == lines


def test_deep_outer_fence_closed_with_an_inner_one_takes_no_later_closer() -> None:
    """A closer ends every deep block it can close: none stays open for a later one."""
    text = (
        "- Item:\n\n      ````\n\n      ```\n      x\n      ````\n\nText.\n\n"
        "      ````\n      y: ` z `\n      ````\n"
    )
    lines = text.splitlines(keepends=True)
    assert process_lines(lines) == lines


@pytest.mark.parametrize(
    "text",
    [
        # The inner closer follows a blank line, so it is a line of indented code
        "- Item:\n\n      ```\n      x\n\n      ```\n\nText:\n"
        "      ```yaml\n      y: ` z `\n      ```\n",
        "- Item:\n\n      ```\n      x\n      ```\n\nText:\n"
        "      ```yaml\n      y: ` z `\n      ```\n",
    ],
)
def test_deep_closer_takes_the_pair_in_its_own_container_first(text: str) -> None:
    """A bare deep fence closes an opener beside it before one in an ended item."""
    lines = text.splitlines(keepends=True)
    assert process_lines(lines) == lines


def test_deep_closer_closes_an_ended_item_opener_and_one_beside_it() -> None:
    """The outer block wins: an opener beside the closer is the item block's content."""
    text = "- Item:\n\n      ```\nx\n      ```yaml\n      y: ` z `\n      ```\n"
    lines = text.splitlines(keepends=True)
    assert process_lines(lines) == lines


def test_closed_deep_opener_draws_no_closer_into_its_item() -> None:
    """A later opener in the item, not after a blank line, pairs within it only."""
    lines = [
        "- Item:\n",
        "\n",
        "      ```\n",
        "      x\n",
        "      ```\n",
        "      ```yaml\n",
        "x\n",
        "      ```\n",
    ]
    assert block_ends(lines) == {2: 5}


@pytest.mark.parametrize(
    "text",
    [
        "- a\n\n      ```\n\nText.\n",
        "- a\n\n      ```\n      ```yaml\nText.\n",
    ],
)
def test_unpaired_deep_fence_line_after_a_blank_line_stays_unchanged(
    text: str,
) -> None:
    """After a blank line, an unpaired deep fence line is indented code."""
    lines = text.splitlines(keepends=True)
    assert process_lines(lines) == lines


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("+ c\n      ```\n\n\n", "+ c\n      `` ``` ``\n\n\n"),
        # The item's paragraph goes on lazily through Text:, so neither fence
        # line follows a blank line and both are prose
        (
            "- Item:\n        ```\nText:\n        ```\n",
            "- Item:\n        `` ``` ``\nText:\n        `` ``` ``\n",
        ),
    ],
)
def test_unpaired_deep_fence_line_after_text_is_escaped(
    text: str, expected: str
) -> None:
    """After a text line, a deep fence line goes on with the paragraph."""
    lines = text.splitlines(keepends=True)
    assert "".join(process_lines(lines)) == expected


@pytest.mark.parametrize(
    ("before", "within"), [("", ""), ("> ", "> "), ("- a\n  ", "  ")]
)
def test_backtick_in_info_string_makes_the_line_text(before: str, within: str) -> None:
    """CommonMark §4.5: such a line opens no block, wherever it stands."""
    first = f"{before}```` ```bash ````\n".splitlines(keepends=True)
    after = f"{within}Text ` y ` z.\n"
    assert process_lines([*first, after]) == [*first, f'{within}Text `" y "` z.\n']


@pytest.mark.parametrize(
    "text",
    [
        "Text.\n\n    ``` `x`\n",
        "Text.\n\n    ``` `a`\n    ✅ one\n    ✅ two\n    ```\n",
        "\t``` `a`\n\t✅ one\n\t✅ two\n\t```\n",
        "> Text.\n>\n>     ``` `a`\n>     ✅ one\n>     ✅ two\n>     ```\n",
        "- a\n\n      ``` `a`\n      ✅ one\n      ✅ two\n      ```\n",
    ],
)
def test_backtick_in_info_string_leaves_indented_code(text: str) -> None:
    """The §4.5 rule leaves a deep fence line, and its block, as written."""
    lines = text.splitlines(keepends=True)
    assert process_lines(lines) == lines


@pytest.mark.parametrize(
    "text",
    [
        "```bash title=`x`\n✅ one\n✅ two\n**File:** a\n**Model:** b\n```\n",
        "> ```bash title=`x`\n> ✅ one\n> ✅ two\n> ```\n",
        "- a\n  ```bash title=`x`\n  ✅ one\n  ✅ two\n  ```\n",
    ],
)
def test_backtick_in_info_string_of_a_closed_block_keeps_it_a_block(text: str) -> None:
    """An agent writing such an opener means a fence: its content stays as written."""
    lines = text.splitlines(keepends=True)
    assert process_lines(lines) == lines


def test_backtick_line_that_closes_its_own_run_is_a_span_not_an_opener() -> None:
    """A run of the opener's length later on the line makes it a code span."""
    lines = (
        "```a`b``` is a span\n\ntext\n\n```\ncode **x** \n```\n\n"
        "**File:** x\n**Model:** y\n\n```\nmore\n```\n"
    ).splitlines(keepends=True)
    assert block_ends(lines) == {4: 7, 11: 14}
    assert process_lines(lines)[8:10] == ["- **File:** x\n", "- **Model:** y\n"]
