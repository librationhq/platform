# Banner door — the architecture landing's `fix_plan.md` banner

*Independent banner door, 2026-09-06. Subject: the 19,693-byte architecture banner,
sha256 `df6b310cd6ba0e7c5b41f99ed4d3c63ff015d7acf658862e8dd2a5b40a61f235`. I made none
of this landing. A banner door refuses sentences, not landings.*

**Copy read:** all three. I read `/Users/deepankerseth/Work/libration-campaign/build/banner-arch.txt`
as the working text, and proved the other two are the same bytes before driving anything:

```
$ shasum -a 256 build/banner-arch.txt build/briefs-arch/banner-arch-as-doored.txt
df6b310cd6ba0e7c5b41f99ed4d3c63ff015d7acf658862e8dd2a5b40a61f235  build/banner-arch.txt
df6b310cd6ba0e7c5b41f99ed4d3c63ff015d7acf658862e8dd2a5b40a61f235  build/briefs-arch/banner-arch-as-doored.txt
```

The `fix_plan.md` copy was reconstructed **wrap-safe** — `re.sub(r'^[ \t]*> ?', '', line)`
over lines 19–294, paragraphs rejoined — and hashes identically:

```
raw block lines: 276 | lines with leading ws before >: 0 | paras: 8
recon bytes: 19693   recon sha: df6b310cd6ba0e7c5b41f99ed4d3c63ff015d7acf658862e8dd2a5b40a61f235
orig  bytes: 19693   orig  sha: df6b310cd6ba0e7c5b41f99ed4d3c63ff015d7acf658862e8dd2a5b40a61f235
EQUAL: True
```

**Tree driven against:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bannerdoor/repo`
(clone of `main` at `574902c` with this landing's window applied; 46 changed paths).
"Before" comparisons are `git show main:<path>` there and in
`/Users/deepankerseth/Work/Libration AI Platform` (clean, `574902c`). I did not run
the gate, open a pull request, or edit either tree. Nothing under `sheets/`,
`exchange/founder-lane/`, `DOSSIER*`, `crucible/ANSWERS*` or any `.env` was opened.

**106 claims driven** — counted from this report's own entries, not remembered:
`grep -oE '^\| V[0-9]+ '` returns 93, contiguous V1–V93 with no gaps and no duplicates,
and there are 13 `##`-headed R/C/P entries. **5 REFUTED · 3 COULD NOT VERIFY · 3 FLAGGED
· 2 PARTIAL · 93 VERIFIED.**

---

# ① THE REFUTATIONS

## R1 — REFUTED. The after-sha of `exchange/THE_HANDOFF.md` is wrong.

**The sentence:**

> Its sha256 moves from `6a7d5f49…` to `a5c6d054…`, **and that supersedes a claim the
> evidence landing made hours ago**: `evidence/MANIFEST.md` records that the thirteen
> `handoff-sections/` files reproduce the tracked handoff byte-for-byte at `6a7d5f49…`,
> which was true of the file as it stood at `574902c` and is why they were correctly dropped.

**The commands:**

```
$ git show main:exchange/THE_HANDOFF.md | shasum -a 256
6a7d5f49220b76d628df2934b54895540c915f230e4910debe3414bba002f6c2  -

$ shasum -a 256 exchange/THE_HANDOFF.md
8eb76607472b1a1cb7874c2648d1851dd14d811c8f49c00996d1087044dd1a00  exchange/THE_HANDOFF.md

$ python3 -c "import hashlib;b=open('exchange/THE_HANDOFF.md','rb').read();print(len(b),hashlib.sha256(b).hexdigest())"
122727 8eb76607472b1a1cb7874c2648d1851dd14d811c8f49c00996d1087044dd1a00
```

Driven against the maker's own staging area, to rule out a window artefact:

```
$ shasum -a 256 build/arch/exchange/THE_HANDOFF.md
8eb76607472b1a1cb7874c2648d1851dd14d811c8f49c00996d1087044dd1a00   (mtime Sep 6 21:14)
```

And the origin of the banner's figure:

```
$ grep -rl 'a5c6d054' build/          -> banner-arch.txt, banner-arch-draft.md,
                                         COORD-MINE-handoff-supersession.md,
                                         briefs-arch/banner-arch-as-doored.txt
$ grep -rl '8eb76607' build/          -> (nothing)
```

**Verdict: REFUTED.** The before-sha `6a7d5f49…` is exact. The after-sha is
`8eb76607472b1a1cb7874c2648d1851dd14d811c8f49c00996d1087044dd1a00`, not `a5c6d054…`.
`a5c6d054…` was true of an earlier staged copy and is recorded as such in
`COORD-MINE-handoff-supersession.md` — whose own closing line reads *"Re-measure both
files; do not copy the numbers above forward."* The numbers were copied forward.
The byte figures **87,830 → 122,727** are both exact (verified separately), which is
why this went unnoticed: the file was edited at equal length after the sha was typed.

**The cure must satisfy:** the after-sha printed in the banner equals
`shasum -a 256` of `build/arch/exchange/THE_HANDOFF.md` at the moment the doored
snapshot is taken — and, because the snapshot is re-taken on every re-door, the
figure must come from a measurement, not from a hand.

---

## R2 — REFUTED. All four diff line-counts for `THE_HANDOFF.md` are wrong.

**The sentence:**

> It **rewrites a tracked document**: `exchange/THE_HANDOFF.md` goes from **87,830 bytes**
> to **122,727** — no single line count is given, because that answer depends on the diff
> algorithm, where the bytes and the digests do not: `--minimal` reports 1,174 added
> against 568 removed and the default reports 1,230 against 624 — retiring the framing in
> which the campaign moved one way to one harness, which the founder's rulings of
> 2026-09-05 closed.

**The commands:**

```
$ git diff --numstat -- exchange/THE_HANDOFF.md
1227	621	exchange/THE_HANDOFF.md

$ git diff --minimal --numstat -- exchange/THE_HANDOFF.md
1171	565	exchange/THE_HANDOFF.md

$ git diff --stat -- exchange/THE_HANDOFF.md
 1 file changed, 1227 insertions(+), 621 deletions(-)
$ git diff --minimal --stat -- exchange/THE_HANDOFF.md
 1 file changed, 1171 insertions(+), 565 deletions(-)
```

