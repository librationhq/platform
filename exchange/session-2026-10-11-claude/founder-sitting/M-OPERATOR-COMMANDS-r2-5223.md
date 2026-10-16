# Full maker return — operator commands 5223 round2

Source: /Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/WORK5223/round2/FINAL-TEXT.md

Source SHA256: `489be2c0fe00342d51377f4d5b7ffc18ad7fc67b225660e0bde94bbc795f3a85`. Full body preserved verbatim below. Private continuity copy, no public-carriage claim.

---

Round2 is **PARTIAL, NOT SOURCE-READY**. The 35-minute T2 off-cliff, static-only implementation is frozen at candidate Git commit `fc51c6e4efc53bec51431bcd1c299ae3b31aa3dd` on `codex/operator-queue-backend`. All functional tests, project imports, SQL execution, PostgreSQL/SQLite behavior, process restart, worker operation and browser integration are **UNRUN**. Frontend integration must remain blocked until the restore lifecycle is implemented and the complete backend passes independent review and qualified execution. No source changes were made after this freeze.

The candidate is `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/WORK5223/candidate`. It continues prior frozen queue commit `0727f5c6eaff8ed30c4c68273a8a921778cc82b3`, positively exporting only the named dependencies from MAIN Git commit `f97e1c88b4b3584b5dadf40bdeb7f2a28b3dd5e4`. There are 13 owned source/test files, with 10 changed this round. The prior queue implementation and its two test files remain byte-identical. No main/canon, role/grant/session policy, vault, sister repository, publication or runtime changes were performed.

The source includes the following unqualified implementation:

- Six constant POST routes under `/api/console/triage-command/`: prepare, execute, recover, discover, cancel and acknowledge. The duplicate-aware bounded UTF-8 JSON parser and closed strict request models reject unknown keys, coercion, nonfinite values and disallowed text. Ratify accepts required human claims; not-campus accepts only its reason. Responses expose only the approved command/card/operation/outcome metadata, with discovery capped at 20 and an actual disclosed command cursor. No new URL contains an ID. Fixed errors and no-store/no-referrer headers include the existing 401 path. Purpose auditing occurs before disclosure commit; unavailable misses retain requester/purpose only.
- Stable active-operator ownership and complete current/captured-source privacy predicates, including moved sources, terminal own-action discovery independent of the queue, and conservative refusal for any elevated, missing or shredded source. Authorization describes the SELECT snapshot, not commit serialization. No reports/history/other-actor recovery or revoked associations are granted.
- Private exact-body HMAC binding, explicit NEW versus replay semantics, command/key leases through outer commit, control-fenced rotation/retirement inventory, synthetic restart installation and refusal of a real binding-key provider. There is no automatic key schedule, real custody setup or activation.
- READ COMMITTED outer transactions, control/operator/ordered-clock/slot/command/card locking, association restart before performer execution, exact staging INSERT RETURNING collection and atomic performer/receipt/audit intent. Known prewrite domain refusal has a narrow typed exception; driver/deferred-commit failures remain unknown. Execute observes expiry after the card lock. A late outer commit reports unavailable instead of claiming rollback. Optional performer plumbing preserves existing SQL, payloads and returns when command context is absent; protocol acts alone add an optional random `operator_command_id`.
- A private migration for tenant-scoped command bindings, maps, sources, events, slots, clocks, independent accounting and restore sessions/barriers, with tenant/staging uniqueness before linkage, deferred slot checks, RLS/FORCE/revocation declarations and no grants. These SQL declarations have not been parsed, applied or independently qualified.
- An actual bounded initial-epoch maintenance visitor for binding/map/audit/accounting classes, with a shared 100-group/5000-ms budget, class rotation, due undisclosable-map priority, clock revalidation, retained pre-intention before deletion, completion after commit, completion-ack repair, durable floor advancement before local accounting deletion, and nonrecursive accounting cleanup. Default worker integration is unconfigured. Its command-specific adapter sanitizes errors/counts, preserves committed progress, checks rollback/IDLE, and narrowly rethrows World conditions toward the existing reconnect path. Actual worker/reconnect execution is untested.
- A fictional independently retained SQLite fixture with durable intentions/completions, target deduplication, per-tenant sequence, actual transaction checkpoints, closed record kinds, empty initial checkpoint-0 baseline, pending safety records, initial-epoch gap checking and one supported floor protected against pending operations/safety and incomplete frontiers. This is an initial-epoch fixture, not a successor-lineage or target-ready baseline implementation. Reopen test source is not process-restart evidence.
- `begin_command_restore` with durable exact source/target/checkpoint session identity, external pending-identity reuse before local admission, sorted existing clock locks, session-owned protective barrier IDs and entry time, local reconciling control, initial source coverage and pending protective safety. Old prepared commands cannot execute; old-epoch recovery is conservatively indeterminate. This admission function does not complete restoration.

