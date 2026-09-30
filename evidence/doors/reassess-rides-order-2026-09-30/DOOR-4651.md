# PR67 independent implementation and witness review

Codex checker 4651, 2026-09-28. T2 cliff-adjacent, fictional local evidence. **SAFE within the recording-order scope and transaction profiles below.** No blocking implementation or witness finding identified. This is not a full-oracle, platform, deployment, parent-state or held-capability verdict.

I authored the earlier read-only feasibility, but none of this product change or its six witness methods. I read the frozen diff, complete new test module and existing locking/test machinery before the whole maker report. This verdict concerns that concrete implementation and independently exercised evidence; the feasibility is not its own independent signature. No agents spawned.

## Exact artifact and conservation

Base `425afb52904cb20c3d80e78440d21ded4b5e44f3`; reviewed head `a074ff4954224bd325c1e7c9dd2ed7b0bfefdb01`; tree `febdd9e9228fe2860504969128c9d23060556ebf`, in W2. Exactly three paths: reassess.py 22+/12−; new test_reassess_rides_order.py 209+/0−; generated ARCHITECTURE_MAP.md 2+/1−. Git-object comparison independently confirmed 1,474 unaffected existing paths, all 169 incumbent recursive test paths, and all 126 migration paths unchanged. There is no deleted path. The map count/name change accurately accounts for the one new module; regeneration check passed.

Exact SHA256:
- `packages/spine/notify/reassess.py`: `f7cb8a7e6e069519466f1f13b551f72804ddb465e3e5a24e227ecf784a9b1f88`.
- `packages/spine/tests/test_reassess_rides_order.py`: `96a9241857ff8075b2ac08a20a02f22afe042a6709bd88e1a619ca40f977f360`.
- `ARCHITECTURE_MAP.md`: `4b14db0b48325b8e8daaff152c34e5b9cf0927e03d574c91e0a8140fdac24f09`.

AST comparison independently establishes that the existing try/lock and exact baseline comparison were relocated intact from the invalidated/retouch branch into the common transaction. The preceding reassessment body, remaining retouch statements, rides branch, event insertion and return are unchanged. The product diff also adds the disclosed PR67 paragraph without deleting historical scope text. Changed working bytes equal the frozen Git objects. Final head/tree are unchanged; tracked diff and untracked inventory were empty. No source/index/ref/map edit was made by this review.

## Why this implementation satisfies the bounded rule

`notify/reassess.py:303–318` now holds `lock_notice_parent` and compares card, ordinary lineage, audience slot, approved state and **exact original approval ID** before either recording branch. `notify/locking.py:17–43` takes parent then child row locks and rechecks the locator identity. Both the addition and `impact.reassessed` insert remain inside the same transaction and therefore under those retained locks. The comparison closes the approved→pending→approved ABA, not merely a changed-state case.

Retouch's CAS and protect evaluation remain conditional. Rides does not move the notice, replace approval, complete protect or acquire new send authority. Criteria priority, identity resolution, assessment sealing, growth band and dispatch fences are unchanged. A fresh unlocked read would leave a race; the existing retained row-lock protocol is sufficient for the witnessed ordinary writers without table-wide or stronger global locking.

Q-19's “standing approval” rule (`fix_plan.md:18393–18416`; `ARCHITECTURE.md:588–597`) supports refusing a superseded rides claim. The independently sealed assessment already records that computation; the function is not required to fabricate a successful current rides event after its ceremony disappears. The short transaction still couples the two successful rides records. No event deletion, historical rewrite, automatic retry, new approval vocabulary or policy threshold is introduced.

**Exact parent-state boundary:** the helper reads base/protect, but this comparison does not test them. Its correctness for lawful withdrawal/discharge/completion schedules is not a general predicate against direct SQL manufacturing an inconsistent parent while preserving approved state and approval ID. Such a bypass defense is unclaimed. Neither a terminal-card probe nor broad isolation/pre-held-lock safety was added or inferred. Two rides against the same unchanged approval can still both record; deduplication remains outside scope. Full living audience, B2/B5, graph/mirror currency and the timing of the existing identity reads remain outside scope.

