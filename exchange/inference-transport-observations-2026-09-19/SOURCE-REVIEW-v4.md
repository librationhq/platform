# Candidate04 response ownership — independent source review

2026-09-19. T0 off-cliff source review of a prospective T2 correction. **REFUSED for execution in these exact bytes:** the response cleanup cure is appropriate, but its cleanup-only error branch can replace an active process-control exception. Root and maker accepted the finding and will preserve candidate04 while preparing a narrow successor. No source, test, fixture, launcher or prior report was changed by this review; no target was imported or executed.

| Reviewed artifact | SHA-256 |
| --- | --- |
| `candidate04/client.py` | `9756c3bfc2828384d60b85dc70d727c4e759a30316edd8ccb5bf9d980c0d49cf` |
| `candidate02/provider.py` | `9eaba0c1b49948fd057eacef49c51a72b48d0348f2706d4e3b8586de4e21e108` |
| `tests/test_transport_observations_v3.py` | `0e4460f53054cf1e84ed1158dd445ca609160f8a1372d02753f4f6975f069361` |
| `PREPARATION-v4.json` | `6a3ade8a651f8d6f300b786785019a219e5662036c7df5e6479955d129ef5dc7` |
| `candidate04/response-ownership.patch` | `8eb015084c92f2be0825b4fa94efb27755f95492e2617e3f5b4d585a8555e46f` |
| `candidate04/test-response-ownership.patch` | `9db9c54cdb9d69dbe98454b3c7c564d0145067dfe62c78b59cb3270d9daee288` |
| `candidate04/README.md` | `959380f739c96f3519df4dcdf7f82864be746b0cc7f8665d4cfd53cfb12d8f9c` |

I made none of this client/provider/test correction. Prior full-source review is reused only for unchanged bytes. Read both complete patches, the complete changed `stream_call` path, closed-value validation, changed tests and preparation. All 34 preparation reference occurrences rehash exactly. Static AST comparison confirms only `ObservationFacts` and `stream_call` definitions change, alongside the closed cleanup-code constants; provider and all other definitions are unchanged. The twenty test IDs remain identical, with eighteen method bodies unchanged.

## Material finding

The ordinary handlers set `terminal_error` for recorded transport/provider/truncation/deadline errors, preserving the existing primary fact when cleanup also fails. They intentionally do not catch `KeyboardInterrupt`, `SystemExit` or other non-`Exception` `BaseException`s. If one of those is already unwinding from the main body, `terminal_error` remains `None`. An ordinary exception from watchdog cancellation, response close or connection close is caught into `cleanup_errors`; the final `else` then raises a new `ProviderStreamError` instead of allowing the original control exception to propagate. This masks interruption as a transport fault and contradicts the README's stated process-control behavior.

Concrete control-flow counterexample: a progress callback raises `KeyboardInterrupt`; `resp.close()` subsequently raises `OSError`; the current final branch raises `ProviderStreamError("response_cleanup")`. No substitution or runtime reproduction is claimed here. The defect follows directly from the complete exception/finally structure. A minimal successor should capture the active exception at entry to `finally`, still attempt every cleanup, and avoid manufacturing a cleanup-only transport error while an active non-`Exception` control exception unwinds. A new `BaseException` raised by cleanup itself need not be swallowed. No new cleanup framework or weakened descriptor check is required.

## What the correction and tests otherwise establish

Safe initialization of `resp`, explicit `resp.close()` and unconditional nested connection cleanup address the selected stdlib's detached will-close response ownership. Fixed response/connection/watchdog cleanup codes contain no exception values; multiplicity has a fixed code. A recorded ordinary primary error retains its identity/refusal/usage facts when ordinary cleanup adds a secondary code. Actual runtime failure injection of rare close errors is not covered by these tests.

The amended truncation method now retains four actual exception tracebacks across both protocols and plain/chunked cases. It obtains real response/watchdog resources from the exact `stream_call` frame by type, checks response closure and null file ownership, and checks the actual socket descriptor is `-1`. Existing partial-answer, usage, refusal, terminal and no-events assertions remain. The test does not close target resources, collect garbage, replace a callable or alter timeouts. Its value test admits the fixed expanded cleanup vocabulary without accepting arbitrary strings. The original instrument's external descriptor and thread checks remain necessary.

Predecessor run01 remains **FAILED**, despite twenty passing methods, as independently recorded in `rehearsal/OUTCOME-run01.md` (`6ad47f1444bb124c80477ce87494f8c9fe361ac186d88ff99746bf1968d32441`). No preparation, prior assertion pass or proposed successor qualifies candidate04 cleanup. A corrected, independently reviewed successor and fresh actual run remain required. Provider identity guarantees, immutable completion/persistence, real network qualification, late-safety handling and platform acceptance stay outside this review.
