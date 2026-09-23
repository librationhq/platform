# Independent source10 test review — original disabled candidate

**REFUSED: two concrete fixture defects prevent the intended new witnesses.** T0/off-cliff static source, hash, AST and exact-patch review only. No target import/execution, SQL application, Docker, Git, canon or parked-package action. I authored the earlier source09 paired-version query adaptation; I did not author source10 batching or these tests. This is independent test/fixture review, not independent approval of my source09 implementation or of the separately reviewed source10 product.

Exact candidate: `test_dispatch_sources_candidate.py` SHA-256 `299f1291b6c4137fdf73af59702ba361f2287b9ecc5249ff827d2d930c695c3a`. `tests.patch` SHA-256 `579e0123f6d1324b66b491b1707d35b09dfcaff5f94e872e378f1bb9ec203078` exactly reproduces the change from the preserved source09 disabled test. All original class methods/helpers, including eight tests, are AST-identical. Added class members are two helpers and three tests. `METHODS` remains empty and `load_tests` refuses.

## P1 — Every new method stops at an unconfigured U3

`batch_case()` lines 516–520 calls inherited `args(..., step='u3')` before any U3 configuration is created. The selected `exchange/inference-attempt-store-2026-09-19/tests/test_attempt_store_v3.py` sets up and publishes only U1/U2 at lines 104–107; `args` line 194 dereferences `self.configs[step]['manifest']`. Thus all three new methods deterministically raise `KeyError('u3')` before a batch-inspector assertion. This is a source-established fixture error, not an observed product failure.

Prepare an actual U3 routing/configuration/qualification through the existing ordinary fixture roles before the first batch's attempt admission, once per test instance. Do not change routing between already admitted identities in a single schedule: admission records the actual global routing revision. No grant or guard weakening is needed. The proposed U1-empty and U2/U3-exact-U1 dependency shapes themselves match selected `schema-v5.sql` lines 169–183. Recording a prior U1 run does not itself admit a U1 attempt, so the later U1 attempt is not a duplicate attempt admission.

## P1 — The rollback witness inspects as an unauthorized session

Lines 608–621 use `self.app` (session user `spine_app`) for batch inspection. The selected attempt schema's final privilege loop revokes all attempt-table privileges from `PUBLIC,spine_app`; selected attempt fixture SQL grants attempt `SELECT` and `assert_fictional_attempt_scope` execution only to the two attempt fixture roles. No later input in the exact 140-SQL recipe restores those rights to `spine_app`. The batch's first attempt-table `SELECT` therefore fails before `before` is captured.

Even a new read grant would not fix the intended authority: `assert_fictional_attempt_scope` explicitly requires `a.runner_role=session_user` (`schema-v5.sql` lines 67–80), while this scope's immutable runner is `attempt_fixture_runner`. Use the existing actual runner connection for the entire outer owner, inner savepoint, DEK update and all three inspections. That runner already inherits ordinary `spine_app` source-update rights and is the exact scoped attempt reader. Changing grants or scope authorization would manufacture a different test.

## Other fixture checks completed

The predecessor recipe is exactly 30 aliases and 140 ordered SQL inputs; all path-bearing selected references match their pinned hashes and sizes. The recipe selects attempt-store-v3, pass-input-v4 and the original pass-basis helper/schema, not current whole-worker admission/acceptance SQL. Its independent saved eight-test PASS remains its own historical evidence.

The remaining new assumptions are coherent in that component recipe, subject to correcting the two defects:

- U3 and U2 use the same actual prior U1 run, while the U1 attempt has no dependency. Tests demand explicit per-attempt dependency tuples, AI-run version membership, common capture/pass/report/DEK identities and caller-ID output order; equality to the single API is not the only oracle.
- Same-card recapture starts a genuinely newer pass: `begin_pass` locks the head, inserts generation+1 and updates the current head. It permits retaining the earlier unfinished pass. Batch mixing of different pass handles should refuse, while inspecting only the old attempts can truthfully report `superseded` without granting current-use authority.
- The other ordinary role has table access but fails the exact session-role scope rule. Foreign-tenant attempts are RLS-invisible after an actual matching tenant fence is created. The no-owner branch exercises the real tenant-context assertion.
- Both lock-order schedules use distinct actual connections/threads. `start()` opens the declared runner/app role and records its real backend PID; `blocked()` queries actual `pg_blocking_pids` and requires the held owner's PID plus `wait_event_type='Lock'` within its four-second bound. It is not a sleep-as-lock witness. `finish()` requires completion, drains the thread and propagates its actual exception. The writer-first and reader-first owner arrangements match the existing admission/source-write fence conflict.
- A runner-owned savepoint mutation can exercise the intended freshness boundary without crossing an owner or changing a product callable. Rolling back the real DEK mutation also rolls back its source-version changes; the fresh post-rollback result should equal the original immutable observation. This is currently unreachable under the app-session choice, not established by the draft.
- The row-factory observer remains connection-local and passive, delegates to the actual tuple decoder, restores identity, and makes no product calls or alternate query. The batch test's small union fits its unchanged observation cap. No timing improvement follows from one observed version query.

The root has acknowledged both findings and is preparing a preserved successor. This report refuses only the exact bytes above; it does not pre-approve that successor, its future 11-case selector/instrument, acceptance integration or a whole-worker result. No new runtime or landing is authorized by this review.
