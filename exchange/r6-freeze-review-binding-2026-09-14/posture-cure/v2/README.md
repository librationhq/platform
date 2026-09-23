# Causal send posture cure v2 — frozen 2026-09-14

Delegated report-only T0/off-cliff preparation. This packet implements the ordinary engineering design agreed by root in PLAN-CONTRACT.md. Migration/source enactment, independent review and consumer integration remain owed. No actual product/canon/schema/Git/gate change, no provider/account action, no protected scanner or real person-data work occurred. No maker SAFE, door-identity, served model/effort, full-oracle or release-complete claim.

## Exact candidate

Four-target `candidate.patch`: `55bbf933fcb1e1a5723d82af24060e3f8caabe8684a023e645918b87a59de108`.

`source-manifest.json`: `d5a1bd3f782ca1111ad7dc038afa6a9e52dd8f906f340d3a8975f0d00339f1ae`.

The targets are one additive candidate migration, `db/migrations/0125_the_switch_names_its_actual_episode.sql`; `packages/spine/console/posture.py`; the new `test_posture_causality.py`; and a narrow `test_freeze.py` immutability-witness adaptation. 0125 is a proposed source name, not a claimed landing slot or enacted schema version.

Frozen core dependency: `0752a314671243cf0aa620ca05d2398266efa79a24340a527b2dc97333e93ed1`, source manifest `44db8c73aba9b10ec071d116ce11479cbf16be0b3d4c9a3438be791a9d392649`. All original core source/evidence bytes remain unchanged. The optional 25-target composition against that exact core is `cumulative-core-v1.patch`, SHA `0e62dc43881f0bb53fd0d4968685072bf692a4d5d6b0d6936e6fb6d2f9833ea8`. Root owns the separate uppercase-config core correction; it is deliberately not silently included here. The four posture targets do not overlap the 21 core targets and can be composed with the corrected core under a new verified manifest.

`prepare.py` checks the frozen core patch, manifest, every core source/evidence digest, all 21 frozen actual approval submitted files and exact read inputs before regenerating these diffs. `composition-verification.txt` confirms finite patch application reproduces all four own targets and all 25 composed target hashes. Temporary copies were removed; no whole repository copy was made. `evidence-manifest.json` binds final documents/scripts/logs/copies except itself.

## Causal binding and privilege scope

The current switch now names its actual immutable episode. Both existing switch stores gain nullable `current_episode_id uuid`; legacy rows remain NULL. The existing BEFORE human/transition guard forces a new `pg_catalog.gen_random_uuid()` on a real attempted flip, overriding caller-supplied values. The existing AFTER trigger inserts the actual episode using that landed ID and checks INSERT RETURNING equals it. Two deferrable foreign keys preserve transaction-end existence. Unrelated policy rows are constrained to have NULL pointers.

This reuses the existing guarded stores and their existing SQL authority. No sidecar table, role, grant, security-definer function, RLS policy or schema-census exception is introduced. Existing no-definer and exact global-policy guards are not weakened or bypassed. The new nullable column/grants follow the stores' existing privilege scope; protection comes from the existing non-flip refusal and forced pointer assignment, not from trigger depth, a caller-set GUC, or a fabricated matching row. Actor/reason GUCs retain their existing attribution role only.

Pointer-only updates refuse. A real flip forcibly replaces a supplied pointer and creates its actual episode. A campus UPSERT discards the speculative INSERT UUID and gives the landed UPDATE its own forced UUID; DO NOTHING writes no episode. Existing first-false-insert refusal remains. All four human/episode trigger seats remain ENABLE ALWAYS. Failed/suppressed/identity-rewritten episode insertions roll back the entire flip. The FK checks the row created by this transaction; it introduces no externally known proposed episode key on which a supported writer could hold a conflicting lock before same-cookie authentication in the frozen core.

Direct fabricated episode INSERTs remain possible under the disclosed 0083/0116 ceiling. They cannot gain standing attribution merely by matching time, scope, actor or counts: legacy pointers stay NULL, and the guarded switch never adopts a supplied historical ID. The immutable primary key also prevents replacing a pointed episode. Arbitrary privileged changes to the schema/guards are outside this mechanism's existing trust boundary.

The new migration preserves every original 0083/0093 source byte and every existing episode row. It replaces the existing trigger function with its prior human/non-flip/arrival behavior plus forced identity and actual insertion verification. The only reserved schema changes are the two nullable pointer columns/FKs, the policy-row pointer constraint, that function replacement, and migration registration. No separate gate exemption is required; the full oracle still must run through its authorized path before any future enactment claim.

