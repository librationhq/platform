# Static callback scope for the one selected method

Maker evidence, not independent approval. This is an inspection of the exact selected callbacks and closures. It does not claim that monitoring can enforce their call discipline while they execute. CPython suppresses monitoring delivery within callbacks.

| Reachable monitoring path | Calls and effects inspected |
| --- | --- |
| Adapter `_start`, `_return`, `_unwind`, `_raise` | Actual `sys._getframe(1)`, exact code filtering, the adapter's `_emit`/`_frame`/`_count`/`_match`/`_error`, exception re-raise. No product function invocation. |
| Adapter primitive helpers | Code-object identity lookup, built-in type/length checks, bounded list/dict updates, `threading.Lock` synchronization. No database, network, logger or product call. |
| Launcher `call_guard` | Reads the actual frame code and exact identity map, appends a forbidden name and raises RuntimeError on a match. It does not call the forbidden function. |
| Launcher `diagnostic_guard` | Calls that same guard, inspects actual frame locals/types and plain fields, copies bounded primitive metadata, reads monotonic/thread clocks and thread ID, updates the bounded record under its lock. No query, provider, product operation, result replacement or wait. |
| Fixture `observed_pass.observe` | Checks its exact forbidden set; records existing state/conclusion/run-reference data, actual return dictionaries, the actual flight and actual receipt holder. Uses built-ins, list/dict operations, monotonic time and `landing_done.set()`. It then calls only the selected `inspect_tail` closure, or no hook in the repeated context. |
| Selected method's `inspect_tail` | Checks event/code/type and `held.is_set()`, sets `held`, then records the result of the existing `release.wait(10)`. It performs no SQL/product call. Its complete AST is unchanged. |
| Fixture `trace_fault`, supplied only to exact-code RAISE | Reads the actual exception's sqlstate, stringifies the actual exception and appends the original PX961 tuple when applicable. It does not inject an exception or invoke a product function. |

`CALLBACK-CALLS.json` lists the direct AST call targets for those exact functions as a checkable inventory. Indirect callback parameters resolve to the concrete functions above through the launcher's constructor and the one test's two `observed_pass` calls. All identity references such as `pipeline.run_pipeline.__code__`, `composition._Flight` and `pipeline._PassState` are identity/type checks or reads, not calls. No product method such as `model_dump`, currentness checks, evidence operations or worker entry is invoked inside this graph.

The test also supplies `inspect_request` to its fictional HTTP peer. That is **not a monitoring callback**: the real peer invokes it on its ordinary server thread, where its actual connection/source-fence/read checks retain monitoring. Likewise `run`, `worker_once`, intake, snapshots and the competing worker call execute as ordinary callers outside the monitoring callback. Confusing this ordinary peer hook with the monitoring hook would either hide real work or incorrectly claim the original test invokes no product function anywhere.

This inspection covers the exact happy-worker method only. It does not admit other copied test hooks, human ratification callbacks, control injection, cleanup scheduling or future callback changes. Any such expansion requires a fresh reviewed callback scope and its own evidence.
