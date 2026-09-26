*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# HANDOFF — the morning stop of 2026-09-26 (the founder's word at 04:3x IST: "Finish the tasks already in progress, then stop at a clean milestone … Write a short handoff note")

*Written by the hand at 2026-09-26 04:34 IST, amended until the stop. The record it points into: `exchange/DOCKET-2026-09-26.md` (on main since #261 to its 04:1x IST lines, extended on the evidence branch `claude/checkpoint-continuation-20260923` since), the two registers under `exchange/digests/`, the 09:00 digest `exchange/digests/2026-09-26-0900.md` (on main; its post-landing corrections are the docket's 04:11 IST line, records door 4578's A20–A27), and this branch's `exchange/session-prepared-2026-09-25/` (every brief, report and script named below). The scratchpad S = /private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad still holds the scripts; the copies on this branch are the durable ones.*

## 1. Complete since the night handoff (on main, in landing order; main `23cf69b7` at this note)
- **#256 the RLS probe** (maker 4558, door 4563 REFUSED B1, maker 4567's cure, door 4563 SAFE): R-ALL.tenancy and R-ALL.roles carry the probe; the tenancy clause names the guard's bound and the runtime-superuser fact.
- **#257 G-J4-d** (maker 4559, door 4564 SAFE; the carry by maker 4572, door 4577 SAFE): the standing worker reconnects after a database restart; the row AMBER.
- **#261 records part 9** (four cuts; records door 4578 refused twice on eight grounds — a hand-written doctrine list, the co-founder's name in the repository, template sentences, a could-not-judge recorded as a pass, a wrong pin named, a misstated grant, then a template path and an empty classification — and SAFE on round 3; the CI door approved after the merge): doctrine §8.9 (E* = 200), the night handoff, the 09:00 digest, door 4579's record (the hedged witnesses green at CI's OpenSSL 3.0.13), the co-founder account's offering as redacted copies, the ledger's corrections and six gap rows (G-A14-d, G-A14-e, G-A14-f, R-S1.sms-help, R-S1.overflow-delete, G-J3-f), G-A15-b RED → AMBER.
- **#262 the RLS probe's gating** (maker 4581, door 4584 SAFE, its A1 cured, SAFE again).
- **#263 the six stale sentences** (maker 4580, door 4587 SAFE; merged at 04:42 IST after both required checks passed; the CI door pending at the merge, advisory): the docstrings of session.py, paging.py, app.py and console_api.py, verifier/README.md and EXPORT_FORMAT.md say what the bytes do (the co-founder account's B9, B11, B12, B15, C7). Main `23cf69b7`.

## 2. In flight at the stop
Nothing. Every agent of the window handed back (the last: maker 4585 at 04:37 IST, maker 4575 at 04:57 IST); the CI monitor on #263 ended ("ALL CHECKS COMPLETE on #263: pass=11"); no container runs; no landing is open (`gh pr list` empty of the hand's branches — check at resume).

## 3. Next, in order (one landing open at a time; every script refuses while a placeholder remains)
1. **The stop-during-backoff landing:** `bash S/cut-worker-stop.sh` (maker 4583's `0ae7ebfd` and `8c4182e2`; door 4588 SAFE; the ledger step adds G-J4-d's sentence and witness and rewords its AMBER clause) → PR → CI → `bash S/merge-if-green.sh <pr>`.
2. **The hedge lift** (a checker change, ruling 64): maker 4585 handed back at 04:37 IST — branch `claude/hedge-lift-4585`, one commit `491ae2d990ea5fca4bb198e42f6230bb5a20b7ad` on `2b0e9cea`, two files (the ledger +20/−18; `packages/spine/tests/test_capability_ledger.py` +27/−15), gated by the hand on those two files only; its report is `makers/hedge-lift-MAKER-4585.md` (HEDGED emptied, `_OPENSSL` removed, rule 14's self-check plants the hedge in memory, IDS_PINNED 204 → 212; GREEN 54 → 59, AMBER 60 → 55, RED 68; the red-first pasted). The two briefs `briefs/hedge-lift-DOOR-4589.md` (ordinary) and `briefs/hedge-lift-BYPASS-4590.md` (bypass) are filled with that tip and base and NOT dispatched (the stop word). Next window: dispatch both doors, then fill `cut-hedge-lift.sh` (EDIT_ME_SHA, EDIT_ME_ROWS_MOVED, EDIT_ME_ROWS_MOVED_SHORT, EDIT_ME_DOOR_SENTENCES, EDIT_ME_TIP) from their verdicts → PR → CI → `merge-if-green.sh`.
3. **The deletion batch as ONE landing:** maker 4575 handed back at 04:57 IST, stopped mid-sweep on the founder's word — branch `claude/batch-front-4575`, tip `199c7e0376772e370de63459f1f13bdcf6c702b8`, one commit on `2b96f669`, seven test files +315/−0; 15 tests restored byte-for-byte from `96a6c051` (verified by the hand by AST segment); the front share now removes 23 tests instead of 38; S02–S04 and S08 stay deleted; **12 rows (S11–S18, S20–S23) are not yet probed** — the σ diffs are ready under the maker's scratch (`scratchpad/4575/sigma/`, volatile) and each E* run is about 10 minutes; S19 (the U7 control) is restored by the hand's reading without its E* run. Its report: `makers/batch-front-cure-MAKER-4575.md`. **First:** decide whether the 12 unprobed rows are probed before the door (a second maker dispatch on the same branch, or the door records them as unprobed and the register entry says so); then dispatch door 4586 (`briefs/batch-front-recheck-DOOR-4586.md`, filled with the tip). Then `bash S/cut-batch.sh` with `NOPUSH=1` (fill the front cure's sha and the placeholders; name G6a's R1 reading for rows 9 and 28, DOCKET-2026-09-25.md:306; record that G3a's landed dispositions of rows 11 and 13 are reversed by measurement; the register entry measures the "nothing caught" rows against E* = 200 under §8.9 and records door 4570's six as DELETE naming journey 1) → fill `briefs/batch-bypass-DOOR-4571.md` (the tip) → the bypass door → push, PR, CI, merge.
4. **Records part 10:** the 2026-09-26 docket and register extensions, the reports of this window not yet carried (doors 4582, 4584, 4587, 4588; makers 4574, 4575, 4580, 4581, 4583), the dated corrections records door 4578's A20–A27 ask (the digest's residues; G-A14-f's label and attribution; the docket's round-2 line's slips), under a records door.
5. The owed units: the stop during the normal sleep between beats (door 4588 A1); the RLS probe's two wording points (door 4584 A5, A6); the stale sentences' siblings (door 4587 A6, A10, A11 — console_api.py:447-449 and :14-16, verifier/README.md:20-21 and :26, app.py:157-158/:360-361/:371-372, three test-file docstrings); the census's HEAD/OPTIONS blindness; the Gate A DELETE loss (the founder's fork 8 — no cure without his word); a witness for door 4551's D1/D2; the docstring correction of the other three journeys' "cannot walk" phrase; the rest as the digest §7 lists.

## 4. Open issues and questions for the founder
- The digest's forks stand (the account name on main; ruling 110's letter vs §1; the co-founder account's three items; the Gate A DELETE loss; PR-19; the two-layer refusals; the SQL laws; the promise line).
- **New this window, recorded as the hand's readings:** a test some one-hunk σ reddens with every E* green is KEEP whoever wrote the σ (three doors' findings); PR-17's principle reaches a control a kept test names; the six console deletions are DELETE naming journey 1 under §8.9.
- **The co-founder's first name** entered the repository's history in the messages of three closed pull requests (#258, #259, #260) and in #258's paths; the founder's fork 1 asks whether a first name alone is inside the person-data class. Nothing on main carries it.

## 5. Lessons entered this window
- A record's account of its own bytes is generated, never written: the copy classification, the path, the counts, the doctrine's ids by AST, the doors by report title.
- A merge check requires both required checks present, not merely no failure.
- A sha is read from git, never typed.

## 6. Cost of the window (the 2026-09-26 register)
Rows with harness figures: 16; tokens summed 3,623,440; tool uses summed 1288. Rows without a harness figure: 1.
- 4573: maker: the notify share's cure after door 4565 — 256,717 (harness), 68 tool uses, 22 min 24 s
- 4572: maker: G-J4-d carried onto main (f3051bc2 cherry-picked as e0832680, byte-equal) with journey 4's docstring bullet corrected in a second commit 88bd6885 (+11/−8, one file, no assertion); journey 4 alone OK, test_worker_seams OK (100.5 s), the three in one process 'Ran 36 tests in 163.414s / OK' — 128,599 (harness; its count ≈77,800), 46 tool uses, 10 min 52 s
- 4574: maker: the engine share's cure after door 4569 — 209,121 (harness; its count ≈152k), 68 tool uses, 15 min 34 s
- 4575: maker: the front share's cure after door 4566 — 388,296 (harness), 146 tool uses, 2 h 17 min 22 s
- 4576: door: re-check of the notify share's cure c2ed568c — 258,860 (harness; its count ≈0.24 M), 101 tool uses, 35 min 27 s
- 4579: door (recorder): the HEDGED witnesses on Linux at CI's OpenSSL — 149,673 (harness), 58 tool uses, 20 min 34 s
- 4580: maker: six stale sentences say what the bytes do (session.py, paging.py, app.py, console_api.py docstrings; verifier/README.md and EXPORT_FORMAT.md) — 231,407 (harness; its count ≈218k), 118 tool uses, 28 min 2 s
- 4577: door: the G-J4-d carry and journey 4's docstring commit (88bd6885) — 152,464 (harness), 66 tool uses, 11 min 13 s
- 4581: maker: the RLS probe gates on column privileges and names its ceilings (door 4563 A7, A8, A10) — 189,460 (harness), 43 tool uses, 15 min 30 s
- 4582: door: re-check of the engine share's cure 2e411352 — 278,906 (harness), 89 tool uses, 1 h 2 min 46 s
- 4583: maker: a stop during the worker's reconnect backoff is honoured (door 4564 A1) — 171,709 (harness), 62 tool uses, 19 min 18 s
- 4584: door: the RLS probe's gating and ceilings (cfde9033) — 183,818 (harness), 42 tool uses, 13 min 27 s
- 4587: door: the stale sentences (7b31345f) — 202,714 (harness), 100 tool uses, 15 min 47 s
- 4578: records door over records part 9 (#258, 873705b3) — 364,721 (harness), 128 tool uses, 24 min 18 s
- 4588: door: the stop during the reconnect backoff (8c4182e2) — 165,318 (harness), 71 tool uses, 26 min 17 s
- 4585: maker: the OpenSSL hedge lifted on door 4579's record — 291,657 (harness), 82 tool uses, 19 min 21 s
- 4571: bypass door over the deletion batch's combined landing — not yet dispatched

(The 2026-09-25 register's window is closed; its rows are on this branch under `session-prepared-2026-09-25/cost-ledger-2026-09-25.md`. Harness figures are the harness's own counts at hand-back; a maker's own count, where it differs, is in the row.)
