# Terminal guard test-discovery successor

15 September 2026. **T0/off-cliff, report-only test integration cure.** This successor changes only `packages/spine/tests/test_terminal_holds.py`. Runtime guards, SQL, parent-lock protocol, API responses, policy and all other 33 source targets are byte-identical to the frozen predecessor. No product files were edited. Independent review remains owed; no maker acceptance or deployment claim is made.

The frozen predecessor is the 34-target guard composition `bf2fa3282a336882b40a664efea1bf119469b266c4e146e369b4a0d9d51cca6a`, manifest `0bde1dc90ca5f579d484fbbb3bd7baf27c4b7d6f3153a8590b1622f88fa0fe5d`. Its sources, reports and registered80-method evidence remain unchanged. That evidence measured its expressly selected methods; the new finding concerns what ordinary discovery would select.

## Discovery finding and correction

`discovery.py --baseline` used `unittest.TestLoader.discover` on exactly the frozen submitted module and found **223 cases**, despite only **33 methods defined by this candidate**. It preserved every selected case ID in `discovery-red.json` and exited1 for the mismatch. No PostgreSQL started for this measurement.

| Class discovered | Predecessor cases | Successor cases |
| --- | ---: | ---: |
| Confession, imported | 53 | 0 |
| Holds, imported | 19 | 0 |
| HoldsReview, imported | 29 | 0 |
| NoticeActionReview, imported | 18 | 0 |
| CorrectionDependency | 54 | 1 |
| NoticeLocks | 22 | 4 |
| ReviewLocks | 2 | 2 |
| Storage | 26 | 26 |
| Total | 223 | 33 |

The successor imports fixture **modules**, and borrows only the required setup, teardown and helper functions. NoticeLocks and CorrectionDependency inherit `unittest.TestCase`, not entire fixture suites. Renaming an imported TestCase to a private alias would still make it discoverable; module imports remove that source of duplicates.

`discovery.py` then found **33 unique cases**, with no extra cases and no intended methods missing (`discovery-green.json`). The four class counts are26 storage,2 Holds-lock,4 notice-lock and1 correction-dependency witness. `prepare.py` checks that all33 test bodies are AST-identical to the predecessor, except that the legacy preflight fixture locates its exact `0126` migration through `db_util.MIGRATIONS` instead of assuming a sibling directory beside the copied test file. No assertion was removed or weakened.

## Execution and fixture lifetimes

`run.py --compatibility` executed the **actual default-discovered suite** and explicitly added only29 maintained Holds-review and18 maintained notice-action-review methods. **All80 methods passed in115.193 seconds.** These comprise the33 own discovered methods plus47 selected compatibility methods, not the223 discovered in the predecessor. There were80 unique executed IDs, six complete start/stop fixture lifetimes, and no active fixture left behind. The final execution result and exact source/evidence digests are recorded in `verification.json` and `default-discovery-pg-final.txt`.

The initial runner's lifetime assertion was too strict: the existing Holds fixture closes both connections at teardown, while its next `start_db` removes the old container. The runner initially demanded an explicit `stop_db` call from every fixture. After7 passing methods that assumption produced three setup errors and a runner assertion failure. `default-discovery-pg.txt`, `run-first.py` and `fixture-lifetimes-first.json` preserve that failed run. It is not credited as a guard failure or a successful full run.

The corrected runner checks those connections are closed before performing its label-checked cleanup and starting the next fixture. Other fixtures retain their explicit stop behavior. Each test also requires an active fixture and an open class connection at entry. `fixture-lifetimes.json` records starts/stops, classes whose closed connections preceded runner cleanup, and whether any fixture remained active.

Worker4294 was verified absent before use. The existing PostgreSQL18 image is `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`; all starts use `--pull=never`, loopback port9795,1GiB memory,2 CPUs,256 PIDs and an ownership label. Cleanup touches only that labeled container and its volume. Python is the existing3.12.14 environment. No install, external network request, provider call or whole-repository test discovery was performed. The existing Starlette/httpx deprecation warning is preserved in output and did not prompt any dependency change.

## Exact composition and limits

`own-delta.patch` is the one-target test-only delta against the frozen predecessor. `candidate.patch` preserves all34 cumulative targets against their recorded actual originals. `source-manifest.json` records the33 unchanged source targets and all predecessor dependencies. `verify.py` reconstructs both patches in memory and verifies source/original bindings without modifying the product tree.

The predecessor's limitations remain: the current correction constructor conflicts with reopened completed-protect I1; exact correction/merged-anchor mapping, actual-axis preservation, task/flag reconciliation, legacy reconciliation and complete terminal performers are still coupled dependencies. This test-discovery cure does not resolve them or claim the guard can deploy independently. No full oracle, gate, canon/schema enactment, Git operation or independent verdict occurred. Work stops after bounded qualification for root-owned reviews.
