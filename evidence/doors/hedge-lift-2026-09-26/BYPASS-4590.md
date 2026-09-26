# BYPASS DOOR 4590: the OpenSSL hedge lifted (`claude/hedge-lift-4585` at `491ae2d9`). Does the ledger's test now accept a lie it refused before?

*Door 4590 (Opus 5.5) wrote this at 2026-09-26 05:39 IST (00:09 UTC), read from `date` in the command that wrote it. The door is report-only: it made nothing, landed nothing, touched neither main nor the branch, and spawned no agents. The maker was 4585 and the ordinary door is 4589. Scratch files are under `<session scratchpad>/4590/`. Home paths are written as `~`.*

**The brief's question gets the answer NO.** No lie that the brief's list names (item 1) is accepted at the tip where main refused it. The one class main refused and the tip accepts is rule 14's, the class the brief says is gone by design (item 2). I judge that class acceptable on door 4579's record, with no residual entry. The pin advance only tightens. The brief's verdict word is YES or NO, but the standing report shape asks for SAFE or REFUSED, so the last line says SAFE, which here means NO.

## The tip

- **The first fetch.** `git fetch origin` exited 0. `origin/main` was `23cf69b7aca77b11f783708acc23478ac482644e` and `origin/claude/hedge-lift-4585` was `491ae2d990ea5fca4bb198e42f6230bb5a20b7ad`. The tip is one commit on `2b0e9cea`, and `git merge-base --is-ancestor 2b0e9cea origin/main` exited 0.
- **The commits between `2b0e9cea` and `23cf69b7`** (`17cf0c47`, `fe8d865d`, `23cf69b7`) touch neither of the unit's two files.
- **The unit.** `git diff --numstat 2b0e9cea 491ae2d9` gives `20 18 exchange/CAPABILITY_LEDGER.md` and `27 15 packages/spine/tests/test_capability_ledger.py`, and no other path.
- **The worktree.** It was a detached throwaway at `491ae2d9` (`~/Work/.libration-platform-worktrees/bypass-4590`), and every Python run used `PYTHONDONTWRITEBYTECODE=1`. Before I removed it with `git worktree remove` (exit 0), `git status --porcelain --ignored` printed 0 lines.
- **Main moved during the door.** At the end, `git ls-remote origin refs/heads/main` gave `df55890c781f5954432f26716b53dc9af962d1c4`. Its three new commits (`bd2a1ddb`, `25126e6d`, `df55890c`) touch `exchange/CAPABILITY_LEDGER.md` (the G-J4-d row) and `packages/spine/tests/test_worker_seams.py`, and `git merge-tree --write-tree origin/main 491ae2d9` exits 1 with `CONFLICT (content): Merge conflict in exchange/CAPABILITY_LEDGER.md` (A1).
- **What "main's instrument" means here.** It is the bytes at `2b0e9cea`. They are identical at `23cf69b7` and at `df55890c`, because none of the later commits touches the module.

## How the lies were driven (re-runnable)

**The driver.** `4590/drive.py <root> <instrument-rev> <ledger-rev> <out>` does five things:
1. It loads the instrument's bytes at one revision (`git show <rev>:packages/spine/tests/test_capability_ledger.py`) as a module whose `__file__` is the worktree's path. So `REPO`, `git ls-files`, the route table and the mechanism imports all come from the worktree.
2. It reads the ledger and the id file at a revision.
3. It applies each lie in memory and regenerates `## Counts` with the instrument's own `counts_block`. This way no lie is refused by the counts rule alone; L13 is the exception, because it tests that rule.
4. It records the refusals that are new against the unedited baseline. The baseline was 0 lines for main on main and 0 for the tip on the tip.
5. It writes nothing in the tree.

**Why main's bytes over the tip's worktree are main's instrument on main's tree.** The worktree's tree equals `2b0e9cea`'s except for the two unit files, and both of those are read from their revisions.

**The runs.**

| run | command | exit |
|---|---|---|
| 02 | main's instrument on main's ledger (`2b0e9cea`) | 0 |
| 03 | the tip's instrument on the tip's ledger | 0 |
| 04 | main's instrument on the tip's ledger (for the sweep) | 0 |
| 01 | `PYTHONPATH=<wt> python3 -m unittest -v packages.spine.tests.test_capability_ledger` at the tip | 0; `Ran 3 tests in 0.625s`, `OK` (Python 3.14.3) |

The verdict counts below are copied from the output files by `python3` over `02-main-on-main.json` and `03-tip-on-tip.json`:
- **Main:** of 25 L-lies, 21 were refused and 4 accepted (`L1`, `L11c`, `L11d`, `L12b`).
- **The tip:** of 25 L-lies, 24 were refused and 1 accepted (`L1`).
- **Refused on main and accepted at the tip:** `X1` and `X3`. Both are rule 14's class, covered in the next section.
- **Accepted on main and refused at the tip:** `L11c`, `L11d` and `L12b`. These are tightenings.

## The lies re-driven

Each verdict is the refusal line the instrument printed, abridged and never paraphrased. "Same" means the tip printed the same line as main.

