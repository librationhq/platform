# Report origin and source-ID foundation

2026-09-15. T0/off-cliff, exchange-only candidate. Full goal objective reread. Maker evidence; independent review, integration and any reserved enactment remain owed. Product/canon/Git/provider/protected/parked files were not changed or inspected. Candidate allocation is **0131**; frozen prior numbering is unchanged.

The real producer/shred baseline reproduced three defects: reparenting a report after its birth card was shredded made its immutable AI copy readable; a deleted report UUID could be reused; and a missing AI source reference could later acquire an unrelated report. Candidate0131 prevents those three rebinding paths without retaining a second narrative or inferring a historical origin.

## Exact subject

- `own-delta.patch`: **eb82eb3c48820b69233a5b0292b5e320cec994168e0a2aae606163cdce2a0c1a** — three targets only.
- `source-manifest.json`: **1875f0231652afd020a6472a1a2f33c0c848cead6181f3fdbba02fef2b1576c2** — own targets and all60 historical dependency bindings.
- Migration0131: **8130794e112ac5a49b151a9876740fbf8b0b14d5a5ac2266752d0a12ec341f2c**.
- Normative `test_console.py` successor: **8938e309c9b95504b02216ddc9fc71b4643742464d71fbed0ea3eb18008b7a54**.
- New `test_report_origin.py`: **f761ffa2860c58f91b440afad4f1fcad41d9ee631487f78770bd6cd18fd697fd**.

`freeze.py` verified the60 dependency source hashes, reconstructed the own patch with `patch --fuzz=0`, and compared all three resulting hashes. `reconstruction.txt` and `verification.json` record the result. This packet does not manufacture a new cumulative67 composition or transfer approval from its dependencies.

## Mechanism and scope

`reports.origin_card_id` is derived from the actual insertion card. The BEFORE guard prevents caller-supplied contradictory origins and all later changes to report ID, tenant ID or origin; current `card_id` can still move. The AFTER guard observes the actual default/trigger-assigned report UUID, verifies the final birth-card equality, and reserves that UUID. A later BEFORE trigger that changes the card behind the derived origin is refused atomically. All new guards are `ENABLE ALWAYS`; they do not use `SECURITY DEFINER`, trigger-depth exemptions or new reader principals.

`report_identity_reservations` retains only globally unique report UUID and tenant UUID. Its presence **never establishes lineage or permission**. A report birth must insert a fresh reservation. An AI-row insertion reserves every distinct parseable `report:<UUID>` source reference, in UUID order, including missing references. Existing reservations are ignored for copies and refuse new births. The unique insert, rather than a prior snapshot check, orders concurrent copy/birth and deletion/reuse. Reservations are immutable and survive raw report deletion. Direct reservation can only deny a future birth.

The registry has the existing tenant/FORCE-RLS boundary. The app retains INSERT and loses its default SELECT/UPDATE reach to this new table; it never joins the console view. The existing view owner receives only `SELECT(origin_card_id)` on reports. No human role, purpose grant, officer designation or report access is added. No origin-card retention FK is introduced.

Migration-time locks and complete-visibility refusal protect seeding of observed IDs from existing reports and parseable retained AI refs. **This seeds reservations, not origins.** Every legacy report origin remains NULL, including apparently ordinary rows. Its derived evidence therefore withholds claim and prompt hash. Missing IDs never retained in either inspected source cannot be reconstructed. Arbitrary new-content copies under new report IDs are not assigned semantic ancestry by this mechanism.

The existing evidence view keeps its own-card shred, malformed/empty/missing ancestry, current shield and current-card shred checks. It additionally withholds for unknown/missing birth card or a shredded birth card. It still counts the retained row. Existing source-ref vocabulary and canonical parsing are unchanged. The existing envelope/shred records remain dependencies; this does not make their retention lifecycle immutable or prove access is current after a wait.

No report/DEK/card read locks are added to ordinary reads. Birth and AI insertion acquire reservation uniqueness locks; the existing report/card FK and writer transactions remain. Tests qualify the named concurrent schedules, **not a global writer-lock order, current closure, future merge algorithm or full record authorization**.

