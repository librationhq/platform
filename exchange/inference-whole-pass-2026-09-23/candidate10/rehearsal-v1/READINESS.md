# Source10 component readiness — corrected fixture and disabled instrument

**APPROVED for an exact reviewed enabling successor, not executed.**

2026-09-23; delegated independent test/instrument review; T0, off-cliff. I made none of source10's batch implementation, its tests, or this launcher. I authored the predecessor source09 paired-version query; this is not an independent approval of that predecessor product. Source10 product judgment remains the separate `candidate10/SOURCE-REVIEW.md`, SHA256 `14a1c5d4860b36bfbddc83f17af0494864a244e4c5d1ec7218a4cb5342b8b56d`.

## Exact reviewed inputs

Paths below are relative to `exchange/inference-whole-pass-2026-09-23/candidate10/`.

| Input | Bytes | SHA256 |
| --- | ---: | --- |
| `tests/test_dispatch_sources_candidate_v2.py` | 40074 | `8b080664ab93db00eec07b45f919695596f68363a98af6ba3ff533e255e931db` |
| `tests/test_dispatch_sources_v1.py` | 40050 | `88c8bddeb03d8c5e2f2080612bef1441fddcf796bb50cc3e8157f6ccef435ab2` |
| `tests/PREPARATION-v2.json` | 49612 | `cf2d72b46646d0d273f0256379ab4f5442f9ccac8992691d19c1db9d579898c0` |
| `rehearsal-v1/run_db.py` | 24345 | `9074b5ef9d96be450f8048434ce44f40240e0dcdad7fec48dfc3d3ae19d34c1d` |
| `rehearsal-v1/SELECTION.json` | 48313 | `224e66a06947172b7157f6ba55f06322f325da738b7954e293758aa692c28967` |

Exact fixture correction patch: `649de828d629e418bdf626cd4868cf815eab862207e64321c6d1dca4f3d1abe9`. Exact test enabling patch: `764bb9ced3741a8e953e8e018188e6ed0200ead1b4c2ec1ab1ba9910a07c123e`. Launcher patch: `cefb7355c59f4eb61cd9c953bd3f9a37c740a3fba6125e2887857647e9764cf1`.

## Refusal resolved in this successor

The original `tests/TEST-REVIEW.md` refusal, SHA256 `7cf18b8e5b25d3ea4842dd4c8e1b78049a485b7a73ce3c82883531aff8659b25`, remains unchanged. Its two concrete fixture defects are resolved:

1. `batch_case` creates and publishes the actual U3 configuration once, before the first batch's attempts. Inherited setup supplies only U1/U2. The guard prevents subsequent batch cases from advancing routing between the already initialized schedules. The real U1 attempt has no dependencies; U2/U3 bind the actual prior U1 run, as the selected admission schema requires.
2. The same-owner savepoint test now uses the actual scoped runner for the outer owner, inspections, ordinary DEK update and savepoint rollback. The runner inherits the existing ordinary application privilege and satisfies the immutable attempt scope; no privilege, grant, admission rule or production guard changed.

I retained the preceding full fixture investigation: the later generation really advances the same card's pass head; mixed passes and foreign/sibling scope are rejected; worker jobs own private connections; both orderings use actual backend PIDs and `pg_blocking_pids`, with bounded completion and cleanup. The savepoint branch observes a real write and its rollback. The row-factory observer decodes actual returned rows and calls no product path. Assertions independently check metadata, dependency projections, union transfer, identity order, absence of permission and fresh same-owner observations; comparison with the singleton wrapper is not their sole oracle.

Static AST comparison confirms all eight predecessor test methods and every pre-existing class helper are unchanged. The corrected candidate and selected test have identical entire class ASTs; only the explicit `METHODS` and `load_tests` selection changes. The two saved test patches reproduce exactly from their named files.

## Binding and instrument judgment

Static read/hash/JSON/AST instruments checked 426 reference occurrences across 235 paths in the exact preparation and selector; none differed in hash or declared size. The selection is exactly 30 modules, four empty initializers, 140 ordered SQL files and eleven unique method IDs. The 103 selected import statements' imported names resolve to definitions/imports or the explicitly selected package submodules; no new alias is implicit.

I independently reconstructed the unchanged SQL chain: the 132-file ancestor prefix plus three pass-basis additions, then the 139-file attempt recipe, then the single source fixture producing 140. All materialized digests agree. Relative to the original seven-method source preparation, the only module replacements are the inspector and test alias; its four added IDs are the retained source09 paired-version method and the three new source10 methods. Relative to source09's eight-method instrument, the same two aliases change and only three methods are added. SQL, runtime, fixture configuration and selected parent are unchanged.

The full launcher and patch were read. Four of its six top-level function ASTs are unchanged. `bindings` only adapts the exact source10 rebind and eleven identities; `child` only changes the required successful count from eight to eleven. The inherited stale failure-message phrase “exact eight identities” does not control selection: actual discovery is compared with the eleven exact IDs, and success requires eleven tests with no failures, errors, skips, expected failures or unexpected successes. This cosmetic text does not justify changing the frozen instrument.

The exact parent remains `exchange/inference-attempt-store-2026-09-19/rehearsal/parent-240.py`, 9830 bytes, SHA256 `aa84bfe168aba57c19037a4933b8d1517e7d9eead4e3640c8fe448c8755b9e13`, lines 1–167. It retains the 240-second child and 360-second parent main-work deadlines, bounded cleanup, pinned cached image with no pull, loopback-only port 9877, label/name/image/container-ID ownership checks, child process-group termination/reaping, exact-container removal and final absence evidence. These are lifecycle bounds, not performance acceptance claims.

The original twelve forbidden call identities remain guarded in the main and newly created threads, including the pipeline, provider dispatch/health and fold entries. The trace remains active through fixture/thread cleanup. Origin, native/runtime, public-CA identity, drift, cache, process/network audit, unexpected-thread and profile-restoration checks remain intact and sticky in the final verdict. New test observers invoke no forbidden product calls. No new SQL, grant, external transport, provider invocation or whole-worker execution is selected.

## Boundary of approval

The selector is still `execution_enabled: false`, with no review slots filled, and `main` refuses it. A separately reviewed enabling-only successor must bind the independent source review and this combined test/instrument review in the required two slots. The actual eleven outcomes, real blocking witnesses, transfer markers, origin/guard evidence and owned cleanup remain prospective. This approves a bounded fictional component run; it establishes neither source10's whole-worker integration nor a latency improvement, broader Q5/F2 completion, a landing, or full-platform qualification. No target module, SQL or runtime was executed during this review.