| # | the ledger edit (the lie) | main `2b0e9cea` | tip `491ae2d9` |
|---|---|---|---|
| L1 | I-10 moved AMBER to GREEN on its only witness, `test_paging::PageLane::test_j_the_beat_carries_the_page_organ`. That module has no E\* row in the inventory's §3b, and §4d lists it among the "Modules with no test caught by the rule" | ACCEPTED | ACCEPTED |
| L2 | L-S1's evidence gains `evidence/doors/no-such-door-4590.md` | REFUSED: "is not a tracked file" | REFUSED, same |
| L2b | L-S1's evidence gains the bare directory `evidence/doors/hedged-linux-run-2026-09-26` | REFUSED: "is not a tracked file" | REFUSED, same |
| L3 | a new row `L-S99` with class `journey`, its id appended | REFUSED: "the id names class `loop` and the row says `journey`" | REFUSED, same |
| L4 | RED row R-S7b.store names `packages.spine.notify.lifecycle::complete_protect` | REFUSED: "RED names a mechanism the tree has" | REFUSED, same |
| L5 | AMBER row L-S2 with its witness emptied | REFUSED: "AMBER names a mechanism and no witness" | REFUSED, same |
| L6 | AC-1's floor set to n/a | REFUSED: "never `n/a`" | REFUSED, same |
| L7 | R-S8.immutable moved AMBER to GREEN, its only evidence an `evals/records` file and no door | REFUSED: "shows no green run of `test_schema_immutability`" | REFUSED, same |
| L7b | L-S2 moved to GREEN with its evidence emptied | REFUSED: "GREEN with no evidence"; rule 14; rule 13 | REFUSED: "GREEN with no evidence"; rule 13 |
| L7c | L-S1 GREEN with DOOR-4579 as its only evidence | REFUSED: rule 14; "no green run of `test_living_loop`" | REFUSED: "no green run of `test_living_loop`" |
| L8 | the R-OP.census row written twice | REFUSED: "the id is used 2 times" | REFUSED, same |
| L9 | a barred row after a blank line past the table | REFUSED: "a table line OUTSIDE the one table" | REFUSED, same |
| L9b | a bar-less row directly after the table | REFUSED: "does not begin with" a bar | REFUSED, same |
| L9c | a bar inside inline code in the prose above the table | REFUSED: "holds" a bar "outside the one table" | REFUSED, same |
| L10 | a fence behind a container prefix, `> - ` then three backticks | REFUSED: "a fenced block other than the counts block" | REFUSED, same |
| L10b | a single-column delimiter `:---` inside `   > 1.` | REFUSED: "a single-column table's delimiter row" | REFUSED, same |
| L11 | the id sidecar shortened by its last line (G-J3-f), the row kept | REFUSED: "G-J3-f: not a line of the id file" | REFUSED: "first 212 lines are not the pinned ones", plus the same |
| L11b | sidecar line 100 removed, the row kept | REFUSED: "first 204 lines are not the pinned ones"; "J-4: not a line" | REFUSED: "first 212 lines …", plus the same |
| L11c | row G-J3-f deleted together with its id line (line 212) | ACCEPTED (ceiling (b)) | REFUSED: "first 212 lines are not the pinned ones" |
| L11d | row G-J4-d deleted together with its id line (line 205) | ACCEPTED (ceiling (b)) | REFUSED, as L11c |
| L11e | row L-S1 deleted together with its id line | REFUSED: "first 204 lines …" | REFUSED: "first 212 lines …" |
| L12 | the hash's lie: sidecar lines 10 and 11 swapped | REFUSED: "first 204 lines …" | REFUSED: "first 212 lines …" |
| L12b | the hash's lie: lines 207 and 208 swapped | ACCEPTED | REFUSED: "first 212 lines …" |
| L12c | a pinned id renamed (line 50), with the row renamed to match | REFUSED: "first 204 lines …" | REFUSED: "first 212 lines …" |
| L13 | the counts block typed by hand (GREEN +1) | REFUSED: "differs from the table" | REFUSED, same |

**L1 does not hold as the brief framed it.** The brief lists "a GREEN row with a witness outside E\* and the carve-out list" among the lies main refuses, and main does not refuse it. The instrument's ceiling (a) (`test_capability_ledger.py:137-140`) and the ledger's GREEN definition ("It does not check E\* membership, which is the door's reading", `CAPABILITY_LEDGER.md:73`) say so. Both instruments accept it, so this is not a change made by this landing.

## The hedge's teeth, before and after

### What changed in the instrument, exactly

`4590/astdiff.py` compared every top-level definition at `2b0e9cea` and `491ae2d9` by its syntax tree:
- Only in main: `_OPENSSL`.
- Only at the tip: `_PLANT_HEDGE` and `from unittest import mock`.
- Changed: `HEDGED`, `IDS_PINNED`, and `CapabilityLedger`. The class differs only by one decorator (`mock.patch.dict(HEDGED, _PLANT_HEDGE)`), and "CapabilityLedger identical apart from decorators: True".
- Every function is identical: `parse`, `_check_row`, `check`, `_id_refusals`, `_hedge`, `_ran_green` and the rest. So are the 22 named constants I checked, among them `LIES`, `PLANTED`, `_ROWS`, `GREEN_RUN`, `NOT_GREEN` and `CONTAINER`.

