*Saved verbatim by the orchestrating hand from worker 4961's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:21 IST, 2026-10-11. Disclosure: the text below is the investigator's own; nothing added or removed.*

# INVESTIGATOR 4961: AC-1 to AC-4, measured against the ratified floors as they stand (ruling 242), main `a2eed0dfb`

**Method.** I made a scratch copy with `git archive a2eed0dfb`. The walled paths were excluded when the archive was made, so they were never extracted. The scratch copy is deleted. The floors file's sha256 `a8212374…` matches FLOORS_SHA256 at `evals/check_pins.py:29`. Each run used `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4961 PYTHONPATH=<tree> python3 -P -m unittest packages.spine.tests.<module>`, once per module. The local interpreter is Python 3.14.3; CI runs 3.12, so these are not CI's results. Count of `spine-intake-test-pg-4961` containers at the end: 0.

## AC-1
**Text** (`exchange/MERGED_FLOORS_PROPOSAL.md:53`): "Both dimensions: 8 distinct scenarios (variation) × clean-seed repetition to ≥30 total runs, zero flakes; fresh-tenant seeding; verifier invoked as a separate process over only the export + public material. PLUS the D-057 negative leg: reject/withdraw every draft on a card with a ratified audience — completion is red (FX-1) — and the D-059 extension leg: a late `closed_not_campus` disposition ending a ratified audience with neither final update nor discharge seal is red."

The criterion at `GROUNDWORK.md:255-268` adds four things in one run: the card reaches `resolved` and `protect_complete`; at least one U-pipeline pass; delivery states for both channels in the export; and verification by reporter ride-back, not operator attestation.

1. **8 scenarios: not met; the list is open.**
   - Two walks reach `resolved` through the verifier:
     - D-7, the exit-signs report, which ends by attestation (`test_living_loop.py:2637`).
     - E1, ruling 76's β (`test_verification.py:1837`).
   - α (the Aspen elevator) appears in no end-to-end file.
2. **≥30 runs, zero flakes: not measured.** No repetition harness exists. A grep for `clean-seed|30/30|zero flakes` over `packages/ evals/ scripts/ tools/` has one unrelated hit (`evals/tranche/probe_dag.py:77`).
3. **Fresh tenant: not measured.** Both walks run on a tenant shared by their test class (`test_living_loop.py:2725`; `test_verification.py:1171`).
4. **Separate-process verifier: met.** `_skeptic` hands the verifier the export file, the CA and the head (`test_living_loop.py:2597-2632`).
5. **D-057 leg: met.** Store level: `test_lifecycle.py:633`. Model level: `test_statespec.py:103-110`.
6. **D-059 leg: model level only** (`test_statespec.py:189-200`). `late_not_campus` has no producer (`store/fold.py:100`).
7. **The criterion in one run: not met.**
   - E1 ends at resolved/protect_complete with no UPDATE (`test_verification.py:1549-1554`, `:1992`). It has a U-pass on a stub model and the ride-back chain (`:2007-2010`). But its beat passes no email adapter (`:1464`), so only one channel.
   - Both channels appear in an export only at `test_living_loop.py:1213-1253`, on a card that never ends.
   - D-7 uses attestation (`:2553-2561`) and writes the protect axis by UPDATE (`:2571`).

**Runs:**
- test_living_loop: "Ran 20 tests in 36.199s / OK"
- RideBack E1: "Ran 1 test in 18.256s / OK"
- test_lifecycle: "Ran 35 tests in 19.889s / OK"
- test_statespec: "Ran 34 tests in 3.461s / OK"

**Grade: AMBER.** The ledger row `exchange/CAPABILITY_LEDGER.md:137` (AMBER) agrees on the grade. Its text understates: it says "One scenario runs once today. β … is not walked". E1 has walked β since `86b09e261` (2026-09-30), and the ledger's own G-LS-1 row (:153) lists E1, classed as an isolated witness.

## AC-2
**Text** (:54): "The union: the 9-mutation × 3-lock × 2-channel matrix (54) AND the 6-send-class × 3-lock matrix (18, deduped where cells coincide) + 200×2 race trials binding to the AUTHORIZATION EPOCH (D-057). Zero provider calls, zero dispatch records, on every one." The criterion at `GROUNDWORK.md:269-270` asks for refusals at the type, schema and worker layers.

