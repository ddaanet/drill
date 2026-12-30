# Markdown fixer cleanup: evaluation

Scope: keep what LLMs have been observed to produce, drop the rest. Spacing is
the preferred disambiguation hint. Evaluation only: no source, test or doc was
changed.

## Result

- The seven rewrite rules are all observed. The machinery around them, mostly
  CommonMark container and deep-fence reading, is mostly not.
- A 36-line fence reader based on columns gives the same output as the 539
  lines of `fences.py` and `fence_lines.py` on all but 1 of 9287 markdown files
  from the history. The one difference is a longer fence around a Python block,
  which is harmless.
- All proposed code cuts together change 6 of the 9287 files, in 3 paths. All
  three paths are documents about the fixers or about fence parsing.
- Two rules have no test that fails when they are switched off: numbered-list
  spacing, one of the two most used rules, and the YAML prolog protection.
- One observed input is damaged today: a dunder name inside a code span in a
  heading (see "Defect found").

## Method and its limits

1. Corpus: every distinct `.md` blob reachable from any ref (9344), less the
   test fixtures and unreadable files: 9287. The 160 blobs of the `memory`
   submodule were run separately for the main variants.
2. Ablation: on a copy under `$TMPDIR`, one rule or branch was switched off at a
   time, and the output compared with today's. "0 files" means that switching
   the branch off changed nothing in the corpus.
3. Control: the same switches were run against a copy of the test suite. All
   but two made tests fail, so a "0 files" result is not a dead switch. For
   those two (`fix_numbered_list_spacing`, the YAML parser) the switch was shown
   to work another way.
4. History: commit bodies, the early plans (`plans/markdown/*`, read from git),
   `TODO.md` history, fixture origins.

Limits:

- **"Unobserved" rests on absence of evidence.** It means no case in this
  repository's history and no record of one. Session transcripts and other
  repositories were not searched.
- Many files were committed after `just format` had run the fixer, so the corpus
  under-represents raw LLM output. This matters most for the rules that fire
  rarely, and little for the protective branches.
- `plans/markdown/requirements.md` (2026-02) says of fixtures 01 to 16:
  "Current fixtures are synthetic; no captured real output". A fixture is not
  evidence by itself.
- Commits from 2026-11-28 on mostly cite "release review" or "medium review
  finding", not a file. Several state "output is unchanged on every markdown
  blob in the history" (`09105ec0`, `58fda84a`, `dc316c5b`).

## Rules: code

"Files" is the number of corpus files whose output changes when the item is
switched off; "paths" is the number of distinct file names.

### Observed: keep

| Item | Evidence |
|---|---|
| `**Label:**` runs to bullets | 3139 files, 1686 paths; first script `49c1bb1a` |
| Moving the list under the labels | 446 files, 188 paths |
| Blank line before a numbered list | 1786 files; a label directly followed by a numbered list in 397 paths |
| Emoji-prefixed runs | most of 143 files, 91 paths (all prefix kinds) |
| `[TAG]` runs | 28 files, 6 paths, such as `[RULE:T1]` lines in `plans/DESIGN_MODULE_SYSTEM.md` |
| `NOTE:` runs | 5 files, 3 paths, such as `IN:` / `OUT:` and `C1:` lines |
| Lettered sub-items | 17 files, 7 paths, such as `plans/worktree-skill/design.md` |
| Dunder names in headings | 6 files, 5 paths; damages 3 of the 5 (see below) |
| Edge-spaced spans quoted | 523 files, 220 paths, such as `` `"## "` `` and `` `" M memory"` `` |
| Line bail-out in `fix_backtick_spaces` | 34 files, 17 paths; `f0d7ba18`: removing it damaged 29 lines |
| `_is_mispaired` (spacing against outside text) | 73 files, 51 paths; `1573b32d` |
| Fence markers in prose escaped | 62 files, 24 paths, nearly all plans about the fixer |
| Long-run spans kept | 35 files, 12 paths, such as `verify-orchestrate.md` |
| Read-back check in `_escape_outside_spans` | 22 files, 8 paths: agents wrote a four-tick opener closed by one tick |
| Outer fence lengthened | 80 files, 12 paths; `5e6284cc` counted 61 malformed blocks |
| Lengthening for `python`, `yaml`, `diff` blocks, not only `markdown` | 6 files, 4 paths |
| `_opens_inner_block` look-ahead | 46 files, 4 paths, such as `skills/plan-tdd/SKILL.md` |
| Inner fence told by its column (`_find_nesting_end`) | 1 file: `segmentation-bugs-analysis.md` |
| Bullet and numbered lists kept apart in a move | 1 file |

