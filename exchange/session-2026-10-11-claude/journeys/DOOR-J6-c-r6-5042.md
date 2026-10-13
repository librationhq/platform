*Saved verbatim by the orchestrating hand from door 5042's round-6 SubagentHandback message (DOOR-J6-c round 6 under §4.8b, the ruling-147 design door over J6's round 6, `a07e56a0b..76468cbbe`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:04 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5042, round 6 under §4.8b: the cure of my round-5 refusal (`claude/j6-recut-4956`, `a07e56a0b..76468cbbe`)

Worker 5042. Report-only. I built none of this. I wrote nothing in W or H, made no commit, push or git fetch, ran no `gh`, and touched no container except my own.

**Verdict: SAFE.** My round-5 B1 is cured. The new last sentence, "Once a page has shown a better door, no further attempt is recorded here.", is true on all three rendered shapes, which I drove myself. Every module the brief names is green. There is no new blocking finding.

## Opening, measured

- **Clock** (`date`): started Tue Oct 13 17:29:42 IST 2026, closed 18:03:09 IST.
- **W at the start:**
  - HEAD `76468cbbe2e185a98998e4fb5e5ae5aeea48f511`.
  - `GIT_OPTIONAL_LOCKS=0 git status --porcelain --ignored` printed only `!! web/node_modules/`.
  - 0 containers named 5042. Load 6.73 / 6.80 / 7.08 on 10 CPUs.
- **W at the close:**
  - The same HEAD, and the same single porcelain line.
  - 0 containers named 5042 (pipestatus `0 1`). Load 4.98.
- **The delta:**
  - `git log a07e56a0b..76468cbbe` lists 4 commits.
  - The numstat equals the brief: CHECKER_CHANGES 44/0, `test_overlay_release.py` 98/3, `release.py` 9/3, `Holds.test.tsx` 7/1.
  - The only product file is `release.py`. Its only non-comment change is the last sentence of the refusal.
- **The export:**
  - `git archive 76468cbbe -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`, extracted under `<scratch>/5042/r6/`. A count of walled names in the tar gave `0`.
  - The export, the indexed copy and the tar are all deleted (`rm` exit 0 each).
  - Left in `<scratch>/5042/r6/`: `scripts/` and `logs/`.
- **What I read:**
  - The maker's round-6 report, whole.
  - The three saved round-5 door reports, checked for the note's quotations.
  - The round-6 diffs.
  - W-J6-5 and W-J6-6 at the tip.
- **Walls:** no walled path was opened. I read no PNG this round.

**Disclosed:**
1. **Python flags.** `python3 -I` cannot import `psycopg`, which lives in the user site. My first probe attempt failed at import, before any database. Every database run then used `python3 -E -P -B`, which is `-I` without `-s`, through a runner that puts the export on `sys.path`.
2. **My probe file and archmap.** My probe sat inside the export's `packages/spine/tests/` for its run. It made my first `archmap --check` exit 1 (`163 files` committed, `164` generated). I moved it out to `scripts/` and re-ran: byte-equal.
3. **Two waiting processes.** I stopped two `tail -f` processes of my own by PID (12305, 82912). I used no `pkill`.
4. **A leaked container.** `test_stale_clock` leaked `spine-intake-test-pg-5042`. I removed it by name.
5. **`npm ci`** read 167 packages from the registry; the brief named it.

## 1. My round-5 B1: cured

**The sentence.** R6-1 replaces the refusal's fifth sentence: "Once a page has shown a better door, no further attempt is recorded here." (`release.py:251-252`)

**My own drive of the three rendered shapes.** I used a probe (`scripts/probe_5042_r6.py`) that subclasses the witness class and runs only its own method, on one isolated fictional campus. Result: `Ran 1 test in 26.473s` / `OK`. For each shape it records the refusal and the record by staging order.

