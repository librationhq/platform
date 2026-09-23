# Transport rehearsal run01 — independent outcome audit

2026-09-19. **Overall result: FAILED.** All twenty selected methods ran and passed their assertions, but the child found recorded socket index 166 still open among 180 recorded sockets. The parent correctly returned failure. Passing test assertions do not supersede the cleanup obligation. Preserve this run and the earlier readiness/source reports as written.

This T0 audit read saved evidence and selected source bytes only. I authored neither the transport client/provider, these tests nor this launcher, and did not rerun them. I previously authored the selected retained-pass `runs.py`; this is not independent approval of that module or database behavior.

## Exact saved evidence

| Artifact | SHA-256 |
| --- | --- |
| `run01/parent-results.json` | `f7c125e426fa6e2db0f7253acbd5c88f0f5662902be9d7cbcacddd76c36c324c` |
| `run01/child-results.json` | `4e6c963bb6462ca87a2ab58c9129506952e4f8c8e434f794a5b15d7d2cebf2ac` |
| `run01/tests.txt` | `35b264efffaad41c3b903543964b149d73a87a991f1c4569b651fa3af622b42c` |
| `run-enabled.py` | `8969808b42f3105d2da4579370eb4357be07e497c8b8b480385537ffa9e196a4` |
| `SELECTION-enabled.json` | `902312b6c71681242d80962eae6ba35950cfce9700cddb71da1ad072dcc17ef6` |

The enabled launcher differs from reviewed `run-v2.py` only in the selection filename. Every function/class AST is unchanged. Selection changes are the enable flag, exact source/readiness report bindings, updated core identity and cleared unmet prerequisites. Rehashed all 51 structured reference occurrences in the enabled selection and preparation: no mismatch. The actual twenty IDs equal the exact selected inventory, with no failures, errors, skips, expected failures or unexpected successes. The transcript reports 1.754 seconds for tests; child elapsed 2.841341 seconds, parent 3.250887 seconds.

All ten selected whole-module origins match their exact pins, including candidate03 client, candidate02 provider, v2 tests and the three empty initializers. Independently rehashed all 352 observed runtime files and all fifteen final file-backed native images: zero differences. The child recorded 391 module origins, no startup/input/runtime drift and no caches. Native images were fourteen before target import and fifteen afterward, adding the expected Pydantic core. Both observations preserve the separate host-trust treatment of the two macOS shared-cache OpenSSL names; no standalone hashes are invented for them.

The child recorded 58 allowed loopback binds, 57 numeric loopback resolutions and 57 loopback connects, with no audit refusals or forbidden driver calls. The database profile boundary remained installed and no new live thread survived. Stdout/stderr were empty. The parent records exit 1, no timeout/interruption, and direct child reaping. These facts bound the failed run; they do not convert an open descriptor at the child check into successful resource cleanup merely because process exit later releases it.

## Source diagnosis and correction boundary

The selected Python 3.12 `http/client.py` hashes to `c2c0694155837d72fc710a4138e5d1e53ae1a652b117a2e23a5b1b0db527a0f9`, and `socket.py` to `7d4d4c66e6f4bcc961ab462c4f08002ca97def8713a4be1c7373bdbd970a5274`; both are among the actual observed files. Their source establishes a concrete ownership defect in candidate03:

- `HTTPResponse.__init__` owns a `sock.makefile("rb")` stream. `HTTPConnection.getresponse()` detaches a response whose `will_close` is true by closing/resetting the connection without retaining that response as `self.__response`.
- The fixture sends `Connection: close`. A socket's `close()` defers the real descriptor close while its file wrappers hold `_io_refs`; closing the response releases its buffered file and that reference.
- Candidate03 `stream_call` obtains `resp` at line 884 but its `finally` cancels the watchdog and closes only `conn`. An early response failure can retain the independent response via exception traceback frames. A connection close alone is therefore insufficient, including when the public exception suppresses display of its original context.

The saved socket evidence identifies an index, not its creation stack or owning test. It does **not** prove which call produced index 166. The detached-response mechanism is established by the exact source, and is consistent with the observed leak; particular-call attribution remains unmeasured. The earlier source/readiness review missed this explicit response-ownership requirement, while the unchanged runtime cleanup check exposed it.

The narrow cure is explicit response ownership through `finally`, initialized safely before acquisition, with actual `resp.close()` and unconditional connection cleanup. Preserve the existing watchdog/primary-failure semantics and prove closure while retaining the actual failure traceback; do not force garbage collection, replace the transport, or relax the descriptor check. A preserved successor and fresh output directory need source review before execution. No successor is qualified by this report.

The run provides real local protocol/assertion evidence but remains unsuccessful as a complete transport rehearsal. It establishes no live-provider identity guarantee, TLS/DNS qualification, pre-wire authorization, persistence/late-safety integration, SQL effect, or platform acceptance.