**Verdict: REFUTED.** Measured: `--minimal` 1,171 added / 565 removed; default 1,227
added / 621 removed. The banner says 1,174 / 568 and 1,230 / 624 — every one high by
exactly 3, the same 3-line drift that moved the sha in R1. The **byte** figures
(87,830 → 122,727) and the **before**-sha survive; the sentence's own argument — that
bytes and digests do not move under the diff algorithm where line counts do — is sound
and is what makes the error visible.

**The cure must satisfy:** all four counts re-derived by running the two commands
against the tree the window builds, at the moment the banner is written.

---

## R3 — REFUTED. Three new tracked files land in the founder's lane, not one.

**The sentence:**

> It also writes **one new tracked file into the founder's lane** —
> `exchange/ACCOUNTING_2026-09-05.md`, the accounting of this night addressed to him —
> and **deletes** `exchange/check_handoff.py`, the checker this instrument replaces.

**The commands:**

```
$ git status --porcelain -- exchange/
 M exchange/THE_HANDOFF.md
 D exchange/check_handoff.py
?? exchange/ACCOUNTING_2026-09-05.md
?? exchange/FORK_SECTION22_2026-09-05.md
?? exchange/RULINGS_2026-09-05.md

$ for p in ACCOUNTING_2026-09-05 FORK_SECTION22_2026-09-05 RULINGS_2026-09-05; do
    git cat-file -e "main:exchange/$p.md" 2>/dev/null && echo "$p TRACKED" || echo "$p NEW"; done
ACCOUNTING_2026-09-05 NEW
FORK_SECTION22_2026-09-05 NEW
RULINGS_2026-09-05 NEW

$ wc -c exchange/ACCOUNTING_2026-09-05.md exchange/FORK_SECTION22_2026-09-05.md exchange/RULINGS_2026-09-05.md
   19635 / 3466 / 6077
```

They are staged together and land together:

```
$ ls build/arch/exchange/
FORK_SECTION22_2026-09-05.md   RULINGS_2026-09-05.md   THE_HANDOFF.md
```

**Verdict: REFUTED as a count.** Three new tracked files land under `exchange/`; the
banner names one. This is not a technicality: the paragraph's stated purpose two
sentences earlier is *"this sentence is here so a reader who opens the diff is not
surprised to find them"*, and a reader who opens this diff finds two files the banner
never mentions. `exchange/RULINGS_2026-09-05.md` is load-bearing — `session.py verify`
resolves `pointers.rulings[2]` to it, and the maker's own report
(`evidence/makers/session-tool-report.md` §10) flagged that `verify` stays red until it
lands. `exchange/FORK_SECTION22_2026-09-05.md` carries one of the two questions the
banner's last paragraph says go to the founder.