The prose, table, quote and tree-diagram exclusions in `_extract_prefix` are
also observed: `plans/markdown/root-cause-analysis.md`
records 27 corrupted files with diffs.

### Unobserved: remove or simplify

| Item | Files | Lines | What could regress |
|---|---|---|---|
| Deep-fence pairing: `_pair_deep_fences`, `_flush_deep_fences`, `_containers_closed_by`, `_pairing_key` | 1 | 96 | None in the corpus once a fence at any column is a fence. The 1 file (fences in a Python docstring) is handled by columns |
| `_find_closer_past_item`, `_opens_block` | 0 | 44 | Heredoc body at column 0 in a list step. The column reader keeps this right without them |
| Containers: `Container`, `_match_containers`, most of `read_line` | 0 | most of `fence_lines.py` (277) | An unclosed fence in a list item freezes text to the next closer in its column, not to the item's end |
| `read_opener`: backtick in an info string | 0 | 22 | A `bash title=` opener with ticks is read as text, so its code is rewritten |
| Tilde fences (see question 1: default is to keep) | 1 | small | Content of a `~~~` block is rewritten as prose. The corpus has one `~~~` line, in the fixer's own corpus document |
| Deep fence line as indented code in `iter_fence_state` | 0 | about 8 | An unpaired indented fence line |
| `find_block_ends`, `_shift`, the `block_ends` plumbing | 0 | 16 + 7 + about 6 | A heredoc body left of the moved item is not shifted, and ends the move |
| HTML, setext, thematic-break and "ordered item not at 1" rules in `_breaks_paragraph` | 0 | about 35 of 43 | Mispaired spans across those boundaries |
| `+` and `N)` markers in `_is_list_item` | 0 | 2 | Such a list is not moved. All `N)` lines in the corpus are wrapped prose |
| `_is_deep` in the list fixers | 0 | 3 + 2 uses | Runs indented four spaces become bullets |
| Hand-picked emoji ranges (`⌛ ⏳ ⭐ ⬆`), flags | 0 | about 15 | Status lines with those emoji stay unbulleted |

The history of deep runs supports removal: `54beae1b` deleted about 200 lines of
"list-item look-back whose rounds kept producing regressions". The same review
loop built the deep-fence pairing.

### Unclear

- **YAML prolog parser** (about 40 lines). The input is common (frontmatter) and
  the 2026-01 damage was real. Since prefixes must be uppercase, switching it
  off changes 0 files: only keys such as `NAME:` still need it. Keep: it is
  cheap and the damage would be severe. Give it a test that fails without it.
- **`_is_introduced`** (4 lines and a branch). 0 files, but fixture 01 and two
  test cases depend on it. Removable; whether a real document needed it is not
  recorded.
- **Spans wrapped across lines** (`split_wrapped_spans`, `_paragraphs`,
  `map_outside_wrapped`: 79 lines with `_breaks_paragraph`). Two lines in the
  corpus change without it, one for better and one for worse. The 2026-11
  `TODO.md` lists it as mangled, from a pipeline test that failed. `rumdl`
  reflow wraps spans in this toolchain, so keep it with the simplified paragraph
  rule.
- **Quoted fences** (`> ` prefix). Three paths. Keep: the column reader treats
  `>` as part of the prefix at no cost.

## Where spacing can replace logic

1. **Fences: the column decides.** A bare fence closes the block if it is in the
   opener's column and at least as long. Lists, nesting and docstrings then need
   no container model. This replaces about 430 lines.
   Prototype behaviour on the hard cases: a heredoc at column 0, a fence pair at
   four spaces and an indented traceback all come out right.
   Cost: a closer 1 to 3 columns off its opener no longer closes. The corpus has
   no case where this changes the output.
