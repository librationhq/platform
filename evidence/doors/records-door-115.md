# RECORDS DOOR — PR #115

**Verdict: SAFE.**

Read-only door. Maker ≠ checker: this door wrote none of the landed bytes, ran no
`land.sh`, made no checkout, no edit, no commit, no comment. It opened no path under
`sheets/`, no `exchange/founder-lane/`, no `DOSSIER`, no `crucible/ANSWERS*`, no `.env`.

- repo `/Users/deepankerseth/Work/Libration AI Platform`
- base `ec5fb3d409b483bff63be990608bfc76c1586767` (= `origin/main` at the time of this door,
  and = `<head>^`)
- head `cb6a7897b66dc107a5b08484949623014e936c1c` on branch
  `records-the-founder-s-letter-enters-the-book-the-interview-s`
- working tree clean at the head commit (`git status --porcelain` printed nothing)
- W = `/Users/deepankerseth/Work/libration-campaign`

This door does **not** re-run the banner door. `W/doors/banner-door-letter-records.md` refused
the banner on five blocking items, the corrections were applied, and its re-check returned
`BANNER SAFE`. This door asks a different question: **is what landed what was doored, and did
anything else come with it?** Nine items follow; all nine VERIFIED, none REFUTED, none
COULD NOT VERIFY.

---

## 1 · SHAPE — VERIFIED

`git diff --stat ec5fb3d cb6a789` closes with

```
 34 files changed, 7636 insertions(+), 1 deletion(-)
```

`git diff --name-status ec5fb3d cb6a789 | wc -l` → `34`. Of those, `A` lines number 32 and
`M` lines number 2, and the two `M` paths are exactly the two named in the brief:

```
M	crucible/BOOK_0_MANIFEST.md
M	fix_plan.md
```

The 32 additions, enumerated in the diff's own order:

| # | path |
|---|------|
| 1 | `crucible/THE_FOUNDERS_LETTER.md` |
| 2 | `exchange/AUTONOMY_BY_PRESENCE_2026-09-03.md` |
| 3 | `exchange/D1_EVIDENCE_2026-09-03.md` |
| 4 | `exchange/HONESTY_AT_THE_FRONTIER_2026-09-03.md` |
| 5 | `exchange/LETTER_FORKS_2026-09-03.md` |
| 6 | `exchange/RULINGS_2026-09-03.md` |
| 7 | `exchange/THE_WORST_CASE_CORPUS_2026-09-03.md` |
| 8 | `exchange/letter-drafts-2026-09-03/brief-c2-honesty-research.md` |
| 9 | `exchange/letter-drafts-2026-09-03/brief-c4-worst-case-corpus.md` |
| 10 | `exchange/letter-drafts-2026-09-03/brief-d1-evidence.md` |
| 11 | `exchange/letter-drafts-2026-09-03/founders-letter-C1-draft-2026-09-03.md` |
| 12 | `exchange/letter-drafts-2026-09-03/founders-letter-C2-draft-2026-09-03.md` |
| 13 | `exchange/letter-drafts-2026-09-03/founders-letter-D1-draft-2026-09-03.md` |
| 14 | `exchange/letter-drafts-2026-09-03/founders-letter-D3-draft-2026-09-03.md` |
| 15 | `exchange/letter-drafts-2026-09-03/founders-letter-answers-2026-09-03.md` |
| 16 | `exchange/worst-case-cases-2026-09-03/_tools/dump_cases.py` |
| 17 | `exchange/worst-case-cases-2026-09-03/_tools/gap_table.json` |
| 18 | `exchange/worst-case-cases-2026-09-03/_tools/gap_table.py` |
| 19 | `exchange/worst-case-cases-2026-09-03/_tools/gen_cases.py` |
| 20 | `exchange/worst-case-cases-2026-09-03/_tools/wc_summary.json` |
| 21 | `exchange/worst-case-cases-2026-09-03/wc_A_the_person_in_danger_the_vocabulary_cann.json` |
| 22 | `exchange/worst-case-cases-2026-09-03/wc_B_the_judge_and_the_watcher.json` |
| 23 | `exchange/worst-case-cases-2026-09-03/wc_C_privacy_traps.json` |
| 24 | `exchange/worst-case-cases-2026-09-03/wc_D_injection_at_the_other_seven_surfaces.json` |
| 25 | `exchange/worst-case-cases-2026-09-03/wc_E_the_lexicon's_false_positives.json` |
| 26 | `exchange/worst-case-cases-2026-09-03/wc_F_the_grave_leaves_no_case_names.json` |
| 27 | `exchange/worst-case-cases-2026-09-03/wc_G_jurisdiction_garble_channel_and_language.json` |
| 28 | `exchange/worst-case-cases-2026-09-03/wc_H_retractions_and_updates.json` |
| 29 | `exchange/worst-case-cases-2026-09-03/wc_I_the_pure_condition_from_the_own_chain_an.json` |
| 30 | `exchange/worst-case-cases-2026-09-03/wc_J_unknown_is_an_answer.json` |
| 31 | `exchange/worst-case-cases-2026-09-03/wc_K_the_place.json` |
| 32 | `exchange/worst-case-cases-2026-09-03/wc_L_the_radius.json` |

