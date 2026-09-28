*Landed copy: 13 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# CORE DOOR 4649 — independent partial-core review

**PARTIAL CORE SUPPORTED; COMPLETE UNIT BLOCKED.** I found no new blocking defect in the reviewed current-approval/per-delivery core at `ee64eed10b929eb0dd4154276876b1540dee39ed`. The independent focused run is **red: 18 tests, 15 passing core methods, 3 missing-helper import errors, no skips**. The independent affected regression run passed **283 unique tests in 538.812 seconds**, with no failures, errors or skips. This is not a complete-unit SAFE, operational-upgrade, rollout, AC-2/S2 or evidence-admission verdict. The legacy facility is absent; its development approval is pending. Independent bypass review and the coordinated full oracle remain owed.

This checker authored none of the reviewed source. No source edits, maintenance implementation, retries around the approval rejection, publication, external send, real inventory, ledger promotion or additional agent occurred. Classification: **T2 cliff-adjacent, with T3 send/authority/proof boundaries; fictional local source review and existing ordinary functional witnesses only.** This report is evidence for the accountable hand, not an instruction to land.

## Identity and orientation

- Assigned checkout: `~/.codex/worktrees/platform-landing/Libration AI Platform`.
- Base: `ac26388c7d8173a6d0942dbbfb351a58ace913b3`.
- Restored final branch: `codex/send-type-authority-r2`.
- Final source: `ee64eed10b929eb0dd4154276876b1540dee39ed`.
- Final tracked tree: `a0a547ae0cec67767c6b648228e57d567bb0b508`.
- Tests-only red witness: `7fbe046030163ab9f039d77f51206774204bc3b9`; its sole path difference from base is `packages/spine/tests/test_send_type_authority.py`.
- Original branch `codex/send-type-authority` remains at `1feb333b1ee4de77662d788a01ca6dbd6f883f7d`.

Card first, pins, START_HERE, Codex adapter and applicable handoff laws were read. The four complete assigned plan/review/maker/approval artifacts and only PR-28 in the named presumed-rulings file were read. No forbidden vault, environment-secret, sheet, sealed/founder-lane, dossier or answer-store read was used. The mirror/report-only/walled-writing laws remain binding.

Actual pin output on the assigned checkout, also pasted during review:

```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  1_Vision.md
```

## Blocking incompleteness and approval chronology

**Known P1 completeness blocker:** `packages/spine/notify/legacy_cases.py` and `tools/LEGACY_CASE_AUTHORITY.md` do not exist. Three acceptance tests stop at `ModuleNotFoundError`; neither maintenance concurrency schedule reaches its body. Current code deliberately refuses approved/dispatched legacy records without a persisted case. It does not provide an operational upgrade path for those records. The source review does not manufacture that missing implementation or establish any maintenance lock/eligibility/idempotence guarantee.

The prior proposed helper was rejected by automatic approval review. Exact recorded reason:

> Adds a persistent maintenance API that can mint dispatch-authorizing case tokens for legacy approvals and takes database-wide EXCLUSIVE locks; the transcript lacks trusted user authorization for this security-sensitive capability and blast radius.

PR-28 was the parent's presumed engineering choice, not the founder's explicit development authorization. The approval proposal remains a proposal; user decision is pending. The initially proposed SHARE ROW EXCLUSIVE protocol admitted the approval's ROW SHARE, allowing the documented notice-row/lock-upgrade wait cycle. The revised EXCLUSIVE notices→EXCLUSIVE tokens protocol was proposed, then rejected before implementation. Neither is runtime-proven here. No helper creation, retry, alternate route or substitute recommendation occurred. The three failing tests remain named and fully discovered below.

The proposal's full eligibility matrix, inverse-order schedule, revoked/deleted-history treatment and frozen-held compatibility remain unimplemented/unproven. A future decision must not be inferred from this core review. This report does not ask to operate the proposal.

## Complete source review

I read all four changed production modules in full (`compose.py`, `token.py`, `dispatch.py`, `send.py`), the entire new test file, all seven existing test diffs, and the architecture-map diff. I followed the production console approval, worker arm/dispatch, C1b/C1c confession and lifecycle ending callers. Relevant existing schema constraints were read for immutable approval, live-token uniqueness, delivery state/tenant ownership and signed-content immutability. Exactly 13 paths differ: those four modules, the new test module, `ARCHITECTURE_MAP.md`, and the seven fixture modules listed below. No migration, worker or API source changed.

1. **Approval→beat and C1b/C1c.** `compose.py:572,783,874` issues a real case after the approved-state CAS within the same existing transaction as the immutable approval and `notice.approved` staging. `issue_token` does not commit independently. Failure in issuance or staging rolls back the approval, case, state and event together; the focused tests independently demonstrate both orders of failure. The C1b outer transaction contains its nested approval; its residue assertions pass. A case on C1b alone does not arm a correction. The worker's existing harm-correction exclusion remains, and C1c still supplies its separate expiry/outbox act. Actual console login→approval→whole beat is tested with the minted case, exact signed body and recipients.

2. **Persisted selection and typed pass.** `token.py:394` selects a persisted live case for the actual approval or revalidates an explicit expected token ID. It calls the real `load_token` producer, including immutable digest/tagged-union checks; it validates tenant/approval/case kind and rejects revoked or incoherent authority. Expected-ID validation never silently chooses another token. `lock=True` requires an expected ID; there is no implicit issue in any loader. `AuthorityRefused` is translated to `EpochStale` at dispatch/send boundaries without a broad database-exception catch. `case_witness` serializes identity/approval/kind/digest; the actual typed object stays in the local pass.

3. **Initial fence and recovery continuity.** `dispatch.py:255,265,770` retains the full live-token-list epoch and adds the case witness. Its SQL fence independently validates the persisted expected case, tenant, approval, kind, null policy, unrevoked status and digest against the immutable approval/loaded value, alongside existing notice/snapshot/release/freeze/lease predicates. `WireAuthorization` carries the actual loaded case to `run_send`; old callers keep the default dictionary return. `send.py:557–767` carries it across executed→projection creation without a new loader between those two durable stages. Revocation immediately after execution leaves recoverable dispatching/queued records and prevents adapter calls. Existing crash windows are not cured or hidden.

4. **Every delivery uses the same pass.** `send.py:166,839,1061` requires a loaded case before a sending mutation. Each item enters a short transaction in notice→expected-token→delivery order: locks the owning notice, checks its persisted card plus approval's card, lawful dispatching/notice_active phase and same approval; locks/reloads the expected token and compares its witness; then CASes the owning tenant/delivery/notice/channel/queued/due-time row with the existing statement-local freeze predicates. The seal uses the persisted owning card and is written only after a successful rowcount-one move. Notice and token NO KEY UPDATE locks conflict with revocation/ending updates. There is no later card lock in this path. Wrong subject/card and both existing two-connection winner schedules pass independently. Mid-pass rotation refuses the next item; a fresh resume may deliberately adopt a valid replacement.

5. **Connection and provider boundary.** The autocommit/IDLE/READ COMMITTED contract is checked before the internal transaction. Existing named artifact refusals occur in their established order before that guard, which preserves the two diagnostics broken during the maker's initial regression. `_move` returns only after commit; then the fake adapter is called. Revocation or ending that wins the item authorization prevents that call. A send already committed may still call its adapter after a later revocation. This is not atomicity between PostgreSQL and a provider. Consent, cap and expiry retain their existing per-pass timing; the new notice/token locks do not fence them per item.

6. **Truthful outcomes and fresh recovery passes.** Accept/refusal/ambiguity/callback paths retain their prior behavior and do not require fresh authority to record a result for bytes already handed off. `resume_send`/`release_deferred` receive a freshly selected valid case at the beginning of a new pass and then share the same drive. Release's expected authority refusal is recorded on the queued records/event; no general error is turned into success. Existing deferred/signed/frozen cohort checks remain. Revalidation uses the immutable approval and its held snapshot; it does not substitute the newest graph/audience for the signed held cohort. This compatibility is a property of existing core paths, not a claim that absent legacy maintenance can classify or repair them.

7. **Durable old/malformed epoch refusal.** `dispatch.py:770–827,1082` places canonical comparison inside the `EpochStale` release path. The autocommit release preserves tenant, actual claimant and `state='claimed'` guards. An old/malformed case epoch releases its own claim durably; another claimant's row and already-executed state cannot be rewound. Both existing focused guards passed. Non-notice/invalid ownership checks retain their own refusal behavior; no claim is made that arbitrary programming exceptions are converted into epoch releases.

No new source-blocking finding was established in this scoped core review. This is not a separate security/bypass assessment, proof of all possible schedules or authority to erase previously recorded debts.

## Fixtures and old negatives

Five old fixture issuers now read the case produced by the real approval writer. The dummy epoch-hold/Q34–35 inserts now read and assert that real case. Historical tokenless fixtures explicitly model the old approval writer instead of deleting a production-issued token. No prior assertion was removed or changed: I compared AST multisets including both assertion calls and Python `assert` nodes in all seven files. The preliminary call-only count of 51 in `test_notify_dispatch.py` excluded one bare assert; the complete count below is 52, agreeing with the maker.

| Fixture module | Base assertions | Final assertions | Missing or changed |
|---|---:|---:|---:|
| `test_confession.py` | 248 | 248 | 0 |
| `test_console_approve.py` | 50 | 50 | 0 |
| `test_epoch_hold.py` | 29 | 31 | 0 |
| `test_notify_dispatch.py` | 52 | 52 | 0 |
| `test_q34_q35.py` | 10 | 11 | 0 |
| `test_walk_join.py` | 19 | 19 | 0 |
| `test_walking_skeleton.py` | 20 | 20 | 0 |

`test_notify_token.py` has identical base/final Git blob `a8ea183e7a0c466ccfe4490525377f4a1bd2a537`; its 20 existing low-level tests are included in the independent regression run. The nonexistent-approval negative, addition-policy-versus-case distinction, signed-content refusals, held/frozen semantics, recipients, quiet/fallback, lifecycle and callback assertions remain. No skip or test rename was used to get the focused result.

## Independent execution

The scratchpad runner logs source SHA, full discovered IDs, runtime/start/end, unittest output, exact result counts and cleanup. It asserts `SPINE_TEST_WORKER=4649`, `PYTHONDONTWRITEBYTECODE=1`, and the exact owned container name before running. A `try/finally` cleanup is registered before loading/running test fixtures; the new class also registers its resources before acquisition. The unchanged older regression fixtures manage their own child processes.

Common command form, with the assigned checkout as tool workdir:

```sh
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4649 /opt/homebrew/bin/python3 '<scratchpad>/send-type-core-door-runner-4649.py' <module arguments> > '<scratchpad>/send-type-core-door-<run>-4649.log' 2>&1
```

`<scratchpad>` expands to this report's parent directory's parent. The exact runner and raw logs are retained alongside this report and embedded below. Absolute `git -C` was used for the clean detached witness and restoring `codex/send-type-authority-r2`; no source patch/rebase/amend/reset was used.

| Independent run | Exact source | Result | Exit |
|---|---|---|---:|
| Committed red, complete focused module | `7fbe046030163ab9f039d77f51206774204bc3b9` | 5 tests, 15.779s; 5 failures, 0 errors, 0 skips | 1 |
| Final, complete focused module | `ee64eed10b929eb0dd4154276876b1540dee39ed` | 18 tests, 15.934s; 15 pass, 0 failures, 3 errors, 0 skips | 1 |
| Affected regressions, single union | `ee64eed10b929eb0dd4154276876b1540dee39ed` | 283 tests, 538.812s; 0 failures/errors/skips | 0 |

The red discovers exactly five new tests, not imported sibling classes. All five fail meaningfully: public approval made zero cases; missing case, old epoch, revocation after execution and revocation after the first adapter call did not raise `EpochStale`. This is a behavioral red, not an import/dependency failure.

The final focused discovers exactly 18 unique methods. Its three errors are:

- `test_legacy_materialization_dry_run_idempotence_and_revoked_history`, line 214.
- `test_legacy_materialization_waits_for_history_then_observes_revocation`, line 236.
- `test_maintenance_does_not_deadlock_an_approval_holding_notice_lock`, line 265.

Each is `ModuleNotFoundError: No module named 'packages.spine.notify.legacy_cases'`. The test bodies beyond those imports did not execute. Every other method in the complete focused output passed: approval→beat, legacy absence refusal, revocation before/within delivery loop, explicit replacement on fresh resume, policy-not-case, old/malformed epoch release and claimant/executed protection, ownership refusals, both real two-connection authority winner schedules, issuance/staging rollback and C1b atomic/unarmed behavior. All adapters were fake.

The regression union contains all 16 modules from the maker's initially failing run and all 15 from its final narrower run, deduplicated to 24 modules and 283 unique discovered IDs. It independently rechecks both original refusal-ordering failures. No totals from overlapping runs are added. Exact module arguments and measured discovery counts:

- `packages.spine.tests.test_notify_token` — 20.
- `packages.spine.tests.test_notify_compose` — 21.
- `packages.spine.tests.test_console_approve` — 11.
- `packages.spine.tests.test_notify_dispatch` — 17.
- `packages.spine.tests.test_send_worker` — 20.
- `packages.spine.tests.test_send_deferral` — 6.
- `packages.spine.tests.test_epoch_hold` — 10.
- `packages.spine.tests.test_q34_q35` — 2.
- `packages.spine.tests.test_send_policy` — 10.
- `packages.spine.tests.test_send_classes` — 1.
- `packages.spine.tests.test_confession` — 53.
- `packages.spine.tests.test_lifecycle` — 35.
- `packages.spine.tests.test_worker_seams` — 18.
- `packages.spine.tests.test_drain_worker` — 14.
- `packages.spine.tests.test_walk_join` — 1.
- `packages.spine.tests.test_walking_skeleton` — 5.
- `packages.spine.tests.test_journey_2_operator_accepts` — 1.
- `packages.spine.tests.test_journey_3_recipient_guided` — 1.
- `packages.spine.tests.test_journey_4_maintainer_recovers` — 1.
- `packages.spine.tests.test_journey_5_verifier_establishes` — 1.
- `packages.spine.tests.test_proof_export` — 2.
- `packages.spine.tests.test_cascade_wire` — 11.
- `packages.spine.tests.test_cascade_cancel` — 20.
- `packages.spine.tests.test_consent_carveout` — 2.

## Preserved maker failure qualifications (not independent measurements)

The maker report is preserved unchanged. Its original run chronology is copied below as attributed history; it is not substituted for this checker's measurements. The imported-sibling discovery problem, shared-fixture leftover notice, refusal-ordering regressions, random fixture identifier caught by the person-data guard and missing-helper errors all remain on the record.

| Log basename | Actual result | Interpretation |
|---|---|---|
| `send-type-4648-red.log` | 25 tests, 30.817s, 5 failures | Initial loader accidentally discovered 20 imported sibling tests plus the five new tests; all five new witnesses failed meaningfully. Changed import to the fixture module to isolate discovery. |
| `send-type-4648-red-focused.log` | 5 tests, 15.646s, 5 failures | Unchanged product base: public approval minted zero cases; no-case send, revocation before/within drive, and old-epoch release lacked the required behavior. Committed red. |
| `send-type-4648-core.log` | 5 tests, 15.428s, 1 failure | Four core negatives passed. Whole beat also sent a prior test's valid leftover notice (4 calls versus expected 2). Added own-class cleanup revoking prior fixture authorities; did not relax expected calls. |
| `send-type-4648-maintenance-red.log` | 10 tests, 15.642s, 3 errors | Seven core/rollback/policy tests passed; three helper imports failed. Preserved witness-only checkpoint. |
| `send-type-4648-regression.log` | 244 tests, 456.230s, 2 failures | Initial 16-module regression caught changed refusal ordering: missing approval component lost its named diagnostic, and the connection guard hid the pre-existing signed-content belt refusal. Both fixed in production ordering; no old assertions changed. |
| `send-type-4648-focus-expanded.log` | 18 tests, 16.009s, 4 errors | Three absent-helper errors plus a random fixture graph ID resembling a phone number. Changed generated fixture suffixes to alphabetic characters, preserving the person-data guard. |
| `send-type-4648-final-tests.log` — FOCUS | 18 tests, 16.114s, 3 errors | All 15 core witnesses passed; only the three blocked-helper imports failed. |
| same log — REGRESSIONS | 157 tests, 294.708s, OK | Corrected source: affected send/dispatch/hold/confession and relevant journey/export/cascade/consent regressions passed. |
| `send-type-4648-final-focus-r2.log` | 18 tests, 16.440s, 3 errors | Exact final replacement checkpoint, including added C1b approval/token/event residue assertions. All 15 core witnesses pass; exactly three `ModuleNotFoundError` errors for `packages.spine.notify.legacy_cases`. |


The initial 244-test run's two failures were actual changed refusal ordering, repaired in production without weakening old assertions. The four-error expanded focus included a generated graph ID resembling a phone number; the fixture changed to alphabetic suffixes while retaining the person-data guard. The three persistent helper errors are still real, not environmental could-not-judge or accepted passes.

The original metadata check failed check 3 because the next three commits placed trailers in separate paragraphs; Git parsed only Co-Authored-By. Checks 1/2/4/5 passed. Parent authorized a fresh metadata-only replay without rewriting/deleting original commits/branches. This prior failure is not erased by the independent final pass below.

## Independent replay and mechanical checks

Each preserved original commit exists. I compared full corresponding trees and author name/email/date, without reproducing author identity in this report. All four trees and original author/date fields match. The preserved original branch still names its original final SHA.

| Original | Replay | Equal tree |
|---|---|---|
| `43d673d44846171663d32a7a06ffdceae6154284` | `7fbe046030163ab9f039d77f51206774204bc3b9` | `f9911a76c5a37e9989dffa6de5f78bfd3a1bfa34` |
| `eee9ff1deeb338ccdab675e657f185bbf46a7f5a` | `a044c9bb0465a61394943a64eea8b8f604d3f789` | `fd61d010f8a5ceb9a321b8464ed540c5ec5175d6` |
| `e173040592782d658b84b4510d1b424a5bddbd9f` | `f1eb382f4f6f1d672a13c60f766d782681608f58` | `ccf621de67e75ed0ee76f27d192e41157b531061` |
| `1feb333b1ee4de77662d788a01ca6dbd6f883f7d` | `ee64eed10b929eb0dd4154276876b1540dee39ed` | `a0a547ae0cec67767c6b648228e57d567bb0b508` |

Independent exact checks used the assigned checkout and `PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3`:

- `evals/check_landing.py --base ac26388c7d8173a6d0942dbbfb351a58ace913b3 --head ee64eed10b929eb0dd4154276876b1540dee39ed`: exit 0; all five checks pass (sealed set, append-only, trailers, digests, person-data), no could-not-judge. These checks parse declarations; they do not confer the pending maintenance approval or complete-unit signoff.
- `tools/archmap.py --check`: exit 0, architecture map byte-equal to regeneration.
- `git -C <assigned-checkout> diff --check ac26388c7d8173a6d0942dbbfb351a58ace913b3..ee64eed10b929eb0dd4154276876b1540dee39ed`: exit 0, no output.

## Platform limits and resource closure

Measured local runtime: Python 3.14.3 on Darwin arm64; Docker client/server 29.8.0, server linux/arm64. Owned DB image: `pgvector/pgvector:pg18`, image ID `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`. Existing worker reconnect regressions stop/restart only worker4649 and reap their existing child worker processes; existing local fake service/TSA tests are retained regression behavior, not a new security/cryptographic probe. No sibling worker or real provider was touched. No full oracle or live operational/production proof was run.

The Starlette/httpx deprecation warning is preserved in the raw logs and did not skip the tests. Existing worker tests intentionally report unconfigured external-understanding/anchoring modes in some cases. No packages were installed to change either condition. These are local in-process/fake-adapter tests and selected database schedules, not proof of all interleavings, provider atomicity, live upgrade compatibility or complete matrices.

All three runs completed their owned cleanup. Final worker4649 absence, clean assigned branch/source, preserved original branch and helper/doc absence were independently rechecked after the regression process exited. Commands set `PYTHONDONTWRITEBYTECODE`; some unchanged tests construct reduced subprocess environments, so this is not a machine-wide bytecode audit. Reports/logs live only in the assigned scratchpad. No E* admission, ledger/state instrument change, canon edit, real inventory, cost estimate or runtime firing was performed.

**Explicit stop and handback:** the authorized independent partial-core review is complete. No next runtime firing or helper implementation is armed. Complete-unit review remains blocked on the pending development decision and missing acceptance work; separate bypass review and coordinated full-suite/CI evidence remain owed. Existing G-A2-a/G-1/D10 artifact-binding, G-A2-c matrices, G-A2-d policy floors, addition-policy production integration and crash/retry/reaping/ambiguity debts are not discharged here.

## Exact checker outputs

The full logs below are preserved without filtering test discoveries, failures, errors or warnings. Companion machine-readable replay and assertion-preservation records and the runner are included after them.

### red

