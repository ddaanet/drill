# Markdown shapes in session transcripts

Companion to `plans/2026-12-29-markdown-fixer-cleanup.md` ("the plan"). It
runs the plan's comparison on markdown taken from session transcripts, which is
what the model wrote before any fixer ran. No source, test or plan was changed.

Every example is masked: words are `x`, digits are `1`. Only the syntax is real.

## Result

- **The plan's main cut holds.** With the column fence reader, the simplified
  paragraph rule and the list-mover cuts, and with `_is_deep`, the emoji ranges
  and `_is_introduced` kept, no unit outside the fixer topic changes (0 of
  52300). 18 units about the fixer change.
- **Three classifications move to observed:** `_is_deep`, the YAML prolog
  parser, and spans wrapped across lines. Removing any of them damages text
  that has nothing to do with the fixer.
- **`_is_introduced`** has one observed case, in this fixer's own repositories.
- **Column-0 heredoc in a list step: no occurrence.** The plan's question 3 has
  no supporting case here either.
- **Spacing against the outside text (`_is_mispaired`) is confirmed as the key
  hint:** 77 units outside the fixer topic, in 11 projects, are damaged without
  it.

## What was searched

All `.jsonl` files under `~/.claude/projects`, read by script.

| Item | Count |
|---|---|
| Transcript files | 9294, of which 5737 subagent |
| Bytes | 7.07 GB |
| Project directories holding a transcript | 539 (452 gave at least one unit) |
| Entry dates | 2025-12-21 to 2026-12-29 |
| Distinct units after removing duplicates | 53829 |

| Kind of unit | Distinct | Characters |
|---|---|---|
| Assistant text blocks | 38523 | 27.0 M |
| `.md` content in `Write` | 3020 | 17.9 M |
| Subagent prompts written by the model | 4206 | 10.4 M |
| `.md` content in a quoted Bash heredoc | 2202 | 5.8 M |
| `new_string` of `.md` edits | 5878 | 3.1 M |

Prompts and heredocs were added to the two kinds asked for, because both are
raw model markdown.

Today's fixer changes 4216 of the 53829 units.

**Skipped:** 21394 synthetic entries, 2381 duplicate texts, 5 writes to fixture
paths, 41 `.md` heredocs with an unquoted delimiter (the shell alters their
backticks), and `.md` files written by other means (`sed`, scripts, `echo`).
User text and tool results were not used.

**Fixer topic.** 1529 units mention backticks, fences, CommonMark or the
fixer's modules. They are counted apart, because they hold inputs invented in
reviews. "Outside" below means the other 52300. The filter is a word match, so
an invented input that names none of those words lands outside. Where that
matters, the source is stated: "own" means a project directory whose name
contains `drill`, `claudeutils` or `edify`.

## Method and limits

The harness is the plan's own (`/tmp/claude-1000/ev/abl.py`), with the loader
changed to read these units. Its library copy is identical to today's
`lib/drill_markdown/`. Each switch was run over all units, and the output
compared with today's. "0" means the switch changed nothing.

- The switches were not run again against the test suite. The plan did that.
- An `Edit` fragment has no context, so an unclosed fence there means little.
- A `Write` can repeat text that was read from a file already fixed.
- Worktrees count as separate projects, so project counts are upper bounds.
- Changes were judged from a masked sample, not by reading each one.

## The shapes asked about

| Shape | All units | Outside | Notes |
|---|---|---|---|
| `~~~` fence | 3 | 1 | The outside one is a closed pair around one line, in a heredoc from another project. No `~~~^^^` traceback line outside a fence. Kept, as decided |
| `N)` list (`1)` then `2)`) | 2 | 2 | Both in assistant text, neither under a label. Dropping `N)` from the list mover changes 0 units |
| Column-0 heredoc inside a list step | 0 | 0 | One indented fence in a list step contains a heredoc at all, and its body is indented |
| Fence inside a moved list | 0 | 0 | Lists are moved in 39 units; none of the moved lines is a fence line |
| Dunder name in a code span in a heading | 3 | 1 | All own. No heading had a bare dunder name |

