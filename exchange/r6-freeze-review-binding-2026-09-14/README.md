# Campus freeze/lift server preparation — frozen 2026-09-14

Delegated maker, report-only T0/off-cliff exchange prototype. Eventual authority-bearing enactment remains reserved. No maker SAFE, independent checker, served model/effort, door-identity, full-oracle, or whole-build completion claim. Work is limited to this packet and removed owned temporary composition copies. No actual product/canon, Git/index/refs, migration, platform-wide endpoint, provider/account, protected scan, or real person-data action was taken.

## Exact composition

Cumulative 21-target `candidate.patch`: `0752a314671243cf0aa620ca05d2398266efa79a24340a527b2dc97333e93ed1`.

Five-target `freeze-only.patch`: `d57cd92d3b1aa60ba715f3f50b3c7eb2184f309afdce51dc4b3b99e0790602f5`.

`source-manifest.json`: `44db8c73aba9b10ec071d116ce11479cbf16be0b3d4c9a3438be791a9d392649`.

Exact independently reviewed notice base: cumulative patch `5275a42863a2b676c16e1c26a9c5126cf2e631067d0bae23f4a095dabbb27827`, source manifest `465e0e06b41bf19e9f663952c13b2d0025dd9766285aa56eb561805bcc974350`. All 18 base targets are retained; only console_api.py and test_reason_visible.py receive this arc's further delta. The other three delta paths are console/freeze_review.py, tests/test_freeze_review.py, and tests/test_console_freeze.py. The cumulative base retains Dispatch's ten targets and the separately reviewed approval/refusal wording cure; notify/freeze.py and compose.py remain exact base bytes.

The manifest binds every actual original and candidate target, dependency copies, selected design/control-copy sources, finite relevant runtime sources, and all 21 actual frozen approval submitted files. `prepare.py` verifies the fixed base patch and manifest before regeneration. Independent finite patch application from actual originals and from base+delta reproduced all 21 candidate hashes exactly. No whole-repository copy was made. `composition-verification.txt` records that check. `evidence-manifest.json` binds the final packet documents, scripts, logs and finite source copies without a circular self-hash.

## Behavior and transaction boundary

CONTRACT.md is the exact wire/status agreement sent to root before implementation. New POST preparation endpoints are `/api/console/send-posture/freeze-review` and `/api/console/send-posture/freeze/lift-review`. Existing finals require the raw reviewed reason and opaque commitment; reason-only finals are 422. Raw reasons preserve existing 1..512 visible plain-line validation and existing storage bytes. No normalization or new reason is introduced.

The review exposes the exact campus, current/proposed campus and global fence values, standing campus actor/reason/time when frozen, and the current five-field WhoAmI. Global and campus raw rows, versions and absent-row markers are HMAC-significant. Thus equal public booleans after a freeze/lift cycle do not revive an earlier review. A campus lift remains lawful under global freeze and reports resulting sends_open=false.

Finalization takes shared global scope → exclusive target-campus scope → existing global row SHARE → existing campus row UPDATE → operator SHARE → tenant SHARE, then reauthenticates the original cookie and compares the exact current identity. Both prepared and final calls use the same protected calculation. Expiry/inactive session is 401; valid-session changed identity/material input/key/reason/commitment is 409. No session lifetime is extended. The tenant lock precedes the first campus insertion's FK check. The episode insertion has no tenant/operator FK; supported concurrent episode writers cannot enter the exclusive target scope. Ordinary DML table locks are compatible, and the random episode ID/sequence are not shared proposed keys. DDL, direct fabricated episode insertion and privileged writes bypassing the existing scoped protocol remain outside this guarantee.

The global-before-campus order matches existing correction readers. Supported set_freeze takes one scope and no directory/notice locks. The worker's tenant heartbeat update is a separate final statement, not a path back to a freeze scope. Cross-campus writes proceed while same-campus and global writes wait. Relevant notice correction tests remain green with the new reader. No global table lock, provider work inside the transaction, or generic action framework is added.

The store remains unchanged: set_freeze alone performs the act and 0083 writes the immutable episode. Under the exclusive target scope, finalization captures the target episode sequence high-water boundary, calls set_freeze, then requires exactly one later target episode matching action, tenant, current actor, exact reason, current row and exactly one version advance. A first row must have version 1. This is an order boundary, not a count or “newest” heuristic. Earlier episodes in the same outer transaction fall below the boundary. It does not compare tuple xmin with a top-level transaction ID; nested savepoints would make that assumption unsound.

