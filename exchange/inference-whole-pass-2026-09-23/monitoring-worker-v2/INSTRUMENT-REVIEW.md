# Independent monitoring instrument review — v2

**Static review approved for the exact one-method scope below. Product execution remains disabled pending the exact v2 synthetic mechanics result and a separately reviewed enabling successor.** This is T0, off-cliff, exchange-only review: file reads, hashes, JSON, AST and patch comparison. I made none of this adapter, launcher or selected test. I executed no adapter, product, SQL or Docker operation.

## Exact reviewed bytes

| Artifact | SHA-256 |
| --- | --- |
| `BINDINGS.json` | `5d3a16ff75657e389a94c71bbdb4f29183cde12ac6a8a38ac9b0e0b5c27068c3` |
| `PREPARATION.json` | `f7f2f1dfb087c235283c20b3b5e9cdc3ad2276c0ea570d7c86266639d5b149a2` |
| `SELECTION.json` | `2fa9eabe18185b68977600196579fb8becbbce0e0ebf592752ebcc0b8596cdf7` |
| `run_db.py` | `f6e90045532e11060e4c83898be8a7606fe02ed986264c50497f8ea07bb92671` |
| `selective_monitor.py` | `911220bcb86ed73b1d5c20dc5da61332a87c6c13da80d290f1ddd76978c9910f` |
| `test_worker.py` | `477b9c1fb5dd7ac404f91d1420adcc3727d8ff76c7d1520244905c65e0b97a88` |

All 559 reference occurrences across these bindings/preparation/selection resolve to matching hashes and declared lengths, covering 294 unique paths. This count includes `BINDINGS.json`'s references, unlike the maker's narrower static count. I reproduced all three patches exactly. The entire fixture AST and all six operational launcher function ASTs equal v1. All 76 source08 product aliases, 160 ordered SQL inputs, runtime, configuration and parent lifecycle remain unchanged. Only the fixture and adapter aliases change within the 81-module/11-empty-package selection. Source09 is absent. Exactly the original `WholePassContracts.test_worker_commits_capture_before_provider_and_drafts_exactly_once` is selected; its assertions, scheduling waits and actual 6/30-second product settings are unchanged. Parent/child bounds remain 600/480 seconds.

## Correction and enforcement boundary

V1's refusal (`../monitoring-worker-v1/INSTRUMENT-REVIEW.md`, `f1d2948b6b384eed909f69bb420579f13a311cfed2c835d852c44aad0cb42304`) is preserved. V2 removes the redundant second tool and the false claim that one tool guards product calls nested inside another tool's callbacks. It truthfully records `nested_callback_calls_are_monitored=False`.

One owned tool (ID 3) registers local `PY_START` on the exact guard/observation union and local `PY_RETURN` on observed codes. The 24 outer and 14 fixture forbidden identities form 26 distinct guard codes; the 17 diagnostic and seven fixture observations form 19 distinct observed codes; their entry union is 45. Strong references and `id` plus `is` checks retain exact code identity. At each selected entry the outer guard runs before diagnostics and the fixture hook; fixture-only forbidden entries reach the local guard while its observation scope is active. No code is replaced by a fake profile or no-op guard.

Global `PY_UNWIND` and `RAISE` immediately filter exact code identities. Actual caller frames are checked before observation. An exceptional dispatch return reads the actual frame's existing receipt holder via the separate unwind event; it is not fabricated from a normal-return event or a substitute dispatch. The SQL observer retains the actual exception at the existing exact code boundary. Neither path grants product-call authority to a callback.

I reproduced all 14 function AST hashes and direct-call inventories in `CALLBACK-CALLS.json` and read their bodies, the actual selected test, and `CALLBACK-GRAPH.md`. The monitoring callbacks perform identity checks, bounded recording, primitive field reads, clocks, locking and the selected `inspect_tail` event barrier. That hook only recognizes the real pipeline return and waits/releases through its existing event; it invokes no product function. Its competing worker invocation remains on the ordinary test thread. `inspect_request` is an ordinary HTTP peer-thread callback whose actual database/security admission calls remain monitored; it is not a monitoring callback. This is a static property of the exact frozen callback graph, **not runtime protection against arbitrary nested callback work**. Different hooks or control tests require a new review.

Owned tool/mask/callback identity checks, generator/coroutine exclusion, absence of legacy profile/trace, and sticky callback-error handling remain. Monitoring stays installed through actual thread cleanup. Teardown checks/removes owned masks, callbacks and tool IDs; final success also requires no callback/diagnostic errors, no overflow, no live new threads, exact runtime/origins, no forbidden/audit hits or drift, and both fixture scopes closed. Failure does not become success through cleanup. The unchanged finite parent owns/reaps its child and removes only its owned container.

## Synthetic evidence and remaining prerequisite

I independently read the saved v1 synthetic result (`../monitoring-synthetic-v1-result.json`, `d1b3f6767690823321c22654f20829187ffd8ce645819167a7039589956426f7`). It demonstrates the nested-callback exclusion in both thread modes and the original profile baseline; ordinary repeated forbidden entries are blocked with the exact exception, and normal/unwind actual receipt observations and owned cleanup are recorded. These are adapter mechanics observations, not product acceptance, and they do not establish v2's changed mask/registration behavior.

The proposed `../monitoring-synthetic-v2.py` is exactly 4,560 bytes, SHA-256 `7c512a773c50c3c9fdeeacb6344a88a1f0324590ec10e4e9890279f203b2fc36`. Its only changes from the reviewed/executed v1 script are the adapter path and pinned adapter digest. I re-read it and approve its suitability for the separate bounded stdlib-only mechanics run: pinned isolated Python 3.12.14, 15-second alarm, six bounded main/new-thread cases, three-second joins, exact adapter hash before loading, no product imports, no database/network or Git. Intentional forbidden-entry tests must remain visibly disqualified while still clearing all owned resources. Root must read and bind its actual saved result before preparing product enabling; the preparation's shorter prerequisite list does not waive this condition.

No concrete blocking source defect remains within this narrowly reviewed instrument. There is no whole28/control-test equivalence, latency qualification, comprehensive Q5/F2 acceptance, landing approval or platform-completion claim. V1 and all failed product observations remain preserved.