| Shape | How I built it | Refusal | Overlay | The record (`redirect.*`, by staging order) | Last sentence |
|---|---|---|---|---|---|
| a normal render | the page confirms while the card is `engaged` | 409 | `contact_attempted` | `deflection_sealed@member_web`, `contact_attempted@member_web` | R6-1 (14 words) |
| a late render | aged card; a named human's attempt (200); then the page confirms | 409 | `contact_attempted` | `contact_attempted:human_recorded`, `deflection_sealed@member_web` | R6-1 |
| the pre-M5a seal | the seal staged directly; aged card | 409 | `engaged` | `deflection_sealed@member_web` | R6-1 |

On all three cards:
- the page's showing is on the record;
- the refused attempt added nothing to it;
- "is the contact attempt" appears nowhere in the refusal.

R6-1 is therefore true on each. It no longer says what the contact attempt was, so the late-render card's record (the human's attempt first) and the row's S3 ("The page showed a better door after the attempt was recorded.") now agree with it.

**The maker's red-first, re-driven.** I put the old fifth sentence back, in the scratch export only. W-J6-5 and W-J6-6: `FAILED (failures=2)`, each `AssertionError: 'no further attempt is recorded here' not found in 'A contact attempt is recorded here for two kinds of card. …'`, `Ran 2 tests in 17.741s`.

**My own sabotage.** I kept R6-1 and added the false claim in front of it: "When a page showed a better door, that showing is the contact attempt; once a page has shown a better door, no further attempt is recorded here."
- W-J6-5 is red: `AssertionError: 'is the contact attempt' unexpectedly found in …`.
- W-J6-6 stays green, as expected (it pins presence only).
- `Ran 2 tests in 17.225s`, `FAILED (failures=1)`.

**A second spelling of the same claim** ("…that showing was recorded as the contact attempt; …") stays green: W-J6-5 `Ran 1 test in 17.168s` / `OK` (A1).

After the runs, the restored `release.py` is `cmp`-equal to the tip's blob (exit 0).

## 2. My round-5 A3 and 5040's A1: re-driven in the export's web copy

