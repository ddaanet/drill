"""Fence recognition follows CommonMark 0.31.2 §4.5 fenced code blocks."""

import importlib

import pytest

from tests.markdown_script import block_ends, md

fence_lines = importlib.import_module("drill_markdown.fence_lines")
process_lines = md.process_lines


@pytest.mark.parametrize(
    "text",
    [
        # A closing fence is at least as long as the opener, not exactly as long
        "~~~\nx\n~~~~\n\n~~~\n` spaced `\n~~~\n",
        # A fence line carrying an info string is content, not a nested opener
        "~~~\n~~~example\n~~~\n\n~~~\n` spaced `\n~~~\n",
    ],
)
def test_block_after_closed_tilde_block_stays_protected(text: str) -> None:
    """The second block closes where CommonMark closes the first, so stays literal."""
    lines = text.splitlines(keepends=True)
    assert process_lines(lines) == lines


def test_info_string_fence_inside_block_does_not_nest() -> None:
    """`~~~python` inside a `~~~text` block is content; the bare `~~~` closes it."""
    lines = ["~~~text\n", "~~~python\n", "~~~\n", "after\n"]
    assert block_ends(lines) == {0: 3}


def test_fence_indented_four_spaces_is_not_a_fence() -> None:
    """An indented traceback caret line opens no block, so later fixes still run."""
    lines = [
        "Traceback:\n",
        "\n",
        "    ~~~~~~^^^\n",
        "\n",
        "✅ one\n",
        "✅ two\n",
        "\n",
        "A lone ```python marker.\n",
    ]
    expected = [
        *lines[:4],
        "- ✅ one\n",
        "- ✅ two\n",
        "\n",
        "A lone `` ```python `` marker.\n",
    ]
    assert process_lines(lines) == expected


@pytest.mark.parametrize(
    ("line", "is_fence"),
    [
        ("~~~\n", True),
        ("   ~~~\n", True),
        ("    ~~~\n", False),
        ("\t~~~\n", False),
        # The one space after `>` belongs to the block-quote marker
        (">    ~~~\n", True),
        (">     ~~~\n", False),
        ("> >    ```\n", True),
        ("> >     ```\n", False),
    ],
)
def test_fence_indentation_limit(line: str, *, is_fence: bool) -> None:
    """Up to three spaces of indentation open a fence, after any quote marker."""
    assert bool(block_ends([line])) == is_fence


def test_closing_fence_indentation_limit() -> None:
    """A bare fence indented four spaces is content, not the closer."""
    lines = ["~~~\n", "    ~~~\n", "~~~\n"]
    assert block_ends(lines) == {0: 3}


def test_repaired_markdown_block_keeps_later_text_processable() -> None:
    """A ```markdown block nesting a ```python pair is repaired before parsing.

    Parsed as CommonMark first, the inner closer would end the block and its
    real closer would open a block running over the text after it.
    """
    lines = [
        "```markdown\n",
        "```python\n",
        "x\n",
        "```\n",
        "More\n",
        "```\n",
        "\n",
        "✅ one\n",
        "✅ two\n",
    ]
    expected = [
        "````markdown\n",
        *lines[1:5],
        "````\n",
        "\n",
        "- ✅ one\n",
        "- ✅ two\n",
    ]
    assert process_lines(lines) == expected


@pytest.mark.parametrize(
    "text",
    [
        # A fence inside a nested list item sits four spaces in
        "- a\n  - b\n\n    ```bash\n    echo ✅ done\n    echo ✅ again\n    ```\n",
        # A tab-indented fence pair
        "\t```\n✅ one\n✅ two\n\t```\n",
    ],
)
def test_deep_indented_fence_pair_stays_protected(text: str) -> None:
    """A fence indented four or more, closed at the same indentation, is a block."""
    lines = text.splitlines(keepends=True)
    assert process_lines(lines) == lines


