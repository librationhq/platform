# Independent review TWO — Dispatch refusal successor

2026-09-15; T0/off-cliff exchange-only. **APPROVED for the current cumulative three-target Dispatch delta. No new material defect found.** I authored none of its runtime or admitted tests, including the two newly adopted regression methods and their wait helper. My unrelated adopted test in the tenant/session parent remains outside this review. No current peer report was read.

The initial review's approval remains unchanged, SHA `1ed3d85f79e215778fd02f93df99df2307574830fa827690710f4e16ec3356f4`. It did not expose the subsequently reported inherited P1 refusal-path gap and cannot override that refusal. The present judgment comes from this successor's exact code and new execution; it is not a transfer of the earlier approval.

| Exact subject | SHA-256 |
| --- | --- |
| selected60 manifest | `351f462cc96b4f2ad8d3a42a9cbc40fa52999717b52c4a464967216d47c62112` |
| Cumulative three-target patch | `02ecc49720aaaa5867f308e653bb51202a83ed4359cf9fdd5dff4f648b8ee62c` |
| Narrow two-target successor | `08efbcbdfac4bf8935b45e41c527749691f35762050d61d8789f54a5001b9aab` |
| console_api.py | `0dda96a912782e267fd7c38abddd01693c4153fcf83f21a0a2934fd4904399e1` |
| test_dispatch_transactions.py | `6562169e3bc6228f7085e1fe1f92a1d66d2fd332cf2d3e62b46540cf0aeac078` |
| Unchanged Dispatch fixture/test module | `7593774833249574d3ced1a4e189200563b6545fdb69c44da78b846a428a7ef9` |

**Five actual methods passed**, no errors/skips, 16.5744 seconds including cleanup: two adopted regressions replayed, two independently conceived additional methods, and my unchanged earlier deferred-reassignment control. Fixture and owner-checking pool helpers are reused and disclosed.

- Both adopted regressions pass: an already-acknowledged page after a real wait gives valid409 or expired401 in preparation and final; the other-assignee refusal gives valid403 or expired401. Their existing no-extra-action/event assertions remain in force. They are not my independently authored tests, and I did not independently rerun the original red candidate in this task.
- **Additional LookupError boundary:** a separate transaction deletes the reviewed page and holds the row lock. The request's exact backend is observed blocked by that connection using `pg_blocking_pids`. On release, valid sessions receive404; signing-key rotation or actor disablement during the wait yields the existing flat401. All six preparation/final × valid/key/disabled subcases pass, disclose no page ID and create zero acknowledgment events.
- **Unrelated in-body database failure:** an actual test trigger raises SQLSTATE22012 during event staging. The result remains500; only the normal successful-review authentication callback executes. The new domain-refusal handler does not issue an authentication query for this SQL fault. Assignment/event rollback is complete, and removing the test trigger lets the same reviewed intent complete200.
- **Actual outer-COMMIT control:** the preserved deferred-reassignment probe raises23514 at COMMIT. It restores the exact old assignment, removes the proposed replacement and both new events, then allows200 and two events after the fictional trigger is removed. Raw reason and human attribution remain intact. This is controlled infrastructure-failure evidence, not a new production refusal or policy.

All282 recorded finite inputs remained unchanged. The effective app-role, one-backend, owner and empty/IDLE context postconditions pass through the maintained pool wrapper. The pool uses `SET ROLE spine_app`, not production login custody or a transaction-pooling proxy. Worker4319/localhost9820 used the existing pinned PG18 image, no pull, 1GiB/2CPU/256PIDs and label-checked removal with volumes. The completed capture records its absence.

**Cause and boundary:** the added inner handler catches only the three existing mapped domain-error classes and runs the same-connection session/directory guard while the tenant-owned unit is still active. A newly unwitnessable session replaces target-specific details with the flat401; a valid session reraises the original domain error for its existing403/404/409 mapping. Refused work then rolls back. Successful review/actor/proposal checks, stores, relative-minute timing, lock order and outer-COMMIT mappings remain unchanged. It authenticates the refusal caller; it neither grants an action nor rebinds an old successful review to changed actor fields. Unknown database errors remain outside this inner handler.

AST comparison confirms this inner guarded-reraise is the sole production change from v1. The earlier three transaction tests and fixture methods have unchanged ASTs; the base Dispatch fixture file is byte-identical. Both patches reconstruct exact bytes with zero fuzz/offset. All60 selected hashes and58 unchanged v1 targets match;57 Python sources compile. All19 maker evidence bindings were hash-verified; this is custody verification, not a claim to independently execute all maker evidence. Normal module discovery on precisely the two changed test modules yields26 unique cases (21+5), and both existing collection/lifecycle checks pass when restricted to those files. No broad scan or oracle ran.

**Copy/authority:** no new production literal appears. The behavior uses the existing flat401 for an unwitnessed session and preserves the existing domain messages for a valid session. This enforces the existing authentication boundary; it does not establish a new D10 wording grant, action authority or founder enactment.

| Own evidence | SHA-256 |
| --- | --- |
| probes.py | `4a37023abf0577fd2bd6a0f1c2cb634aca9a9e2628e372b306acd21311259a29` |
| actual01/results.json | `01e56a9dddaa0d408390d44487807fd4fcf2bf0e4a48df076e8e61505d9375f8` |
| discovery.json | `198a6fddcfae4c5b7505f8271dac27db140300c78c672b81ae240d917912e18a` |
| source-verification.json | `e506ba0891555b64272c6add52271196e95ce29f0d4b0984085a1ace3bd05f51` |

This cumulative-three-target approval excludes all broader selected60 ancestry, other API/worker units, complete role/zone/officer access, real transaction pooling, current migration qualification and connection-loss recovery. The separately reviewed session UUID cure is not composed here. Strict provider wire/event P0, parked packages and founder-reserved acts remain outside this human assignment/page change. No native client, provider, real-data, full-oracle, door, enactment or landing claim is made.

Bounded cumulative three-target approval only.
