## Brief: Edify becomes the umbrella, current plugin becomes drill

2026-11-20

The umbrella's design (name, members, story, existing installs, rejected
alternatives) is `docs/design.md` in `ddaanet/edify`. This file holds the rename
plan and the drill-side items.

### Decisions on the drill side

- New skill **`drill:brief`**: the Claude Code side of briefs, i.e. the cross-project mailbox (an agent in project A writes a brief into project B's `inbox/`). The claude.ai producer `/brief` stays in ddaa.
- `preflight` stays in the ddaa collection (valuable in claude.ai too). `drill:release` gets its own preflight step.

### Constraints

- Renaming the GitHub repo `edify` → `drill` creates a redirect that dies as soon as a new `ddaanet/edify` repo is created. Update every reference first: marketplace entry, `.gitmodules`, the `edify-memory` submodule (→ `drill-memory`?), `bin/edify-*` script names, `~/.config/edify/config.toml`, and `docs/design.md`.
- In the marketplace, `README.md` and `marketplace.json` must stay in sync: add sections for `drill` and the `edify` meta-plugin.

### Progress, 2026-12-19

Done: the plugin is `drill` in this repo (commits through 54beae1b, docs/design.md
D-7); released as v0.6.0; the marketplace entry `edify` renamed `drill` and
bumped to 0.6.0 (marketplace repo `ddaanet/plugins`, checkout
`~/code/claude-plugins`); the GitHub repo renamed `ddaanet/edify` to `ddaanet/drill`
and `origin` repointed; the checkout moved to `~/code/drill`; the memory repo
renamed `ddaanet/drill-memory`.

Next, in this order:

1. Update every reference to `ddaanet/edify` and `edify:` before any new
   `ddaanet/edify` exists (creating it kills the redirect): the marketplace
   entry `url` and `repository`, `plugin.json` `repository` (needs a release),
   the marketplace README and `CLAUDE.md` edify sections (stale), the sibling
   repos (`ddaanet/edify` in claude-plugins, craft, cwd-safety, Emploi, ghmem,
   gitmoji, micro-craft, prohibitions; `edify:` skill names in about twenty),
   and the memory tier (`edify:release`, `edify:review`, `edify:dispatch` in
   `memory/ddaanet/shared-claude.md`, `MEMORY.md` files and
   `owned-projects.md`, whose edify row becomes drill), through the memory repo.
2. Create `ddaanet/edify`, the meta-plugin: `plugin.json` with name, version,
   description and `dependencies`; a README with the story; list it in the
   marketplace as `edify`; its release makes existing `edify` installs receive
   the bundle (D-6 in edify's design).

Step 1 status, 2026-12-19: references updated in `claude-plugins` (marketplace
entry `url` and `repository`, `CLAUDE.md` row, README section; pushed), in the
memory tier (`edify:` skill names, `owned-projects.md` row; pushed),
and, uncommitted in their own trees, in `craft` and `sandbox-lies` (a
`drill:dispatch` name in a shipped reference, with a release brief in each
inbox) and `claude-plugin-dev` (`TODO.md`). `Emploi` has a brief. `cwd-safety`,
`ghmem`, `gitmoji`, `micro-craft` and `prohibitions` held no tracked reference
on 2026-12-18. `plugin.json` `repository` in this repo reads
`ddaanet/drill`, released in v0.6.1.
Left as history: `edify _recall`/`edify validate` examples in craft,
hybrid-repo discussion in claude-plugin-dev docs.

Until step 2 lands, `claude plugin update edify` finds no `edify` entry in the
marketplace.

Step 2 status, 2026-12-23: `ddaanet/edify` created, public, with `plugin.json`
(version 0.7.0, above every release under that name), README and licence on
`main`. Left: the claude-plugin-dev toolkit, the first release, the marketplace
entry and README section.

### Rejected approaches

- Plugin names: `foreman` (at least six Claude Code plugins already use it, all meaning a fleet control plane), `kata` (taken by a spec-driven development framework, i.e. the pipeline edify removed), `lead-craft` (`-craft` means markdown-only guidance, and drill ships procedures and scripts), `rote` (implies not thinking). `regimen` was the fallback. `drill`'s petrol association was judged weak next to `/drill:release`.

### Additional context

- Open, not decided: `markdown` and `token-counting` aren't orchestrator disciplines and could move out of drill (to plugin-craft or a tools plugin). Two options for drill's preflight step: copy the check (recommended, narrower than the general skill), or point to `ddaa:preflight` when it is installed.
- `cwd-safety`: retiring it falls under the `removing-cleanly` skill (craft), i.e. a final release explaining the retirement before archiving.
- Stale things found in `ddaanet/claude-plugins`: the README's edify section still describes the removed pipeline, `edify-cli` and the uv hook. The CLAUDE.md "Plugin Ecosystem" table points edify at the archived `ddaanet/edify-plugin` and `../claudeutils`. Candidature's `marketplace.json` description says Notion storage, but its README says local markdown files.