## Reader and exact consumer contract

One SELECT statement now reads the unchanged `_FENCE` expression, heartbeat, switch rows and pointed episodes in one snapshot. Global precedence and asymmetric missing-row defaults remain identical. No timestamp/sequence sort guesses the current episode. 0093's old ordering remains historical; current attribution uses identity. The pointed episode must match scope, tenant and frozen action; a campus pointer additionally matches current row actor/reason.

An episode's actual `at` is displayed for `attribution_source="episode"`. Equality with current row.updated_at is deliberately not required: a first campus INSERT can supply an initial row timestamp/version, and the real episode still has its own transaction-start timestamp. The maintained edge test supplies version 37 and a 2001 row timestamp, then verifies the actual current episode time is returned.

The only new SendPosture wire field is:

`attribution_source: "episode" | "campus_record" | "unavailable" | null`

- Open: source, scope, thrown_by, reason and at are null.
- Frozen with valid current pointer: source=episode; controlling scope and actual pointed actor/reason/time are present.
- Legacy/unbound frozen campus: source=campus_record; tenant scope and existing guarded current row actor/reason/time are present. This does not claim exact historical episode identity.
- Legacy/unbound frozen global scope: source=unavailable; scope=global; actor/reason/at are null. This is an attribution limit, never “no episode recorded.”

The frozen core action result format is unchanged; its nested posture receives this added field. Exact per-request episode identification remains separate. Proposed D10 unavailable copy: “Platform sends are stopped. Attribution is unavailable in this record.” The new internal schema refusal is “the switch must name the actual freeze episode it recorded”. These new factual strings require two independent classifications; no founder attribution is claimed. No UI edits are included.

## Actual verification

`red-baseline.txt`: both maintained regressions failed against exact frozen core, 2 failures in 15.420 seconds. The old reader chose the superseded actor for a later flip in an older transaction, and returned a global-state/actor combination that never coexisted.

`green-tests-v1.txt`: first implementation run passed 79 of 80 cases, 120.576 seconds. The single compatibility error was plain TRUNCATE episodes being refused by its new referencing-table FK before the old history trigger. The copied existing test now verifies that FK refusal explicitly, then uses TRUNCATE CASCADE to reach the unchanged history guard. This follows the existing general schema-immutability witness's established CASCADE method; it does not weaken episode immutability. The source also qualifies UUID generation with pg_catalog.

`green-tests-final.txt`: **80/80 passed**, 121.182 seconds on existing Python 3.12.14 with psycopg 3.3.4. Counts: 8 new fresh/causal cases; 1 actual legacy upgrade case; 14 frozen-core review cases; 14 existing route cases; 14 primitive episode cases; 11 existing posture cases; 18 notice-review compatibility cases.

New coverage includes old-transaction-start later flips in both scopes, one-statement snapshot consistency, explicit first-insert timestamp/version, attempted supplied pointers, pointer-only refusals, actual UPSERT/DO NOTHING/replica behavior, suppressed or rewritten episode identity rollback, app-role isolation, fabricated future-dated episodes, unchanged grants/policies/no-definer catalog facts, and deferred FK presence. The legacy test starts at actual migration 0083, creates same-transaction frozen/lifted/re-frozen states and fabricated matching history before sequence installation, applies 0093 and the remaining unchanged migrations through this candidate, verifies every original episode field unchanged and both legacy pointers NULL, then proves honest global unavailable/campus current-record attribution and genuine forward transitions acquiring actual pointers. It creates no backfill or artificial act in the candidate migration.

All runs used the existing local pgvector/pgvector:pg18 image with --pull=never on worker 4286, loopback port 9787, 1 GB/2 CPU/256 PID limits, and `r6-posture-causality-v2` ownership label. Each ended with label-checked removal and an explicit absent-container check. No install was needed. Reproduce with `/private/tmp/libration-r6-py312-olh27u7l/bin/python .../posture-cure/v2/run.py --worker 4286 --integration`; full finite source paths and hashes are in the manifests. Final runner-only additions check own source hashes and do not alter the tested source candidate.

## Remaining work and stop

This prepares a complete truthful current representation, including an explicit limit for unprovable legacy global attribution. It does not invent certainty for legacy history, durable browser-navigation reconciliation, full actor/review historical proof, provider recall, resending, or new act authority. Root still owns the separate core UUID correction and all consumer changes. Independent maker/checker reviews, both copy classifications, composition with the corrected core, and authorized schema/source enactment remain owed. No full oracle was run or bypassed. Explicit stop: frozen for root's independent review.
