# Independent v3 warning-contract readiness

2026-09-19 — `/root/retention_schedule_review`; T0/off-cliff static review only. **READY for one bounded root-owned run02 of v3.** I made none of the successor or dependencies. Only this report changed; no target import, request, process execution or installation occurred.

| Frozen input | SHA256 |
| --- | --- |
| `preflight-v3.py` | `87bd34ee9d8025af504a3924585bb42b0245987b169196e2651644e682632073` |
| `RUNTIME.json` | `1a02273338a48a29ef424eb961e800b240e333a82b36a6094db608959b5715cc` |
| `RUNTIME-PREPARATION.md` | `398f87405ad8947d5aadb6aea0100ac6d428e571c017694f346d567e45d0f118` |

This review reuses the full v2 source/lifecycle inspection in `READINESS.md` and actual RED audit in `OUTCOME-run01.md`. The exact v2→v3 source diff changes only the output directory to fresh `run02`, the warning expectation and its descriptive completion label. AST comparison confirms `validate_http` is the only changed function. The parent, import gate, Python audit restrictions, native checks, real request assertions and thread/client teardown remain unchanged.

I read the whole relevant warning-emission chain: FastAPI imports Starlette TestClient at line 1; Starlette emits the HTTPX fallback warning, then its line-53 type alias evaluates AnyIO's deprecated `abc.BlockingPortal`. AnyIO's installed alias map and lazy lookup emit the second warning with stacklevel 3 and resolve the real `from_thread.BlockingPortal`. The four installed source hashes match the manifest. This supports the two warnings observed in run01; it does not merely accept arbitrary output because a run failed.

V3 compares the complete ordered pair of records: category, category module, exact message, selected source filename and line 1/53. Missing, extra, reordered or misattributed warnings still refuse. Source filenames come from the actually loaded modules, which the unchanged import gate binds to the selected files. Both warnings are still written visibly to stderr and retained in JSON. No filter, catch-and-ignore path or broader warning allowance was introduced.

All thirteen previously completed smoke checks remain; the warning and thread-completion checks bring the intended total to fifteen. Actual Pydantic-core and both bound external OpenSSL image requirements still run after `validate_http` returns. They were not reached in run01 and remain owed. Actual Starlette context plus inherited HTTPX closure, bounded thread joins, and the external 30-second kill/reap parent remain intact.

I rehashed all 594 referenced inputs without drift. `run02` and the selected parent cache path are absent. The exact external runner/manifest pins above must be supplied. V1 remains unexecuted; v2/run01 remains RED. Success requires the actual new result, exact warnings, completed thread/native checks, reaped child, and absent drift/cache; readiness alone supplies none of those observations.

This is dependency-only qualification. No repository API, database, provider, TCP service, real data, application LivingLoop, landing or platform acceptance is admitted. The existing host/native-sandbox limitations remain unchanged.
