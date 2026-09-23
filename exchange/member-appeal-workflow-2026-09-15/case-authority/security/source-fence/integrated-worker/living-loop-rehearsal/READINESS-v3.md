# LivingLoop owned-fixture successor readiness

2026-09-19. T0, off-cliff independent static review. I made neither the fixture correction nor launcher. No target import, test, SQL, Docker or network execution occurred.

**READY for one root-owned run02 of these exact bytes.** The narrow fixture correction addresses the actual run01 PFS03 cause without weakening the guard. This is permission to obtain the missing evidence, not a prediction that the eighteen methods will pass or a platform/landing verdict.

| Frozen input | SHA-256 |
| --- | --- |
| ../living-loop-tests/test_living_loop_v3.py | `0228767330002daaf8f3fefb513e26b2c2df1272e03551c3cc74649eed17f68c` |
| ../living-loop-tests/PREPARATION-v3.json | `5d95d05db505d0c6ad5a07cca57c6891561cfbcc32edbe99ff46b7209e4dffa9` |
| ../living-loop-tests/fixture-owner-v3.patch | `bc1ce58288e46808f4cccb0a43ceddbd758167b7345f56613c742f4e7c446492` |
| run_db-v3.py | `84ea060c5585480d279215d5b8481e9eec576ae23ebcfc52f75287df0144bc85` |
| SELECTION-v3.json | `0a1f6c6d420ffb7ac11e4f6859450f3228659b8980f882c62b7015e7f7f974a5` |

I read the complete patch, changed setup block, preparation and appended README, and verified that the stored patch equals the actual v2-to-v3 text diff. AST comparison shows `setUpClass` is the only changed class method; all eighteen complete test-method ASTs and all other class methods are identical. The former seed cursor's nine remaining top-level statements, including their nested loops and every SQL argument, exactly match the new seed cursor's body. Its original `cls.conn` tenant-setting statement is preserved separately. The two new imports refer to modules already present in the selected closure, not substitute implementations.

I read the actual selected `tenant_transaction` and source-fence entry implementations. The fixture creates a fresh autocommit connection without inherited tenant settings. The genuine owner checks its clean idle state and READ COMMITTED isolation, registers the connection/thread owner and establishes the LOCAL tenant/nonce. `enter_source_write` verifies that same actual registry and enters the real SQL fence before any seed source read or row lock. Its successful savepoint release retains the source-fence row lock in the outer owned unit. On successful exit the owner commits with the tenant context present through deferred checks, then the connection closes; this occurs before the STOP HTTP request. On failure the context unwinds and the seed transaction rolls back. No fabricated marker, new privilege, trigger bypass, product replacement or security-admission claim was introduced.

The legacy session-scoped `cls.conn` remains available for the unchanged worker/read tests. The seed therefore does not wrap the tests in a shared outer transaction or alter their commit behavior. The original `setUpClass` failure remains recorded in `OUTCOME-run01.md` (`e6eb999a6d2ebcad1f8a8bca1f028877d0309a2598ffe4572d2ec1643d9b3c39`): eighteen discovered IDs, zero executed methods, one setup error. No later assertion has yet received execution credit, and correcting this setup boundary does not establish that other currently unexercised paths are correct.

All 36 direct selection/preparation reference occurrences match their hashes and declared sizes. I independently reconstructed the selected map and rehashed its 94 module bindings. Only `living_loop_contracts` differs from the actual run01 map; all product/runtime modules are unchanged. There are still 15 real empty package files, and the new map digest is `ffc3ea95373d49bcaab0de9c37f52eaacbcaae520cb121a538d8f7cc5407359d`. The 137 ordered SQL inputs exactly equal run01's applied list. The eighteen IDs and port 9856 are unchanged.

The launcher AST differs from reviewed v2 in exactly three global assignments: output `run02`, selection filename and selection hash. Every function body is identical. The prior finite lifecycle, source/native/public-CA checks, exact registered local endpoint policy, 150-second child/360-second parent limits, thread/listener cleanup, drift/cache refusal and ownership-checked container removal are therefore reused without expansion. `run02` was absent at review. The source/setup change creates no new provider or external action; it adds one ordinary local database connection within the existing owned endpoint.

Actual execution must preserve all eighteen original method assertions, record any remaining setup or product failure honestly, require zero failures/errors/skips/expected failures/unexpected successes for green, and satisfy cleanup and drift checks. Fictional administrator-fixture limits, documented substitutions, ordinary-role/card-authorization gaps, separate ratification/attestation work and all existing no-provider/no-activation/no-platform-completion boundaries remain. The earlier frozen inputs and actual RED run01 are preserved.
