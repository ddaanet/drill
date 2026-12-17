## Open decisions

- Umbrella rename, second fork: existing `edify` installs would receive the whole bundle on update, since `renames` cannot redirect a name still listed. Detail in `plans/brief-edify-umbrella-rename.md`.

## Remaining

- Umbrella rename: plan and constraints in `plans/brief-edify-umbrella-rename.md`. Decided 2026-12-17: `markdown` and `token-counting` stay in `drill` (renamed `drill-markdown` and `drill-count-tokens`, key in `~/.config/drill/config.toml`). The `handoff` plugin rename the meta-plugin waited on has landed. Steps in this repo come after the second fork (Open decisions); the repo rename, marketplace and sibling-repo edits are outward-facing and need my human partner's go.
- New edify content in `owned-projects.md`: when content is committed under `skills/requirements/` or `agents/guides/` (both empty), add it to the edify row's `Ships` column in `memory/ddaanet/owned-projects.md`. Detail in `plans/2026-12-11-brief-owned-projects-row.md`. Trigger: the first commit under either directory.
- Fence shift ends mid-fence: `fix_metadata_segments` in `lib/edify_markdown/list_fixes.py` ends the shift of a moved list at a line inside a fenced block indented less than the list's first item, so the fence's tail stays put (reported by the implementer, not probed). Trigger: next change to the list fixers.
- Non-UTF-8 input: `bin/edify-markdown` stops with a `UnicodeDecodeError` traceback at the first non-UTF-8 path on stdin and skips the rest (seen on 125 AppleDouble `._*.md` and micro buffer files under `/Users/david/code`, both `main` and `dev`). Decide: skip with a reported error, or fail naming the file. Trigger: next run of the fixer over a tree holding such files.
