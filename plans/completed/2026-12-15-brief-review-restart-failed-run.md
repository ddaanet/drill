# Brief: `edify:review` says nothing about a review run that failed

From a devddaanet session, 2026-12-15. Proposed, not applied: edify is read-only from there.

## Gap

`skills/review/SKILL.md` ("The loop", "Where a fix goes") covers who takes a
fix. It does not cover a delegated `/code-review` run that missed its target or
never returned. Two cases happened in one session:

- A reviewer briefed in prose ("review commit X") ran `/code-review medium`
  with no sha argument, and the skill reviewed the working-tree diff and other
  commits. The reviewer then reviewed the two commits by hand and reported
  "no findings"; the main thread relayed that as the review.
- A reviewer's skill run forked into the background and had not returned when
  the reviewer ended; the reviewer reported its own checks as the result.

My human partner's correction: the main thread orchestrates, so a failed run is
restarted as a fresh reviewer; the cost of the failed call does not change the
decision that made it fail.

## Proposed text for "The loop"

- Brief the reviewer with the commit as the skill's argument
  (`code-review medium <full sha>`), not as prose.
- Tell it to check that its findings cite only files `git show --name-only
  <sha>` lists, and to wait for the skill's result before it reports.
- A run that fails either check, or never returns, is restarted by the main
  thread as a fresh reviewer. The same agent's own reading of the diff is not
  the loop's review.
