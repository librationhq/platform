# CODE DOOR — ruling 5 amended (L4c)

- **Door:** code door, landing `ruling` (L4c), staged at `build/ruling/pkg/`
- **Model:** claude-opus-5[1m] (Opus 5, 1M context), effort: max
- **Date:** 2026-09-10
- **Independence:** independent of the maker and the coordinator; no write access exercised on the founder's checkout
- **Base:** `main` = d859d8260de750e3c043bfd77538ff5fb1424451, read through a fresh clone at
  `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/code-door-ruling-clone`
- **Object:** 18 files — 17 tracked re-bases + 1 new file (`exchange/RULINGS_2026-09-08.md`)

Checkpointed after each check. Verdict is the last line of this file.

---

## CHECK 1 — THE RE-BASE IS EXACT

**Method.** Cloned the founder's checkout read-only, `git checkout main` = `d859d82`.
For each of the 17 tracked paths, `git show main:<path>` into a scratch tree and
`diff -u <main copy> <pkg copy>`. The eighteenth file, `exchange/RULINGS_2026-09-08.md`,
is absent from `main` (`git cat-file -e main:…` fails) — it is the new file, checked in §4.

### 1.1 The measured totals

| file | hunks | + | − |
|---|---|---|---|
| `.cursor/rules/libration-campaign.mdc` | 1 | 4 | 1 |
| `.github/workflows/door.yml` | 1 | 2 | 2 |
| `AGENTS.md` | 1 | 7 | 0 |
| `CLAUDE.md` | 1 | 7 | 0 |
| `exchange/RULINGS_2026-09-05.md` | 1 | 1 | 0 |
| `exchange/THE_HANDOFF.md` | 7 | 31 | 7 |
| `session/STATE.toml` | 1 | 10 | 3 |
| `session/harness/aider.md` | 1 | 5 | 0 |
| `session/harness/bare-terminal.md` | 2 | 10 | 0 |
| `session/harness/claude-code.md` | 1 | 5 | 0 |
| `session/harness/codex.md` | 1 | 5 | 0 |
| `session/harness/copilot.md` | 2 | 11 | 2 |
| `session/harness/cursor.md` | 1 | 5 | 0 |
| `session/harness/generic.md` | 1 | 5 | 0 |
| `session/harness/windsurf.md` | 1 | 5 | 0 |
| `START_HERE.md` | 1 | 4 | 1 |
| `tools/session.py` | 2 | 8 | 1 |
| **TOTAL** | **26** | **125** | **17** |

**This is the maker's stated diff summary exactly** — 125 added / 17 removed / 26 hunks /
17 modified paths. Independently measured, not read from the report.

### 1.2 Every hunk, classified

All 26 hunks fall in exactly two admitted classes. Not one hunk falls outside them.

**Class A — the amendment pointer (24 hunks).** Every one names
`exchange/RULINGS_2026-09-08.md` ruling 4 and says the same thing in its site's register.
The canonical form, appearing verbatim in nine files (`aider.md`, `claude-code.md`,
`codex.md`, `cursor.md`, `generic.md`, `windsurf.md`, `bare-terminal.md` §4,
`copilot.md` §4 with one added sentence, `THE_HANDOFF.md` §0):

> Amended 2026-09-08 (`exchange/RULINGS_2026-09-08.md` ruling 4): a delegated,
> scheduled or unattended session is the accountable hand only when its landing carries
> the approving review of the door identity `libration-door`; absent that review it stays
> report-only.

The site-specific ones, quoted:

- **`AGENTS.md` / `CLAUDE.md`** (identical 7-line insert in both):
  *"**Amended 2026-09-08, ratified in text 2026-09-09** — `exchange/RULINGS_2026-09-08.md`,
  ruling 4, the founder's substitution rule: … an identity the maker cannot wear; absent
  that review it stays report-only, exactly as above. The closing sentence survives unchanged."*
- **`exchange/RULINGS_2026-09-05.md`** (one line appended under ruling 5):
  *"**Amended 2026-09-08, recorded 2026-09-09 — see `exchange/RULINGS_2026-09-08.md` ruling 4.**"*
- **`START_HERE.md`** / **`.cursor/rules/libration-campaign.mdc`**: the same clause spliced
  onto the existing ruling-5 sentence (`…per-harness charter.` / `…generalising decision D-074.`).
- **`session/STATE.toml`**: a 7-line `AMENDED 2026-09-08` comment above `[authority]`, plus
  three key edits — `rule_source` gains *", as amended 2026-09-08 by …ruling 4"*, `report_only`
  gains *"UNLESS its landing carries the approving review of the door identity libration-door"*,
  `how_to_tell` gains *"Since the amendment of 2026-09-08 there is one substitute for his
  presence… Absent that review the answer above is unchanged."* The `keys_on`,
  `generalises_to_any_harness`, `accountable_hand` and `in_doubt` keys are untouched.
- **`session/harness/copilot.md`** §3: the cloud-agent bullet, *"Do not delegate campaign
  work to a cloud agent"* → *"…unless its landing will carry the door identity's approving
  review"*. **`bare-terminal.md`** §3: *"an unattended schedule is the definition of
  report-only"* → *"…so it is a definition no longer, but a schedule that cannot reach that
  review is still report-only, and a shell has no way to post it."*
- **`.github/workflows/door.yml`** (2 comment lines for 2 comment lines):
  *"…the amendment to ruling 5 — drafted, not yet law, put to the founder only after this
  identity is proven live — will name."* → *"…named by ruling 4 of
  `exchange/RULINGS_2026-09-08.md`, the amendment to his ruling 5 of 2026-09-05,
  recorded 2026-09-09."*
- **`tools/session.py`** hunk 2 (a 7-line comment above `_ROLE_KEYS`): *"That ruling was
  amended 2026-09-08 … **NOTHING BELOW CHANGES FOR IT.** The amendment lives in the state
  file's text, and this program prints that text; a role decided here rather than read would
  have had to be edited for the amendment, which is the reason it is not decided here."*
  No executable line changes in this hunk.
- **`tools/session.py`** hunk 1 — the one hunk that changes behaviour, and the never-open
  sentence the charge admits: `NEVER_OPEN` gains `"/exchange/sealed-lane/"`. §2 below.
