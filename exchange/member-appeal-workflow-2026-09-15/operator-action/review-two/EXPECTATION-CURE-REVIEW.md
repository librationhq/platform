# Operator dbtest01 failure and expectation cure

T0/off-cliff, independent evidence/source review. I read all four actual `dbtest01` outputs and the exact test, manifest and runner deltas. No execution, Docker query or candidate modification occurred. The original test, failed outputs and earlier readiness review remain preserved.

**dbtest01 failed: 13 methods ran, 12 passed and one failed; zero errors/skips.** The failure is the final identity assertion in `test_other_operator_progresses_and_outer_rollback_releases_only_owned_guard`. That call obtains `action(..., independent)` but omits the assertion helper's expected-identity argument, which therefore defaults to the different primary operator. The trace reports the resulting differing operator UUID/handle. Earlier in the same test the independent result is explicitly compared with `independent`, and the final primary-operator refusal remains a separate assertion. My earlier readiness review did not catch this test-expectation defect.

The successor changes only that assertion to `assert_identity(action(..., independent), independent)`. It preserves the witnessed type check and exact comparison of all returned identity fields; it does not discard a field, loosen equality, bypass primary-seat refusal or change product behavior. This is a justified expectation correction, not grounds to relabel the original run as passing.

**Approved for the prospective `dbtest02` bounded rerun.** All old and new manifest entries currently match their recorded hashes. The new manifest substitutes only the test path/hash; it retains 15 files, ten imports, three SQL inputs and 13 expected methods. The runner changes only the manifest hash and filename at its initial/final checks. Candidate02, fictional fixture, predecessor observations, count/zero-skip guard and disposal behavior are unchanged. The observed old parent record has child exit 1/reaped, worker absent, scratch removed, complete drift checks and no changes/interruption. The named scratch path is also filesystem-absent. The next runner independently refuses a pre-existing worker before allocation.

The failed run separately recorded the predecessor's non-ASCII `UnicodeEncodeError` and acceptance of fixture-signed NaN/+Infinity expiry by its verifier. These are not candidate passes or attacker-forged authentication evidence. The child terminal contains only the existing Starlette/httpx deprecation warning, not an empty file. No dependency change is proposed.

All earlier scope limits remain, especially no tenant-letter-case runtime claim and no key-rotation-after-wait test. Actual success of the corrected suite and renewed disposal still require inspection after execution.

| Preserved evidence / successor | SHA-256 |
| --- | --- |
| dbtest01 parent | `109705af055c1157c415507840298d06abd1b4d166e1267298fc3bccb5ccb739` |
| dbtest01 child | `39adc23d6070b975e19ead368e22ee0599b4bb4294c8e9b3f79f99da2788d1f9` |
| dbtest01 transcript | `19dde1140be87e5cabc4ea55cedfc06339bc8067fd429f58f4cf8268a87a4282` |
| dbtest01 child terminal | `e9027044e59dd60434fe7ad815f7f417931bc576cd6b88a2f4ce841b1bfbc510` |
| Corrected test | `79c935e9dc8294014c914c3b11758a32a9957357799b573a09fdc1249f4fa069` |
| One-line patch | `e011b0eea9421421522bf930c3950756b77fab343c4e137fb68997bdb053505d` |
| `DB-BOUND-FILES-02.json` | `c120b7d73417d761c77f08d03670b9ba24513b2fdffb67c97af1cd7ec6d6cb8c` |
| `run_db02.py` | `9b02e4161edca82b44423da3497029a24162fdc57d91a9f0912bebc8c53cdef6` |
