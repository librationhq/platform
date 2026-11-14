*Carried by the landing engine, the account's home directory written as `<HOME>` (ruling 287), 2 times; the original's sha256 is `09cf1fda81a82c04`, as this directory's README records.*

*Saved verbatim from the report of maker 9012 on F-1; nothing below this line is added or removed.*

# Prepared C-W17 ratification observer

`observe_c_w17.py` is prepared for one focused Python 3.12 run of the unchanged C-W17 test on worker 9003. It has **not** been run. Proposed owner invocation after review:

`SPINE_TEST_WORKER=9003 <HOME>/Work/libration-codex/envs/python312/bin/python -I <HOME>/Work/libration-codex/units/9000/race-diagnosis/observe_c_w17.py`

The script reuses the pinned, clean-checkout and unoccupied-container preflight from `observe_c_w21a.py`, pins that helper's hash, pins `api/console_api.py`, and checks the exact runtime dependency versions. It creates a new `attempt-c-w17-*` folder. It runs the actual C-W17 test with its assertions, SQL, clocks, waits, fixture, and cleanup unchanged. The only wrappers delegate to the real `gh.cutc_ratify`, `ratify_artifact`, and `_handoff_conn`, returning values and re-raising exceptions unchanged.

Pre-run correction: the first prepared script had a truncated `console_api.py` SHA-256 literal. That version was never executed; its preflight would have refused source drift before any test. The literal has been replaced from a computed file digest. A static preflight now checks the lengths and bytes of all nine product source pins, the shared helper pin, and dependency versions before the worker/Docker preflight. The performer wrapper also records the integer status from a returned `(status, result)` tuple without saving the result.

If the artifact POST fails the helper's 201 assertion, the wrapper reads its response from the original traceback frame before cleanup. It saves only HTTP status and a fixed-allowlist `detail.code`; it also records whether the performer and handoff connection were entered, and sanitized exception type and five-character SQLSTATE from the performer or translated connection boundary. It never writes response bodies, artifact data, request ids, credentials, cookies, report words, or exception messages. The redacted unittest result keeps only failure frames and preserves the original pass/fail exit code. A passing focused run would not erase the full-module ratification failure.