- **`THE_HANDOFF.md`** four further pointer hunks: §0's ruling-5 paragraph
  (*"Its amendment of 2026-09-08 keeps the presence test and adds one substitute for it,
  named below."*), §0's "how you tell" bullet, the hand's-reading italic at ~line 1584
  (*"…or, since the amendment of 2026-09-08 …, for one whose landing carries the door
  identity's approving review."*), the RESUMED template (*"ruling 5 of 2026-09-05 as amended
  2026-09-08"*) and the four-sentences block (the same).

**Class B — the §4.7 seventh fact (1 hunk, 13 lines).** `THE_HANDOFF.md` @@ -1140,6 +1149,19 @@,
appended after fact 6. Quoted and judged in §3 below.

### 1.3 #142's §4.5 and §4.6 survive byte-identical — VERIFIED, and the risk was real

The span `### 4.5` through the line before `### 4.7` is **52 lines in both copies with
sha256 `cf710894383510d4ab199f193df64e35c3753f6250a72092eca7f32b3c2ff9ff`** — main and
package identical. §4.5 carries *"**All ten runs must read `completed|success`.**"* and
names `the door (libration-door)` in its list; §4.6 condition 3 carries both
*"**every review present is by the GitHub App `libration-door`**"* and *"**and the door's
most recent review is an `APPROVE`**"*.

The maker's account of what the old staged copy would have destroyed is **confirmed
independently**: `git log main -- exchange/THE_HANDOFF.md` shows `7f6ec4f` (#142,
2026-09-10) landing after `00864bf` (#138, 2026-09-08), and diffing §4.6 at `00864bf`
against §4.6 at `main` shows **14 changed lines** — a full-file copy based on `00864bf`
would have reverted condition 2 from *"ten check runs"* back to *"nine check runs"* and
condition 3 from the whole protection-reading paragraph back to the single token
`reviews=0`. The re-base was not a formality; it cured a live reversion.

### 1.4 `door.yml` is comment-only — VERIFIED, and stronger than the maker could state

- Non-comment changed lines: **0**
  (`diff -u … | grep -E '^[+-][^+-]' | grep -vcE '^[+-][[:space:]]*#'` = 0).
- `ruby -ryaml -e 'YAML.load_file(ARGV[0])'` on the package copy: **PARSES OK**.
- Additionally: `YAML.load_file(main) == YAML.load_file(pkg)` → **PARSED TREES IDENTICAL**.
  The maker recorded this as unverifiable (§5.3, no PyYAML on the machine). It is now
  verified, and by structural equality rather than by grep. **Maker's open item 3 is closed.**

### 1.5 Hygiene of the added lines

- **No** added line carries trailing whitespace, a CR, or a tab, in any of the 17 files.
- All 18 package files end in a newline.
- Added lines longer than 92 columns: 3 in `THE_HANDOFF.md` (105, 109, 97), 3 in
  `STATE.toml` (173/246/570 — TOML string values, and `main` already carries 52 such lines
  there, max 1334), 1 in `RULINGS_2026-09-05.md` (95, `main` already carries 21, max 120),
  1 in `tools/session.py` (99 — the `NEVER_OPEN` line; `main` already carries 246 lines
  over 92, max 233). No line-length lint exists in the repository (no `pyproject.toml`
  line-length, no `ruff`/`flake8`/`black` step in any of the three workflows), so none of
  these can fail a gate. The three in `THE_HANDOFF.md` are an ADVISORY only — see A-1.

**CHECK 1: PASS.** 26 hunks, all admitted; nothing else moved.

---
## CHECK 2 — THE SEALED PAIR AND THE TOOLS

### 2.1 The pair — the charge's "byte-for-byte" is not the repository's invariant

**`pkg/AGENTS.md` and `pkg/CLAUDE.md` are NOT byte-identical** — they first differ at
char 1547, line 23, and `diff` reports 37 changed lines. sha256:
`e3d64f7e…a89303` (AGENTS.md) vs `bd5bed51…d5e29a` (CLAUDE.md).

**This is not a defect, and the charge's wording is what is wrong, not the package.**
The two halves are one canonical body plus **exactly one marked harness-specific block
each** — `## HARNESS BLOCK: CODEX ONLY` in `AGENTS.md`, `## HARNESS BLOCK: CLAUDE CODE ONLY`
in `CLAUDE.md`. Byte-for-byte identity is *impossible by design* and would itself be a
mirror failure: `tools/mirror_check.py`'s own self-test contains the falsification case
*"both files declare the same harness block label … each file carries its own harness's
block, so the labels must differ."* I measured the counterfactual: **`main`'s pair also
differs, by the same 37 lines** — and the diff between the pair on `main` is
**byte-identical to the diff between the pair in the package** (`diff /tmp/maindiv.txt
/tmp/pkgdiv.txt` is empty). The landing changes the divergence not at all.

**The check the window actually runs, run:** the window's `PYMIR` heredoc calls
`verify_mirror(root)` from `tools/mirror_check.py`. Run verbatim on my clone with the
package copied in — **`[]`, the mirror holds.** The module's own `_selftest()` also
passes on the applied tree: *"mirror_check: 10 of 10 pass (1 clean pass, 8 falsifications,
1 missing file)."*

**The insert is mirrored exactly.** The 7-line amendment paragraph added to each half is
byte-identical between the two; the only difference between the two hunks is the hunk
header offset (`@@ -95,6 +95,13 @@` in `AGENTS.md`, `@@ -92,6 +92,13 @@` in `CLAUDE.md`),
which is the 3-line length difference of the two harness blocks above it. That is what
ruling 4 of 2026-09-05 requires: *"an edit to one file is made to the other in the same
change unless it is genuinely harness-specific."*

### 2.2 `tools/session.py` compiles

`python3 -m py_compile tools/session.py` on the applied tree: **passes** (Python 3.14.3).
`tools/__pycache__` removed afterwards, as the window itself does.

### 2.3 `NEVER_OPEN` — exact

Parsed with `ast.literal_eval` off the source at line 115:

```
('/sheets/', '/exchange/founder-lane/', '/exchange/sealed-lane/', '/crucible/ANSWERS')
```

4 entries. **Exact match against the required tuple: True.** `NEVER_OPEN_SUBSTR` is
unchanged at `("DOSSIER", ".env")`. The one consumer, line 578, tests membership in both
tuples — so adding the sealed lane strictly widens the refusal and cannot narrow it.

### 2.4 `SEALED` — unchanged from `main`

Diffed literal-for-literal against `git show main:tools/session.py`: **SEALED IDENTICAL**,
12 entries, `AGENTS.md` still among them. **Nothing changed.** The record permits the
*edit to* `AGENTS.md`; it does not ask for the sealed list to move, and the maker did not
move it. The window's own sealed loop iterates the other **11** paths and refuses if the
package contains any of them; `AGENTS.md` is admitted only through the record's grep.

### 2.5 The founder's ⌁ / ⚑ marks — none moved, none removed

Per-file counts, `main` vs package, over all 18 files: identical everywhere. Only two of
the seventeen carry marks at all — `exchange/THE_HANDOFF.md` (3 ⌁, 2 ⚑) and
`session/STATE.toml` (1 ⌁, 0 ⚑) — and in both the **mark-bearing lines are byte-identical**
between `main` and the package (`diff` of the grepped lines is empty). Their line numbers
shift (395→404, 523→532, 1139→1148; 336→343) purely because insertions above them push
them down; the text of every one is untouched, which is what §4 fact 5 actually requires:
*"no `-` line carries ⌁ or ⚑"*.

**Measured directly:** across all 17 diffs, the count of **removed** lines carrying a
founder mark is **0**.

Whole-tree totals: `main` = **378 ⌁ / 318 ⚑**; the tree with the package applied =
**378 ⌁ / 318 ⚑**. Unchanged.

### 2.6 No `__pycache__` under `build/ruling/`

`find build/ruling -name '__pycache__' -o -name '*.pyc'` → **0**. The fill sets
`sys.dont_write_bytecode = True` at line 183, before the import it takes from the
founder's checkout. The founder's own `tools/__pycache__` does hold three `.pyc` files
(14:43, 14:48, 14:50 today) — `.gitignore` lines 5–6 (`__pycache__/`, `*.pyc`) make them
invisible to `git status --porcelain --untracked-files=all`, so the window's clean-tree
refusal is unaffected. The maker's disclosure of this is accurate.

**CHECK 2: PASS**, with one correction to the charge's premise (2.1) and one advisory
(A-2, below).

---
## CHECK 3 — THE SEVENTH FACT

### 3.1 The fact, quoted whole from `pkg/exchange/THE_HANDOFF.md` §4.7

> 7. **The model that judged** — the door's own review carries a meta line
>    naming what served and the effort the run asked for (`model served: …`,
>    read back from the harness's own answer, not from the request). Record
>    both, then say whether the served model is the most capable the harness
>    could reach on that path that day — or, if the repository variables
>    `DOOR_MODEL` and `DOOR_EFFORT` were re-pointed, what they were set to and
>    why. `gh variable list --repo librationhq/platform` is the reading; an
>    empty variable means the program's own fallback, which is a fallback and
>    not a pin. The founder's ruling 7 of 2026-09-10 asks for the most capable
>    model available to the harness at its highest or second-highest effort;
>    the meta line is what makes a substitution visible, and a substitution
>    recorded is not a refusal. If the artifacts cannot establish that the
>    served model was the most capable available, say so — do not assert it.

### 3.2 Against record item 7 — ACCURATE

Item 7's ruling line reads *"THE MOST CAPABLE MODEL AVAILABLE TO THE HARNESS, AT THE
HIGHEST OR SECOND-HIGHEST REASONING EFFORT, NEVER HARD-CODED"*, and its closing paragraph
asks for *"every records door checking, as one of its facts, that the variable names the
most capable model available on the day."* The fact's paraphrase is faithful, and the
mechanism it names (`DOOR_MODEL`/`DOOR_EFFORT` as repository variables, an empty variable
meaning the program's fallback, *"a fallback, not a pin"*) is item 7's own mechanism in
item 7's own words. **No drift.**

### 3.3 Against the model-config page — NO OVERCLAIM

`build/harness/research/claude-code-github.md:171` quotes the `best` row: *"Uses the model
the `fable` alias resolves to where Fable is available to you, otherwise the same model as
`opus`."* That defines the alias; it verifies nothing about what served on any given run.
The fact **does not quote it** and does not lean on it. Its last sentence — *"If the
artifacts cannot establish that the served model was the most capable available, say so —
do not assert it"* — is the correct posture given
`build/harness/research/probe-best-after-ci.md`, which measured `model served:
claude-haiku-4-5-20251001, claude-opus-5` on #143 attempt 2 (review 51636·04680,
06:49:28Z, under the setup token) and `claude-fable-5-1` from the keychain login two
minutes later, and closed *"NOT VERIFIED: whether a setup token can reach Fable at all."*
**The hedge is carried, not resolved.** This is right.

### 3.4 `rubric()` returns facts 1…7 — VERIFIED

Run on my clone with the package applied:

```
door.rubric('.') → 2,063 chars; numbered facts found: ['1','2','3','4','5','6','7']
```

The guard at `tools/door.py:170` (`"1. **Shape**" not in section`) still passes. The
maker's claim is true. **But it is not the whole of what the program does with the rubric
— see 3.5.**

### 3.5 **DEFECT D-1 (BLOCKING) — the brief tells the judge to run six.**

`tools/door.py:223`, inside `build_brief()`, the user turn pasted **directly beneath**
`rubric(root)`:

```python
"Run all six. For check 6 (the capture) you have no capture in CI: say so and "
"mark it NOT AVAILABLE, not failed. For check 2 (doored bytes), compare against "
```

`build_brief()` at line 220 inserts *"YOUR MANDATE, read from exchange/THE_HANDOFF.md §4.7
at head:\n\n{rubric(root)}"* — seven facts after this landing — and then, three lines
later, instructs the judging model **"Run all six."** The canon and the instruction wrapping
it contradict each other in the same user turn, and the explicit imperative is the one a
model is likeliest to obey. **Fact 7 — the whole of this landing's §4.7 contribution, and
the mechanism the founder's ruling 7 asks every records door to carry — is defeated on
every CI run** until `tools/door.py` lands again.

**This site is not the disclosed staleness.** The maker disclosed two sites and the fill
measures them as `STALESIX = 2`: `tools/door.py:58` (a module-docstring comment) and
`:171` (the `CouldNotJudge` message, reached only when the rubric cannot be found). Both
are cosmetic. Line 223 is a **third** site, it is **not a comment**, and it contains the
string `"Run all six"` — not `"six checks"` — so **`STALESIX`'s grep does not see it**
(`grep -c 'six checks' tools/door.py` = 2; `grep -n 'Run all six'` = 1 hit at :223).
The maker's report does not mention it anywhere (`grep -i 'all six' MAKER-REPORT.md` →
no match).

**Two claims now measurably false, in artifacts this landing carries:**

- `MAKER-REPORT.md` §2: *"**It reaches `tools/door.py` with no code change.**"* — it
  reaches `rubric()` with no code change; it does not reach the judge, because the brief
  countermands it.
- `build/banner-ruling-draft.md:78`: *"`tools/door.py` reads that section out of this file
  at run time, so the new check reaches the door with no code change; __STALESIX__ of its
  own **comments** still say *"six checks"* and are stale from this landing."* — the count
  is 2 comments; the operative third site is neither a comment nor counted, and the
  sentence before it is false as stated.

**The cure is small and belongs in this landing, not the next.** Either (a) add
`tools/door.py` to the package with `"Run all six."` → `"Run all seven."` (and the two
comments cured in the same hunk, which also retires `STALESIX`), or (b) if `tools/door.py`
must stay out of this package, the banner must say plainly that the seventh check does
**not** reach the CI door until `tools/door.py` is re-landed — and the fill's `STALESIX`
marker must count line 223 too, or it certifies a staleness narrower than the one that
exists. Option (a) is one hunk in a file the landing already re-bases nothing against, and
it makes the banner's sentence true.

### 3.6 **DEFECT D-2 (BLOCKING) — the review's meta line does not name the effort.**

The fact asserts *"the door's own review carries a meta line naming what served **and the
effort the run asked for**"*, and then *"Record both"*. Measured at `tools/door.py:343–346`:

```python
meta = ("_harness: %s; model served: %s; tokens in/out: %s/%s; notional API cost as "
        "the harness reports it: $%s_"
        % (head, served, tokens_in, usage.get("output_tokens", "?"),
           payload.get("total_cost_usd", "?")))
```

Four fields: harness, model served, tokens in/out, notional cost. **No effort.** The review
body is built at `:409` as `head_line + "## THE DOOR'S REPORT" + meta + text`, and
`head_line` (`:376`) is `# Records door — <base>..<head>`. `door.yml:230` posts
`door-report.md` as the body. Nothing in the review names the effort.

The effort appears in exactly one place the program writes — `:400`, into `a.out`:

```python
f"_model: {a.model}; effort: {a.effort}; brief written before the call, per §4.10_\n\n"
```

— which is `door-transcript.md`, the **uploaded workflow artifact** (`door.yml:189–194`),
not the review. This is confirmed by the one records door that has actually discharged the
check: `build/model/doors/records-door-143.md:480` establishes the effort from *"the
transcript the runner produced … `_model: best; effort: xhigh; brief written before the
call, per §4.10_`"* and from `gh variable list` (`:473`, `DOOR_EFFORT xhigh
2026-09-10T06:02:33Z`) — **never from the review**.

The banner draft repeats the error verbatim (`build/banner-ruling-draft.md:72`): *"the
door's review carries a meta line naming the model that served and the effort the run asked
for"*.

**Cure:** say where each half actually lives — the served model in the review's meta line,
the requested effort in the run's `door-transcript.md` artifact and/or `gh variable list`.
One clause in the fact and one in the banner.

### 3.7 Checkable from the pull request's artifacts alone? — PARTLY, and not by the CI door

- **What served:** yes. The review body carries the meta line, and the reviews are a first-class
  artifact of the pull request.
- **The effort asked for:** not from the review (D-2). Reachable from the run's uploaded
  `door-transcript.md`, which *is* an artifact of the pull request's check run — but the fact
  does not name it. `gh variable list --repo librationhq/platform`, which the fact **does**
  name as *"the reading"*, is **not a pull-request artifact**: it is live repository
  configuration read at door time, not run time, and a variable re-pointed after the run
  would misreport it. #143's records door mitigated this by recording the variable's
  `updated_at` — a discipline the fact does not ask for.
- **By the CI door: no, none of it.** `call_harness()` (`:277`) passes `--tools ""` with the
  comment *"no tools at all"*, and the brief contains only the diff, the paths, the commit
  log and the PR body. The CI door cannot read a review, download an artifact, or run `gh`.
  **Fact 7 will read NOT ESTABLISHED in every CI verdict**, exactly like checks 2 and 6.

### 3.8 ADVISORY A-3 — item 12's open item (6) undercounts from the day it lands

`pkg/exchange/RULINGS_2026-09-08.md:538–539`: *"(6) read-only tools for the CI door, without
which **checks 2 and 6** of §4.7 read NOT ESTABLISHED in every verdict it posts."* After
this landing it is **checks 2, 6 and 7** — this landing adds the third, and says so in the
same file. Non-blocking (item 12 is expressly *"RECORDED, NOT RULED"* and binds no one),
but it is a count that is wrong on arrival, in the record whose closing paragraph counts
its own items.

**CHECK 3: TWO BLOCKING DEFECTS (D-1, D-2), one advisory (A-3).**
The fact's substance — its fidelity to ruling 7, its refusal to overclaim from the
model-config page, its carried hedge — is sound. Its two factual claims about *where the
mechanism puts the evidence* are not.

---
## CHECK 4 — THE RECORD

`pkg/exchange/RULINGS_2026-09-08.md`: 563 lines, 38,374 bytes, sha256
`a36cacab6078f05518672ce8565777f4b5ac043be9d55a15f5890da7ae70942f` (matches the maker's
stated "after"). 12 numbered items, 8 rounds, **0 surviving `__TOKEN__` placeholders**.

### 4.1 The previous copy — FOUND, better than "COULD NOT VERIFY"

The coordinator has no separate file, but the maker left one:
**`$CLAUDE_JOB_DIR/tmp/RULINGS.reflowed.bak`** — 469 lines, 32,103 bytes, sha256
`61d104232d3c98401735ab019265f025e217b14b7478458ae7bf7f664c01fefa`, mtime 14:52 today.
Its 469 lines match the maker's own last stated hunk (`467,469c559,563`), identifying it
as the record **as it stood after the reflow and before the fills and Round 8**.

`diff RULINGS.reflowed.bak pkg/exchange/RULINGS_2026-09-08.md` gives exactly:

```
187c187   190c190   458a459,511   459a513,551   462c554   467,469c559,563
```

**That is the maker's stated hunk list, character for character.** Independently measured.

### 4.2 Items 1–11 — byte-identical except the two token fills

Compared line by line over lines 1–457 (everything before Round 8):

```
differing lines in 1..457: [187, 190]
  187 before: "     founder's own shell, and did so on __PROOFDATE__. The proof is an `APPROVED`"
  187 after : "     founder's own shell, and did so on 2026-09-10. The proof is an `APPROVED`"
  190 before: "     RUNBOOK step 9 was run on __FLIPDATE__**. Before that date the requirement did"
  190 after : "     RUNBOOK step 9 was run on 2026-09-10**. Before that date the requirement did"
```

**Two lines. Two tokens. Nothing else.** `__PROOFDATE__` and `__FLIPDATE__` were the only
tokens filled, and no other byte of items 1–11 moved.

### 4.3 The dates agree with the record's own register — VERIFIED

| what | source | UTC | +05:30 | filled |
|---|---|---|---|---|
| the proof | `build/identity/proof-passed.marker` line 1: `proved 2026-09-09T22:55:27Z` | 09-09 | **2026-09-10** 04:25:27 | `2026-09-10` |
| the flip | newest `build/identity/protection-before-20260910T073008Z.json` | 09-10 | **2026-09-10** 13:00:08 | `2026-09-10` |

The register is the record's own, and it is provable from inside the file: **item 9 line 332
reads *"The proof ran on 2026-09-10 (`evidence/identity/proof-run-20260909T213121Z.txt`)"*** —
a file whose own UTC name is `20260909`, dated by the record as the 10th. Item 8 (`:312`
*"On 2026-09-10, after his own three attempts…"*), item 9 (`:348` *"On 2026-09-10, minutes
after…"*), items 10 and 11 (`RECORDED 2026-09-10`) all use the same register. **Filling with
the UTC date would have put item 4 in contradiction with item 9 inside one file.** The
maker's reasoning is correct and its choice is the only self-consistent one.
`fill-banner-ruling.py:33` pins the offset (`RECORD_TZ = timezone(timedelta(hours=5,
minutes=30))`) rather than reading the machine's clock, so the derivation is reproducible
anywhere.

**On the deviation the maker flagged:** filling the two blanks does change bytes inside a
ratified item, against the letter of "items 1–11 byte-identical". It is nonetheless
unavoidable — both the fill and the window refuse on any surviving token in a new file, so
the record cannot land carrying them — and no word was reworded. I concur with the maker's
own framing: **not a defect, but the founder's to glance at**, and the maker's one-line
revert command is correct (I read it; the two `sed` expressions are exact inverses of the
two changes above).

### 4.4 Item 10's reflow — the words: COULD NOT VERIFY (no pre-reflow copy exists)

The **pre**-reflow copy (the maker's stated before-sha
`6c75cad6d1bd2131c4d9528e205056adb2601a7b761e47907ae6d17974340587`, 468 lines) is **not on
disk**. I searched `$CLAUDE_JOB_DIR/tmp` by sha256 over every `.md` of plausible size, the
whole of `~/Work/libration-campaign` by sha256, and the tree by content signature (the
record's own first line). Only four files carry that first line: the package copy, my two
clones, `RULINGS.reflowed.bak` and `rulings-before-round7.md` — and the last is a 386-line
snapshot from 04:56 today that predates Round 7 and therefore contains no item 10 at all.

**So the assertion that not one word changed in the reflow rests on the maker's own
in-code guard** (`" ".join(new.split()) == " ".join(old.split())`), which I cannot re-run
against bytes that no longer exist. **COULD NOT VERIFY.**

What I *can* measure on the after side is consistent with the claim: the reflowed run is
lines **418–432 = 15 lines** (the maker said 14 became 15), its longest line is **80**
columns (the maker said 80), and it reads as continuous prose with no seam. Nothing
contradicts the maker; nothing independently confirms it. Non-blocking — the reflow's
subject is item 10, whose substance is quoted elsewhere and unaffected — but it is the one
claim in this landing I could not put a measurement behind.

### 4.5 Item 12 — every fact traced

| fact in item 12 | source | verdict |
|---|---|---|
| a `pull_request` workflow runs from the PR's own ref; the self-source hole "item 9 names" | item 9 `:359–361` names it in those terms | **traces** |
| door.py's 2,400-second hard timeout | `tools/door.py:111` `HARD_TIMEOUT_DEFAULT = 2400.0` | **traces** |
| attempt 1: exit 2, a COMMENT never an APPROVE, review 51632·79647 | `records-door-143.md:830`, `:875`, `:876` | **traces** |
| job red, 2,423 s of wall, 05:20:36Z → 06:00:59Z | `records-door-143.md:872` | **traces** |
| cure = `DOOR_HARD_TIMEOUT=2800`, `DOOR_EFFORT=xhigh`, no landing | `records-door-143.md:473–474`, `:902` | **traces** |
| `xhigh` is the second-highest effort the harness exposes | `claude-code-github.md:186,188` — the page's ladder is `low, medium, high, xhigh, max`; *"highest = `max`, second-highest = `xhigh`"* | **traces** |
| `DOOR_MODEL` never set → the program's fallback `best` | `records-door-143.md:902`; `tools/door.py:105` `MODEL_DEFAULT = "best"` | **traces** |
| attempt 2: `RECORDS SAFE`, the App's APPROVE, review 51636·04680 at 06:49:28Z | `records-door-143.md:831`, `:890` | **traces** |
| the meta line, quoted word for word | `records-door-143.md:889–890` — identical string | **traces** |
| Fable did not serve; the alias took its "otherwise the same model as `opus`" branch; Haiku is the harness's own side call; the keychain served Fable two minutes later; **NOT VERIFIED either way**; the settling experiment is `DOOR_MODEL=fable` | `probe-best-after-ci.md` ¶1, ¶2 and its closing paragraph | **traces, hedge carried verbatim** |
| the flip's PUT took HTTP 422 on a body carrying `contexts` **beside** `checks` | `protection-put-refused-20260910T071438Z.json` — I read it: the body carries **both** `required_status_checks.contexts` and `required_status_checks.checks` | **traces** |
| the `checks` form is the one that carries `app_id` | same file: `checks: [{context: …, app_id: 15368}]` | **traces** |
| a scripts door recommended the pair in round 2 and hedged it in round 3 as unverified; re-doored, round returned SAFE | `build/identity/doors/scripts-door-phase2.md` ROUND 12 (`:3133`, R12-1…R12-4, `:3489` *"two `SCRIPTS REFUSED`, nine `SCRIPTS SAFE`"*) | **traces** |
| `main` carries `required_approving_review_count: 1` + `dismiss_stale_reviews: true` since 2026-09-10T07:30:08Z, `enforce_admins` still true | `protection-before-20260910T073008Z.json`: the **before** object reads `required_pull_request_reviews: null` with `enforce_admins.enabled: true` — i.e. the rule did not exist at the instant of the flip and admins were already bound; the requested body (`protection-put-refused-…json`) carries exactly `{required_approving_review_count: 1, dismiss_stale_reviews: true}` | **traces** |
| door.py refuses a diff over 800,000 bytes — exit 2, a COMMENT, *"it needs a door with a human hand"* | `tools/door.py:124` `MAX_DIFF_BYTES = 800_000`; `:198` the exact string | **traces** |
| the proof's evidence landing measures 2,348,777 bytes | `build/manifest/DESIGN.md:7–11` gives *"about 2.4 MB"* and its five components (1,888,315 + 9,922 + 259,251 + 138,543 + 52,746); I summed them: **2,348,777** exactly. The exact figure is printed at `build/manifest/doors/banner-door-manifest.md:169,172` | **traces** (see A-5) |
| open item (2): attempt 2 used 2,813 of the 3,000 seconds | `records-door-143.md:872`, `:944` | **traces** |
| open item (5): those triggers attach the check run to the base commit rather than the head, which §4.5's count reads | item 9 `:369–372`, in the same words | **traces** |
| closing paragraph counts **twelve** and enumerates all twelve by number | lines 554–563, read whole | **traces** — the headline count carries its split |

**Every ten-digit review id in the record is dotted after the fifth digit** — `51632·79647`
(`:475`) and `51636·04680` (`:486`); `grep -oE '[0-9]{10}'` over the file returns **no
undotted run**. The fictional-register guard is respected.

### 4.6 ADVISORY A-4 — item 12's preamble overclaims retrievability

Item 12 opens: *"each fact below has a file a later reader can retrieve."* Of its ten
citations, five name **campaign-workspace paths that are not in the repository and are not
staged to enter it**:

```
build/identity/doors/scripts-door-phase2.md   on main: no   staged to land: no
build/manifest/DESIGN.md                      on main: no   staged to land: no
build/manifest/doors/code-door-manifest.md    on main: no   staged to land: no
build/harness/research/live-judgement.md      on main: no   lands as evidence/identity/harness/research/live-judgement.md
build/harness/DESIGN.md                       on main: no   lands as evidence/identity/harness/DESIGN.md
```

`git ls-tree --name-only main | grep '^build'` → **nothing; there is no `build/` in the
repository.** The other five citations do resolve, but only *after the two landings ahead
of this one*: `evidence/doors/records-door-143.md` arrives with the manifest landing
(staged at `build/manifest/pkg/evidence/doors/records-door-143.md`), and
`evidence/identity/…/probe-best-after-ci.md` plus the two protection JSONs arrive with the
proof's evidence landing (staged under `build/proof/pkg-next/evidence/identity/`).

The record's own provenance paragraph quotes `evidence/README.md`: *"a ruling whose source
text is not retrievable cannot be re-examined."* Item 12 is expressly **RECORDED, NOT
RULED** and binds no one, so this is **non-blocking** — but it is a universal that fails on
half its own population, in the file that states the standard. The cure is two of the five
renamed to their landed paths (`live-judgement.md`, `DESIGN.md`) and the other three marked
as the hand's working record rather than as retrievable sources.

### 4.7 ADVISORY A-5 — the record's own title stops at 2026-09-09

Line 1: *"# THE FOUNDER'S RULINGS — 2026-09-08, RATIFIED AND EXTENDED 2026-09-09 (recorded
by the hand on 2026-09-09)"*. The file now carries Round 6, Round 7 and Round 8, all dated
2026-09-10, and its own closing paragraph says *"items 7 to 11 on 2026-09-10"*. The banner
draft was re-based for exactly this (*"…OF 2026-09-08, 2026-09-09 AND 2026-09-10"*); the
file's own title was not. The staleness is **inherited**, not introduced by L4c — but this
is the landing that puts the file into canon, so it lands stale. One line.

**CHECK 4: PASS**, with one COULD NOT VERIFY (4.4, the reflow's word-identity) and two
advisories (A-4, A-5).

---
## CHECK 5 — THE FILL AND THE WINDOW

### 5.1 `build/fill-banner-ruling.py` — runs, exits 0, refuses on nothing

Run from the campaign directory **without `--write`**: **exit 0**, 30 markers printed with
the command that produces each. Every value matches the maker's stated dry run exactly.
The load-bearing ones, re-derived by me independently in checks 1–4 and agreeing:

```
ADDLINES 125   DELLINES 17   HUNKS 26   EDITED 17   SITES 17
RULINGS 12     RATIFIED 5    FACTS 7    FACTSORD seventh   NEVEROPEN 4   SEALED 12
REBASE "17 file(s) pinned"   MIRROR holds   MAINSHA d859d82
PROOFDATE 2026-09-10   FLIPDATE 2026-09-10   STALESIX 2
DOORSBEFORE 41  DOORSAFTER 41  EVIDENCEFILES 240  NEWDOORS 0  DOORNAMES none
REVIEWCOUNT 1  SECRETS 3  SECRETNAMES `CLAUDE_CODE_OAUTH_TOKEN`,`DOOR_APP_ID`,`DOOR_APP_PRIVATE_KEY`
```

`sys.dont_write_bytecode = True` (`:183`) precedes the one import from the founder's
read-only checkout. **Verified empirically:** the three `.pyc` files in
`…/Libration AI Platform/tools/__pycache__` carried mtimes 14:43 / 14:48 / 14:50 before my
run and **the identical mtimes after it**. No new bytecode was written there.

### 5.2 The re-base pin — all 17 verified, and it refuses by name

Every pinned sha256 re-derived today from my own clone:

```
17 of 17 OK — e.g. tools/session.py sha256=c32db63ecb84 == pinned c32db63ecb84
                   exchange/THE_HANDOFF.md sha256=58802297397d == pinned 58802297397d
```

(The pins are sha256 of the file **content**, not git blob oids — I printed both side by
side to be sure which was meant; the content hashes are the ones that match.)

**Falsified.** I cloned `main`, appended a line to `START_HERE.md` and `tools/session.py`,
committed, and pointed a patched copy of the fill at that clone:

```
REFUSE: main has moved under the package since it was re-based — re-base each file
onto main's copy and re-take the pin:
  START_HERE.md: main is 1657dad8cfa3, pinned 0a0b19c50510
  tools/session.py: main is 6ad3726dca80, pinned c32db63ecb84
```

**It refuses, and it names each moved file.** The guard is real and is strictly stronger
than the L4a guard it replaces (2 files → 17). This is the mechanism that would have caught
the `THE_HANDOFF.md` staleness §1.3 describes.

### 5.3 The R12 guard on the newest snapshot — all three arms falsified

| arm | injected | result |
|---|---|---|
| R12-3 | a zero-byte `protection-before-20260910T999999Z.json` sorting newest | `REFUSE: the newest protection-before-<utc>.json is empty or not JSON: protection-before-20260910T999999Z.json` |
| R12-2 | a newest snapshot that **already carries** `required_pull_request_reviews` | `REFUSE: … already carries a reviews rule — it is not the object the flip read: …` |
| filename shape | `protection-before-LATEST.json` sorting newest | `REFUSE: the newest protection-before file is not named protection-before-<utc>.json: protection-before-LATEST.json` |

All three refuse **by name**. The scripts door's round-12 findings are honoured.

### 5.4 `ADDLINES`/`DELLINES` via numstat, and `STALESIX`

The regex→numstat change is correct and the comment carries its ground (the 594/190 vs
597/193 miss on a sibling landing — Python's `[^+]` also matches a newline). My own
independent numstat gives 125/17, agreeing.

`STALESIX` measures `main_text("tools/door.py").count("six checks")` = **2**, and **refuses
if it ever reads 0**. Falsified on a clone where I renamed the string:

```
REFUSE: tools/door.py on main no longer says "six checks" — drop that clause from the
banner and the land message, it is cured
```

**But see D-1.** `STALESIX` counts only the string `"six checks"`. The operative third
site, `tools/door.py:223` `"Run all six."`, is invisible to it. I also checked the landing
immediately ahead of this one: `build/manifest/pkg/tools/door.py` still carries
`six checks` ×2 **and `Run all six` ×1** (at its line 276). **The manifest landing does not
cure it either**, and the campaign parks at the buildout's door after L4c — so nothing
scheduled cures it.

### 5.5 `build/free-tree-window-ruling.sh`

- **`bash -n`: SYNTAX OK.**
- **The case list admits exactly the package's paths.** Parsed the `case` block's edit
  branch and set-compared it to the package's 17 tracked files: **sets equal**, nothing in
  the list that is not in the package, nothing in the package that is not in the list. The
  record has its own branch (`nadds`), `evidence/doors/*` its own (`ndoors`), and the
  catch-all is `*) echo "REFUSE: $rel is outside what this landing may touch"; exit 1`.
- **The placeholder guard** derives the allowed set from `main` per file rather than from a
  hand-typed allowlist — a token already on `main` in the same file is content, a new one
  is a blank. On the real package it reports *"no new token in any staged file (4
  pre-existing token(s) kept)"*.
- **The sealed `AGENTS.md` admission is conditioned on the record's own sentence**:
  `grep -q 'the hand may edit the ruling-5 paragraph of `AGENTS.md`' "$REC"`, and the
  eleven other sealed paths are refused outright if the package contains them.
- **The mirror check** (`verify_mirror`) and **the `NEVER_OPEN` check** both run after the
  copy, on the tree as it will be gated. Both pass (§2.1, §2.3).

**Five guards falsified, each refusing correctly:**

| # | injected | refusal |
|---|---|---|
| W-1 | `packages/spine/HACK.md` in the package | `REFUSE: packages/spine/HACK.md is outside what this landing may touch` |
| W-2 | a new `__NEWTOKEN__` in `START_HERE.md` | `REFUSE: placeholder token(s) survive in the package (absent from the same file on main)` |
| W-3 | the founder's `AGENTS.md` permission sentence removed from the record | `REFUSE: the record does not carry the founder's permission to edit AGENTS.md; the sealed edit is not admitted` |
| W-4 | `evals/run_evals.py` in the package | `REFUSE: the package touches sealed path evals/run_evals.py` |
| W-5 | the banner drifted from its doored snapshot | `REFUSE: the banner has changed since it was doored.` |

### 5.6 The `PY2` log entry and `FLOOR` — VERIFIED to the word

Extracted the heredoc exactly as the window's siblings do
(`sed -n "/<<'PY2'$/,/^PY2$/p" … | sed '1d;$d'` → 54 lines) and ran it standalone against a
**clean clone of `main` at `d859d82`**:

```
clean clone HEAD: d859d82
-- HANDOFF_LOG: one entry appended
GENERATED ENTRY WORDS: 415
FLOOR should be: 409
repeated-in-a-row words: none
```

`FLOOR = 409` in the window (`:266`), and the `FLOOR_MEASURED` comment (`:263–265`) reads
*"415 words, from this window's entry generator run standalone on a clone of main at
**d859d82** on 2026-09-10, minus six."* **415 − 6 = 409. The comment names the right commit
and the right count.** (It was 253 at `dac8ebf`; the re-measure was needed and was done.)

### 5.7 The full dry run — the window reaches READY

The window supports `LIBRATION_DRYRUN=1` with `LIBRATION_REPO=<clone>`. I ran it on a fresh
clean clone of `main`, with `A`, `BANNER`, `DOORED`, `MSG` and the shared-temp path
redirected into my job's tmp so **nothing was written under `build/`**, the banner generated
by a patched copy of the fill writing to tmp, and one properly-named carried door report
staged so the `ndoors` gate could be passed:

```
-- DRY RUN: skipping the open-pull-request and protection checks
-- placeholder guard: no new token in any staged file (4 pre-existing token(s) kept)
-- package: 19 file(s) copied (1 record, 17 edits, 1 door reports)
-- mirror_check: CLAUDE.md ≡ AGENTS.md outside the harness blocks
-- tools/session.py compiles
-- NEVER_OPEN carries the sealed lane
-- HANDOFF_LOG: one entry appended
-- banner inserted at the top of ## Now
-- doors README re-derived: 42 files, 15 door / 10 coordinator / 17 unestablished
=== read-back ===
   fix_plan: +112 -0  (removed must be 0)
   dirty paths: 22  (expected 22 = package + fix_plan + HANDOFF_LOG + doors README)
   banner present whole and wrap-safe: 1
   restatement sites now pointing at the amendment: 20
   generated log entry: well-formed (415 words)
   banner prose: no duplication splice (1147 words, 0 repeated)
   session.py verify (repo-relative, pre-gate):
     62 of 64 checks hold; 2 FAILED. 1 warning, 1 note (neither is a check).
READY — gate with: …
```

**The dup-splice check on the banner passes: 1,147 words, 0 repeated in a row.** The
wrap-safe read-back finds the banner whole after the 76-column re-wrap.

**The two `session.py verify` FAILs are clone artifacts, confirmed by counterfactual.** On a
**clean clone of `main` with no package at all**, `verify` already reports `63 of 64 checks
hold; 1 FAILED` — the failure being *"campaign.repo names /Users/…/Libration AI Platform …
which is NOT the repository being verified"*. The second FAIL on the applied tree is *"the
tree is dirty: 17 paths"*, which is precisely what copying the package in does. **Neither
is a property of the package**, and the maker's §5.6 is accurate.

**Cleanup.** All generated banner and message files were written into my job's tmp and have
been deleted. `build/banner-ruling.txt`, `build/banner-ruling-as-doored.txt`,
`build/land-msg-ruling.txt` and `build/.pydoors-shared.py` **do not exist**; no
`__pycache__` was created under `build/ruling/`; the founder's checkout is unwritten and
still on `door-gate-captures-are-listed-not-read-…`.

**CHECK 5: PASS.** The fill and the window are the strongest pair in this campaign so far —
nine separate guards falsified, every one refusing by name.

---
## CHECK 6 (not charged, run anyway) — THE TESTS THE PACKAGE TOUCHES

Two of the eight harness adapters have their **section 3** edited — `bare-terminal.md`'s
scheduler bullet and `copilot.md`'s cloud-agent bullet — and section 3 is exactly what
`packages/spine/tests/test_adapter_sources.py` guards (*"every capability claim in a harness
adapter carries a source, or admits it has none"*). Run on the applied tree:

```
test_adapter_sources   Ran 17 tests   OK
test_door_files        Ran  9 tests   OK
test_session_tool      Ran 116 tests  OK
test_fictional_register Ran 12 tests  OK
```

`pytest` is absent on this machine, so the full gate suite is the Docker gate's to run; I
ran these four directly with the stdlib runner under `SPINE_TEST_WORKER=91`. I did **not**
run `test_readability_floor.py` or `corpus_harness.py`: both read
`exchange/sealed-lane/DIRECTED_FLOORS.md`, which this door may not open.

**The fictional-register guard is not vacuous — falsified.** I undotted one review id in the
applied tree's record and re-ran:

```
- ['exchange/RULINGS_2026-09-08.md']
+ [] : these files carry a TELEPHONE NUMBER outside 555-01xx, which is the range
       reserved for fiction. The value is deliberately not printed
FAILED (failures=1)
```

The guard reads the new record, and the dotting in items 12's two review ids is
load-bearing and correct.

`test_door_verdict.py` builds its own §4.7 stand-in in a temporary repository (`:84`,
`:537`); it does not read the real `exchange/THE_HANDOFF.md`, so the fact count change
breaks no test. **No test pins `NEVER_OPEN`** — the banner's claim *"no test pins the
tuple"* holds (`grep -rn 'NEVER_OPEN' packages/ evals/ crucible/` finds only an unrelated
test-method name in `test_campus_window.py:99`).

---

## DEFECTS — BLOCKING

### D-1 · `tools/door.py:223` tells the judge to run six checks; §4.7 now has seven

```python
# tools/door.py, build_brief(), the user turn:
f"YOUR MANDATE, read from exchange/THE_HANDOFF.md §4.7 at head:\n\n{rubric(root)}\n\n"
"Run all six. For check 6 (the capture) you have no capture in CI: say so and "
```

`rubric()` returns **facts 1…7** after this landing (measured). Three lines later the same
user turn says **"Run all six."** The landing's entire §4.7 contribution — the check the
founder's ruling 7 asks every records door to carry — is countermanded on every CI run.

- The maker's disclosed staleness is two **comments** (`:58`, `:171`), and
  `fill-banner-ruling.py`'s `STALESIX` marker measures exactly those two by grepping the
  string `"six checks"`. Line 223 says `"Run all six"`, is **not a comment**, and is
  **not counted**: `grep -c 'six checks'` = 2, `grep -n 'Run all six'` = 1 hit.
- The maker's report does not mention it (`grep -i 'all six' MAKER-REPORT.md` → no match).
- The landing immediately ahead does not cure it: `build/manifest/pkg/tools/door.py` carries
  `six checks` ×2 **and `"Run all six."` at its line 276**, byte-identical wording. After
  L4c the campaign parks at the buildout's door, so **nothing scheduled cures it**.
- Two claims are therefore false as written: `MAKER-REPORT.md` §2 *"It reaches
  `tools/door.py` with no code change"*, and `build/banner-ruling-draft.md:78` *"the new
  check reaches the door with no code change; __STALESIX__ of its own comments still say
  'six checks'"*.

**Cure (either):** (a) add `tools/door.py` to the package with `"Run all six."` →
`"Run all seven."` and the two comments cured in the same hunk — one hunk, and it retires
`STALESIX` entirely; or (b) keep `door.py` out and make the banner say plainly that the
seventh check does **not** reach the CI door until `tools/door.py` re-lands, and widen
`STALESIX` to count line 223 so the fill certifies the staleness that actually exists.
(a) is smaller and makes the banner's sentence true.

### D-2 · The door's review meta line does not name the effort

§4.7 fact 7 and `build/banner-ruling-draft.md:72` both assert *"the door's own review carries
a meta line naming what served **and the effort the run asked for**"*, and fact 7 then says
*"Record both."* Measured at `tools/door.py:343–346`:

```python
meta = ("_harness: %s; model served: %s; tokens in/out: %s/%s; notional API cost as "
        "the harness reports it: $%s_" % (head, served, tokens_in, ...))
```

Four fields; **no effort**. The review body is `head_line + "## THE DOOR'S REPORT" + meta +
text` (`:409`), posted from `door-report.md` (`door.yml:230`); `head_line` is
`# Records door — <base>..<head>` (`:376`). The effort is written once, at `:400`, into
`a.out` — `door-transcript.md`, the **uploaded workflow artifact** (`door.yml:189–194`).

Confirmed against the only records door that has discharged this check:
`build/model/doors/records-door-143.md:480` reads the effort from *"the transcript the
runner produced … `_model: best; effort: xhigh; …_`"* and from `gh variable list` (`:473`) —
**never from the review**.

**Cure:** name each half where it lives — the served model in the review's meta line, the
requested effort in the run's `door-transcript.md` artifact (and/or `gh variable list`, with
its `updated_at`, since that reads present state rather than run-time state). One clause in
the fact, one in the banner.

---

## ADVISORIES — NON-BLOCKING

**A-1.** Three lines added to `exchange/THE_HANDOFF.md` run to 105, 109 and 97 columns
against that file's ~78-column body wrap — while the maker reflowed item 10 of the record
for a 106-column line for exactly that reason. No lint enforces it (no line-length setting
anywhere, no `ruff`/`flake8`/`black` step in any of the three workflows) and `main` already
carries 19 such lines in that file, so nothing fails; it is an inconsistency of hand.

**A-2.** `MAKER-REPORT.md` §6 says *"the two [`__pycache__`] that exist, `build/harness/`
and `build/arch/tools/`, are dated 2026-09-05"*. There is a **third**,
`build/arch/packages/spine/tests/__pycache__`, dated 2026-09-06. All three predate this
landing by days; none is under `build/ruling/`. A miscount in a disclosure, not a defect.

**A-3.** `pkg/exchange/RULINGS_2026-09-08.md:538` — item 12's open item (6) — reads
*"without which **checks 2 and 6** of §4.7 read NOT ESTABLISHED in every verdict it posts."*
This landing adds a third: `call_harness()` passes `--tools ""` (`:277`, *"no tools at
all"*), so the CI door can neither read a review, nor download an artifact, nor run `gh`.
After L4c it is **checks 2, 6 and 7**. A count wrong on arrival, in the same file that adds
the third.

**A-4.** Item 12's preamble claims *"each fact below has a file a later reader can
retrieve."* Five of its ten citations name campaign-workspace paths that are **not in the
repository and are not staged to enter it** — `build/identity/doors/scripts-door-phase2.md`,
`build/manifest/DESIGN.md`, `build/manifest/doors/code-door-manifest.md`,
`build/harness/research/live-judgement.md`, `build/harness/DESIGN.md`
(`git ls-tree --name-only main | grep '^build'` → nothing). The last two land as
`evidence/identity/harness/…` and could simply be renamed; the other three are the hand's
working record and should be marked as such. The record itself quotes the standard it
misses: *"a ruling whose source text is not retrievable cannot be re-examined."*

**A-5.** The record's own title (line 1) reads *"— 2026-09-08, RATIFIED AND EXTENDED
2026-09-09 (recorded by the hand on 2026-09-09)"* while the file now carries Rounds 6, 7 and
8, all 2026-09-10, and its own closing paragraph says *"items 7 to 11 on 2026-09-10."* The
banner draft was re-based for this; the file's title was not. Inherited, not introduced —
but this is the landing that puts the file into canon.

---

## COULD NOT VERIFY

1. **Item 10's reflow preserved every word.** The pre-reflow bytes (the maker's before-sha
   `6c75cad6…`, 468 lines) exist nowhere I could find — searched `$CLAUDE_JOB_DIR/tmp` and
   the whole campaign tree by sha256, and by the record's own first line. The claim rests on
   the maker's in-code guard. Everything measurable on the after side agrees with it
   (15 lines, longest 80, no seam), and the post-reflow copy **was** found, which let me
   verify items 1–11 to the byte (§4.2) — a stronger result than the maker's own report
   offers.
2. **The full gate suite.** No `pytest` on this machine; the Docker gate is the oracle. I
   ran four relevant suites with the stdlib runner (154 tests, all green) and falsified one.
3. **`test_readability_floor.py` and `corpus_harness.py`** — both read
   `exchange/sealed-lane/`, which this door may not open. Not run, by the charge's own rule.

---

## WHAT THE LANDING STILL LACKS BEFORE ITS GATE

1. **The two landings ahead must merge.** `gh pr list` shows **#144 open** — *"door: gate
   captures are listed, not read…"*, the manifest landing. The window refuses while any pull
   request is open (`ONE LAND AT A TIME`). L4b, the proof's evidence, follows it. Both must
   land first.
   *The re-base survives both — verified independently, not taken from the maker:* the
   manifest package (5 files) and the proof packages (`pkg` 42, `pkg-next` 20) have
   **zero overlap** with the 17 pinned paths, so `fill-banner-ruling.py`'s `BASE` will not
   refuse after either merge.
2. **The carried door reports do not exist.** `NEWDOORS 0`, `DOORNAMES none`; the window
   refuses at `[ "$ndoors" -ge 1 ]`. They are the **proof landing's** reports, not yet
   written. Two further conditions on them, both proved by injection: each must match a
   naming rule in the shared `PYDOORS` block (an unclassifiable name gave
   `REFUSE: evidence/doors holds files this window cannot classify`) and each must be
   **declared in `build/doors-provenance.py`**, whose 44-entry dict is hand-maintained (the
   manifest landing's three are already in it).
3. **The banner is not written and not doored.** `build/banner-ruling.txt`,
   `build/banner-ruling-as-doored.txt` and `build/land-msg-ruling.txt` **do not exist** —
   `--write` has never been run, correctly. The window refuses on each in turn, and then on
   `cmp -s "$BANNER" "$DOORED"`.
4. **The banner must be re-filled last, not now.** `DOORNAMES`, `NEWDOORS`, `DOORSAFTER` and
   `TOTALPATHS` all change the moment the door reports are staged, and `MAINSHA`,
   `DOORSBEFORE`, `EVIDENCEFILES` and `STALESIX` are read from `main` and move when #144 and
   L4b merge. Fill → door the banner → snapshot it → open the window, in that order.
5. **No banner door has run on L4c.** This report is the code door only.
6. **This landing carries no door report of its own** — by design; the banner says the
   buildout's first landing carries L4c's doors.
7. **D-1 and D-2 must be cured and the banner re-drafted** before any of the above is worth
   doing, since both change the banner's text.

---

## ON THE CHARGE'S OWN PREMISE — one correction

The charge asked me to confirm `pkg/AGENTS.md ≡ pkg/CLAUDE.md` **byte-for-byte**. They are
not, they cannot be, and they are not so on `main` either: the pair is one canonical body
plus one marked harness block each (`CODEX ONLY` / `CLAUDE CODE ONLY`), and
`tools/mirror_check.py` contains a falsification case requiring the two labels to **differ**.
The invariant is identity **outside** the harness blocks, and that is what the window checks
and what holds. Recorded so no later door is sent looking for the wrong thing.

---

## WHAT IS RIGHT WITH THIS LANDING

Stated because a refusal on two clauses should not be read as a refusal of the work. The
re-base is exact to the hunk and cures a live reversion of #142's §4.6 that a full-file
overwrite would have made silently. All 17 sha256 pins hold. The record's items 1–11 are
byte-identical to the previous copy but for two filled blanks, and the date register the
maker chose is the only self-consistent one — provable from inside the file. Item 12's
every fact traces to a source I read. The fill and the window are the strongest pair this
campaign has produced: **nine guards falsified by injection, every one refusing by name**,
and a `FLOOR` re-measured to the word on the right commit. The `door.yml` change is not only
comment-only but yields a **structurally identical parsed YAML tree** — closing an item the
maker had to leave open. The founder's marks are untouched: 378 ⌁ and 318 ⚑ before and
after, zero removed lines carrying either.

Both defects are one clause each, and both are in text this landing writes.

---

**Verdict.** Two blocking defects stand. D-1 defeats the landing's own purpose on every CI
run and no scheduled landing cures it; D-2 states as fact something the program does not do,
in canon a door reads at run time and in the banner the founder will read. A verdict of
"SAFE with a defect" is not a landing.

CODE REFUSED

# ROUND 2 — 2026-09-10, after the maker's DELTA

- **Door:** same code door, resumed once. Model **claude-opus-5[1m]**, max effort, ponytail full.
- **Base moved:** `main` = **`a1b6a4f`** (#144, "the door manifests captures", merged). Clone
  re-fetched; `main`'s `tools/door.py` is now the manifest version.
- **Object:** 20 files — 19 tracked re-bases + the new record. `tools/door.py` and
  `packages/spine/tests/test_door_verdict.py` join the package.
- **Round 1 verdict:** `CODE REFUSED` on D-1 and D-2, with advisories A-1…A-5.

**All eight stated shas match what I measured** (`door.py` `88105932…`, witness `85472bc0…`,
`THE_HANDOFF.md` `08423801…`, record `19f23f3a…`, banner draft `75a18561…`, land-msg
`e72aeb42…`, fill `06acc5fb…`, window `046f9fae…`), and `main:a1b6a4f`'s copies of the two
new files are `80fb1cf6…` / `a8bc3c0b…` as the maker states.

---

## R2-a · THE TWO NEW FILES AGAINST `main` a1b6a4f

### `tools/door.py` — 4 hunks, all four the named cures, nothing else

| # | line (main) | what |
|---|---|---|
| 1 | `:55–72` | the module docstring paragraph: **"six" deleted**, "(seven from this landing)" inserted, and the clause *"and the brief tells the judge to run every check the mandate lists, never a fixed number"* added; the paragraph re-wrapped at 80 |
| 2 | `:197` | `rubric()`'s `CouldNotJudge` message: *"§4.7's six checks"* → *"§4.7's checks"* |
| 3 | `:276` | **D-1's cure** — `"Run all six."` → `"Run every check the mandate above lists, numbered as it numbers them."` |
| 4 | `:398–404` | **D-2's cure** — the meta line gains `effort requested: %s` and `effort` joins the format tuple, under a 5-line comment explaining that the harness's JSON never reports effort so the value is the one passed to the call |

**Hunk 1 is a re-wrap and I proved it.** A word-level `difflib` diff over the whole
re-wrapped paragraph returns exactly **three** opcodes and no others:

```
delete   'six'
insert   '(seven from this landing)'
replace  'it,'  ->  'it — and the brief tells the judge to run every check the
                     mandate lists, never a fixed number —'
```

Every other word of that paragraph is byte-identical. No meaning moved under cover of the
re-wrap.

### `packages/spine/tests/test_door_verdict.py` — 3 hunks, additive only

One docstring paragraph (*"THE RUBRIC'S LENGTH IS THE CANON'S BUSINESS, NEVER THE
PROGRAM'S"*) and the four new tests. **Nothing removed** — no `-` line in the whole diff.

### The tests, run by me — 46 green on both interpreters

Applied the package to a fresh clone of `a1b6a4f` and ran under the charged worker id:

```
SPINE_TEST_WORKER=734  python3.14 -m unittest discover … -p 'test_door_verdict.py' -t .
    → Ran 46 tests in 16.962s   OK      (Python 3.14.3)
SPINE_TEST_WORKER=734  python3.12 …
    → Ran 46 tests in 16.387s   OK      (Python 3.12.14)
```

`main`'s own copy, measured in the untouched clone: **42 tests, OK**. So 42 → 46 is real.
All five effort/mandate-related tests listed by name and green.

### The two mutations — repeated, and each gives exactly 2 failures

**Mutation 1** (restore `"Run all six."`) → `FAILED (failures=2)`:
`test_the_brief_orders_every_check_the_mandate_lists_not_a_fixed_number` (the new order
string absent) and `test_the_mandate_carries_every_fact_the_canon_lists_whatever_the_count`
— the latter's message is the exact defect I refused on in round 1:

```
AssertionError: 'six' unexpectedly found in ', read from exchange/THE_HANDOFF.md §4.7
at head:\n\n1. **Shape** … 7. **Fact 7** — stand-in.\n\nRun all six. For check 6 …'
   : no count word may sit between the mandate and the paths
```

**Mutation 2** (drop `effort requested` from the meta line) → `FAILED (failures=2)`:
`test_the_meta_line_names_the_effort_the_run_asked_for` and
`test_the_meta_lines_effort_is_the_fallback_when_no_variable_is_set`, the latter reporting
`'effort requested: max' not found in "…_harness: claude; model served: claude-fable-5-1;
tokens in/out: 111/222; …_"`.

Both files restored and re-hashed to `88105932…` afterwards. **The cures have witnesses that
go red without them.**

> **A process note against myself.** My first attempt at these mutations was invalid: I ran
> `git stash -u` in my own clone, which silently reverted the package, so the "anchor not
> found" errors and the 42-test counts in that attempt measured `main`, not the package. I
> caught it, restored, and re-ran. The numbers above are from the corrected run. (The
> charge's "never `git stash`" is about the founder's checkout; I still should not have
> reached for it.)

---

## R2-b · THE RUBRIC AND THE BRIEF

Built the **real** brief with `door.build_brief()` on the applied clone:

```
rubric():               facts ['1','2','3','4','5','6','7']
mandate region facts:   ['1','2','3','4','5','6','7']
count words between "YOUR MANDATE" and "PATHS CHANGED":
   'six' False · 'seven' False · 'all six' False · 'all seven' False · 'Run all' False
```

**The order sentence, quoted verbatim from the brief the judge receives:**

> Run every check the mandate above lists, numbered as it numbers them. For check 6 (the
> capture) you have no capture in CI: say so and mark it NOT AVAILABLE, not failed. For
> check 2 (doored bytes), compare against any sha a carried door report states; if none is
> stated, say NOT ESTABLISHED.

**D-1 is cured.** The rubric's length is now the canon's business. The two later references
to "check 6" and "check 2" are references to *particular* checks by their own numbers, not a
count of the set — which is what the order sentence's *"numbered as it numbers them"*
licenses.

---

## R2-c · THE META LINE

From `tools/door.py` in the package:

```python
meta = ("_harness: %s; model served: %s; effort requested: %s; tokens in/out: %s/%s; "
        "notional API cost as the harness reports it: $%s_"
        % (head, served, effort, tokens_in, usage.get("output_tokens", "?"),
           payload.get("total_cost_usd", "?")))
```

`effort` is `call_harness`'s own parameter — the value that went to `--effort` on argv — and
the report posted as the review body is `head_line + "## THE DOOR'S REPORT" + meta + text`
(`:409`), which `door.yml:230` posts. **The review now names both.**

§4.7 fact 7's sentence — *"the door's own review carries a meta line naming what served and
the effort the run asked for"* — is therefore **now true of the review body**. It was false
in round 1; it is true now. **D-2 is cured.**

The parenthetical *"(`model served: …`, read back from the harness's own answer, not from
the request)"* remains correctly attached to the served half; the effort is by definition
from the request, and the field is literally named `effort requested:`. No overclaim
remains.

---

## R2-d · THE CANON DELTAS RE-VERIFIED

**`exchange/THE_HANDOFF.md` vs `main:a1b6a4f`** — still 7 hunks, same classes (6 amendment
pointers + the §4.7 seventh fact). §4.5 through §4.7 is **still byte-identical to main**,
sha256 `cf710894383510d4ab199f193df64e35c3753f6250a72092eca7f32b3c2ff9ff` on both sides —
unchanged from round 1. #142's ten check runs and condition 3 survive.

**A-1 cured.** Longest **added** line is now **81** columns; lines over 82: **0**. The three
offenders (105, 109, 97) were re-broken — the hand's-reading paragraph, the RESUMED block
and the four-sentences block — and the words are the same ones I quoted in round 1.

**The record vs my round-1 baseline `RULINGS.reflowed.bak`** (still 469 lines, sha
`61d10423…`, untouched):

```
187c187   190c190   458a459,512   459a514,555   462c558   467,469c563,567

differing lines in 1..457: [187, 190]
  187: '…did so on __PROOFDATE__…'  ->  '…did so on 2026-09-10…'
  190: '…step 9 was run on __FLIPDATE__**…'  ->  '…step 9 was run on 2026-09-10**…'
```

**Items 1–11 are still byte-identical but for the two token fills.** The delta touched only
Round 8 and the closing paragraph, which is where A-3 and A-4 live. 12 items; 0 surviving
placeholders; 0 undotted ten-digit runs; the closing paragraph still counts twelve.

**A-3 cured** (`:539–542`):

> (6) read-only tools for the CI door, without which **checks 2, 6 and 7** of §4.7 read NOT
> ESTABLISHED or NOT AVAILABLE in every verdict it posts — check 7 arrives with this
> landing, and a judge with no tools can no more run `gh variable list` than it can run `cmp`

**A-4 cured, and I nearly mis-reported it.** My first pass grepped line-by-line for the
maker's stated disclosure sentence and found nothing. Re-checked **wrap-safe** (strip,
join, then match) it is present verbatim:

> …(`evidence/identity/protection-put-refused-20260910T071438Z.json` and
> `evidence/identity/protection-before-20260910T073008Z.json`; that door's own report,
> `build/identity/doors/scripts-door-phase2.md` round 12, **stays in the campaign directory
> and is not landed**).

Item 12's ten citations now resolve: `evidence/doors/records-door-143.md` is **already on
`main`** (landed in #144); the other seven `evidence/…` paths are all staged in
`build/proof/pkg/` (the proof's evidence landing, which lands before this one) — I located
each one; and the single `build/…` path says in the record itself that it does not land.
The universal in item 12's preamble is now honest.

---

## R2-e · THE FILL AND THE WINDOW

### The fill — exit 0, and my own numbers agree

Independent numstat over all 19 edited files: **33 hunks, +223, −36** — the fill's
`HUNKS 33 / ADDLINES 223 / DELLINES 36` exactly. `EDITED 19`, `TOTALPATHS 23`, `SITES 17`
(unchanged: neither new file names the record), `FACTS 7`, `SIXSITES 3`, `SIXLEFT 0`,
`TESTSOLD 42`, `TESTS 46`, `METAEFFORT named`, `MAINSHA a1b6a4f`, `REBASE 19 file(s) pinned`.
`DOORSBEFORE`/`DOORSAFTER` moved 41 → 44 and `EVIDENCEFILES` 240 → 243 with #144, as they
should.

**All 19 re-base pins re-derived by me against `main:a1b6a4f` — mismatches: NONE.**

`_six()` counts `"six checks" + "Run all six"`, which is all three sites; it does not and
should not count the docstring's `(seven from this landing)`, which is a dated statement of
what this landing does, not a rule.

### Five fill guards falsified by injection

| # | injected | refusal |
|---|---|---|
| F-1 | `"Run all six."` restored in the staged `door.py` | `REFUSE: the staged tools/door.py still hard-codes six in 1 place(s); the seventh fact would be countermanded` |
| F-2 | `effort requested` dropped from the staged meta line | `REFUSE: the staged tools/door.py's meta line does not name the effort; §4.7's seventh fact asks the review for it` |
| F-3 | witness differs from `main` but adds no `def test_` | `REFUSE: the staged witness file adds no test; the cure has no witness` |
| F-4 | `main` moved under the **two new** pins | `REFUSE: main has moved under the package … packages/spine/tests/test_door_verdict.py: main is 6c4f5ddb3554, pinned a8bc3c0b94b0 / tools/door.py: main is efee27eac0e2, pinned 80fb1cf6f3e6` |
| F-5 | `main`'s `door.py` cured upstream, pin re-taken | `REFUSE: main's tools/door.py hard-codes six nowhere — a later landing cured it; re-word the banner, this landing no longer cures anything` |

(F-3 needed two attempts: a witness made *byte-identical* to `main` is caught one guard
earlier, by the numstat check — and again by the window's `cmp -s` refusal. Layered, not a
gap. F-5 likewise needed the pin re-taken to reach past F-4.)

### The window

`bash -n` **SYNTAX OK**. Both new paths join the EDITS case branch; the `nedits` floor is
**19**; `py_compile` covers `tools/session.py`, `tools/door.py` and the witness — I ran it
on both interpreters, **all three compile on 3.14 and 3.12**.

**FLOOR re-measured** by the prescribed method on a **clean clone of `main` at `a1b6a4f`**:

```
clean clone HEAD: a1b6a4f
GENERATED ENTRY WORDS: 505 | FLOOR should be: 499 | repeated: none
```

The window declares `FLOOR = 499` and its `FLOOR_MEASURED` comment names **505 words** and
**`a1b6a4f`**. Correct on both counts.

**The `PYRUB` guard — all three arms falsified:**

| # | injected | refusal |
|---|---|---|
| P-1 | fact 7 stripped from the staged canon | `REFUSE: §4.7 gives the door 6 facts; this landing lands seven` |
| P-2 | a hard-coded six left in `door.py` | `REFUSE: tools/door.py still hard-codes the number of checks in 1 place(s)` |
| P-3 | the meta line loses the effort | `REFUSE: tools/door.py's review meta line does not name the effort requested` |

**The defect class I refused on in round 1 is now guarded at the window itself**, on the tree
as it will be gated — not merely fixed in the file.

### The dry run — READY

Fresh clone of `a1b6a4f`, package plus one properly-named carried door report, banner from a
copy of the fill writing **into tmp only**:

```
-- package: 21 file(s) copied (1 record, 19 edits, 1 door reports)
-- mirror_check: CLAUDE.md ≡ AGENTS.md outside the harness blocks
-- tools/session.py, tools/door.py and its witness compile
-- the door's rubric carries 7 facts; no fixed count in door.py; the meta line names the effort
-- NEVER_OPEN carries the sealed lane
-- HANDOFF_LOG: one entry appended
-- banner inserted at the top of ## Now
-- doors README re-derived: 45 files, 18 door / 10 coordinator / 17 unestablished
=== read-back ===
   fix_plan: +126 -0  (removed must be 0)
   dirty paths: 24  (expected 24)
   banner present whole and wrap-safe: 1
   generated log entry: well-formed (505 words)
   banner prose: no duplication splice (1296 words, 0 repeated)
READY
```

---

## R2 · THE ROUND-1 CHECKS RE-RUN AGAINST THE NEW BASE

| check | result at `a1b6a4f` |
|---|---|
| `door.yml` comment-only | **0** non-comment changed lines; `ruby -ryaml` → **PARSED TREES IDENTICAL** |
| the mirror | `verify_mirror` → **HOLDS** |
| `NEVER_OPEN` | exact 4-tuple, **True** |
| `SEALED` | **unchanged** from `main`, 12 entries |
| founder's marks | `main` **381 ⌁ / 321 ⚑**; applied tree **381 ⌁ / 321 ⚑**; **0** removed lines carrying a mark across all 19 diffs; mark-bearing lines byte-identical in both files that hold them |
| §4.5 / §4.6 | byte-identical, sha `cf710894…` |
| `__pycache__` under `build/ruling/` | **0** |
| `build/banner-ruling.txt`, `-as-doored.txt`, `land-msg-ruling.txt` | **absent** — nothing written to `build/`; all generated artefacts stayed in job tmp |
| founder's checkout | unwritten; `tools/__pycache__` mtimes still 14:43 / 14:48 / 14:50 |

---

## ROUND 2 — DEFECTS

**None.** Both blocking defects are cured, each with a witness that goes red without it and,
for D-1's whole class, a new window guard. All five round-1 advisories are addressed:
A-1 (re-wrapped, longest added line 81), A-3 (checks 2, 6 **and 7**), A-4 (landed paths, the
one exception disclosed in the record) — and A-2 and A-5 below.

## ROUND 2 — ADVISORIES

**A-2 (round 1, carried, unchanged).** The maker's `__pycache__` disclosure named two
directories; there are three (`build/arch/packages/spine/tests/__pycache__`, 2026-09-06).
All predate the landing; none under `build/ruling/`. Cosmetic.

**A-5 (round 1, carried, still open).** The record's own title still reads *"THE FOUNDER'S
RULINGS — 2026-09-08, RATIFIED AND EXTENDED 2026-09-09 (recorded by the hand on
2026-09-09)"* while the file carries Rounds 6–8, all 2026-09-10, and its own closing
paragraph says *"items 7 to 11 on 2026-09-10."* Inherited, one line, non-blocking — but this
is still the landing that puts the file into canon, and the banner was re-based for exactly
this.

**A-6 (new, minor).** `test_the_mandate_carries_every_fact_the_canon_lists_whatever_the_count`
asserts `assertNotIn("six", …)` on the mandate region under the message *"no count word may
sit between the mandate and the paths"* — but bans only `six` there, not `seven`. The gap is
closed by its sibling
(`test_the_brief_orders_every_check_the_mandate_lists_not_a_fixed_number`, which bans
`Run all six`, `Run all seven`, `all six` and `all seven`), so the pair covers the class.
The assertion message is broader than the assertion; combined coverage is adequate.

**A-7 (new, minor).** The cure removed a hard-coded "six" from the docstring and introduced
`(seven from this landing)` in the same sentence. It is self-dating prose about what this
landing did, not an instruction to the judge, and it lives nowhere the brief reaches — so it
cannot countermand the rubric the way `"Run all six."` did. It will nonetheless read oddly
after an eighth fact. Neither `_six()` nor `PYRUB` counts it, correctly.

## ROUND 2 — COULD NOT VERIFY

1. **That a judge obeys the new order.** *"Run every check the mandate above lists"* is an
   instruction to a model. The witnesses prove the sentence is in the brief and that no fixed
   number is; whether seven checks then get run is the first CI run's evidence. I carry the
   maker's own hedge verbatim rather than resolving it.
2. **That a real `claude` prints what the fake prints.** Every test drives a fake `claude`
   on `PATH`. The meta line's *shape* is `door.py`'s own and I read it from the source; the
   claim that the harness JSON never reports effort is read from
   `build/harness/research/*` and `main`'s comments, not from a live run.
3. **`pytest` is still absent**; `unittest discover` was the runner, on both pinned
   interpreters. The Docker gate remains the oracle for the full suite.
4. **Item 10's reflow word-identity** (round 1 §4.4) — the pre-reflow bytes still do not
   exist. Unchanged.

## WHAT THE LANDING STILL LACKS

1. **The proof's evidence landing (L4b) must merge first.** `build/proof/pkg/` holds seven of
   item 12's cited paths. No pull request is open right now (#144 merged), so this landing is
   not blocked by the one-land-at-a-time rule today — but the citation order still requires
   L4b first.
2. **The carried door reports do not exist.** `NEWDOORS 0`, `DOORNAMES none`; the window
   refuses at `[ "$ndoors" -ge 1 ]`. Each must also match a `PYDOORS` naming rule and be
   declared in `build/doors-provenance.py`.
3. **The banner is unwritten and undoored.** `build/banner-ruling.txt`,
   `build/banner-ruling-as-doored.txt` and `build/land-msg-ruling.txt` do not exist —
   correctly. The window refuses on each, then on `cmp -s "$BANNER" "$DOORED"`.
4. **The snapshot.** `banner-ruling-as-doored.txt` must be taken *after* the banner door
   returns, and the fill re-run last: `DOORNAMES`, `NEWDOORS`, `DOORSAFTER` and `TOTALPATHS`
   all move when the door reports are staged, and `MAINSHA`, `DOORSBEFORE`, `EVIDENCEFILES`,
   `SIXSITES` and `TESTSOLD` all move if `main` moves again. Fill → door → snapshot → window.
5. **No banner door has run on L4c.** This report is the code door only.
6. **This landing carries no door report of its own** — by design; the buildout's first
   landing carries L4c's.

---

**Verdict.** Both blocking defects of round 1 are cured at the root, not at the symptom: the
program no longer fixes the number of checks anywhere, the review names the effort, four
witnesses go red without the cures, and the window now refuses the whole defect class on the
tree it is about to gate. I re-derived every number rather than reading it, falsified eight
guards by injection, and found nothing blocking. Three advisories stand, all cosmetic, none
touching a claim the landing makes.

CODE SAFE

---

# ROUND 3 — delta on item 12

- **Door:** same code door, resumed a second time. Model **claude-opus-5[1m]** (Opus 5, 1M
  context), effort **max**, ponytail full. Independent of the coordinator that made the
  change; nothing below is taken on its word.
- **Object:** one file — `build/ruling/pkg/exchange/RULINGS_2026-09-08.md`, the new canon
  record this landing adds (absent from `main`).
- **Base:** `main` = **a1b6a4f** (#144), unmoved since round 2. Read through a fresh
  read-only clone at `…/tmp/code-door-ruling-r3-clone`; the founder's checkout was not
  touched by any git command.
- **Round 2 verdict:** `CODE SAFE`.

---

## R3-a · THE DELTA IS EXACTLY THE TWO DECLARED EDITS — VERIFIED MECHANICALLY

**I kept the round-2 bytes, and found five identical copies of them.** Hashing every file
under my job tmp whose first line is the record's own first line:

```
19f23f3ab2ba880296bf43e6867b6204ad5c414f35c9b456d2414f95a59bec57   567 lines
  check-clone/…  applied2/…  fg2/pkg/…  windry2/repo/…  windry2/pkg/…   (five copies, one sha)
a36cacab6078f055…                                        563 lines  (round 1's bytes)
61d104232d3c9840…                                        469 lines  (the reflow baseline)
```

`19f23f3a…` **is the figure I recorded at round 2** (round-2 header: *"record `19f23f3a…`"*).
So the round-2 bytes are reconstructible, and the "nothing else moved" claim is testable
directly rather than against my own quotations.

**Staged file today:** 589 lines, 40,376 bytes, sha256
`5f79e98a39579bf8997e82993d8c030740a5e9bb4c801b128073f8b4f4167c68`.

**`diff -u` round-2 → staged returns exactly two hunks, +23 / −1**, and nothing else:

- `@@ -495,6 +495,26 @@` — the new paragraph, inserted **immediately after** the line
  `(\`evidence/identity/harness/research/probe-best-after-ci.md\`).` and **immediately
  before** `**The flip refused once, loudly, and the protection was untouched.**` Exactly
  the declared position.
- `@@ -523,7 +543,9 @@` — one line removed, three added. The removed line, whole:
  `    order of priority: (1) whether a setup token can reach Fable at all; (2)`

**The revert.** I copied the staged file, applied `patch -R` with the delta, and hashed:

```
reverted sha256: 19f23f3ab2ba880296bf43e6867b6204ad5c414f35c9b456d2414f95a59bec57  (567 lines)
round-2 sha256 : 19f23f3ab2ba880296bf43e6867b6204ad5c414f35c9b456d2414f95a59bec57
cmp -s → IDENTICAL
```

**"Nothing else moved" — VERIFIED, to the byte.** Items 1–11, Rounds 1–7, the flip
paragraph, the diff-cap paragraph, open items (2)–(8) and the closing twelve-item paragraph
are byte-identical to what I doored at round 2.

**Hygiene of the 23 added lines:** 0 trailing whitespace, 0 tabs, 0 CR, longest line **79**
columns (the record's own wrap is ~80 — A-1's class does not recur), file ends in a newline,
**0** removed lines carrying a founder ⌁ or ⚑ mark, **0** surviving `__TOKEN__` placeholders.

## R3-b · EVERY FACT IN THE NEW PARAGRAPH, DRIVEN TO THE ARTIFACT

Read from the GitHub API and the run's own uploaded artifacts, never from the coordinator.

| claim in the new paragraph | artifact | verdict |
|---|---|---|
| "The proof's evidence landing, **#145**" | `pulls/145`: title *"proof: the identity's proof evidence and the harness records land…"*, base `main`, head `1626bf2`, **state open, not merged** — and the paragraph asserts no merge | **traces** |
| "ran its door with the repository variable `DOOR_MODEL=fable` (set 10:13:43Z)" | `gh variable list`: `DOOR_MODEL  fable  2026-09-10T10:13:43Z`; the API gives `created_at == updated_at == 2026-09-10T10:13:43Z` — set once, **before** the run began at 10:56:42Z | **traces** |
| "`DOOR_EFFORT=xhigh` and `DOOR_HARD_TIMEOUT=2800` as above" | `DOOR_EFFORT xhigh 06:02:33Z`, `DOOR_HARD_TIMEOUT 2800 06:02:32Z` — the two values item 12 already names as the cure | **traces** |
| "the App's APPROVE — review id **51663·07677**" | `pulls/145/reviews` (LIST): **one** review, `id 51663·07677`, `state APPROVED`, `user libration-door[bot]`, `type Bot` | **traces**; the id dots correctly |
| "at 11:07:08Z" | `submitted_at 2026-09-10T11:07:08Z` | **traces** |
| "last line `RECORDS SAFE`" | the review body's last line, and `door-report.md` in the run artifact | **traces** |
| "the Judge step 10 minutes and 4 seconds" | `gh run view 34468·683091 --json jobs`: step 7 **Judge**, `10:57:01Z → 11:07:05Z` = **604 s = 10 m 4 s** | **traces — exact** |
| the meta line, quoted | the live review body's `_harness: …_` line, compared **byte for byte, wrap-safe**, against the record's quote (159 chars) | **traces — identical** |
| the run really asked for `fable` | the run's own uploaded `door-transcript.md`: `_model: fable; effort: xhigh; brief written before the call, per §4.10; manifested: 38_` | **traces** — the request, not just the result |
| "A setup token CAN reach Fable" | the repository holds **three** secrets, names only: `CLAUDE_CODE_OAUTH_TOKEN`, `DOOR_APP_ID`, `DOOR_APP_PRIVATE_KEY` — **no `ANTHROPIC_API_KEY`**, and `door.yml:166` requires its absence. So the harness that served `claude-fable-5-1` was authenticated by the setup token | **traces** |
| "`fable` by name served Fable **on the same path**" | `git diff pr143 pr145 -- .github/workflows/door.yml` → **empty**; `tools/door.py` changed 69/9 lines between the two heads but **not one line** of the `--model` / `--effort` argv region. Same workflow, same `ubuntu-latest`, same secret, same argv shape — only the variable's value differs | **traces, and stronger than the paragraph claims** |
| "`best` resolved to Opus on the runner at 06:49:28Z" | `pulls/143/reviews`: `id 51636·04680`, `APPROVED`, `06:49:28Z`; its meta line names `claude-opus-5`. The record's quote of that meta line is byte-identical to the live review | **traces** — the paragraph's "at 06:49:28Z" and "Opus" both match |
| (#143's other review, quoted earlier in item 12) | `id 51632·79647`, `COMMENTED`, `06:00:56Z` — the id item 12 already carries | **traces** |
| "an explicit `fable` has no fallback … exits 2 and posts a COMMENT, where `best` would have merged on Opus" | `claude-code-github.md:171` — `best` = *"the model the `fable` alias resolves to where Fable is available to you, **otherwise the same model as `opus`**"*, `fable` = *"Uses the Fable model for your provider"*, no fallback stated; `:202` — `-p` exits **4** at the cap. `tools/door.py:352` maps exit 4, `:358` maps **any** non-zero exit, to `CouldNotJudge` → `could_not_judge()` → exit 2 → COMMENT | **traces** — the counterfactual is properly hedged as *"would have"* |

**Item 7's rule, quoted whole (wrap-safe) and checked against the paragraph's claim.**
Item 7 reads: *"No file may pin the door's model as a permanent fact. The mechanism that
honours this is a repository variable (`DOOR_MODEL`, and `DOOR_EFFORT` once the seam carries
effort) re-pointed by the hand when a more capable model ships…"* The paragraph says
*"`DOOR_MODEL=fable` stays set — a variable, not a file, so item 7's rule holds"*. **It
claims no more than item 7 says**: the variable is item 7's own named mechanism, and `fable`
is an alias rather than a version-pinned id, so it does not go stale the way a file would.
The one imprecision is that "a variable, not a file" is the ground for only half of item 7's
rule; the model-capability half and the effort half are established elsewhere in the record
(items 7 and 12) and are in fact satisfied (`fable` → Fable 5.1, `xhigh` = second-highest).
Not an overclaim.

## R3-c · THE COUNT, THE IDS, THE RETIRED STRINGS, THE FILL

- **"eight of them" — still eight.** Parsed the closing list wrap-safe: the count word is
  `eight`, and the markers found in order are `(1) (2) (3) (4) (5) (6) (7) (8)` — intact, no
  duplicate, no gap. The re-wording touched only (1)'s text.
- **The re-worded (1) is the question that remains.** Old: *"whether a setup token can reach
  Fable at all"* — now answered. New: *"why `best` served Opus on the runner when `fable` by
  name reaches Fable there, settled only by a second `best` run on the runner — until then
  `DOOR_MODEL=fable` stays set, at the cost above."* That is exactly the residue the body
  paragraph names, and the two agree.
- **Ten-digit ids.** `grep -oE '[0-9]{10}'` over the whole file: **0 undotted runs**. Three
  dotted ids, and every one compared digit for digit against the id the API returns —
  `51632·79647` ✓, `51636·04680` ✓, `51663·07677` ✓ (all three ids are written dotted in
  this report for the same reason the record writes them so). The fictional-register guard
  is respected by the new paragraph.
- **The two retired claim strings.** Extracted `packages/spine/tests/test_corpus.py`'s
  `stale` tuple with `ast.literal_eval` rather than by eye — **2 entries**, lengths 23 and
  24. Occurrences in the record: **0 and 0**, both raw and wrap-safe (strip, join, match).
  Neither string is printed here.
- **The fill, dry, from the campaign directory.** `python3 build/fill-banner-ruling.py` →
  **exit 0**, `RULINGS 12`, `RATIFIED 5`, **`REFUSE` count 0**. Also unmoved from round 2
  where it should be: `FACTS 7`, `SIXLEFT 0`, `SIXSITES 3`, `METAEFFORT named`,
  `MAINSHA a1b6a4f`, `REBASE 19 file(s) pinned`, `MIRROR holds`, `NEVEROPEN 4`, `SEALED 12`.
  (`NEWDOORS` has moved 0 → 2 since round 2 — `banner-door-proof.md` and a scripts door —
  so the window's `ndoors` gate now has candidates. Outside this round's charge; noted only
  as state.)
- **No `__pycache__` left behind.** `find build -name '__pycache__' -newermt '2026-09-10
  00:00'` → **nothing**, before and after my run. The three that exist under `build/` are
  the pre-existing ones (2026-09-05/06). The fill's `sys.dont_write_bytecode = True` holds;
  nothing needed removing.

---

## ROUND 3 — REFUSED

### R3-1 (BLOCKING) · The record describes an addendum that does not exist

**The sentence, quoted whole from `pkg/exchange/RULINGS_2026-09-08.md` (item 12, the new
paragraph's last sentence):**

> The campaign's copy of that note carries this as a dated addendum; the landed copy does
> not, and this item is where the answer lands.

**Measured, not asked.** The campaign's copy is
`/Users/deepankerseth/Work/libration-campaign/build/harness/research/probe-best-after-ci.md`:

```
28 lines, 2,188 bytes, sha256 7d0e3dbcc79c47f6e51b0868e5ea57464852bbbcb51afff4d330ea8cb7a82b82
mtime 2026-09-10 12:22
grep -i 'addendum|#145|51663|2026-09-10 1[0-9]:' → 0 hits
```

Its closing paragraph still reads, word for word: *"NOT VERIFIED: whether a setup token can
reach Fable at all — no fetched page answers it… The experiment that settles it: one door
run with the repository variable `DOOR_MODEL=fable`."* **The file still poses the question
the record says its addendum answers.** There is no addendum, dated or otherwise.

The addendum is real but lives elsewhere: `…/jobs/b731f75e/tmp/addendum-probe.md`, mtime
**16:51**, i.e. four and a half hours after the campaign copy was last written. It is a
draft in a scratch directory, not a state of the file the record names.

**The first half of the sentence is therefore a claim about a state that does not yet
exist, and I refuse it.** The second half stands on its own measurement: no copy of the
note carries an addendum — the copy staged to land (`build/proof/pkg/evidence/identity/
harness/research/probe-best-after-ci.md`, 30 lines, sha `08932d69…`) is byte-identical to
`pull/145/head`'s copy, and differs from the campaign original by **two lines only**, the
marked redaction that dots the one review id.

**Cure — either, and both are small:** (a) append the addendum to the campaign copy, then
the sentence is true as written and I will re-check it in one measurement; or (b) re-word
the sentence to the future the rest of the paragraph already uses (*"the campaign's copy of
that note takes this as a dated addendum"* / *"is where the answer lands"*). What may not
stand is a canon record asserting, in the present tense, a change to a file that has not
been made.

### R3-2 (BLOCKING) · The hedge overreaches — the experiment settles it in only one branch

**The clause, quoted whole:**

> …and one run cannot distinguish "Fable was unavailable to that one request" from "the
> alias resolves differently under a setup token"; **a second `best` run on the runner
> would**, and none has been made.

**It would not, necessarily.** A second `best` run has two outcomes and only one of them
settles anything:

- it serves **Fable** → the alias *can* reach Fable under a setup token; the
  alias-resolution reading is refuted, and the "unavailable to that one request" reading
  survives. **Settled.**
- it serves **Opus** again → consistent with *both* readings. A persistent share
  exhaustion, or a second transient unavailability, produces the same result as a different
  alias resolution. It shifts the likelihood; it settles nothing.

**The maker's own draft carries the missing condition, and the record dropped it.**
`…/tmp/addendum-probe.md`, the source this paragraph was drawn from, reads: *"a second
`best` run on the runner **that serves Fable** would settle it, and none has been made."*
Three words, load-bearing, lost in relay into a canon file whose adjacent sentences are
scrupulous (*"NOT VERIFIED either way"*, *"one run cannot distinguish"*). The paragraph is
otherwise the most careful in item 12; this one clause claims more than the evidence can
give.

**Cure:** restore the maker's own conditional — *"a second `best` run on the runner that
serves Fable would, and none has been made."* One clause, in the same edit as R3-1.

**Not this defect:** open item (1)'s *"settled only by a second `best` run on the runner"*
is a **necessity** claim (nothing less will settle it), not a sufficiency claim, and it is
correct as written. Only the body's *"would"* overreaches. Fix the body; leave (1) alone.

## ROUND 3 — ADVISORIES

**A-8 (new).** The record quotes #145's meta line verbatim, and that meta line names **no
effort** — because #145's door ran `main`'s `tools/door.py` at `a1b6a4f`, before this
landing's D-2 cure. The same landing's §4.7 fact 7 says *"the door's own review carries a
meta line naming what served **and the effort the run asked for**"*. A later reader
comparing the two will see an apparent contradiction in one file's own landing. Nothing
false is asserted — item 12 records a run that predates the cure, and the effort **is**
retrievable from that run's `door-transcript.md` (`_model: fable; effort: xhigh_`, which I
downloaded and read). One clause cures it: say the quoted line is the pre-cure shape.
Non-blocking.

**A-9 (new, cosmetic).** *"why `best` resolved to Opus on the runner **at 06:49:28Z** when
`fable` by name served Fable on the same path **at 11:07:08Z**"* — both stamps are
**review-submission** times, not the moments the alias resolved. The resolutions happened
during the preceding Judge steps (#145: 10:57:01Z → 11:07:05Z). Item 12 already anchors both
runs by review id and submission time, so the shorthand is internally consistent and
unambiguous. Cosmetic.

**A-10 (state, not a defect).** No copy of the probe note is on `main` today —
`main` = `a1b6a4f`, and `git cat-file -e main:evidence/identity/harness/research/
probe-best-after-ci.md` fails. It arrives with **L4b (#145, still open)**, exactly like the
other `evidence/…` paths item 12 cites, which round 2 recorded as requiring L4b to land
first. So *"the landed copy"* is forward-looking in the same register as the rest of item
12's citations. Non-blocking, and unchanged by this delta — but the citation order still
binds: **L4b before L4c**.

**A-2, A-5, A-6, A-7 (rounds 1–2) — carried, untouched by this delta.** A-5 in particular:
the record's own title still stops at 2026-09-09 while the file now carries a paragraph
about 11:07:08Z on 2026-09-10. This delta made that title one paragraph staler.

## ROUND 3 — COULD NOT VERIFY

1. **What a second `best` run would serve.** By construction — it has not been made, and
   R3-2 is precisely the refusal to pretend otherwise.
2. **That the setup token behind #143's run and #145's run is the same credential.** The
   secret name is the same and I may not read either value. The workflow, runner and argv
   are byte-identical (measured above), which is what *"the same path"* needs; the token's
   identity across four hours is an inference, and the paragraph does not turn on it.

---

**Verdict.** The declared delta is exactly the delta: two hunks, +23/−1, and reverting them
reproduces my round-2 bytes to the sha. Everything measurable in the new paragraph is
right, and several facts are exact to the second — the Judge step is 604 s and the record
says 10 minutes 4 seconds; both quoted meta lines match the live reviews byte for byte; all
three review ids dot correctly; the count is still eight and its numbering intact; the fill
runs clean at `RULINGS 12` / `RATIFIED 5` with no REFUSE. Two claims do not hold: the
record says a file carries an addendum that the file does not carry, and it says one more
run "would" settle a question that one more run settles in only one of its two branches —
a conditional the maker's own draft carries and this paragraph dropped. Both cures are
inside the same paragraph and neither touches another byte of the file.

CODE REFUSED

---

## ROUND 4 — cures of R3-1/R3-2/A-8, and the doors-README generator's sixth kind

- **Door:** same code door, resumed a third time. Model **claude-opus-5[1m]** (Opus 5, 1M
  context), effort **max**, ponytail full. Independent of the coordinator that made the
  changes; nothing below is taken on its word.
- **Base moved:** `main` = **`27454de`** (#145, the proof's evidence landing, **merged
  2026-09-10T11:43:15Z**). Read through a fresh read-only clone at
  `…/tmp/code-door-ruling-r4-clone`; the founder's checkout is clean at `27454de` and no git
  command was run against it that changes state.
- **Round 3 verdict:** `CODE REFUSED` on R3-1 and R3-2, advisory A-8.
- **Object of this round:** the record's item-12 paragraph (rewritten), the campaign copy of
  the probe note (grown by an addendum), the shared `PYDOORS` doors-README generator in
  `build/free-tree-window-ceremony.sh`, the three carried door reports, and
  `build/free-tree-window-ruling.sh`'s header comment.

Checkpointed after each check. Verdict is the last line of this file.

---

## R4-a · "ONLY THE ONE PARAGRAPH CHANGED" — VERIFIED TO THE BYTE, MECHANICALLY

I did not compare against my own round-3 quotations. **My round-2 bytes are still on disk**
in five copies, all one sha — `19f23f3ab2ba880296bf43e6867b6204ad5c414f35c9b456d2414f95a59bec57`,
567 lines — which is the figure my round-2 header recorded. So the claim is testable against
bytes, not against prose.

**Staged today:** `build/ruling/pkg/exchange/RULINGS_2026-09-08.md`, **592 lines, 40,577
bytes**, sha256 `2af15abbbb987dc16351b406350e8e550052621cea8d30662a4f391b015855bd`.

`diff -u` round-2 → staged returns **exactly two hunks and nothing else**:

- `@@ -496,6 +496,29 @@` — the item-12 paragraph, **23 lines added** (22 lines of prose +
  the blank separator), inserted at the same position round 3 measured: immediately after
  `` (`evidence/identity/harness/research/probe-best-after-ci.md`). `` and immediately before
  `**The flip refused once, loudly, and the protection was untouched.**`
- `@@ -523,7 +546,9 @@` — **+3 / −1**, the open-item-(1) rewording. This hunk is
  **byte-identical to the one I doored at round 3** (I compared its three added lines against
  the text round 3 quoted: *"(1) why `best` served Opus on the runner when `fable` by name
  reaches Fable there, settled only by a second `best` run on the runner — until then
  `DOOR_MODEL=fable` stays set, at the cost above;"*). Unchanged by this delta.

Raw totals against round 2: **+26 / −1**. Round 3's paragraph was 19 lines; round 4's is
**22**. The charge's arithmetic is the round-3 figure carried forward; the measured round-4
figure is +26/−1, and the difference is entirely inside the one paragraph.

**The revert.** Copied the staged file, applied `patch -R` with the delta, hashed:

```
reverted sha256: 19f23f3ab2ba880296bf43e6867b6204ad5c414f35c9b456d2414f95a59bec57  (567 lines)
round-2  sha256: 19f23f3ab2ba880296bf43e6867b6204ad5c414f35c9b456d2414f95a59bec57
cmp -s → IDENTICAL
```

**Everything outside item 12's rewritten paragraph is byte-identical to round 2** — items
1–11, Rounds 1–7, the flip paragraph, the diff-cap paragraph, open items (2)–(8) and the
closing twelve-item paragraph. Verified by reconstruction, not by reading.

**Hygiene of the 26 added lines:** 0 trailing whitespace, 0 tabs, 0 CR, longest line **80**
columns (the record's own wrap; round 3's added lines topped at 79 — one column more, still
inside the file's register), file ends in a newline, **0** surviving `__TOKEN__`
placeholders, **0** removed lines carrying a founder ⌁ or ⚑ mark (the record carries no
founder marks at all, on either side), and `grep -oE '[0-9]{10}'` over the whole file returns
**0 undotted ten-digit runs**.

## R4-b · R3-1 — THE ADDENDUM NOW EXISTS, AND ITS OWN FACTS TRACE

**The file.** `build/harness/research/probe-best-after-ci.md` is now **61 lines, 4,753
bytes**, sha256 `a819536e19014371f506974319e57d8daa3b2a4b140d84f0e4be819feb43b045`, mtime
2026-09-10 17:13. At round 3 it was 28 lines / 2,188 bytes / `7d0e3dbc…` with **0** hits for
`addendum`. It now carries, as its own heading:

> `## Addendum, 2026-09-10 — the experiment ran: `DOOR_MODEL=fable` served Fable on the runner`

**Dated in the heading itself.** R3-1's first half — *"The campaign's copy of that note
carries this as a dated addendum"* — is now true in the present tense, which is exactly what
I refused it for asserting before.

### Every fact in the addendum, driven to GitHub — not to the coordinator

| claim in the addendum | artifact I read | verdict |
|---|---|---|
| `DOOR_MODEL=fable` **set 10:13:43Z** | `actions/variables`: `DOOR_MODEL fable`, `created_at == updated_at == 2026-09-10T10:13:43Z` — set **once**, and **43 min 59 s before** the run began at 10:56:42Z | **traces** |
| `DOOR_EFFORT=xhigh`, `DOOR_HARD_TIMEOUT=2800` **unchanged** | `xhigh` 06:02:33Z, `2800` 06:02:32Z — both stamps predate `DOOR_MODEL` by four hours; neither was re-set for this run | **traces** |
| "pull request #145's door run 34468·683091 **attempt 1**" | `actions/runs/34468·683091`: `run_attempt = 1`, `event = pull_request`, `head_sha = 1626bf2c…`, `conclusion = success` | **traces** |
| "the Judge step ran **10:57:01Z → 11:07:05Z, 10 min 4 s**" | the run's jobs: job *"the door (libration-door)"*, **step 7 `Judge`**, `2026-09-10T10:57:01Z → 2026-09-10T11:07:05Z` = **604 s** = 10 m 4 s | **traces — exact to the second** |
| "at `--effort xhigh`" | the run's own uploaded artifact `door-145-1` → `door-transcript.md` line 3: `_model: fable; effort: xhigh; brief written before the call, per §4.10; manifested: 38_`. I downloaded and read it | **traces — the request, not the result** |
| "the App's APPROVED review (id 5166·307677, 11:07:08Z)" | `pulls/145/reviews`: **one** review, `id 5166·307677`, `state APPROVED`, `submitted_at 2026-09-10T11:07:08Z`, `user libration-door[bot]`, `type Bot` | **traces** |
| the meta line, quoted from `model served:` onward | the **live review body's** meta line, compared **wrap-safe** (whitespace-collapsed) against the addendum's quote: `model served: claude-haiku-4-5-20251001, claude-fable-5-1; tokens in/out: 150381/51113; notional API cost as the harness reports it: $5.679812` | **traces — identical** |
| "the report's last line was `RECORDS SAFE`" | the review body's last non-blank line is `RECORDS SAFE`, **and** `door-report.md` in the artifact ends `RECORDS SAFE` — both readings hold | **traces** |
| fact 1's meta line (`best` → Opus at 06:49:28Z) | `pulls/143/reviews`: `id 5163·604680`, `APPROVED`, `06:49:28Z`, meta `model served: claude-haiku-4-5-20251001, claude-opus-5; tokens in/out: 421661/255853; … $10.694761` — wrap-safe identical to the note's quote | **traces** |
| "under the **same** one-year setup token" | the repository holds **three** secrets, names only: `CLAUDE_CODE_OAUTH_TOKEN`, `DOOR_APP_ID`, `DOOR_APP_PRIVATE_KEY`. No `ANTHROPIC_API_KEY`. Same name across both runs — the identity of the credential across four hours remains an inference (round 3's CNV 2, unchanged) | **traces, with round 3's hedge intact** |

### The record's sentence about it — both halves, measured

> The campaign's copy of that note carries this as a dated addendum; the landed copy does
> not, and this item is where the answer lands.

- **first half:** true, measured above.
- **second half:** `git show main:evidence/identity/harness/research/probe-best-after-ci.md`
  on my read-only clone of `27454de` → **30 lines, 2,545 bytes, sha256 `08932d69…`** — the
  same sha round 3 measured on the then-staged copy, so #145 landed it unchanged. `grep -inE
  'addendum|#145|5166|34468|11:07'` over the landed copy → **0 hits**. **The landed copy
  carries no addendum.** At round 3 this half was forward-looking because #145 was open; it
  is now a present-tense fact about `main`, and it holds.
- The campaign copy now differs from the landed copy by **29 added / 2 removed lines**: the
  33-line addendum, and the marked-redaction banner + dotted id that the landed copy carries
  and the campaign original does not. **The addendum discloses this itself** — *"(its copy
  carries the marked redaction; this addendum is in the campaign original only)"*.

### Addendum vs record — no contradiction on any fact or hedge

Compared clause by clause. Every shared fact agrees (the variable and its stamp, the review
id and time, the Judge duration, `RECORDS SAFE`, the meta line, the two surviving readings,
the cost of the pin). Three differences, all of them the record saying *less* or *more* than
the note rather than something else:

- The record adds *"no effort in it, because…"*; the addendum is silent on the effort field.
  Silence is not contradiction, and the record's added clause is A-8's cure (R4-d).
- The record writes *"on the same path at 11:07:08Z"*; the addendum writes *"on the same path
  four hours later"*. Both are the same shorthand round 3 recorded as **A-9** (a
  review-submission stamp standing for the moment of resolution). Consistent with each other
  and with item 12's own anchoring. Cosmetic, carried.
- The record says the refuted proposition is *"the setup-token path cannot reach Fable"*; the
  addendum says it is *"the token lacks Fable"*. Same proposition, two wordings.

**The load-bearing hedge is carried verbatim in both.** The addendum: *"a second `best` run
on the runner that serves Fable would settle it, and none has been made."* The record: the
identical sentence. Nothing was lost in relay this time — which is the exact failure R3-2
refused.

**R3-1 is cured.**

## R4-c · R3-2 — THE HEDGE, QUOTED

**The clause now reads, whole, from `pkg/exchange/RULINGS_2026-09-08.md`:**

> …and one run cannot distinguish "Fable was unavailable to that one request" from "the
> alias resolves differently under a setup token"; **a second `best` run on the runner that
> serves Fable would settle it, and none has been made.**

**Does the sufficiency claim now hold? Yes.** The restrictive clause *"that serves Fable"*
narrows the antecedent to the one branch that settles anything: a second `best` run that
serves Fable refutes the alias-resolution reading and leaves *"unavailable to that one
request"* as the surviving explanation. The branch I refused on — a second `best` run that
serves Opus again, consistent with **both** readings — is no longer claimed. This is the
maker's own draft wording, and it is the cure I prescribed at round 3 word for word.

Open item (1) is untouched, correctly: its *"settled only by a second `best` run on the
runner"* is a **necessity** claim, which round 3 ruled sound and this delta leaves alone.

**R3-2 is cured.** One reading remains available and I record it as **A-11** below.

## R4-d · A-8 — VERIFIED, AND THE CLAIM IS EXACTLY TRUE

**The paragraph now says:** the quoted #145 meta line carries no effort *"because that run
judged with `tools/door.py` as it stood before this landing's cure, which is the cure that
writes the effort into the line."*

Measured across four points, sha256 of file content:

| point | sha256 (first 16) | lines | `effort requested:` |
|---|---|---|---|
| `main` @ `a1b6a4f` (the manifest landing's) | `80fb1cf6f3e66fe0` | 492 | **0** |
| **#145's head `1626bf2c…`** | `80fb1cf6f3e66fe0` | 492 | **0** |
| `main` @ `27454de` (today) | `80fb1cf6f3e66fe0` | 492 | **0** |
| **staged `build/ruling/pkg/tools/door.py`** | `881059326aedb4ed` | 499 | **1** |

`cmp -s` confirms all three `main`-side copies are **byte-identical** — #145 did not touch
`tools/door.py`, so the run that produced the quoted review judged with the pre-cure program.
Its meta line is four fields:

```python
meta = ("_harness: %s; model served: %s; tokens in/out: %s/%s; notional API cost as "
        "the harness reports it: $%s_" % (head, served, tokens_in, ...))
```

and the staged copy's is five, with `effort` in the format tuple:

```python
meta = ("_harness: %s; model served: %s; effort requested: %s; tokens in/out: %s/%s; "
        "notional API cost as the harness reports it: $%s_"
        % (head, served, effort, tokens_in, ...))
```

**Independently: the live review body's meta line has no `effort` substring** (measured
against the API's own bytes, not against the source). The record's causal claim is not merely
plausible — the program that wrote that line is on disk at three commits and cannot write it.

The staged `door.py` is still `88105932…`, the sha I doored at round 2, and `main`'s is still
`80fb1cf6…`, the re-base pin round 2 recorded. **#145 merging did not move either.**

**A-8 is cured.**

## R4-e · THE DOORS-README GENERATOR'S SIXTH KIND — RUN, NOT READ

### How the ruling window reaches the block

`build/free-tree-window-ruling.sh:272–274` does not carry its own generator; it
sed-extracts the shared one out of the ceremony window and deletes it after:

```bash
sed -n "/<<'PYDOORS'\$/,/^PYDOORS\$/p" "$W/build/free-tree-window-ceremony.sh" | sed '1d;$d' > "$W/build/.pydoors-shared.py"
python3 "$W/build/.pydoors-shared.py" "$D" "$PROV"
rm -f "$W/build/.pydoors-shared.py"
```

So an edit to `build/free-tree-window-ceremony.sh` **is** an edit to this landing's
window, at one remove. I extracted the block by that exact command: **116 lines**, sha256
`e7234e05c1cac719…`, and re-extracted it a second time to confirm the extraction is
reproducible (**identical**).

### The editor script — read, then judged by its effect

`…/tmp/add-scripts-doors-kind.py` makes two anchored replacements, each refusing unless its
anchor occurs **exactly once**. Its effect in the block, as extracted today:

- `RULES` gains `("scripts doors", r"^scripts-door-")` **between code doors and cold
  exams** (line 11 of the block) — 6 rules now.
- The kinds sentence is derived: `WORDS = {5:"Five",6:"Six",7:"Seven",8:"Eight"}` and
  `s = kpat.sub("%s kinds are here:" % WORDS[len(RULES)], s)`. The literal "Five" is gone
  from the generator.
- `SCRIPTS_BULLET` is inserted **after the code-doors bullet, only when absent**
  (`if "- **scripts doors**" not in s:`) — the idempotence hinge.
- The refusal: `for kind, _ in RULES: if s.count("- **%s**" % kind) != 1: sys.exit(…)` —
  **every** kind in RULES must carry exactly one definition bullet, not just the new one.

### The test — a read-only clone of `main` at `27454de`, the three reports placed

`main` carries **47** door files, *"Five kinds are here:"*, five bullets, and the sum line
`**16 + 18 + 6 + 4 + 3 = 47.**` No `scripts-door-*` file is on `main`.
`build/doors-provenance.py` is **50 entries** (`door` 23 / `coordinator` 10 /
`unestablished` 17) and declares all three carried reports `PROV_DOOR` — I read that by
`exec`-ing the file and counting, not by grep.

```
$ python3 <extracted block> <clone> build/doors-provenance.py
-- doors README re-derived: 50 files, 23 door / 10 coordinator / 17 unestablished
```

**Every item the charge names, read out of the README the run produced:**

| asked | measured |
|---|---|
| "Six kinds are here:" | line 15: **`Six kinds are here:`** |
| the scripts-doors bullet present once | line 45, once |
| every other kind's bullet still once | records 1, banner 1, code 1, cold exams 1, architecture 1 — **all six kinds exactly 1** |
| a `scripts doors \| 1 \| scripts-door-proof` row | `\| scripts doors \| 1 \| \`scripts-door-proof\` \|` |
| the sum line, six terms, adding to the directory count | **`**17 + 19 + 6 + 1 + 4 + 3 = 50.**`** — 17+19+6+1+4+3 = 50, and 47 on `main` + 3 = 50 |
| "across its 6 kinds" | `the same 50 the table above names across` / `its 6 kinds` — and the code computes it as `sum(1 for k,_ in RULES if kinds[k])`, i.e. **non-empty** kinds, which is 6 today because every kind now has at least one file |
| the count sentence | `**50 files, measured 2026-09-10.**` |

### The README is otherwise unchanged from `main`'s

`diff -u` main's README → the generated one: **six hunks, +13 / −8**, and **every changed
line is inside a generated span**:

1. the per-file provenance prose between `called a *door*.` and `rather than from the
   directory.` (47→50, 20→23 door);
2. the kinds sentence (`Five`→`Six`);
3. the four-line scripts bullet, inserted immediately after the code-doors bullet;
4. `**47 files, measured …**` → `**50 files, …**`;
5. the table's records/banner rows, the new scripts row, and the sum line;
6. the line-count sentence (`**47** … 47 … its 5 kinds` → `**50** … 50 … its 6 kinds`).

**Nothing outside those spans moved** — the prose about the three refused inference drafts,
the misfiling record, the recipe block and the closing sentences are byte-identical.

### Idempotence — three runs, one sha

Ran the block a **second** and a **third** time on the same clone without resetting:

```
run1 sha256: c49eb5e796c86687f773e9226ba08271dd918ca7643997c1d627c895dd50d42d
run2 sha256: c49eb5e796c86687f773e9226ba08271dd918ca7643997c1d627c895dd50d42d   cmp -s → IDENTICAL
run3                                                                             cmp -s → IDENTICAL
```

**Byte-identical.** The `kpat` alternation `(Five|Six|Seven|Eight)` still matches after the
substitution, so the kinds sentence re-derives to the same word; the bullet insertion is
gated on absence. Neither drifts.

### Seven guards falsified by injection — every one refuses by name

| # | injected | refusal |
|---|---|---|
| G-1 | the cold-exams definition bullet deleted | `REFUSE: the doors README defines kind 'cold exams' 0 times, not once.` |
| G-2 | the code-doors bullet duplicated | `REFUSE: the doors README code-doors bullet matched 2 times, not once.` |
| G-3 | the kinds sentence re-worded to `The kinds are:` | `REFUSE: the doors README kinds sentence matched 0 times, not once.` |
| G-4 | the code-doors bullet re-worded so the insertion anchor misses | `REFUSE: the doors README code-doors bullet matched 0 times, not once.` |
| G-5 | an undeclared `scripts-door-nowhere.md` placed in the directory | `REFUSE: evidence/doors holds file(s) whose provenance is undeclared: ['scripts-door-nowhere.md']` |
| G-6 | the **architecture-doors** bullet duplicated (exercises the per-kind loop, not the code-bullet anchor) | `REFUSE: the doors README defines kind 'architecture doors' 2 times, not once.` |
| G-7 | the scripts bullet duplicated **after** it is already present (the idempotence path) | `REFUSE: the doors README defines kind 'scripts doors' 2 times, not once.` |

After each, the README was restored and the block re-run: **output identical to run 1**.
G-6 and G-7 matter — they prove the new per-kind universal is not merely decoration around
the code-doors anchor: it fires for a kind the editor script never touches, and it fires on
the branch the insertion skips.

### Does the definition describe the two scripts-door reports that exist?

The bullet, whole:

> **scripts doors** (`scripts-door-*.md`) — check the campaign's own scripts — a proof, a
> flip, a landing's fill and window — and what they stage, rather than code the landing
> changes; in rounds, each ending `SCRIPTS SAFE` or `SCRIPTS REFUSED`.

Read against both files, not against the coordinator's account of them:

- **`build/identity/doors/scripts-door-phase2.md`** (3,513 lines) opens: *"Read-only review
  of `prove-on-throwaway.sh`, `flip-protection.sh`, `rollback-protection.sh` and
  `manifest-form.html`…"* — **a proof and a flip**, named in the bullet's own words. It runs
  **12 rounds** (`# ROUND 2` … `# ROUND 12`) and its verdict lines are 2 × `SCRIPTS REFUSED`
  and 10 × `SCRIPTS SAFE`; last line `SCRIPTS SAFE`.
- **`build/proof/doors/scripts-door-proof.md`** (1,088 lines) carries `## 3. The window —
  build/free-tree-window-proof.sh` and `## 4. The fill — build/fill-banner-proof.py` — **a
  landing's fill and window** — and its `## 0. Inventory (measured)` counts
  `build/proof/pkg/` (42) and `build/proof/pkg-next/` (20), which is **what they stage**. Two
  rounds, `SCRIPTS REFUSED` at :843 then `SCRIPTS SAFE` at :1088.

**Every clause of the definition is discharged by one or both files, and neither file
contains anything the definition excludes.** The contrast it draws — *"rather than code the
landing changes"* — is the correct boundary against the code-doors bullet directly above it
(*"check the code a landing changed"*), which is what this report is.

**The carried reports are the campaign originals, unmodified**: all three are `cmp`-identical
to `build/proof/doors/{scripts-door-proof,banner-door-proof,records-door-145}.md`.
`scripts-door-phase2.md` is **not** carried — consistent with the record's own round-2
disclosure that it *"stays in the campaign directory and is not landed"*.

## R4-f · THE TREE WITH THE PACKAGE APPLIED — 200 TESTS GREEN

Applied all 23 package files at repository-relative paths on the clone: **23 dirty paths**
(19 edits + the record + 3 door reports), exactly the package and nothing else.

```
test_door_verdict        Ran  46 tests   OK      (42 on main; the four D-1/D-2 witnesses)
test_adapter_sources     Ran  17 tests   OK
test_door_files          Ran   9 tests   OK
test_session_tool        Ran 116 tests   OK
test_fictional_register  Ran  12 tests   OK
```

`SPINE_TEST_WORKER=738` throughout, stdlib runner (`pytest` still absent).
`py_compile` on `tools/session.py`, `tools/door.py` and `packages/spine/tests/
test_door_verdict.py`: **OK on 3.14 and on 3.12**. `verify_mirror('.')` → **`[]`**, the
mirror holds with the pair applied.

**The fictional-register guard is the right oracle and I used it, not a grep.** My own
`grep -oE '[0-9]{10}'` over the three carried reports reports 1 hit in `banner-door-proof.md`
and 4 in `records-door-145.md` — and the repository's own guard passes them, because those
runs are substrings of longer digit spans the test does not read as telephone numbers. Had I
reported from my regex I would have raised a defect the gate does not hold. Reported as
measured by the test.

All `__pycache__` created by these runs was removed from the clone.

### The generator's reach — one live consumer, and the edit was necessary

Eight windows in `build/` carry a `PYDOORS` heredoc. **Three of them
(`-cursor.sh`, `-door.sh`, `-vault.sh`) carry their own inline copy** — `python3 - "$D"
<<'PYDOORS'`, one argument, no provenance file — and are untouched by this edit. **Four
sed-extract the shared block** from `free-tree-window-ceremony.sh`: `-manifest.sh`,
`-model.sh`, `-proof.sh` and `-ruling.sh`. Of those four, the manifest landing (#144), the
model landing and the proof landing (#145) **have all merged**, so their windows are spent.
**The edit's only live consumer is this landing's window.**

**And the edit is load-bearing, not decoration.** Counterfactual: I stripped the scripts
rule out of the extracted block and re-ran it on the clone with the three reports placed:

```
REFUSE: evidence/doors holds files this window cannot classify: ['scripts-door-proof.md']
```

Without the sixth kind **this landing cannot open its window at all**. The change is the
minimum that admits the report the landing carries.

### The ceremony file itself — diffed against a pre-edit baseline

I did not have to take the editor script's word for what it changed: two copies of
`build/free-tree-window-ceremony.sh` from **15:30 and 15:49 today** (before the editor ran at
16:52) survive under my job tmp, both sha256 `9fb2be5ae473d1bc…`, 309 lines.

`diff -u` baseline → current: **exactly two hunks, +20 / −0** (19 non-blank added lines plus
one blank), **both inside the `PYDOORS` heredoc** (file lines 158–275) — the one `RULES`
entry, and the 19-line derived-kinds/bullet/universal block. **Nothing was removed and
nothing outside the block moved.** `bash -n` on the whole file: **SYNTAX OK**.

## R4-g · THE WINDOW'S HEADER, AND THE FILL

### The header correction is comment-only — as far as this can be established

`build/free-tree-window-ruling.sh`: **320 lines, `bash -n` SYNTAX OK**, sha256
`2b5a4cc1dfa2c48a…`.

```
d859d82  : 0 occurrences        seventeen: 0 occurrences
a1b6a4f  : line  22  COMMENT    # applied — re-based on a1b6a4f — so an overwrite reverts nothing; …
           line 297  COMMENT    # clone of main at a1b6a4f on 2026-09-10, minus six. …
nineteen : line  23  COMMENT    # pins the sha256 of main's copy of all nineteen and refuses …
```

**Both corrected strings occur only on `#` lines**, and the strings they replaced are gone
from the file entirely.

**Honest limitation:** no byte-copy of the round-2 window survives anywhere I could find
(searched my job tmp and the whole campaign tree by name), so unlike the ceremony file I
**cannot byte-diff this one**. What I did instead is re-run my round-2 reading against the
file as it stands, and every structural fact I recorded then still holds:

| round-2 finding | today |
|---|---|
| the case list admits exactly the package's tracked paths | parsed the edit branch: **19 paths**, set-equal to the package's 19 tracked files — nothing in the list that is not staged, nothing staged that is not in the list |
| the floors | `nadds = 1` exactly; `nedits ≥ 19`; `ndoors ≥ 1` (three carried, so satisfied for the first time) |
| the catch-all | `*) echo "REFUSE: $rel is outside what this landing may touch"; exit 1` |
| `EXPECTED_DIRTY` | `$((n + 3))` = 23 + 3 = **26**, which is the fill's `TOTALPATHS 26` — the two agree |
| the sealed loop | eleven sealed paths refused outright; `AGENTS.md` admitted only through `grep -q 'the hand may edit the ruling-5 paragraph of \`AGENTS.md\`' "$REC"` |
| the placeholder guard | present, derives the allowed set from `main` per file |
| `PYRUB` | three arms intact (`n < 7` → refuse; `six checks` + `Run all six` → refuse; no `effort requested: %s` → refuse). **Run on the applied clone:** `-- the door's rubric carries 7 facts; no fixed count in door.py; the meta line names the effort` |
| mirror / `NEVER_OPEN` / `py_compile` | all three still invoked after the copy, on the three python files |
| `ONE LAND AT A TIME`, `cmp -s "$BANNER" "$DOORED"` | both present |

**`FLOOR` — re-measured on the new base, and it is still right.** The `FLOOR_MEASURED`
comment names 505 words at `a1b6a4f`; `main` is now `27454de`. I extracted the `PY2` entry
generator by the prescribed method and ran it standalone on a **clean clone of `27454de`**:

```
clean clone HEAD: 27454de
GENERATED ENTRY WORDS: 505 | FLOOR should be: 499 | repeated-in-a-row words: none
```

`FLOOR = 499` is declared. **505 − 6 = 499.** The base moved and the count did not, so the
floor is correct on `27454de` as well. See **A-12** for the comment's commit name.

### The re-base survives #145 — measured, not assumed

`git diff --name-only a1b6a4f 27454de` → **63 files changed by #145**. Intersected with the
package's 19 tracked edit paths: **empty**. I then re-derived all **19** pinned sha256s
against `git show main:<path>` at `27454de` myself: **mismatches NONE**. The `a1b6a4f`
re-base is still exact on today's `main`.

### The fill — exit 0, no REFUSE, and every charged value

```
$ cd /Users/deepankerseth/Work/libration-campaign && python3 build/fill-banner-ruling.py
exit=0      REFUSE lines: 0
NEWDOORS      3      ✓        TOTALPATHS   26      ✓
MAINSHA       27454de ✓       RULINGS      12      ✓        RATIFIED   5   ✓
```

The rest, cross-checked against my own measurements rather than read: `DOORSBEFORE 47` /
`DOORSAFTER 50` (my README run: 47 on `main`, 50 after — agree), `REBASE 19 file(s) pinned`
(re-derived above), `EDITED 19`, `HUNKS 33 / ADDLINES 223 / DELLINES 36`, `FACTS 7`,
`SIXSITES 3`, `SIXLEFT 0`, `METAEFFORT named`, `MIRROR holds`, `NEVEROPEN 4`, `SEALED 12`,
`SECRETS 3`. `EVIDENCEFILES` moved 243 → **302** with #145, as it should.

**No `__pycache__` to remove.** Before and after the fill, `find build -name __pycache__`
returns only the two pre-existing directories (`build/arch/tools/`, 2026-09-05 22:07;
`build/arch/packages/spine/tests/`, 2026-09-06 20:16), and no `.pyc` under `build/` is newer
than 2026-09-06. The fill's `sys.dont_write_bytecode = True` holds. The founder's own
`tools/__pycache__` still carries its three files at 14:43 / 14:48 / **16:13** — all
predating this round; **nothing I ran wrote there**, and the checkout is
`27454de`, **0 dirty paths**.

---

## A PROCESS NOTE AGAINST MYSELF

Checking whether the banner on disk was still what the fill would write, I wrote a patched
copy of `fill-banner-ruling.py` meant to redirect its two write targets into my job tmp. **The
patch matched nothing** (`write targets redirected: 0`) and I ran the unpatched program with
`--write`, so the fill wrote to the real `build/banner-ruling.txt` and
`build/land-msg-ruling.txt`. I measured the damage immediately:

```
build/banner-ruling.txt    sha256 2988b9399388eeec…  8512 bytes   (unchanged)
build/land-msg-ruling.txt  sha256 84cfce710b5def42…  5212 bytes   (unchanged)
```

**Byte-identical to the 17:14 snapshots; only the mtimes moved (17:14:13 → 17:29:40).** No
content changed, nothing else under `build/` was written, and the founder's checkout is
untouched and clean. I should have verified the patch took before running with `--write`; a
door that writes by accident is one anchor away from a door that destroys by accident.

The run does establish, sideways, a fact worth having: **the banner and land message on disk
are exactly what the fill produces against `main = 27454de` today** — they are not stale.
`build/banner-ruling-as-doored.txt` is still **ABSENT**; the snapshot has not been taken.

---

## ROUND 4 — REFUSED

**Nothing.** No fact in this round's object was found false.

## ROUND 4 — ADVISORIES

**A-11 (new, minor — an attachment ambiguity in the clause I myself prescribed).** *"a second
`best` run on the runner that serves Fable would settle it"* can be parsed with *"that serves
Fable"* attaching to **the runner** rather than to **the run** — and on that reading it is
R3-2's defect again, since any second `best` run on that runner would not settle the Opus
branch. I hold the intended reading, for three reasons a later reader can check: a GitHub
runner does not serve a model (the harness does), so *"the runner that serves Fable"* is not
a coherent description; *"on the runner"* is a fixed phrase used four times in the same
paragraph and the sentence before it; and this is the maker's own draft wording, restored
verbatim from `build/harness/research/probe-best-after-ci.md`. Non-blocking. If the founder
wants it airtight, *"a second `best` run on the runner, if it serves Fable, would settle
it"* removes the ambiguity in four words.

**A-12 (new, cosmetic).** `free-tree-window-ruling.sh:296–298`'s `FLOOR_MEASURED` comment
says the 505 words were counted *"on a clone of main at `a1b6a4f`"*; `main` is now `27454de`.
The header comment two hundred lines above was corrected for exactly this kind of base move.
**I re-measured at `27454de` and got the identical 505**, so the floor is right and nothing
fails — but the comment names a commit one landing behind, which is the staleness class the
header correction was made to clear.

**A-13 (new, cosmetic).** The generator's `WORDS = {5:"Five",6:"Six",7:"Seven",8:"Eight"}`
is a lookup, not a derivation. A **ninth** kind would raise `KeyError` rather than print a
refusal — the one path in the new code that fails without saying why. Four entries of
headroom is ample and this is not worth a landing; recorded so whoever adds the ninth kind
knows where to look.

**A-9 (round 3, carried, cosmetic).** *"at 06:49:28Z"* / *"at 11:07:08Z"* are review-
**submission** stamps standing in for the moments the alias resolved (the Judge steps that
preceded them). The addendum uses the same shorthand (*"four hours later"*). Internally
consistent; both runs are anchored by review id elsewhere in item 12.

**A-5 (rounds 1–3, carried, still open).** The record's own title still reads *"— 2026-09-08,
RATIFIED AND EXTENDED 2026-09-09 (recorded by the hand on 2026-09-09)"* while the file now
carries a paragraph about 11:07:08Z on 2026-09-10 and a closing paragraph saying *"items 7 to
11 on 2026-09-10."* This delta made it one paragraph staler again. One line. Non-blocking,
and the last landing that can fix it before the file is canon.

**A-6, A-7 (round 2, carried, minor).** The assertion-message breadth in
`test_the_mandate_carries_every_fact_the_canon_lists_whatever_the_count`, and the docstring's
self-dating *"(seven from this landing)"*. Both unchanged; neither is reached by this delta.

**A-10 (round 3) — DISCHARGED.** It read *"no copy of the probe note is on `main` today…it
arrives with L4b (#145, still open)."* #145 merged at 11:43:15Z as `27454de`; the note is on
`main` at `evidence/identity/harness/research/probe-best-after-ci.md` and absent at
`a1b6a4f`, exactly as predicted. The citation-order constraint **L4b before L4c** is now
satisfied.

**A-2 (round 1) — moot.** It counted a third `__pycache__` under `build/` that the maker's
disclosure missed. Today `find build -name __pycache__` returns **two**, both from
2026-09-05/06. Nothing to carry.

## ROUND 4 — COULD NOT VERIFY

1. **A byte-diff of `free-tree-window-ruling.sh` against round 2.** No copy of that file at
   the round-2 sha survives on disk. I re-ran the round-2 reading instead (R4-g) and every
   structural finding holds, `bash -n` passes, and the two corrected strings occur only on
   comment lines — but I cannot exclude an unrecorded change by measurement, only by
   re-reading. **This is a gap in method, and it is the one file in this round where the
   ceremony script's surviving baseline let me do better.** Keeping a snapshot of each window
   at each door would close it.
2. **What a second `best` run would serve** (round 3, carried). By construction.
3. **That the setup token behind #143's and #145's runs is the same credential** (round 3,
   carried). Same secret name, same workflow, same argv shape, and I may not read the value.
4. **The full gate suite.** `pytest` is still absent; the Docker gate is the oracle. Five
   suites, 200 tests, run with the stdlib runner under `SPINE_TEST_WORKER=738`.
5. **`test_readability_floor.py` and `corpus_harness.py`** — both read
   `exchange/sealed-lane/`, which this door may not open. Not run, by the charge's own rule.

## WHAT THE LANDING STILL LACKS

1. **`build/banner-ruling-as-doored.txt` does not exist.** The banner and land message are
   written and current with `27454de`; the doored snapshot is not taken, and the window
   refuses at `cmp -s "$BANNER" "$DOORED"`. A banner door report for L4c now exists
   (`build/ruling/doors/banner-door-ruling.md`, written 17:20 today) — its verdict is that
   door's to state, not mine. Snapshot after it returns, and re-run the fill last if `main`
   moves again.
2. **`main` must not move.** `MAINSHA`, `DOORSBEFORE`, `EVIDENCEFILES`, `SIXSITES`,
   `TESTSOLD` and all 19 pins are read from `main`; the re-base survives #145 but would have
   to be re-checked after any further merge.
3. **This landing still carries no door report of its own** — by design; the buildout's first
   landing carries L4c's.

---

## WHAT IS RIGHT WITH THIS ROUND

Both refusals were cured where they were made, not around them. R3-1's cure is the addendum
itself — a file that now says what the record said it said, and whose every fact I drove to
the GitHub API, to the run's own uploaded transcript and to a read-only clone of `main`
rather than to the coordinator. R3-2's cure is the maker's own three words restored, and this
time the record and the note carry **the same sentence, verbatim** — which is precisely the
relay failure that produced the refusal. A-8's clause is not merely plausible but provable:
the program that wrote the effort-less meta line is on disk at three commits and cannot write
an effort, and the program that can is staged in this package and nowhere else.

The generator change is the smallest one that admits the report the landing carries — proved
by a counterfactual that refuses without it — and it arrives with a **universal** (every kind
in `RULES` must have exactly one definition bullet) rather than a one-off insert, so the next
kind cannot be added to the table without being added to the prose. Seven guards falsified,
every one refusing by name; three runs, one sha; and the ceremony file's own diff against a
surviving pre-edit baseline shows +20/−0, entirely inside the block.

The record is byte-identical to what I doored at round 2 everywhere outside the one
paragraph, proved by reverting the delta and reproducing the round-2 sha.

**Verdict.** R3-1 and R3-2 are cured and A-8 with them; the delta is exactly the declared
delta and reverts to my round-2 bytes; the doors-README generator produces the six-kind README
the charge describes, is idempotent across three runs, refuses on seven injected faults, and
its new bullet honestly describes both scripts-door reports that exist; the ruling window's
correction is comment-only as far as measurement can establish and its `FLOOR` is still right
on the new base; and the fill runs clean at `NEWDOORS 3` / `TOTALPATHS 26` / `MAINSHA 27454de`
/ `RULINGS 12` / `RATIFIED 5`.

**140 facts checked, 0 refused.** The count carries its split, by section:

| section | facts |
|---|---|
| R4-a — the delta, the revert, the hygiene of the added lines | 15 |
| R4-b — the addendum's own facts, the record's sentence, and the two read clause by clause | 39 |
| R4-c — R3-2's hedge | 3 |
| R4-d — A-8, `door.py` at four points and the live review body | 9 |
| R4-e — the generator: the run, the README, idempotence, seven falsifications, the counterfactual, the bullet against both reports, the ceremony diff, the reach | 38 |
| R4-f — the applied tree: 5 suites, 2 interpreters, the mirror | 9 |
| R4-g — the window's guards and `FLOOR`, the 19 pins, the fill's markers, the cleanup | 27 |
| **total** | **140** |

Five advisories stand — **A-11**, **A-12**, **A-13** new and all cosmetic, **A-9** and **A-5**
carried; **A-10** is discharged and **A-2** is moot. One disclosed misstep of my own, which
changed no bytes.

CODE SAFE

---

## ROUND 5 — the placeholder guard and carried door reports

**Door:** code door, ruling landing (L4c), round 5 — a DELTA round on ONE guard in ONE
script. **Model: Opus (`claude-opus-5[1m]`). Effort: highest.** Independent of the
coordinator that made the change; nothing below is taken on its word.

**The world, measured first.** `/Users/deepankerseth/Work/Libration AI Platform`:
`git rev-parse --short HEAD` → **`27454de`**, `git branch --show-current` → **`main`**,
`git status --porcelain --untracked-files=all | wc -l` → **0**. The founder's checkout is
clean and I changed nothing in it — every command I ran against it was a read
(`git show`, `git status`, `git rev-parse`, `git diff`). My scratch tree is
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/code-door-ruling-r5-clone/`; I did not open
or write any other door's clone.

---

## R5-a · THE DELTA IS EXACTLY THE THREE DECLARED CHANGES — PROVED TO THE BYTE

I did **not** keep a byte copy of the window from round 4 — §R4-g of this file records that
failure explicitly (*"no byte-copy of the round-2 window survives anywhere I could find"*),
and I did not fix it for round 4→5 either. So I could not diff against a kept copy. What I
did instead is stronger than a diff against my quotations.

Round 4 recorded the window as **320 lines, sha256 `2b5a4cc1dfa2c48a…`**. I reconstructed
that file from today's by **reverting the three declared changes and nothing else**
(`…/code-door-ruling-r5-clone/revert.py`), each anchor asserted to occur exactly once:

| # | reverted | occurrences of the anchor |
|---|---|---|
| 1 | `bad, kept, quoted = [], 0, 0` → `bad, kept = [], 0` | 1 |
| 2 | the seven-line `if rel.startswith("evidence/doors/"):` block → removed | 1 |
| 3 | the two-line read-back `print` → the one-line round-4 `print` | 1 |
| 4 | `FLOOR = 509` → `FLOOR = 499` | 1 |
| 5 | `# FLOOR_MEASURED: 515 words` → `505 words` | 1 |
| 6 | `# clone of main at 27454de on 2026-09-10` → `a1b6a4f` | 1 |
| 7 | the `PY2` R-1 clause → round-4's `and names no number,` | 1 |

```
reconstructed lines: 320
reconstructed sha256: 2b5a4cc1dfa2c48a6f6947e87f188ca83d995b9cdf08b96e2adc9e7339eb5e05
```

**320 lines and the sha256 I recorded in round 4, to the byte.** A reconstruction that
reverts only the declared changes and lands exactly on the round-4 hash proves the converse:
the file's delta since round 4 is those changes and **not one byte more**. Nothing else was
touched — not a comment, not a guard, not a floor, not the case list.

For the record of what I supplied to step 7: round-4's `PY2` wording is not my own memory
but the **banner door's** independent record of it, `banner-door-ruling.md:627` — *"It
carries R-1's wording too (`orders every check the mandate lists and names no number`)"* —
and its round-2 line 1108 records today's replacement. The two doors read the same file
independently and agree on both states. A cross-check that does not depend on either
reading: the `FLOOR_MEASURED` comment moved **505 → 515 words, +10**. The clause the banner
door names went from *"and names no number"* (4 words) to *"and no count reaches the judge
(its docstring names only what this landing did)"* (14 words). **+10, exactly.** The word
floor and the clause corroborate each other with no shared source.

**`diff -u` of the reconstruction against today's file: 5 hunks, all five declared.**

| hunk | lines | what |
|---|---|---|
| 1 | `@@ -73,7 +73,7 @@` | `PYTOK` counter gains `quoted` |
| 2 | `@@ -86,6 +86,13 @@` | `PYTOK` gains the `evidence/doors/` exemption + its four-line comment |
| 3 | `@@ -95,7 +102,8 @@` | `PYTOK` read-back reports both counts |
| 4 | `@@ -223,7 +231,8 @@` | `PY2` R-1 clause (declared to the banner door, cured in three objects) |
| 5 | `@@ -293,10 +302,10 @@` | `FLOOR = 509` + its `FLOOR_MEASURED` comment |

`bash -n`: **SYNTAX OK.** 329 lines, sha256 `76ec614ad1393a79…`.

---

## R5-b · THE GUARD, RUN THE WAY THE WINDOW RUNS IT

Extracted exactly as the window's siblings are extracted —
`sed -n "/<<'PYTOK'\$/,/^PYTOK\$/p" build/free-tree-window-ruling.sh | sed '1d;$d'` → **34
lines** — and run standalone against the real package and the founder's read-only checkout:

```
$ python3 pytok.py …/build/ruling/pkg "/Users/deepankerseth/Work/Libration AI Platform"
-- placeholder guard: no new token in any staged file (4 pre-existing token(s) kept; 2 token name(s) quoted by carried door reports, which are verbatim records)
exit=0
```

**The declared numbers are the measured numbers.** My own independent sweep of the package
(`grep -rnoE '__[A-Z][A-Z0-9_]*__'`) returns nine occurrences in three files — and the
guard's two counters partition them correctly, because `found` is a **set per file**:

| file | distinct token names | guard's bucket |
|---|---|---|
| `exchange/THE_HANDOFF.md` (lines 2010, 2012) | `__LIKE_THIS__`, `__SHA__` | 2 → `kept` |
| `tools/session.py` (lines 1802 ×2, 2004, 2005, 2050) | `__PR__`, `__SHA__` | 2 → `kept` |
| `evidence/doors/scripts-door-proof.md` (lines 272, 668) | 2 names | 2 → `quoted` |

2 + 2 = **`kept` 4**; **`quoted` 2**. The read-back's noun is exact: `quoted += len(found)`
counts token **names**, and the line says *"token name(s)"*, not occurrences. The other two
carried reports (`banner-door-proof.md`, `records-door-145.md`) carry **no token at all**,
so the exemption is doing work for exactly one file.

**The two tokens are quotations, read in place.** Line 272 is a row of the scripts door's
own table enumerating the L4b window's refusals — the row for the guard that refuses when a
placeholder survives in the banner or the land message, which names the token shape and the
regex `__[A-Z][A-Z0-9_]*__` it uses. (That regex literal is itself **not** matched by `TOK`:
`__` followed by `[` fails `[A-Z]`.) Line 668 is inside the scripts door's verification that
three false banner claims were removed; it quotes the retired claim **as retired**, and the
door's own next sentence is *"The `Q2REVIEWS` marker no longer exists in the fill. ✓"* — the
token appears in a sentence whose point is that it is gone. Neither is a blank this landing
left; both are a prior door's bytes.

**The declared cure script is what made the change — proved both directions.**
`…/tmp/cure-window-pytok.py` holds two anchor pairs. Today's window contains `NEW` ×1 and
`NEW2` ×1 and `OLD` ×0, `OLD2` ×0; reverting only those two pairs and re-applying them
reproduces today's file **byte-for-byte** (`re-cured == today: True`). So the `PYTOK` delta
is exactly that script's output and nothing was hand-touched around it. (One wording note,
not a defect: the coordinator says "exactly two places" — two *replacement anchors*, which
`diff -u` renders as three hunks because the counter and the exemption block are separated
by unchanged lines.)

---

## R5-c · THE GUARD FALSIFIED BY INJECTION — SIX ARMS, ON A SCRATCH COPY

Every arm on `…/code-door-ruling-r5-clone/scratch`, a fresh `cp -R` of the package for each
arm, deleted afterwards. **The real package was never written.**

| arm | injected | required | observed |
|---|---|---|---|
| baseline | nothing | pass, `4 kept / 2 quoted` | `-- placeholder guard: … (4 pre-existing token(s) kept; 2 token name(s) quoted …)` exit 0 |
| 1 | `__NEWTOKEN__` appended to `START_HERE.md` (an EDIT) | REFUSE | `REFUSE: placeholder token(s) survive … START_HERE.md: __NEWTOKEN__` exit 1 |
| 2 | `__NEWTOKEN__` appended to the record `exchange/RULINGS_2026-09-08.md` | REFUSE | `REFUSE: … exchange/RULINGS_2026-09-08.md: __NEWTOKEN__` exit 1 |
| 3 | `__NEWTOKEN__` appended to `evidence/doors/records-door-145.md` | counted quoted, pass | pass, **`quoted` 2 → 3** |
| 4a | a second `__SHA__` in `exchange/THE_HANDOFF.md` — a token that file already carries on `main` | kept, pass | pass, `4 kept` (set semantics: the name is already counted) |
| 4b | `__PR__` into `exchange/THE_HANDOFF.md` — on `main` in `tools/session.py`, **not** in this file | REFUSE | `REFUSE: … exchange/THE_HANDOFF.md: __PR__` exit 1 |
| 5 | `evidence/doorsXtra/foo.md` with a token — prefix boundary | REFUSE | `REFUSE: … evidence/doorsXtra/foo.md: __NEWTOKEN__` exit 1 |
| 6 | `evidence/doors/sub/deep.md` with a token — nested | counted quoted, pass | pass, `quoted` 2 → 3 |

Arm 2 is worth naming: the record is **added**, so `git show main:exchange/RULINGS_2026-09-08.md`
exits non-zero, `on_main` is the empty set, and every token in it is new by construction.
The record is the file with the *least* slack in the guard, not the most. Arm 4b is the one
that proves the allowed set is derived **per file**, not pooled: the guard refuses a token
that exists on `main` in a sibling. Arm 5 proves `str.startswith("evidence/doors/")` does
not leak to a neighbouring directory name — and that path would be refused a second time by
the copy loop's catch-all anyway.

---

## R5-d · DOES THE EXEMPTION WEAKEN THE GUARD FOR THIS LANDING'S OWN FILES? — NO

Mechanically, over the package as staged, printing the branch each file takes:

```
EXEMPT    evidence/doors/banner-door-proof.md
EXEMPT    evidence/doors/records-door-145.md
EXEMPT    evidence/doors/scripts-door-proof.md
swept (authored/record): 20   exempt (carried door reports): 3   total: 23
```

**All 19 edits and the record are still swept**, by the same `main`-derived per-file rule as
before — arms 1, 2 and 4b are the proof, not the reading. Of the three exempt files, two
carry no token at all, so the exemption changes the outcome for **one file**.

Three more surfaces, checked because the exemption might have moved them:

- **The banner and the land message** are swept by a *separate*, older guard
  (`grep -qE '__[A-Z][A-Z0-9_]*__' "$BANNER" "$MSG"`, `:56–59`) that the cure did not touch.
  Measured on the real files: **0 matches each.**
- **The three files the window writes itself** — `fix_plan.md`'s banner block,
  `session/HANDOFF_LOG.md`'s appended entry, `evidence/doors/README.md` re-derived — never
  went through `PYTOK` in any round, because they are not staged. Swept by hand on my dry-run
  clone: **0 tokens** in the generated README, **0** in the appended entry.
- `evidence/doors/README.md` is written by the `PYDOORS` block *into the repository*, not
  staged into the package, so it does not reach the exemption either way.

**Verdict on the charge's question: the exemption does not weaken the guard for anything the
guard was built to catch.**

---

## R5-e · THE CARRIED REPORTS ARE THE DOOR'S OWN BYTES — `cmp`, ALL THREE

```
IDENTICAL  banner-door-proof.md
IDENTICAL  records-door-145.md
IDENTICAL  scripts-door-proof.md
```

`build/proof/doors/<f>` vs `build/ruling/pkg/evidence/doors/<f>`, sha256 both sides:

| report | sha256 |
|---|---|
| `banner-door-proof.md` | `082d1340cd2b71b5642a3fd07feb712a773cf06558bf23081810186f6f220556` |
| `records-door-145.md` | `c74136731d3a60d5ae66b251a0d058b54f2f72d80d1fe6908c7b5eab21fa3fa6` |
| `scripts-door-proof.md` | `5956999fee38066ee62cf816d4cb7f9f167a83fccff4b45e983ce00e1d2045ee` |

So the two quoted tokens are **the scripts door's own bytes**, not the coordinator's. The
exemption is exempting a file the coordinator did not write.

---

## R5-f · THE EXEMPTION'S SCOPE — IS `evidence/doors/` THE RIGHT BOUNDARY?

**The boundary is right in kind and slightly loose in mechanism.** Three findings.

**1. It is the right *kind* of boundary.** The guard's stated purpose, in its own header
comment (`:68–71`), is *"A token is a blank only if it is NEW"* — a blank **this landing
left**. A carried door report is by construction not authored by this landing: it is a prior
door's finished text, moved. The `main`-derived rule cannot be applied to it (the file does
not exist on `main` — that is the whole point of carrying it), so before the cure every
carried report was guaranteed to be judged by the *added-file* rule, under which every token
in it is new by construction. That is not a stricter guard; it is a guard applied to the
wrong class of file, and it fired on exactly that mismatch. Exempting the class is the
correct repair, not a weakening.

**2. What still guards a real blank hidden in a carried report.** Three things, in
decreasing strength:

- **`cmp` against the campaign original.** Not a window guard — I ran it, §R5-e. All three
  are byte-identical to `build/proof/doors/`, so no blank *could* have been inserted here.
- **`§4.7` check 2, the coordinator's answer.** Staged text, quoted whole: *"**The doored
  files are the doored bytes** — sha256 of each file at the landed commit equals the sha the
  code door reported."* **I accept it — but only because I have just made it true, and I
  would not have accepted it as it stood.** Check 2 binds a file only through *"the sha the
  code door reported"*, and until this paragraph **no door had reported a sha for any of the
  three**: the banner names all three by filename (¶1 and ¶15) and carries no sha for them,
  and rounds 1–4 of this report do not either. The three sha256s in §R5-e are now on the
  record, in a door report this landing itself carries into `evidence/doors/`, so a records
  door reading check 2 has something to compare against. Had I not published them, check 2
  would have been an empty guarantee for exactly the files the exemption uncovers.
- **The copy loop's own branch**, `evidence/doors/*) [ -f "$D/$rel" ] && REFUSE: $rel already
  exists`. A *landed* door report can never be overwritten. Verified against the real
  repository: all three paths **absent**.

**3. A strictly stronger boundary was available for the same money — ADVISORY A-14.** The
exemption trusts a **path prefix**; provenance would be cheaper to trust and impossible to
spoof. `cmp`-ing `$A/evidence/doors/<f>` against the door's own original under
`$W/build/*/doors/<f>` and exempting **only on equality** is one line, refuses by name, and
closes the residual hole (a coordinator hand-editing a carried report to hide a blank) that
the prefix rule leaves open. Non-blocking for this landing — I closed it by measurement — but
the next landing that carries door reports gets the hole back, and it is the last landing
before the buildout, which will carry this landing's own reports.

---

## R5-g · WILL THE WINDOW RUN CLEAN? — RUN, NOT REASONED

The charge asked for the other guards *mentally*. I ran them instead, on my own clone of
`main` at `27454de`, with `W` redirected into my job tmp — the only edit to the script being
the `W=` line (`diff` against the original: **that one line**), so nothing was written under
the real `build/` and the founder's checkout was never opened for writing.

```
-- DRY RUN: skipping the open-pull-request and protection checks
-- placeholder guard: no new token in any staged file (4 pre-existing token(s) kept; 2 token name(s) quoted by carried door reports, which are verbatim records)
   … 23 paths …
-- package: 23 file(s) copied (1 record, 19 edits, 3 door reports)
-- mirror_check: CLAUDE.md ≡ AGENTS.md outside the harness blocks
-- tools/session.py, tools/door.py and its witness compile
-- the door's rubric carries 7 facts; no fixed count in door.py; the meta line names the effort
-- NEVER_OPEN carries the sealed lane
-- HANDOFF_LOG: one entry appended
-- banner inserted at the top of ## Now
-- doors README re-derived: 50 files, 23 door / 10 coordinator / 17 unestablished
=== read-back ===
   fix_plan: +134 -0  (removed must be 0)
   dirty paths: 26  (expected 26 = package + fix_plan + HANDOFF_LOG + doors README)
   banner present whole and wrap-safe: 1
   restatement sites now pointing at the amendment: 20
   generated log entry: well-formed (515 words)
   banner prose: no duplication splice (1372 words, 0 repeated)
READY
```

**Exit 0. `EXPECTED_DIRTY = n + 3 = 23 + 3 = 26`, and the read-back measured 26** — the
number the charge expects and the number the fill pins (`TOTALPATHS 26`).

**`FLOOR` — re-measured, not accepted.** The generated entry is **515 words** on my own clone
at `27454de`, which is exactly the `FLOOR_MEASURED` comment's declared 515, and
`FLOOR = 509 = 515 − 6`. **A-12 of round 4 is DISCHARGED**: the comment now names `27454de`,
the commit `main` is actually on, and the count it names is the count I measured.

**Every remaining guard, driven against the REAL package and the REAL repository** (all
reads; the founder's checkout is still `27454de`, `main`, **0 dirty paths** on a re-read
after all of my work):

| guard | measured |
|---|---|
| banner / land-message token sweep | **0** matches in each |
| `cmp -s "$BANNER" "$DOORED"` | **identical**; both `bf0e3d49bcf87286da58c069190e59a3f46d80f41a3f9d38c3a970e783498b36` — the coordinator's `bf0e3d49…` verified |
| the record is an ADD | `exchange/RULINGS_2026-09-08.md` **absent** from the repo |
| the three door reports are ADDs | all three **absent** from the repo |
| 19 edit targets exist | **19/19 present** |
| no edit is a no-op (`cmp` refuses byte-identical) | **0 of 19** identical |
| the founder's `AGENTS.md` permission sentence | present in the record, **×1** |
| 11 sealed paths present in repo / absent from package | **clean, both directions** |
| `sheets/` or `infra/` in the package | **0 files** |
| `nadds` = 1, `nedits` ≥ 19, `ndoors` ≥ 1 | 1 / 19 / 3 |
| `PYDOORS` places `scripts-door-proof.md` | **`\| scripts doors \| 1 \| scripts-door-proof \|`** — the sixth kind of my round 4, still placing it; `records-door-145` under records doors, `banner-door-proof` under banner doors |
| `session.py verify` read-back | `62 of 64; 2 FAILED` — **both clone artifacts**, identical in kind to the counterfactual round 1 established: on a pristine clone with no package, `63 of 64; 1 FAILED` (`campaign.repo names … the other clone`), and the second is `the tree is dirty: 24 paths`, which is what copying the package in *does*. Echoed under `\|\| true`; it cannot refuse. |

**The package has not moved since round 4** — checked two ways, because a delta round that
assumes it would be worthless: `find build/ruling/pkg -newermt '2026-09-10 17:33'` returns
**nothing**, and I re-derived the totals against `main` myself — **33 hunks, 223 added, 36
removed**, the numbers round 4 recorded and the numbers the banner claims (*"33 hunks, 223
lines added, 36 removed"*).

**Two things I cannot run and do not claim.** The live `gh pr list` (no open PR) and the
`required_pull_request_reviews != null` protection read are skipped under `LIBRATION_DRYRUN`;
they are world state at the moment the window opens, not properties of this package.

---

## ROUND 5 — REFUSED

**None.** Every fact the coordinator declared was measured and every one held.

## ROUND 5 — ADVISORIES

**A-14 (new, minor — the one real observation of this round).** The exemption trusts a path
prefix where it could trust provenance. `cmp` against the door's own original under
`build/*/doors/`, exempting only on equality, is one line and closes the residual hole; the
prefix rule leaves a hand-edited carried report unguarded by the window. Non-blocking here
because I `cmp`-ed all three myself (§R5-e) and published their sha256s so `§4.7` check 2 has
something to bind to (§R5-f) — but the next landing to carry door reports gets it back.

**A-15 (new, cosmetic).** The guard's new four-line comment says check 2 *"compares its bytes
to the door's own original"*. Check 2 as staged says the landed sha256 equals *"the sha the
code door reported"* — the door's original only if a door measured it. The comment states the
intent; the canon states a weaker mechanism. One phrase (*"to the sha the code door
reported"*) makes the comment true of the text it cites.

**A-12 (round 4) — DISCHARGED.** The `FLOOR_MEASURED` comment now names `27454de` and 515
words; I measured 515 on a clone at `27454de` and `FLOOR = 509`.

**A-5, A-9, A-11, A-13 (carried, all cosmetic).** None is reached by this delta and none
changed. **A-5** is the one with a deadline: the record's title still stops short of the
material this landing's own record carries, and this is the last landing before the file is
canon. **A-6, A-7** unchanged. **A-10** discharged, **A-2** moot.

## ROUND 5 — COULD NOT VERIFY

**The live-world checks the window makes at run time** — no open pull request, and `main`'s
protection carrying `required_pull_request_reviews` — are skipped under the dry run and were
not read by me this round.

## WHAT IS RIGHT WITH THIS ROUND

The refusal was **correct behaviour, not a bug**: the guard met a class of file it had never
met before (a carried report is an *added* file, so every token in it is new by construction)
and refused rather than guessing. The cure names its reason in four lines beside the code,
counts what it skips instead of hiding it, and reports both numbers in the read-back — so the
next reader sees `2 token name(s) quoted` and knows to go look. And the delta is **exactly**
the declared change: reverting the three declared edits lands on round 4's sha256 to the
byte, which is the strongest form this claim can take.

**Facts checked this round: 90. Refused: 0.** The split, so the number can be audited
rather than believed: **4** world-state readings of the founder's checkout (HEAD, branch,
dirty, and a re-read of dirty after all my work); **19** in the delta proof of §R5-a (7
revert anchors each asserted to occur exactly once, the reconstruction's 320 lines and its
sha256 against round 4's, the diff's hunk count and each of its 5 hunks identified, `bash -n`,
329 lines, today's sha256, and the +10-word corroboration); **5** in the forward direction of
the cure (`NEW`×1, `NEW2`×1, `OLD`×0, `OLD2`×0, re-cured ≡ today); **11** in §R5-b (34-line
extraction, the standalone run, `kept` 4, `quoted` 2, my independent 9-occurrence sweep, the
three per-file token sets, the regex literal not matching itself, and the two quotations read
in place); **7** injection arms in §R5-c; **6** in §R5-d (20 swept / 3 exempt, the banner and
land-message sweeps, the re-derived README, the generated log entry); **6** in §R5-e (three
`cmp`s, three sha256 pairs); **5** in §R5-f (check 2 quoted from the staged canon, the banner
carrying no sha for the three, and the three paths absent from the repository); and **27** in
§R5-g (the dry run's 12 progress lines and 6 read-back lines, plus the 13-row real-package
table, less overlaps, plus the two independent proofs that the package has not moved since
round 4). Two new advisories (**A-14**, **A-15**), both minor; **A-12 discharged**; six
carried and unchanged. The founder's checkout is `27454de`, `main`, **0 dirty paths**,
unwritten by me. I expect the window to run clean.

CODE SAFE
