# HANDOFF — the night stop of 2026-09-26 (the founder's word at 00:38 IST: "Finish the tasks already in progress, then stop at a clean milestone … Write a short handoff note")

*Written by the hand at 2026-09-26 00:40 IST, amended until the stop; the record it points into is `exchange/DOCKET-2026-09-25.md` (on main since #253), `exchange/DOCKET-2026-09-26.md` (the day's docket; on main as of #253's tip, extended on the evidence branch `claude/checkpoint-continuation-20260923` since), the two registers under `exchange/digests/`, and this branch's `exchange/session-prepared-2026-09-25/` (every brief, report and script named below, kept because the scratchpad is volatile). The scratchpad is `/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad` (S); the scripts below are under S and copied to `session-prepared-2026-09-25/scripts/`.*

## 1. Complete since the evening handoff (on main, in landing order)
- **#255 — journey 4, fourth cut** (main `e04556f5`; the module's commit on main `bc351064`): the rehearsal module `03422817` (door 4553) + the Linux fixture cure `755d8797` (door 4568); shard 3 green on CI with the cure. All five essential-journey rehearsals are on main. Cuts #246, #247 (shard 3 red — the Linux-only fixture defect), #254 (the CI records door refused the body's misattribution of the cure's door) closed unmerged. The CI records door's review of #255 was pending at the merge: read it at the resume (`gh pr view 255 --json reviews`) and correct any records finding as a dated line.
- **#253 — records part 8 v6** (main `b0a3bc54`): the 2026-09-25 record whole — the docket, the register, doctrine §8.8 (E* = 195), the two handoff notes, the seven investigation reports (the fan-out whole), G5's appended section, records doors 4537's and 4562's reports; the 2026-09-26 docket and register opened as new files. Six cuts (#248–#253): records door 4562 refused five times — unredacted copies (the copy script's evidence/-only rule), three factual errors, then three rounds on the message's own account of itself (universals refuted by one search; a retyped figure inverted; stale counts in template prose). The lesson is in the hand's memory and in `cut-records-8v6.sh`: every count and figure the message states about its own bytes is computed by the script.
- **The doors and makers that finished** (each doored SAFE or cured; none landed yet — see §2/§3): G-J4-d (maker 4559, door 4564 SAFE); the RLS probe (maker 4558, door 4563 REFUSED B1 → maker 4567's cure → door 4563 re-check SAFE); shard 3's Linux-only fixture defect (maker 4561, door 4568 SAFE); the deletion batch's four shares built (makers 4554–4557) — door 4570 SAFE on console (its A1 decided: journey 1's admission to E* precedes the batch), door 4565 REFUSED notify on three folds that lost signal (maker 4573 restoring four tests).

## 2. In flight at the stop

- **Door 4566 (front share, maker 4555 @ 2b96f669) and door 4569 (engine share, maker 4557 @ beadafd0):** IN_FLIGHT_DOORS
- **Maker 4573 handed back** (`claude/batch-notify-4573` @ `c2ed568c` on `135e65bc`: the four tests restored byte-equal to main by an ast proof, WH's assertion, the ponytail lines corrected; five test files only; the hand's gate passed). **Door 4565's re-check of `c2ed568c` was NOT dispatched** (the stop): it is the next window's first act — `SendMessage` to door 4565's agent (resumable; id in `agent-ids.md`: 4565 ac8ec0f966a5ac900) or a fresh door with the brief `briefs/batch-notify-DOOR-4565.md` pointed at the new tip. `cut-batch.sh` already carries the cure sha; the five commits cherry-pick cleanly onto main `b0a3bc54` in order (dry run at the stop).
- No scheduled wake-up is armed (ruling 114). The monitors expire on their own.

## 3. Next, in order (one landing open at a time; every script refuses while a placeholder remains)
1. **Read the CI records door's review of #255** (posted after the merge) and answer any finding as a dated docket line in records part 9.
2. **The RLS probe landing:** `bash S/cut-rls-probe.sh` (two commits `8bc3e5fb` `a40ed397`; the ledger step `ledger-rls.py` from maker 4567's deltas with door 4563's A9; door 4563 SAFE) → PR → CI → merge.
3. **Maker 4572** (brief `briefs/worker-db-restart-carry-MAKER-4572.md`, journey 4's sha on main filled: `bc351064`): carries `f3051bc2` onto main and corrects journey 4's docstring bullet (door 4564 A5) → door 4564 re-checks the second commit (resumable) → `bash S/cut-worker-restart.sh` (fill `EDIT_ME_DOCSTRING_COMMIT`; the ledger step `ledger-move.py` moves G-J4-d RED → AMBER with the door's A6 edits).
4. **Records part 9 with doctrine §8.9** (`S/doctrine-8.9.md`: the five rehearsals admitted to E* = 200; fill the time from the clock; #255 is filled): the 2026-09-26 docket and register extensions, the door and maker reports of this window (4563–4570, 4567, 4573), the digest for 09:00 IST (`exchange/digests/2026-09-26-0900.md`, on this branch). A records door over it.
5. **The HEDGED pin** (maker 4560's brief, pin to 206 → now 206 rows at #254's head; re-read the count at dispatch).
6. **The deletion batch as ONE landing:** maker 4573's hand-back → gate → door 4565 re-check (resumable) → doors 4566 and 4569 verdicts (and any cures) → `bash S/cut-batch.sh` with `NOPUSH=1` (fill its placeholders; the notify share's shas become `135e65bc` + the cure) → bypass door 4571 (`briefs/batch-bypass-DOOR-4571.md`, fill the tip) → push, PR, CI, merge. The register entry records door 4570's six as DELETE naming journey 1 under §8.9.
7. The owed units (the digest §7): the SIGTERM-in-backoff unit; the RLS probe's wording-and-gating unit (door 4563 A7/A8/A10); the census's HEAD/OPTIONS blindness; the rest as listed.

## 4. Open issues and questions for the founder (the digest carries them)
- The build machine's account name on main (327 files, 1,073 occurrences; 328/1,088 with the handle) — fork 1 of the digest.
- PR-19 vs the sweep; the two-layer refusals; the unwitnessed SQL laws beyond RLS; the promise line's holds — unchanged.
- The hand's two readings today, recorded as presumed rulings: PR-17's principle reaches a control a kept test names by name (door 4565 A5, the notify share's #7 restored); a "nothing caught" row is measured against E* as it stands at the batch's landing, so journey 1's admission (§8.9) precedes the batch (door 4570 A1).

## 5. Lessons entered this window
- A landing message's account of its own bytes is generated from the cut's printed counts; a figure attributed to a report is extracted from its line by a command; a count in template prose goes stale when the file grows (six cuts of part 8).
- A blob-identity proof must enumerate each picked commit's own files, never the span from the first pick's parent to the last pick (two branches with different bases).
- The day's docket and register turn at midnight IST.

## 6. Cost of the window (the registers)
- 2026-09-25 register: 117 rows before midnight, 49 distinct worker ids, 20,474,106 context tokens in the rows carrying a leading figure (the digest §5). 2026-09-26 register: COST_26.