@pytest.mark.parametrize(
    "unit",
    [
        ["    ~~~~~~^^^\n", "text\n"],
        # The item ends before the block's closer, which is then looked for
        ["- ```\n", "text\n"],
        ["- ```\n", "- b\n", "  ```\n"],
        # The fences between cannot close the block
        ["- ````\n", "text\n", "- ```\n", "text\n", "- ~~~\n", "text\n"],
        # The closer reads as in an item, which the next block's closer is also in
        ["1. a\n", "   ```yaml\n", "- b\n", "   ```\n", "   ```sh\n", "   ```\n"],
        ["\t```yaml\n", "- b\n", "\t```\n", "\t```sh\n", "\t```\n"],
        # The nesting repair finds no closer for the first block of each unit
        ["```markdown\n", "```python\n", "```\n", "\n"],
    ],
)
def test_unpaired_fences_are_read_a_linear_number_of_times(
    monkeypatch: pytest.MonkeyPatch, unit: list[str]
) -> None:
    """Each unpaired fence line does not rescan the rest of the file."""
    calls = 0
    expand = fence_lines._expand

    def counting(line: str) -> object:
        nonlocal calls
        calls += 1
        return expand(line)

    monkeypatch.setattr(fence_lines, "_expand", counting)
    lines = unit * 1000
    process_lines(lines)
    assert len(lines) <= calls < 20 * len(lines)


@pytest.mark.parametrize(
    ("lines", "opens"),
    [
        # A shorter bare fence at the same indentation does not close it
        (["    ~~~~\n", "    ~~~\n", "    ~~~~~\n"], True),
        (["    ~~~~\n", "    ~~~\n"], False),
        # Nor does one of the other character, or at another indentation
        (["    ~~~\n", "    ```\n", "     ~~~\n", "\t~~~\n"], False),
        # A closer past the end of the opener's block quote does not count
        ([">     ~~~\n", "x\n", "\n", ">     ~~~\n"], False),
        ([">     ~~~\n", ">     ~~~\n"], True),
        # Nor does one past a fence line indented up to three spaces
        (["    ~~~\n", "~~~python\n", "    ~~~\n"], False),
        (["    ~~~\n", "> ```\n", "    ~~~\n"], False),
        # Four columns past an item's content, the closer must be in that item
        (["-     ~~~\n", "      ~~~\n"], False),
    ],
)
def test_indented_fence_opens_only_when_closed(
    lines: list[str], *, opens: bool
) -> None:
    """An indented fence opens a block only when a bare closer pairs with it."""
    assert (0 in block_ends(lines)) == opens


@pytest.mark.parametrize(
    ("lines", "ends"),
    [
        (["- a\n", "      ~~~\n", "      ~~~\n"], {1: 3}),
        (["- a\n", "      ~~~\n", "b\n", "      ~~~\n"], {}),
        (["- a\n", "      ~~~\n", "- b\n", "      ~~~\n"], {}),
    ],
)
def test_fence_indented_four_in_a_list_item_pairs_within_it(
    lines: list[str], ends: dict[int, int]
) -> None:
    """Four columns past an item's content, a pair is a block in that item only."""
    assert block_ends(lines) == ends


@pytest.mark.parametrize(
    ("lines", "ends"),
    [
        # A pair inside an indented pair is its content
        (["    ~~~\n", "    ```\n", "    ```\n", "    ~~~\n"], {0: 4}),
        # A thematic break opens no list item, so the fence is at column four
        (["* * *\n", "    ~~~\n"], {}),
    ],
)
def test_indented_fence_outside_a_list(lines: list[str], ends: dict[int, int]) -> None:
    """Outside any list item, only the outermost indented pair is a block."""
    assert block_ends(lines) == ends


def test_indented_fence_does_not_pair_inside_a_later_block() -> None:
    """A stray indented fence pairs with nothing: indented code, left as it is.

    The indented fence in the python docstring is that block's content, so
    the block stays protected and the lines after it are fixed.
    """
    lines = [
        "Example:\n",
        "\n",
        "    ```\n",
        "\n",
        "```python\n",
        "def f():\n",
        "    '''\n",
        "    ```\n",
        "    '''\n",
        "✅ one\n",
        "✅ two\n",
        "```\n",
        "\n",
        "✅ a\n",
        "✅ b\n",
    ]
    expected = [
        *lines[:13],
        "- ✅ a\n",
        "- ✅ b\n",
    ]
    assert process_lines(lines) == expected


@pytest.mark.parametrize(
    "text",
    [
        "1. Example:\n\n    ~~~\n    > ```\n    ✅ one\n    ✅ two\n    ~~~\n",
        "1. Example:\n\n    ```\n    > ~~~python\n    ✅ one\n    ✅ two\n    ```\n",
    ],
)
def test_quoted_fence_indented_four_does_not_end_indented_block(text: str) -> None:
    """A `>` fence line indented four spaces is no barrier: it is block content."""
    lines = text.splitlines(keepends=True)
    assert process_lines(lines) == lines
