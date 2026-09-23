# Exact internal fold receipts — candidate 0128

T0, off-cliff, exchange-only maker submission, 2026-09-15. This packet implements one shared store dependency for correction reconciliation and later R3 receipt/engagement work. It is not an R3 implementation, authorization grant, enactment, deployment, independent approval or landing claim.

The unchanged fold assigned a fresh event ID and marked staging folded without retaining their exact association. A folded flag also covered quarantine. The candidate records the actual `INSERT … RETURNING` result in the same transaction, without guessing from newest events, equal payloads or the folded flag. Selection now locks staging rows so a concurrent update/delete cannot make an old captured payload the source of a new receipt. Actual PostgreSQL predecessor witnesses fail on missing association and on sealing a row deleted during a wait.

## Frozen subject

The base is the exact 54-file console-server composition, manifest `9a9ad34935f272c5988f5d2ce41dab6046140bf15490cd62da1be6281757ddae`. There are four additional targets: migration0128, the narrow `store/fold.py` change, new `store/fold_receipts.py`, and 23 tests in `test_fold_receipts.py`. The inherited 54 source bytes are unchanged. Existing actor mapping, explicit machine actors on human-act literals, canonical envelopes/hash format and fold return shape remain unchanged.

| Artifact | SHA-256 |
| --- | --- |
| `source-manifest.json` | `e7216fbc89d19be416e7408b8bebd601e2f64eb51730b5fcf97c8ecfd1726efe` |
| Four-target `own-delta.patch` | `8d2a3c63584d79a5388327438ede170db1285925f3d714d493c9404a65678e0a` |
| 58-target `candidate.patch` | `1297e828b1e824a3949f44f335e2622e74b57cef251a77cb634f4ec24f2ea50a` |
| Migration0128 | `2474aea6fd15cb497316c2bfd51bee33d226aefc8e86bd001b69e0ee7dfa9709` |
| `fold.py` | `cc9b76b3c16835ba3def2ee48a02ac76e4d2fbbf907ecf21ed09056afbdf1c7b` |
| `fold_receipts.py` | `fbe081759be23bcd3d901229cc7a518d26f1a4201be63c674d44e24fe959db7b` |
| Tests | `0fe68dd1e2a62bf0932f41df504378f0bbbaf76847f3cabcde60c32b28a5a504` |
| `verification.json` | `2bd4bf7cb280fd068afdf1f40d1fd9af4ff50130d6552df607175b3674edb611` |

`freeze.py` reconstructed both patches with zero fuzz and zero offsets in disposable finite trees and checked every resulting source hash. It parsed the finite Python sources. The manifest binds the actual original sources and finite caller/schema reads; the run input records bind the executed overlays and migrations.

## Store and access boundary

`event_staging_outcomes` has one immutable sealed-or-quarantined outcome per tenant/staging identity. Nullable insert-bound origin metadata on the actual outcome prevents attaching an equal but unrelated legacy row. The relation enforces one outcome across both paths; the origin fields establish which insertion it came from. Legacy null origins are never backfilled. The successful event association has a composite foreign key to the exact immutable event. Quarantine is validated at insertion and may later lose readable evidence.

There is no permanent foreign key to raw staging or quarantine, no extra narrative/actor copy and no new person-data digest. A sealed receipt remains resolvable from the retained event after staging cleanup. A quarantine receipt resolves only while its actual original quarantine binding remains available. Changing that original JSON permanently clears availability; restoring JSON or requesting false→true cannot restore it. Ordinary reconciliation fields remain writable. Deleting the raw quarantine makes the resolver return unavailable while preserving the opaque historical association. A completed tenant/staging identity and a recorded tenant/quarantine identity cannot be reused. This does not implement the still-owed retention system.

