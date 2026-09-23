# Committed-state hold guard candidate

15 September 2026. **T0/off-cliff exchange preparation only. Not deployable as an isolated change.** The storage/protocol slice is implemented and has bounded PostgreSQL evidence. Complete correction mapping, actual-axis preservation, terminal performers and legacy reconciliation remain coupled dependencies. Two independent reviews are owed; this maker issues no independent acceptance, door identity, full-oracle, landing or complete-platform claim.

The exact predecessor is the reviewed 31-file Holds composition, patch `88a5499af1e7a40be362a5c919051c22b7da0f2fe715ebdb2373fa9338a0a6d8`. `source-manifest.json` retains every predecessor target and all 21 frozen actual-original bindings. This candidate has **8 own targets and 34 cumulative targets**. `own-delta.patch` compares against the exact reviewed predecessor copies; `candidate.patch` compares the cumulative result against the measured actual product originals. New files have an absent-original marker. Nothing was applied to the product tree.

## Implemented scope

Migration candidate `0126_committed_cards_keep_their_holds.sql` adds two invoker-rights VOLATILE functions and three deferred, initially deferred, ALWAYS constraint triggers on cards, audiences and notices. It adds no table, column, role, grant, policy exemption, event literal or SECURITY DEFINER function. It preserves the existing row-local CHECKs.

* I1: on every base, completed protect requires each stored ratified obligation to be served or discharged.
* I5: resolved, closed_unverified, closed_not_campus and merged require met obligations, no approved/dispatching/notice_active notice, and false **stale_pending**. No direct task-row criterion is added.
* I6: active plus completed protect requires no in-flight notice. It deliberately does not apply to reopened_for_correction or resolved_pending_proof. The latter destination's separate transition guards remain owed; this is not an authorization to reach it over a hold.

The triggers have no WHEN condition. Each invocation resolves old/new parent identities and validates final stored rows, so a valid repair within one deferred transaction is judged on its final state. Missing parent visibility refuses. App-role calls require matching tenant context; the existing migration/bypass roles retain complete explicit-predicate visibility. Parent identity changes/deletion that leave no readable old parent refuse; this slice does not introduce a supported card-deletion or cross-tenant transfer workflow.

`terminal_holds.lock_hold_cards` acquires the complete supplied parent set in UUID order under one READ COMMITTED transaction. NO KEY UPDATE conflicts with peer parent writers/validators but permits existing FK KEY SHARE holders. The SQL validator takes that same parent lock before separate fresh-state queries, and never takes child row locks to evaluate a terminal. A supported multicard writer must acquire its complete parent set before writes; arbitrary unsorted multicard SQL can still deadlock and must roll back. No implemented merge/transfer performer is asserted.

The Holds discharge/notice-ending and notice approval/refusal review helpers take the new parent lock before their final same-cookie authentication and bind the actual scalar parent tuple internally. Public review/result shapes, exact raw reason, full five-field actor identity and existing final commitment checks are unchanged. Existing stronger Dispatch/stale card locks remain untouched. The notice API translates only the three named new hold constraints into its existing reviewed 409 refusal copy; unrelated database faults remain errors. A real terminal approval cannot return a successful receipt from a rolled-back transaction. Preparation alone still does not promise that its proposed act can commit.

## Actual evidence

