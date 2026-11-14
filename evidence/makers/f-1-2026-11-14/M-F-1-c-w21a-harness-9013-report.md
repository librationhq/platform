*Carried by the landing engine, the account's home directory written as `<HOME>` (ruling 287), 2 times; the original's sha256 is `83e6a2df78ee6fa7`, as this directory's README records.*

*Saved verbatim from the report of maker 9013 on F-1; nothing below this line is added or removed.*

# Prepared C-W21a observation harness

`observe_c_w21a.py` is prepared for a separate, single-test Python 3.12 reproduction on worker 9003 after the original full-module traceback is captured. It has not been run. Review it before scheduling. Proposed invocation:

`SPINE_TEST_WORKER=9003 <HOME>/Work/libration-codex/envs/python312/bin/python -I <HOME>/Work/libration-codex/units/9000/race-diagnosis/observe_c_w21a.py`

The script refuses a different commit, dirty checkout, drift in eight relevant source files, wrong Python version, wrong worker, or an existing worker-9003 container. It invokes only the unchanged `GovernedHandoffCutCCap.test_C_W21a_the_eleventh_start_is_held_oldest_first` test with its assertions and SQL untouched. Runtime wrappers observe the helper beat and the performer's nomination return values without replacing their results or adding waits. One read-only SQL snapshot precedes the beat; one follows it before the test's assertions and cleanup. This small read is disclosed as observation overhead. The harness does not alter the database clock or 70-second budget.

Each run creates a new attempt folder with a manifest, a redacted unittest log/result, and `beat-before-cleanup.json`. The latter contains input card ids and timestamps, episode origins/current due times, the actual nominated episode order, attempt/permit ids and reservation times, DB-clock samples, monotonic beat duration, fake receipt/call counts, and worker organ counts. It excludes report words, response bodies, receipts, render capabilities, and secrets. The runner suppresses test stdout/stderr and strips assertion messages from saved traces to keep those values out. A failure remains a failure and the original full-module FAIL remains separate evidence.

Pre-run review corrections: the harness now returns the actual `main()` exit code (including an unchanged test failure), checks Docker's leading-slash container name exactly, and takes the pre-beat SQL snapshot through a fresh autocommit observer connection so it does not alter the test's session setting. That extra read-only connection and query add observation overhead; neither changes product SQL, test assertions, clocks or the budget. The corrected script parsed as Python and remains unexecuted.