```text
SOURCE 7fbe046030163ab9f039d77f51206774204bc3b9
RUNTIME 3.14.3 (main, Feb  3 2026, 15:32:20) [Clang 17.0.0 (clang-1700.6.3.2)] START 2026-09-28T00:41:28.833840+00:00
~/Library/Python/3.14/lib/python/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  from starlette.testclient import TestClient as TestClient  # noqa
DISCOVERY ["packages.spine.tests.test_send_type_authority.CaseAuthority.test_known_legacy_absence_refuses_before_claim_or_delivery", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_old_pinned_epoch_refuses_and_releases_durably", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_public_approval_then_beat_uses_the_persisted_case", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_revocation_after_executed_preserves_recoverable_queued_rows", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_revocation_after_first_call_stops_remaining_items_and_allows_outcome"]
test_known_legacy_absence_refuses_before_claim_or_delivery (packages.spine.tests.test_send_type_authority.CaseAuthority.test_known_legacy_absence_refuses_before_claim_or_delivery) ... FAIL
test_old_pinned_epoch_refuses_and_releases_durably (packages.spine.tests.test_send_type_authority.CaseAuthority.test_old_pinned_epoch_refuses_and_releases_durably) ... FAIL
test_public_approval_then_beat_uses_the_persisted_case (packages.spine.tests.test_send_type_authority.CaseAuthority.test_public_approval_then_beat_uses_the_persisted_case) ... FAIL
test_revocation_after_executed_preserves_recoverable_queued_rows (packages.spine.tests.test_send_type_authority.CaseAuthority.test_revocation_after_executed_preserves_recoverable_queued_rows) ... FAIL
test_revocation_after_first_call_stops_remaining_items_and_allows_outcome (packages.spine.tests.test_send_type_authority.CaseAuthority.test_revocation_after_first_call_stops_remaining_items_and_allows_outcome) ... FAIL

======================================================================
FAIL: test_known_legacy_absence_refuses_before_claim_or_delivery (packages.spine.tests.test_send_type_authority.CaseAuthority.test_known_legacy_absence_refuses_before_claim_or_delivery)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_send_type_authority.py", line 137, in test_known_legacy_absence_refuses_before_claim_or_delivery
    with self.assertRaises(dispatch.EpochStale):
         ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^
AssertionError: EpochStale not raised

======================================================================
FAIL: test_old_pinned_epoch_refuses_and_releases_durably (packages.spine.tests.test_send_type_authority.CaseAuthority.test_old_pinned_epoch_refuses_and_releases_durably)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_send_type_authority.py", line 196, in test_old_pinned_epoch_refuses_and_releases_durably
    with self.assertRaises(dispatch.EpochStale):
         ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^
AssertionError: EpochStale not raised

======================================================================
FAIL: test_public_approval_then_beat_uses_the_persisted_case (packages.spine.tests.test_send_type_authority.CaseAuthority.test_public_approval_then_beat_uses_the_persisted_case)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_send_type_authority.py", line 119, in test_public_approval_then_beat_uses_the_persisted_case
    self.assertEqual(len(rows), 1, "the real approval writer minted no case authority")
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 0 != 1 : the real approval writer minted no case authority

======================================================================
FAIL: test_revocation_after_executed_preserves_recoverable_queued_rows (packages.spine.tests.test_send_type_authority.CaseAuthority.test_revocation_after_executed_preserves_recoverable_queued_rows)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_send_type_authority.py", line 179, in test_revocation_after_executed_preserves_recoverable_queued_rows
    with self.assertRaises(dispatch.EpochStale):
         ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^
AssertionError: EpochStale not raised

======================================================================
FAIL: test_revocation_after_first_call_stops_remaining_items_and_allows_outcome (packages.spine.tests.test_send_type_authority.CaseAuthority.test_revocation_after_first_call_stops_remaining_items_and_allows_outcome)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_send_type_authority.py", line 157, in test_revocation_after_first_call_stops_remaining_items_and_allows_outcome
    with self.assertRaises(dispatch.EpochStale):
         ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^
AssertionError: EpochStale not raised

----------------------------------------------------------------------
Ran 5 tests in 15.779s

FAILED (failures=5)
RESULT {"tests": 5, "failures": 5, "errors": 0, "skipped": 0, "failing_ids": ["packages.spine.tests.test_send_type_authority.CaseAuthority.test_known_legacy_absence_refuses_before_claim_or_delivery", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_old_pinned_epoch_refuses_and_releases_durably", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_public_approval_then_beat_uses_the_persisted_case", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_revocation_after_executed_preserves_recoverable_queued_rows", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_revocation_after_first_call_stops_remaining_items_and_allows_outcome"], "error_ids": []}
OWNED CLEANUP completed spine-intake-test-pg-4649
END 2026-09-28T00:41:45.145760+00:00

```

### focused

```text
SOURCE ee64eed10b929eb0dd4154276876b1540dee39ed
RUNTIME 3.14.3 (main, Feb  3 2026, 15:32:20) [Clang 17.0.0 (clang-1700.6.3.2)] START 2026-09-28T00:42:17.371302+00:00
~/Library/Python/3.14/lib/python/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  from starlette.testclient import TestClient as TestClient  # noqa
DISCOVERY ["packages.spine.tests.test_send_type_authority.CaseAuthority.test_case_revocation_is_not_masked_by_policy_and_release_records_refusal", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_confession_issuance_is_atomic_and_its_case_does_not_arm_c1b", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_issuance_failure_rolls_back_approval_and_seal", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_known_legacy_absence_refuses_before_claim_or_delivery", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_legacy_materialization_dry_run_idempotence_and_revoked_history", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_legacy_materialization_waits_for_history_then_observes_revocation", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_maintenance_does_not_deadlock_an_approval_holding_notice_lock", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_malformed_case_epoch_releases_its_own_claim", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_mid_pass_rotation_never_silently_selects_the_replacement", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_notice_end_wins_while_a_send_waits_for_its_notice_lock", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_old_epoch_release_preserves_other_claimant_and_executed_state", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_old_pinned_epoch_refuses_and_releases_durably", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_public_approval_then_beat_uses_the_persisted_case", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_revocation_after_executed_preserves_recoverable_queued_rows", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_revocation_after_first_call_stops_remaining_items_and_allows_outcome", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_revocation_wins_while_a_send_waits_for_its_expected_token_lock", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_staging_failure_rolls_back_new_approval_and_case", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_wrong_card_and_delivery_subject_refuse_without_sending_seal"]
test_case_revocation_is_not_masked_by_policy_and_release_records_refusal (packages.spine.tests.test_send_type_authority.CaseAuthority.test_case_revocation_is_not_masked_by_policy_and_release_records_refusal) ... ok
test_confession_issuance_is_atomic_and_its_case_does_not_arm_c1b (packages.spine.tests.test_send_type_authority.CaseAuthority.test_confession_issuance_is_atomic_and_its_case_does_not_arm_c1b) ... ok
test_issuance_failure_rolls_back_approval_and_seal (packages.spine.tests.test_send_type_authority.CaseAuthority.test_issuance_failure_rolls_back_approval_and_seal) ... ok
test_known_legacy_absence_refuses_before_claim_or_delivery (packages.spine.tests.test_send_type_authority.CaseAuthority.test_known_legacy_absence_refuses_before_claim_or_delivery) ... ok
test_legacy_materialization_dry_run_idempotence_and_revoked_history (packages.spine.tests.test_send_type_authority.CaseAuthority.test_legacy_materialization_dry_run_idempotence_and_revoked_history) ... ERROR
test_legacy_materialization_waits_for_history_then_observes_revocation (packages.spine.tests.test_send_type_authority.CaseAuthority.test_legacy_materialization_waits_for_history_then_observes_revocation) ... ERROR
test_maintenance_does_not_deadlock_an_approval_holding_notice_lock (packages.spine.tests.test_send_type_authority.CaseAuthority.test_maintenance_does_not_deadlock_an_approval_holding_notice_lock) ... ERROR
test_malformed_case_epoch_releases_its_own_claim (packages.spine.tests.test_send_type_authority.CaseAuthority.test_malformed_case_epoch_releases_its_own_claim) ... ok
test_mid_pass_rotation_never_silently_selects_the_replacement (packages.spine.tests.test_send_type_authority.CaseAuthority.test_mid_pass_rotation_never_silently_selects_the_replacement) ... ok
test_notice_end_wins_while_a_send_waits_for_its_notice_lock (packages.spine.tests.test_send_type_authority.CaseAuthority.test_notice_end_wins_while_a_send_waits_for_its_notice_lock) ... ok
test_old_epoch_release_preserves_other_claimant_and_executed_state (packages.spine.tests.test_send_type_authority.CaseAuthority.test_old_epoch_release_preserves_other_claimant_and_executed_state) ... ok
test_old_pinned_epoch_refuses_and_releases_durably (packages.spine.tests.test_send_type_authority.CaseAuthority.test_old_pinned_epoch_refuses_and_releases_durably) ... ok
test_public_approval_then_beat_uses_the_persisted_case (packages.spine.tests.test_send_type_authority.CaseAuthority.test_public_approval_then_beat_uses_the_persisted_case) ... ok
test_revocation_after_executed_preserves_recoverable_queued_rows (packages.spine.tests.test_send_type_authority.CaseAuthority.test_revocation_after_executed_preserves_recoverable_queued_rows) ... ok
test_revocation_after_first_call_stops_remaining_items_and_allows_outcome (packages.spine.tests.test_send_type_authority.CaseAuthority.test_revocation_after_first_call_stops_remaining_items_and_allows_outcome) ... ok
test_revocation_wins_while_a_send_waits_for_its_expected_token_lock (packages.spine.tests.test_send_type_authority.CaseAuthority.test_revocation_wins_while_a_send_waits_for_its_expected_token_lock) ... ok
test_staging_failure_rolls_back_new_approval_and_case (packages.spine.tests.test_send_type_authority.CaseAuthority.test_staging_failure_rolls_back_new_approval_and_case) ... ok
test_wrong_card_and_delivery_subject_refuse_without_sending_seal (packages.spine.tests.test_send_type_authority.CaseAuthority.test_wrong_card_and_delivery_subject_refuse_without_sending_seal) ... ok

======================================================================
ERROR: test_legacy_materialization_dry_run_idempotence_and_revoked_history (packages.spine.tests.test_send_type_authority.CaseAuthority.test_legacy_materialization_dry_run_idempotence_and_revoked_history)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_send_type_authority.py", line 214, in test_legacy_materialization_dry_run_idempotence_and_revoked_history
    from packages.spine.notify.legacy_cases import materialize_legacy_cases
ModuleNotFoundError: No module named 'packages.spine.notify.legacy_cases'

======================================================================
ERROR: test_legacy_materialization_waits_for_history_then_observes_revocation (packages.spine.tests.test_send_type_authority.CaseAuthority.test_legacy_materialization_waits_for_history_then_observes_revocation)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_send_type_authority.py", line 236, in test_legacy_materialization_waits_for_history_then_observes_revocation
    from packages.spine.notify.legacy_cases import materialize_legacy_cases
ModuleNotFoundError: No module named 'packages.spine.notify.legacy_cases'

======================================================================
ERROR: test_maintenance_does_not_deadlock_an_approval_holding_notice_lock (packages.spine.tests.test_send_type_authority.CaseAuthority.test_maintenance_does_not_deadlock_an_approval_holding_notice_lock)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_send_type_authority.py", line 265, in test_maintenance_does_not_deadlock_an_approval_holding_notice_lock
    from packages.spine.notify.legacy_cases import materialize_legacy_cases
ModuleNotFoundError: No module named 'packages.spine.notify.legacy_cases'

----------------------------------------------------------------------
Ran 18 tests in 15.934s

FAILED (errors=3)
RESULT {"tests": 18, "failures": 0, "errors": 3, "skipped": 0, "failing_ids": [], "error_ids": ["packages.spine.tests.test_send_type_authority.CaseAuthority.test_legacy_materialization_dry_run_idempotence_and_revoked_history", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_legacy_materialization_waits_for_history_then_observes_revocation", "packages.spine.tests.test_send_type_authority.CaseAuthority.test_maintenance_does_not_deadlock_an_approval_holding_notice_lock"]}
OWNED CLEANUP completed spine-intake-test-pg-4649
END 2026-09-28T00:42:33.810971+00:00

```

### regressions

