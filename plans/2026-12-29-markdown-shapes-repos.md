# Markdown shapes in the sibling repositories

Companion to `plans/2026-12-29-markdown-fixer-cleanup.md` ("the plan"). It runs
the plan's ablation over the other repositories, and traces the `__init__`
defect. No source, test or sibling repository was changed.

## Result

- **The column fence reader is confirmed.** With or without tilde support, it
  gives the same output as today's reader on all 23721 files.
- **One cut must be withdrawn: `_is_deep`.** Without it, code indented four or
  more spaces gets bullets: 32 files, 8 paths, in 3 repositories.
- **The YAML prolog parser moves from "unclear" to observed.** Without it,
  valid frontmatter becomes invalid YAML: 6 files, 2 paths.
- **Wrapped spans move from "unclear" to observed**: 3 files, 3 paths.
- All the plan's cuts together change 33 files: the 32 of `_is_deep` and 1 of
  the emoji ranges, which the plan already keeps by default.

## Method and limits

Corpus: every distinct `.md` blob reachable from any ref of each repository, its
memory submodule and the shared `ddaanet` tier, less test fixtures, unreadable
files and any blob already in drill or its memory. A blob in several
repositories is counted once. The variants are the plan's, run against the
current fixer; three were added (`~~~` off, `+` off, `N)` off). The fence and
list-marker variants were checked on small inputs to be sure they switch
something off.

- Many files were committed after a formatter or the fixer had run, so raw LLM
  output is under-represented, as in the plan.
- `claude-code-system-prompts` is a third-party collection, not output from
  sessions here. Results that rest on it alone would be weak; none below do.
- Uncommitted files, unreachable objects and session transcripts were not read.
- Repositories absent from the public list of the `ddaanet` account, or without
  a remote, are treated as private: counts only.

## Counts per repository

"Changed" is the number of files today's fixer would modify.

| Repository | Files | Changed | Memory files | Changed |
|---|---|---|---|---|
| Emploi | 1350 | 55 | 51 | 0 |
| candidature | 369 | 13 | 78 | 1 |
| cc-statusline | 69 | 27 | 4 | 1 |
| cc-switch | 21 | 6 | - | - |
| claude-code-system-prompts | 6553 | 608 | - | - |
| claude-plugin-dev | 1618 | 127 | 63 | 56 |
| claude-plugins | 34 | 0 | 1 | 0 |
| craft | 234 | 31 | 14 | 14 |
| cwd-safety | 100 | 15 | 24 | 12 |
| ddaanet | 207 | 16 | - | - |
| `ddaanet` tier (shared memory) | - | - | 1744 | 317 |
| devddaanet | 963 | 202 | 104 | 14 |
| dvf-map | 291 | 85 | 16 | 12 |
| edify | 8 | 0 | - | - |
| emojipack | 32 | 0 | - | - |
| emojipack-old | 62 | 12 | - | - |
| fzf-utils | 1 | 0 | - | - |
| general | 5 | 0 | 18 | 0 |
| ghmem | 236 | 22 | 10 | 6 |
| gitlore | 3454 | 358 | 358 | 96 |
| gitmoji | 81 | 28 | 28 | 3 |
| handoff | 1976 | 201 | 200 | 59 |
| home | 269 | 89 | 64 | 0 |
| learnrust | 11 | 0 | - | - |
| micro-autofmt | 14 | 0 | - | - |
| micro-contrib | 167 | 6 | 189 | 78 |
| micro-craft | 33 | 0 | 4 | 3 |
| oklch-theme | 3 | 1 | - | - |
| onekeys | 54 | 2 | 23 | 8 |
| plugin-craft | 298 | 13 | 14 | 14 |
| prohibitions | 130 | 47 | 13 | 13 |
| pytest-md | 164 | 57 | - | - |
| sandbox-lies | 1089 | 408 | 24 | 24 |
| shell-gotchas | 447 | 38 | 22 | 19 |
| skills | 127 | 15 | 21 | 0 |
| tuick | 164 | 38 | - | - |

Total: 23721 files, 3270 changed. `freebox` has no markdown in its history.

## The plan's "unobserved" items

Files whose output changes when the item is switched off.

| Item | drill | Siblings | Verdict |
|---|---|---|---|
| Deep-fence pairing | 1 | 0 | Cut stands |
| `_find_closer_past_item` | 0 | 0 | Cut stands |
| Containers (column reader instead) | 1 | 0 | Cut stands |
| Backtick in an info string | 0 | 0 | Cut stands |
| Deep fence line in `iter_fence_state` | 0 | 0 | Cut stands |
| `find_block_ends`, `_shift` | 0 | 0 | Cut stands |
| Extra rules in `_breaks_paragraph` | 0 | 0 | Cut stands |
| Long runs: single spacing rule | 5 | 0 | Cut stands |
| `+` list markers | 0 | 0 | Cut stands: 227 files have such a line, none in a list the fixer moves |
| `N)` list markers | 0 | 0 | Cut stands: 59 files have such a line, same reason |
| Tilde fences | 1 | 0 | Kept by decision. 3 files have a `~~~` line |
| `_is_deep` | 0 | **32** (8 paths) | **Observed: keep** |
| Rare emoji ranges | 0 | 1 | One file in a private repository (Emploi). Keep, as the plan's default |

`_is_deep`: 28 files (5 paths) in `claude-code-system-prompts`, 2 (2 paths) in
`claude-plugin-dev`, 2 (1 path) in `handoff`. The shapes, all indented code or
terminal output:

```text
    FAIL: first message
    FAIL: second message

    [ -n "$a" ] || word
    [ -d "$a" ] || word
```

