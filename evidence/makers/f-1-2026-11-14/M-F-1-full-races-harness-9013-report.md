*Carried by the landing engine, the account's home directory written as `<HOME>` (ruling 287), 4 times; the original's sha256 is `730d30fb0516703f`, as this directory's README records.*

*Saved verbatim from the report of maker 9013 on F-1; nothing below this line is added or removed.*

# Prepared full race-module observer

`observe_full_races.py` is outside the product checkout and has not been run. It accepts only these explicit pairs:

- Python 3.12, worker 9003: `SPINE_TEST_WORKER=9003 <HOME>/Work/libration-codex/envs/python312/bin/python -I <HOME>/Work/libration-codex/units/9000/race-diagnosis/observe_full_races.py --python 3.12 --worker 9003`
- Python 3.14, worker 9004: `SPINE_TEST_WORKER=9004 <HOME>/Work/libration-codex/envs/python314/bin/python -I <HOME>/Work/libration-codex/units/9000/race-diagnosis/observe_full_races.py --python 3.14 --worker 9004`

Before running, it verifies clean commit `9389efeb6cc5c078b62bcf007c24c0fd73796221`, eight product source hashes inherited from the pinned single-test observers, both observer hashes, six dependency versions, interpreter, worker and absence of an occupied worker container. It then loads the unchanged 57-test module and preserves all original assertions and SQL. Each invocation creates a new attempt folder with source/dependency manifest, `run.log` containing every terminal test name and redacted failure locations, `result.json` with outcome counts, and C-W21a/C-W7 captures before their assertions and cleanup.

For C-W21a alone, a `gh.cutc_beat` wrapper records input card order, DB-clock and monotonic beat interval, pre/post read-only row snapshots, exact due nomination order, safe worker counts, per-row failure types and ids, fake call counts and receipt count. A temporary `_isolated` step wrapper records exception type and row key; it also records a source step from a fixed performer-function allowlist, a five-character uppercase alphanumeric SQLSTATE, a bounded identifier constraint, and a bounded `HandoffRefused.code` identifier. Unmatched values become null or `unknown`; no exception message or SQL is saved. The wrapper rethrows the same exception unchanged. Those wrappers pass through other tests. For C-W7 alone, the first `exit_at_lookup` campus wrapper records child return code, sanitized child beat counts/errors, direct state, permits and fake counts before its first assertion; other campuses pass through. Capture errors are recorded by type and do not replace test results.

The wrappers add observer connections/reads and small Python timing overhead. They add no wait, retries or writes, and do not change the 70-second budget. Test stdout/stderr is suppressed so raw report bodies, receipt links or render capabilities cannot enter the saved log. The result formatter records exception type and file/line only. The two original full-module exit-1 logs remain separate evidence; new passes would not explain or erase them. The isolated C-W7 observer passed; root will review and schedule this harness separately.

Preparation checks only: the script parsed as Python; a static check matched both pinned helper hashes and all eight product hashes against the clean checkout. A copied C-W7 helper hash typo was corrected before any execution. The C-W21a exception capture was then narrowed to validated identifiers before execution. Prepared script SHA-256: `a2cc617506f61c25aa8088df27169a007e9b54c298dc0803c5ad1055b8a284fd`.
