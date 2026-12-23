## Open decisions

- Add an `edify` row to `owned-projects.md` in the `ddaanet` memory tier, so other sessions know where to route findings about it? Suggested: yes, through the memory gate.

## Remaining

- `edify` first release: `cd /Users/david/code/edify && just release`. It adds the marketplace entry, after which old `edify` installs get the whole bundle on update. Trigger: my human partner names the release.
- `edify` release note on the GitHub release: updating an old `edify` install now installs the bundle (D-6 in `~/code/edify/docs/design.md`). Trigger: the first release.
- Marketplace README in `claude-plugins`: add the `edify` section; needs my human partner's go-ahead to edit that repo. Trigger: the first release.
- Markdown fixer: moving a list under a metadata block can leave a fence unclosed. With a fence left of the item's content column (`- x`, then an opener indented 1 and a closer indented 3), `_shift` in `lib/drill_markdown/list_fixes.py` moves the closer to column 5, so the block runs to end of file. v0.6.0 does the same. Trigger: the next change to list moving.
- Markdown fixer: `numbered_list_pattern` in `lib/drill_markdown/list_fixes.py` matches only `N.`, so an `N)` list gets no blank line inserted before it. Trigger: the next change to list handling.