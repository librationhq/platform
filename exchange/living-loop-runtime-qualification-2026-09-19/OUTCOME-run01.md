# Independent HTTP preflight run01 outcome

2026-09-19 — `/root/retention_schedule_review`; T0/off-cliff saved-evidence audit. Only this report changed. No rerun, target import, installation, network or database action occurred.

**RED: v2 completed thirteen named smoke checks, then failed its exact-one-warning contract. It did not complete dependency qualification.** Parent and child record `passed=false`; child exit 1, no timeout or interruption. Parent elapsed time is 4.458 seconds; child 4.170 seconds. Standard output is empty. Standard error visibly contains both actual warnings, rather than suppressing the unexpected one.

| Actual run01 artifact | SHA256 |
| --- | --- |
| `parent-results.json` | `e74dfa469fe07b966f06f1c3fad243f2d6d90bedd8c6224f046522e0195827b0` |
| `child-results.json` | `f3f83a1834a743ad173c3ed35c685366a705f9e873d6409f3d641a82af6bfbff` |
| `stderr.txt` | `22a36c04fb7918fa94063cbb0cd02a8c69af9759d35980d9bb276fa091c2c724` |
| `stdout.txt` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

The recorded warnings are:

1. `starlette.exceptions.StarletteDeprecationWarning`: the expected HTTPX fallback warning, attributed to installed `fastapi/testclient.py:1`.
2. `builtins.DeprecationWarning`: “The anyio.abc.BlockingPortal alias is deprecated, use anyio.from_thread.BlockingPortal instead.”, attributed to installed `starlette/testclient.py:53`.

The second is grounded in the installed source: Starlette's `_PortalFactoryType` reads `anyio.abc.BlockingPortal`; AnyIO's alias map and lazy-import warning emitter identify its replacement and emit the deprecation. It is not an application warning or a fabricated failure. My preceding readiness inspection read Starlette's alias expression but did not trace that lookup into AnyIO's deprecated-alias mechanism. The exact-one-warning expectation was therefore incomplete. This corrects that assessment without rewriting the prior readiness or declaring this failed run a pass.

The thirteen completed checks cover real Pydantic/core identity and disabled plugins, selected HTTPX fallback, actual lifespan, sync/async JSON handling, response headers/cookies, invalid/extra-field 422 before handler entry, the real in-process transport, distinct portal/worker contexts and closed client. The recorded lifecycle is startup → sync → async → shutdown; sync uses a distinct worker thread while the other three use the same portal thread. The v2 explicit client-close correction was exercised successfully.

The warning failure occurred before `validate_http` could return. The fifteenth named completion marker was not appended, but its `finally` cleanup did run: both recorded threads have `alive_after_join=false`, with no unexpected live thread. The original warning-contract error remained, so cleanup did not replace it with a failure of its own. The parent records the actual child reaped. No cache directory or input/runtime-file drift is recorded; current filesystem checks also found both selected cache paths absent.

I independently matched all output hashes and the exact runner `c6144937…`/manifest `1a022733…` pins, then rehashed all 501 observed runtime files without mismatch. The child recorded 519 module origins. Its final `native_images`/required external OpenSSL checks were **not reached** and no successful final native qualification is credited merely because extension modules appear among origins. No full preflight result or application/API/DB/provider result follows from the thirteen completed checks.

The appropriate successor retains these strict checks and visible warnings, changes the finite expected warning set to both source-established emissions, and preserves run01 unchanged. That successor requires its own source readiness and actual execution; this audit supplies neither by implication.