The new resolver requires the current tenant setting and matches the expected nullable card, literal and actor, using one SQL snapshot and existing RLS/card visibility. It returns no payload, actor, reason or source content. It is an internal function, not a browser lookup or permission token: callers must obtain that binding from their authenticated, scoped operation record and enforce current record/actor authorization themselves. Finer protected graph-role access is not supplied or qualified here. Missing, hidden, mismatched, historically unassociated and no-longer-readable evidence all return the same unavailable result. Unavailable never means no effects or permission to retry.

No new role, grant, SECURITY DEFINER function, event literal, actor policy or canonical proof format is introduced. Existing0116 default privileges apply to the new table; new functions execute with the caller's rights. Guards are ALWAYS triggers under the existing role boundary. Owner/DDL compromise resistance beyond that boundary was not qualified. Exact database causal provenance is not cryptographically self-contained exported proof: origin/association metadata is deliberately outside the unchanged canonical hash format.

## Transaction and lock contract

The fold retains its explicit tenant argument and trusted sequencer connection contract. An initially considered `assert_session_tenant` in the fold was removed before candidate execution; a privileged explicit-tenant caller without a tenant GUC is tested. The resolver independently requires the GUC. Actual app-role wrong-tenant fold remains refused by existing RLS.

The existing chain-state lock precedes the new staging row locks. The finite named caller audit finds `worker._seal` at `worker.py:973–986`: fold completes before anchoring. The named correction/damper/anchor/console/proof paths contain inserts/reads but no staging mutation or constraint-mode override. This is a finite callsite audit, not a repository-wide/global deadlock proof. Nested caller transactions are supported under default deferred constraints; a later outer rollback also rolls back events, outcomes and folded flags. Receipt-write infrastructure failures abort the batch rather than quarantine otherwise valid source.

Two measured transaction modes are explicitly unsupported: `SET CONSTRAINTS ALL IMMEDIATE` during fold, and raw source deletion before the fold's transaction commits. The deferred completion guard refuses both atomically; default-mode folding remains usable afterward. Raw cleanup after successful commit is supported. No actual caller requiring either override was identified in the finite source set. Concurrent folders, update/delete before or during selection, and a later updater waiting behind a fold are tested. Arbitrary maintenance lock orders, alternate isolation levels, provider latency, throughput and production SLOs are not qualified.

## Actual evidence and preserved history

- `draft-1/` preserves the untested first design. Its permanent raw-source foreign keys/guards were replaced before execution because they would impose a new retention rule.
- `baseline-01-launch.txt` preserves the initial Docker-socket permission failure before launch. No container was created. The later bounded escalation used normal automatic review.
- `baseline-02/`: unchanged fold with candidate schema/helper context, **2 tests failed, 0 errors**, 15.98s. Identical-payload sources had no exact receipt; a row deleted while the fold waited was still sealed. The exact five source/runner inputs used there remain under `sources/`.
- `candidate-01/`: **28 passed**, 49.16s: 20 own tests plus eight existing intake/actor fold witnesses. The exact five own inputs remain under `sources/`.
- `diagnostics-01/`: **3 passed**, 17.61s, unchanged runtime plus three new test methods. These reject fabricated legacy-origin/wrong-subject/wrong-actor associations, and measure the two unsupported transaction modes above. The substitution fixture's deliberately invalid canonical bytes do not claim a verified legacy chain.

Thus all 23 new methods and eight existing compatibility methods were exercised successfully across two candidate runs; no claim of a single 31-case run. Python was 3.12.14 with the already-installed repository direct pins. Actual PostgreSQL18 used only the existing immutable local image, worker4318/loopback9819, 1GiB/2CPU/256PID caps and no pull. Every created fixture was label-checked and removed with its volume; every terminal run recorded worker absence and unchanged bound inputs. Logs, summaries and exact input hashes are durable in this packet.

No full oracle, protected scanner, HTTP/session action qualification, provider call, migration repeat-release repair, performance benchmark or complete platform test ran. Independent maker-distinct reviews and later exact composition/consumer tests remain required. `INTERFACE-AND-NEXT.md` states the immediate integration seam and the compact R3 follow-through.
