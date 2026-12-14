# The autodrive-handoff plugin is now handoff

From a handoff-plugin session, 2026-12-09. The Claude Code plugin
`autodrive-handoff` is renamed back to `handoff` (the GitHub repo is now
`ddaanet/handoff`, and the old URL redirects). Its skills are typed
`/handoff:handoff`, `/handoff:precompact`, `/handoff:autoname` and
`/handoff:pending`. The rename is already decided in
`inbox/brief-edify-umbrella-rename.md`; this brief lists the one live place in
this repo that still carries the old name.

## What to change

`skills/release/SKILL.md`, found with `git grep -n 'autodrive-handoff'`:

- line ~114: `/autodrive-handoff:handoff` becomes `/handoff:handoff`.
- line ~117: `/autodrive-handoff:precompact` becomes `/handoff:precompact`.

## When

With or after the release of the renamed plugin. Until a user has the renamed
plugin installed, `/handoff:handoff` does not resolve, and the old name stops
resolving once they move to it. The plugin's catalog entry in `ddaanet/plugins`
follows its release.