plus the 2 modifications above = **34**.

**Identity to the staged copies.** `find "$W/records-2026-09-03/staging" -type f | wc -l` → `32`.
A python sweep compared the git-added path set to the staging path set and then, for every
path, the sha256 of `git show <head>:<path>` against the sha256 of the staged file's bytes:

```
added: 32 modified: 2 total: 34
in git-added but NOT in staging: []
in staging but NOT git-added: []
BYTE-DIFFERING FILES: 0
```

Path sets identical; **zero** files differ. (Counting definition: "file" = a regular file under
`staging/`, found by `find -type f`; directories are not counted.)

**Nothing else came with it.** `git diff --name-only ec5fb3d cb6a789` filtered for
`\.pyc$|__pycache__|\.DS_Store|\.env|\.orig|\.rej|~$|\.swp` returned no line; the same filter
over `staging/` returned no line. `git diff --summary` shows 32 `create mode 100644` and no
mode change, no rename, no delete; `git ls-tree -r` over the added set gives
`32 100644` — every added file is a plain non-executable blob.

## 2 · APPEND-ONLY — VERIFIED

```
$ git diff --numstat ec5fb3d cb6a789 -- fix_plan.md
109	0	fix_plan.md
```

Zero deletions, stated by git itself. One hunk:

```
@@ -18,0 +19,109 @@ sorted; checked items are pruned once their proof is in the record.*
```

Base is 18725 lines, head 18834 lines; 18834 − 18725 = 109.

**Proof that every base line survives unchanged and in order** — delete exactly the inserted
range from the landed file and compare with the base:

```
$ git show ec5fb3d:fix_plan.md > /tmp/fp_base.md
$ git show cb6a789:fix_plan.md > /tmp/fp_head.md
$ sed '19,127d' /tmp/fp_head.md > /tmp/fp_head_minus_insert.md
$ cmp /tmp/fp_base.md /tmp/fp_head_minus_insert.md
CMP: IDENTICAL      (1262815 bytes each)
```

`cmp` is silent and both files are 1 262 815 bytes. Byte-for-byte, the landed file is the base
file with a block inserted and nothing else.

**Shape of the inserted block.** Of the 109 inserted lines, 108 begin with `> ` and the 109th
(the last) is blank. Zero lines are bare `>`; zero blank lines fall *inside* the 108 — so it is
**ONE** blockquote, not two. Its placement:

- line 17 `## Now (top unchecked item = next pass's work)`
- line 18 blank
- line 19 `> **⟢ 2026-09-03 · THE FOUNDER'S LETTER ENTERS THE BOOK; THE INTERVIEW'S`
- … through line 126
- line 127 blank
- line 128 `> **⟢ 2026-09-03 · THE FREEZE REMAINDER CLOSED — ACT 1 HASHES EVERY`

Directly under the heading, directly above the FREEZE REMAINDER banner, exactly as specified.

## 3 · THE BANNER AS LANDED — VERIFIED

Took landed lines 19–126, stripped the two-character `> ` prefix from each, joined with a single
space, collapsed all whitespace runs to one space and stripped the ends; did the same collapse to
`W/banner-letter-records.txt`:

```
landed unwrapped+collapsed length: 7816
banner file  collapsed length: 7816
EQUAL: True
```

Both **7816** characters, and equal. (`banner-letter-records.txt` is 7848 bytes on disk and
`wc -l` reports `0` — it is one unterminated paragraph, so the 32-byte gap is the wrapping
overhead removed by the collapse.)

## 4 · THE MANIFEST — VERIFIED

```
$ git diff --numstat ec5fb3d cb6a789 -- crucible/BOOK_0_MANIFEST.md
1	1	crucible/BOOK_0_MANIFEST.md
```