2. **Long runs: one spacing rule.** A pair of runs of three or more is a span if
   its content is tight at both edges, or has a space at both edges and holds a
   backtick. Otherwise the runs are markers. This drops the "alphanumeric
   follows" test and the special rule for runs of exactly three, about 10 of 24
   lines in `_is_long_run_span`. It changes 5 files in 2 paths: `TODO.md` lines
   that describe the fixer's own bugs, and one line of
   `plans/markdown/test-corpus.md` that becomes correct.
   Cost: two bare markers with a code span between them, spaced, would read as
   one span. The corpus has no such line.
3. `_is_mispaired` and the line bail-out already work by spacing. No change.

## Tests

371 test cases in the `test_markdown_*` files. With every proposed cut applied,
77 cases fail: 21 functions fail entirely (261 lines) and 13 partly.

### Unobserved: remove with their code

- `test_markdown_parsing_fences_in_lists.py` (317 lines): deep closers, ended
  items, backtick in info string, later-fence table. Every case is an invented
  minimal input from a review. Some still pass under the column reader, but
  their subject is gone. Keep `test_fence_on_list_marker_line_opens_a_block`,
  one heredoc case and the unclosed `markdown` block.
- `test_markdown_parsing_fences.py` (253 lines): tilde cases, indentation
  limits, indented-pair tables. The linear-time test counts calls to a removed
  helper; the reader is linear because it jumps past each block. Keep one timing
  case for the nesting repair (`unpaired_until`), the repaired-block test, and a
  fence in a nested list item.
- `test_markdown_inline.py`: HTML, setext, thematic break, "ordered item not at
  one". Reduce the long-run tables to the spacing rule. In
  `leaves_a_run_no_wrapper_can_hold`, replace the invented lines with the
  observed one from `START.md` (four ticks, `markdown`, one tick).
- `test_markdown_list.py`: `+` and `N)` markers, `markdown` block under a moved
  item, heredoc shift, four-space runs, fence after a closed one in a `markdown`
  block.
- Fixtures 17 (unless tildes stay), 30 and 32, and the rare-emoji part of 31. Fixture 20: keep only
  as a pass-through if wanted.

### Observed: keep

- The `leaves_nested_backticks` table and
  `skips_a_line_with_a_spaced_backtick_run`: lines copied from real files.
- `keeps_consecutive_blocks_apart` and `nests_bare_and_labelled_blocks`: they
  guard the repair that `5e6284cc` found changing 766 blocks, 61 of them really
  malformed. Drop the cases for quoted fences
  and `_is_introduced` if that goes.
- Prefix exclusions in `test_markdown_parsing.py`; fixtures 14, 15, 16, 21
  to 25, 28 and 34.

### Redundant

| Tests | Duplicate of | Lines |
|---|---|---|
| `test_markdown_fixtures.py`: four tests of the fixture loader | nothing of the product; one writes into the fixture directory | 66 |
| `test_markdown_parsing.py`: tests 18 and 19 | same inputs in `test_markdown_block.py` | 54 |
| `test_markdown_inline.py`: python, yaml and bare fence protection | tests 9, 11, 12 in `test_markdown_parsing.py`, fixture 15 | 46 |
| `test_markdown_core.py`: import, dunder, metadata, warning | fixtures 13, 14, 15 | 32 |
| `test_markdown_list.py`: check mark, cross, plain text, YAML integration | the mixed-emoji test, fixture 15; the YAML one cannot fail | 50 |
| `test_markdown_inline.py`: marker pair, escaped markers, lazy quote, setext, ordered item | fixtures 28, 29, 30 | 24 |

Also: fixtures 03, 05, 06, 08, 09, 11 and 12 are synthetic pass-through pages.
One page holding a sample of each would do. The nine
`preserves_*_backtick*` and count tests in `test_markdown_inline.py` fit in one
table.

### Missing

- **Numbered-list spacing**: all 371 cases pass with the rule switched off.
  `test_process_lines_fixes_numbered_list_spacing` in fact tests list moving.