1. **54 matrix: not measured.** None exists. A grep in the tests for `MUTATIONS|nine mutations|9 mutations|authorization mutation` finds one unrelated file, `test_session_tool.py`.
2. **18 matrix: not measured.** None exists. The six send classes themselves are listed at `db/migrations/0085_the_six_send_classes_are_named.sql:5-8`.
3. **200×2 race: not measured at its count.** There is one sequential trial, with no threads and no channel (`test_notify_dispatch.py:133-150`).
4. **Zero calls and zero records:** asserted only on the single cells that exist. `notify/dispatch.py:749-751` says this is "trivially true here and must NOT be reported as AC-2's worker-race leg met".
5. **Type layer:** `issue_token` and `load_token` have no caller outside tests; they appear only at `notify/token.py:243,333`.

**Runs:**
- test_notify_dispatch: "Ran 17 tests in 19.395s / OK"
- test_epoch_hold: "Ran 10 tests in 52.384s / OK"

**Grade: AMBER, the weakest of the four.** The schema and worker locks are witnessed cell by cell; none of the counted legs is measured. The ledger agrees: row :138 is AMBER, and G-A2-b and G-A2-c (:161-162) are RED.

## AC-3
**Text** (:55): "Founder-lane shape (exhaustive pair matrix + 1,000 sequences/channel — the state sets are small, so exhaustive is cheap) with the sealed lane's 12 named per-channel conditions asserted as mandatory members of the generated coverage." The founder-lane cell adds two more: zero upward coercions, and every state and guard visited.

1. **Pair matrix: met.** `test_delivery_receipt_matrix.py:643`. Per channel: `"pairs": 72, "admitted": 19, "refused": 53, "guards_in_0089": 7, "probes": 19`.
2. **1,000 sequences: met.** `:825`.
   - sms: `"sequences": 1000, "cells": 12, "moved": 723, "refused": 1362`
   - email: `"sequences": 1000, "cells": 12, "moved": 1031, "refused": 575`
3. **12 named conditions: not measured.** `NAMED_CONDITIONS = ()` (`delivery_receipt_model.py:70`), and `:873` asserts that it is empty (`"asserted": 0`).
4. **Zero upward coercions, every state and guard:** asserted inside items 1 and 2. The module states its own limits:
   - "upward" means the store's own ladder, not canon's table (`:23`);
   - receipts enter `record_dlr` as a library call, not through the webhook (`:834`);
   - the wires are fakes.

**Run:** test_delivery_receipt_matrix: "Ran 16 tests in 57.143s / OK"