## Measured evidence and preserved failures

| Record | Actual result |
| --- | --- |
| `baseline-01` | Docker preflight returned nonzero before any fixture creation; no test result. |
| `baseline-02` | Three fixture errors: the direct SQL helper omitted required `intake_priority`. Original probe preserved. |
| `baseline-03` | Three tests, three assertion failures, zero errors. Uses actual `intake_report` and `shred_envelope` for the reparent defect. Exact red probe and runner preserved. |
| `candidate-01` | Same three regression tests passed. |
| `candidate-02` |21 methods; two failures and16 error records, including subtests. The candidate's explicit `ON CONFLICT(report_id)` required SELECT permission and broke app-role copies. A separate COPY fixture presumed a PostgreSQL/RLS capability that is refused. |
| `candidate-03` |25/25 methods passed:20 new methods plus five maintained console witnesses. Untargeted `ON CONFLICT DO NOTHING` preserves the INSERT-only privilege boundary; no grant/definer workaround. App COPY refusal is asserted, and maintenance COPY tests the insertion guards. |
| `candidate-04` |2/2 additional methods passed: uncommitted birth→raw delete→contending birth, and deleted UUID reuse from another tenant. Runtime SQL unchanged from candidate-03. |

The final22 new methods plus five maintained methods are **27 distinct methods across two final invocations**, not a single27-case run. `freeze.py` verifies that all earlier new method bodies are AST-identical in the final file; only the two final methods were appended. Subtest counts are not represented as separate passing methods.

Witnesses cover canonical/duplicate/malformed/mixed and foreign references; actual birth/default and trigger-assigned IDs; identity mutation and new-ID movement; legacy unknown/missing refs; no app registry reads/updates; direct reservation not granting lineage; raw cleanup; outer rollback; replica mode; actual copy/birth and delete/reinsert waits in both commit/rollback orders; and stale REPEATABLE READ snapshots. The stale copy is refused with serialization failure; a stale birth cannot ignore a newer reservation. The preserved original defect-pinning console test has a disclosed normative successor asserting withheld claim **and** prompt hash after reparenting.

All live fixtures used Python3.12.14, existing immutable PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, exclusive `spine-intake-test-pg-4318`, loopback9819,1GiB/2CPU/256PIDs and `--pull=never`. Each creation followed absence/port/image checks; every owned container and its volumes were removed after exact label verification. Final absence and unchanged input hashes are recorded. No fixture remains live.

## Reproduction and remaining work

Use the inspected `run.py` with the existing Python3.12 environment and a fresh `--record=NAME`, only after exclusive worker4318 is available. `--baseline` selects the original three methods. `--only=METHOD,...` selects finite methods. A fresh full candidate invocation runs the27 selected methods. The runner records actual source and migration paths and uses the exact approved historical aliases.

**Historical128 plus isolated0131 is a component fixture, not a gapless migration or install qualification.** P0 owns0124 and is not read or supplied here. The actual gap checker was neither run nor weakened. Numbering-successor67 (`6725aad0…e7ed`) is recorded as a reference only, not the tested runtime composition. Parent integration must use coordinated125–130 successors and earn its own checks when the missing predecessor is available.

Full HTTP authority, issuer/recovery access, authenticated zone/shield officer scope, source-purpose qualification, current ancestry closure after waits, merge semantics, complete retention and the separate adversarial examination remain outside this foundation. Q11/Q12 stay deferred; Q13 and reserved initial enactments are not answered by a schema candidate. Legacy unknown ancestry is a visible functional limitation, not a completed protected-recovery branch.

There is no UI or action-consequence copy change. New SQL diagnostics are: “Report identity migration requires complete visibility”, “Report origin must be its actual insertion card”, “Report identity and origin cannot be reassigned”, and “Report identity is unavailable”. These are factual engineering refusals; they expose no old origin, tenant, author, content or lookup detail. Their routine diagnostic classification does not enact D10 or grant consequential wording authority.
