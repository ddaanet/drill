## Remaining

- Umbrella rename: create `ddaanet/edify`, the meta-plugin, now that a drill release has published `plugin.json` `repository` as `ddaanet/drill`. Creating it kills the GitHub redirect. The sibling-repo edits in `craft`, `sandbox-lies` and `claude-plugin-dev` sit uncommitted in their own trees. Order and status in `plans/brief-edify-umbrella-rename.md`, "Progress". Trigger: my human partner's go-ahead.
- Markdown fixer: moving a list under a metadata block can leave a fence unclosed. With a fence left of the item's content column (`- x`, then an opener indented 1 and a closer indented 3), `_shift` in `lib/drill_markdown/list_fixes.py` moves the closer to column 5, so the block runs to end of file. `main` does the same as of 2026-12-23. Trigger: the next change to list moving.
