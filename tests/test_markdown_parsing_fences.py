"""Fence reading by column, over shapes observed in LLM-written markdown."""

import importlib

import pytest

from tests.markdown_script import md

fences = importlib.import_module("drill_markdown.fences")
block_fixes = importlib.import_module("drill_markdown.block_fixes")
process_lines = md.process_lines

# A run the fixer bullets when no block protects it
RUN = "✅ one\n✅ two\n"
FIXED = "- ✅ one\n- ✅ two\n"
AFTER = f"\n{RUN}"
AFTER_FIXED = f"\n{FIXED}"


def _kept(block: str) -> tuple[str, str]:
    """Expect the block as written and, since it is closed, the run after it fixed."""
    return block + AFTER, block + AFTER_FIXED


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        _kept(f"```yaml\nsteps:\n{RUN}```\n"),
        _kept(f"```python\nprint('''\n{RUN}''')\n```\n"),
        _kept(f"```\n{RUN}```\n"),
        # A fence with an info string closes no block
        _kept(f"```\n```python\n{RUN}```\n"),
        _kept(f"~~~\n{RUN}~~~\n"),
        _kept(f"````text\n```\n{RUN}````\n"),
        _kept(f"- a\n  - b\n\n    ```bash\n{RUN}    ```\n"),
        _kept(f"- ```bash\n{RUN}  ```\n"),
        _kept("> ```\n> ✅ one\n> ✅ two\n> ```\n"),
        # A heredoc, its body and terminator left of the list step's block
        _kept(f"1. Run:\n\n   ```bash\n   cat <<EOF\n{RUN}EOF\n   ```\n"),
        # A fence in another column is content
        _kept(f"```diff\n a\n     ```\n{RUN}```\n"),
        # A traceback's carets open no block
        _kept("Traceback:\n~~~~~~^^^\n"),
        _kept("Traceback:\n\n    ~~~~~~^^^\n"),
        # An unclosed block runs to the end
        (f"```bash\n{RUN}", f"```bash\n{RUN}"),
        # A markdown block's content is fixed, its last line too when unclosed
        (f"```markdown\n{RUN}", f"```markdown\n{FIXED}"),
        # The inner closer would end the block, and the outer one open another
        (
            f"```markdown\n```python\nx\n```\nMore\n```\n{AFTER}",
            f"````markdown\n```python\nx\n```\nMore\n````\n{AFTER_FIXED}",
        ),
    ],
    ids=[
        "yaml",
        "python",
        "bare",
        "info-string",
        "tilde",
        "longer",
        "nested-item",
        "marker-line",
        "quoted",
        "heredoc",
        "other-column",
        "carets",
        "indented-carets",
        "unclosed",
        "unclosed-markdown",
        "repaired",
    ],
)
def test_fenced_block_shapes(text: str, expected: str) -> None:
    """Each shape's block is protected, and the text around it is fixed."""
    lines = process_lines(text.splitlines(keepends=True))
    assert "".join(lines) == expected


def test_nesting_repair_reads_unpaired_fences_a_linear_number_of_times(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A search for a nesting end that fails is not run again from inside it."""
    calls = 0
    read_fence = fences.read_fence

    def counting(line: str) -> object:
        nonlocal calls
        calls += 1
        return read_fence(line)

    monkeypatch.setattr(fences, "read_fence", counting)
    monkeypatch.setattr(block_fixes, "read_fence", counting)
    lines = ["```markdown\n", "```python\n", "```\n", "\n"] * 1000
    process_lines(lines)
    assert len(lines) <= calls < 20 * len(lines)
