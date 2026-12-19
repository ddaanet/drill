## Brief: Edify becomes the umbrella, current plugin becomes drill

2026-11-20

### Decisions

- **Edify** is now the name of the whole Claude Code system, not of the current plugin. Category word, when one is needed: a *harness* (Fowler's outer/user harness). No stacked label ("learning outer harness"); the blog comes later.
- The current `edify` plugin (release, review, dispatch, ground, markdown, token-counting, agent `brainstorm-name`) is renamed **drill**.
- `ddaanet/edify` becomes a **meta-plugin**: a `plugin.json` with only `name`, `version`, `description` and a `dependencies` array (supported by Claude Code: <https://code.claude.com/docs/en/plugin-dependencies>). Its README tells the story. Each member plugin keeps its own repo and versioning, and can still be installed alone.
- Bundle members (all in the `ddaanet` marketplace, so no `allowCrossMarketplaceDependenciesOn` needed): `drill`, `handoff`, `gitlore`, `craft`, `shell-scripting`, `prohibitions`, `sandbox-lies`, `plugin-craft`, `onekeys`, `ghmem`.
- Excluded: `candidature` (independent, has its own memory system), `gitmoji` (agnostic), `ddaa*` (the claude.ai collection), `cwd-safety` (obsolete: agents no longer get confused by a cwd change).
- `autodrive-handoff` goes back to **handoff** (repo `ddaanet/handoff`). It will never be listed in the Anthropic directory, because it needs SessionStart hooks and prompt commands, so the reason for the rename no longer applies. Reverse the marketplace's `"renames": {"handoff": "autodrive-handoff"}` entry; `onekeys`' `h` default already points to `/handoff:handoff`.
- Edify is code-first. Listing `handoff` as a dependency settles its either-or with `ddaa-handoff`/`ddaa-passation`. Accepted.
- New skill **`drill:brief`**: the Claude Code side of briefs, i.e. the cross-project mailbox (an agent in project A writes a brief into project B's `inbox/`). The claude.ai producer `/brief` stays in ddaa.
- `preflight` stays in the ddaa collection (valuable in claude.ai too). `drill:release` gets its own preflight step.
- `onekeys` belongs: it is the hook version of "c means continue, h means handoff", replacing an always-on directive with a hook.
- `shell-scripting` belongs: its gotchas are partly memories, and shell is what you need to script procedures and hooks.
- `ghmem` belongs: it is the GitHub-import story. It needs more work.

### Story (README spine)

1. Session continuity: `handoff`, plus the flush step that makes memory reliable.
2. Versioned, shared memory: `gitlore`. `ghmem` is the side entrance (importing history you did not write).
3. Writing: `craft` for design docs, plans, tests.
4. Scripting: `shell-scripting`, the bridge from prose rules to mechanism.
5. Enforcement: `prohibitions`, `sandbox-lies`, `onekeys`, `drill` (dispatch, review, release). `plugin-craft` is the toolkit for building this layer.

Thesis: reliable memory lets lessons accumulate, and a lesson graduates according to its shape, not according to how often it is broken. A hook-shaped rule triggers on a specific tool input or output, so it becomes a hook (`prohibitions`, `sandbox-lies`, `onekeys`). A moment-shaped rule belongs to a situation that no single tool call reveals, so it becomes a skill whose description names the moment (`craft`, `drill`). Triggers are usually apparent from the first instances. A moment often is not, and takes several instances to identify: `dispatch` and `test-discipline` are examples. This is gitlore's graduation policy applied to the system itself.

### Constraints

- Renaming the GitHub repo `edify` → `drill` creates a redirect that dies as soon as a new `ddaanet/edify` repo is created. Update every reference first: marketplace entry, `.gitmodules`, the `edify-memory` submodule (→ `drill-memory`?), `bin/edify-*` script names, `~/.config/edify/config.toml`, and `docs/design.md`.
- Adding a dependency to edify later only reaches users after `claude plugin update edify` and `/reload-plugins`.
- In the marketplace, `README.md` and `marketplace.json` must stay in sync: add sections for `drill` and the `edify` meta-plugin.

### Open: what existing `edify` installs receive (second fork)

2026-12-17. A user who installed the current `edify` plugin runs
`claude plugin update edify` after the umbrella lands. The marketplace
`renames` map (`.claude-plugin/marketplace.json` in `ddaanet/claude-plugins`,
currently `autodrive-handoff` → `handoff`) redirects an old name to a new one.
It cannot be used for `edify` → `drill`, because `edify` stays listed as the
meta-plugin (stated in the task file; not probed against Claude Code). So the
same installed name changes meaning: it was the discipline skills, it becomes
the bundle.

What the user sees after the update:

- The skills now come from `drill`, pulled in as a dependency, so `/edify:release`
  becomes `/drill:release` (and likewise `review`, `dispatch`, `ground`,
  `markdown`, `token-counting`). The `edify:` names stop resolving whichever
  option is chosen.
- Under the bundle, they also get `handoff`, `gitlore`, `craft`,
  `shell-scripting`, `prohibitions`, `sandbox-lies`, `plugin-craft`, `onekeys`,
  `ghmem`. These bring hooks (`SessionStart`, prompt hooks), not only skills.

Options:

1. **Accept.** The update delivers the bundle and the `drill:` names. The
   README and the release note for the first umbrella version say so. Cost:
   anyone who wanted only the discipline skills gets hooks they did not ask for
   and must install `drill` alone and uninstall `edify`. Number of installs
   other than my human partner's: not known; check before deciding.
2. **Two-step.** Release a last `edify` version that keeps the skills and says,
   in its description and a `SessionStart` notice, that it is becoming the
   bundle and that `drill` is the plugin to install for the skills alone. Ship
   the meta-plugin in a later version, after `drill` exists in the marketplace.
   Cost: one more release of a plugin about to be replaced, and the notice only
   reaches users who update in between.
3. **Name the bundle differently.** Add `"edify": "drill"` to `renames`, valid
   because `edify` is no longer listed, and give the meta-plugin another plugin
   name. Existing installs move to `drill` with only the skills. Contradicts the
   decision that Edify is the plugin name of the whole system; listed because it
   is the one option that avoids the silent change.

Decided 2026-12-17 by my human partner: option 1. Existing installs receive the
bundle; the README and the first umbrella release note say so.

### Progress, 2026-12-17

Done: the plugin is `drill` in this repo (commits through 54beae1b, docs/design.md
D-7); released as v0.6.0; the marketplace entry `edify` renamed `drill` and
bumped to 0.6.0 (marketplace repo `ddaanet/plugins`, checkout
`~/code/claude-plugins`; its entry still points at `ddaanet/edify.git`, which
GitHub redirects); the GitHub repo renamed `ddaanet/edify` to `ddaanet/drill`
and `origin` repointed.

Next, in this order:

1. End the session, move the checkout `~/code/edify` to `~/code/drill`, restart
   there. Check afterwards what names the old path: Claude Code's per-project
   state, `.claude/settings.json`, the `dist/plugin` note in session hooks,
   siblings' additional directories (none verified).
2. Update every reference to `ddaanet/edify` and `edify:` before any new
   `ddaanet/edify` exists (creating it kills the redirect): the marketplace
   entry `url` and `repository`, `plugin.json` `repository` (needs a release),
   the marketplace README and `CLAUDE.md` edify sections (stale), the sibling
   repos (`ddaanet/edify` in claude-plugins, craft, cwd-safety, Emploi, ghmem,
   gitmoji, micro-craft, prohibitions; `edify:` skill names in about twenty),
   and the memory tier (`edify:release`, `edify:review`, `edify:dispatch` in
   `memory/ddaanet/shared-claude.md`, `MEMORY.md` files and
   `owned-projects.md`, whose edify row becomes drill), through the memory repo.
3. Create `ddaanet/edify`, the meta-plugin: `plugin.json` with name, version,
   description and `dependencies`; a README with the story; list it in the
   marketplace as `edify`; its release makes existing `edify` installs receive
   the bundle (decided above).

Step 2 status, 2026-12-18: references edited, uncommitted, in `claude-plugins`
(marketplace entry `url` and `repository`, `CLAUDE.md` row, README section),
`craft` and `sandbox-lies` (a `drill:dispatch` name in a shipped reference, with
a release brief in each inbox), `claude-plugin-dev` (`TODO.md`) and the memory
tier (`edify:` skill names, `owned-projects.md` row). `Emploi` has a brief.
Still `ddaanet/edify`: `plugin.json` `repository` in this repo. Left as history:
`edify _recall`/`edify validate` examples in craft, hybrid-repo discussion in
claude-plugin-dev docs.

Until step 3 lands, `claude plugin update edify` finds no `edify` entry in the
marketplace.

### Rejected approaches

- "Software factory": now means a throughput pipeline with no human review (StrongDM, Factory.ai). It is the opposite of an operator-centric harness.
- Plugin names: `foreman` (at least six Claude Code plugins already use it, all meaning a fleet control plane), `kata` (taken by a spec-driven development framework, i.e. the pipeline edify removed), `lead-craft` (`-craft` means markdown-only guidance, and drill ships procedures and scripts), `rote` (implies not thinking). `regimen` was the fallback. `drill`'s petrol association was judged weak next to `/drill:release`.
- The marketplace itself as the umbrella: it also holds non-system plugins.
- Version pins in the meta-plugin: ceremony. Track latest.
- Python, Rust or other language plugins in the bundle: per-project choices, so they stay out. Don't fix a naming suffix (`-scripting`, `-coding`…) until a second language plugin exists.

### Additional context

- Open, not decided: `markdown` and `token-counting` aren't orchestrator disciplines and could move out of drill (to plugin-craft or a tools plugin). Two options for drill's preflight step: copy the check (recommended, narrower than the general skill), or point to `ddaa:preflight` when it is installed.
- `cwd-safety`: retiring it falls under the `removing-cleanly` skill (craft), i.e. a final release explaining the retirement before archiving.
- Stale things found in `ddaanet/claude-plugins`: the README's edify section still describes the removed pipeline, `edify-cli` and the uv hook. The CLAUDE.md "Plugin Ecosystem" table points edify at the archived `ddaanet/edify-plugin` and `../claudeutils`. Candidature's `marketplace.json` description says Notion storage, but its README says local markdown files.
- Same pattern possible later: a gotchas skill plus a linter feedback hook per language (shellcheck → ruff/mypy → clippy).
