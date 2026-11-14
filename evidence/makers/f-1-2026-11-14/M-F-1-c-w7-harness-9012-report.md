*Carried by the landing engine, the account's home directory written as `<HOME>` (ruling 287), 2 times; the original's sha256 is `60a082b1f764c79c`, as this directory's README records.*

*Saved verbatim from the report of maker 9012 on F-1; nothing below this line is added or removed.*

# Prepared C-W7 observation harness

`observe_c_w7.py` is prepared for one Python 3.14 reproduction of the unchanged C-W7 method on worker 9004. It has not been run. Proposed invocation after owner review and an available test slot:

`SPINE_TEST_WORKER=9004 <HOME>/Work/libration-codex/envs/python314/bin/python -I <HOME>/Work/libration-codex/units/9000/race-diagnosis/observe_c_w7.py`

The script refuses an unexpected checkout commit, dirty checkout, drift in eight relevant source files, wrong Python or pinned dependencies, wrong worker, or an existing worker-9004 container (including stopped containers). It invokes only the actual `GovernedHandoffCutCProcessDeath.test_C_W7_death_before_intent_commit_after_ack_or_before_accept_never_double_enters` test. The class setup, child subprocesses, SQL, assertions, 120-second child timeout, 25-second lease poll, and cleanup remain the test's own. The wrapper returns the original `_campus` result unchanged and observes only the first `exit_at_lookup` child after it has been reaped and before the first assertion.

Each run creates a distinct `attempt-c-w7-*` folder with a manifest, redacted unittest log/result, and `first-child-before-assertions.json`. The observation records child return code, sanitized beat counters and exception type names if the child printed a beat, fixed-enum manual-reason counts and held cap/drift counts, and a read-only snapshot from a fresh autocommit connection: card overlay, episode phase/times, direct attempts, direct outbox rows, the same joined states the assertion reads, and permit generations. It also reads the first child's fake store for receipt count and fixed accepted/refused/replay call counts, discarding receipt contents. It records no report words, response bodies, receipt contents, rendered capability, secret, or raw child stdout/stderr. Test stdout/stderr go to a sink; assertion messages are stripped from saved traces. An unchanged test failure remains a failure and returns exit code 1.

The fresh observer connection sets only its own tenant context and runs SELECTs. Its after-child snapshot adds measurable time before the first assertion and could slightly affect later lease timing; the script records that duration. It does not change product SQL, test state, clocks, waits, or assertions. This one observation cannot establish a stable cause if the failure does not reproduce, and a successful isolated run does not erase the original full-module failure.
