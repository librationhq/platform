# Listener cure direction review

2026-09-19 · runtime_preflight_review · T0/off-cliff. Source-only advice, conditional on review of the exact successor; no implementation or execution performed.

**The proposed change is an appropriate narrow cure.** Keep the observed socket-object, AF_INET, stream, exact `127.0.0.1`, assigned positive port, database-port exclusion and 64-endpoint checks. Replace the unsupported `SO_ACCEPTCONN` inspection with the actual `SO_TYPE == SOCK_STREAM` check, then require `listener.listen(8)` to return successfully **before** adding the endpoint to the allowed set. Do not catch a failed listen and register anyway.

I read `register_provider`, its surrounding audit and cleanup, the actual `FakeProvider` constructor/close/thread ownership, and the complete diagnostic. The fixture binds port zero and calls `listen(8)` before registration; its accept thread starts only after registration. Consequently this repeat performs a kernel listening operation on the same already-bound socket before fixture concurrency begins. It changes neither the address nor the intended backlog. An exception is handled by the existing constructor cleanup, which closes the socket; registration must remain after the successful operation.

The saved diagnostic records `SO_TYPE == SOCK_STREAM` and successful `listen` on this selected host/runtime while `SO_ACCEPTCONN` raises `ENOPROTOOPT` in all three states. It explicitly identifies its result as the root's transcription of returned output, not independently captured stdout. I have inspected that evidence, not rerun or independently reproduced it. It establishes a host-specific inspection incompatibility, not universal macOS behavior or proof that the proposed repeated call has already passed.

Deleting the listening check would be smaller textually but would establish only an observed bound stream socket. The proposed real operation preserves a meaningful runtime admission condition without a probe connection, transport replacement, or arbitrary loopback allowance. I found no material reason to prefer a second mechanism. The exact successor must retain the existing DNS/connect audit, all endpoint constraints, original listener/socket/thread closure checks, and the deliberately retained endpoint after close for the dead-wire transport test. Registration proves the state at that point; the dead-wire test intentionally does not require continued listener liveness. This remains a bounded trusted-fixture guard, not an isolation claim against malicious native code or other local processes.

Reviewed inputs:

| Artifact | SHA-256 |
| --- | --- |
| `run_db-v3.py` | `84ea060c5585480d279215d5b8481e9eec576ae23ebcfc52f75287df0144bc85` |
| `../living-loop-tests/test_living_loop_v3.py` | `0228767330002daaf8f3fefb513e26b2c2df1272e03551c3cc74649eed17f68c` |
| `listener-diagnostic.py` | `655a25c4eaec53a6e8507a56cc1a794925fa5155a69414bec995a12c9c85252e` |
| `listener-diagnostic-result.json` | `2fd2f4b53d3c627de22ba4ae8c341ba9e1886d4615e6a1b2f522a12ee2700713` |

This recommendation does not approve an unseen successor or establish any LivingLoop test result. Preserve the failed instrument/run and review the precise successor delta before execution.