## Witness quality

The new class has six ordinary unittest methods, reusing selected helpers rather than inheriting the other class's test methods. Suite-integrity collection checks pass. Real assessment/draft/approval/reassessment/withdrawal/discharge producers and real SQL connections establish the schedules. There is no substituted query result, lock or producer, no fabricated immutable approval/snapshot, and no disabled trigger. Membership fixtures accumulate lawfully in the existing fictional space; each case adds one fresh reference after its own baseline approval.

The stale barrier is after the real historical-people query and before the common recording transaction, so the competitor can commit without a test-created lock deadlock. It retains the completed assessment. New approval and withdrawal winners are committed and read back before the old call resumes. The completion case first withdraws and discharges through actual producers, then verifies active/protect_complete plus discharged slot; it does not force an approved/complete tuple in SQL.

The reverse-order witness pauses after acquiring the actual parent lock, observes the competing withdrawal in `pg_blocking_pids`, then releases and verifies both successful acts in order. Parent-first winner cases similarly prove actual waiting under postgres and spine_app. Progress is not inferred from elapsed sleep or thread termination. The tests compare durable deltas and reassessment payloads as well as notices, approvals, snapshots, audiences and seal counts. The new-approval case preserves the winner's valid invalidation event and requires no extra stale event, rather than incorrectly requiring a global zero count.

Caller-owned transaction coverage checks that a second connection sees neither record before commit, that rollback restores the complete prior readback including the nested assessment, and that commit retains both records bound to the returned snapshot and original approval. This is a separate profile from the autocommit late-refusal cases, where the earlier assessment remains durable. No whole-call rollback or forced outer commit is promised.

## Maker evidence audit

All 31 original maker-manifest entries independently passed byte-count and SHA256 checks. The full maker report was read after source. Raw red stdout/stderr and result show two actual assertion failures, zero setup/errors, 2 methods in 15.473s: the old product returned rides after replacement approval and after withdrawal, appending the wrong addition/reassessment records. These are discriminatory REDs, not import failures.

The raw green run contains 36 methods in 63.360s, with all eight new subcase records among 30 WRITER_WITNESS records. It ran on the tests commit with product working changes, not on the final product commit. Independently checked source/test hashes match the final frozen objects exactly; the red test bytes also match the final test. Therefore the byte identity supports the maker's working-tree run without relabeling its recorded HEAD. Root red observation set contains one ID/volume with two absence records; green contains four IDs/volumes and eight absence records. All reported absence values are true. These are the maker's sampled receipts, not my own execution or a universal resource census.

The original authoring helper had already committed the tests when its protective assertion expected 14 lines but found 13, before writing product. The original helper and r2 are retained. The initial 31-entry manifest did not include a standalone contemporaneous traceback. I asked for the missing evidence; root supplied `reassess-rides-authoring-first-failure-transcript.json`, 7,065 bytes, SHA256 `57d35ac93dcf0952a64042bbf1e1dfce7470b9c4038cd10de4de03b003fcd075`. I read and verified it. It is explicitly a **retrospective extraction** of original call/output timestamps, including exit 1 / `AssertionError: 13`, with two extraction-shape failures disclosed. It is not a rerun or an original standalone capture. The original 31-entry manifest remains unchanged and the supplemental receipt is separately retained.

## Independent execution and checks

Under the exclusive worker82 lease, I ran the unchanged new module (6 methods), unchanged old reassess module (4), and unchanged older-baseline writer-order control (1): **11 methods OK in 47.567s**. Full stdout/stderr, exact argv/environment, original controller and all Docker calls are retained. `SPINE_TEST_WORKER=82` and `PYTHONDONTWRITEBYTECODE=1`; the launch receipt records actual `SPINE_WORKER` presence/value separately. No actual provider call was made.