Runtime: Python 3.12.14 from `/private/tmp/libration-r6-py312-olh27u7l/bin/python`. PostgreSQL18 used the existing `pgvector/pgvector:pg18` image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`. Worker4289 was absent before use; all starts used `--pull=never`, `--memory=1g`, `--cpus=2`, `--pids-limit=256`, an ownership label and loopback port9790. Cleanup checked that label and removed only the owned container/volume. Each run recorded its absence afterward; unrelated workers1019/732 were not touched.

The final command was:

```text
/private/tmp/libration-r6-py312-olh27u7l/bin/python exchange/terminal-hold-invariants-2026-09-15/guard-candidate/run.py --compatibility
```

`final-tests.txt`: **80 methods passed in 109.986 seconds**. These are 33 own registered methods, 29 maintained Holds review methods and 18 maintained notice-action review methods. Parameterized loops/subtests are not additional headline methods. The own methods include one successful **known-dependency witness**, not 33 claims that all coupled behavior is now acceptable.

The finite witnesses cover all four true terminals over unmet obligations and each in-flight state; terminal insertion and later child insertion; I1 across every base; I6's precise scope; empty/served/discharged and draft/pending controls; transient repair versus bad final state; explicit immediate constraints; replica mode and catalog trigger properties; unsupported isolation refusal; app-role and cross-tenant visibility; both terminal/child commit orders; independent cards; two existing audience-FK holders and two existing approval-FK holders; sorted multicard acquisition; child relocation; nonblocking committed child evaluation; actual discharge/ending/stale performers; final-event/approval/delivery rollback; new parent waits before Holds and notice session reauthentication; exact parent-state commitment invalidation; refusal availability; and a real approval commit failure with no successful receipt.

The existing stale CHECK can reject a bare terminal UPDATE before waiting for an uncommitted stale resolution, because it checks the statement's proposed row. The supported protocol test therefore locks the parent first, then evaluates/writes with fresh state. No row-local CHECK was weakened to make this test pass.

Earlier results remain visible:

* `baseline-red.txt`: four storage methods exposed 45 predicate assertion failures; the fifth method had a missing `_post` fixture delegation error. That error is not credited as an enforcement failure.
* `baseline-parent-red.txt`: after correcting only that fixture delegation, the parent-state review-binding method failed against the predecessor runtime as expected.
* `first-candidate.txt`: 21 methods passed in32.132s.
* `expanded-candidate.txt`: 78 methods, one failure and30 errors. The errors were the uncaught new approval CheckViolation and29 instances of the copied Holds fixture's missing `_post`; the failure was the immediate stale-CHECK expectation described above.
* `qualified-candidate.txt`: 78 methods passed in94.922s after those corrections. The final80 add the actual correction-constructor dependency and two-approval-FK-holder controls; the disposition rollback assertion now names the actual `report.dispositioned` literal.

The maintained former advisory-hold counterexample is deliberately inverted in the copied test: the same live/unserved case now expects409, unchanged base and holds, and no disposition stage. Its predecessor remains frozen. No other maintained assertion was weakened. The complete overlay also supplies `_post` to the class that already borrowed the copied fixture's `_sign_in`; this corrects a test composition mismatch rather than application behavior.

`verify.py` reconstructs both patches in memory and verifies candidate/dependency/original hashes. `verification.json` binds the final sources and evidence. The runner's later addition of frozen-manifest preflight checks did not change runtime/test sources; `executed-final-runner.py` preserves the run's earlier runner bytes by removing that one subsequent verification-only block. Recorded runs are not attributed to executing those subsequently added preflight checks.

## Dependencies that prevent standalone deployment

The current direct C1b producer was actually exercised. On a normal non-complete card it succeeds. On a completed card reopened with its original ended obligation, it tries to insert a fresh unserved slot and fails **card_hold_i1**. Its new notice/audience/approval/staging writes roll back and the prior discharged status remains intact. The test's use of the current signed-notice fixture does not claim provider transmission or an actual harmed person's experience. It exposes the constructor/storage mismatch. The first-best ended-anchor plus distinct exact harmed-snapshot refinement remains in the accepted design; no anchor, outsider authority, source-notice or merged-survivor mapping was fabricated here.

`route/apply.py` still evaluates defaults and can overwrite unaffected axes. This candidate does not validate every model transition or build reporter/CMMS/transfer/proof performers. `resolved_pending_proof` has separate transition obligations not enforced by these three persistent predicates. A raw legacy task can coexist with false stale_pending; the explicit witness demonstrates that this floor does not prove absence of actual tasks or cure their reconciliation.

Installation excludes concurrent writes during preflight and trigger installation, checks every visible current card, and aborts on a violation without changing state/history. Clean and invalid preflight behavior is exercised. No surviving-data absence, historical repair, automatic reopening, fabricated service, permanent discharge ban or grandfathered correction exception is claimed. A real legacy-data reconciliation sequence needs its own facts, authority and verification before installation.

The candidate has not run the full oracle or schema/canon gates. No safeguard exception is proposed: the existing no-definer guard remains intact. Migration/source enactment, whole application lock-order qualification, UI/reader integration and the coupled refinements remain reserved. Work stops at this bounded freeze for root-owned independent reviews.