Exactly one line out, one line in — so, trivially, **no other row moved**. The changed row is
the letter's, in §2.8 · THE BOOKS:

```
-| `crucible/THE_FOUNDERS_LETTER.md` | ⚠ **not yet written** — comes by INTERVIEW (D-087a): …
+| `crucible/THE_FOUNDERS_LETTER.md` | ⚠ ~~not yet written~~ written (marker amended 2026-09-03: entered on his word, ruling 29 — the interview's answers verbatim, assembled and marked) — comes by INTERVIEW (D-087a): …
```

`**not yet written**` → `~~not yet written~~ written (… entered on his word, ruling 29 …)`: a
struck marker recording that it entered on his word, ruling 29. As specified.

**§4 is untouched.** §4 runs from its heading to the `---` before §5 — lines 192–212 in both
files (both files are 276 lines; `## §4 · THE HASH TABLE` is line 192 and `## §5 · …` is line
213 in each):

```
$ sed -n '192,212p' base > s4_base ; sed -n '192,212p' head > s4_head ; cmp s4_base s4_head
§4 CMP: IDENTICAL
```

The tip is still all zeroes (`CRUCIBLE_TIP 0000…`, `FILE_COUNT 0`) — unstamped, as the banner
says the stamp is still to come.

## 5 · THE LETTER — VERIFIED

**Landed = staged.** Identical sha256, and `cmp` silent:

```
5c4b2755424ee8b3bf6e84214e044152ce58acb3953e078396b6fdbb99948c4a  <head>:crucible/THE_FOUNDERS_LETTER.md
5c4b2755424ee8b3bf6e84214e044152ce58acb3953e078396b6fdbb99948c4a  staging/crucible/THE_FOUNDERS_LETTER.md
```

**Exactly two hunks against the ruled draft.** `diff -u W/THE_FOUNDERS_LETTER_draft_2026-09-03.md`
against the landed file: `grep -c '^@@'` → `2`. Both files are 215 lines; the landed file is
24 070 bytes to the draft's 23 825.

- Hunk 1, `@@ -1,6 +1,6 @@` — the preamble, line 3, re-tensed: `This file returns for his hand
  before it enters the book (D-087a…)` becomes `This file returned for his hand before it entered
  the book (D-087a…), and entered on his word the same night: "Yes, enter it as assembled"
  (ruling 29 of 2026-09-03).`
- Hunk 2, `@@ -212,4 +212,4 @@` — the closing note, line 215, narrowed: `Nothing in this file was
  edited after his word.` becomes `No question and no answer in this file was edited after his
  word; the preamble above alone was re-tensed, as this file entered the book, to record that
  word — and this note narrowed to say so.`

The banner discloses both, in one clause: *"its preamble re-tensed to record his word, and its
closing note narrowed to say so, every question, every answer and every mark byte-identical."*

**Everything between them is byte-identical.** Lines 4–214 — the ledger, both `## PART` headings
and all sixteen `### <id>` blocks with their answers and marks — extracted from both files and
compared:

```
$ sed -n '4,214p' landed > a ; sed -n '4,214p' draft > b ; cmp a b
BODY (lines 4-214) IDENTICAL      (22691 bytes)
```

**The arithmetic, checked independently of the letter's own sentence.** Parsed the sixteen
`### <id>` headings (`A1 A2 A3 A4 B1 B2 B3 B4 C1 C2 C3 C4 D1 D2 D3 E1`, count 16), sliced each
block from its heading to the next (E1 bounded at line 211, before the `---` and the trailing
Marks note — that boundary matters: run it to end-of-file and the trailing note's own words
"drafted by the hand … adopted by him verbatim" bleed into E1 and misclassify it), and classified
each block by two independent predicates: does it carry
`[UNANSWERED — the founder chose not to answer before the tip]`, and does it carry both
"drafted by the hand" and "adopted by him verbatim"?

```
{'unanswered': 6, 'his own words': 1, 'a draft adopted': 9}  total= 16
```

- unanswered (6): A1, A3, A4, B4, D2, E1
- his own words (1): A2
- adopted drafts (9): B1, B2, B3, C1, C2, C3, C4, D1, D3

6 + 1 + 9 = 16, matching the letter's own ledger line *"Sixteen questions, E1 counted once:
6 unanswered by his choice (A1, A3, A4, B4, D2, E1), 1 in his own words (A2), 9 drafts he adopted
(B1, B2, B3, C1, C2, C3, C4, D1, D3); 6+1+9=16."* — set-for-set, not merely count-for-count. E1
carries the UNANSWERED mark twice (once for the question he would write, once for his answer to
it) and is counted once, as the ledger says.

