*Saved verbatim from the report of maker 9000 on F-1; nothing below this line is added or removed.*

# Separate C-W7 observation

The unchanged complete C-W7 method passed on Python3.14 / own worker9004 at20:23:50UTC, process exit0, one test in191.533s including setup. Evidence is in `attempt-c-w7-20261111T202036Z-6036/`. The manifest, log, result and first-child snapshot passed the person-terms scan (`NEW 0`). Source stayed clean at9389efe; the observer's source and dependency pins matched.

At the original failure point, the first child exited32 as intended. The direct attempt row was prepared, its outbox was claimed at generation1, its permit generation was1, and the joined read agreed. The fake contained no receipt and no accepted/refused/replay calls. No child beat line was printed, as expected for the injected immediate exit. The observer read took0.093s. Later branches and the actual test's recovery assertions also passed; those later states were checked by the unchanged assertions, not captured as separate snapshots.

This establishes this isolated run's behavior. It does not explain the original full-module empty-state failure. Both original failures remain open in the diagnostic record. The next planned verification is one controlled full-module run per interpreter, with both original failure points observed and all original test assertions preserved. Full-module runs will be serialized after the existing remaining-module queues finish. No production or test code is changed.