The nine independent WRITER_WITNESS records show:
- caller rollback: no extra snapshot/delta/reassessed record; caller commit: one additional snapshot plus one delta/event;
- withdrawal and lawful completion winners: ValueError, zero delta/event, prior assessment retained;
- replacement approval winner: ValueError, newer approval retained, exactly its one invalidation event and no stale addition;
- parent-first cases in both roles: `blocked_by_first`, winner withdrawal succeeds, stale rides refuses, no delta/event;
- rides-first: `blocked_by_first`, one valid addition/event then successful later withdrawal;
- retained invalidation/reapproval ABA control still refuses the older ceremony.

Independent pure checks also passed: map regeneration; all five landing checks for the PR67 base→head range; all five for R10→head; whole suite-integrity plus only the explicitly non-DB `CensusDetectionTest` (8 methods in 28.218s). Each pure child had a 60-second bound. This is not the whole runtime tenancy suite, full oracle or fresh stranger replay.

## Review-controller failures and resource closure

Two review-instrument failures are preserved, neither hidden as a product result:

1. Initial Docker inspect was denied by the filesystem sandbox before a test child/container existed. The exact call/permission-denied response is retained. The same controller then received the permission review grant for the explicit worker82 lease. No alternate resource or route was used.
2. After the 11-method unittest output ended OK, my controller's final cleanup parser expected capitalized `No such volume`; Docker returned lowercase `no such volume`. Its assertion stopped the controller with exit 1. The recorded Docker reply already showed that exact volume absent. The original controller, calls and exact failure are retained unchanged. **The controller as a whole did not pass.** Its prelaunch `run.json` lacks final returncode/reaped fields because that assertion interrupted the final save; I have not retroactively populated them or invented a child exit-status receipt. The controller reached cleanup after its child wait path; the separate closure check also confirmed the exact recorded test PID absent. These facts and unittest's complete OK output support the bounded test outcome, with that recording limitation disclosed.

A separately approved, read-only follow-up inspected only the captured three IDs, their captured volumes, the leased name and the exact test PID, and checked port 5583. It performed no removal/restart/acquisition. All were absent/free. No second test run was performed. IDs and Created values were persisted during execution before cleanup:

| Captured owned container ID | Created | Captured volume |
|---|---|---|
| `2fbbf2efb473a3dbeb71ff168eecb3494ffe1d520eb21a188dcbfadad2a3a9b1` | `2026-09-28T14:59:32.889768334Z` | `8132ffc93427d8cdb3c4c6eaa1fe094f2cfe5f31540b865485fc832871a38cc7` |
| `cfb239b65ee6fe603d6bacf9002f12bf0d18dc526d08259cae8093485bc5a758` | `2026-09-28T14:59:49.593161758Z` | `66b48b0a3c7b0016bc02b36b122f7bd51b8731f482f0ac04d344f1d013650bf6` |
| `a203ad4275ec1879d9f84fd50e014f6938613b8a2bc46f873b8c8bd991673d68` | `2026-09-28T15:00:05.050758585Z` | `cb3e0140440a94641dca92be1acf4b265092214659b4e5372a17f9a418479ac9` |

Preflight established leased name absent, port free and the required local pgvector image present; no install/pull command was issued. Test child bound was 600 seconds. The unchanged fixture starts/removes only its leased worker name; the observer sampled identity/mount records, and the follow-up verified the exact captured absences. This does not prove universal descendant or anonymous-volume absence beyond captured identities. Worker82 is released, with no test/DB resource from this review known remaining.

## Verdict and handback

SAFE for the exact three-path PR67 implementation under the witnessed ordinary autocommit/default-isolation and caller-owned transaction profiles. No source fix requested. The implementation and tests accurately preserve their parent-state, repeated-rides and isolation limits. My own two instrument failures and the maker's original helper failure remain part of the account; none is a silently discarded execution.

Whole report plus current manifest bind source audit, diff, maker-manifest verification, supplemental retrospective receipt, complete original outputs, own launch/controller/call records, failures, pure checks and closure follow-up. No source/ref/map/ledger/register/admission or external operation was performed. No held token/PR63, real-use or full living-audience permission follows. Explicit stop after handback.
