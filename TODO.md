## Open decisions

- Add a `LICENSE` file: `plugin.json` and the README say MIT but none ships; it would be a new path in `dist.include`. Default: not in this release.

## Remaining

- Umbrella rename: plan and constraints in `plans/brief-edify-umbrella-rename.md`. First open fork, put to my human partner on 2026-12-04 and unanswered: do `markdown` and `token-counting` stay in `drill` (default, renamed `drill-markdown` and `drill-count-tokens`, key in `~/.config/drill/config.toml`) or move out first. Next fork: existing `edify` installs would receive the whole bundle, since `renames` cannot redirect a name still listed. The `handoff` plugin rename the meta-plugin waited on has landed (`autodrive-handoff` is now `handoff`).
- Old `handoff` plugin name: `skills/release/SKILL.md` still types `/autodrive-handoff:handoff` and `/autodrive-handoff:precompact`, which do not resolve under the renamed plugin. Detail in `plans/2026-12-09-brief-handoff-plugin-renamed.md`; the SKILL.md lines are 118 and 121. Trigger: next release.
- New edify content in `owned-projects.md`: when content is committed under `skills/requirements/` or `agents/guides/` (both empty), add it to the edify row's `Ships` column in `memory/ddaanet/owned-projects.md`. Detail in `plans/2026-12-11-brief-owned-projects-row.md`. Trigger: the first commit under either directory.
- Fence shift ends mid-fence: `fix_metadata_segments` in `lib/edify_markdown/list_fixes.py` ends the shift of a moved list at a line inside a fenced block indented less than the list's first item, so the fence's tail stays put (reported by the implementer, not probed). Trigger: next change to the list fixers.
- Quoting of indented quoted lines: `fix_backtick_spaces` in `lib/edify_markdown/list_fixes.py` adds `"` inside a backticked line quoted with its indentation, which changes the quoted text. Cases: blobs `c8692db5` (line 107) and `e59e6363` (line 65). Trigger: next change to the list fixers.
- Non-UTF-8 input: `bin/edify-markdown` stops with a `UnicodeDecodeError` traceback at the first non-UTF-8 path on stdin and skips the rest (seen on 125 AppleDouble `._*.md` and micro buffer files under `/Users/david/code`, both `main` and `dev`). Decide: skip with a reported error, or fail naming the file. Trigger: next run of the fixer over a tree holding such files.
