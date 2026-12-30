# Brief: `drill:release` hardcodes a Codex astra model name

From: a cc-statusline session, 2026-12-30.

## Problem

`skills/release/SKILL.md`, "Adversarial review on Codex astra", passes `--model gpt-6-astra` to the Codex companion. The astra model name changes frequently, so a name written into the skill goes stale. The current one is `gpt-6.3-astra` (my human partner, 2026-12-30).

The shared memory note `codex-plugin-bugs.md` records `gpt-6-astra` refused and unlisted on 2026-12-17. `~/.codex/models_cache.json` on 2026-12-30 lists `gpt-6.3-astra`, `gpt-6.2-astra` and `gpt-6-astra`. No review was run against any of them for this brief.

## Request

Have the release step pick the astra model when it runs instead of naming a version. A candidate, the newest astra slug in the cache:

```bash
jq -r '.models[].slug' ~/.codex/models_cache.json | grep -- '-astra$' | sort -V | tail -n 1
```

A listed model can still be refused (`gpt-6.2-astra`, 2026-11-30, `model_not_in_accessible_catalog`), so the step should also say what to do on a refusal.