The dunder rule fires once in the whole corpus, and that firing is the known
defect: ``### Xx: `/x/x/__x__.x` `` has its span broken. The rule has no
correct firing here.

Other shapes counted:

| Shape | All | Outside | Notes |
|---|---|---|---|
| Fence at column 4 or more | 19 | 14 | Handled the same by the column reader |
| Closer 1 to 3 columns off its opener | 14 | 10 | None of the 10 is a true closer: each is an indented inner fence in a column-0 block |
| Closer 4 or more columns off | 5 | 1 | Same: an inner fence in a `diff` block |
| Backtick in a fence info string | 11 | 0 | All text about fences |
| Line starting with `+ ` | 6 | 6 | None sampled is a list: mostly wrapped prose with a plus sign |
| Quoted fence (`> `) | 4 | 3 | Column reader output is the same |

The off-column rows support the column rule. In every sampled case the first
bare fence at another column belonged to an inner block, so requiring the
opener's column gives the right pairing.

## Rules

Units whose output changes when the rule is switched off.

| Rule | All | Outside | Projects (outside) |
|---|---|---|---|
| Blank line before a numbered list | 2751 | 2530 | 27 |
| Edge-spaced spans quoted | 808 | 720 | 19 |
| `**Label:**` runs | 711 | 634 | 17 |
| Emoji, `[TAG]` and `NOTE:` runs | 259 | 242 | 4 |
| - of which `NOTE:` runs | 153 | 149 | 3 |
| - of which `[TAG]` runs | 12 | 12 | 2 |
| Fence markers in prose escaped | 228 | 40 | 5 |
| `_is_mispaired` | 117 | 77 | 11 |
| Long-run spans kept | 82 | 13 | 4 |
| Outer fence lengthened | 50 | 36 | 2 |
| Line bail-out in `fix_backtick_spaces` | 42 | 5 | 4 |
| Moving the list under the labels | 39 | 31 | 5 |
| Read-back check in `_escape_outside_spans` | 34 | 2 | 1 |
| Lettered sub-items | 30 | 29 | 8 |
| `_opens_inner_block` look-ahead | 20 | 15 | 1 (own) |
| Lengthening beyond `markdown` blocks | 8 | 2 | 2 |
| Inner fence told by its column | 1 | 0 | |
| Dunder names in headings | 1 | 1 | 1 (own), damage |
| Bullet and numbered lists kept apart | 0 | 0 | |

`NOTE:` runs were weakly supported in the plan (5 files). Here all 149 outside
units are subagent prompts, with lines such as `XX: x x` and `XXX: x x`.

### Quoting and spacing

Two shapes make most of the sampled `_is_mispaired` cases:

- Code that holds backticks inside a single-tick span:
  ``- `['x', `${x}/x.sh`, x]` x``. The inner ticks pair wrongly.
- A span that starts on the previous line and closes on this one, followed by
  other spans.

Without the check, the fixer puts quotes in the middle of the code. In both
shapes the space outside the pair, and none inside, tells which tick opens.

## The plan's cuts

| Cut | All | Outside | Verdict |
|---|---|---|---|
| Deep-fence pairing off | 1 | 0 | Unobserved: cut |
| `_find_closer_past_item` off | 0 | 0 | Unobserved: cut |
| Backtick in info string (`read_opener`) off | 0 | 0 | Unobserved: cut |
| Deep fence line as indented code off | 0 | 0 | Unobserved: cut |
| `find_block_ends` and `_shift` off | 0 | 0 | Unobserved: cut |
| Simplified `_breaks_paragraph` | 0 | 0 | Unobserved: cut |
| `+` and `N)` markers off | 0 | 0 | Unobserved: cut |
| Column fence reader | 5 | 0 | Safe: see below |
| One spacing rule for long runs | 15 | 0 | Fixer topic only, mixed effect: see below |
| `_is_deep` off | 2 | 2 | **Observed: keep** |
| Rare emoji ranges off | 2 | 2 | Unobserved in real output; keep by default |
| `_is_introduced` off | 1 | 1 | One case, own |
| YAML parser off | 1 | 1 | **Observed: keep** |
| Wrapped spans off | 13 | 5 | **Observed: keep** |
| All cuts in the plan together | 24 | 5 | The 5 come from `_is_deep`, emoji and `_is_introduced` |
| Same, with those three and tildes kept | 18 | 0 | Recommended set |