- **J6-H9 now pins the whole kicker:** `expect(kick).toBe('escalation · the handoff went unconfirmed past its clock')`.
- **Drift to "remains unconfirmed":** `Tests  3 failed | 41 passed (44)`. J6-H8, J6-H9 and J6-H10 are red. J6-H9 reports `expected 'escalation · the handoff remains unco…' to be 'escalation · the handoff went unconfi…' // Object.is equality`. This matches the maker's "three tests red".
- **"One mark per panel"** (the task row's mark suppressed whenever an overlay row shows): only J6-H10 is red, `expected [ <p class="exportnote"></p> ] to have a length of 2 but got 1`, `Tests  1 failed | 43 passed (44)`. This matches the maker's J6-H10 bite.
- After both runs, the restored `Holds.tsx` is `cmp`-equal to the tip's blob (exit 0).

## 3. The DRAFT words, counted with `split()` from the export's own `release.py`

| Sentence (verbatim) | Words |
|---|---|
| "A contact attempt is recorded here for two kinds of card." | 11 |
| "One is a card whose every report arrived by text." | 10 |
| "The other is a web report whose page never confirmed it showed a better door." | 15 |
| "This card is neither: it holds no report, holds one from another channel, or its page showed a better door." | 20 |
| **R6-1** "Once a page has shown a better door, no further attempt is recorded here." | 14 |

- **All five are 20 words or fewer.** All are operator-facing server copy, marked DRAFT in code, and shown only inside a marked row.
- **Nothing else a person reads changed.** `git diff --numstat a07e56a0b..76468cbbe -- web packages db tools`, excluding the tests, lists `release.py` alone. Its only non-comment change is the five lines of this sentence.

## 4. The round-6 note (+44, append-only)

- **Append-only:** the hunk is `@@ -1252,3 +1252,47 @@` at the file's end. The file grows from 1254 to 1298 lines with 0 deletions.
- **The three verdicts are quoted exactly, and their paths exist.**
  - `DOOR-J6-c-r5-5042.md:7`: "**Verdict: REFUSED, on one sentence, and a different one from round 4.**"
  - `DOOR-J6-a-r5-5040.md:7`: "**Verdict: SAFE, no blocking finding.**"
  - `DOOR-J6-b-r5-5041.md:95`: "RULING 123: not engaged (measured)", with last line `SAFE`.
- **My sentence is quoted whole and exactly.** It matches `DOOR-J6-c-r5-5042.md:12` from "**I missed this earlier.**" through "…in any of them."
- **The counts match my own.** With the round-2 addendum's definitions, my AST and statement counter gives **33 test methods, 24 helpers, 309 assertion calls** in `test_overlay_release.py`, and **122 `expect(` statements and 38 `it(` lines** in `Holds.test.tsx`.
- **The note also carries:**
  - every red, J6-H10's own included;
  - the changed assertions verbatim;
  - the doors owed (5042 first under §4.8b, then 5040 and 5041);
  - the revert order;
  - the deferred mark condition, under "Deferred, said plainly".

## 5. Runs

All Python modules ran once each, one per shell call, with `SPINE_TEST_WORKER=5042`.

| Check | Result |
|---|---|
| `test_overlay_release` | load 7.23 / 8.49 / 7.86 when I started it (≤ 10): `Ran 33 tests in 1118.826s` / `OK`, exit 0. Load 9.82 at its end. |
| `test_deflection_channel` | `Ran 12 tests in 18.195s` / `OK` |
| `test_stale_clock` | `Ran 21 tests in 17.001s` / `OK` (leaked its container; I removed it) |
| `test_human_act_actor` | `Ran 10 tests in 17.432s` / `OK` |
| `test_journey_1_member_reports` | `Ran 1 test in 20.194s` / `OK` |
| `test_console` | `Ran 54 tests in 17.432s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 36.512s` / `OK` |
| `test_fictional_register`, on an indexed copy | `Ran 13 tests in 12.693s` / `OK`. The copy is a second extraction of the tar with `git init` and `git add -A`: 1768 files indexed against 1811 tracked at the tip. The 43-file difference is exactly the walled paths (33 + 4 + 6), so this run's subject is narrower than CI's by those paths. |
| `npm --prefix <export>/web test` | `Test Files  11 passed (11)` / `Tests  384 passed (384)` / `Duration  30.21s` (after `npm ci`: `added 167 packages, and audited 168 packages in 1s`) |
| `tsc --noEmit -p web` | exit 0, no output |
| `tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 (the second run, after my probe was moved out) |
| Person-data guard (the tip's `pii.non_fictional_pii`) | over the 158 added lines in 4 files: per-line `[]`, per-file `{}` |

## BLOCKING

**None.**

## Advisory

- **A1. W-J6-5 pins the absence of one spelling of the false claim, not the claim.**
  - "…that showing was recorded as the contact attempt; once a page has shown a better door, no further attempt is recorded here." passes W-J6-5 (`Ran 1 test in 17.168s`, `OK`).
  - The record W-J6-5 reads beside the refusal checks the store, not the sentence. W-J6-6 asserts no absence at all.
  - Pinning the refusal's whole last sentence (an `assertEqual` on the final sentence) in both would red on any added claim.
- **A2. "Has shown" carries the panel's convention that "showed" means the sealed showing.**
  - The same convention runs through sentence 4, S3 and his Ledger headline "Shown a better door".
  - Every card that can receive this refusal has either a seal or no web report, so R6-1 is true for every reader.
  - The queued shape (shown, no seal) never receives it.
  - If the lock wants the conditional true as a general rule, "Once a page has confirmed it showed a better door, no further attempt is recorded here." is 16 words. This is a lock note, not a defect.
- **A3. Carried, as the note records:**
  - My round-5 A1 (the mark condition for EM-1's locked sentences) is deferred to the re-cut onto the landed EM-1.
  - My round-5 A2 (two registers in the act's refusals) is left for his lock.

## Could not verify

- **The full suite, CI and Python 3.12:** the oracle's other modules and CI's Python 3.12 were not run. My runs are Python 3.14 on this machine.
- **`test_fictional_register` over the walled paths:** the indexed copy excludes them by construction, so whether they pass this guard at this tip is CI's to read.
- **J6's states have no frames,** for his next weekly lock; I rendered nothing this round.
- **Doors 5040 and 5041** on round 6 have not been seen.

SAFE
