*Saved verbatim from the report of door 9072 on F-B1; nothing below this line is added or removed.*

# Unit9007 boundary V2 — independent delta review9072

Signed 2026-11-12, reviewer9072, requested Sol/high; served identity/effort unexposed. **Source-clear in this bounded consumer/provenance/recovery vantage: no supported material defect found. Runtime SAFE remains withheld.** This reviews added witness source, not executed PostgreSQL behavior or product acceptance.

## Exact applicability

Owned clone `platform-f-9007-bootstrap-ri`, base `ba43394a4a63f9331cbb3c36ef23b7b0de0ace7b`. Both live files matched before/after review:

- `test_bootstrap_ri.py`: `e2455486fdc53decfbf69143f2040a96a7183d8d5be75416cafee25e92a137f7`.
- `test_migration_release.py`: `ad73d2e2a18e8e86e1062636abb627e1c92356baa75f43ad028aa1d8c438134f`.

Maker9084 boundary SOURCE-PINS.sha256 is `df7b15bb55765079b1a7c0d88812346814979b63d1a92fbbe7e6c0a64d010766`; whole REPORT.md `7339772ecf7ca896a43a156c3b41664a9c73dae56de220aba3d6dbd045915ab8`; whole V1-V2.diff `7f20b4145486a7bd086706541520e57574db9af5083db3fa939ae2f53055d19c`.

Retained V1 snapshots match prior core pins `75544047b90f9cfb7ff638a24e87aaa17eddae5f6c68dbf16a05113e5094ab96` and `9240b90db2559336e0212defdb3ecfbaa234abdddd2f1fba793973e2af11c924`. I independently compared those snapshots with live files: only41 and96 added lines respectively, no prior assertion/body removal. All eleven other core paths matched the original core manifest, and restore/backlog module remains `d222bdb001572bf586229e8aa57c7182299ec6a553b9f668f277a7f98e242c95`. SOURCE-v1.md keeps its original exact applicability; these two file pins supersede only its corresponding V1 inputs. No product implementation changed.

## Meaning of the added witnesses

The direct boundary witness reaches original0046 through the actual shared bridge, compares original45 ledger rows, verifies0046 is newly present and spine pending is empty. Ordinary intake_meta table/FK DDL under the historical spine-only callback should naturally produce exactly two broader O child triggers. It asserts their schema/table/state and identities without replica posture, event disabling or helper replacement. Actual PRE47 must raise its specific `bootstrap_pre0047_pending_unproved`, SQLSTATE P0001. After rollback, the existing ledger/function/trigger-state snapshot and exact pending rows must remain equal. This is a nonzero refusal witness, rather than an empty derived-set assertion.

The real release witness applies45, then captures original46/47 and kills the actual psql client at the existing **after0046-COMMIT** checkpoint. A fresh observation must prove exactly46 rows, original45 hashes/timestamps unchanged and exact original46 source SHA. It waits for that client's database session to disappear. A natural broader backlog then causes the actual pending47 runner to dispatch and refuse at the intended guard, preserving the complete46-row ledger, full pg_trigger rows, selected hardener/wrapper pg_proc rows and all event rows. It explicitly excludes bridge capture, checked notice and committed receipt from that resume attempt.

Removing only the empty owned probe table leaves pending0; the same gated runner must apply original47, retain every prior46 row and exact47 SHA, and emit no historical bridge claim. Complete repeat must preserve all47 rows and again emit no checked/committed receipt. This supplies meaningful source for the previously missing intermediate **prefix46 with pending47** no-backfill case. It reuses the existing entrypoint, checkpoint, bounds, process/database/container cleanup and assertions; it introduces no new runner or privileged bypass. It is acknowledged-commit interruption, distinct from the unchanged actual COMMIT-reply-withholding relay.

## Limits and next acceptance

All new natural-trigger counts, named refusal, actual reaping, snapshot equality and resume/no-backfill assertions remain **unexecuted here**. Source-clear does not turn these into facts about a database. Comparison coverage is finite, not all catalogs, ordinary data or cluster state. The47-only fixture isolates this boundary and does not replace complete135-migration cold consumers, existing full release/template/restore/capacity modules or either required interpreter. The missing actual apply post-capture mutation witness and all other SOURCE-v1 runtime limitations remain. No tests/imports/compilation/builds, DB/resources, product edits, commits or release by this reviewer; only this review artifact was written. No adoption or authority change follows.