**Column reader.** One of the five units is a document of invented fence cases.
The other four are assistant text about the fixer. In the one sampled, a fence
at column 8 is followed by a bare fence at column 0.

**Long runs.** The effect is mixed. It is better where a line shows a valid
long span holding ticks, such as ```` ``` `` x x ``` ````, which today is
broken up. It is worse where a line quotes code with two markers in strings,
such as `"x\n", ..., "x\n"` with a fence marker in each string: the pair is
taken for a span and left as is. Neither occurs outside the fixer topic.
Without this rule the recommended set changes only 4 units.

## Classifications in the plan that change

1. **`_is_deep` in the list fixers: unobserved to observed.** Two units in one
   project unrelated to the fixer. Both are tool output shown as an indented
   code block, at four and seven spaces:

   ```text
       XXX: x x-x x x: x.json
       XXX: x x-x x x: x x 'x x'
       1 x(x)
   ```

   Without `_is_deep`, the first two lines become bullets inside the code. Drop
   it from step 6. These lines can serve as its test, with neutral words.
2. **YAML prolog parser: unclear to observed.** The plan says only uppercase
   keys still need it. That is incomplete: a lowercase key whose value holds an
   edge-spaced span is rewritten too. One skill file's frontmatter has
   ``x: "x x `- ` x x"``, and without the parser the span becomes `` `"- "` ``.
   Quotes added inside a quoted value make the YAML invalid. This shape is a
   test that fails without the parser, better grounded than the uppercase key
   in step 1.
3. **Spans wrapped across lines: unclear to observed.** Five units outside the
   topic, all in other projects, all in `.md` files. In each one, dropping the
   code puts or omits quotes at the wrong place. The simplified paragraph rule
   gives identical output on every unit, so the plan's reduction stands.
4. **`_is_introduced`: one case.** A Python block in a heredoc keeps its longer
   outer fence only with this branch. It is own and may be a probe. It costs
   four lines and a branch: keep it, or cut it knowing this case.
5. **Fence correctly placed under a moved item.** The plan has 3 paths. The
   transcripts add none.
6. **Rare emoji: still unobserved.** The two units are own heredocs listing one
   emoji per line with a single word, which look like probes of the fixer. The
   plan's default, to leave the ranges, needs no change.
7. **Dunder rule: observed, but weaker.** It was counted as observed in 5
   paths, 3 of them damaged. Here it fires once, wrongly. After the fix in step
   2 it would have no effect on this corpus. Removing the rule instead of
   fixing it is an option for my human partner.

Unchanged: every other row of the plan's "Unobserved" table, now supported by a
second corpus made of raw output.

## Questions in the plan

- **Question 1 (tildes):** settled, kept. The transcripts hold one real use.
- **Question 2 (is the history enough):** the transcripts agree with it, except
  for the three items above.
- **Question 3 (column-0 heredoc):** no case found. One test can stay, since
  the column reader handles it at no cost.

## Reproducing

Scripts are in `/tmp/claude-1000/evs`: `extract.py` (transcripts to shards),
`abl.py` (switches; `revised` is the recommended set), `shapes.py` (shape
counts), `hunk.py` and `show.py` (masked samples). The directory also holds
the extracted text unmasked, which is private: delete it when done.