- **YAML prolog**: all 371 pass with the parser switched off. Its four tests use
  lowercase keys that no fixer touches.

## Defect found

`fix_dunder_references` ignores code spans. A heading such as
``### `src/claudeutils/recall/__init__.py` `` becomes
``### `src/claudeutils/recall/`__init__`.py` ``, which breaks the span. Three of
the five corpus paths where the rule fires have this form. Applying the rule
only outside spans (`map_spans` exists) fixes it in one or two lines.

## The two untracked defects

- **A moved list can leave a fence unclosed (`_shift`).** The cleanup removes
  `_shift`, but not the defect. With `- x`, an opener indented 1 and a closer
  indented 3, the plain line shift still puts the closer two columns past the
  opener. Under the column reader that pair is already unmatched before the
  move, so text after it stays unfixed, though not damaged further. No such
  input is in the corpus. Fences correctly placed under a moved item are
  observed (3 paths) and move correctly without `_shift`.
- **`numbered_list_pattern` ignores `N)`.** The pattern stays, since `N.` spacing
  is observed. The cleanup removes `N)` from the list mover and the container
  reader, so the fixers then agree that `N)` is not a list marker they act on.
  The corpus has no `N)` list.

## Revisions after the surveys (override the text above and below)

Surveys: `2026-12-29-markdown-shapes-sessions.md` and
`2026-12-29-markdown-shapes-repos.md`. My human partner accepted these.

- Keep `_is_deep`, the YAML prolog parser, wrapped spans, the emoji ranges,
  tildes, the column-0 heredoc test and the `NOTE:` rule. Step 6 is dropped.
- Cut `_is_introduced` (step 5).
- Step 1's YAML test uses an edge-spaced span in a quoted `description:`, not an
  uppercase key.
- Step 2 drops the dunder heading rule, with its tests and docs, instead of
  fixing it.

## Recommended sequence

Each step is one commit with its tests. After each, compare output over the
history corpus, and list every changed line in the commit body.

1. **Tests that can fail.** Add one for numbered-list spacing and one for the
   YAML prolog with an uppercase key. Delete the redundant tests above (about
   270 lines).
2. **Dunder defect.** Apply the rule outside code spans, with a corpus line as
   the test.
3. **Column fence reader.** Replace `fences.py` and `fence_lines.py` with one
   module: the reader, `Segment`, the YAML parser, `strip_quote`. Drop the
   `containers` parameters in `parsing.py` and `block_fixes.py`. Replace the two
   fence test files with one table of observed shapes. This is the bulk of the
   gain: about 430 lines of code and most of 570 lines of tests.
4. **List mover.** Remove `block_ends`, `_shift`, `find_block_ends`, `+` and
   `N)`, with their tests.
5. **Span rules.** Use the single spacing rule for long runs, and reduce
   `_breaks_paragraph` to blank line, list item, heading and table row. Remove
   about 45 lines and their tests.
6. **Optional, small.** Rare emoji ranges and `_is_deep` (about 20 lines). Both
   are cheap to keep, and rare emoji are plausible LLM output, so the default is
   to leave the emoji ranges and remove only `_is_deep`.
7. **Docs.** Bring the docstrings, `skills/markdown/SKILL.md` and
   `docs/design.md` in line. Record the scope rule as a decision: a new case
   needs an observed input, cited in the test. Without it, reviews will add the
   edge cases back.

Steps 3 to 5 depend on each other only through imports. Step 3 can ship alone.

## Questions for my human partner

1. **Do LLMs you work with write `~~~` fences?** The corpus has none. Dropping
   them means the content of such a block is rewritten as prose, which is
   damage and not a missed fix. Default: keep tildes in the column reader, with an
   exclusion for traceback carets (`~~~^^^`). That costs about one line. Tried
   on the prototype: 5 files differ from today's output, in 2 paths, and the
   Python block above no longer changes.
2. **Is this repository's history enough evidence?** Default: yes. The
   alternative is to run the same comparison over session transcripts or your
   other repositories before step 3.
3. **Do you recall a real case behind heredoc bodies at column 0 inside a list
   step?** The commits cite only reviews. The default keeps one test, because
   the column reader handles it at no cost.