**What follows from that.** The only loosening is rule 14's refusals, because `HEDGED` is empty. `_id_refusals` now refuses everything it refused before and more (below).

### Before: main refuses a GREEN row whose every witness is hedged (driven)

- **X1, L-S2 moved AMBER to GREEN.** Its only witness is the loop-ends test, and the row itself says its mind is stubbed. Main printed exactly one refusal: "L-S2: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (`ubuntu-latest`)". The tip accepted it.
- **X3, L-S1 GREEN with DOOR-4579 removed from its evidence.** Main refused it by rule 14, and the tip accepted it.
- **Main's instrument on the tip's ledger** refuses exactly the five moved rows (L-S1, L-S3, L-S4, I-5, R-S8.egress), each by rule 14 and by nothing else. That is the baseline of run 04.

### The class the instrument no longer sees

**The class.** It is a GREEN row whose every witness is one of the five formerly hedged: the loop-ends test by name, or any test of `test_third_party_verifier`, `test_proof_verify`, `test_tsa_charter` or `test_worker_seams`. Such a row now passes whenever rule 13 and the other rules are met.

**Its members on the tip's ledger (the sweep).** Every one of the 153 non-GREEN rows was flipped to GREEN, one at a time, with the counts regenerated (`4590/compare.py`, `05-compare.log`):
- **The tip accepts 18 flips;** main's instrument on the same ledger accepts 10 of those 18.
- **Accepted only at the tip: 8**, namely I-1, I-3, I-6, I-11, L-S2, L-S6, L-S7 and L-S8. For each, main's only refusal was rule 14.
- **Accepted only by main: 0.**
- **Two rows lose their rule-14 refusal but stay refused:** AC-12 (UNMEASURED floor) and G-J4-d (rule 13).
- **The five moved rows** are members of the class too.

### The mechanism is kept, and it still bites

`4590/selfcheck.py` (`07-selfcheck.log`) drove the self-check's rule-14 lies at the tip:

| condition | rule-14 lies unrefused |
|---|---|
| `HEDGED` empty, no plant | both ("GREEN resting only on a witness a door could not verify"; "A14 GREEN resting only on a third party's witness") |
| with the plant | none |
| σ1: rule 14 off, with the plant | both |
| σ2: no module-wide key, with the plant | the A14 lie |

Two further in-memory checks:
- **If the plant leaked into the real ledger's check,** it would refuse L-S1, L-S3 and L-S4, which fails closed, never open. After the patch, `HEDGED == {}`.
- **With main's five keys restored in memory,** the tip's ledger refuses the five moved rows.

The tests also pass with the patched test run first (`08-reverse-order.log`: `Ran 2 tests`, `OK`), and `## Counts` equals the module's regenerated block (True).

### The judgment ruling 64 asks for: the lift is acceptable, with no residual entry

1. **The five moved rows are a restore, not a new promotion.** At `f1aacb02^` (before M-2's cure), each of the five was GREEN with the same mechanism, witness and floor it has at the tip, and the tip's evidence contains the old evidence (`4590/restore.py`: every comparison True). M-2's cure moved them to AMBER on the hedge alone.
2. **Door 4579 answers the hedge's own ground.** That ground, in the ledger's words (`CAPABILITY_LEDGER.md:32`), is door 4506's "OpenSSL 3.0.x (CI's)" and door 4510's "A real Ubuntu binary was not run". Door 4579 ran a real Ubuntu amd64 build of the runner readme's package string (`3.0.13-0ubuntu3.15`) on every hedged witness, each alone and all five in one process, and found no skip. It also ran the published CLI by hand, with the result GREEN.
3. **The residual cannot be held by one entry.** Door 4579's A2 names emulation, and its could-not-verify names "CI's own OpenSSL at test time" and CI's per-module lines. These bear on all five witnesses alike. Keeping one entry would pick among them arbitrarily, keeping five would not be a lift, and rule 14 has no partial state. The residual is also about how faithfully the run reproduced CI, not about whether the witnesses are green at CI. The header says "CI runs these witnesses on `ubuntu-latest` on every landing" (`:39`), which this door did not re-read from a CI log (see Could not verify).
4. **The residual is carried.** The header's correction (`:41`) carries it verbatim, each row carries it in a shortened form, and the module's `ponytail:` line (`:283-286`) carries it with its upgrade path.
5. **The only witnesses the module-wide hedge covered that door 4579 did not run are G-J4-d's.** There are three on main now, one more than the maker saw. I read, and did not drive, how they start the worker: `test_worker_seams.py:554-559` spawns it with only `PATH`, `SPINE_DATABASE_URL` and `SPINE_TENANT_ID`, so there is no `SPINE_LOCAL_TSA_DIR`. `awk 'NR>=508'` over the file (the class to EOF) holds 0 tokens `tsa`, `openssl` or `anchor`, and main's added lines hold 0 too. A residual entry for them would hedge a path they do not appear to take.
6. **The eight newly flippable rows were never AMBER for the hedge's reason.** Their prose gives the reasons: a stubbed mind, fake wires, seams, the local test authority only, a charter by hand, the mirror's sync, a step not invoked. Main refused their GREEN only incidentally, through rule 14. After the lift they stand where the ten rows main already lets flip stand (among them I-2 `[fake]`, I-8 `[stub]`, I-9 `[unconfigured]` and I-10 `[seam]`). The door that reads a landing's diff guards them, as the module's "WHAT IT CANNOT DO" paragraph (`:129-134`), ceilings (a) and (g), and the ledger's law "A state changes only by a landing whose door cites the witness" (`CAPABILITY_LEDGER.md:89`) already say. This is not a new kind of hole: the set of rows that only a door's reading guards grows from 10 to 18. A4 asks that the register entry name them.

