# Brief: `drill:dispatch` names a hard context stop of 200k tokens

From: a gitlore session, 2026-12-25.

## Problem

`skills/dispatch/SKILL.md` says when to replace an agent that has already
returned (about 150k tokens, "Reuse agents across slices"). It gives no limit
at which a running agent stops mid-task and hands off, so a brief written from
the skill leaves the limit out or guesses one.

Both happened on one task in gitlore:

- A Sonnet implementer briefed with no limit ran to 311k tokens before my human
  partner noticed and asked for a handoff.
- Its successor was briefed with a guessed 120k. My human partner: "120k is too
  low for hard task break, 200 is better."

`references/cc-nested-subagent-spawning.md` already has the number ("The brief
sets a hard context stop at about 200k tokens"), but only for a delegate that
itself dispatches, and that reference is read only in that case.

## Request

In `skills/dispatch/SKILL.md`, state that the brief of any dispatch that could
run long sets a hard stop at 200k tokens of context, where the agent stops and
replies with a handoff: what is done, what remains, which tests fail.
"Writing the prompt" looks like the place, since the rule acts while the brief
is written.

Keep the 150k respawn threshold as it is, and make the difference between the
two readable: 150k decides whether a returned agent gets another slice, 200k
interrupts a running one.

## Follow-up, once released

Delete the memory note that carries the rule meanwhile, file and index line
together: `dispatch-hard-stop-200k.md` in the shared `ddaanet` memory tier.