```text
SOURCE ee64eed10b929eb0dd4154276876b1540dee39ed
RUNTIME 3.14.3 (main, Feb  3 2026, 15:32:20) [Clang 17.0.0 (clang-1700.6.3.2)] START 2026-09-28T00:43:14.258547+00:00
DISCOVERY ["packages.spine.tests.test_notify_token.TypeLock.test_AN_ADDITION_POLICY_CARRIES_WHAT_THE_HUMAN_SIGNED", "packages.spine.tests.test_notify_token.TypeLock.test_AN_EMPTY_DIGEST_BINDS_NOTHING_AND_IS_REFUSED", "packages.spine.tests.test_notify_token.TypeLock.test_A_DRIFTED_TOKEN_DIGEST_IS_REFUSED_AGAINST_THE_SEALED_ROW", "packages.spine.tests.test_notify_token.TypeLock.test_A_POLICY_CANNOT_NAME_A_HUMAN_WHO_DID_NOT_APPROVE", "packages.spine.tests.test_notify_token.TypeLock.test_A_REVOKED_TOKEN_DOES_NOT_LOAD", "packages.spine.tests.test_notify_token.TypeLock.test_A_TOKEN_CANNOT_BE_BUILT_BY_AN_ORDINARY_CALLER", "packages.spine.tests.test_notify_token.TypeLock.test_A_TOKEN_CANNOT_BE_ISSUED_BESIDE_AN_APPROVAL", "packages.spine.tests.test_notify_token.TypeLock.test_A_TOKEN_CANNOT_BE_RE_KEYED_BY_dataclasses_replace", "packages.spine.tests.test_notify_token.TypeLock.test_A_TOKEN_COMES_FROM_A_PERSISTED_ROW", "packages.spine.tests.test_notify_token.TypeLock.test_ONE_LIVE_TOKEN_PER_AUTHORIZATION", "packages.spine.tests.test_notify_token.TypeLock.test_THE_COMMITMENT_BINDS_ALL_FOUR_SNAPSHOT_COLUMNS", "packages.spine.tests.test_notify_token.TypeLock.test_THE_COMMITMENT_HAS_A_PINNED_BYTE_VECTOR", "packages.spine.tests.test_notify_token.TypeLock.test_THE_DIGEST_IS_THE_APPROVALS_OWN_AND_ROUND_TRIPS", "packages.spine.tests.test_notify_token.TypeLock.test_THE_ENCODING_CANNOT_COLLIDE_ACROSS_FIELD_BOUNDARIES", "packages.spine.tests.test_notify_token.TypeLock.test_THE_POLICY_TOKEN_NEVER_CARRIES_THE_FROZEN_SET_DIGEST", "packages.spine.tests.test_notify_token.TypeLock.test_THE_SNAPSHOT_COMMITMENT_HAS_A_PINNED_BYTE_VECTOR", "packages.spine.tests.test_notify_token.TypeLock.test_THE_TENANCY_GUARD_RUNS_ON_EVERY_ENTRY_POINT", "packages.spine.tests.test_notify_token.TypeLock.test_THE_UNION_IS_ENFORCED_AT_CONSTRUCTION_NOT_ONLY_IN_THE_DB", "packages.spine.tests.test_notify_token.TypeLock.test_THE_UNION_IS_ENFORCED_BY_THE_TYPE_ITSELF", "packages.spine.tests.test_notify_token.TypeLock.test_WHAT_THE_HUMAN_SIGNED_CANNOT_BE_REWRITTEN", "packages.spine.tests.test_notify_compose.Composition.test_AN_APPROVAL_CARRIES_A_RECORDED_REASON", "packages.spine.tests.test_notify_compose.Composition.test_AN_APPROVAL_SIGNED_BY_NOBODY_IS_REFUSED", "packages.spine.tests.test_notify_compose.Composition.test_AN_AUDIENCE_OF_EXACTLY_K_IS_NOT_ENUMERATED", "packages.spine.tests.test_notify_compose.Composition.test_A_CONFESSION_ONLY_CARD_CANNOT_BE_DRAFTED_AGAINST_ORDINARILY", "packages.spine.tests.test_notify_compose.Composition.test_A_FAILED_CEREMONY_SEALS_NO_APPROVAL", "packages.spine.tests.test_notify_compose.Composition.test_A_NOTICE_CANNOT_BE_DRAFTED_AGAINST_AN_UNASSESSED_CARD", "packages.spine.tests.test_notify_compose.Composition.test_A_NOTICE_IN_FLIGHT_CANNOT_BE_RE_APPROVED", "packages.spine.tests.test_notify_compose.Composition.test_THE_ARTIFACT_HOLDS_NO_PERSON_INLINE_BEYOND_THE_SAMPLE", "packages.spine.tests.test_notify_compose.Composition.test_THE_HARM_CORRECTION_SAFETY_FLOOR_RIDES_THE_CONSTRUCTOR", "packages.spine.tests.test_notify_compose.Composition.test_THE_K_FLOOR_COUNTS_PEOPLE_NOT_REASONS", "packages.spine.tests.test_notify_compose.Composition.test_THE_NOTICE_CANNOT_FLY_WITHOUT_ITS_APPROVAL", "packages.spine.tests.test_notify_compose.Composition.test_THE_SAMPLE_IS_BY_PERSON_NOT_BY_REASON", "packages.spine.tests.test_notify_compose.Composition.test_THE_SAMPLE_IS_K_THRESHOLDED_AND_DETERMINISTIC", "packages.spine.tests.test_notify_compose.Composition.test_THE_TENANCY_GUARD_RUNS_ON_EVERY_ENTRY_POINT", "packages.spine.tests.test_notify_compose.Composition.test_an_APPROVE_racing_a_REJECT_on_one_draft_does_not_DEADLOCK", "packages.spine.tests.test_notify_compose.TheSignedContent.test_CONTENT_is_SEALED_after_approval_column_by_column", "packages.spine.tests.test_notify_compose.TheSignedContent.test_EVERY_content_field_moves_the_hash", "packages.spine.tests.test_notify_compose.TheSignedContent.test_a_notice_with_NO_selection_cannot_be_APPROVED", "packages.spine.tests.test_notify_compose.TheSignedContent.test_the_APPROVAL_POINTER_is_sealed_too", "packages.spine.tests.test_notify_compose.TheSignedContent.test_the_APPROVAL_binds_selection_line_and_RENDERED_body", "packages.spine.tests.test_notify_compose.TheSignedContent.test_the_trigger_says_WHY_in_the_catalog", "packages.spine.tests.test_console_approve.ApproveRoute.test_NO_SESSION_refuses_401_and_A_MACHINE_CANNOT_APPROVE", "packages.spine.tests.test_console_approve.ApproveRoute.test_a_BLANK_reason_refuses_422", "packages.spine.tests.test_console_approve.ApproveRoute.test_a_MISSING_or_CROSS_TENANT_notice_is_the_FLAT_404", "packages.spine.tests.test_console_approve.ApproveRoute.test_a_NON_APPROVABLE_state_refuses_409_and_never_RE_SIGNS", "packages.spine.tests.test_console_approve.ApproveRoute.test_a_body_that_NAMES_AN_APPROVER_is_REFUSED_not_reinterpreted", "packages.spine.tests.test_console_approve.ApproveRoute.test_a_notice_the_surface_cannot_count_says_NOTHING_never_zero", "packages.spine.tests.test_console_approve.ApproveRoute.test_the_SHOWN_count_is_the_count_the_approval_BINDS", "packages.spine.tests.test_console_approve.ApproveRoute.test_the_THREE_LOCKS_hold_over_the_WITNESSED_approval", "packages.spine.tests.test_console_approve.ApproveRoute.test_the_approver_is_the_SESSION_seat_not_the_first_seat", "packages.spine.tests.test_console_approve.ApproveRoute.test_the_route_APPROVES_and_the_SEAL_NAMES_THE_SESSION_OPERATOR", "packages.spine.tests.test_console_approve.ApproveRoute.test_the_shown_count_is_THIS_NOTICE_S_LINEAGE_not_the_card_s", "packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_AN_EPOCH_MISSING_A_COMPONENT_IS_REFUSED", "packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_AN_EXPIRED_CLAIM_NEVER_REACHES_THE_WIRE", "packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_AN_UNCHANGED_EPOCH_PROCEEDS", "packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_A_COMMITTED_SEND_IS_NEVER_UN_EXECUTED", "packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_A_FOREIGN_CLAIMANT_CANNOT_PROCEED", "packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_A_NEW_AUDIENCE_UNDER_THE_SAME_RELEASE_NEVER_REACHES_THE_WIRE", "packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_A_NOTICE_WITHDRAWN_AFTER_THE_COMPARISON_NEVER_REACHES_THE_WIRE", "packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_A_RELEASE_CHANGED_AFTER_THE_COMPARISON_NEVER_REACHES_THE_WIRE", "packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_A_REVOKED_AUTHORIZATION_BETWEEN_CLAIM_AND_WIRE_FAILS_CLOSED", "packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_EVERY_MALFORMED_RAIL_PAYLOAD_IS_REFUSED_NOT_CRASHED", "packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_THE_COMPARE_IS_INSIDE_THE_CLAIM_NOT_BEFORE_IT", "packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_THE_CONTRACT_REFUSES_AN_OPEN_TRANSACTION_NOT_JUST_A_MODE", "packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_THE_EPOCH_CARRIES_EVERY_COMPONENT_SECTION_5_7_NAMES", "packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_THE_TENANCY_GUARD_RUNS_ON_EVERY_ENTRY_POINT", "packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_THE_WORKER_REREADS_THE_APPROVAL_RATHER_THAN_TRUSTING_THE_CLAIM", "packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_the_FENCES_OWN_CLAIMANT_LEG_REFUSES_A_STOLEN_CLAIM", "packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_the_REREAD_IS_current_epoch_S_OWN_LEG_NOT_THE_FENCE_S", "packages.spine.tests.test_send_worker.SendWorker.test_NO_ENDPOINT_or_opt_out_is_SUPPRESSED_and_sealed", "packages.spine.tests.test_send_worker.SendWorker.test_RESUME_and_RELEASE_ask_the_seams_FIRST_too", "packages.spine.tests.test_send_worker.SendWorker.test_a_BLANK_wire_is_NO_wire_refused_by_name", "packages.spine.tests.test_send_worker.SendWorker.test_a_DECLARED_ONLY_person_is_ROWED_the_whole_shield", "packages.spine.tests.test_send_worker.SendWorker.test_a_MID_LOOP_freeze_STOPS_the_next_send_typed", "packages.spine.tests.test_send_worker.SendWorker.test_a_REFUSAL_is_failed_never_dressed_as_delivered", "packages.spine.tests.test_send_worker.SendWorker.test_a_REVOKED_declaration_is_WITHHELD_and_recorded", "packages.spine.tests.test_send_worker.SendWorker.test_a_RE_POINTED_approval_is_refused_by_the_WIRE_BELT", "packages.spine.tests.test_send_worker.SendWorker.test_a_TAMPERED_artifact_fails_the_hash_AT_THE_WIRE", "packages.spine.tests.test_send_worker.SendWorker.test_a_TRANSPORT_DEATH_is_outcome_ambiguous", "packages.spine.tests.test_send_worker.SendWorker.test_a_notice_with_NO_signed_words_REFUSES_never_a_generic_line", "packages.spine.tests.test_send_worker.SendWorker.test_a_seam_that_declares_NO_WIRE_is_refused_BEFORE_THE_FENCE", "packages.spine.tests.test_send_worker.SendWorker.test_an_EMAIL_ACCEPT_lands_at_DISPATCHED_and_SMS_IS_UNMOVED", "packages.spine.tests.test_send_worker.SendWorker.test_the_CEILING_holds_an_sms_row_can_never_claim_read", "packages.spine.tests.test_send_worker.SendWorker.test_the_CEILING_survives_the_TWO_STEP_bypass", "packages.spine.tests.test_send_worker.SendWorker.test_the_ENDPOINT_and_the_RECEIPT_are_history_not_fields", "packages.spine.tests.test_send_worker.SendWorker.test_the_FENCE_still_governs_frozen_means_NOTHING_sends", "packages.spine.tests.test_send_worker.SendWorker.test_the_HAPPY_path_dispatches_and_DLRs_confirm", "packages.spine.tests.test_send_worker.SendWorker.test_the_LITERAL_is_GONE_from_the_send_module", "packages.spine.tests.test_send_worker.SendWorker.test_the_WIRE_carries_the_SIGNED_body_plus_each_PERSONAL_link", "packages.spine.tests.test_send_deferral.Deferral.test_A_FREEZE_THROWN_WHILE_A_ROW_IS_HELD_BITES_ON_RELEASE", "packages.spine.tests.test_send_deferral.Deferral.test_A_HELD_ROW_IS_RELEASED_and_is_NOT_STRANDED_FOREVER", "packages.spine.tests.test_send_deferral.Deferral.test_TRIPWIRE_the_ambiguity_sweep_never_reaches_a_HELD_row", "packages.spine.tests.test_send_deferral.Deferral.test_an_UNRATIFIED_urgency_word_is_REFUSED_at_the_draft", "packages.spine.tests.test_send_deferral.Deferral.test_the_NOTICE_CARRIES_ITS_URGENCY_CLASS_from_the_draft", "packages.spine.tests.test_send_deferral.Deferral.test_the_WIRE_NEVER_PUSHES_A_DEFERRAL_BACK", "packages.spine.tests.test_epoch_hold.EpochHold.test_RESUME_verifies_the_epoch_too", "packages.spine.tests.test_epoch_hold.EpochHold.test_a_CAP_LOWERED_MID_HOLD_refuses_the_release", "packages.spine.tests.test_epoch_hold.EpochHold.test_a_REVOCATION_MID_HOLD_refuses_the_release", "packages.spine.tests.test_epoch_hold.EpochHold.test_the_sweep_CONTINUES_past_a_refused_notice", "packages.spine.tests.test_epoch_hold.LegWitnesses.test_an_EXPIRY_THAT_PASSED_UNDER_THE_HOLD_refuses_AT_THE_HEAD", "packages.spine.tests.test_epoch_hold.LegWitnesses.test_revoking_the_CASE_token_refuses_even_with_a_LIVE_policy_token", "packages.spine.tests.test_epoch_hold.LegWitnesses.test_the_FREEZE_leg_refuses_at_the_HEAD_and_records", "packages.spine.tests.test_epoch_hold.LegWitnesses.test_the_HEADS_OWN_FREEZE_LEG_refuses_DIRECTLY_BOTH_HALVES", "packages.spine.tests.test_epoch_hold.LegWitnesses.test_the_STATE_leg_refuses_an_ENDED_notice_directly", "packages.spine.tests.test_epoch_hold.NullClockRows.test_a_NULL_clock_row_on_an_ACTIVE_notice_is_swept", "packages.spine.tests.test_q34_q35.Q34Q35.test_a_REFUSED_release_SEALS_delivery_release_refused", "packages.spine.tests.test_q34_q35.Q34Q35.test_the_SWEEPER_expires_a_notice_on_the_human_set_clock", "packages.spine.tests.test_send_policy.SendPolicy.test_BOTH_SWITCHES_BUMP_THEIR_OWN_VERSION_ON_A_REAL_FLIP", "packages.spine.tests.test_send_policy.SendPolicy.test_EXACTLY_150_proceeds_and_a_flip_flap_is_CAUGHT", "packages.spine.tests.test_send_policy.SendPolicy.test_a_GLOBAL_freeze_REFUSES_AT_THE_RECOMPUTE_ITSELF", "packages.spine.tests.test_send_policy.SendPolicy.test_a_GLOBAL_freeze_REFUSES_between_claim_and_wire", "packages.spine.tests.test_send_policy.SendPolicy.test_a_MISTYPED_switch_value_is_REFUSED_BY_THE_SCHEMA", "packages.spine.tests.test_send_policy.SendPolicy.test_a_TENANT_freeze_REFUSES_and_unfreeze_PROCEEDS_again", "packages.spine.tests.test_send_policy.SendPolicy.test_an_OVER_CAP_audience_is_REFUSED_naming_the_second_approval", "packages.spine.tests.test_send_policy.SendPolicy.test_the_FENCE_ITSELF_refuses_a_GLOBAL_throw_the_recompute_missed", "packages.spine.tests.test_send_policy.SendPolicy.test_the_FENCE_ITSELF_refuses_a_throw_the_recompute_missed", "packages.spine.tests.test_send_policy.SendPolicy.test_under_cap_unfrozen_PROCEEDS_and_the_cap_is_the_RATIFIED_150", "packages.spine.tests.test_send_classes.SendClasses.test_exactly_the_ruled_six_with_honest_seeding", "packages.spine.tests.test_confession.Confession.test_C1a_REFUSES_an_audience_owed_to_NOBODY", "packages.spine.tests.test_confession.Confession.test_C1as_refusal_names_a_twice_named_ghost_ONCE", "packages.spine.tests.test_confession.Confession.test_ONE_SEALED_CORRECTION_IS_CONFESSED_ONCE", "packages.spine.tests.test_confession.Confession.test_TWO_THREADS_on_ONE_connection_confess_ONCE", "packages.spine.tests.test_confession.Confession.test_a_CONNECTION_INSIDE_A_TRANSACTION_is_REFUSED_at_the_door", "packages.spine.tests.test_confession.Confession.test_a_HARM_CORRECTION_does_NOT_transmit_through_a_STOP", "packages.spine.tests.test_confession.Confession.test_a_LEASE_THAT_WAS_NOT_HELD_AT_RELEASE_is_RAISED_AFTER_the_act", "packages.spine.tests.test_confession.Confession.test_a_SECOND_confession_does_not_STRAND_the_approved_FIRST_one", "packages.spine.tests.test_confession.Confession.test_a_STALE_membership_is_SEALED_AS_STALE", "packages.spine.tests.test_confession.Confession.test_a_STRANDED_first_attempt_does_not_block_the_real_confession", "packages.spine.tests.test_confession.Confession.test_a_confession_sealing_does_not_STRAND_the_ordinary_notice", "packages.spine.tests.test_confession.Confession.test_a_confession_that_records_NO_correction_reads_NONE_not_a_GUESS", "packages.spine.tests.test_confession.Confession.test_a_confession_under_an_ACTIVE_SEND_FREEZE_is_REFUSED", "packages.spine.tests.test_confession.Confession.test_a_confession_without_a_SEALED_CORRECTION_is_REFUSED", "packages.spine.tests.test_confession.Confession.test_a_correction_naming_NOBODY_or_NO_GUIDANCE_is_REFUSED", "packages.spine.tests.test_confession.Confession.test_a_delivery_row_OUTSIDE_the_sealed_set_is_counted_never_HARMED", "packages.spine.tests.test_confession.Confession.test_a_freeze_thrown_MID_ACT_refuses_and_rolls_the_WHOLE_act_back", "packages.spine.tests.test_confession.Confession.test_a_harmed_member_with_no_membership_FAILS_LOUD", "packages.spine.tests.test_confession.Confession.test_a_newer_snapshot_IN_THE_LINEAGE_makes_the_binding_REFUSE", "packages.spine.tests.test_confession.Confession.test_an_EMAIL_ONLY_harmed_person_at_the_ESP_reads_PENDING", "packages.spine.tests.test_confession.Confession.test_an_expiry_already_past_or_without_a_clock_is_REFUSED", "packages.spine.tests.test_confession.Confession.test_an_ordinary_approval_binds_ITS_OWN_lineage_not_the_confessions", "packages.spine.tests.test_confession.Confession.test_an_ordinary_reassessment_does_not_STRAND_the_approved_confession", "packages.spine.tests.test_confession.Confession.test_confessing_against_unsigned_guidance_is_refused", "packages.spine.tests.test_confession.Confession.test_every_refusal_lands_BEFORE_the_irreversible_seal", "packages.spine.tests.test_confession.Confession.test_reassess_REFUSES_a_confession_notice", "packages.spine.tests.test_confession.Confession.test_the_ENTRY_freeze_read_refuses_BEFORE_anything_is_composed", "packages.spine.tests.test_confession.Confession.test_the_FREEZE_rides_the_APPROVAL_of_a_DIRECTLY_composed_confession", "packages.spine.tests.test_confession.Confession.test_the_LEASE_OUTLIVES_the_acts_own_TRANSACTIONS", "packages.spine.tests.test_confession.Confession.test_the_PRE_COMMIT_re_check_catches_a_freeze_thrown_AFTER_approval", "packages.spine.tests.test_confession.Confession.test_the_SUPPRESSED_confession_OPENS_the_restore_reach_task", "packages.spine.tests.test_confession.Confession.test_the_TALLY_REFUSES_a_confession_NO_HUMAN_HAS_SIGNED", "packages.spine.tests.test_confession.Confession.test_the_approver_and_reason_are_the_correction_humans_sealed", "packages.spine.tests.test_confession.Confession.test_the_below_floor_refusal_is_C1bs_OWN_and_not_the_constructors", "packages.spine.tests.test_confession.Confession.test_the_confession_approval_binds_EXACTLY_the_confession_snapshot", "packages.spine.tests.test_confession.Confession.test_the_confession_borrows_the_harming_notices_release", "packages.spine.tests.test_confession.Confession.test_the_confession_dispatches_ANCHORED_TO_ITS_OWN_signed_world", "packages.spine.tests.test_confession.Confession.test_the_confession_does_not_collide_with_the_harming_audience", "packages.spine.tests.test_confession.Confession.test_the_confession_flies_on_the_CALLERS_expiry_not_D6s_default", "packages.spine.tests.test_confession.Confession.test_the_confession_names_exactly_the_harmed", "packages.spine.tests.test_confession.Confession.test_the_confession_notice_is_safety_adjacent_so_A_never_holds_it", "packages.spine.tests.test_confession.Confession.test_the_confession_reaches_EXACTLY_the_harmed_inside_the_window", "packages.spine.tests.test_confession.Confession.test_the_confession_seals_the_CURRENT_belief_never_a_SUPERSEDED_one", "packages.spine.tests.test_confession.Confession.test_the_double_arm_guard_is_SERIALISED_BY_A_SESSION_LEASE", "packages.spine.tests.test_confession.Confession.test_the_double_arm_refusal_names_EVERY_prior_notice", "packages.spine.tests.test_confession.Confession.test_the_guard_reads_the_BOUND_snapshot_never_a_RE_DERIVATION", "packages.spine.tests.test_confession.Confession.test_the_harmed_and_the_human_come_FROM_THE_SEALED_EVENT", "packages.spine.tests.test_confession.Confession.test_the_reach_tally_names_EVERY_harmed_person_from_the_RECORD", "packages.spine.tests.test_confession.Confession.test_the_sealed_confession_cannot_be_corrected", "packages.spine.tests.test_confession.Confession.test_the_tally_REFUSES_a_notice_that_is_not_a_confession", "packages.spine.tests.test_confession.Confession.test_the_tie_back_READS_the_recorded_correction_never_a_GUESS", "packages.spine.tests.test_confession.Confession.test_the_urgency_FLOOR_admits_critical_and_refuses_below_it", "packages.spine.tests.test_confession.Confession.test_two_sibling_confessions_DISPATCH_INDEPENDENTLY", "packages.spine.tests.test_lifecycle.Lifecycle.test_EXPIRE_is_the_same_act_shape", "packages.spine.tests.test_lifecycle.Lifecycle.test_NEITHER_path_completes_protect_VACUOUSLY", "packages.spine.tests.test_lifecycle.Lifecycle.test_REJECTING_every_draft_NEVER_completes_the_protect_track", "packages.spine.tests.test_lifecycle.Lifecycle.test_RESOLVE_moves_seals_and_ENDS_the_held_rows_in_one_act", "packages.spine.tests.test_lifecycle.Lifecycle.test_UNLAWFUL_moves_and_BLANK_actors_refuse", "packages.spine.tests.test_lifecycle.Lifecycle.test_WITHDRAW_FROM_APPROVED_recalls_supersedes_and_seals", "packages.spine.tests.test_lifecycle.Lifecycle.test_WITHDRAW_and_REJECT_are_draft_side_acts", "packages.spine.tests.test_lifecycle.Lifecycle.test_a_COMPLETED_track_REFUSES_to_approve_a_resting_draft", "packages.spine.tests.test_lifecycle.Lifecycle.test_a_CONFESSION_OFF_the_live_span_is_REFUSED_and_ROUTED_to_reopen", "packages.spine.tests.test_lifecycle.Lifecycle.test_a_CONFESSION_REOPENS_a_completed_track_and_the_stored_card_stays_lawful", "packages.spine.tests.test_lifecycle.Lifecycle.test_a_CONFESSION_on_a_GUIDING_track_appends_its_audience_and_leaves_protect", "packages.spine.tests.test_lifecycle.Lifecycle.test_a_CONFESSION_on_a_REOPENED_card_rides_the_FROZEN_audience", "packages.spine.tests.test_lifecycle.Lifecycle.test_a_CONFESSION_on_a_TERMINAL_whose_track_is_OPEN_is_REFUSED", "packages.spine.tests.test_lifecycle.Lifecycle.test_a_CONFESSION_refused_OFF_the_live_span_seals_NOTHING_first", "packages.spine.tests.test_lifecycle.Lifecycle.test_a_DISCHARGE_holding_the_card_makes_a_racing_APPROVAL_refuse", "packages.spine.tests.test_lifecycle.Lifecycle.test_a_REASSESSMENT_taking_the_LAST_notice_out_of_flight_completes", "packages.spine.tests.test_lifecycle.Lifecycle.test_a_RESOLVED_notice_marks_its_audience_SERVED_and_the_card_reaches_protect_complete", "packages.spine.tests.test_lifecycle.Lifecycle.test_a_RESTING_draft_on_a_card_that_has_LEFT_the_live_span_is_REFUSED", "packages.spine.tests.test_lifecycle.Lifecycle.test_a_WITHDRAWN_approved_notice_CANNOT_FLY", "packages.spine.tests.test_lifecycle.Lifecycle.test_a_ZERO_audience_estimate_RESTS_and_a_card_off_the_track_is_NOT_moved", "packages.spine.tests.test_lifecycle.Lifecycle.test_an_APPROVAL_holding_its_locks_makes_a_racing_DISCHARGE_refuse", "packages.spine.tests.test_lifecycle.Lifecycle.test_an_APPROVED_notice_on_a_card_OFF_the_live_span_is_never_ARMED", "packages.spine.tests.test_lifecycle.Lifecycle.test_on_a_REOPENED_card_only_the_CORRECTIONS_notice_is_approved", "packages.spine.tests.test_lifecycle.Lifecycle.test_re_running_the_ASSESSMENT_on_a_COMPLETED_card_leaves_the_axis", "packages.spine.tests.test_lifecycle.Lifecycle.test_route_409_for_a_non_approved_notice_and_422_for_blank_reason", "packages.spine.tests.test_lifecycle.Lifecycle.test_route_DERIVES_the_withdrawer_from_the_session_NOT_the_body", "packages.spine.tests.test_lifecycle.Lifecycle.test_route_REFUSES_a_body_that_TRIES_to_name_a_withdrawer", "packages.spine.tests.test_lifecycle.Lifecycle.test_route_REFUSES_without_a_session", "packages.spine.tests.test_lifecycle.Lifecycle.test_route_WITHDRAWS_and_seals_the_SESSION_operator", "packages.spine.tests.test_lifecycle.Lifecycle.test_route_flat_404_for_a_notice_this_seat_cannot_see", "packages.spine.tests.test_lifecycle.Lifecycle.test_the_PAGE_finally_meets_a_REAL_resolved_notice", "packages.spine.tests.test_lifecycle.Lifecycle.test_the_seal_SURVIVES_THE_FOLD_into_the_chain_itself", "packages.spine.tests.test_lifecycle.Lifecycle.test_withdraw_from_approved_REFUSES_a_non_approved_notice", "packages.spine.tests.test_lifecycle.Lifecycle.test_withdraw_from_approved_REFUSES_blank_reason_and_actor", "packages.spine.tests.test_lifecycle.Lifecycle.test_withdraw_from_approved_is_LOOKUPERROR_for_a_ghost", "packages.spine.tests.test_worker_seams.AssembleSigner.test_UNSET_is_unconfigured_and_NAMES_the_variable", "packages.spine.tests.test_worker_seams.AssembleSigner.test_a_BROKEN_authority_refuses_BEFORE_any_connection", "packages.spine.tests.test_worker_seams.AssembleSigner.test_a_LOCAL_TSA_signs_a_token_its_own_CA_verifies", "packages.spine.tests.test_worker_seams.AssembleSigner.test_a_NAMED_authority_that_CANNOT_SIGN_REFUSES_the_boot", "packages.spine.tests.test_worker_seams.AssembleSigner.test_a_NAMED_directory_without_tsa_cnf_REFUSES_the_boot", "packages.spine.tests.test_worker_seams.AssembleSigner.test_a_REPLY_verifies_against_ITS_OWN_query_only", "packages.spine.tests.test_worker_seams.AssembleSigner.test_the_PIN_is_read_at_boot_and_REFUSES_what_it_does_not_verify", "packages.spine.tests.test_worker_seams.ProcessEntryAnchors.test_ANOTHER_ca_alone_after_boot_is_NOT_trusted_the_PIN_is", "packages.spine.tests.test_worker_seams.ProcessEntryAnchors.test_ANOTHER_signer_after_boot_stores_NOTHING_until_restored", "packages.spine.tests.test_worker_seams.ProcessEntryAnchors.test_a_WHOLE_other_authority_after_boot_stores_NOTHING_until_restored", "packages.spine.tests.test_worker_seams.ProcessEntryAnchors.test_card_1_ANCHORED_card_2_REFUSED_card_1_STAYS_COUNTED", "packages.spine.tests.test_worker_seams.ProcessEntryAnchors.test_the_BOOT_says_WHICH_authority_is_PINNED", "packages.spine.tests.test_worker_seams.ProcessEntryAnchors.test_the_PROCESS_ENTRY_anchors_with_the_local_TSA_and_SAYS_when_not", "packages.spine.tests.test_worker_seams.StandingWorkerReconnects.test_a_KILLED_connection_then_a_RESTARTED_server_RECONNECT", "packages.spine.tests.test_worker_seams.StandingWorkerReconnects.test_a_NEGATIVE_interval_is_REFUSED_at_the_command_line", "packages.spine.tests.test_worker_seams.StandingWorkerReconnects.test_a_STOP_BETWEEN_BEATS_EXITS_0_and_the_MARK_STAYS", "packages.spine.tests.test_worker_seams.StandingWorkerReconnects.test_a_STOP_during_the_BACKOFF_EXITS_0_with_the_server_DOWN", "packages.spine.tests.test_worker_seams.StandingWorkerReconnects.test_an_ERROR_on_a_LIVE_connection_stays_ONE_ORGANS", "packages.spine.tests.test_drain_worker.DrainWorkerTest.test_a_channel_at_cap_does_not_block_a_channel_with_room", "packages.spine.tests.test_drain_worker.DrainWorkerTest.test_a_partly_full_window_admits_exactly_its_remainder", "packages.spine.tests.test_drain_worker.DrainWorkerTest.test_a_row_with_no_source_channel_does_not_freeze_the_queue", "packages.spine.tests.test_drain_worker.DrainWorkerTest.test_a_row_written_without_the_column_is_landed_never_swept", "packages.spine.tests.test_drain_worker.DrainWorkerTest.test_a_standing_tick_drains_a_queue_no_arrival_would_touch", "packages.spine.tests.test_drain_worker.DrainWorkerTest.test_a_tick_on_an_empty_queue_is_a_noop", "packages.spine.tests.test_drain_worker.DrainWorkerTest.test_a_tick_racing_arriving_members_cannot_exceed_the_cap", "packages.spine.tests.test_drain_worker.DrainWorkerTest.test_a_tick_with_a_full_window_lands_nothing", "packages.spine.tests.test_drain_worker.DrainWorkerTest.test_concurrent_ticks_cannot_exceed_the_cap", "packages.spine.tests.test_drain_worker.DrainWorkerTest.test_no_channel_exceeds_its_cap_when_several_are_queued", "packages.spine.tests.test_drain_worker.DrainWorkerTest.test_one_tick_never_lands_more_than_the_cap", "packages.spine.tests.test_drain_worker.DrainWorkerTest.test_poison_at_the_HEAD_of_the_queue_costs_only_itself", "packages.spine.tests.test_drain_worker.DrainWorkerTest.test_poison_in_the_queue_never_stops_the_tick", "packages.spine.tests.test_drain_worker.DrainWorkerTest.test_the_queue_empties_as_the_window_rolls", "packages.spine.tests.test_walk_join.JoinSeam.test_ONE_CARD_walks_INTAKE_to_UNSENT_and_is_PROVABLE", "packages.spine.tests.test_walking_skeleton.WalkingSkeletonBackSeam.test_A_BLANK_OWNER_IS_REFUSED", "packages.spine.tests.test_walking_skeleton.WalkingSkeletonBackSeam.test_A_REAL_CARD_WALKS_TO_AN_AUTHORIZED_BUT_UNSENT_OUTBOX_ITEM", "packages.spine.tests.test_walking_skeleton.WalkingSkeletonBackSeam.test_A_SPACE_WITH_NO_RESIDENTS_DRAFTS_NO_NOTICE", "packages.spine.tests.test_walking_skeleton.WalkingSkeletonBackSeam.test_STEP_2_NOT_RUN_IS_A_DISCLOSED_NARROWING_NOT_A_SILENT_FLOOR", "packages.spine.tests.test_walking_skeleton.WalkingSkeletonBackSeam.test_THE_MACHINE_NEVER_APPROVES_ITS_OWN_DRAFT", "packages.spine.tests.test_journey_2_operator_accepts.OperatorAccepts.test_an_OPERATOR_ACCEPTS_RESPONSIBILITY_and_a_STRANGER_VERIFIES_IT", "packages.spine.tests.test_journey_3_recipient_guided.RecipientGuided.test_the_RECIPIENT_is_GUIDED_and_a_STRANGER_VERIFIES_what_REACHED_them", "packages.spine.tests.test_journey_4_maintainer_recovers.MaintainerRecovers.test_a_MAINTAINER_brings_a_FAILED_campus_back_and_a_STRANGER_verifies_the_night", "packages.spine.tests.test_journey_5_verifier_establishes.VerifierEstablishes.test_a_STRANGER_ESTABLISHES_WHAT_HAPPENED_and_REFUSES_every_REWRITE", "packages.spine.tests.test_proof_export.ProofExport.test_export_round_trips_through_a_FILE_and_a_tampered_FILE_fails", "packages.spine.tests.test_proof_export.ProofExport.test_the_same_store_yields_the_same_BYTES_across_a_PHYSICAL_REORDER", "packages.spine.tests.test_cascade_wire.CascadeWire.test_ELEVATED_overrides_the_window_BY_RULING", "packages.spine.tests.test_cascade_wire.CascadeWire.test_NO_email_adapter_means_NO_email_rows_ever_minted", "packages.spine.tests.test_cascade_wire.CascadeWire.test_ROUTINE_by_day_sends_SMS_now_and_holds_EMAIL_for_the_window", "packages.spine.tests.test_cascade_wire.CascadeWire.test_ROUTINE_in_the_window_holds_BOTH_legs_to_the_windows_end", "packages.spine.tests.test_cascade_wire.CascadeWire.test_ROUTINE_with_NO_campus_clock_REFUSES_loudly_pre_mint", "packages.spine.tests.test_cascade_wire.CascadeWire.test_a_CAMPUS_CLOCK_THAT_IS_NOT_A_REAL_ZONE_IS_REFUSED_AT_THE_SCHEMA", "packages.spine.tests.test_cascade_wire.CascadeWire.test_a_COMPLAINT_SUPPRESSION_STOPS_the_NEXT_ROUTINE_EMAIL", "packages.spine.tests.test_cascade_wire.CascadeWire.test_a_HARM_CORRECTION_is_never_held_BY_ITS_OWN_ROW", "packages.spine.tests.test_cascade_wire.CascadeWire.test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED", "packages.spine.tests.test_cascade_wire.CascadeWire.test_the_COUNT_BELT_survives_two_channels_without_going_negative", "packages.spine.tests.test_cascade_wire.CascadeWire.test_the_Q38_BAND_still_OVERRIDES_a_COMPLAINT_SUPPRESSION", "packages.spine.tests.test_cascade_cancel.CascadeCancel.test_CONCURRENT_ESP_retries_all_get_200_and_ONE_seal", "packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_BAD_BODY_is_refused_422_with_nothing_echoed_under_a_root_path_too", "packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_BOUNCE_AFTER_carrier_delivered_dies_LOUDLY_at_the_SCHEMA", "packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_BOUNCE_BEFORE_the_MX_EVER_ANSWERED_is_failed", "packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_BOUNCE_LOSING_ITS_RACE_TO_A_DELIVERY_STILL_LANDS", "packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_COMPLAINT_AFTER_A_BOUNCE_still_SUPPRESSES", "packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_COMPLAINT_about_an_SMS_row_SUPPRESSES_NOTHING", "packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_DELIVERED_primary_CANCELS_the_held_fallback", "packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_DUPLICATE_BOUNCE_takes_the_SILENT_IDENTITY_RETURN", "packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_FAILED_primary_does_NOT_cancel_the_fallback", "packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_REPEATED_COMPLAINT_writes_NOTHING_NEW", "packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_REPEATED_delivery_event_CHANGES_NOTHING_AT_ALL", "packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_sibling_AT_THE_WIRE_is_NOT_cancelled", "packages.spine.tests.test_cascade_cancel.CascadeCancel.test_an_ASYNC_BOUNCE_AFTER_the_MX_accepted_DEMOTES_the_row", "packages.spine.tests.test_cascade_cancel.CascadeCancel.test_an_EMAIL_MX_ACCEPT_does_NOT_cancel_a_queued_SMS_sibling", "packages.spine.tests.test_cascade_cancel.CascadeCancel.test_an_ESP_COMPLAINT_SUPPRESSES_the_ENDPOINT_and_FAILS_the_row", "packages.spine.tests.test_cascade_cancel.CascadeCancel.test_an_UNKNOWN_event_word_is_refused_by_naming_the_KNOWN_ones", "packages.spine.tests.test_cascade_cancel.CascadeCancel.test_the_WEBHOOK_IS_NOT_AN_ENUMERATION_ORACLE", "packages.spine.tests.test_cascade_cancel.CascadeCancel.test_the_WEBHOOK_is_IDEMPOTENT_on_the_ESPs_RETRY", "packages.spine.tests.test_cascade_cancel.TheExhaustionBoundIsPinned.test_the_LONGEST_walk_is_SHORTER_than_the_attempt_bound", "packages.spine.tests.test_consent_carveout.ConsentCarveout.test_a_ROUTINE_notice_HONORS_the_opt_out", "packages.spine.tests.test_consent_carveout.ConsentCarveout.test_an_URGENT_notice_REACHES_an_opted_out_member"]
test_AN_ADDITION_POLICY_CARRIES_WHAT_THE_HUMAN_SIGNED (packages.spine.tests.test_notify_token.TypeLock.test_AN_ADDITION_POLICY_CARRIES_WHAT_THE_HUMAN_SIGNED)
§5.6 verbatim: the named human signs *"criteria version + ... ok
test_AN_EMPTY_DIGEST_BINDS_NOTHING_AND_IS_REFUSED (packages.spine.tests.test_notify_token.TypeLock.test_AN_EMPTY_DIGEST_BINDS_NOTHING_AND_IS_REFUSED)
The guard's own sentence was *"a token over nothing binds ... ok
test_A_DRIFTED_TOKEN_DIGEST_IS_REFUSED_AGAINST_THE_SEALED_ROW (packages.spine.tests.test_notify_token.TypeLock.test_A_DRIFTED_TOKEN_DIGEST_IS_REFUSED_AGAINST_THE_SEALED_ROW)
**"THE DIGEST COMES FROM THE APPROVAL ROW. FULL STOP." was ... ok
test_A_POLICY_CANNOT_NAME_A_HUMAN_WHO_DID_NOT_APPROVE (packages.spine.tests.test_notify_token.TypeLock.test_A_POLICY_CANNOT_NAME_A_HUMAN_WHO_DID_NOT_APPROVE)
§5.6 has the policy carry *"the approver's identity"* — the ... ok
test_A_REVOKED_TOKEN_DOES_NOT_LOAD (packages.spine.tests.test_notify_token.TypeLock.test_A_REVOKED_TOKEN_DOES_NOT_LOAD) ... ok
test_A_TOKEN_CANNOT_BE_BUILT_BY_AN_ORDINARY_CALLER (packages.spine.tests.test_notify_token.TypeLock.test_A_TOKEN_CANNOT_BE_BUILT_BY_AN_ORDINARY_CALLER)
§5.6's *"unreachable states over discipline"*. Every ordinary ... ok
test_A_TOKEN_CANNOT_BE_ISSUED_BESIDE_AN_APPROVAL (packages.spine.tests.test_notify_token.TypeLock.test_A_TOKEN_CANNOT_BE_ISSUED_BESIDE_AN_APPROVAL)
Deleting this refusal survived, because the FK refuses the ... ok
test_A_TOKEN_CANNOT_BE_RE_KEYED_BY_dataclasses_replace (packages.spine.tests.test_notify_token.TypeLock.test_A_TOKEN_CANNOT_BE_RE_KEYED_BY_dataclasses_replace)
**THE FORGERY A DOOR FOUND, AND THE ONE THAT MATTERED.** The ... ok
test_A_TOKEN_COMES_FROM_A_PERSISTED_ROW (packages.spine.tests.test_notify_token.TypeLock.test_A_TOKEN_COMES_FROM_A_PERSISTED_ROW) ... ok
test_ONE_LIVE_TOKEN_PER_AUTHORIZATION (packages.spine.tests.test_notify_token.TypeLock.test_ONE_LIVE_TOKEN_PER_AUTHORIZATION)
**REVOKING THE TOKEN YOU CAN SEE DID NOT REVOKE THE ... ok
test_THE_COMMITMENT_BINDS_ALL_FOUR_SNAPSHOT_COLUMNS (packages.spine.tests.test_notify_token.TypeLock.test_THE_COMMITMENT_BINDS_ALL_FOUR_SNAPSHOT_COLUMNS)
§5.6 defines the snapshot digest as *"criteria version + graph ... ok
test_THE_COMMITMENT_HAS_A_PINNED_BYTE_VECTOR (packages.spine.tests.test_notify_token.TypeLock.test_THE_COMMITMENT_HAS_A_PINNED_BYTE_VECTOR)
**TWO SABOTAGES SURVIVED A GREEN BASELINE**: changing ... ok
test_THE_DIGEST_IS_THE_APPROVALS_OWN_AND_ROUND_TRIPS (packages.spine.tests.test_notify_token.TypeLock.test_THE_DIGEST_IS_THE_APPROVALS_OWN_AND_ROUND_TRIPS)
**TWO SABOTAGES SURVIVED HERE.** `load_token` returning a ... ok
test_THE_ENCODING_CANNOT_COLLIDE_ACROSS_FIELD_BOUNDARIES (packages.spine.tests.test_notify_token.TypeLock.test_THE_ENCODING_CANNOT_COLLIDE_ACROSS_FIELD_BOUNDARIES)
**A COMMITMENT THAT CAN COLLIDE IS NOT A COMMITMENT** — ... ok
test_THE_POLICY_TOKEN_NEVER_CARRIES_THE_FROZEN_SET_DIGEST (packages.spine.tests.test_notify_token.TypeLock.test_THE_POLICY_TOKEN_NEVER_CARRIES_THE_FROZEN_SET_DIGEST)
**§5.6, VERBATIM: every living-audience ADDITION validates ... ok
test_THE_SNAPSHOT_COMMITMENT_HAS_A_PINNED_BYTE_VECTOR (packages.spine.tests.test_notify_token.TypeLock.test_THE_SNAPSHOT_COMMITMENT_HAS_A_PINNED_BYTE_VECTOR)
**THE FIELD-ORDER SABOTAGE SURVIVED A GOLDEN VECTOR ON ... ok
test_THE_TENANCY_GUARD_RUNS_ON_EVERY_ENTRY_POINT (packages.spine.tests.test_notify_token.TypeLock.test_THE_TENANCY_GUARD_RUNS_ON_EVERY_ENTRY_POINT)
Deleting all three `assert_session_tenant` calls survived — ... ok
test_THE_UNION_IS_ENFORCED_AT_CONSTRUCTION_NOT_ONLY_IN_THE_DB (packages.spine.tests.test_notify_token.TypeLock.test_THE_UNION_IS_ENFORCED_AT_CONSTRUCTION_NOT_ONLY_IN_THE_DB)
`0006`'s `policy_shape` CHECK says policy is present exactly ... ok
test_THE_UNION_IS_ENFORCED_BY_THE_TYPE_ITSELF (packages.spine.tests.test_notify_token.TypeLock.test_THE_UNION_IS_ENFORCED_BY_THE_TYPE_ITSELF)
**A SABOTAGE OF `__post_init__`'s UNION CHECK SURVIVED.** The ... ok
test_WHAT_THE_HUMAN_SIGNED_CANNOT_BE_REWRITTEN (packages.spine.tests.test_notify_token.TypeLock.test_WHAT_THE_HUMAN_SIGNED_CANNOT_BE_REWRITTEN)
**`frozen=True` FREEZES BINDINGS, NOT THE OBJECTS BOUND.** A ... ok
test_AN_APPROVAL_CARRIES_A_RECORDED_REASON (packages.spine.tests.test_notify_compose.Composition.test_AN_APPROVAL_CARRIES_A_RECORDED_REASON)
§5.6: the approval row carries *"the recorded reason"*. A ... ok
test_AN_APPROVAL_SIGNED_BY_NOBODY_IS_REFUSED (packages.spine.tests.test_notify_compose.Composition.test_AN_APPROVAL_SIGNED_BY_NOBODY_IS_REFUSED)
§5.6 names *"the approver's identity ref (a named human in ... ok
test_AN_AUDIENCE_OF_EXACTLY_K_IS_NOT_ENUMERATED (packages.spine.tests.test_notify_compose.Composition.test_AN_AUDIENCE_OF_EXACTLY_K_IS_NOT_ENUMERATED)
**MY OWN JUSTIFICATION FAILED AT THE BOUNDARY.** I wrote that ... ok
test_A_CONFESSION_ONLY_CARD_CANNOT_BE_DRAFTED_AGAINST_ORDINARILY (packages.spine.tests.test_notify_compose.Composition.test_A_CONFESSION_ONLY_CARD_CANNOT_BE_DRAFTED_AGAINST_ORDINARILY)
The guard is LINEAGE-SCOPED since 0086, and nothing witnessed ... ok
test_A_FAILED_CEREMONY_SEALS_NO_APPROVAL (packages.spine.tests.test_notify_compose.Composition.test_A_FAILED_CEREMONY_SEALS_NO_APPROVAL)
**MY CONCESSION WAS SMALLER THAN THE TRUTH.** I called the ... ok
test_A_NOTICE_CANNOT_BE_DRAFTED_AGAINST_AN_UNASSESSED_CARD (packages.spine.tests.test_notify_compose.Composition.test_A_NOTICE_CANNOT_BE_DRAFTED_AGAINST_AN_UNASSESSED_CARD)
**WHAT THE GUARD ACTUALLY BUYS, after its parameter went.** ... ok
test_A_NOTICE_IN_FLIGHT_CANNOT_BE_RE_APPROVED (packages.spine.tests.test_notify_compose.Composition.test_A_NOTICE_IN_FLIGHT_CANNOT_BE_RE_APPROVED)
An approval is the act that MOVES a draft. Re-signing ... ok
test_THE_ARTIFACT_HOLDS_NO_PERSON_INLINE_BEYOND_THE_SAMPLE (packages.spine.tests.test_notify_compose.Composition.test_THE_ARTIFACT_HOLDS_NO_PERSON_INLINE_BEYOND_THE_SAMPLE)
B-11: *"never inline names in one hash-bound blob"* — the ... ok
test_THE_HARM_CORRECTION_SAFETY_FLOOR_RIDES_THE_CONSTRUCTOR (packages.spine.tests.test_notify_compose.Composition.test_THE_HARM_CORRECTION_SAFETY_FLOOR_RIDES_THE_CONSTRUCTOR)
**THE FLOOR LIVED ON ONE FUNCTION, SO THE LINEAGE HAD AN OPEN ... ok
test_THE_K_FLOOR_COUNTS_PEOPLE_NOT_REASONS (packages.spine.tests.test_notify_compose.Composition.test_THE_K_FLOOR_COUNTS_PEOPLE_NOT_REASONS)
`0057` makes `recipient_count` a count of PEOPLE. One person ... ok
test_THE_NOTICE_CANNOT_FLY_WITHOUT_ITS_APPROVAL (packages.spine.tests.test_notify_compose.Composition.test_THE_NOTICE_CANNOT_FLY_WITHOUT_ITS_APPROVAL)
**LOCK 2, the SCHEMA lock.** `0004`'s `approval_before_flight` ... ok
test_THE_SAMPLE_IS_BY_PERSON_NOT_BY_REASON (packages.spine.tests.test_notify_compose.Composition.test_THE_SAMPLE_IS_BY_PERSON_NOT_BY_REASON)
§5.6 says *"a k-thresholded sample BY PERSON-REFERENCE"*. I ... ok
test_THE_SAMPLE_IS_K_THRESHOLDED_AND_DETERMINISTIC (packages.spine.tests.test_notify_compose.Composition.test_THE_SAMPLE_IS_K_THRESHOLDED_AND_DETERMINISTIC)
GROUNDWORK §7d row 21 ratifies **k = 5**. The sample carries ... ok
test_THE_TENANCY_GUARD_RUNS_ON_EVERY_ENTRY_POINT (packages.spine.tests.test_notify_compose.Composition.test_THE_TENANCY_GUARD_RUNS_ON_EVERY_ENTRY_POINT)
~~"An unset session tenant makes RLS match nothing, so ... ok
test_an_APPROVE_racing_a_REJECT_on_one_draft_does_not_DEADLOCK (packages.spine.tests.test_notify_compose.Composition.test_an_APPROVE_racing_a_REJECT_on_one_draft_does_not_DEADLOCK)
Door 4463 A5(i). `record_approval` locks the NOTICE row before ... ok
test_CONTENT_is_SEALED_after_approval_column_by_column (packages.spine.tests.test_notify_compose.TheSignedContent.test_CONTENT_is_SEALED_after_approval_column_by_column)
0106's trigger, driven on every content column — and the ... ok
test_EVERY_content_field_moves_the_hash (packages.spine.tests.test_notify_compose.TheSignedContent.test_EVERY_content_field_moves_the_hash)
§5.6's sentence needs the hash to be SENSITIVE to each piece of ... ok
test_a_notice_with_NO_selection_cannot_be_APPROVED (packages.spine.tests.test_notify_compose.TheSignedContent.test_a_notice_with_NO_selection_cannot_be_APPROVED)
Since the artifact must carry the rendered words, a notice that ... ok
test_the_APPROVAL_POINTER_is_sealed_too (packages.spine.tests.test_notify_compose.TheSignedContent.test_the_APPROVAL_POINTER_is_sealed_too)
**THE DOOR'S BLOCKING FINDING, CURED AND DRIVEN.** The four ... ok
test_the_APPROVAL_binds_selection_line_and_RENDERED_body (packages.spine.tests.test_notify_compose.TheSignedContent.test_the_APPROVAL_binds_selection_line_and_RENDERED_body)
The content is IN the artifact and the stored hash covers it — ... ok
test_the_trigger_says_WHY_in_the_catalog (packages.spine.tests.test_notify_compose.TheSignedContent.test_the_trigger_says_WHY_in_the_catalog)
Witness leg of D-086 (2)'s "say so": the trigger function's ... ok
~/Library/Python/3.14/lib/python/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  from starlette.testclient import TestClient as TestClient  # noqa
test_NO_SESSION_refuses_401_and_A_MACHINE_CANNOT_APPROVE (packages.spine.tests.test_console_approve.ApproveRoute.test_NO_SESSION_refuses_401_and_A_MACHINE_CANNOT_APPROVE)
No cookie → the acting-plane guard's flat 401, before any notice is ... ok
test_a_BLANK_reason_refuses_422 (packages.spine.tests.test_console_approve.ApproveRoute.test_a_BLANK_reason_refuses_422)
§5.6 has the approval carry a RECORDED REASON. `Field(min_length=1)` ... ok
test_a_MISSING_or_CROSS_TENANT_notice_is_the_FLAT_404 (packages.spine.tests.test_console_approve.ApproveRoute.test_a_MISSING_or_CROSS_TENANT_notice_is_the_FLAT_404)
A fabricated id and a notice this seat cannot see answer ONE flat ... ok
test_a_NON_APPROVABLE_state_refuses_409_and_never_RE_SIGNS (packages.spine.tests.test_console_approve.ApproveRoute.test_a_NON_APPROVABLE_state_refuses_409_and_never_RE_SIGNS)
The CAS (compose.py:550): an approval MOVES a draft or a re-touched ... ok
test_a_body_that_NAMES_AN_APPROVER_is_REFUSED_not_reinterpreted (packages.spine.tests.test_console_approve.ApproveRoute.test_a_body_that_NAMES_AN_APPROVER_is_REFUSED_not_reinterpreted)
The withdraw lesson, taken as the house posture: a body smuggling ... ok
test_a_notice_the_surface_cannot_count_says_NOTHING_never_zero (packages.spine.tests.test_console_approve.ApproveRoute.test_a_notice_the_surface_cannot_count_says_NOTHING_never_zero)
DON'T 6 / the silent-zero law: a lineage with no sealed assessment ... ok
test_the_SHOWN_count_is_the_count_the_approval_BINDS (packages.spine.tests.test_console_approve.ApproveRoute.test_the_SHOWN_count_is_the_count_the_approval_BINDS)
**THE CONSEQUENCE-IN-PEOPLE IS THE REAL NUMBER** (§5.2's law: every ... ok
test_the_THREE_LOCKS_hold_over_the_WITNESSED_approval (packages.spine.tests.test_console_approve.ApproveRoute.test_the_THREE_LOCKS_hold_over_the_WITNESSED_approval)
§5.6's invariant (ARCHITECTURE.md:532-541), each lock exercised ... ok
test_the_approver_is_the_SESSION_seat_not_the_first_seat (packages.spine.tests.test_console_approve.ApproveRoute.test_the_approver_is_the_SESSION_seat_not_the_first_seat)
A DIFFERENT seat signs in and the seal follows the session — proof ... ok
test_the_route_APPROVES_and_the_SEAL_NAMES_THE_SESSION_OPERATOR (packages.spine.tests.test_console_approve.ApproveRoute.test_the_route_APPROVES_and_the_SEAL_NAMES_THE_SESSION_OPERATOR)
**THE ACT THIS ARC EXISTS FOR.** A named human, at their seat, ... ok
test_the_shown_count_is_THIS_NOTICE_S_LINEAGE_not_the_card_s (packages.spine.tests.test_console_approve.ApproveRoute.test_the_shown_count_is_THIS_NOTICE_S_LINEAGE_not_the_card_s)
**THE P1-1 DEFECT, REFUSED ON THE READ SIDE.** A confession seals a ... ok
test_AN_EPOCH_MISSING_A_COMPONENT_IS_REFUSED (packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_AN_EPOCH_MISSING_A_COMPONENT_IS_REFUSED)
The referee over §5.7's list, which nothing exercised: a ... ok
test_AN_EXPIRED_CLAIM_NEVER_REACHES_THE_WIRE (packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_AN_EXPIRED_CLAIM_NEVER_REACHES_THE_WIRE)
§5.7: claims are *"single-claimant leases **with expiry**"*. ... ok
test_AN_UNCHANGED_EPOCH_PROCEEDS (packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_AN_UNCHANGED_EPOCH_PROCEEDS)
The fence must not refuse the lawful case, or it is the ... ok
test_A_COMMITTED_SEND_IS_NEVER_UN_EXECUTED (packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_A_COMMITTED_SEND_IS_NEVER_UN_EXECUTED)
**A door rewrote a COMMITTED send back to `pending`.** Two ... ok
test_A_FOREIGN_CLAIMANT_CANNOT_PROCEED (packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_A_FOREIGN_CLAIMANT_CANNOT_PROCEED)
Claims are single-claimant leases. A second worker holding ... ok
test_A_NEW_AUDIENCE_UNDER_THE_SAME_RELEASE_NEVER_REACHES_THE_WIRE (packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_A_NEW_AUDIENCE_UNDER_THE_SAME_RELEASE_NEVER_REACHES_THE_WIRE)
**THE EPOCH WAS SELF-REFERENTIAL AND A DOOR PROVED IT.** It ... ok
test_A_NOTICE_WITHDRAWN_AFTER_THE_COMPARISON_NEVER_REACHES_THE_WIRE (packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_A_NOTICE_WITHDRAWN_AFTER_THE_COMPARISON_NEVER_REACHES_THE_WIRE)
**THE FENCE'S OWN NOTICE LEG, witnessed where only the fence ... ok
test_A_RELEASE_CHANGED_AFTER_THE_COMPARISON_NEVER_REACHES_THE_WIRE (packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_A_RELEASE_CHANGED_AFTER_THE_COMPARISON_NEVER_REACHES_THE_WIRE)
§5.7: *"any revocation, freeze, cap change, or **release ... ok
test_A_REVOKED_AUTHORIZATION_BETWEEN_CLAIM_AND_WIRE_FAILS_CLOSED (packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_A_REVOKED_AUTHORIZATION_BETWEEN_CLAIM_AND_WIRE_FAILS_CLOSED)
§5.7's own reason for existing: *"a worker paused after its ... ok
test_EVERY_MALFORMED_RAIL_PAYLOAD_IS_REFUSED_NOT_CRASHED (packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_EVERY_MALFORMED_RAIL_PAYLOAD_IS_REFUSED_NOT_CRASHED)
§5.7 makes the outbox the rail for ALL external side effects, ... ok
test_THE_COMPARE_IS_INSIDE_THE_CLAIM_NOT_BEFORE_IT (packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_THE_COMPARE_IS_INSIDE_THE_CLAIM_NOT_BEFORE_IT)
*"compare-and-proceed inside the claim, not check-then-hope ... ok
test_THE_CONTRACT_REFUSES_AN_OPEN_TRANSACTION_NOT_JUST_A_MODE (packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_THE_CONTRACT_REFUSES_AN_OPEN_TRANSACTION_NOT_JUST_A_MODE)
**MY FIRST CONTRACT CHECKED `conn.autocommit` — THE MODE, NOT ... ok
test_THE_EPOCH_CARRIES_EVERY_COMPONENT_SECTION_5_7_NAMES (packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_THE_EPOCH_CARRIES_EVERY_COMPONENT_SECTION_5_7_NAMES)
§5.7 names FOUR: *"approval row + version, kill-switch/ ... ok
test_THE_TENANCY_GUARD_RUNS_ON_EVERY_ENTRY_POINT (packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_THE_TENANCY_GUARD_RUNS_ON_EVERY_ENTRY_POINT) ... ok
test_THE_WORKER_REREADS_THE_APPROVAL_RATHER_THAN_TRUSTING_THE_CLAIM (packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_THE_WORKER_REREADS_THE_APPROVAL_RATHER_THAN_TRUSTING_THE_CLAIM)
Lock 3 is an INDEPENDENT re-verification. A notice whose ... ok
test_the_FENCES_OWN_CLAIMANT_LEG_REFUSES_A_STOLEN_CLAIM (packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_the_FENCES_OWN_CLAIMANT_LEG_REFUSES_A_STOLEN_CLAIM)
**THE LOCK, NOT THE COURTESY — the leg `dispatch.py` calls "what ... ok
test_the_REREAD_IS_current_epoch_S_OWN_LEG_NOT_THE_FENCE_S (packages.spine.tests.test_notify_dispatch.AuthorizationEpoch.test_the_REREAD_IS_current_epoch_S_OWN_LEG_NOT_THE_FENCE_S)
**THE ISOLATING WITNESS FOR THE SIBLING ABOVE.** Its claim is ... ok
test_NO_ENDPOINT_or_opt_out_is_SUPPRESSED_and_sealed (packages.spine.tests.test_send_worker.SendWorker.test_NO_ENDPOINT_or_opt_out_is_SUPPRESSED_and_sealed) ... ok
test_RESUME_and_RELEASE_ask_the_seams_FIRST_too (packages.spine.tests.test_send_worker.SendWorker.test_RESUME_and_RELEASE_ask_the_seams_FIRST_too)
**N2c (door 4457 A2): the other two doors into the drive ask ... ok
test_a_BLANK_wire_is_NO_wire_refused_by_name (packages.spine.tests.test_send_worker.SendWorker.test_a_BLANK_wire_is_NO_wire_refused_by_name)
**N2c (door 4457 A4): a `wire` no reader can see would seal a ... ok
test_a_DECLARED_ONLY_person_is_ROWED_the_whole_shield (packages.spine.tests.test_send_worker.SendWorker.test_a_DECLARED_ONLY_person_is_ROWED_the_whole_shield)
F1: a declaration-only person (step-4 high_need — §5.5's ... ok
test_a_MID_LOOP_freeze_STOPS_the_next_send_typed (packages.spine.tests.test_send_worker.SendWorker.test_a_MID_LOOP_freeze_STOPS_the_next_send_typed)
F2: the kill switch bites between two wire calls — the ... ok
test_a_REFUSAL_is_failed_never_dressed_as_delivered (packages.spine.tests.test_send_worker.SendWorker.test_a_REFUSAL_is_failed_never_dressed_as_delivered) ... ok
test_a_REVOKED_declaration_is_WITHHELD_and_recorded (packages.spine.tests.test_send_worker.SendWorker.test_a_REVOKED_declaration_is_WITHHELD_and_recorded)
F7 (the re-door's new P1): a member who REVOKED their own ... ok
test_a_RE_POINTED_approval_is_refused_by_the_WIRE_BELT (packages.spine.tests.test_send_worker.SendWorker.test_a_RE_POINTED_approval_is_refused_by_the_WIRE_BELT)
**THE DOOR'S BLOCKING FINDING, THE WIRE'S OWN LAYER.** A ... ok
test_a_TAMPERED_artifact_fails_the_hash_AT_THE_WIRE (packages.spine.tests.test_send_worker.SendWorker.test_a_TAMPERED_artifact_fails_the_hash_AT_THE_WIRE)
What makes the seal a SEAL at the wire: `_drive_queued` ... ok
test_a_TRANSPORT_DEATH_is_outcome_ambiguous (packages.spine.tests.test_send_worker.SendWorker.test_a_TRANSPORT_DEATH_is_outcome_ambiguous) ... ok
test_a_notice_with_NO_signed_words_REFUSES_never_a_generic_line (packages.spine.tests.test_send_worker.SendWorker.test_a_notice_with_NO_signed_words_REFUSES_never_a_generic_line)
A LEGACY seal — sealed before piece 2, artifact without the ... ok
test_a_seam_that_declares_NO_WIRE_is_refused_BEFORE_THE_FENCE (packages.spine.tests.test_send_worker.SendWorker.test_a_seam_that_declares_NO_WIRE_is_refused_BEFORE_THE_FENCE)
**N2b (ruling 71; door 4448 A1): the export says which wire ... ok
test_an_EMAIL_ACCEPT_lands_at_DISPATCHED_and_SMS_IS_UNMOVED (packages.spine.tests.test_send_worker.SendWorker.test_an_EMAIL_ACCEPT_lands_at_DISPATCHED_and_SMS_IS_UNMOVED)
**§5.6a's EMAIL ROW, FINALLY WALKED (ARCHITECTURE.md:799).** ... ok
test_the_CEILING_holds_an_sms_row_can_never_claim_read (packages.spine.tests.test_send_worker.SendWorker.test_the_CEILING_holds_an_sms_row_can_never_claim_read)
F5: §5.6a's ratified honesty ceiling, now schema-held over the ... ok
test_the_CEILING_survives_the_TWO_STEP_bypass (packages.spine.tests.test_send_worker.SendWorker.test_the_CEILING_survives_the_TWO_STEP_bypass)
F8 (the door's probe, now the law's witness): the ceiling is ... ok
test_the_ENDPOINT_and_the_RECEIPT_are_history_not_fields (packages.spine.tests.test_send_worker.SendWorker.test_the_ENDPOINT_and_the_RECEIPT_are_history_not_fields)
0071 (the re-door's P2): the transition guard compared ONE ... ok
test_the_FENCE_still_governs_frozen_means_NOTHING_sends (packages.spine.tests.test_send_worker.SendWorker.test_the_FENCE_still_governs_frozen_means_NOTHING_sends) ... ok
test_the_HAPPY_path_dispatches_and_DLRs_confirm (packages.spine.tests.test_send_worker.SendWorker.test_the_HAPPY_path_dispatches_and_DLRs_confirm) ... ok
test_the_LITERAL_is_GONE_from_the_send_module (packages.spine.tests.test_send_worker.SendWorker.test_the_LITERAL_is_GONE_from_the_send_module)
The grep-witness the spec names: the literal string exists ... ok
test_the_WIRE_carries_the_SIGNED_body_plus_each_PERSONAL_link (packages.spine.tests.test_send_worker.SendWorker.test_the_WIRE_carries_the_SIGNED_body_plus_each_PERSONAL_link)
The happy path, byte-exact: every SMS body is the artifact's ... ok
test_A_FREEZE_THROWN_WHILE_A_ROW_IS_HELD_BITES_ON_RELEASE (packages.spine.tests.test_send_deferral.Deferral.test_A_FREEZE_THROWN_WHILE_A_ROW_IS_HELD_BITES_ON_RELEASE)
**THE KILL SWITCH MUST OUTLIVE THE HOLD.** A routine notice is ... ok
test_A_HELD_ROW_IS_RELEASED_and_is_NOT_STRANDED_FOREVER (packages.spine.tests.test_send_deferral.Deferral.test_A_HELD_ROW_IS_RELEASED_and_is_NOT_STRANDED_FOREVER)
**THE TRAP THE FIRST CURE BUILT.** Making the wire obey the ... ok
test_TRIPWIRE_the_ambiguity_sweep_never_reaches_a_HELD_row (packages.spine.tests.test_send_deferral.Deferral.test_TRIPWIRE_the_ambiguity_sweep_never_reaches_a_HELD_row)
**THIS IS A TRIPWIRE, NOT A DISCOVERY, AND THE DIFFERENCE IS ... ok
test_an_UNRATIFIED_urgency_word_is_REFUSED_at_the_draft (packages.spine.tests.test_send_deferral.Deferral.test_an_UNRATIFIED_urgency_word_is_REFUSED_at_the_draft)
A caller passing 'high' or 'p1' must meet the ratified ... ok
test_the_NOTICE_CARRIES_ITS_URGENCY_CLASS_from_the_draft (packages.spine.tests.test_send_deferral.Deferral.test_the_NOTICE_CARRIES_ITS_URGENCY_CLASS_from_the_draft)
Canon: "each notice carries an urgency class." Until 0075 none ... ok
test_the_WIRE_NEVER_PUSHES_A_DEFERRAL_BACK (packages.spine.tests.test_send_deferral.Deferral.test_the_WIRE_NEVER_PUSHES_A_DEFERRAL_BACK)
0075 refuses a lengthened deferral in SQL. This proves the ... ok
test_RESUME_verifies_the_epoch_too (packages.spine.tests.test_epoch_hold.EpochHold.test_RESUME_verifies_the_epoch_too)
`resume_send` is the other door into `_drive_queued` for a ... ok
test_a_CAP_LOWERED_MID_HOLD_refuses_the_release (packages.spine.tests.test_epoch_hold.EpochHold.test_a_CAP_LOWERED_MID_HOLD_refuses_the_release)
The door's own scenario, one person wide: the operator's stop ... ok
test_a_REVOCATION_MID_HOLD_refuses_the_release (packages.spine.tests.test_epoch_hold.EpochHold.test_a_REVOCATION_MID_HOLD_refuses_the_release)
No production writer of `revoked_at` exists yet (the revocation ... ok
test_the_sweep_CONTINUES_past_a_refused_notice (packages.spine.tests.test_epoch_hold.EpochHold.test_the_sweep_CONTINUES_past_a_refused_notice)
One campus's stop order must not silence another campus's ... ok
test_an_EXPIRY_THAT_PASSED_UNDER_THE_HOLD_refuses_AT_THE_HEAD (packages.spine.tests.test_epoch_hold.LegWitnesses.test_an_EXPIRY_THAT_PASSED_UNDER_THE_HOLD_refuses_AT_THE_HEAD)
**THE LEG THIS FILE'S OWN HEADER NEVER LEARNED.** The module ... ok
test_revoking_the_CASE_token_refuses_even_with_a_LIVE_policy_token (packages.spine.tests.test_epoch_hold.LegWitnesses.test_revoking_the_CASE_token_refuses_even_with_a_LIVE_policy_token)
THE RE-DOOR'S P0, as a witness. 0064 has the human sign TWO ... ok
test_the_FREEZE_leg_refuses_at_the_HEAD_and_records (packages.spine.tests.test_epoch_hold.LegWitnesses.test_the_FREEZE_leg_refuses_at_the_HEAD_and_records)
The head's freeze leg is DELIBERATELY redundant with `_move`'s ... ok
test_the_HEADS_OWN_FREEZE_LEG_refuses_DIRECTLY_BOTH_HALVES (packages.spine.tests.test_epoch_hold.LegWitnesses.test_the_HEADS_OWN_FREEZE_LEG_refuses_DIRECTLY_BOTH_HALVES)
**THE ISOLATING WITNESS FOR THE SIBLING BELOW, and it is not ... ok
test_the_STATE_leg_refuses_an_ENDED_notice_directly (packages.spine.tests.test_epoch_hold.LegWitnesses.test_the_STATE_leg_refuses_an_ENDED_notice_directly)
RACE-ONLY BY CONSTRUCTION, and stated as such: both callers ... ok
test_a_NULL_clock_row_on_an_ACTIVE_notice_is_swept (packages.spine.tests.test_epoch_hold.NullClockRows.test_a_NULL_clock_row_on_an_ACTIVE_notice_is_swept)
The strand: an urgent (parallel) notice's rows carry NO clock; ... ok
test_a_REFUSED_release_SEALS_delivery_release_refused (packages.spine.tests.test_q34_q35.Q34Q35.test_a_REFUSED_release_SEALS_delivery_release_refused) ... ok
test_the_SWEEPER_expires_a_notice_on_the_human_set_clock (packages.spine.tests.test_q34_q35.Q34Q35.test_the_SWEEPER_expires_a_notice_on_the_human_set_clock) ... ok
test_BOTH_SWITCHES_BUMP_THEIR_OWN_VERSION_ON_A_REAL_FLIP (packages.spine.tests.test_send_policy.SendPolicy.test_BOTH_SWITCHES_BUMP_THEIR_OWN_VERSION_ON_A_REAL_FLIP)
**FOUND UNWITNESSED BY THE .SQL SWEEP (C4-4, 2026-08-14).** ... ok
test_EXACTLY_150_proceeds_and_a_flip_flap_is_CAUGHT (packages.spine.tests.test_send_policy.SendPolicy.test_EXACTLY_150_proceeds_and_a_flip_flap_is_CAUGHT)
P2-2: the boundary is inclusive (exactly the ratified 150 ... ok
test_a_GLOBAL_freeze_REFUSES_AT_THE_RECOMPUTE_ITSELF (packages.spine.tests.test_send_policy.SendPolicy.test_a_GLOBAL_freeze_REFUSES_AT_THE_RECOMPUTE_ITSELF)
**THE ISOLATING TWIN OF THE SIBLING ABOVE, and the asymmetry it ... ok
test_a_GLOBAL_freeze_REFUSES_between_claim_and_wire (packages.spine.tests.test_send_policy.SendPolicy.test_a_GLOBAL_freeze_REFUSES_between_claim_and_wire)
**WHAT THIS ACTUALLY MEASURES, AFTER THE 2026-08-14 MUTATION ... ok
test_a_MISTYPED_switch_value_is_REFUSED_BY_THE_SCHEMA (packages.spine.tests.test_send_policy.SendPolicy.test_a_MISTYPED_switch_value_is_REFUSED_BY_THE_SCHEMA)
P0-1: `{"forzen": true}` — one typo throwing the switch at ... ok
test_a_TENANT_freeze_REFUSES_and_unfreeze_PROCEEDS_again (packages.spine.tests.test_send_policy.SendPolicy.test_a_TENANT_freeze_REFUSES_and_unfreeze_PROCEEDS_again) ... ok
test_an_OVER_CAP_audience_is_REFUSED_naming_the_second_approval (packages.spine.tests.test_send_policy.SendPolicy.test_an_OVER_CAP_audience_is_REFUSED_naming_the_second_approval) ... ok
test_the_FENCE_ITSELF_refuses_a_GLOBAL_throw_the_recompute_missed (packages.spine.tests.test_send_policy.SendPolicy.test_the_FENCE_ITSELF_refuses_a_GLOBAL_throw_the_recompute_missed)
**THE PLATFORM SWITCH'S OWN FENCE LEG, which had no witness.** ... ok
test_the_FENCE_ITSELF_refuses_a_throw_the_recompute_missed (packages.spine.tests.test_send_policy.SendPolicy.test_the_FENCE_ITSELF_refuses_a_throw_the_recompute_missed)
P0-2: the freeze legs are IN the fence's UPDATE WHERE, not ... ok
test_under_cap_unfrozen_PROCEEDS_and_the_cap_is_the_RATIFIED_150 (packages.spine.tests.test_send_policy.SendPolicy.test_under_cap_unfrozen_PROCEEDS_and_the_cap_is_the_RATIFIED_150) ... ok
test_exactly_the_ruled_six_with_honest_seeding (packages.spine.tests.test_send_classes.SendClasses.test_exactly_the_ruled_six_with_honest_seeding) ... ok
test_C1a_REFUSES_an_audience_owed_to_NOBODY (packages.spine.tests.test_confession.Confession.test_C1a_REFUSES_an_audience_owed_to_NOBODY)
**C1a's OWN no-harmed refusal, which nothing drove until the ... ok
test_C1as_refusal_names_a_twice_named_ghost_ONCE (packages.spine.tests.test_confession.Confession.test_C1as_refusal_names_a_twice_named_ghost_ONCE)
**`sorted({...})` — the SET — had no witness.** The dedupe claim ... ok
test_ONE_SEALED_CORRECTION_IS_CONFESSED_ONCE (packages.spine.tests.test_confession.Confession.test_ONE_SEALED_CORRECTION_IS_CONFESSED_ONCE)
**THE HARMED PERSON WAS TEXTED TWICE, AND D-034'S QUESTION HAD ... ok
test_TWO_THREADS_on_ONE_connection_confess_ONCE (packages.spine.tests.test_confession.Confession.test_TWO_THREADS_on_ONE_connection_confess_ONCE)
**THE SESSION LEASE IS RE-ENTRANT, WHICH IS THE HOLE NEITHER ... ok
test_a_CONNECTION_INSIDE_A_TRANSACTION_is_REFUSED_at_the_door (packages.spine.tests.test_confession.Confession.test_a_CONNECTION_INSIDE_A_TRANSACTION_is_REFUSED_at_the_door)
**THE ESCAPE BOTH LOCKS LEAVE OPEN, AND THE ROUND-3 DOOR ... ok
test_a_HARM_CORRECTION_does_NOT_transmit_through_a_STOP (packages.spine.tests.test_confession.Confession.test_a_HARM_CORRECTION_does_NOT_transmit_through_a_STOP)
**R1, THE LAW: A HARM_CORRECTION NEVER TRANSMITS THROUGH A STOP — ... ok
test_a_LEASE_THAT_WAS_NOT_HELD_AT_RELEASE_is_RAISED_AFTER_the_act (packages.spine.tests.test_confession.Confession.test_a_LEASE_THAT_WAS_NOT_HELD_AT_RELEASE_is_RAISED_AFTER_the_act)
**`if not released:` had no witness.** C1c's `finally` READS ... ok
test_a_SECOND_confession_does_not_STRAND_the_approved_FIRST_one (packages.spine.tests.test_confession.Confession.test_a_SECOND_confession_does_not_STRAND_the_approved_FIRST_one)
**THE RETRY DOOR THE C1b DOCSTRING PRESCRIBES, WALKED — AND IT ... ok
test_a_STALE_membership_is_SEALED_AS_STALE (packages.spine.tests.test_confession.Confession.test_a_STALE_membership_is_SEALED_AS_STALE)
**`stale=(now - as_of) > timedelta(seconds=freshness)` had no ... ok
test_a_STRANDED_first_attempt_does_not_block_the_real_confession (packages.spine.tests.test_confession.Confession.test_a_STRANDED_first_attempt_does_not_block_the_real_confession)
**THE DOCUMENTED STRAND MUST NOT BECOME A LOCKED DOOR.** C1c's ... ok
test_a_confession_sealing_does_not_STRAND_the_ordinary_notice (packages.spine.tests.test_confession.Confession.test_a_confession_sealing_does_not_STRAND_the_ordinary_notice)
The same leg the other way round: minting a confession must not ... ok
test_a_confession_that_records_NO_correction_reads_NONE_not_a_GUESS (packages.spine.tests.test_confession.Confession.test_a_confession_that_records_NO_correction_reads_NONE_not_a_GUESS)
The tie-back's `None` branch, and it is not a legacy strand: a ... ok
test_a_confession_under_an_ACTIVE_SEND_FREEZE_is_REFUSED (packages.spine.tests.test_confession.Confession.test_a_confession_under_an_ACTIVE_SEND_FREEZE_is_REFUSED)
Canon (ARCHITECTURE.md:695-698): the kill switch blocks new ... ok
test_a_confession_without_a_SEALED_CORRECTION_is_REFUSED (packages.spine.tests.test_confession.Confession.test_a_confession_without_a_SEALED_CORRECTION_is_REFUSED)
Four ways the event can fail to be a named human's naming of ... ok
test_a_correction_naming_NOBODY_or_NO_GUIDANCE_is_REFUSED (packages.spine.tests.test_confession.Confession.test_a_correction_naming_NOBODY_or_NO_GUIDANCE_is_REFUSED)
`issue_correction` lawfully records a correction with no harmed ... ok
test_a_delivery_row_OUTSIDE_the_sealed_set_is_counted_never_HARMED (packages.spine.tests.test_confession.Confession.test_a_delivery_row_OUTSIDE_the_sealed_set_is_counted_never_HARMED)
A delivery row for someone the correction never named is a reach ... ok
test_a_freeze_thrown_MID_ACT_refuses_and_rolls_the_WHOLE_act_back (packages.spine.tests.test_confession.Confession.test_a_freeze_thrown_MID_ACT_refuses_and_rolls_the_WHOLE_act_back)
**THE FREEZE READ WAS CHECK-THEN-ACT, AND §5.7 ALREADY NAMED ... ok
test_a_harmed_member_with_no_membership_FAILS_LOUD (packages.spine.tests.test_confession.Confession.test_a_harmed_member_with_no_membership_FAILS_LOUD) ... ok
test_a_newer_snapshot_IN_THE_LINEAGE_makes_the_binding_REFUSE (packages.spine.tests.test_confession.Confession.test_a_newer_snapshot_IN_THE_LINEAGE_makes_the_binding_REFUSE)
The covenant's whole reason to exist — and 0086 narrows it to ... ok
test_an_EMAIL_ONLY_harmed_person_at_the_ESP_reads_PENDING (packages.spine.tests.test_confession.Confession.test_an_EMAIL_ONLY_harmed_person_at_the_ESP_reads_PENDING)
**D-034's QUESTION IS "DID WE TELL THAT PERSON?", AND ON EMAIL ... ok
test_an_expiry_already_past_or_without_a_clock_is_REFUSED (packages.spine.tests.test_confession.Confession.test_an_expiry_already_past_or_without_a_clock_is_REFUSED) ... ok
test_an_ordinary_approval_binds_ITS_OWN_lineage_not_the_confessions (packages.spine.tests.test_confession.Confession.test_an_ordinary_approval_binds_ITS_OWN_lineage_not_the_confessions)
**THE FALSEHOOD THE SPLIT EXISTS TO STOP.** Draft an ordinary ... ok
test_an_ordinary_reassessment_does_not_STRAND_the_approved_confession (packages.spine.tests.test_confession.Confession.test_an_ordinary_reassessment_does_not_STRAND_the_approved_confession)
**THE SECOND CONSEQUENCE, AND IT IS PERMANENT.** A confession ... ok
test_confessing_against_unsigned_guidance_is_refused (packages.spine.tests.test_confession.Confession.test_confessing_against_unsigned_guidance_is_refused) ... ok
test_every_refusal_lands_BEFORE_the_irreversible_seal (packages.spine.tests.test_confession.Confession.test_every_refusal_lands_BEFORE_the_irreversible_seal)
**A REFUSAL AFTER C1a's SEAL LEAVES AN ORPHAN IN AN INSERT-ONLY ... ok
test_reassess_REFUSES_a_confession_notice (packages.spine.tests.test_confession.Confession.test_reassess_REFUSES_a_confession_notice)
**C1b's docstring already stated this law and NOTHING ENFORCED ... ok
test_the_ENTRY_freeze_read_refuses_BEFORE_anything_is_composed (packages.spine.tests.test_confession.Confession.test_the_ENTRY_freeze_read_refuses_BEFORE_anything_is_composed)
**C1b's ENTRY freeze read was subsumed too**, and by a guard ... ok
test_the_FREEZE_rides_the_APPROVAL_of_a_DIRECTLY_composed_confession (packages.spine.tests.test_confession.Confession.test_the_FREEZE_rides_the_APPROVAL_of_a_DIRECTLY_composed_confession)
**THE TWO-PERSON REQUIREMENT WAS A PROPERTY OF ONE FUNCTION, ... ok
test_the_LEASE_OUTLIVES_the_acts_own_TRANSACTIONS (packages.spine.tests.test_confession.Confession.test_the_LEASE_OUTLIVES_the_acts_own_TRANSACTIONS)
**SESSION-SCOPED IS THE LOAD-BEARING WORD, SO SOMETHING HAS TO ... ok
test_the_PRE_COMMIT_re_check_catches_a_freeze_thrown_AFTER_approval (packages.spine.tests.test_confession.Confession.test_the_PRE_COMMIT_re_check_catches_a_freeze_thrown_AFTER_approval)
**A GUARD THAT LANDS EARLIER STEALS THE OLDER GUARD'S WITNESS, ... ok
test_the_SUPPRESSED_confession_OPENS_the_restore_reach_task (packages.spine.tests.test_confession.Confession.test_the_SUPPRESSED_confession_OPENS_the_restore_reach_task)
**R1's SECOND HALF: THE OBLIGATION SURVIVES, AND IT OPENS A TASK A ... ok
test_the_TALLY_REFUSES_a_confession_NO_HUMAN_HAS_SIGNED (packages.spine.tests.test_confession.Confession.test_the_TALLY_REFUSES_a_confession_NO_HUMAN_HAS_SIGNED)
**`if snapshot_id is None:` in `confession_reach` had no ... ok
test_the_approver_and_reason_are_the_correction_humans_sealed (packages.spine.tests.test_confession.Confession.test_the_approver_and_reason_are_the_correction_humans_sealed) ... ok
test_the_below_floor_refusal_is_C1bs_OWN_and_not_the_constructors (packages.spine.tests.test_confession.Confession.test_the_below_floor_refusal_is_C1bs_OWN_and_not_the_constructors)
**C1b's own urgency-floor check was fully subsumed.** Deleting ... ok
test_the_confession_approval_binds_EXACTLY_the_confession_snapshot (packages.spine.tests.test_confession.Confession.test_the_confession_approval_binds_EXACTLY_the_confession_snapshot) ... ok
test_the_confession_borrows_the_harming_notices_release (packages.spine.tests.test_confession.Confession.test_the_confession_borrows_the_harming_notices_release) ... ok
test_the_confession_dispatches_ANCHORED_TO_ITS_OWN_signed_world (packages.spine.tests.test_confession.Confession.test_the_confession_dispatches_ANCHORED_TO_ITS_OWN_signed_world)
**TWO LINEAGES DISAGREEING ABOUT THE RELEASE, TODAY** — the case ... ok
test_the_confession_does_not_collide_with_the_harming_audience (packages.spine.tests.test_confession.Confession.test_the_confession_does_not_collide_with_the_harming_audience) ... ok
test_the_confession_flies_on_the_CALLERS_expiry_not_D6s_default (packages.spine.tests.test_confession.Confession.test_the_confession_flies_on_the_CALLERS_expiry_not_D6s_default)
§5.6's triad is *owner · approval · expiry*, and C1b seats the ... ok
test_the_confession_names_exactly_the_harmed (packages.spine.tests.test_confession.Confession.test_the_confession_names_exactly_the_harmed) ... ok
test_the_confession_notice_is_safety_adjacent_so_A_never_holds_it (packages.spine.tests.test_confession.Confession.test_the_confession_notice_is_safety_adjacent_so_A_never_holds_it) ... ok
test_the_confession_reaches_EXACTLY_the_harmed_inside_the_window (packages.spine.tests.test_confession.Confession.test_the_confession_reaches_EXACTLY_the_harmed_inside_the_window)
**THE WHOLE OF C1, DRIVEN AS A PRODUCTION PATH.** A named human ... ok
test_the_confession_seals_the_CURRENT_belief_never_a_SUPERSEDED_one (packages.spine.tests.test_confession.Confession.test_the_confession_seals_the_CURRENT_belief_never_a_SUPERSEDED_one)
**`AND superseded_at IS NULL` had no witness.** C1a's own ... ok
test_the_double_arm_guard_is_SERIALISED_BY_A_SESSION_LEASE (packages.spine.tests.test_confession.Confession.test_the_double_arm_guard_is_SERIALISED_BY_A_SESSION_LEASE)
**THE GUARD WAS CHECK-THEN-ACT AND A DOOR PROVED IT ON TWO LIVE ... ok
test_the_double_arm_refusal_names_EVERY_prior_notice (packages.spine.tests.test_confession.Confession.test_the_double_arm_refusal_names_EVERY_prior_notice)
**A REFUSAL THAT LISTS SOME OF THE WORLD IS A REFUSAL THAT ... ok
test_the_guard_reads_the_BOUND_snapshot_never_a_RE_DERIVATION (packages.spine.tests.test_confession.Confession.test_the_guard_reads_the_BOUND_snapshot_never_a_RE_DERIVATION)
The guard asks "did this approval bind the confession?", and a ... ok
test_the_harmed_and_the_human_come_FROM_THE_SEALED_EVENT (packages.spine.tests.test_confession.Confession.test_the_harmed_and_the_human_come_FROM_THE_SEALED_EVENT)
**THE F1 BOUNDARY, CLOSED BY CONSTRUCTION.** The C1a door asked ... ok
test_the_reach_tally_names_EVERY_harmed_person_from_the_RECORD (packages.spine.tests.test_confession.Confession.test_the_reach_tally_names_EVERY_harmed_person_from_the_RECORD)
One tally row per harmed person, derived from the sealed stores ... ok
test_the_sealed_confession_cannot_be_corrected (packages.spine.tests.test_confession.Confession.test_the_sealed_confession_cannot_be_corrected) ... ok
test_the_tally_REFUSES_a_notice_that_is_not_a_confession (packages.spine.tests.test_confession.Confession.test_the_tally_REFUSES_a_notice_that_is_not_a_confession)
Pointed at the harming notice — an ordinary notice with a real ... ok
test_the_tie_back_READS_the_recorded_correction_never_a_GUESS (packages.spine.tests.test_confession.Confession.test_the_tie_back_READS_the_recorded_correction_never_a_GUESS)
**TWO CORRECTIONS NAMING THE SAME HARMED SET, WHICH IS THE ... ok
test_the_urgency_FLOOR_admits_critical_and_refuses_below_it (packages.spine.tests.test_confession.Confession.test_the_urgency_FLOOR_admits_critical_and_refuses_below_it)
Canon (ARCHITECTURE.md:636-641) says a harm_correction *"is ... ok
test_two_sibling_confessions_DISPATCH_INDEPENDENTLY (packages.spine.tests.test_confession.Confession.test_two_sibling_confessions_DISPATCH_INDEPENDENTLY)
Sibling confessions are two human acts, not two epochs of one: ... ok
test_EXPIRE_is_the_same_act_shape (packages.spine.tests.test_lifecycle.Lifecycle.test_EXPIRE_is_the_same_act_shape) ... ok
test_NEITHER_path_completes_protect_VACUOUSLY (packages.spine.tests.test_lifecycle.Lifecycle.test_NEITHER_path_completes_protect_VACUOUSLY)
`obligations_met` is `all()` over the audiences, and `all()` over ... ok
test_REJECTING_every_draft_NEVER_completes_the_protect_track (packages.spine.tests.test_lifecycle.Lifecycle.test_REJECTING_every_draft_NEVER_completes_the_protect_track)
**AC-1's D-057 NEGATIVE LEG — THE PROTECT-DISCHARGE LAW (§5.9, ... ok
test_RESOLVE_moves_seals_and_ENDS_the_held_rows_in_one_act (packages.spine.tests.test_lifecycle.Lifecycle.test_RESOLVE_moves_seals_and_ENDS_the_held_rows_in_one_act)
The whole point of D6 in one witness: ops clears the outage, ... ok
test_UNLAWFUL_moves_and_BLANK_actors_refuse (packages.spine.tests.test_lifecycle.Lifecycle.test_UNLAWFUL_moves_and_BLANK_actors_refuse) ... ok
test_WITHDRAW_FROM_APPROVED_recalls_supersedes_and_seals (packages.spine.tests.test_lifecycle.Lifecycle.test_WITHDRAW_FROM_APPROVED_recalls_supersedes_and_seals)
The fork in one witness: a named human ends an approved-but- ... ok
test_WITHDRAW_and_REJECT_are_draft_side_acts (packages.spine.tests.test_lifecycle.Lifecycle.test_WITHDRAW_and_REJECT_are_draft_side_acts)
(The rows-exist refusal in `_end_notice` is deliberately ... ok
test_a_COMPLETED_track_REFUSES_to_approve_a_resting_draft (packages.spine.tests.test_lifecycle.Lifecycle.test_a_COMPLETED_track_REFUSES_to_approve_a_resting_draft)
Door 4450 A2, probe G's shape. A routed card is drafted to ... ok
test_a_CONFESSION_OFF_the_live_span_is_REFUSED_and_ROUTED_to_reopen (packages.spine.tests.test_lifecycle.Lifecycle.test_a_CONFESSION_OFF_the_live_span_is_REFUSED_and_ROUTED_to_reopen)
Door 4463 A1, probe P3's shape. A completed card leaves `active` ... ok
test_a_CONFESSION_REOPENS_a_completed_track_and_the_stored_card_stays_lawful (packages.spine.tests.test_lifecycle.Lifecycle.test_a_CONFESSION_REOPENS_a_completed_track_and_the_stored_card_stays_lawful)
Door 4450 A1, probe H's shape — the presumed ruling (SR-7). A ... ok
test_a_CONFESSION_on_a_GUIDING_track_appends_its_audience_and_leaves_protect (packages.spine.tests.test_lifecycle.Lifecycle.test_a_CONFESSION_on_a_GUIDING_track_appends_its_audience_and_leaves_protect)
The other half of the edge: `guiding` stays `guiding` — the ... ok
test_a_CONFESSION_on_a_REOPENED_card_rides_the_FROZEN_audience (packages.spine.tests.test_lifecycle.Lifecycle.test_a_CONFESSION_on_a_REOPENED_card_rides_the_FROZEN_audience)
Door 4463 A2, settled by the hand on canon's letter (§5.9: *"a ... ok
test_a_CONFESSION_on_a_TERMINAL_whose_track_is_OPEN_is_REFUSED (packages.spine.tests.test_lifecycle.Lifecycle.test_a_CONFESSION_on_a_TERMINAL_whose_track_is_OPEN_is_REFUSED)
Door 4471 A2, its P6 shape: `(closed_not_campus, guiding, ... ok
test_a_CONFESSION_refused_OFF_the_live_span_seals_NOTHING_first (packages.spine.tests.test_lifecycle.Lifecycle.test_a_CONFESSION_refused_OFF_the_live_span_seals_NOTHING_first)
Door 4471 A1, its C1 driven through the console. A completed card ... ok
test_a_DISCHARGE_holding_the_card_makes_a_racing_APPROVAL_refuse (packages.spine.tests.test_lifecycle.Lifecycle.test_a_DISCHARGE_holding_the_card_makes_a_racing_APPROVAL_refuse)
The other order. The discharge holds the card lock through its ... ok
test_a_REASSESSMENT_taking_the_LAST_notice_out_of_flight_completes (packages.spine.tests.test_lifecycle.Lifecycle.test_a_REASSESSMENT_taking_the_LAST_notice_out_of_flight_completes)
Door 4463 A6, probe P6's shape. A guiding card's first notice ... ok
test_a_RESOLVED_notice_marks_its_audience_SERVED_and_the_card_reaches_protect_complete (packages.spine.tests.test_lifecycle.Lifecycle.test_a_RESOLVED_notice_marks_its_audience_SERVED_and_the_card_reaches_protect_complete)
D-6's positive witness over REAL rows. A card where routing leaves ... ok
test_a_RESTING_draft_on_a_card_that_has_LEFT_the_live_span_is_REFUSED (packages.spine.tests.test_lifecycle.Lifecycle.test_a_RESTING_draft_on_a_card_that_has_LEFT_the_live_span_is_REFUSED)
Door 4471 O1, its §6(1) normal path. A routed card is drafted to ... ok
test_a_WITHDRAWN_approved_notice_CANNOT_FLY (packages.spine.tests.test_lifecycle.Lifecycle.test_a_WITHDRAWN_approved_notice_CANNOT_FLY)
The safety property: the wrong approval is now recallable AND ... ok
test_a_ZERO_audience_estimate_RESTS_and_a_card_off_the_track_is_NOT_moved (packages.spine.tests.test_lifecycle.Lifecycle.test_a_ZERO_audience_estimate_RESTS_and_a_card_off_the_track_is_NOT_moved)
The mover's two quiet cases. An estimate that names nobody moves ... ok
test_an_APPROVAL_holding_its_locks_makes_a_racing_DISCHARGE_refuse (packages.spine.tests.test_lifecycle.Lifecycle.test_an_APPROVAL_holding_its_locks_makes_a_racing_DISCHARGE_refuse)
Door 4482 A2, its P9 exactly. Before U11j the discharge's ... ok
test_an_APPROVED_notice_on_a_card_OFF_the_live_span_is_never_ARMED (packages.spine.tests.test_lifecycle.Lifecycle.test_an_APPROVED_notice_on_a_card_OFF_the_live_span_is_never_ARMED)
Door 4482 A5: `_arm_approved` read no card, so the one writer of ... ok
test_on_a_REOPENED_card_only_the_CORRECTIONS_notice_is_approved (packages.spine.tests.test_lifecycle.Lifecycle.test_on_a_REOPENED_card_only_the_CORRECTIONS_notice_is_approved)
Door 4482 A1, settled on canon's letter: §5.9's reopen opens *"a ... ok
test_re_running_the_ASSESSMENT_on_a_COMPLETED_card_leaves_the_axis (packages.spine.tests.test_lifecycle.Lifecycle.test_re_running_the_ASSESSMENT_on_a_COMPLETED_card_leaves_the_axis)
Door 4450 A5 (i): `_estimate_and_guide` is a compare-and-swap on ... ok
test_route_409_for_a_non_approved_notice_and_422_for_blank_reason (packages.spine.tests.test_lifecycle.Lifecycle.test_route_409_for_a_non_approved_notice_and_422_for_blank_reason)
The wrong-state CAS refusal is a 409 (distinct from the 404 miss); ... ok
test_route_DERIVES_the_withdrawer_from_the_session_NOT_the_body (packages.spine.tests.test_lifecycle.Lifecycle.test_route_DERIVES_the_withdrawer_from_the_session_NOT_the_body)
A reason-only body + the session → the seal names the SESSION ... ok
test_route_REFUSES_a_body_that_TRIES_to_name_a_withdrawer (packages.spine.tests.test_lifecycle.Lifecycle.test_route_REFUSES_a_body_that_TRIES_to_name_a_withdrawer)
The withdraw door's parity nit, taken as the honest posture: a body ... ok
test_route_REFUSES_without_a_session (packages.spine.tests.test_lifecycle.Lifecycle.test_route_REFUSES_without_a_session)
No cookie → the acting-plane guard's flat 401, before any notice ... ok
test_route_WITHDRAWS_and_seals_the_SESSION_operator (packages.spine.tests.test_lifecycle.Lifecycle.test_route_WITHDRAWS_and_seals_the_SESSION_operator)
POST /api/console/notices/{id}/withdraw behind require_operator: ... ok
test_route_flat_404_for_a_notice_this_seat_cannot_see (packages.spine.tests.test_lifecycle.Lifecycle.test_route_flat_404_for_a_notice_this_seat_cannot_see)
A nonexistent (or cross-tenant — the same tenant-scoped miss) id ... ok
test_the_PAGE_finally_meets_a_REAL_resolved_notice (packages.spine.tests.test_lifecycle.Lifecycle.test_the_PAGE_finally_meets_a_REAL_resolved_notice)
The page's over-state messages were built and witnessed against ... ok
test_the_seal_SURVIVES_THE_FOLD_into_the_chain_itself (packages.spine.tests.test_lifecycle.Lifecycle.test_the_seal_SURVIVES_THE_FOLD_into_the_chain_itself)
**THE DOOR'S P0, AS A WITNESS.** The first version sealed with ... ok
test_withdraw_from_approved_REFUSES_a_non_approved_notice (packages.spine.tests.test_lifecycle.Lifecycle.test_withdraw_from_approved_REFUSES_a_non_approved_notice)
The CAS: withdraw-from-approved moves ONLY from 'approved'. A draft ... ok
test_withdraw_from_approved_REFUSES_blank_reason_and_actor (packages.spine.tests.test_lifecycle.Lifecycle.test_withdraw_from_approved_REFUSES_blank_reason_and_actor) ... ok
test_withdraw_from_approved_is_LOOKUPERROR_for_a_ghost (packages.spine.tests.test_lifecycle.Lifecycle.test_withdraw_from_approved_is_LOOKUPERROR_for_a_ghost)
A notice this tenant cannot see (absent / cross-tenant) is a ... ok
test_UNSET_is_unconfigured_and_NAMES_the_variable (packages.spine.tests.test_worker_seams.AssembleSigner.test_UNSET_is_unconfigured_and_NAMES_the_variable) ... ok
test_a_BROKEN_authority_refuses_BEFORE_any_connection (packages.spine.tests.test_worker_seams.AssembleSigner.test_a_BROKEN_authority_refuses_BEFORE_any_connection) ... ok
test_a_LOCAL_TSA_signs_a_token_its_own_CA_verifies (packages.spine.tests.test_worker_seams.AssembleSigner.test_a_LOCAL_TSA_signs_a_token_its_own_CA_verifies) ... ok
test_a_NAMED_authority_that_CANNOT_SIGN_REFUSES_the_boot (packages.spine.tests.test_worker_seams.AssembleSigner.test_a_NAMED_authority_that_CANNOT_SIGN_REFUSES_the_boot) ... ok
test_a_NAMED_directory_without_tsa_cnf_REFUSES_the_boot (packages.spine.tests.test_worker_seams.AssembleSigner.test_a_NAMED_directory_without_tsa_cnf_REFUSES_the_boot) ... ok
test_a_REPLY_verifies_against_ITS_OWN_query_only (packages.spine.tests.test_worker_seams.AssembleSigner.test_a_REPLY_verifies_against_ITS_OWN_query_only) ... ok
test_the_PIN_is_read_at_boot_and_REFUSES_what_it_does_not_verify (packages.spine.tests.test_worker_seams.AssembleSigner.test_the_PIN_is_read_at_boot_and_REFUSES_what_it_does_not_verify)
Door 4470 A5: `SPINE_TSA_CA` that was not a certificate, or was ... ok
test_ANOTHER_ca_alone_after_boot_is_NOT_trusted_the_PIN_is (packages.spine.tests.test_worker_seams.ProcessEntryAnchors.test_ANOTHER_ca_alone_after_boot_is_NOT_trusted_the_PIN_is)
~~"another CA after boot stores NOTHING until restored"~~ — true ... ok
test_ANOTHER_signer_after_boot_stores_NOTHING_until_restored (packages.spine.tests.test_worker_seams.ProcessEntryAnchors.test_ANOTHER_signer_after_boot_stores_NOTHING_until_restored) ... ok
test_a_WHOLE_other_authority_after_boot_stores_NOTHING_until_restored (packages.spine.tests.test_worker_seams.ProcessEntryAnchors.test_a_WHOLE_other_authority_after_boot_stores_NOTHING_until_restored)
Door 4465 A2: a signer and its OWN `ca.crt`, swapped in ... ok
test_card_1_ANCHORED_card_2_REFUSED_card_1_STAYS_COUNTED (packages.spine.tests.test_worker_seams.ProcessEntryAnchors.test_card_1_ANCHORED_card_2_REFUSED_card_1_STAYS_COUNTED)
F3, F5, F10 (door 4465 A1, the mid-loop case): one beat, two ... ok
test_the_BOOT_says_WHICH_authority_is_PINNED (packages.spine.tests.test_worker_seams.ProcessEntryAnchors.test_the_BOOT_says_WHICH_authority_is_PINNED)
Door 4470 A5: the pin, said aloud in these lines exactly — on a ... understanding: unconfigured — missing FIREWORKS_API_KEY, calendar_window
beat: {"lifecycle": {"expired": 0}, "last_inch": {"opened": 0, "standing": 0, "refused": 0}, "chain": {"sealed": 1, "quarantined": 0, "anchored": 0, "anchoring": "unconfigured"}, "workorder": {"drafted": 0, "in_flight": 0, "push_failed": 0, "elevated_withheld": 0, "stranded": 0, "failures": []}, "stale": {"notice_tasks": 0, "card_tasks": 0, "ack_tasks": 0, "routed_tasks": 0}}
understanding: unconfigured — missing FIREWORKS_API_KEY, calendar_window
beat: {"lifecycle": {"expired": 0}, "last_inch": {"opened": 0, "standing": 0, "refused": 0}, "chain": {"sealed": 0, "quarantined": 0, "anchored": 1, "anchoring": "on"}, "terminal": {"resolved": 0, "returned": 0, "held": []}, "workorder": {"drafted": 0, "in_flight": 0, "push_failed": 0, "elevated_withheld": 0, "stranded": 0, "failures": []}, "stale": {"notice_tasks": 0, "card_tasks": 0, "ack_tasks": 0, "routed_tasks": 0}}
understanding: unconfigured — missing FIREWORKS_API_KEY, calendar_window
beat: {"lifecycle": {"expired": 0}, "last_inch": {"opened": 0, "standing": 0, "refused": 0}, "chain": {"sealed": 0, "quarantined": 0, "anchored": 0, "anchoring": "on"}, "terminal": {"resolved": 0, "returned": 0, "held": []}, "workorder": {"drafted": 0, "in_flight": 0, "push_failed": 0, "elevated_withheld": 0, "stranded": 0, "failures": []}, "stale": {"notice_tasks": 0, "card_tasks": 0, "ack_tasks": 0, "routed_tasks": 0}}
ok
test_the_PROCESS_ENTRY_anchors_with_the_local_TSA_and_SAYS_when_not (packages.spine.tests.test_worker_seams.ProcessEntryAnchors.test_the_PROCESS_ENTRY_anchors_with_the_local_TSA_and_SAYS_when_not) ... understanding: unconfigured — missing FIREWORKS_API_KEY, calendar_window
beat: {"lifecycle": {"expired": 0}, "last_inch": {"opened": 0, "standing": 0, "refused": 0}, "chain": {"sealed": 1, "quarantined": 0, "anchored": 0, "anchoring": "unconfigured"}, "workorder": {"drafted": 0, "in_flight": 0, "push_failed": 0, "elevated_withheld": 0, "stranded": 0, "failures": []}, "stale": {"notice_tasks": 0, "card_tasks": 0, "ack_tasks": 0, "routed_tasks": 0}}
understanding: unconfigured — missing FIREWORKS_API_KEY, calendar_window
beat: {"lifecycle": {"expired": 0}, "last_inch": {"opened": 0, "standing": 0, "refused": 0}, "chain": {"sealed": 0, "quarantined": 0, "anchored": 1, "anchoring": "on"}, "terminal": {"resolved": 0, "returned": 0, "held": []}, "workorder": {"drafted": 0, "in_flight": 0, "push_failed": 0, "elevated_withheld": 0, "stranded": 0, "failures": []}, "stale": {"notice_tasks": 0, "card_tasks": 0, "ack_tasks": 0, "routed_tasks": 0}}
ok
test_a_KILLED_connection_then_a_RESTARTED_server_RECONNECT (packages.spine.tests.test_worker_seams.StandingWorkerReconnects.test_a_KILLED_connection_then_a_RESTARTED_server_RECONNECT) ... ok
test_a_NEGATIVE_interval_is_REFUSED_at_the_command_line (packages.spine.tests.test_worker_seams.StandingWorkerReconnects.test_a_NEGATIVE_interval_is_REFUSED_at_the_command_line) ... ok
test_a_STOP_BETWEEN_BEATS_EXITS_0_and_the_MARK_STAYS (packages.spine.tests.test_worker_seams.StandingWorkerReconnects.test_a_STOP_BETWEEN_BEATS_EXITS_0_and_the_MARK_STAYS) ... ok
test_a_STOP_during_the_BACKOFF_EXITS_0_with_the_server_DOWN (packages.spine.tests.test_worker_seams.StandingWorkerReconnects.test_a_STOP_during_the_BACKOFF_EXITS_0_with_the_server_DOWN) ... ok
test_an_ERROR_on_a_LIVE_connection_stays_ONE_ORGANS (packages.spine.tests.test_worker_seams.StandingWorkerReconnects.test_an_ERROR_on_a_LIVE_connection_stays_ONE_ORGANS) ... ok
test_a_channel_at_cap_does_not_block_a_channel_with_room (packages.spine.tests.test_drain_worker.DrainWorkerTest.test_a_channel_at_cap_does_not_block_a_channel_with_room) ... ok
test_a_partly_full_window_admits_exactly_its_remainder (packages.spine.tests.test_drain_worker.DrainWorkerTest.test_a_partly_full_window_admits_exactly_its_remainder) ... ok
test_a_row_with_no_source_channel_does_not_freeze_the_queue (packages.spine.tests.test_drain_worker.DrainWorkerTest.test_a_row_with_no_source_channel_does_not_freeze_the_queue) ... ok
test_a_row_written_without_the_column_is_landed_never_swept (packages.spine.tests.test_drain_worker.DrainWorkerTest.test_a_row_written_without_the_column_is_landed_never_swept) ... ok
test_a_standing_tick_drains_a_queue_no_arrival_would_touch (packages.spine.tests.test_drain_worker.DrainWorkerTest.test_a_standing_tick_drains_a_queue_no_arrival_would_touch) ... ok
test_a_tick_on_an_empty_queue_is_a_noop (packages.spine.tests.test_drain_worker.DrainWorkerTest.test_a_tick_on_an_empty_queue_is_a_noop) ... ok
test_a_tick_racing_arriving_members_cannot_exceed_the_cap (packages.spine.tests.test_drain_worker.DrainWorkerTest.test_a_tick_racing_arriving_members_cannot_exceed_the_cap) ... ok
test_a_tick_with_a_full_window_lands_nothing (packages.spine.tests.test_drain_worker.DrainWorkerTest.test_a_tick_with_a_full_window_lands_nothing) ... ok
test_concurrent_ticks_cannot_exceed_the_cap (packages.spine.tests.test_drain_worker.DrainWorkerTest.test_concurrent_ticks_cannot_exceed_the_cap) ... ok
test_no_channel_exceeds_its_cap_when_several_are_queued (packages.spine.tests.test_drain_worker.DrainWorkerTest.test_no_channel_exceeds_its_cap_when_several_are_queued) ... ok
test_one_tick_never_lands_more_than_the_cap (packages.spine.tests.test_drain_worker.DrainWorkerTest.test_one_tick_never_lands_more_than_the_cap) ... ok
test_poison_at_the_HEAD_of_the_queue_costs_only_itself (packages.spine.tests.test_drain_worker.DrainWorkerTest.test_poison_at_the_HEAD_of_the_queue_costs_only_itself) ... ok
test_poison_in_the_queue_never_stops_the_tick (packages.spine.tests.test_drain_worker.DrainWorkerTest.test_poison_in_the_queue_never_stops_the_tick) ... ok
test_the_queue_empties_as_the_window_rolls (packages.spine.tests.test_drain_worker.DrainWorkerTest.test_the_queue_empties_as_the_window_rolls) ... ok
test_ONE_CARD_walks_INTAKE_to_UNSENT_and_is_PROVABLE (packages.spine.tests.test_walk_join.JoinSeam.test_ONE_CARD_walks_INTAKE_to_UNSENT_and_is_PROVABLE) ... ok
test_A_BLANK_OWNER_IS_REFUSED (packages.spine.tests.test_walking_skeleton.WalkingSkeletonBackSeam.test_A_BLANK_OWNER_IS_REFUSED)
§5.6's triad is owner · approval · expiry. `record_approval` ... ok
test_A_REAL_CARD_WALKS_TO_AN_AUTHORIZED_BUT_UNSENT_OUTBOX_ITEM (packages.spine.tests.test_walking_skeleton.WalkingSkeletonBackSeam.test_A_REAL_CARD_WALKS_TO_AN_AUTHORIZED_BUT_UNSENT_OUTBOX_ITEM) ... ok
test_A_SPACE_WITH_NO_RESIDENTS_DRAFTS_NO_NOTICE (packages.spine.tests.test_walking_skeleton.WalkingSkeletonBackSeam.test_A_SPACE_WITH_NO_RESIDENTS_DRAFTS_NO_NOTICE)
§5.5: `no_impact` is an explicit, recorded determination, ... ok
test_STEP_2_NOT_RUN_IS_A_DISCLOSED_NARROWING_NOT_A_SILENT_FLOOR (packages.spine.tests.test_walking_skeleton.WalkingSkeletonBackSeam.test_STEP_2_NOT_RUN_IS_A_DISCLOSED_NARROWING_NOT_A_SILENT_FLOOR)
A door refused the first commit here for claiming "the six ... ok
test_THE_MACHINE_NEVER_APPROVES_ITS_OWN_DRAFT (packages.spine.tests.test_walking_skeleton.WalkingSkeletonBackSeam.test_THE_MACHINE_NEVER_APPROVES_ITS_OWN_DRAFT)
The covenant, witnessed directly: `assess_and_draft` produces ... ok
test_an_OPERATOR_ACCEPTS_RESPONSIBILITY_and_a_STRANGER_VERIFIES_IT (packages.spine.tests.test_journey_2_operator_accepts.OperatorAccepts.test_an_OPERATOR_ACCEPTS_RESPONSIBILITY_and_a_STRANGER_VERIFIES_IT) ... HTTP Request: POST http://testserver/api/reports "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/dispatch "HTTP/1.1 401 Unauthorized"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/dispatch "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/assign "HTTP/1.1 401 Unauthorized"
HTTP Request: POST http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/assign "HTTP/1.1 401 Unauthorized"
HTTP Request: POST http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/assign "HTTP/1.1 401 Unauthorized"
HTTP Request: POST http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/assign "HTTP/1.1 401 Unauthorized"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/session/whoami "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/session/whoami "HTTP/1.1 401 Unauthorized"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/logout "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/session/whoami "HTTP/1.1 401 Unauthorized"
HTTP Request: GET http://testserver/api/console/session/whoami "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/pages/c268a3f0-5b7d-4ab4-83f1-842169d50df6/acknowledge "HTTP/1.1 422 Unprocessable Entity"
HTTP Request: POST http://testserver/api/console/pages/c268a3f0-5b7d-4ab4-83f1-842169d50df6/acknowledge "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/pages/c268a3f0-5b7d-4ab4-83f1-842169d50df6/acknowledge "HTTP/1.1 409 Conflict"
HTTP Request: GET http://testserver/api/console/stale "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/assign "HTTP/1.1 422 Unprocessable Entity"
HTTP Request: POST http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/assign "HTTP/1.1 409 Conflict"
HTTP Request: POST http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/assign "HTTP/1.1 409 Conflict"
HTTP Request: POST http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/assign "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/assign "HTTP/1.1 409 Conflict"
HTTP Request: POST http://testserver/api/console/assignments/9e1d4ec3-4548-4950-b974-d369ab7d6737/acknowledge "HTTP/1.1 403 Forbidden"
HTTP Request: POST http://testserver/api/console/assignments/9e1d4ec3-4548-4950-b974-d369ab7d6737/reassign "HTTP/1.1 422 Unprocessable Entity"
HTTP Request: POST http://testserver/api/console/assignments/9e1d4ec3-4548-4950-b974-d369ab7d6737/reassign "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/assignments/9e1d4ec3-4548-4950-b974-d369ab7d6737/reassign "HTTP/1.1 409 Conflict"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/assignments/23a905c5-7d7e-48f1-abf2-e7b606a30b41/acknowledge "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/stale/580637c6-8dc9-438a-8625-fdd914bad629/resolve "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/stale/580637c6-8dc9-438a-8625-fdd914bad629/resolve "HTTP/1.1 409 Conflict"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/notices/12206591-cbdd-4cb0-8edf-7f6748e7cd94/instruction "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/notices/12206591-cbdd-4cb0-8edf-7f6748e7cd94/approve "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/notices/12206591-cbdd-4cb0-8edf-7f6748e7cd94/instruction "HTTP/1.1 409 Conflict"
HTTP Request: POST http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/attest-verification "HTTP/1.1 409 Conflict"
HTTP Request: POST http://testserver/api/console/work-orders/467d79d5-c0bd-4a27-9a7b-7aa02d34e89d/close "HTTP/1.1 422 Unprocessable Entity"
HTTP Request: POST http://testserver/api/console/work-orders/467d79d5-c0bd-4a27-9a7b-7aa02d34e89d/close "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/work-orders/467d79d5-c0bd-4a27-9a7b-7aa02d34e89d/close "HTTP/1.1 409 Conflict"
HTTP Request: POST http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/attest-verification "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/reports "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/cards/ac96630d-11f4-4918-879c-5262417285ef/ratify "HTTP/1.1 401 Unauthorized"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/cards/ac96630d-11f4-4918-879c-5262417285ef/ratify "HTTP/1.1 422 Unprocessable Entity"
HTTP Request: POST http://testserver/api/console/cards/ac96630d-11f4-4918-879c-5262417285ef/ratify "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/notices/64070376-1d81-4925-8289-43fa8e908b76/withdraw "HTTP/1.1 409 Conflict"
HTTP Request: POST http://testserver/api/console/notices/64070376-1d81-4925-8289-43fa8e908b76/approve "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/notices/64070376-1d81-4925-8289-43fa8e908b76/withdraw "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/cards/ac96630d-11f4-4918-879c-5262417285ef/ledger "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/ledger "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/corrections "HTTP/1.1 404 Not Found"
HTTP Request: POST http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/corrections "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/ledger "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/confessions "HTTP/1.1 422 Unprocessable Entity"
HTTP Request: POST http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/confessions "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/confessions "HTTP/1.1 409 Conflict"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/reports "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/route "HTTP/1.1 409 Conflict"
HTTP Request: POST http://testserver/api/console/cards/f0b7b91e-13fb-4bdf-a86c-da42daea4b83/route "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/reports "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/reopen "HTTP/1.1 409 Conflict"
HTTP Request: POST http://testserver/api/console/cards/cbdedf50-f183-437f-aadb-18f46942fd92/not-campus "HTTP/1.1 401 Unauthorized"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/cards/cbdedf50-f183-437f-aadb-18f46942fd92/not-campus "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/cards/cbdedf50-f183-437f-aadb-18f46942fd92/reopen "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/dispatch "HTTP/1.1 401 Unauthorized"
HTTP Request: GET http://testserver/api/console/escalations "HTTP/1.1 401 Unauthorized"
HTTP Request: GET http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/ledger "HTTP/1.1 401 Unauthorized"
HTTP Request: GET http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/export "HTTP/1.1 401 Unauthorized"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/export "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/cards/a18ada09-56ba-470b-a9a2-61e48dfbb4d5/export "HTTP/1.1 200 OK"
ok
HTTP Request: POST http://testserver/webhooks/sms/inbound "HTTP/1.1 200 OK"
test_the_RECIPIENT_is_GUIDED_and_a_STRANGER_VERIFIES_what_REACHED_them (packages.spine.tests.test_journey_3_recipient_guided.RecipientGuided.test_the_RECIPIENT_is_GUIDED_and_a_STRANGER_VERIFIES_what_REACHED_them) ... HTTP Request: POST http://testserver/api/reports "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/cards/8c18fd8f-42de-4282-81ce-4a8c997db2ff/notices "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/notices/7f32d27f-f604-4ff4-a5e4-d99f40c10bac/approve "HTTP/1.1 401 Unauthorized"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/notices/7f32d27f-f604-4ff4-a5e4-d99f40c10bac/approve "HTTP/1.1 422 Unprocessable Entity"
HTTP Request: POST http://testserver/api/console/notices/7f32d27f-f604-4ff4-a5e4-d99f40c10bac/approve "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/cards/8c18fd8f-42de-4282-81ce-4a8c997db2ff/notices "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/n/692fa67d-3c4b-42d3-a2e2-44ab68b8e5ab "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/n/8b0e951a-ce32-4b42-be38-b04ff0e6bc61 "HTTP/1.1 404 Not Found"
HTTP Request: GET http://testserver/api/console/cards/8c18fd8f-42de-4282-81ce-4a8c997db2ff/notices "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/escalations "HTTP/1.1 401 Unauthorized"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/escalations "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/escalations "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/escalations/bc98661b-cf45-49a5-a18e-4cca53852e12/resolve "HTTP/1.1 422 Unprocessable Entity"
HTTP Request: POST http://testserver/api/console/escalations/bc98661b-cf45-49a5-a18e-4cca53852e12/resolve "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/escalations "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/sms/inbound "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/cards/8c18fd8f-42de-4282-81ce-4a8c997db2ff/ledger "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/cards/8c18fd8f-42de-4282-81ce-4a8c997db2ff/corrections "HTTP/1.1 422 Unprocessable Entity"
HTTP Request: POST http://testserver/api/console/cards/8c18fd8f-42de-4282-81ce-4a8c997db2ff/corrections "HTTP/1.1 422 Unprocessable Entity"
HTTP Request: POST http://testserver/api/console/cards/8c18fd8f-42de-4282-81ce-4a8c997db2ff/corrections "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/cards/8c18fd8f-42de-4282-81ce-4a8c997db2ff/ledger "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/cards/8c18fd8f-42de-4282-81ce-4a8c997db2ff/confessions "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/stop-email/AAAAAAAAQACAAAAAAAAAAa-ebPX_9EABhYgmnR2OawmF6bX95WKE6_2w4uGqHyVJfn0bDsU5nbHRiyb0hxvj0w "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/escalations "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/cards/8c18fd8f-42de-4282-81ce-4a8c997db2ff/corrections "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/cards/8c18fd8f-42de-4282-81ce-4a8c997db2ff/ledger "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/cards/8c18fd8f-42de-4282-81ce-4a8c997db2ff/confessions "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/n/692fa67d-3c4b-42d3-a2e2-44ab68b8e5ab "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/cards/8c18fd8f-42de-4282-81ce-4a8c997db2ff/export "HTTP/1.1 401 Unauthorized"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/cards/8c18fd8f-42de-4282-81ce-4a8c997db2ff/export "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/cards/8c18fd8f-42de-4282-81ce-4a8c997db2ff/export "HTTP/1.1 200 OK"
ok
HTTP Request: POST http://testserver/webhooks/sms/inbound "HTTP/1.1 200 OK"
test_a_MAINTAINER_brings_a_FAILED_campus_back_and_a_STRANGER_verifies_the_night (packages.spine.tests.test_journey_4_maintainer_recovers.MaintainerRecovers.test_a_MAINTAINER_brings_a_FAILED_campus_back_and_a_STRANGER_verifies_the_night) ... HTTP Request: GET http://testserver/api/console/health "HTTP/1.1 401 Unauthorized"
HTTP Request: GET http://testserver/healthz "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/health "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/reports "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/health "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/health "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/reports "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/reports "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/reports "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/reports "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/health "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/intake/safety-posture "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/reports "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/cards/208b1173-fe23-4d06-b363-9865fd0658e5/ratify "HTTP/1.1 401 Unauthorized"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/cards/208b1173-fe23-4d06-b363-9865fd0658e5/ratify "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/notices/9a7b5b73-1ab6-40cd-ab8a-04467f196fec/approve "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/send-posture/freeze "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/send-posture/freeze/lift "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/escalations "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/escalations/042aa6e0-a8cc-4dae-99d2-1d433de24597/resolve "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/health "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/health "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/health "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/health "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/health "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/health "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/health "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/health "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/health "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/health "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/health "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/health "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/cards/fc8f63f4-da06-4d7a-9e48-9002de344570/export "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/cards/fc8f63f4-da06-4d7a-9e48-9002de344570/export "HTTP/1.1 200 OK"
ok
HTTP Request: POST http://testserver/webhooks/sms/inbound "HTTP/1.1 200 OK"
test_a_STRANGER_ESTABLISHES_WHAT_HAPPENED_and_REFUSES_every_REWRITE (packages.spine.tests.test_journey_5_verifier_establishes.VerifierEstablishes.test_a_STRANGER_ESTABLISHES_WHAT_HAPPENED_and_REFUSES_every_REWRITE) ... HTTP Request: POST http://testserver/api/reports "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/notices/2f19c065-98bf-4146-b2b5-0a02e86c1b3c/approve "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/notices/2f19c065-98bf-4146-b2b5-0a02e86c1b3c/resolve "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/cards/2b29ee10-4761-40c0-945b-0c3e02dab979/assign "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/assignments/5e3de34e-1690-4433-8228-759e6f0c822a/acknowledge "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/stale "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/stale/69a955b8-553f-4aed-9610-d6c306c81249/resolve "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/cards/2b29ee10-4761-40c0-945b-0c3e02dab979/attest-verification "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/cards/2b29ee10-4761-40c0-945b-0c3e02dab979/ledger "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/cards/2b29ee10-4761-40c0-945b-0c3e02dab979/corrections "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/cards/2b29ee10-4761-40c0-945b-0c3e02dab979/reopen "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/cards/2b29ee10-4761-40c0-945b-0c3e02dab979/ledger "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/cards/2b29ee10-4761-40c0-945b-0c3e02dab979/confessions "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/notices/844db661-daa3-47e9-95e1-edab12eac492/resolve "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/cards/2b29ee10-4761-40c0-945b-0c3e02dab979/export "HTTP/1.1 401 Unauthorized"
HTTP Request: GET http://testserver/api/console/cards/2b29ee10-4761-40c0-945b-0c3e02dab979/ledger "HTTP/1.1 401 Unauthorized"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/cards/00000000-0000-4000-8000-00000000d0e5/export "HTTP/1.1 404 Not Found"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/cards/2b29ee10-4761-40c0-945b-0c3e02dab979/export "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/api/console/session/login "HTTP/1.1 200 OK"
HTTP Request: GET http://testserver/api/console/cards/2b29ee10-4761-40c0-945b-0c3e02dab979/export "HTTP/1.1 200 OK"
ok
test_export_round_trips_through_a_FILE_and_a_tampered_FILE_fails (packages.spine.tests.test_proof_export.ProofExport.test_export_round_trips_through_a_FILE_and_a_tampered_FILE_fails) ... ok
test_the_same_store_yields_the_same_BYTES_across_a_PHYSICAL_REORDER (packages.spine.tests.test_proof_export.ProofExport.test_the_same_store_yields_the_same_BYTES_across_a_PHYSICAL_REORDER)
**P-1 (door 4470 §7): the export is ordered.** `export_sha256` ... ok
test_ELEVATED_overrides_the_window_BY_RULING (packages.spine.tests.test_cascade_wire.CascadeWire.test_ELEVATED_overrides_the_window_BY_RULING)
Q-32, ruled 2026-08-07: `elevated` OVERRIDES quiet hours. The ... ok
test_NO_email_adapter_means_NO_email_rows_ever_minted (packages.spine.tests.test_cascade_wire.CascadeWire.test_NO_email_adapter_means_NO_email_rows_ever_minted)
An email row minted with no seam configured would be STRANDED — ... ok
test_ROUTINE_by_day_sends_SMS_now_and_holds_EMAIL_for_the_window (packages.spine.tests.test_cascade_wire.CascadeWire.test_ROUTINE_by_day_sends_SMS_now_and_holds_EMAIL_for_the_window) ... ok
test_ROUTINE_in_the_window_holds_BOTH_legs_to_the_windows_end (packages.spine.tests.test_cascade_wire.CascadeWire.test_ROUTINE_in_the_window_holds_BOTH_legs_to_the_windows_end) ... ok
test_ROUTINE_with_NO_campus_clock_REFUSES_loudly_pre_mint (packages.spine.tests.test_cascade_wire.CascadeWire.test_ROUTINE_with_NO_campus_clock_REFUSES_loudly_pre_mint)
Q-31's runtime backstop. The founder ruled the timezone an ... ok
test_a_CAMPUS_CLOCK_THAT_IS_NOT_A_REAL_ZONE_IS_REFUSED_AT_THE_SCHEMA (packages.spine.tests.test_cascade_wire.CascadeWire.test_a_CAMPUS_CLOCK_THAT_IS_NOT_A_REAL_ZONE_IS_REFUSED_AT_THE_SCHEMA)
**FOUND UNWITNESSED BY THE .SQL SWEEP (C4-4, 2026-08-14).** ... ok
test_a_COMPLAINT_SUPPRESSION_STOPS_the_NEXT_ROUTINE_EMAIL (packages.spine.tests.test_cascade_wire.CascadeWire.test_a_COMPLAINT_SUPPRESSION_STOPS_the_NEXT_ROUTINE_EMAIL)
**FOUNDER RULING 7's OTHER HALF — where the person feels it.** ... ok
test_a_HARM_CORRECTION_is_never_held_BY_ITS_OWN_ROW (packages.spine.tests.test_cascade_wire.CascadeWire.test_a_HARM_CORRECTION_is_never_held_BY_ITS_OWN_ROW)
**PIECE A HAD A LAW AND NO CALLER.** `plan_channels` has taken ... ok
test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED (packages.spine.tests.test_cascade_wire.CascadeWire.test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED)
**0089's ANCHOR, AT THE WIRE.** Q-28's prefetch window has to ... ok
test_the_COUNT_BELT_survives_two_channels_without_going_negative (packages.spine.tests.test_cascade_wire.CascadeWire.test_the_COUNT_BELT_survives_two_channels_without_going_negative) ... ok
test_the_Q38_BAND_still_OVERRIDES_a_COMPLAINT_SUPPRESSION (packages.spine.tests.test_cascade_wire.CascadeWire.test_the_Q38_BAND_still_OVERRIDES_a_COMPLAINT_SUPPRESSION)
**Q-38 (RATIFIED 2026-08-08) RULES WHAT AN OPT-OUT CANNOT ... ok
test_CONCURRENT_ESP_retries_all_get_200_and_ONE_seal (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_CONCURRENT_ESP_retries_all_get_200_and_ONE_seal)
THE EMAIL-LADDER DOOR'S F1, made a witness: two SIMULTANEOUS ... HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
ok
test_a_BAD_BODY_is_refused_422_with_nothing_echoed_under_a_root_path_too (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_BAD_BODY_is_refused_422_with_nothing_echoed_under_a_root_path_too)
Door 4455 A5: `{"d4455": "\ud800"}` answered 500, because ... ok
test_a_BOUNCE_AFTER_carrier_delivered_dies_LOUDLY_at_the_SCHEMA (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_BOUNCE_AFTER_carrier_delivered_dies_LOUDLY_at_the_SCHEMA)
`carrier_delivered → failed` is not in the edge list and this ... ok
test_a_BOUNCE_BEFORE_the_MX_EVER_ANSWERED_is_failed (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_BOUNCE_BEFORE_the_MX_EVER_ANSWERED_is_failed)
The ESP took it and the mailbox refused it — the message never ... ok
test_a_BOUNCE_LOSING_ITS_RACE_TO_A_DELIVERY_STILL_LANDS (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_BOUNCE_LOSING_ITS_RACE_TO_A_DELIVERY_STILL_LANDS)
**THE LOST RACE IS THE SAME FACT ONLY WHEN BOTH RACERS CARRY ... HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
email webhook: delivered event refused — a 'email' delivery at 'failed' has no lawful move for a provider 'delivered' — §5.6a licenses no such rung, and a late contradiction to a state already recorded is refused loudly rather than written over — and ANOTHER PROVIDER EVENT put the row at 'failed' while this one was deciding, so this 'delivered' is NOT on the record
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
email webhook: delivered event refused — a 'email' delivery at 'failed' has no lawful move for a provider 'delivered' — §5.6a licenses no such rung, and a late contradiction to a state already recorded is refused loudly rather than written over — and ANOTHER PROVIDER EVENT put the row at 'failed' while this one was deciding, so this 'delivered' is NOT on the record
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
email webhook: delivered event refused — a 'email' delivery at 'failed' has no lawful move for a provider 'delivered' — §5.6a licenses no such rung, and a late contradiction to a state already recorded is refused loudly rather than written over — and ANOTHER PROVIDER EVENT put the row at 'failed' while this one was deciding, so this 'delivered' is NOT on the record
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
email webhook: delivered event refused — a 'email' delivery at 'failed' has no lawful move for a provider 'delivered' — §5.6a licenses no such rung, and a late contradiction to a state already recorded is refused loudly rather than written over — and ANOTHER PROVIDER EVENT put the row at 'failed' while this one was deciding, so this 'delivered' is NOT on the record
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
email webhook: delivered event refused — a 'email' delivery at 'failed' has no lawful move for a provider 'delivered' — §5.6a licenses no such rung, and a late contradiction to a state already recorded is refused loudly rather than written over — and ANOTHER PROVIDER EVENT put the row at 'failed' while this one was deciding, so this 'delivered' is NOT on the record
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
email webhook: delivered event refused — a 'email' delivery at 'failed' has no lawful move for a provider 'delivered' — §5.6a licenses no such rung, and a late contradiction to a state already recorded is refused loudly rather than written over — and ANOTHER PROVIDER EVENT put the row at 'failed' while this one was deciding, so this 'delivered' is NOT on the record
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
email webhook: delivered event refused — a 'email' delivery at 'failed' has no lawful move for a provider 'delivered' — §5.6a licenses no such rung, and a late contradiction to a state already recorded is refused loudly rather than written over — and ANOTHER PROVIDER EVENT put the row at 'failed' while this one was deciding, so this 'delivered' is NOT on the record
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
email webhook: delivered event refused — a 'email' delivery at 'failed' has no lawful move for a provider 'delivered' — §5.6a licenses no such rung, and a late contradiction to a state already recorded is refused loudly rather than written over — and ANOTHER PROVIDER EVENT put the row at 'failed' while this one was deciding, so this 'delivered' is NOT on the record
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
email webhook: delivered event refused — a 'email' delivery at 'failed' has no lawful move for a provider 'delivered' — §5.6a licenses no such rung, and a late contradiction to a state already recorded is refused loudly rather than written over — and ANOTHER PROVIDER EVENT put the row at 'failed' while this one was deciding, so this 'delivered' is NOT on the record
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
email webhook: delivered event refused — a 'email' delivery at 'failed' has no lawful move for a provider 'delivered' — §5.6a licenses no such rung, and a late contradiction to a state already recorded is refused loudly rather than written over — and ANOTHER PROVIDER EVENT put the row at 'failed' while this one was deciding, so this 'delivered' is NOT on the record
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
email webhook: delivered event refused — a 'email' delivery at 'failed' has no lawful move for a provider 'delivered' — §5.6a licenses no such rung, and a late contradiction to a state already recorded is refused loudly rather than written over — and ANOTHER PROVIDER EVENT put the row at 'failed' while this one was deciding, so this 'delivered' is NOT on the record
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
email webhook: delivered event refused — a 'email' delivery at 'failed' has no lawful move for a provider 'delivered' — §5.6a licenses no such rung, and a late contradiction to a state already recorded is refused loudly rather than written over — and ANOTHER PROVIDER EVENT put the row at 'failed' while this one was deciding, so this 'delivered' is NOT on the record
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
email webhook: delivered event refused — a 'email' delivery at 'failed' has no lawful move for a provider 'delivered' — §5.6a licenses no such rung, and a late contradiction to a state already recorded is refused loudly rather than written over — and ANOTHER PROVIDER EVENT put the row at 'failed' while this one was deciding, so this 'delivered' is NOT on the record
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
email webhook: delivered event refused — a 'email' delivery at 'failed' has no lawful move for a provider 'delivered' — §5.6a licenses no such rung, and a late contradiction to a state already recorded is refused loudly rather than written over — and ANOTHER PROVIDER EVENT put the row at 'failed' while this one was deciding, so this 'delivered' is NOT on the record
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
email webhook: delivered event refused — a 'email' delivery at 'failed' has no lawful move for a provider 'delivered' — §5.6a licenses no such rung, and a late contradiction to a state already recorded is refused loudly rather than written over — and ANOTHER PROVIDER EVENT put the row at 'failed' while this one was deciding, so this 'delivered' is NOT on the record
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
ok
test_a_COMPLAINT_AFTER_A_BOUNCE_still_SUPPRESSES (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_COMPLAINT_AFTER_A_BOUNCE_still_SUPPRESSES)
**THE ORDERING LAW, HELD (the arc-B door's P2-1).** The ... ok
test_a_COMPLAINT_about_an_SMS_row_SUPPRESSES_NOTHING (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_COMPLAINT_about_an_SMS_row_SUPPRESSES_NOTHING)
**A CONSENT ACT MUST NOT BE INVENTED AT AN UNAUTHENTICATED ... ok
test_a_DELIVERED_primary_CANCELS_the_held_fallback (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_DELIVERED_primary_CANCELS_the_held_fallback) ... ok
test_a_DUPLICATE_BOUNCE_takes_the_SILENT_IDENTITY_RETURN (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_DUPLICATE_BOUNCE_takes_the_SILENT_IDENTITY_RETURN)
**LENS A's F1: THE TAIL CLAUSE TOLD A DUPLICATE ITS FACT WAS ... HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
ok
test_a_FAILED_primary_does_NOT_cancel_the_fallback (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_FAILED_primary_does_NOT_cancel_the_fallback)
The whole point of a fallback: if the primary FAILED, the ... ok
test_a_REPEATED_COMPLAINT_writes_NOTHING_NEW (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_REPEATED_COMPLAINT_writes_NOTHING_NEW)
SNS retries. The endpoint is already stopped and the row is ... ok
test_a_REPEATED_delivery_event_CHANGES_NOTHING_AT_ALL (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_REPEATED_delivery_event_CHANGES_NOTHING_AT_ALL)
**AN UNAUTHENTICATED PORT MUST NOT BE AN UNBOUNDED ... ok
test_a_sibling_AT_THE_WIRE_is_NOT_cancelled (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_a_sibling_AT_THE_WIRE_is_NOT_cancelled)
A sibling already sending/accepted may have bytes out; ... ok
test_an_ASYNC_BOUNCE_AFTER_the_MX_accepted_DEMOTES_the_row (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_an_ASYNC_BOUNCE_AFTER_the_MX_accepted_DEMOTES_the_row)
**"BOUNCES DEMOTE" IS THE TABLE'S OWN PHRASE**, and this is the ... ok
test_an_EMAIL_MX_ACCEPT_does_NOT_cancel_a_queued_SMS_sibling (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_an_EMAIL_MX_ACCEPT_does_NOT_cancel_a_queued_SMS_sibling)
**THE CANCEL IS KEYED ON THE RUNG REACHED, NOT THE WORD ... ok
test_an_ESP_COMPLAINT_SUPPRESSES_the_ENDPOINT_and_FAILS_the_row (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_an_ESP_COMPLAINT_SUPPRESSES_the_ENDPOINT_and_FAILS_the_row)
**FOUNDER RULING 7 (2026-08-11): THE COMPLAINT LANDS.** A ... ok
test_an_UNKNOWN_event_word_is_refused_by_naming_the_KNOWN_ones (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_an_UNKNOWN_event_word_is_refused_by_naming_the_KNOWN_ones)
Door 4466 A6: this refusal quoted the caller's word back ... HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 422 Unprocessable Entity"
ok
test_the_WEBHOOK_IS_NOT_AN_ENUMERATION_ORACLE (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_the_WEBHOOK_IS_NOT_AN_ENUMERATION_ORACLE)
An event about a ref this record has never seen answers BYTE ... HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
email webhook: delivered event refused — no delivery carries ref 'SES-nothing-here' — a DLR for a send this record does not know is refused, never absorbed
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
ok
test_the_WEBHOOK_is_IDEMPOTENT_on_the_ESPs_RETRY (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_the_WEBHOOK_is_IDEMPOTENT_on_the_ESPs_RETRY) ... HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 200 OK"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 422 Unprocessable Entity"
HTTP Request: POST http://testserver/webhooks/email/events "HTTP/1.1 422 Unprocessable Entity"
ok
test_the_LONGEST_walk_is_SHORTER_than_the_attempt_bound (packages.spine.tests.test_cascade_cancel.TheExhaustionBoundIsPinned.test_the_LONGEST_walk_is_SHORTER_than_the_attempt_bound) ... ok
test_a_ROUTINE_notice_HONORS_the_opt_out (packages.spine.tests.test_consent_carveout.ConsentCarveout.test_a_ROUTINE_notice_HONORS_the_opt_out) ... ok
test_an_URGENT_notice_REACHES_an_opted_out_member (packages.spine.tests.test_consent_carveout.ConsentCarveout.test_an_URGENT_notice_REACHES_an_opted_out_member) ... ok

----------------------------------------------------------------------
Ran 283 tests in 538.812s

OK
RESULT {"tests": 283, "failures": 0, "errors": 0, "skipped": 0, "failing_ids": [], "error_ids": []}
OWNED CLEANUP completed spine-intake-test-pg-4649
END 2026-09-28T00:52:13.857776+00:00

```

### landing

```text
check_landing: base ac26388c7d81  head ee64eed10b92  4 commit(s)  13 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 4 commit(s), parsed by `git interpret-trailers --parse`
  · ee64eed declares: unattended · rulings 77 89 99 100 · PR-28 · maker preparation; indepen
  · f1eb382 declares: unattended · rulings 77 89 99 100 · PR-28 · maker preparation; indepen
  · a044c9b declares: unattended · rulings 77 89 99 100 · PR-28 · maker preparation; indepen
  · 7fbe046 declares: unattended · rulings 77 89 99 100 · PR-28 · maker preparation; indepen
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 729 added line(s) in 13 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean

```

### archmap

```text
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration

```

### closure

```text
CLOSURE 2026-09-28T00:53:53.141433+00:00
git branch --show-current
exit: 0
codex/send-type-authority-r2


git rev-parse HEAD
exit: 0
ee64eed10b929eb0dd4154276876b1540dee39ed


git rev-parse HEAD^{tree}
exit: 0
a0a547ae0cec67767c6b648228e57d567bb0b508


git rev-parse refs/heads/codex/send-type-authority
exit: 0
1feb333b1ee4de77662d788a01ca6dbd6f883f7d


git status --short
exit: 0


source_clean: true
git diff --check ac26388c7d8173a6d0942dbbfb351a58ace913b3..ee64eed10b929eb0dd4154276876b1540dee39ed
exit: 0


packages/spine/notify/legacy_cases.py absent: true
tools/LEGACY_CASE_AUTHORITY.md absent: true
command: ['docker', 'ps', '-a', '--filter', 'name=^/spine-intake-test-pg-4649$', '--format', '{{.Names}}']
exit: 0


worker_absent: true

```

### send-type-core-door-static-4649.json

```text
{
  "base": "ac26388c7d8173a6d0942dbbfb351a58ace913b3",
  "final": "ee64eed10b929eb0dd4154276876b1540dee39ed",
  "replay": [
    {
      "original": "43d673d44846171663d32a7a06ffdceae6154284",
      "replay": "7fbe046030163ab9f039d77f51206774204bc3b9",
      "tree": "f9911a76c5a37e9989dffa6de5f78bfd3a1bfa34",
      "trees_equal": true,
      "author_and_date_equal": true,
      "author_date": "2026-09-28T05:30:26+05:30",
      "original_exists": true
    },
    {
      "original": "eee9ff1deeb338ccdab675e657f185bbf46a7f5a",
      "replay": "a044c9bb0465a61394943a64eea8b8f604d3f789",
      "tree": "fd61d010f8a5ceb9a321b8464ed540c5ec5175d6",
      "trees_equal": true,
      "author_and_date_equal": true,
      "author_date": "2026-09-28T05:40:15+05:30",
      "original_exists": true
    },
    {
      "original": "e173040592782d658b84b4510d1b424a5bddbd9f",
      "replay": "f1eb382f4f6f1d672a13c60f766d782681608f58",
      "tree": "ccf621de67e75ed0ee76f27d192e41157b531061",
      "trees_equal": true,
      "author_and_date_equal": true,
      "author_date": "2026-09-28T05:54:59+05:30",
      "original_exists": true
    },
    {
      "original": "1feb333b1ee4de77662d788a01ca6dbd6f883f7d",
      "replay": "ee64eed10b929eb0dd4154276876b1540dee39ed",
      "tree": "a0a547ae0cec67767c6b648228e57d567bb0b508",
      "trees_equal": true,
      "author_and_date_equal": true,
      "author_date": "2026-09-28T05:55:04+05:30",
      "original_exists": true
    }
  ],
  "assertion_preservation": [
    {
      "file": "test_confession.py",
      "old_assertion_calls": 248,
      "final_assertion_calls": 248,
      "missing_or_changed": 0
    },
    {
      "file": "test_console_approve.py",
      "old_assertion_calls": 50,
      "final_assertion_calls": 50,
      "missing_or_changed": 0
    },
    {
      "file": "test_epoch_hold.py",
      "old_assertion_calls": 29,
      "final_assertion_calls": 31,
      "missing_or_changed": 0
    },
    {
      "file": "test_notify_dispatch.py",
      "old_assertion_calls": 51,
      "final_assertion_calls": 51,
      "missing_or_changed": 0
    },
    {
      "file": "test_q34_q35.py",
      "old_assertion_calls": 10,
      "final_assertion_calls": 11,
      "missing_or_changed": 0
    },
    {
      "file": "test_walk_join.py",
      "old_assertion_calls": 19,
      "final_assertion_calls": 19,
      "missing_or_changed": 0
    },
    {
      "file": "test_walking_skeleton.py",
      "old_assertion_calls": 20,
      "final_assertion_calls": 20,
      "missing_or_changed": 0
    }
  ],
  "raw_token_test_file_byte_unchanged": true,
  "red_paths": [
    "packages/spine/tests/test_send_type_authority.py"
  ],
  "original_branch": "1feb333b1ee4de77662d788a01ca6dbd6f883f7d",
  "final_branch": "codex/send-type-authority-r2",
  "tracked_tree": "a0a547ae0cec67767c6b648228e57d567bb0b508",
  "helper_exists": false,
  "helper_doc_exists": false
}

```

### send-type-core-door-preservation-4649.json

```text
{
  "test_confession.py": {
    "base_assertion_nodes": 248,
    "final_assertion_nodes": 248,
    "missing_or_changed": 0
  },
  "test_console_approve.py": {
    "base_assertion_nodes": 50,
    "final_assertion_nodes": 50,
    "missing_or_changed": 0
  },
  "test_epoch_hold.py": {
    "base_assertion_nodes": 29,
    "final_assertion_nodes": 31,
    "missing_or_changed": 0
  },
  "test_notify_dispatch.py": {
    "base_assertion_nodes": 52,
    "final_assertion_nodes": 52,
    "missing_or_changed": 0
  },
  "test_q34_q35.py": {
    "base_assertion_nodes": 10,
    "final_assertion_nodes": 11,
    "missing_or_changed": 0
  },
  "test_walk_join.py": {
    "base_assertion_nodes": 19,
    "final_assertion_nodes": 19,
    "missing_or_changed": 0
  },
  "test_walking_skeleton.py": {
    "base_assertion_nodes": 20,
    "final_assertion_nodes": 20,
    "missing_or_changed": 0
  },
  "raw_token_test_blobs": [
    "a8ea183e7a0c466ccfe4490525377f4a1bd2a537",
    "a8ea183e7a0c466ccfe4490525377f4a1bd2a537"
  ],
  "regression_discovery": {
    "total": 283,
    "unique": 283,
    "modules": {
      "packages.spine.tests.test_notify_token": 20,
      "packages.spine.tests.test_notify_compose": 21,
      "packages.spine.tests.test_console_approve": 11,
      "packages.spine.tests.test_notify_dispatch": 17,
      "packages.spine.tests.test_send_worker": 20,
      "packages.spine.tests.test_send_deferral": 6,
      "packages.spine.tests.test_epoch_hold": 10,
      "packages.spine.tests.test_q34_q35": 2,
      "packages.spine.tests.test_send_policy": 10,
      "packages.spine.tests.test_send_classes": 1,
      "packages.spine.tests.test_confession": 53,
      "packages.spine.tests.test_lifecycle": 35,
      "packages.spine.tests.test_worker_seams": 18,
      "packages.spine.tests.test_drain_worker": 14,
      "packages.spine.tests.test_walk_join": 1,
      "packages.spine.tests.test_walking_skeleton": 5,
      "packages.spine.tests.test_journey_2_operator_accepts": 1,
      "packages.spine.tests.test_journey_3_recipient_guided": 1,
      "packages.spine.tests.test_journey_4_maintainer_recovers": 1,
      "packages.spine.tests.test_journey_5_verifier_establishes": 1,
      "packages.spine.tests.test_proof_export": 2,
      "packages.spine.tests.test_cascade_wire": 11,
      "packages.spine.tests.test_cascade_cancel": 20,
      "packages.spine.tests.test_consent_carveout": 2
    }
  }
}

```

### send-type-core-door-runner-4649.py

```text
import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
ROOT=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
assert os.environ['SPINE_TEST_WORKER']=='4649'
assert os.environ['PYTHONDONTWRITEBYTECODE']=='1'
sys.path.insert(0,str(ROOT))
from packages.spine.tests import db_util
assert db_util.CONTAINER=='spine-intake-test-pg-4649'
print('SOURCE',subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip(),flush=True)
print('RUNTIME',sys.version,'START',datetime.datetime.now(datetime.timezone.utc).isoformat(),flush=True)
try:
    suite=unittest.defaultTestLoader.loadTestsFromNames(sys.argv[1:])
    def walk(s):
        for t in s:
            if isinstance(t,unittest.TestSuite): yield from walk(t)
            else: yield t.id()
    print('DISCOVERY',json.dumps(list(walk(suite))),flush=True)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    print('RESULT',json.dumps({'tests':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'skipped':len(result.skipped),'failing_ids':[t.id() for t,_ in result.failures],'error_ids':[t.id() for t,_ in result.errors]}),flush=True)
finally:
    db_util.stop_db()
    print('OWNED CLEANUP completed',db_util.CONTAINER,flush=True)
print('END',datetime.datetime.now(datetime.timezone.utc).isoformat(),flush=True)
raise SystemExit(not result.wasSuccessful())

```