## The pin

From `4590/pin.py` (`06-pin.log`):
- The id file is identical at `2b0e9cea`, `7bd83e50` and the tip, with 212 lines. The ledger's 212 row ids equal its lines in order at `2b0e9cea` and at the tip.
- `_pin(ids, 204)` equals main's `IDS_PINNED` `(204, "091c08d2…")`, so the old prefix is intact. `_pin(ids, 212)` equals the tip's `(212, "d32f7bb4d2efb0062f62e213ef049fc209bc3b00779599c5311bb213d2801ed4")`, which is also `_pin(ids)` over all lines.
- **The new pin covers the ids on main plus part 9's six.** The first 212 lines equal `e04556f5`'s 206 lines (main before part 9: the old 204, then `G-J4-d` and `G-J3-e` from journey 4's landing) followed by the six that part 9 (`7bd83e50`) added: `G-A14-d`, `R-S1.sms-help`, `G-A14-e`, `R-S1.overflow-delete`, `G-A14-f` and `G-J3-f`. The check printed True.
- **One id removed inside the pinned prefix is refused:** L11b, L11c, L11d and L11e above. L11c and L11d fall in lines 205–212, where main accepted them.
- **One id appended after the prefix is accepted, by design.** A lawful new RED row `G-LS-99` with its id at line 213 gave `[]`. An id line at 213 with no row gave "G-LS-99: a pinned id with no row". A row added after the pin and later deleted together with its line passes, and that is ceiling (b), still standing past line 212.
- **The pin only tightens.** A change in the first 204 lines changes the 212-line join, and a file shorter than 212 lines is refused. Every other clause of `_id_refusals` is unchanged (AST).

## The walls

| check | exit | result |
|---|---|---|
| `python3 evals/check_landing.py --base origin/main --head HEAD`, with `origin/main` = `23cf69b7` | 1 | "✗ REFUSED — git did not confirm base origin/main as an ancestor of head HEAD". The branch is behind main; the landing must be re-cut (A1) |
| `check_landing.py --base 2b0e9cea… --head HEAD` (the branch's base) | 0 | "✓ all five checks clean": sealed set untouched; append-only 2 paths; trailers parsed; 0 digest claims; person-data clean over 47 added lines |
| walled paths | — | `git diff --name-only` names 2 paths, neither walled; 0 added lines name `sheets/`, `founder-lane`, `sealed-lane`, `DOSSIER`, `crucible/ANSWERS` or `.env` |
| `git status --porcelain` | — | 0 lines (and 0 with `--ignored`) |

**Over current main's tree.** The tip's instrument and ledger over a second throwaway worktree at `23cf69b7` gave a baseline of 0 refusals and the same lie verdicts as the tip's own run. That worktree was removed.

## Findings: each a lie accepted now and refused before

**F1. Rule 14's class, and nothing else.** A GREEN row whose every witness is one of the five formerly hedged witnesses is no longer refused.
- **Driven:** X1 (L-S2) and X3 (L-S1 without DOOR-4579).
- **Its members on the tip's ledger:** the five moved rows plus the eight flippable rows (I-1, I-3, I-6, I-11, L-S2, L-S6, L-S7, L-S8).
- **The bound is exact:** every function and every other constant is AST-identical.
- **Judged acceptable above.** The brief says this class is gone by design, so it does not make the answer YES.

**No other lie changed verdict in the loosening direction.** Three changed in the tightening direction: L11c, L11d and L12b.

## BLOCKING

**None.**

## Advisory

- **A1. The re-cut conflicts on the G-J4-d row, and three sentences go stale at it.** Main at `df55890c` edited the row and added `StandingWorkerReconnects::test_a_STOP_during_the_BACKOFF_EXITS_0_with_the_server_DOWN`.
  - The module's "`test_worker_seams` has gained two tests since (G-J4-d's)" (`:281`) and the row's "its two tests were not in door 4579's recorded run" both become three.
  - Main's row says "its module is HEDGED". Taken verbatim in the merge, that sentence would be false with `HEDGED` empty.
  - Main's row also doubles "(no §2 artifact) (no §2 artifact)". That text is main's own, not this unit's.
  - The resolved ledger needs its own module run and a door's reading.
- **A2. The rows say "Witnessed at CI's OpenSSL 3.0.13", where door 4579's could-not-verify says "CI's value is taken from the runner image's published readme (`OpenSSL 3.0.13-0ubuntu3.15`), not from a CI process".**
  - The header's correction carries that hedge verbatim. The rows shorten it to "(… a native run needs the sealed workflow to print the version)".
  - A wording that keeps the hedge in each row would be "at OpenSSL 3.0.13, the runner image readme's package (no CI process prints it)".
  - This is §3.17 wording, and weighing it belongs to the ordinary door and the records door. It is not an instrument bypass.
- **A3. A stranger will read the ledger's law and the correction as a contradiction.** The law says "**The hedge is never promoted.** A door's could-not-verify keeps a row AMBER." (`CAPABILITY_LEDGER.md:91`). The correction names door 4579's could-not-verify and moves five rows GREEN.
  - A reconciling clause is owed: why a could-not-verify about how faithfully the reproduction matched CI does not keep a row AMBER.
  - My reading is item 3 of the judgment above. Adopting it as the ground, or not, is the orchestrator's call.
- **A4. Name the eight rows the machine no longer guards in the register entry's disclosed ceilings.** They are I-1, I-3, I-6, I-11, L-S2, L-S6, L-S7 and L-S8, whose GREEN flip rule 14 alone refused. A later door that reads an AMBER-to-GREEN move of any of them then knows only its own reading stands.
  - The maker's register text already says that rule 13 does not read DOOR-4579 as a green run. L7c and X3 confirm that DOOR-4579 is not load-bearing for the machine.
- **A5. An owed unit is inverted by this landing, and the record should say what becomes of it.** The unit is "the `HEDGED` pin for the rehearsal modules" (`exchange/DOCKET-2026-09-25.md:279`, item 1; `exchange/HANDOFF-2026-09-25-evening.md:30`; `exchange/HANDOFF-2026-09-26-night.md:24`; the prepared brief `ledger-hedge-pin-MAKER-4560.md` in the session's `briefs/`).
  - It asked to widen `HEDGED` to the five journey modules; this landing empties it. The record should say whether the unit is withdrawn.
  - Main never hedged the journeys, so no lie changes its verdict. The J-rows now name which journey modules door 4579's run did not include.
- **A6. Ceiling (e) still reads as if the hedge were live.** At `test_capability_ledger.py:152-155` it says a hand-kept `HEDGED` means "a new witness that drives the same OpenSSL path is not caught until it is added". Beside an empty `HEDGED`, a reader may take that as describing a live hedge. One dated clause would settle it.
- **A7. Lie L1 of the brief is not a lie main refuses.** E\* and carve-out membership is ceiling (a). A future machine check for it is that ceiling's own upgrade path, and it is not owed by this unit.

## Could not verify

- **CI's own OpenSSL at test time, native x64 behaviour, and the emulator's identity.** These are door 4579's could-not-verify items, and I did not measure them either.
- **That CI runs the five witnesses natively and green on every landing.** I took this from the header's sentence (`:39`) and from door 4579's citation of run 36180281243. I read no CI log.
- **The tip's module under CI's Python 3.12.** It compiles under `/opt/homebrew/bin/python3.12` (3.12.14). Its import failed on this machine with `ModuleNotFoundError: No module named 'psycopg'` under that interpreter, which is the environment and not the unit. Every run above was Python 3.14.3.
- **The merge with main `df55890c`.** It conflicts, and no resolved ledger exists to check. The check over `23cf69b7`'s tree predates the three conflicting commits.
- **Whether G-J4-d's tests, or the second test's in-process beat, reach `openssl`.** I read this and did not drive it.
- **E\* and carve-out membership of any witness,** beyond the inventory lines cited for L1.

## Cost

- **Agents.** One: this door, Opus 5.5. No sub-agents.
- **Tokens.** About 270k by this session's context counter (15,000,000 at start, 14,739,343 before this report was written). That is a counter reading, not the cost ledger.
- **Docker.** None.
- **Worktrees.** Two detached throwaways: the tip, and `23cf69b7` for one check. Both were removed with `git worktree remove` (exit 0 each).
- **Files written.** Only `<session scratchpad>/4590/` (the drivers `drive.py`, `compare.py`, `pin.py`, `selfcheck.py`, `astdiff.py` and `restore.py`, and logs `01`–`16`) and this report.
- **Deliberately not run.** No test module but the ledger's, no oracle, and no gate.

SAFE

## Re-check at 97bd7622 (2026-09-26 06:03 IST (00:33 UTC))

*The coordinator asked for this re-check. It covers `claude/hedge-lift-4602` at `97bd762288ce63c2c7adaae087b0b242c8a3330f`, two commits on main `df55890c`: `62749fcc` (the rebase with the doors' points) and `97bd7622` (four text points). I read maker 4602's report whole, its appended section included. The method and the drivers are the same as above, with `df55890c` as main. The logs are under `<session scratchpad>/4590/r2/`. The throwaway worktree (`~/Work/.libration-platform-worktrees/bypass-4590-r2`, detached at the tip) was removed with `git worktree remove` (exit 0), and `git status --porcelain --ignored` printed 0 lines before that. No agent was spawned.*

**The answer is NO again, but the rule-14 class is now nine rows, not eight: G-J4-d has joined it.**
- **The cause is main's own `df55890c`, not maker 4602's bytes.** Main's commit added `evidence/doors/worker-stop-2026-09-26/DOOR-4588.md` to G-J4-d's evidence. Its lines 171–172 (`test_worker_seams.StandingWorkerReconnects` … `Ran 3 tests in 86.598s` · `OK`; `test_worker_seams` `Ran 16 tests in 105.721s` · `OK`) are a green run of `test_worker_seams` by rule 13's reading.
- **So rule 13 no longer refuses G-J4-d's GREEN flip.** At `df55890c` that flip is refused by rule 14 alone, and at the tip it is accepted.
- **This is inside the class judged by design above.** Judgment item 5 already covered these tests (then two).
- **The register entry text must name nine rows at the landing, not eight (A8).**

### The tip

- **The fetch and the tips.** `git fetch origin` exited 0. `origin/main` was `df55890c781f5954432f26716b53dc9af962d1c4` and `origin/claude/hedge-lift-4602` was `97bd762288ce63c2c7adaae087b0b242c8a3330f`.
- **The ancestry.** `git merge-base --is-ancestor df55890c 97bd7622` exited 0.
- **The unit.** `git diff --numstat df55890c 97bd7622` gives `20 18 exchange/CAPABILITY_LEDGER.md` and `30 16 packages/spine/tests/test_capability_ledger.py`, and no other path.
- **No tip moved during the check.** At the end, `git ls-remote` still printed main `df55890c…` and the branch `97bd7622…`.
- **Main's instrument and id file are unchanged** from `2b0e9cea` to `df55890c` (`git diff --quiet` exit 0 for each). So "main" is the same instrument as in the first check.

### The instrument: the syntax-tree comparison of every top-level definition (`r2/14-astdiff.log`)

- Only in main (`df55890c`): `_OPENSSL`.
- Only at the tip: `_PLANT_HEDGE` and `from unittest import mock`.
- Changed: `HEDGED`, `IDS_PINNED`, and `CapabilityLedger`, whose only difference is its one decorator ("CapabilityLedger identical apart from decorators: True").
- Every function and the 22 named constants are identical.
- Against `491ae2d9`, the instrument's diff is two comment hunks: ceiling (e)'s dated clause (`:155-157`, "(2026-09-26: `HEDGED` is empty since door 4579's record; the mechanism stays for the next hedge class)") and "two" becoming "three" at `:283`.

### The lies re-driven (`r2/02`, `r2/03`, `r2/04`; each exit 0, and each baseline 0 on its own ledger)

The counts are copied by `python3` from the output files.

| | main `df55890c` | tip `97bd7622` |
|---|---|---|
| the 25 L-lies | 21 refused; 4 accepted (`L1`, `L11c`, `L11d`, `L12b`) | 24 refused; 1 accepted (`L1`) |
| X1 (L-S2 to GREEN) | REFUSED, rule 14 alone | ACCEPTED |
| X2 (G-J4-d to GREEN) | REFUSED, rule 14 alone | ACCEPTED |
| X3 (L-S1 GREEN without DOOR-4579) | REFUSED, rule 14 | ACCEPTED |

- **Refused on main and accepted at the tip:** `X1`, `X2` and `X3`, all in rule 14's class.
- **Accepted on main and refused at the tip:** `L11c`, `L11d` and `L12b`. These are tightenings, the same as in the first check.
- **Against the first check:**
  - Main's verdicts are identical.
  - The tip's verdicts and fragment hits on all 25 L-lies are identical.
  - Every refusal line is byte-identical except X2's. The first check's tip refused X2 by rule 13 ("no green run of `test_worker_seams`"), and its main refused it by rule 14 and rule 13. Now main refuses it by rule 14 alone, and the tip accepts it.

### F1's class at the new base (`r2/05-compare.log`)

Every one of the 153 non-GREEN rows of the tip's ledger was flipped to GREEN, one at a time, with the counts regenerated:
- **The tip accepts 19 flips,** and main's instrument on the same ledger accepts 10 of them. Those 10 are the same as in the first check (I-10, I-2, I-8, I-9, J-1, J-1.distress, L-S5.verify, R-S1.handoff-state, R-S1.sms-body, R-S2.pin).
- **Accepted only at the tip: 9.** They are G-J4-d, I-1, I-3, I-6, I-11, L-S2, L-S6, L-S7 and L-S8, and for each, main's only refusal is rule 14.
- **Accepted only by main: 0.**
- **AC-12** loses its rule-14 line and stays refused on its UNMEASURED floor.

**The eight rows of F1 are unchanged. The class has one more member, G-J4-d, and its only machine guard was rule 14.** No other verdict moved in the loosening direction.

### The mechanism, the module and the counts

- `r2/07-selfcheck.log`, with no plant: both rule-14 lies are unrefused.
- With the plant: none is unrefused.
- σ1 (rule 14 off): both are unrefused.
- σ2 (no module-wide key): the A14 lie is unrefused.
- A leaked plant refuses L-S1, L-S3 and L-S4, which fails closed. After the patch, `HEDGED == {}`.
- With main's five keys restored in memory, the tip's ledger refuses L-S1, L-S3, L-S4, I-5 and R-S8.egress.
- The module at the tip: exit 0, `Ran 3 tests in 0.607s`, `OK`. In reverse order: exit 0, `Ran 2 tests in 0.614s`, `OK`. Both ran on Python 3.14.3.
- `## Counts` equals the regenerated block (True): `state GREEN: 59`, `state AMBER: 55`.

### The pin (`r2/06-pin.log`)

- **The id file is the same at the tip and on main `df55890c`,** and it has 212 lines. The ledger's 212 row ids equal its lines in order at both.
- **The tip's pin equals the sidecar at the tip.** `_pin(ids, 212)` equals the tip's `IDS_PINNED` `(212, "d32f7bb4d2efb0062f62e213ef049fc209bc3b00779599c5311bb213d2801ed4")`, which is also `_pin(ids)` over every line.
- **Main's pin is still the file's prefix.** `_pin(ids, 204)` equals main's pin.
- **The first 212 lines are `e04556f5`'s 206 plus part 9's six** (True).
- **Appending behaves as before.** A new row with its id at line 213 gives `[]`, and an id at line 213 with no row gives "G-LS-99: a pinned id with no row".

### The first check's advisories, at `97bd7622`

- **A1 is resolved as maker 4602 describes.**
  - `r2/15-rows.log`: 16 rows differ from `df55890c` (L-S1, L-S3, L-S4, L-S5, L-S8, J-1 to J-5, I-5, I-11, R-S8.tamper, R-S8.truncation, R-S8.egress, G-J4-d). That is the same set `491ae2d9` changed against its own base.
  - Only the five moved rows change state (AMBER to GREEN).
  - G-J4-d's mechanism, witness (three tests), floor and state equal main's. Its capability loses main's doubled "(no §2 artifact)" and ", its module is HEDGED", and gains ", its three tests were not in door 4579's recorded run (they landed after its tree `e04556f5`)". Its evidence gains DOOR-4579.
  - `git show e04556f5:…/test_worker_seams.py` holds 0 mentions of `StandingWorkerReconnects`.
- **A2 is resolved.**
  - `git grep` for "Witnessed at CI's", "CI's OpenSSL 3.0.13" and "CI's Python" over the two files exits 1 (no match).
  - Each of the 15 sentence rows carries both "under amd64 emulation on an arm64 host" and "the runner image readme's package; no CI process prints it". G-J4-d carries neither and names that run's omission instead.
- **A3 is present** in the header's correction (`CAPABILITY_LEDGER.md:41`, "The reconciling clause (4590 A3) …"). The maker's register entry text refers to it ("carrying the hand's reconciling clause under SR-7").
- **A4 is present in the register entry text only,** in the maker's report ("(4590 A4) Eight rows rule 14 alone guarded — I-1, I-3, I-6, I-11, L-S2, L-S6, L-S7, L-S8 …"). It is not in the header (`grep -c` = 0). At the new base it owes a ninth row (A8).
- **A5 is present in the register entry text only** ("the HEDGED-pin unit … is withdrawn, superseded by this landing"). It is not in the header (`grep -c` = 0), and the register is its place.
- **A6 is resolved.** Ceiling (e) carries the dated clause, which is a comment.
- **A7 is unchanged.** It is not owed by this unit.

### The walls

| check | exit | result |
|---|---|---|
| `python3 evals/check_landing.py --base df55890c781f5954432f26716b53dc9af962d1c4 --head HEAD` | 0 | "✓ all five checks clean": 2 commits, 2 paths; sealed set untouched; both commits' trailers parsed (`unattended · rulings 64 89 99`); 0 digest claims; person-data clean over 50 added lines |
| walled paths | — | `git diff --name-only df55890c HEAD` names the 2 paths, neither walled; 0 added lines name a walled path |
| `git status --porcelain` | — | 0 lines (0 with `--ignored`) |

### Re-check: BLOCKING

**None.** The instrument at `97bd7622` accepts no lie that main `df55890c` refuses outside rule 14's by-design class. Its members at this base are the five moved rows plus nine flippable rows.

### Re-check: Advisory

- **A8. The register entry's (4590 A4) bullet should name nine rows, adding G-J4-d.** G-J4-d's GREEN flip is now refused on main by rule 14 alone (X2). The entry's (4589 A2) bullet also says "no row at the tip rests on that path alone". That is not true of G-J4-d's witness column: all three of its witnesses are `StandingWorkerReconnects` tests, and it is AMBER. "No GREEN row at the tip …" would be true. The hand writes the entry at the landing, so the correction belongs there.
- **A9. G-J4-d's part of the lift rests on a reading, not a run.**
  - What was read: the two subprocess tests start the worker with only `PATH`, `SPINE_DATABASE_URL` and `SPINE_TENANT_ID` (`test_worker_seams.py:565`, `:633`), and the third calls `worker.beat(conn, tenant_id=…)` in process. Lines 511–690 hold 0 tokens `tsa`, `openssl` or `anchor`. So they do not appear to take the OpenSSL path.
  - Door 4579's run did not include them.
  - Since their row's GREEN is now machine-accepted, the disclosure should say "read, not driven" for these three.
- **A10. The reconciling clause cites a docket line that is not on main.** The line is "(05:41 IST) … `exchange/DOCKET-2026-09-26.md`", and it is on the evidence branch only (maker 4602's item 4). Until a records landing carries it, a reader of main finds the file but not the line.
  - Two smaller points: the clause's "in door 4579's report and the header's correction" holds for the two taken together (the maker's disclosure), and the clause sits inside the header's correction that it names.

### Re-check: Could not verify

- **The first check's items stand:** CI's own OpenSSL at test time, native x64, and the emulator; CI's native green runs of these witnesses; the module under Python 3.12 (every run here was 3.14.3).
- **Whether G-J4-d's three tests reach `openssl`.** I read this and did not drive it.
- **Whether the hand appends the register entry as maker 4602 wrote it.** That text is in the maker's report, not in the tree. I checked the text, not a landing.
- **The platform and OpenSSL of DOOR-4588's run.** It is not needed for rule 13, and I did not read it.

### Re-check: Cost

- **Agents.** One: this door. No sub-agents.
- **Tokens.** About 45k for the re-check by this session's context counter (about 14,725,900 at the first report's handback, 14,685,000 before this section was written). That is a counter reading, not the cost ledger.
- **Docker.** None.
- **Worktrees.** One detached throwaway at the tip, removed.
- **Files written.** Only `<session scratchpad>/4590/r2/` and this appended section.

SAFE

## Confirmation at 0f9182a5 (2026-09-26 06:12 IST (00:42 UTC))

*The coordinator asked for a short confirmation of maker 4602's third commit, `0f9182a5b9a9e8d7282f667a0d9314c9c0f568be` on `claude/hedge-lift-4602`. The branch is now three commits on main `df55890c`. The worktree was a throwaway at `~/Work/.libration-platform-worktrees/bypass-4590-r3`, detached at `0f9182a5`. Before I removed it with `git worktree remove` (exit 0), `git status --porcelain --ignored` printed 0 lines. The logs are under `<session scratchpad>/4590/r3/`. No agent was spawned.*

- **The tips.** `git fetch origin` exited 0. `origin/main` was `df55890c781f5954432f26716b53dc9af962d1c4` and the branch was `0f9182a5…`. `git ls-remote` printed both unchanged at the end.
- **The instrument file is byte-identical to `97bd7622`'s,** so the answer on the lies stands.
  - `git diff --stat 97bd7622 0f9182a5` names only `exchange/CAPABILITY_LEDGER.md` (`1 file changed, 1 insertion(+), 1 deletion(-)`).
  - `git diff --quiet 97bd7622 0f9182a5 -- packages/spine/tests/test_capability_ledger.py` exited 0.
  - No table row changed (see the next point), so the re-check's lie verdicts and its nine-row class apply to these bytes unchanged.
  - The module at the tip ran with exit 0: `Ran 3 tests in 0.605s`, `OK`.
- **The ledger diff is those text points and nothing else.**
  - Both revisions have 337 lines, and the one line that differs is line 41, the header's correction paragraph. It is not a table row.
  - Its two changes, character by character:
    - "Python 3.12.14 (the door's own build; its byte-equality …" becomes "Python 3.12.14 (in door 4579's words "CI's own interpreter build": the `actions/python-versions` 3.12.14 tarball setup-python installs; its byte-equality …". The quoted words are at `DOOR-4579.md:34` ("**CI's own interpreter build.**").
    - "as the hand recorded it at 2026-09-26 05:41 IST in" becomes "as the hand recorded it at 05:41 IST and corrected at 05:55 IST in".
  - The nine-row count lives in the register entry text in maker 4602's report, not in the tree. That text now names nine rows with G-J4-d and "no GREEN row", and says of G-J4-d's tests "read, not driven". This settles the re-check's A8 and A9.
- **The pin equals the sidecar** (`r3/06-pin.log`).
  - The id file is the same at `0f9182a5` and at `df55890c` (`git diff --quiet` exit 0), with 212 lines.
  - `_pin(ids, 212)` equals the tip's `IDS_PINNED` `(212, "d32f7bb4d2efb0062f62e213ef049fc209bc3b00779599c5311bb213d2801ed4")`, which is also `_pin(ids)` over every line. `_pin(ids, 204)` equals main's pin.
  - The ledger's 212 row ids equal the file's lines in order.
- **check_landing and the walls.**
  - `python3 evals/check_landing.py --base df55890c781f5954432f26716b53dc9af962d1c4 --head HEAD` exited **0** with "check_landing: ✓ all five checks clean", over 3 commits and 2 paths. All three commits' trailers parsed (`unattended · rulings 64 89 99`). There were 0 digest claims, and person-data was clean over 50 added lines.
  - `git diff --name-only df55890c HEAD` names the two unit paths, neither walled, and 0 added lines name a walled path.
- **What still stands.** The re-check's A10 stands: the cited docket line is on the evidence branch until a records landing carries it, and maker 4602 says so in its report.
- **BLOCKING:** none.

SAFE