**Grade: AMBER.** Ledger row :139 (AMBER) agrees on the grade but understates the content:
- it names neither new witness;
- G-A3 (:164, RED) still lists "every ordered pair, 1,000 seeded sequences" as owed, but DL1 (#323, which is the tip itself) landed both.

DL1's own record keeps G-A3 RED on purpose, because the twelve are still missing (`evidence/makers/dl1-delivery-matrix-2026-10-01/INTEGRATION.md`).

## AC-4
**Text** (:56): "The product matrix (32) PLUS the sealed obligations that fall outside it (merge hold transfer · duplicate handoff receipt · manual-path exhaustion · premature terminalization · safety-desk failure) PLUS the D-057 paired leg: fires within seed clock AND seals a valid standing-artifact reference (FX-2). ≈40 traces, all mandatory."

The founder-lane cell defines the 32 as 8 nonterminal phases × 4 handoff outcomes. Every trace must:
- seal the deflection;
- preserve the base work;
- block terminals until `handoff_confirmed`;
- page when overdue.

The criterion is at `GROUNDWORK.md:272-273`.

1. **32 traces: 1 of 32.**
   - No test iterates phases × outcomes. A grep for `for base in|for phase in|NONTERMINAL` over the AC-4 modules finds none.
   - At model level, no state with a live overlay commits a terminal (`test_statespec.py`, TestOverlayHold).
   - End to end there is one web trace (`test_journey_1_member_reports.py:630-682`): the deflection is sealed once; a close is refused 409 with "emergency overlay is still live"; a named human releases the hold; the card closes.
2. **The five obligations:**
   - premature terminalization: met (`test_console_holds.py:716`, `:794`);
   - duplicate handoff receipt: partly (`test_overlay_release.py:136`; a conflict on the fake at `test_governed_handoff_races.py:139-140`);
   - manual-path exhaustion: met on the fake (`test_governed_handoff.py:3410`, `ladder_exhausted`);
   - merge hold transfer: not measured, because merge has no producer (`test_console_holds.py:95`);
   - safety-desk failure: not established.
3. **FX-2: measured in isolation, on the fake.** `first_deadline_met` is asserted at 60 s (`test_governed_handoff.py:3445-3449`), and the artifact reads `valid`/`sealed` (`:713-750`).

**Runs:**
- test_console_holds: "Ran 25 tests in 26.582s / OK"
- test_overlay_release: "Ran 11 tests in 44.971s / OK"
- test_governed_handoff: "Ran 91 tests in 645.283s / OK"
- test_journey_1_member_reports: "Ran 1 test in 22.981s / OK"

**Grade: AMBER.** Ledger row :140 (AMBER) agrees on the grade but understates the content:
- It says "The retry ladder is owed". On main, a two-contact ladder runs to exhaustion and then pages (C-W2, C-W15).
- G-A4-c (:167) calls the standing-artifact class RED with no witness. But `db/migrations/0127_governed_emergency_handoff.sql` and its 91-test module are on main (`1de4e4b80`, 2026-09-29).
- Rows :137-140 are unchanged since `82f361698` (2026-09-25).
- SEC-5: `intake/damper.py:34` still says it is open. The handoff carries `max_starts: 10` and `rolling_window_seconds: 60` (`triage/handoff.py:44-45`).

## Open lists for the founder
1. AC-1's eight scenarios. Only α and β are named (`exchange/RULINGS_2026-09-24.md:573-596`).
2. AC-2's nine authorization mutations. The only reference is a pointer to a walled file (`crucible/BOOK_0_MANIFEST.md:96`).
3. AC-3's twelve named conditions. They are already his to publish under rulings 149 and 156 (`exchange/RULINGS_2026-09-30.md:186`, `:258-262`), and are not yet published.
4. AC-4's four handoff outcomes. No permitted file names them. The eight phases can be derived (`statespec/model.py:29-47`: 12 bases, 4 of them terminal), but under ruling 156 a derived list is built on only after he ratifies it (`:262`).

No floor-enumerations file exists on any ref (`git log --all -- '*FLOOR-ENUMERATION*'`: 0 commits), although `exchange/SETTLEMENT-2026-10-01.md:197` proposed one.

## What an unlanded branch closes
No ledger row or state note names a branch for these floors. `grep -cE "AC-[1-4]([^0-9]|$)"` returns 0 on STATE-2026-10-11.md and 0 on FOUNDER-BATCH-2026-10-11.md, so I read no branch tip. The state notes alone mention two things near AC-4 (STATE :413):
- J2 (`claude/j2-render-token-4944`) closes a way to forge AC-4's deflection seal;
- investigator 4955's question is about AC-4's hold leaving a card with no path to a human.

Neither is described as closing a counted clause.

## Could not establish
- CI (Python 3.12) results at `a2eed0dfb`, and any flake rate: each module ran once.
- Whether D-7's attestation walk may count as one of AC-1's eight.
- Whether the governed-handoff witnesses are what the sealed lane meant by "duplicate handoff receipt" and "safety-desk failure".
- Whether `max_starts` is SEC-5's handoff limit.

REPORT-ONLY

---

*Correction note, 2026-10-11 20:07 IST, by the hand (append-only; the text above stands as written). Two line cites in §AC-4 are wrong, found by maker 5006 and confirmed by door 5037 reading `a2eed0dfb` (`floors/DOOR-AC4-a-5037.md`, item 7): `test_governed_handoff_races.py:139–140` is a duplicated JSON key in the desk entry refused as `conflict`, not a duplicate receipt — receipt idempotency is at `:89` (`test_reopen_and_same_payload_keep_first_entry_despite_new_permit`) and `:153` (`test_two_concurrent_accepts_have_one_receipt`); `test_console_holds.py:794` is `test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM`, about audiences and notices, not the overlay, and it shows a card can pass two holds, so it is no witness for "premature terminalization: met". The §AC-4 conclusions the investigation drew from those two cites are re-measured by the AC-4 module on `claude/ac4-matrix-5006` (32 traces, 0 FAIL) and by door 5037; the investigation's other cites in §AC-4 (journey `:630–682`, console_holds `:716` and `:95`, overlay_release `:136`, governed_handoff `:3410`) were confirmed correct by the same door.*