Success carries `campus-send-result/v1` and this exact actual episode, separately from existing nested SendPosture. `episode.at` preserves transaction-start meaning. Any episode or verification failure rolls back the whole act. Concurrent duplicate finals produce one actual episode and one refused request; current aggregate state is never the proof that an uncertain request succeeded.

## Actual bounded verification

- `old-tests.txt`: maintained reason-only final regression failed against exact prior base, 200 instead of required 422; 1 case, 15.538 seconds. This is the intended red baseline.
- `integration-tests.txt`: first 50-case bounded run passed, 69.093 seconds. Three additional concurrency/absence cases were subsequently added and all relevant sources rerun below.
- `complete-tests.txt`: final 78/78 passed, 107.776 seconds on Python 3.14.3. Counts: 14 new freeze cases; 14 adapted existing route cases; 14 primitive freeze/episode cases; 11 existing posture cases; 18 notice action review cases; 5 reason-route cases; 2 control-character edge cases.
- The new expiry test contains 24 measured pg_blocking_pids subcases: both acts, preparation/final, and global scope/campus scope/global row/campus row/operator/tenant locks. Additional cases exercise actor disable/rename with a valid wait control, reason/key/full identity change, campus/global ABA, absent-campus first insert, same/global/cross-campus writer races, duplicate finals, actual prior same-transaction episodes, and schema/receipt rollback.
- Existing on-schema error handling stays 409 with SQL CONTEXT removed. New reason-review routes enter the existing invisible/control-character matrix; exact typed zero-width-plus-visible text survives into the actual episode.
- The obsolete existing frontend 3000ms source-scanning test remains in its copied file and is deliberately not run by this server packet. The selected Q6 native untimed consumer and its maintained tests belong to root's separate UI arc; no claim that old hold timing is an acceptance basis is made here.

All PostgreSQL runs used worker 4284, the existing image with `--pull=never`, loopback port 9785, 1 GB/2 CPU/256 PID bounds, and the `r6-freeze-review` ownership label. Every run ended with label-checked removal and an explicit absent-container check. No other worker was touched, no install/network/provider call was made. These bounded tests are not a full oracle or release gate.

Reproduction: `python3 exchange/r6-freeze-review-binding-2026-09-14/prepare.py`, then `python3 exchange/r6-freeze-review-binding-2026-09-14/run.py --worker 4284 --integration --broader`. The runner refuses an occupied worker or wrong cleanup label and validates exact finite sources first. Final script-only additions strengthen dependency hash checking; they do not alter the tested candidate sources.

## Known dependencies and exact limits

POSTURE_FINDING.md preserves the original finding and a dated correction to its first recommendation. `posture-probes-final.txt` records two diagnostic methods passing in 15.966 seconds against the prior base: reverse transaction-start ordering misattributes the current stop for both campus and global scopes; ordinary separate-statement posture reads can return a global-state/actor combination that never coexisted. Exact data is in posture-order-evidence.json and posture-snapshot-evidence.json. The diagnostic pass means those defects were reproduced, not cured.

The new exact own-episode result does not make the nested existing posture attribution truthful in every case. A complete release cannot hide this known defect. `posture-cure/PROPOSAL.md` describes a complete atomic current-episode pointer direction with conservative legacy unknowns, assesses why no existing global binding suffices, and compares smaller snapshot/current-row/timestamp filtering with explicit attribution-unavailable representation. No posture ranking, 0093 source, immutable history, schema or pointer implementation is changed here. Pure sequence-first ranking over historical backfill is explicitly not a complete recommendation.

No durable request ID, browser-navigation reconciliation, historical full-actor/proposed-review proof, or sealed review record is added. The HMAC is a current concurrency binding, not a durable receipt. The actual immutable episode remains ordinary existing history; raw reason and actor_ref are persisted, but five-field actor/review inputs are not. The consumer must retain uncertain attempts and avoid treating an empty queue/current state as success or inviting an unexamined second intended change.

The new routine refusal sentence is proposed under D10 and still needs two independent classifications; no founder attribution is claimed. Both independent server reviews, consumer integration, known posture representation cure, and eventual authorized enactment remain outside this maker's completion claim. Explicit stop: candidate frozen for root's independent review; no landing or further action armed by this packet.
