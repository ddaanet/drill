## Open decisions

- Add a `LICENSE` file: `plugin.json` and the README say MIT but none ships; it would be a new path in `dist.include`. Default: not in this release.

## Remaining

- Umbrella rename: plan and constraints in `inbox/brief-edify-umbrella-rename.md`. First open fork, put to my human partner on 2026-12-04 and unanswered: do `markdown` and `token-counting` stay in `drill` (default, renamed `drill-markdown` and `drill-count-tokens`, key in `~/.config/drill/config.toml`) or move out first. Next fork: existing `edify` installs would receive the whole bundle, since `renames` cannot redirect a name still listed. The `handoff` plugin rename the meta-plugin waited on has landed (`autodrive-handoff` is now `handoff`).
- Old `handoff` plugin name: `skills/release/SKILL.md` still types `/autodrive-handoff:handoff` and `/autodrive-handoff:precompact`, which do not resolve under the renamed plugin. Detail in `inbox/2026-12-09-brief-handoff-plugin-renamed.md`. Trigger: next release.
- Fence under a moved item: `fix_metadata_blocks` in `lib/edify_markdown/list_fixes.py` shifts the list after a metadata block but not a fenced block under one of its items, which is a protected segment, so the fence can fall outside the item and the items after it stay put. Trigger: next change to the list fixers.
- Warning lines in a list item: `fix_warning_lines` in `lib/edify_markdown/list_fixes.py` rewrites a `✅` run inside a list item at column 0, as `fix_metadata_blocks` does. Trigger: the metadata-lines fix landing.
- Three-tick spans holding backticks: `escape_inline_backticks` in `lib/edify_markdown/inline_fixes.py` still rewrites a valid span, ```` Show ``` `` ``` here. ````, because of its fence-marker heuristic. Trigger: next change to the inline fixers.
- Quoting of indented quoted lines: `fix_backtick_spaces` in `lib/edify_markdown/list_fixes.py` adds `"` inside a backticked line quoted with its indentation, which changes the quoted text. Cases: blobs `c8692db5` (line 107) and `e59e6363` (line 65). Trigger: next change to the list fixers.
- Non-UTF-8 input: `bin/edify-markdown` stops with a `UnicodeDecodeError` traceback at the first non-UTF-8 path on stdin and skips the rest (seen on 125 AppleDouble `._*.md` and micro buffer files under `/Users/david/code`, both `main` and `dev`). Decide: skip with a reported error, or fail naming the file. Trigger: next run of the fixer over a tree holding such files.
