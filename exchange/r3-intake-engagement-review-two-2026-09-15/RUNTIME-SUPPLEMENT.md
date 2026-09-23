# R3 iteration 05 — independent runtime supplement

**Bounded verdict: REFUSED for the frozen iteration-05 eleven-target candidate.** The hypothesized card-subject defect is now reproduced as P1. The original member-input compatibility finding is also reproduced. This supplements, without rewriting, `SOURCE-ASSESSMENT.md` (SHA-256 `fd7b95fa43dcc05a5a01b9d9fa81d58a76fba0dc39b01e7c9792520a5cf4c4d0`) and its source-only evidence.

The exact subject remains manifest `20ae66977d9f611c8da90accc603b8a176bc8d5b8b81c961b909cbc18e5e7095`. No later source or client cure was used. Source/probe authorship and all first-unit, authority, protected-access and migration limitations in the original assessment remain.

## H1 becomes F2 — P1: real fold seals the ground under an unrelated card

Actual sequence in `probe_subject_association.py::SubjectAssociation.test_pending_ground_cannot_be_folded_on_an_unrelated_card`:

1. The real receipt producer committed an affirmative receipt, independent engagement/ground and actual returned `redirect.engaged` staging ID. Its original staging card was NULL, correctly representing the pre-card decision.
2. A separate fictional card was inserted in that tenant. Under `SET ROLE spine_app` and the owned tenant transaction, the probe updated **only** the pending staging row's `card_id` to this unrelated card. The update committed without refusal. No new grant or bypass was introduced by this probe.
3. The real `fold.fold_staging` sealed one event and quarantined none. The resulting immutable event retained the exact original staging ID, ground ID, engagement ID and receipt ID, but its `card_id` named the unrelated card.

`runtime01/wrong-card.json` captures original NULL subject, actual changed staging row, returned fold counters and the resulting event. Actual event `4277fb2f-3f57-45f7-8ae1-123a326bf77a` binds staging `8d05433c-4dc7-46f6-902d-b1df10f9fc68` and unrelated card `055020d7-9a47-4da0-a4f4-b0ba29dc4af0`. These are disposable fictional IDs.

The false assertion is the event's case association. This test does **not** establish that the receipt, engagement, configured work owner or original clock was moved, or that any person was contacted. It also does not claim an external unauthenticated HTTP attacker can issue arbitrary SQL. It does establish that the ordinary nonowner application role can defeat this candidate's claimed exact ground-to-proof subject binding through an otherwise permitted pending-source mutation.

The cause matches the inspected SQL: staging subject validation is INSERT-only; the final event guard validates actor, payload and fold source ID but not the originally staged card. The existing pending-source mutation law does not supply that missing binding. A cure must retain the actual original subject through the fold boundary, including legitimate NULL receipt-time subjects after later report admission. Comparing against the receipt's subsequently changed current card would not preserve that fact.

Discriminating controls passed: the untouched receipt-time row sealed one event with its NULL subject and remained discoverable in current work; an altered payload produced **zero sealed events and one quarantine outcome**. Thus this is a missing subject check, not a test which indiscriminately passes all malformed staged facts.

## F1 confirmed — P2 input compatibility, with no accepted-receipt-loss claim

The unchanged `AffirmativeWhitespace.test_affirmative_input_allowed_by_fixed_client_has_a_receipt` issued four real FastAPI `TestClient` requests backed by the actual PostgreSQL receipt producer under `spine_app`. The API connection factory was replaced with that local role-bound fixture and the unrelated safety-line probe returned false. The candidate route, Pydantic model, producer and database persistence were not replaced.

| Affirmative input | Actual status | Actual receipt rows for that request |
|---|---:|---:|
| Empty string | 200 | 1 |
| One space | 422 | 0 |
| Newline | 422 | 0 |
| Visible fictional sentence | 200 | 1 |

`runtime01/affirmative-whitespace.json` preserves all four request bodies, responses and actual receipt lookups. Both 422 bodies say that text or an affirmative request is needed even though the submitted affirmative flag is true. The earlier fixed client allows those whitespace bodies and retains their bytes on uncertainty; this runtime directly establishes the API half of the mismatch. It is an input refusal before acceptance, not silent loss of an accepted receipt.

Root has proposed a separate client correction before a **new** request is frozen. That is not present in this run and receives no approval here. This original untransformed-wire probe should remain red as baseline evidence; a later actual client/API composition must establish compatible new-input behavior without rewriting previously frozen requests.

## Exact execution and integrity

The root inspected and authorized the exact runner before execution:

`/private/tmp/libration-r6-py312-olh27u7l/bin/python exchange/r3-intake-engagement-review-two-2026-09-15/run-independent.py --output exchange/r3-intake-engagement-review-two-2026-09-15/runtime01`

Runner SHA-256 `9a047047ac2f092cf70a891e06acadf7705ddfd7210b4bd17329de732115f88e`; helper `1b185c7f4d907f778091da257a3b56667763c24c2f25c73aba1438348759bbd7`. The helper differs from the pinned maker helper only in assigned worker/name/port and unique ownership label. The four original reviewer probe methods are unchanged and explicitly selected; no inherited maker methods were discovered or counted. Maker `ReceiptIntake` setup and fixture helpers were reused.

Actual result: **4 methods, 2 passed, 2 failed, 0 errors, 0 skips**, runner elapsed 32.784 seconds (unittest reports 32.663 seconds). All **312 recorded inputs remained unchanged**, with zero unbound repository Python imports. These are finite Python-source/input bindings, not proof of whole installed-dependency immutability.

The first attempt in the default sandbox failed during the Docker inventory subprocess, before output-directory creation or a fixture start; the nested stderr was not surfaced in that tool result. The same exact root-authorized command then ran through approved sandbox escalation. There was no test assertion, candidate change or grant change between those attempts. No automatic approval rejection occurred.

The owned fixture used cached image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, worker4317, loopback port9818, memory1GiB/2CPU/256PIDs, no pull, and label `r3-intake-review-two-20260915-4317`. The two subclasses created and removed that worker **sequentially**, each with label-checked volume cleanup. Final owned-worker absence is recorded in `runtime01/results.json`; no other worker was changed. The fixture was historical127 plus selected fold128, origin131 and the unnumbered prospective SQL, not current gapless/P0 deployment evidence.

## Disposition

Preserve both refusals and their exact frozen inputs. F2 requires a separately reviewed source-subject cure. F1 requires a demonstrated compatible client/API boundary. No extra runtime, provider, full oracle, parked-package work or product/canon/Git mutation was performed. This report is ordinary bounded verification, not a door identity, enactment or landing authorization.

NOT SAFE TO LAND
