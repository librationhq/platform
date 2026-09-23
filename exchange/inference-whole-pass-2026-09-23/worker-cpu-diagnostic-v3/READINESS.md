# Independent readiness — CPU observer correction v3

2026-09-23 · `/root/whole_pass_independent_review` · T0 static only, maker of no inputs. No target execution.

**READY for an exact enabling-only successor and one bounded fictional diagnostic.** The source/test timing result remains unestablished.

Exact disabled runner `49bcb0c82ab2496739319086d806927d5a468246968002c31f0edf96e9ae75de` (29101 bytes), selector `3461d27e1605b2d3dcb329b356ad5efcb12656b31210fa9bab28fb5c3b6a7ca6` (63606), patch `7f5dc7a660f36b6dbdc350e90fb00e8b34cd085836888ab31380adfc58e26a82` (1551).

I reproduced the exact v2→v3 patch, compared all six operational function ASTs, and rehashed all 279 structured selection references. Only the final predicate in `child` changes operationally: after actual thread cleanup and observer shutdown it refuses a nonempty diagnostic-error list or overflow; missing diagnostic state also refuses. This closes the sole v2 finding (`e9c37beac3b8a6a479996dbe9b54d4db0421f6a637db6f5ba2a4c5b93f859b12`). Earlier state typing, bounded eight-error recording and bare re-raise remain intact; the always-forbidden guard still runs before the passive collector. No callback failure is converted into diagnostic success.

All source08/source07 selection, original single test, 81 module/160 SQL inventory, runtime, guards, physical scope, 4096-event bound, product clocks and 480/600-second limits remain unchanged. Selector differences only update predecessor/adaptation/prerequisite metadata. This candidate stays disabled until exact enabling review.

CPU1 remains failed (`OUTCOME-run01.md`, `1c2ead1457b3df46459e576569d7fd6658b80182e961dd265808489da42072b9`), including my missed initial readiness collision. The correction restores an admissible instrument; it proves neither a product improvement nor complete observation until the actual run records empty observer errors, no overflow, paired events and owned cleanup. Per-thread CPU/wall spans remain instrumented, nested and nonadditive; they cannot by themselves identify PostgreSQL time, GIL delay or uninstrumented latency. One owned runtime at a time.
