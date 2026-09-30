# INVESTIGATOR 4769 — the PLAN for DM-1: canon's B-13 storm damper (the channel-failure-cluster detector), so that a receipts brownout does not bury the on-call

**Read `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/briefs/STANDING-PLAN-BRIEF-r17.md` whole first — it binds you (r17 is `d3c31be4`, green).** Your id is 4769 (scratch `<S>/4769/`; worker id 4769 for measurements).

## Why now
- The SMS-1 plan names DM-1 as owed before any real provider is switched on. See C `exchange/session-prepared-2026-09-25/investigations/sms-accept-rung-INV-4749/SMS1-PLAN.md`, §7 F-3 and §8's "Owed before activation".
- The reason: once an accept is `dispatched` and only a carrier's report earns reach, a provider whose receipts go dark would make every person on that channel unreached when the window lapses. A task would open for each of them, and the on-call would be paged for every high-need person at once.
- The founder's rulings 167 and 168 each require a real act before the Phase 1 claim. Read both, with the hand's readings, in C `exchange/RULINGS_2026-09-30.md`, BATCH 12. Establish whether DM-1 is owed before either.

## What exists
Verify each at `main` `85434a0e` (product tree equal to `aec4670b`'s) and at r17 `d3c31be4`:
- **Canon's B-13:** `ARCHITECTURE.md` near lines 853–862, and `DECISIONS.md` near 1047–1048.
- **The founder's ruling 4 of 2026-08-11** (`fix_plan.md` near 8647–8650): "unreached HIGH-NEED pages the named human immediately at timeout".
- **The last inch:** `packages/spine/notify/restore_reach.py` (`_REACHED`, `_CLOSED`, `derive_unreached`, R5's split).
- **Paging:** `packages/spine/paging.py`, near 170–200.
- **The channel timeouts:** migration 0091.
- **Ruling 72** (provisional numbers) and **ruling 147** (an operator surface is derived from `DESIGN.md`, with a design door).
- **Investigator 4749's grep** found no detector in `packages/spine` (`brownout|B-13|cluster|channel-failure|cohort`). Re-run it.

## What the plan must establish
1. **Canon's B-13, exactly.** What it detects: which signal, over which window, and per tenant, channel or provider. What it holds, what it pages and to whom, what it shows, and how it ends.
2. **The collision with ruling 4 (F-3).** Does a brownout hold a high-need person's page, page once for the cohort, or page per person? Lay out the options with what each person experiences, and recommend. The choice is the founder's.
3. **The design:**
   - the detector's inputs on the record;
   - the incident record (a migration? its tenancy, RLS and append-only law);
   - the hold's effect on `derive_unreached` and on the tasks;
   - idempotency and every crash point;
   - the clock (the database's `now()` only);
   - what happens when receipts return.
4. **Provisional numbers** (ruling 72), each named with its derivation, for the founder.
5. **The operator surface** (ruling 147) and its words, which are his to seat.
6. **Witnesses, red first,** end to end through the product's routes and the worker's beat, on the fictional campus. Also give the seconds, the instruments, and the stack's queue: migration-bearing units land in order on `claude/r17-integration`.
7. **Sequence:** whether DM-1 is owed before the acts of rulings 167 and 168, and the smallest honest sequence to them.
8. **Forks for the founder,** each with a first and a second recommendation. Nothing of his is resolved by the plan.

Report-only. Hand back the PLAN whole as text in the standing brief's shape, with your clock from `date`.