The principal missing implementation is concrete and blocking: there is no actual r4 `reconcile_retained_deletion`, per-covered-operation reconciliation outcome store, original-clock reconstruction, union-of-pause/entry-freeze reconstruction, successor lineage, versioned target-baseline admission/query, local ready receipt/finalizer, safety-revision revalidation, or exactly-once own-barrier closure. There is no global resume, minimum-deadline shortcut or human execution workaround. Exact hold/pause/exit integration, restore-session accounting cleanup, 24-hour debt routing and automatic key cadence also remain. In particular, CommandService has no retained-store reference: external-only pending restore admission is not yet an effective traffic barrier if local admission aborts. **Do not activate this candidate.** These mechanics could not be completed and responsibly specified within the registered interval; they are not represented by green no-op interfaces.

There is one explicit interface wording deviation for root review: premature acknowledgement returns fixed 409 `Command result is not final.` rather than inaccurately diagnosing body inequality. The adopted mismatch diagnostic remains reserved for actual binding mismatch. The full frozen route/payload/error, optional staging, worker, key and partial-lifecycle contract is in [INTERFACE.md](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/WORK5223/round2/INTERFACE.md).

All 13 registered settings are fictional and UNMEASURED. Source and manifest bind this exact settings record; root owns any separate public register append. No stale register is copied over MAIN.

| Stable consumer | Registered identity | Exact value |
|---|---|---|
| TC-EXEC | PS-106 | 600 seconds |
| TC-BIND | PS-107 | 86400 seconds |
| TC-RECOVER | PS-108 | 604800 seconds |
| TC-AUDIT | PS-109 | 2592000 seconds |
| TC-KEY | PS-110 | 86400 seconds |
| TC-BODY | PS-111 | 16384 bytes |
| TC-SOURCES | PS-112 | 256 |
| TC-PAGE | PS-113 | 20 |
| TC-DB | PS-114 | 1000/4000/5000 milliseconds |
| TC-RETRY | PS-115 | 2/5/15 seconds |
| TC-PURGE | PS-116 | 100 aggregate groups |
| TC-PAUSE | PS-117 | 86400 seconds |
| TC-PURGE-ACCOUNT | PS-118 | 2592000 seconds |

The first tests-first commit is `d96afa7b5fd6a58d77fc5ef653bf38228862ef8c`; retained-clock specification refinement is `1e4bf3447d17dc34e6cdfb3073c7dc43329bb042`, before core implementation `3e099e11f9e1d12ef2b4f8f8054cd820cf12ea09`. Worker tests `d007e07fe0097b7107f8d6c8aafe7cab4e2ec28b` precede worker implementation `3f45387e5ef688941e625bf35b73485e2950f009`. Baseline/safety tests `4a9bee7f5247aa34cfdaf6b003e844f43d09d274` and actual purge tests `eb50b28cdd87feaf157ef3c4f3cfbd82a7c3a760` precede visitor implementation `a05127233e9dfe0b628d93d77e8e260a362c775e`. Restore-admission tests `5ad94284676f91aa41aef15f4ac3296ecebd7f1f` precede admission implementation `e9ccf5feda077b77f5cf7bca696d3f1682021bff`. The complete ordered commit list is [HISTORY.txt](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/WORK5223/round2/HISTORY.txt). Tests-first ordering is provenance, not an executed RED/GREEN claim.