Sources for a test: `claude-plugin-dev`
`plans/2026-09-26-dist-copy-dogfood-launcher/reports/item-2-2-s2-red.md` and
`handoff` `plans/2026-08-05-checkpoint-root-via-updatedinput.md`. This is also a
spacing rule, so it fits the plan's principle: four spaces mean code.

## The plan's "unclear" items

| Item | drill | Siblings | Verdict |
|---|---|---|---|
| YAML prolog parser | 0 | **6** (2 paths) | **Observed: keep** |
| Wrapped spans | 2 lines | **3** (3 paths) | **Observed: keep** with the simple paragraph rule |
| `_is_introduced` | 0 | 0 | Remove |

- **YAML.** Both paths are in the shared tier. A `description: "…"` value holds
  an edge-spaced code span, and `fix_backtick_spaces` puts double quotes
  around it, inside a double-quoted string:
  ``description: "` M word` in the text"``. The plan expected only uppercase
  keys to need the parser; this is the better test input. Source:
  `preflight-excludes-memory-submodule.md`.
- **Wrapped spans.** In `handoff` and `sandbox-lies`. In two of the three, the
  text between two spans is quoted as if it were a span. In the third, an
  edge-spaced span is no longer quoted.

## The plan's "observed" items

| Item | drill | Siblings |
|---|---|---|
| `**Label:**` runs to bullets | 3139 | 425 (258 paths) |
| Moving the list under the labels | 446 | 6 (6 paths) |
| Edge-spaced spans quoted | 523 | 1801 (352 paths) |
| Emoji, `[TAG]` and `NOTE:` runs | 143 | 34 (19 paths) |
| of which `[TAG]` runs | 28 | 10 (5 paths) |
| of which `NOTE:` runs | 5 | **0** |
| Lettered sub-items | 17 | 15 (5 paths) |
| Fence markers in prose escaped | 62 | 124 (20 paths) |
| Outer fence lengthened | 80 | 39 (28 paths) |
| Blank line before a numbered list | 1786 | 1214 (327 paths) |
| `_is_mispaired` | 73 | 418 (166 paths) |
| Line bail-out | 34 | 41 (7 paths) |
| `_opens_inner_block` look-ahead | 46 | 9 (5 paths) |
| Lengthening for `python`, `yaml`, `diff` blocks | 6 | 2 (2 paths) |
| Read-back check | 22 | 1 |
| Dunder names in headings | 6 | **0** |
| Inner fence told by its column | 1 | 0 |
| Bullet and numbered lists kept apart | 1 | 0 |

The dunder rule never fires in the siblings. In drill it fires in 5 paths and
damages 3 of them. Dropping the rule is therefore an alternative to fixing it.
`NOTE:` runs do not fire either; their evidence stays drill's 3 paths.

## Changes to the plan's sequence

1. Step 1: use the `description:` line above for the YAML test.
2. Step 5: unchanged; wrapped spans stay.
3. Step 6: drop the step. `_is_deep` and the emoji ranges both stay.
4. Question 2 of the plan (is drill's history enough?) is answered for
   repositories: only `_is_deep` was misjudged.

## Regression history of the `__init__` defect

The claim: the first fixer had this defect, it was fixed with a test, the test
was lost, and review-invented inputs brought the behaviour back.

**What history shows: the defect is as old as the fixer and was never fixed in
a commit.** The first part of the claim holds, and one dunder test was indeed
dropped. No commit fixes, tests or reintroduces the path-in-a-span case.

- The rule is one regular expression, added in `49c1bb1a` (2025-12-24,
  `scripts/fix_markdown_structure.py`). Its text is unchanged in every later
  copy: `566aaedf` (`claudeutils`), `eb9694e4` (split into modules),
  `a989a52d` (`plugin/lib`), and today's `inline_fixes.py`.
- 74 committed versions of the fixer, on all refs, were loaded and run on
  ``### `src/x/__init__.py` ``. All 74 give ``### `src/x/`__init__`.py` ``.
  drill's history contains the `claudeutils` and `edify` history. No other
  repository under `/Users/david/code` has a Python, shell or JavaScript file
  with this rule.
- No committed test, on any ref, has a dunder name after other text in a span.

What was fixed and what was lost:

| Commit | Event |
|---|---|
| `49c1bb1a` 2025-12-24 | Rule added, already with a guard against double wrapping: a backtick directly before or after the name. `test_fix_dunder_references_idempotent` covers ``## Minimal `__init__.py` `` |
| `566aaedf` 2025-12-26 | The script's test file is deleted in the move to `claudeutils`. Four dunder tests become one; the idempotence test is the one that matters among the three lost |
| `e91ae073` 2026-02-09 | Fixture 13 covers it again: ``### Already wrapped: `__init__.py` `` |
| `068addfa` 2026-11-28 | Removes an unused second copy of the function. No change in behaviour |

So the double-wrapping defect is the likely one remembered: same name, same
symptom, guarded in the first commit, test lost two days later. Its guard looks
only at the neighbouring character, so a path before the name defeats it. If it
was ever seen unguarded, that was before the first commit, which git cannot
show; session transcripts from 2025-12 could.

A regression that does fit the described pattern exists, in another rule: the
line bail-out of `fix_backtick_spaces`.

| Commit | Event |
|---|---|
| `72e71894` 2026-01-05 | Bail-out added with the rule |
| `b66e2c56` 2026-12-02 | Removed as "redundant", for an invented input: a double-backtick span beside an edge-spaced one |
| `010d0cfb` 2026-12-02 | First repair of the regression, with a new test |
| `f0d7ba18` 2026-12-02 | Restored: over the history, the removal had changed 29 lines, all damaged. Test lines are now copied from real files |

This one was caught within the hour, by running the history. It supports the
plan's rule that a new case needs an observed input.

For the fix (plan step 2), the test input is the observed heading form above.
