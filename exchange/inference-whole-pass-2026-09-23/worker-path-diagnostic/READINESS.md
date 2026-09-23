# Independent passive worker-path diagnostic review

2026-09-23 · `/root/whole_regression_review`, maker of none of this runner or the selected happy-worker method. T0/off-cliff static read/hash/diff/JSON/AST review only. No target import, SQL, execution, Docker, Git/canon or parked-package action.

**REFUSED for execution in these exact bytes: the shared diagnostic collector does not enforce its advertised 512-event cap atomically.** This is an instrument correction, not a product finding or a failed test result. Preserve this disabled candidate and review a narrow successor before enabling.

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| `run_db.py` | 27231 | `9baaa5f4853027e800d8a8ef490adccde81d20488fd60fe7545f14ee6448eb17` |
| `SELECTION.json` | 61768 | `f1bd6f0dac429ba71969f703bfabea8eefb61194349fe507e3ed3ad27ff17dc8` |
| `launcher.patch` | 6770 | `55f53627506c08ad9df0a773d76eb0f5d79e3e783b1d130ccda4f5e889969404` |

At lines 299–329, multiple profiled child threads share `record['worker_path_diagnostic']`. Each can observe a length below 512, construct its row and append after another thread has consumed the remaining slot. The GIL does not make this complete multi-statement sequence atomic. The list can exceed 512; a final pair of such callbacks need not set `diagnostic_overflow`. The existing product fixture launches real concurrent stage threads, so this is a relevant observer path. Reserve the slot and append atomically or use another explicitly bounded collection/count mechanism. A small collector-only critical section must release even on an observer error and must not hold any product/database lock or invoke product work.

The rest of the bounded delta is acceptable on static inspection:

- The exact unified patch reproduces against whole-rehearsal-v4's disabled runner. Only `bindings` and `child` operational ASTs change; parent lifecycle, cleanup, import/native identity, network/process restrictions, budgets and source assembly are unchanged.
- All 578 structured reference occurrences across selector/preparation match, covering 292 paths. The same whole-v2 preparation `12f85215d8aabae6c31be530a523e1910f7815f65f36ab3a39ca4efeee2c6ec0`, source-v6, 81 modules/11 empty modules and 160 SQL entries remain exact. The preserved failed whole-v4 outcome is separately bound.
- Exactly `WholePassContracts.test_worker_commits_capture_before_provider_and_drafts_exactly_once` is explicitly instantiated from the unchanged selected class; discovered IDs must equal that one identity. The old 28-ID inventory remains a checked preparation inventory, not the executed suite. Original assertions and failure recording remain intact. No expected-failure conversion or success substitution was added.
- The collector watches ten exact selected code objects. `_PassState.started_at` is the actual numeric field; the exact `_Flight` type supplies the existing manifest stage; operation names are actual Python function names. Captured route/flags and bounded cause/step/attempt-ID arrays are primitive fictional data. There is no prompt, response, DSN, arbitrary repr, target invocation or result/state replacement. The list-only `steps` observation omits actual tuple round arguments; accepting tuples is an optional useful diagnostic correction, not a product change.
- `diagnostic_guard` invokes the unchanged 24-code forbidden guard first on every event. It is installed as the exact global/thread guard before configure/setup, and the test's local observer chains it first and restores that exact identity. Existing narrow test restrictions, socket/import/process guards and cleanup identity checks remain. The passive observer may add overhead; its timestamps cannot be represented as uninstrumented performance.
- Child480/parent600 and real product 6/30 and 4.5-second deadlines are unchanged. The collector adds no exception injection, product control, dispatch capability or external endpoint. The owned child/container lifecycle remains inherited exactly, subject to actual saved-outcome audit.

No product failure cause is established by this static review. The separate Q5 candidate remains unselected and absent from this diagnostic. Full F2/Q5/platform obligations remain open. A successor needs the collector correction, exact source bindings and enabling-only review; no reviewer-run execution is authorized.

**REFUSED — collector cap needs an atomic bounded successor.**