There are 36 new direct test definitions: 23 command tests and 13 retention tests. Source witnesses include strict validation, concurrent prepare/execute, actual deferred-COMMIT rollback, moved-source privacy, actual shred, terminal discovery, exact-body supersession, binding purge, retained floor/safety/checkpoint boundaries and restore admission. None ran. `_now` replacement for expiry/historical preparation, injected driver exceptions, validation-only auth overrides and a partly AST-based worker rethrow assertion are disclosed adapters. Missing imports in this positive export are not causal RED. Qualification must remove or bypass each relevant guard to demonstrate actual causal negatives against PostgreSQL, independently retained SQLite and the real worker path. The complete failure/crash/PITR/lock/budget/key/worker qualification list is [REMAINING.md](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/WORK5223/round2/REMAINING.md). The prior four queue debts remain open: reduced-reader role/TX witness, unshielded selected-shred causality, rank movement and explicit adapter disclosure.

Static checks only: all 12 owned Python files parse as AST; all 13 settings aliases map to PS-106 through PS-118; the three prior queue files are unchanged; `git diff --check` against the prior frozen candidate exits 0; candidate Git status is clean. SQL was not parsed/applied. No runtime, test, import or qualified causal outcome follows from these checks. [STATIC-CHECKS.txt](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/WORK5223/round2/STATIC-CHECKS.txt) records the exact scope.

The positive [MANIFEST.json](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/WORK5223/round2/MANIFEST.json) records all 13 final file SHA256 values, sizes, exact MAIN bases and round2 deltas; [SOURCE-MANIFEST.json](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/WORK5223/round2/SOURCE-MANIFEST.json) records the named unchanged exports. Final test-file SHA256 values are `2cf43d0004dfb301c51fb9f7320d62354ea994fc2bcaabc19076000d37e64237` for `test_triage_commands.py` and `5660b703184447421c073624882dcc97874151cf8f15f7d7fec2301ae2f13cc6` for `test_command_retention.py`.

Patch artifacts are not apply-checked or independently reviewed:

| Artifact | SHA256 |
|---|---|
| [round2.patch](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/WORK5223/round2/round2.patch), against prior queue plus named MAIN dependencies | `cba4daa6122fd4632ccbdfd37a07e54abb2c7c54a757f503bd989b08bce50819` |
| [cumulative.patch](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/WORK5223/round2/cumulative.patch), against exact MAIN positive files | `66ee10c14ca37ad6592e9079006407e9829f11657fd4e0749e20b88e1147ca82` |

The dependency export commits are not a blind cherry-pick recipe onto MAIN. Root must compose only the reviewed positive delta.

Verified authority inputs, with SHA256 labels:

| Input | SHA256 |
|---|---|
| 5223/BRIEF-round2.md | `c5f4f1537dba222c100ed339ffbe47fd8b204c6dfbe07fb9fb57475fbd329d79` |
| WORK5226/round2/FINAL-TEXT.md | `82c24e472074eb2a81ed07d8133a7832f2488e57d01bc7f07e89d7c204e67526` |
| WORK5226/round3/FINAL-TEXT.md | `cf50f61d776f85e21fc5be028551609ec4a851b3783cb513ee00661aef4fd7f0` |
| WORK5226/ROOT-RESTORE-AMENDMENT-r4.md | `bdf842df3e24d275ad8cdcf04e854cb4a6fc1634c4219afe530d16f05ee911fe` |
| 5228/round4/FINAL-TEXT.md | `80314ef65fa45176b8f42a4466bf2378bfeac90ea6be351ddf784ec8eea995f5` |
| WORK5226/PROVISIONAL-SETTINGS-root-2026-10-17.md | `94e05926cfffa74a93ec131d0d2b30b079ae65f3930d1e9b722a2c206287d85f` |

The retained orientation Card constant is `e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a`; the verified Vision SHA256 is `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21`. No fresh independent Card-span extraction is claimed. The settled terminal own-action boundary uses the dated session authority; private provisional ruling 312 is not presented as public MAIN canon.

This is an explicit recorded stop at frozen partial source. Root owns any continuation, independent backend/privacy checker assignment and sole serial runtime qualification. No automatic next phase, frontend integration, source-ready sign, Q/AC5 or Phase 1 verdict is claimed. This report is identical to durable [FINAL-TEXT.md](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/WORK5223/round2/FINAL-TEXT.md).