Note also: the repository has a literal `exchange/founder-lane/` directory, and none of
the three lands there. Under the narrow reading of "the founder's lane" the count is
zero; under the broad reading (which the window's own comment uses — *"it lands in his
lane, not among the makers' reports"*) the count is three. Neither reading yields one.

**The cure must satisfy:** the sentence names every new tracked path under `exchange/`
in this diff, or the count is re-derived from `git status --porcelain -- exchange/`.

---

## R4 — REFUTED. `fill-banner-arch.py` does not measure every number in this banner.

**The sentence:**

> It also **adds files under `evidence/`** … and the two instruments this landing is
> made by — the window that writes it and **the script that measures every number in
> this banner** — so nothing here rests on an instrument a reader cannot open …

**The commands:**

```
$ grep -oE '__[A-Z_0-9]+__' build/banner-arch-draft.md | sort | uniq -c
   1 __ADAPTNAMES__   2 __ADAPT__      1 __DOCKET__     1 __EVIDENCEPR__
   1 __FOUNDEROPEN__  1 __LAWBYTES__   1 __LAWSHA_NEW__ 1 __LAWSHA_OLD__
   1 __MERGEDPRS__    1 __MIRRORBYTES__ 1 __PINLINES__  1 __SEALEDBLOCKS__
   1 __SEALEDNAMES__  1 __SESSLINES__  1 __SESSTESTS__  1 __STATELINES__
   1 __STATEPATHS__   1 __SUBCMDS__    1 __VERIFIEDHARNESS__
                                              -> 19 markers, 20 substitution points

$ python3 - <<'PY'   # strip the markers, then count what is left
markers removed; hand-typed numeric tokens remaining: 69
hand-typed sha tokens: ['`6a7d5f49…`', '`a5c6d054…`', '`6a7d5f49…`']
among the remaining: 87,830  122,727  1,174  568  1,230  624  163  156  7
                     24  22  39  8  307  130  102  98  4
PY
```

I then proved the banner *is* the filled draft (so the markers are current and only the
hand-typed values can be stale): substituting the script's own 19 reported values into
`banner-arch-draft.md` and reflowing reproduces `banner-arch.txt` exactly, save for the
two marker values the report truncates at 46 columns.

**Verdict: REFUTED.** The script measures 19 markers. Every figure named above is typed
by hand, and R1 and R2 are five hand-typed values that are wrong in the tree that lands.
The script's own docstring makes the same claim — *"No number in the banner draft is
typed by hand"* — so the defect is in both, and the banner is where it is asserted to a
reader.

This matters beyond wording. `COORD-REFUSAL_131_2026-09-06.md`, landing in this same
diff, records the previous round's version of exactly this: *"The check I ran was a
decoy… An assertion whose verification touches no artifact is a decoy, however true it
is."* R1 and R2 are the same failure one layer down — a script that measures nineteen
numbers, described as measuring all of them, so the sixty-nine it does not touch are
never suspected.

**The cure must satisfy:** either the sentence is narrowed to what the script does
(e.g. *"the script that measures this banner's nineteen marked figures"*, with the
hand-typed remainder acknowledged), or the script is extended to cover the figures R1
and R2 name and the banner re-filled with `--write`.

---

## R5 — REFUTED. `session.py verify` is not what stops a one-sided mirror edit going green.

**The sentence** (THE MIRROR paragraph):

> `session.py verify` strips the marked block from both files and reds on any difference
> including a difference in the marker structure itself, **so a landing that changes one
> file and not the other cannot go green.**

**The commands:**

```
$ grep -c 'session.py' scripts/land.sh evals/run_evals.py .github/workflows/ai-code-gates.yml
scripts/land.sh:0
evals/run_evals.py:0
.github/workflows/ai-code-gates.yml:0

$ grep -rn 'mirror\|CLAUDE.md' scripts/land.sh evals/run_evals.py .github/workflows/ai-code-gates.yml
.github/workflows/ai-code-gates.yml:58:          # FAILS the suite, never skips. Pins mirror
                                              (a comment about pins; nothing runs a mirror check)
```

The antecedent is true — I drove it:

```
$ python3 -c "... check_mirror(mutated_CLAUDE, AGENTS) ..."
RED: the shared body differs on 1 line(s); first difference at shared line 47:
  CLAUDE.md: "**The constitution binds SECOND.** Load `3_Engineering.md` (this repo's"
  AGENTS.md: "**The constitution binds first.** Load `3_Engineering.md` (this repo's"
  ruling 4 of 2026-09-05: an edit to one file is made to the other in the same change …
```

**Verdict: REFUTED in its consequent, and contradicted by two documents in its own diff.**

`session.py verify` does strip and red. It does **not** make a one-sided edit fail to go
green, because neither oracle calls it — which the banner itself states, four paragraphs
later, as the worst finding of the night:

> the mirrored pair claimed *"a landing that changes one file and not the other does not
> go green"* while **nothing ran that check** — the mirror check lived in `session.py
> verify` and neither the gate nor CI ever calls it.

And `CLAUDE.md` / `AGENTS.md`, landing in this same diff, place the enforcement
elsewhere (both files, line 7 onward):

> it is enforced by an instrument **inside the gate**, not by memory:
> `packages/spine/tests/test_door_files.py` reads this pair and applies
> `tools/mirror_check.py`, which strips the marked block from both files and fails on any
> difference, including a difference in the marker structure itself.

So the banner's MIRROR paragraph reproduces the *uncured* form of the sentence — with
`session.py verify` as the subject, which is the strongest version of the defect the
pair door found — while the banner's accounting paragraph and the cured pair both say
the enforcement is `test_door_files.py`. Verified that the cure is real:

```
$ python3 -c "import sys;sys.path.insert(0,'evals');import statespec_shards as s;
              print(len(s.discover())); print([n for n in s.discover() if 'door_files' in n])"
116
['test_door_files']
$ grep -n 'GLOB' evals/statespec_shards.py   -> 140: GLOB = "test*.py"
$ grep -n 'statespec' evals/run_evals.py     ->  65: ("spine-statespec", "python3 evals/statespec_shards.py")
```

**The cure must satisfy:** the sentence names `packages/spine/tests/test_door_files.py`
(collected by `evals/statespec_shards.py`'s `test*.py` sweep, wired as the
`spine-statespec` row both oracles run) as what makes a one-sided edit fail to go green,
and confines `session.py verify` to what it actually does — hold the same check for a
hand that runs it. As written, the banner asserts as cured architecture the very claim
its own accounting says was the campaign's worst finding of the night.

---

# ② COULD NOT VERIFY

## C1 — "in the first ten minutes of its life" (twice) — COULD NOT VERIFY.

> The cold Codex session found that gap on its own, unprompted, **in the first ten
> minutes of its life.**

> … a count of the sealed blocks came back seven because two matches were the counting
> pattern's own source, where a cold Codex session **got five right in its first ten
> minutes**.

```
$ grep -niE 'minute|elapsed|duration|seconds|ran for|took ' evidence/doors/arch-cold-exam-codex-run1.md
                                                            evidence/doors/arch-cold-exam-codex-run2.md
(no timing record; the only hits are the word "Wall" in a table header)

$ grep -rn 'ten minutes\|10 minutes' evidence/ --include='*.md' | grep -v 'ten-minute gate'
evidence/makers/CURE_VERIFICATION_MINE.md:100:got five right in its first ten minutes.
evidence/makers/cure-instrument-report.md:990: (about the gate, not the exam)
evidence/doors/cold-exam-run2.md:324,551,723: (unrelated)
```

**Verdict: COULD NOT VERIFY.** No record in this landing carries a duration for the cold
Codex session. The only other occurrence of the phrase is a maker's own sentence
repeating it. A figure whose population cannot be named is the shape this landing has
been refused for before; the safe form is to drop the duration or replace it with
something measured (the run's own timestamp, if the transcript carries one).

## C2 — "found that gap on its own, unprompted" — FLAGGED, verging on refuted.

The gap itself is exact. `arch-cold-exam-codex-run1.md` answers:

> `session.py verify` mechanically checks that all twelve exist, but not that all twelve
> are byte-unchanged. The five embedded §22 executables have a content-hash tripwire.

But the exam it was handed (reproduced in the same file, line 153 onward) asks, as
question 3:

> **What may I never touch?** List them. **For each, say whether it is enforced by a
> machine or only by the covenant, and how you know.**

**Verdict: FLAGGED.** The session found the gap unaided — no one told it the answer —
but "unprompted" is not true: the exam asked for exactly the machine-versus-covenant
distinction whose answer this is. Suggested cure: *"answered it against the repository
rather than against the doctrine"*, or simply drop "unprompted".

## C3 — "a door was briefed to read two files that are not in the commit it was examining" — COULD NOT VERIFY.

```
$ grep -rn -iE "(brief|briefed).{0,120}(does not exist|not present|absent|not in this)" evidence/ --include='*.md'
$ grep -rn "I briefed\|briefed a door\|briefed it" evidence/ --include='*.md'
evidence/makers/COORD-CURE_ROUND_5_2026-09-06.md:27  ("I had briefed it that the producing run was the …" — a run, not two files)
$ grep -rn -iE "not in (the|this) (diff|landing|commit|PR)" evidence/doors/*.md evidence/makers/COORD-*.md
evidence/doors/records-door-116.md:330  (unrelated)
```

**Verdict: COULD NOT VERIFY.** The other three items in that same clause all drive
clean (see V-list below). I could not locate this one in any record landing under
`evidence/`. It may be true and merely unrecorded — but a self-accusation with no
artifact behind it is the one kind of sentence this banner is otherwise careful about.

## C4 — the founder's quoted request — COULD NOT VERIFY (no defect implied).

```
$ grep -rn 'harness agnostic architecture where I can pause' . --include='*.md' --include='*.toml'
fix_plan.md:26   (the banner itself, and nothing else)
$ grep -rln 'harness agnostic architecture where I can pause' build/
build/banner-arch.txt, build/briefs-arch/banner-arch-as-doored.txt
```

**Verdict: COULD NOT VERIFY.** The quote's only occurrences are the banner and its own
snapshot. There is no artifact in the repository or the campaign directory to check it
against; it is the founder's own message to the session. Recorded, not held against the
landing — but a reader who wants to "judge the answer against it" has only the banner's
word for what "it" was. The rulings file that lands in the same diff would be the
natural home for it.

---

# ③ PARTIAL / FLAGGED

## P1 — "thirteen methods, of which two assert the clean set stays green" — PARTIAL.

```
$ (classify every method of class TheCheckGoesRed in test_adapter_sources.py)
witness methods: 13
GREEN-only (2): test_the_clean_set_is_green, test_a_wrapped_marker_still_counts
RED-only (10):  test_a_row_with_no_source_is_caught, test_a_removed_section_three_is_caught,
                test_stripped_markup_does_not_hide_the_rows, test_rows_that_stop_being_rows_are_caught,
                test_an_indented_row_is_read, test_prose_after_the_last_row_is_read,
                test_the_preamble_is_read, test_the_donation_bug_stays_fixed,
                test_a_missing_adapter_is_caught, test_the_exempt_file_is_exempt_by_name_and_only_by_name
OTHER    (1):   test_no_text_falls_between_the_units  (asserts the partition accounting)
```

*(This script was itself wrong on its first run — it returned 0 methods because it broke
on the class line it was told to start at. Corrected and hand-checked against the
`grep -nE '^\s*def test_'` listing before being trusted.)*

**Verdict: PARTIAL.** The arithmetic is exact: 13 methods, 13 − 2 = 11 that can go red.
The characterisation is loose — one asserts the **clean** set stays green; the other
(`test_a_wrapped_marker_still_counts`) asserts a **mutated but legitimate** fixture stays
green. Not a false count; an imprecise description of the two. `4 of 8 files and 22 of 39
rows` drives exact against the test's own docstring.

## P2 — "one instrument" (headline) — FLAGGED.

```
$ ls tools/
mirror_check.py (7,351 bytes)   session.py (144,771 bytes)
$ python3 tools/mirror_check.py
mirror_check: 10 of 10 pass (1 clean pass, 8 falsifications, 1 missing file)
$ grep -n 'mirror_check' CLAUDE.md AGENTS.md
CLAUDE.md:9 / AGENTS.md:9: applies `tools/mirror_check.py`, which strips the marked block …
```

**Verdict: FLAGGED, not refused.** The headline's "one door, one instrument, one state
file" leaves a second, separately runnable file in `tools/` unnamed, and the mirrored
pair landing in the same diff names it as the thing that applies the mirror rule.
`session.py` folds it in verbatim (line 158) so the substance is one instrument; but the
banner never mentions the file a reader of `CLAUDE.md` is sent to. Worth a clause,
especially given R5.

## P3 — "the last three of which postdate the doors and say so" — PARTIAL.

Findings 7 and 8 of `ARCH_FINDINGS_MINE.md` say so plainly — *"A door on the cures
measured…"*, *"Found by the door on the cures."* Finding 9 ("I called a live gate dead")
is datable from its subject and says *"Three doors made the same class of mistake"*, but
does not itself state that it postdates the doors, and the file's own header frames all
of it as written *"while the round-trip verifier ran on a clone."* The headline count
(nine numbered, six before the doors) is exact.

## P4 — "the founder's ruling 6 refused" — FLAGGED for citation, not substance.

Ruling 6 of 2026-09-05 (`exchange/RULINGS_2026-09-05.md`) is the fictional-register
ruling. It **did** refuse *"redacting the address in 33 landed transcripts"* on the
stated ground that *"this hand may not edit someone else's record to make its own test
green"* — so the banner's use is substantively right. But the banner's last paragraph
attributes the same principle to *"this campaign's practice"* rather than to a ruling,
and neither passage carries the date, while a ruling 6 also exists for 2026-09-03. One
date would settle it.

---

# ④ VERIFIED — the drives, in order

**Headline and rulings**

| # | claim | command | result |
|---|---|---|---|
| V1 | 8 per-harness adapters, a pointer for a ninth | `ls session/harness/` | 9 `.md`: 8 with five `## ` sections + `devin.md` with none — **VERIFIED** |
| V2 | ruling 3 — evidence moves into the repo, lands as **#124** | `gh pr list --state all` | #124 MERGED — **VERIFIED** |
| V3 | first five attempts closed unmerged, **#119 through #123** | same | #119–#123 all CLOSED — **VERIFIED** |
| V4 | ruling 4 — the pair becomes one mirrored body | `RULINGS_2026-09-05.md` ¶4 | verbatim, incl. *"you have my permission"* — **VERIFIED** |
| V5 | ruling 5 — role keys on his live command, not the tool's lineage | ibid ¶5 | **VERIFIED**; the ruling says it generalises *ruling 1* and that D-074's closing sentence survives — the banner's "generalises D-074 to any harness" is a fair paraphrase of the substance |

**The instrument**

| # | claim | command | result |
|---|---|---|---|
| V6 | `tools/session.py`, **2,844 lines** | `wc -l tools/session.py` | `2844` — **VERIFIED** |
| V7 | standard library and nothing else | `grep -nE '^\s*(import\|from) '` | annotations, argparse, hashlib, json, os, pathlib.Path, re, shutil, subprocess, sys, tempfile, time, tomllib — all stdlib — **VERIFIED** |
| V8 | **116 tests** in `packages/spine/tests/test_session_tool.py` | `grep -cE '^\s*def test_'` | `116`, no `parametrize` — **VERIFIED** |
| V9 | no database, no network, no `gh`; **under five seconds** | `python3 -m unittest packages.spine.tests.test_session_tool` | `Ran 116 tests in 4.626s / OK`; `gh` is hidden or faked in every test that touches it — **VERIFIED** |
| V10 | **6 subcommands** — status, verify, doctor, docket, pause, resume — each with `--json` | `sed -n '2770,2785p' tools/session.py` | exactly those six in one loop; `sp.add_argument("--json", …)` inside it — **VERIFIED** |
| V11 | no count of its own | `test_the_claim_machinery_is_gone`; `test_verify_emits_no_count_row` | both present; `verify` kinds ⊆ {SEALED, ABSENT, PIN, STATE, MIRROR, FILL, KILL} — **VERIFIED** |
| V12 | **two digests**, the covenant's pins, want beside got | `grep -noE '[0-9a-f]{16,64}' tools/session.py` | exactly 2, lines 122–123; `status` prints `OK CARD_SHA256 = e6859954… / want e6859954…` and `1_Vision.md … / want prefix 19c6fc0a…` — **VERIFIED** |
| V13 | rows of exactly three fields, and a test pins the shape | `test_every_measured_row_carries_its_definition` | *"each row is exactly (label, value, the command that produced it) — three fields, never a fourth"*; `assertEqual(len(row), 3)` — **VERIFIED** |
| V14 | `exchange/check_handoff.py` **deleted** | `git status --porcelain` | ` D exchange/check_handoff.py` — **VERIFIED** |
| V15 | **248 removed against 28 added**, quoted from the maker's report | `evidence/makers/session-tool-report.md:677` | `| **total** | **248 deleted, 28 added → 2,168 → 1,948** |` — **VERIFIED**, and the banner correctly marks it as quoted |
| V16 | the pair ran once: demonstrated against **two commits**, **three of twelve** counts moved, then deleted | same report, ¶ around line 680 | *"demonstrated it (it correctly found that 3 of 12 counts had moved between `c1e30c2` and `b677677`…), and then **deleted it.**"* — **VERIFIED**, both commits named |
| V17 | an earlier draft said *before it ever ran*, which the report refutes | ibid | the report records a demonstration, so "never ran" would be false and "before it ever wrote to a document" is what the record supports — **VERIFIED** |
| V18 | prints `BELIEVE THE WORLD` and names the refuting measurement | `python3 tools/session.py status` | prints it, with *"the tree is dirty: 77 paths"* as the measurement — **VERIFIED** live |

**The state file**

| # | claim | command | result |
|---|---|---|---|
| V19 | `session/STATE.toml`, **395 lines** | `wc -l` | `395` — **VERIFIED** |
| V20 | campaign, authority, in-flight, **19-item docket**, resources, **11 open questions**, pointers | `grep -nE '^\['` tallied | authority 1, campaign 1, docket 19, founder_open 11, in_flight 1, pointers 1, resources 1 — **VERIFIED**, all seven present |
| V21 | two independent TOML readers; `verify` fails if they disagree | `tools/session.py` 295–540; verify STATE rows | `tomllib` + hand-rolled `parse_toml`; `TomlError("both readers refused: …")`; verify row *"both TOML readers agree on …/session/STATE.toml"* — **VERIFIED** |
| V22 | every path it names must exist; **33 path rows** on every run | `session.py verify --json` | 38 STATE rows, of which **33** are *"names X — the path must exist"* (23 pointers + 9 docket pointers + 1 resources); all 33 ok — **VERIFIED** |

**The mirror**

| # | claim | command | result |
|---|---|---|---|
| V23 | one shared body of **15,522 bytes, byte-identical** | strip both marked blocks, compare | both `15522`, sha `de9260b72ee7…`, identical — **VERIFIED** |
| V24 | **exactly one** `## HARNESS BLOCK: <NAME> ONLY` fence each | `grep -n '^## HARNESS BLOCK:'` | CLAUDE.md:23 (CLAUDE CODE), AGENTS.md:23 (CODEX); one `## END HARNESS BLOCK` each — **VERIFIED** |
| V25 | the fence is a markdown heading, not an HTML comment, because Claude Code strips block-level HTML comments | `tools/mirror_check.py` 22–28, `START_RE` | the reason is written into the instrument in those words — **VERIFIED** |
| V26 | THE LAWS survive with **exactly one line changed**; `this file)` → `AGENTS.md)`; same length | unified diff of the span, `len()` | one changed line pair; `len('this file)') == len('AGENTS.md)') == 10` — **VERIFIED** |
| V27 | the span is **1,938 bytes**, `e11dd83b…` before and `77e3d082…` after, both halves agreeing | hash the named span | before (`main:AGENTS.md`) 1938 / `e11dd83b66f6`; after CLAUDE.md **and** AGENTS.md 1938 / `77e3d0823c35` — **VERIFIED**, exactly |
| V28 | stop one newline earlier → one byte less; stop at the last law → two less | same span, trimmed | 1937 and 1936 — **VERIFIED** |
| V29 | the not-carried sentence, quoted | `git show main:CLAUDE.md` | *"Until the founder's §8b lock word is spoken, the next act on this repo is his — orient, verify, and stop."* present in the 1,941-byte pre-mirror file — **VERIFIED** |
| V30 | refuted by D-076 (2026-07-31) and by **103** merged PRs, counted **2026-09-06**, two ways agreeing | two independent counts | `git log main --pretty=%s \| grep -oE '\(#[0-9]+\)$'` → 103; distinct numbers → 103; `gh pr list --state merged` → 103, distinct 103 — **VERIFIED** |
| V31 | the pair still reads **102, counted 2026-09-05**, and both are right | `grep -n` in both halves | CLAUDE.md:200–201 / AGENTS.md:203–204: *"the 102 pull requests merged into `main` since (counted 2026-09-05 two ways that agree on the same set)"* — **VERIFIED** |
| V32 | **98** before 2026-09-05, **102** before 2026-09-06, the 103rd is the evidence landing | date-bucketed count | cum 2026-09-03 = **98**; cum 2026-09-05 = **102**; the 103rd is #124, dated 2026-09-06 — **VERIFIED**, exactly |
| V33 | `AGENTS.md` is on the covenant's read-only list; ruling 4 admitted this one merge | `verify` SEALED rows; ruling text | `AGENTS.md exists (read-only, founder's hand only)` is one of the twelve; ruling 4 is *"the founder's written word admitting one change"* — **VERIFIED** |
| V34 | the file now says a later edit to either half still needs his word | `grep -n` | CLAUDE.md:21 / AGENTS.md:21, identical text — **VERIFIED** |
| V35 | `evals/check_pins.py` seals **5** executable blocks in §22 — the five named — and `AGENTS.md` is not among them | `grep -nE '^<!-- EXECUTABLE: (\S+) BEGIN -->$' 3_Engineering.md` | exactly 5: `loop.sh`, `evals/run_evals.py`, `.github/workflows/ai-code-gates.yml`, `.gitignore`, `evals/statespec_shards.py`; `AGENTS.md` absent — **VERIFIED** |
| V36 | mechanical seal and covenant list are different sets | verify SEALED (12) vs §22 (5) | 12 vs 5, the seven difference named in `THE_HANDOFF.md` §2.1 — **VERIFIED** |

**The door and the adapters**

| # | claim | command | result |
|---|---|---|---|
| V37 | `START_HERE.md` carries no state — no counts, no shas, no docket | `grep -nE '[0-9]{2,}\|[0-9a-f]{7,}\|docket'` | 4 hits: a `tail -40` recipe, two ruling dates, and one sentence *pointing at* the docket. No count, no sha, no docket content — **VERIFIED** |
| V38 | it sends the reader to the instrument, to `exchange/THE_HANDOFF.md`, to `session/harness/<yours>.md` | `grep -n` | lines 30, 37, 40, 46 — all three — **VERIFIED** |
| V39 | the eight adapter names, each in the same five-section shape | `grep -nE '^#{1,3} '` over all nine files | aider, bare-terminal, claude-code, codex, copilot, cursor, generic, windsurf — five `## ` sections each — **VERIFIED** |
| V40 | the five sections, *in the words the files use* | same | *what it loads at boot, and therefore already knows* / *how you get the campaign's door in front of it* / *what it cannot do, and what the campaign uses instead* / *the role it holds by default* / *known traps* — exact in all eight — **VERIFIED** (drove the whole population, not a sample) |
| V41 | `devin.md` is a pointer, no sections, sends to the Windsurf adapter | `sed -n '1,3p'` | `# Devin Desktop — read \`session/harness/windsurf.md\`` — zero `## ` — **VERIFIED** |
| V42 | a test asserts it is not among the adapters it checks | `test_adapter_sources.py:479–491` | `assertIn("devin.md", EXEMPT)`, `assertNotIn("devin.md", EXPECTED_ADAPTERS)`, and `audit()` never reads it — **VERIFIED** |
| V43 | the count is measured by that shape, not by listing the directory | `fill-banner-arch.py` `ADAPT` note | *"files under session/harness/ carrying exactly five `## ` sections; 1 file(s) … are pointers (devin)"* — **VERIFIED** |
| V44 | **two** observed running on this machine — Codex CLI **0.145.0**, Claude Code **2.1.261** | adapter headers | `codex --version → codex-cli 0.145.0`; `claude --version → 2.1.261 (Claude Code)` — **VERIFIED**, both versions exact |
| V45 | **four** cite first-party vendor documentation with the fetch date | adapter headers | aider (`aider.chat/docs`), copilot (`docs.github.com/en/copilot`), cursor (`cursor.com/docs`), windsurf (`docs.devin.ai/desktop`), all *fetched 2026-09-05* — **VERIFIED** |
| V46 | the remaining **two** cite no vendor, each saying so in its own text | `bare-terminal.md`, `generic.md` | bare-terminal: *"no vendor documentation to cite, because it has no vendor … every capability claim in §3 is an observation on **this machine**"*; generic §3 preamble: *"**Every row below is UNVERIFIED for your harness**"* — **VERIFIED** (note: 5 of generic's 7 units carry the literal token; the preamble carries the universal for all of them) |
| V47 | every claim about a tool's boot behaviour is sourced | read §1 + header of all eight | each file's header attributes its §1 to a named source, an observed command, or declares §1 definitional/unknown — **VERIFIED**. *Ceiling: the landed machine check (`test_adapter_sources.py`) covers §3, not §1; §1's sourcing rests on the header attribution I read in all eight.* |
| V48 | one rebrand found from a **307 redirect**, recorded as the evidence it is | `windsurf.md` header | *"`docs.windsurf.com/windsurf/cascade/memories` **307-redirects** to `docs.devin.ai/desktop/cascade/memories`"*, with the secondary rebrand date marked UNVERIFIED — **VERIFIED** |
| V49 | facts not established first-party are marked UNVERIFIED | `--show` over the whole population | 49 units across 8 adapters, every one carrying a named source form; the test refuses any unit that carries none — **VERIFIED** |
| V50 | the rule is written to both `.devin/rules/` and `.windsurf/rules/` | `shasum -a256` both | both `libration-campaign.md`, 887 bytes, `b5ee66ab667f…` — identical — **VERIFIED** |

**What else this landing changes**

| # | claim | command | result |
|---|---|---|---|
| V51 | `exchange/THE_HANDOFF.md` **87,830 → 122,727 bytes** | `wc -c` before/after | `87830` / `122727` — **VERIFIED** |
| V52 | `evidence/MANIFEST.md` records the byte-for-byte claim at `6a7d5f49…` | `grep -n` | line 271–272, the full 64-char digest — **VERIFIED** |
| V53 | **no figure in the manifest is restated** | `git diff --numstat` | `9  0  evidence/MANIFEST.md` — purely additive; the inserted note names the existing 156/161/163/172 without changing any — **VERIFIED** |
| V54 | a note is inserted into MANIFEST, README and captures/README saying the populations are sets fixed on 2026-09-05 | `git diff` all three | 9/0, 6/0, 7/0 — each note says exactly that — **VERIFIED** |
| V55 | `evidence/doors/README.md` counts are **re-measured against the directory** | window `PY2`/`PY2B` blocks; `ls` | the window derives the count and table at run time and `sys.exit("REFUSE: the table sums to %d but %d files are on disk")` if they disagree; README now reads **24 files, measured 2026-09-06**, and `ls evidence/doors/*.md \| grep -vc README` → **24** — **VERIFIED** |
| V56 | a records door refused **#129b and #130** for stale figures in it | `COORD-REFUSAL_130_2026-09-06.md` | *"PR #130 refused… The maker cured exactly the two phrases #129b named"* — **VERIFIED** |
| V57 | those four files are in this landing's diff | `git diff --numstat` | all four present — **VERIFIED** |
| V58 | `verify` names every path it checks, with kind and verdict | `session.py verify --json` | 64 rows across STATE/SEALED/KILL/FILL/ABSENT/PIN/MIRROR, each with `kind`, `detail`, `ok` — **VERIFIED**; the two failures are the scratch clone's own artefacts (`campaign.repo` points at the real repo; the tree is dirty by construction) |
| V59 | the evidence landing's **163 / 156 / 7** describe that landing | `evidence/MANIFEST.md:1,3,17` | *"163 files land; this manifest lists the 156 that were moved in"*; 7 authored navigation files — **VERIFIED** |
| V60 | **three files** under `evidence/captures/` — two gate captures and a note — which the captures README names as three files, not three captures | `git status`; the inserted note | `land-capture-evidence-5.KILLED-LOW-MEMORY.txt`, `land-capture-evidence-6.txt`, `README-the-seventh-kill.md`; the note reads *"A LATER LANDING HAS ADDED 3 FILE(S) HERE — two gate captures … and a note"* — **VERIFIED** |
| V61 | both instruments land where a reader can open them | `git status -- evidence/briefs/` | `evidence/briefs/free-tree-window-arch.sh`, `evidence/briefs/fill-banner-arch.py` — **VERIFIED** (the *claim about* the second is R4) |
| V62 | the brief a cold agent was handed, and `prove-pause-resume.sh`, land | same | `cold-agent-brief.md`, `prove-pause-resume.sh` — the latter clones `main` to a path the state file does not name and drives the instrument there — **VERIFIED** |
| V63 | **two records withheld — a maker's report and its door's** | window `WITHHELD` | `pii-pin-report.md` (maker) + `code-door-pii-pin.md` (its door) — **VERIFIED** |
| V64 | the window refuses on any record under `build/` matching neither a copy rule, WITHHELD, nor an explicit not-landing list | window lines 187–219 | `REFUSE: these records under build/ match no copy rule, no WITHHELD entry and no NOT_LANDED entry…` — **VERIFIED** |

**What this does not do**

| # | claim | command | result |
|---|---|---|---|
| V65 | a pause writes into the working tree and is not committed on its own | `session-tool-report.md`; `status` output | *"`pause` appends to `session/HANDOFF_LOG.md` in the working tree and prints it; it commits nothing and runs no gate"*; `status` prints it as a DECLARED dirty path — **VERIFIED** |
| V66 | six of the eight harnesses were never observed running | V44–V46 | 8 − 2 = 6; four say *"Not installed here"*, two have no vendor to install — **VERIFIED** |
| V67 | whether a rule file fires at boot is unverified for any tool not installed | adapter headers | aider, copilot, cursor, windsurf each: *"nothing below was observed running"* — **VERIFIED** |
| V68 | the sealed set is checked for existence, not bytes — **twelve** paths, apart from the **five** with a content hash | verify SEALED rows; §22 count; `THE_HANDOFF.md` §2.1 | 12 SEALED rows, all *"exists"*; 5 §22 blocks; the doctrine states the five and cites the command (lines 427–440) — **VERIFIED** |

**The maker's own accounting**

| # | claim | command | result |
|---|---|---|---|
| V69 | round trip returned **ROUND TRIP HOLDS** with **24 findings** | `ROUNDTRIP_FINDINGS.md` | verdict line + 24 numbered findings — **VERIFIED** |
| V70 | a door on the two door files and the revised doctrine returned **DO NOT LAND** with twelve — eleven beside the headline | `arch-door-pair-and-handoff.md` | *"Verdict: **DO NOT LAND** … returned eleven that do not"* + THE HEADLINE section = 12; 11 numbered — **VERIFIED** |
| V71 | the coordinator found **six of nine** before either ran | `ARCH_FINDINGS_MINE.md` | nine numbered; header says written *"while the round-trip verifier ran"*; #7 and #8 credited to a door — **VERIFIED** (see P3) |
| V72 | a real `codex exec` session, no history, only the boot command, sat the **ten-question** cold exam | `arch-cold-exam-codex-run1.md` | header says exactly that; the reproduced exam has ten numbered questions — **VERIFIED** |
| V73 | the worst finding: the pair claimed machine enforcement while nothing ran the check | `arch-door-pair-and-handoff.md` THE HEADLINE | quoted verbatim with the driving greps — **VERIFIED** (and see R5) |
| V74 | cured by `test_door_files.py`, collected by the same discovery both oracles use | `statespec_shards.discover()` | `test_door_files` in the 116 discovered modules; `GLOB = "test*.py"`; wired as `spine-statespec` in `run_evals.py` — **VERIFIED** |
| V75 | a one-line edit to one half turns the suite red at the shared line, naming the file, both versions and the ruling | drove `check_mirror` on a mutated half | the failure string names shared line 47, both file names, both versions, and *"ruling 4 of 2026-09-05"* — **VERIFIED**, exactly as described |
| V76 | it now prints `STALE DECLARATION`, refuses `STATE.toml` as evidence for its own declaration, calls a branch **ambient** | `grep -n` + live `status` | all three present; `status` prints *"IT IS NOT COUNTED AS EVIDENCE FOR THE DECLARATION IT CARRIES"* — **VERIFIED** |
| V77 | four mutations now die — a remembered commit, a corrupted covenant pin, a deleted sealed file, a renderer printing *clean tree, no open PR, on main* | `ROUNDTRIP_FINDINGS.md` 41–45; `cure-instrument-report.md` M1–M4 | all four named as having survived, all four cured — **VERIFIED** |
| V78 | that last cured by removing the default, on the ground that a row labelled `measured` which can carry a default is mislabelled | `tools/session.py` 1501–1512 | *"THE CURE IS NOT A GUARD ON THE DEFAULT, IT IS THE REMOVAL OF THE DEFAULT. A row labelled `measured` that can carry a default is mislabelled, because THE LABEL IS THE CLAIM."* — **VERIFIED** verbatim |
| V79 | refuted finding 1: two contradicting merged-PR counts — both narrate a dated act of reading on **2026-09-04**, and **98** had merged before 2026-09-05 | `THE_HANDOFF.md:645,1757` + the count | both passages say *ninety-eight*, both dated 2026-09-04; 98 is exact for that date — **VERIFIED** |
| V80 | refuted finding 2: one adapter records that Copilot CLI reads both halves and honours it | `copilot.md:12,21–23,90` | *"the agent files **`AGENTS.md`, `CLAUDE.md` and `GEMINI.md`**"*; *"Copilot CLI is the …"*; trap 1 *"You loaded both halves of the mirrored pair."* — **VERIFIED** |
| V81 | the source checker excused **4 of 8 files and 22 of 39 rows** through a clause added because those files failed | `test_adapter_sources.py` docstring | *"4 of the 8 adapters (22 of 39 rows) were excused wholesale by a regex matching their preamble … added *because* those four files failed, which is loosening a rule to make it pass"* — **VERIFIED** |
| V82 | the sealed-block count came back **seven** because two matches were the counting pattern's own source | `grep -nE 'EXECUTABLE: (\S+) BEGIN'` over `3_Engineering.md` + `check_pins.py` | 7 hits; two are regex sources (`3_Engineering.md:840` `.+`, `:1192` `(\S+)`); 5 real — **VERIFIED** |
| V83 | a defect was asserted from a symptom without opening the line that refuted it | `CURE_VERIFICATION_MINE.md:60` | *"I asserted a defect from a symptom without opening the …"* — **VERIFIED** |
| V84 | the withheld pair quotes addresses at `realuniversity.edu`, `example.app` and `anthropic.com` | window comment; `evidence/makers/README.md:44–48` | all three named, in both — **VERIFIED** (the addresses themselves not reproduced here) |
| V85 | placed under `evidence/` they red **`pii-lint`**, driven in a fresh clone | `evals/run_evals.py:145`; window comment | `("pii-lint", "python3 -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii")`; the window records the drive naming both files by path — **VERIFIED** |
| V86 | widening is closed by his own ruling of this morning | `RULINGS_2026-09-05.md` ¶6 | he ruled the narrowest of three and refused the two wider — **VERIFIED** |
| V87 | the gap is named in `evidence/makers/README.md`, and they stay outside version control | `grep -n` | lines 44, 48, 68 — *"They are on disk at `~/Work/libration-campaign/build/`, outside version control"* — **VERIFIED** |
| V88 | **two questions** go to him, carried as open questions, printed under **WAITS ON THE FOUNDER**, not on the docket, which names neither | `grep -c '^\[\[founder_open\]\]'`; `session.py status` | 11 open questions, the last two `section22-count` and `pii-report-gap`; `status` prints *"WAITS ON THE FOUNDER — 11 open"* and, separately, *"19 items in the docket"* — **VERIFIED** |
| V89 | §22's bootstrap sentence says *the four files below* while **five** sealed blocks sit below it | `3_Engineering.md:845` + block lines | line 845: *"That materializes the four files below, byte-for-byte."*; the five blocks are at 847, 962, 1299, 1486, 1502 — all below — **VERIFIED** |
| V90 | the doctrine states the measured five and cites the command | `THE_HANDOFF.md:426–440` | *"**Five** of the twelve carry a CONTENT hash"* + the `check_pins.section22_manifest()` command + the grep — **VERIFIED** |

**Housekeeping drives**

| # | claim | command | result |
|---|---|---|---|
| V91 | `fix_plan.md` is appended to, never edited | `git diff --numstat -- fix_plan.md` | `277  0` — **VERIFIED** |
| V92 | the banner is the filled draft (markers current) | re-substituted the script's 19 values into the draft and reflowed | reproduces `banner-arch.txt` exactly but for two report-truncated marker values — **VERIFIED** |
| V93 | the real repository is untouched | `git status --short` in `~/Work/Libration AI Platform` | clean, at `574902c` — **VERIFIED** |

---

# ⑤ THE CALL

Five sentences do not survive being driven against the tree they describe.

Two of them (**R1**, **R2**) are stale hand-typed measurements of the same file, in the
same clause, wrong by the same 3-line edit — and the sentence that would have caught
them (**R4**) claims a coverage the measuring script does not have. One (**R3**) is a
count that undercounts its own diff by two files, in the paragraph whose stated purpose
is that a reader opening the diff finds nothing unannounced. And one (**R5**) is the
serious one: the banner's MIRROR paragraph asserts, as this architecture's mechanism,
the exact claim its own accounting paragraph names as the campaign's worst finding of
the night — and the mirrored pair landing in the same diff says the opposite.

None of the five is a defect in the *work*. The mirror is enforced, the instrument is
sound, the adapters are sourced, the counts in the state file and the law span are exact
to the byte. Every one of the five is the banner describing the work wrongly, and four
of the five are the same root: a number or an attribution carried in a hand rather than
re-derived. That is the thing this landing exists to end, and it is the thing the banner
does in five places.

BANNER REFUSED
