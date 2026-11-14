*Carried by the landing engine, the account's home directory written as `<HOME>` (ruling 287), 2 times; the original's sha256 is `e8078f3b5982d9b3`, as this directory's README records.*

*Saved verbatim from the report of maker 9013 on F-1; nothing below this line is added or removed.*

# Prepared full race-module observer v2

`observe_full_races_v2.py` is outside the product checkout and has not been run. It derives from the reviewed v1 observer, which remains byte-exact. The original full-module failure, the v1 full-module C-W17 ratification failure, and the focused C-W17 success remain separate evidence. The v1 failure occurred during ratification before the contention setup; its cause is unresolved. The focused unchanged C-W17 test passed in 63.194 seconds with status 201. V2 is prepared for the originally owed Python 3.14 control run, not a new Python 3.12 repeat.

Allowed invocation pairs remain Python 3.12/worker 9003 or Python 3.14/worker 9004. The planned control command is:

`SPINE_TEST_WORKER=9004 <HOME>/Work/libration-codex/envs/python314/bin/python -I <HOME>/Work/libration-codex/units/9000/race-diagnosis/observe_full_races_v2.py --python 3.14 --worker 9004`

Before running, v2 verifies clean commit `9389efeb6cc5c078b62bcf007c24c0fd73796221`, nine product source hashes including `console_api.py`, the three helper hashes, six dependency versions, interpreter, worker, and absence of an occupied worker container. It loads the unchanged 57-test module. Every invocation creates a fresh `attempt-full-v2-*` folder with manifest, all terminal test names and redacted failure locations in `run.log`, result counts in `result.json`, and case captures before assertions or cleanup.

The C-W21a and C-W7 observations are copied from v1. Only while the exact C-W17 case calls `gh.cutc_ratify`, v2 observes its ratification helper, `ratify_artifact` performer, and `_handoff_conn`. It records whether each boundary was entered and returned, the performer's integer return status, exception types and validated SQLSTATE, allowed refusal codes, and the HTTP status and allowed error code from the failed helper's traceback response. It saves `c17-ratify-before-cleanup.json` in `finally` on success or failure. It records no response body, raw exception message, SQL, credentials, or capability string. The C-W17 safe-value functions and traceback-response reader come from the pinned, unchanged `observe_c_w17.py` helper. All other calls pass through to their original functions.

The observer adds Python wrapper and file-write overhead to C-W17; the retained C-W21a and C-W7 observers add their already disclosed read-only connections and timing overhead. It adds no delays, retries, SQL writes, clock changes, or test assertion changes. Capture errors are recorded by type where possible and do not replace the original test result. Test stdout/stderr is suppressed; the test-result formatter saves exception type and file/line only. A new pass would not explain or erase either prior failure.

Preparation checks only: Python AST parsed; the three helper pins, nine product source pins, and v1 file hashes matched current bytes; product checkout was clean. V2 script SHA-256: `6717d70cce5a140fd4ce473663cb3e7b23dc6f5872a10737a9fee7a2997d7b98`. V1 script SHA-256: `a2cc617506f61c25aa8088df27169a007e9b54c298dc0803c5ad1055b8a284fd`. V1 note SHA-256: `1b5c0947e91634bf07ac0eb3b264584e7597a90943be15d8e1f827c02d31d548`.