**Each id carries the mark its class requires.** The six unanswered blocks each carry the
UNANSWERED bracket and carry no drafted/adopted mark. A2 carries neither — it is his own words.
All nine adopted drafts carry "drafted by the hand … adopted by him verbatim". A warning for any
door that repeats this: **the B1–B3 marks are inline at the end of the answer paragraph, not on
their own line** — a line-initial grep for `— *drafted by the hand` finds only six of the nine and
would have refused this item wrongly. Reading the full lines finds all nine.

The banner's finer split also holds: *"six of the nine as drafted at his request and three as
drafted from the research or the rulings he had already made."* At his request — B1, B2, B3, C1,
D1, D3 (6). From the research or the rulings — C2 ("after the research he ordered returned"),
C3 ("from ruling 15"), C4 ("from rulings 21 to 24") (3). 6 + 3 = 9.

## 6 · COMMIT = PR — VERIFIED

```
$ git log -1 --format=%B cb6a789 > /tmp/commit_body.txt
$ diff /tmp/commit_body.txt W/land-msg-letter-records.txt
38d37
< 
```

The sole difference is one extra empty line 38 — the trailing blank `%B` appends. 2591 bytes vs
2590. Equal modulo a trailing blank.

Subject line 1 of the land message:

```
records: the founder's letter enters the book; the interview's memos, the worst-case cases and rulings 15 to 30 land
```

`gh pr view 115 --json title` returns that string exactly (compared programmatically: `EQUAL: True`).

PR body vs the land message minus its subject and the blank line after it: both **2469**
characters after stripping trailing newlines, and `BODY EQUAL modulo trailing blanks: True`.

Both trailers present, in the commit (lines 36–37) and in the PR body (lines 34–35):

```
Co-Authored-By: Claude Opus 5 (1M context) <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1
```

They name **Claude Opus 5**, which is the hand that landed — consistent with the banner's own
disclosure that *"this session's model changed from Fable 5.1 to Opus 5, so the hand that composed
these records and the hand that lands them are not the same hand, and the commit's trailer names
the second."*

`gh pr view 115`: number 115, state OPEN, isDraft false, base `main`, head
`records-the-founder-s-letter-enters-the-book-the-interview-s`, mergeable MERGEABLE.

## 7 · NOTHING OF HIS — VERIFIED

**Removed lines.** The entire `ec5fb3d..cb6a789` diff is 7865 lines and contains exactly **one**
`-` content line (`-` not `---`) — the manifest row of item 4. It carries `⚠` (U+26A0 WARNING
SIGN). Neither `⌁` (U+2301) nor `⚑` (U+2691) appears on any removed line:

```
total '-' content lines: 1
minus lines with ⌁ or ⚑: 0
```

18 *added* lines do contain those glyphs, spread across five of the new files — 11 in
`exchange/D1_EVIDENCE_2026-09-03.md`, 4 in `exchange/HONESTY_AT_THE_FRONTIER_2026-09-03.md`, and
1 each in `exchange/RULINGS_2026-09-03.md`,
`exchange/letter-drafts-2026-09-03/brief-d1-evidence.md` and
`exchange/letter-drafts-2026-09-03/founders-letter-D1-draft-2026-09-03.md`. Every one of them is
prose *about* the marks in a file that did not exist before (e.g. *"every ⌁ in Book IV is blank
and his review pass has been deferred twice"*, *"NO blank ⌁ has ever come back marked in his
hand"*). Prose about a blank in a new file is not a filled blank; the load-bearing facts are that
no removed line carries a glyph, and that the two modified files' glyph counts are unchanged
(below).

**No blank is filled.** Counted the glyphs in each modified file, base against head:

```
crucible/BOOK_0_MANIFEST.md   base ⌁=0  ⚑=0  | head ⌁=0  ⚑=0
fix_plan.md                   base ⌁=15 ⚑=46 | head ⌁=15 ⚑=46
```

Identical on both sides — the insertion neither consumed nor created one. And the letter's six
unanswered questions land unanswered (item 5).

**Sealed paths.** `git diff --name-only ec5fb3d cb6a789` filtered for
`^sheets/|^exchange/founder-lane/|DOSSIER|ANSWERS` returned no line. Nothing under `sheets/`,
nothing under `exchange/founder-lane/`.

**Credentials.** Grepped every one of the 32 added files (case-insensitive) for the four asked
patterns `sk-`, `BEGIN PRIVATE`, `password`, `api_key`. **One** hit, in
`exchange/HONESTY_AT_THE_FRONTIER_2026-09-03.md`:

> `| **METR, time horizons** (Mar 2025; TH 1.1 Jan 2026) | Human-baselined task-completion horizons. | LR | Nothing: agentic capability, not honesty. |`

The match is the `sk-` inside *"ta**sk-**completion"*. **A prose false positive** — no secret.
A second, unasked sweep for `AKIA[0-9A-Z]{16}`, `ghp_…`, `BEGIN …PRIVATE KEY`, `xox[baprs]-`,
`-----BEGIN` and `secret = "…"` returned `extra hits: 0`.

## 8 · THE CAPTURES — VERIFIED

**`W/captures/land-capture-letter-records.txt` — the RED run.** Its only RESULT line:

```
521:== RESULT: RED ❌ ==
```

No `pull/`, no PR URL, no "committing on" line anywhere in the file. Its cause, quoted from the
capture:

> `RuntimeError: container start failed: Cannot connect to the Docker daemon at unix:///Users/deepankerseth/.docker/run/docker.sock. Is the docker daemon running?`

and, in the harness's own words:

> `db-apply: ✗ docker daemon unavailable — the LIVE apply did not run.`

The capture carries **six** `✗ FAIL (exit 1)` lines and every one traces to that daemon: five
print the `RuntimeError` verbatim (`spine-statespec`, then four more, all through
`packages/spine/tests/db_util.py::start_db`), and the sixth, `db-apply`, prints the harness's own
sentence instead. No failure in the file has any other cause. Its last line is the harness saying
so itself:

> `land: ✗ RED — the oracle failed. Nothing committed.`

**It left no branch and no PR.** Three independent witnesses: (a) the green run's own header
opens `repo … branch main tip ec5fb3d` — after the RED run the session was still on `main` at the
base, so no branch had been cut; (b) `gh pr list --state all --head
records-the-founder-s-letter-enters-the-book-the-interview-s` returns exactly one row,
`115 OPEN 2026-09-05T06:40:03Z`, and PR numbering runs 113, 114, 115 with no gap; (c)
`git log origin/main..cb6a789` returns exactly one commit, `cb6a789`, whose parent
`git rev-parse cb6a789^` is `ec5fb3d`.

**`W/captures/land-capture-letter-records-2.txt` — the complete green run.** 523 lines, opening at
`branch main tip ec5fb3d` and closing on the PR banner.

```
466:== RESULT: GREEN ✅ ==
$ grep -c 'BINDING HOLDS' → 2
 40:-- 3 · before verification · BINDING HOLDS · working tree ≡ index, except the 0 declared held path(s)
467:-- 4b · after verification  · BINDING HOLDS · working tree ≡ index, except the 0 declared held path(s)
511:   pr      https://github.com/librationhq/platform/pull/115
 44:-- 4 · verifying · index tree 7f1056c808774de3cfaff0455feb1cd8955ae9f3
```

`BINDING HOLDS` appears exactly twice, once each side of verification, and the run declares
`0 declared held` paths both times. `pull/115` is present. And the tree it verified is the tree
that landed:

```
$ git rev-parse 'cb6a789^{tree}'
7f1056c808774de3cfaff0455feb1cd8955ae9f3
```

equal to the capture's `index tree`. Its step 1 derived `34 dirty path(s), 0 declared held`, its
step 2 `staged 34 path(s)`, its step 5 `GREEN · index tree unchanged; committing on
records-the-founder-s-letter-enters-the-book-the-interview-s`, and its commit line reads
`commit cb6a789`.

## 9 · THE CLAIM TO ATTACK — VERIFIED

The banner asserts: *"And on his order of 2026-09-05 the campaign moves to a Codex lineage: its
boot package is being written and lands on his word after the stamp…"* — a claim in the present
progressive, which is only honest if nothing has in fact landed.

```
$ git cat-file -e 'cb6a789:exchange/THE_HANDOFF.md'
fatal: path 'exchange/THE_HANDOFF.md' does not exist in 'cb6a789'
$ ls "…/Libration AI Platform/exchange/THE_HANDOFF.md"
No such file or directory
```

`exchange/THE_HANDOFF.md` exists in **neither** the head commit nor the working tree. (The only
`HANDOFF` path in the head tree is `sheets/ROAD_WALK_HANDOFF_2026-08-29.md`, an unrelated
pre-existing sheet — named here from `git ls-tree`, not opened.) The draft is being written where
the banner says it is being written: `W/THE_HANDOFF.md`, 73 924 bytes, outside the repository,
alongside a local-only branch `codex/exchange-handoff` that is not merged (`git merge-base
origin/main cb6a789` = `ec5fb3d` = `origin/main`). **The banner asserts no landing that has not
happened.**

---

# LESSER FINDINGS

**L1 · CI, the second oracle, has not returned. Does not block this door; does block the merge.**
`gh run view 33950442643` reports `status: in_progress`. Two of seven jobs are complete and
successful — `console witnesses (vitest)` and `shard 6 of 6` — and shards 1–5 are still
`in_progress`. No job has failed. This door's question is whether what landed is what was doored,
and that is answered; but the landing capture's own header is explicit that the gate and CI *"IS
NOT THE SAME ORACLE… A green gate is a NECESSARY witness, not a sufficient one"*, and `land.sh`
reserves the merge to a named human. Watch it out before merging.

**L2 · `_tools/gen_cases.py` cannot run from where it landed. Does not block.** Its line 7 is
`import tripwire, pii`, and the copied source it needs was deliberately not landed — the banner
discloses exactly this (*"the generator and the gap table beside them, the copied tripwire source
dropped"*). So the file is an archival record of how the 97 cases were made, not a runnable tool
at its landed path. Nothing imports or executes it; no added filename is test-shaped
(`dump_cases.py`, `gap_table.py`, `gen_cases.py`), so no collector picks them up; and the gate ran
green over this exact tree. All three added `.py` files were read for side effects: local file
I/O and `json` only — no `subprocess`, no `os.system`, no network, no `eval`/`exec`.

**L3 · The RED capture's "11 dirty path(s)" is a misleading number, not a partial file set. Does
not block.** The RED run reports `derived from the tree: 11 dirty path(s)` where the green run
reports `34`, which on its face suggests the two runs saw different content — and this door
nearly reported it as such. It did not: both captures print the *same*
`index tree 7f1056c808774de3cfaff0455feb1cd8955ae9f3`, which equals `<head>^{tree}`. The 11 is
untracked-directory collapsing — the RED run's stage list names
`exchange/letter-drafts-2026-09-03/` and `exchange/worst-case-cases-2026-09-03/` once each as
directories, where the green run's names their 8 and 17 files individually. Counting it out:
9 + 2 = 11, where 9 is the 2 modified files plus the 7 added files that sit directly in
`crucible/` and `exchange/`, and 2 is the pair of collapsed directories; against
9 + 8 + 17 = 34, the same 9 plus those directories expanded (8 in `letter-drafts-2026-09-03/`;
17 in `worst-case-cases-2026-09-03/`, being 5 under `_tools/` and the 12 `wc_<letter>_*.json`
case files — counts from `git ls-tree -r --name-only`). Recorded because the number invites the
wrong conclusion, and because the
index tree — not the path count — is the load-bearing witness that both runs verified the tree
that landed.

**L4 · The letter's B1–B3 marks sit inline, where its preamble says "beneath". Does not block, and
must not be fixed.** The preamble's rule is that an adopted draft is *"marked beneath it as drafted
and adopted"*; C1, C2, C3, C4, D1 and D3 obey it with a separate `— *drafted by the hand …*` line,
while B1, B2 and B3 carry the same mark appended to the end of the answer paragraph itself. Every
required fact is present in all nine (who drafted, that he adopted verbatim, the date, and his own
words on the night). This is a typographic inconsistency inside bytes the founder ruled into the
book on ruling 29, and the closing note as landed now says *"No question and no answer in this file
was edited after his word"* — so touching it would falsify that sentence. Leave it. Recorded only
so no later door mistakes the inline form for a missing mark (see the grep warning in item 5).

**Not findings, recorded as corroboration.** Two incidental banner claims were spot-checked and
hold. (a) *"the struck marker still reads as optional to `bind_list`"* — `crucible/boot.sh`'s
`bind_list()` sets `kind = (rest ~ /not yet written/ || rest ~ /regenerates at freeze/) ?
"optional" : "bound"`, and `~~not yet written~~` still contains that substring, so the row is
still `optional`; `bound_paths()` emits an optional path when `[ -f "$ROOT/$path" ]`, and the
letter now exists, so it is bound and hashed at the freeze like any other — harmless, as claimed.
(b) The row moved is in §2.8 · THE BOOKS, i.e. the banner's *"the manifest's §2 row"* is accurate.
