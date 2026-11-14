*Saved verbatim from the report of maker 9012 on F-1; nothing below this line is added or removed.*

# C-W7 preliminary diagnosis (read only)

Observed on the clean F-1 integration clone at `9389efeb6cc5c078b62bcf007c24c0fd73796221`, base `a7da1b3`: the Python 3.14 full `test_governed_handoff_races` log marks C-W7 `FAIL`; the Python 3.12 log marks the same method `ok`. At this preliminary checkpoint, the 3.14 log ended before unittest's failure traceback. The exact failed assertion and its cause are therefore unknown.

## Witness and mechanisms

`packages/spine/tests/test_governed_handoff_races.py:514-554` runs three sequential child processes on separate fictional campuses:

1. `exit_at_lookup`: after acknowledged B intent, `GovernedHandoffFake.lookup` exits 32. The parent expects one claimed generation-1 attempt, zero fake calls, and later a generation-2 recovery entry.
2. `exit_before_accept`: after the fence's lookup and `eh_validate_entry`, fake `accept` exits 33. The parent expects the same claimed/no-call state and later generation-2 entry.
3. `exit_before_intent_commit`: `CutCWatch._exec_command` exits 31 before sending the intent COMMIT whose statement list contains the permit INSERT. The parent expects a queued episode with no attempt, then an accepted generation-1 entry using `attempt_ids[0]`.

Each `cutc_child` uses the current interpreter (`sys.executable`) and `subprocess.run(..., timeout=120)`, which reaps or kills and fails on timeout. The parent checks exit codes, PostgreSQL attempt/outbox/permit rows, and SQLite fake calls. `cutc_leases_expired` polls the database clock for up to 25 seconds before recovery beats for the first two campuses. The recovery semantics are in `triage/handoff.py`: `_recover` performs same-id fake lookup before returning an expired claim to pending, `_intent` may claim and create the next permit, and `_enter` performs a final lookup and `eh_validate_entry` before one fake accept. A failure at any of these assertions needs the traceback to locate it; an elapsed-time difference alone is not evidence of a logic regression.

## F-1 reachability

The C-W7 method and its child apparatus are byte-unchanged in the F-1 diff. The F-1 diff does not touch `worker.py`, `triage/handoff.py`, `tests/db_util.py`, or migrations. It does change `test_governed_handoff.py::handoff_web`, used by `cutc_card` during all three campuses' setup: the deflection callback now passes a minted render token. The API route validates that token and then calls the former sealing body via `_seal_deflection`. That is a reachable setup change, but no observed evidence yet ties it to the post-intent or recovery assertion. The successful adjacent C-W6/C-W8/C-W9 cases further narrow neither the specific C-W7 branch nor the failed assertion.

## Discriminating follow-up after the live module finishes

First read the terminal unittest failure block, including assertion line, expected/actual values, `out`, and any child stderr. Map that line to the three branches above before choosing a reproduction. If it fails before the lease wait, inspect the named child's return code and the first state/fake-call readback. If it fails at the pre-commit branch, distinguish an unsent COMMIT from a child hook that never fired (exit 31 versus another exit code) and compare queued/attempt state. If it fails after lease expiry, distinguish lookup settlement, generation-2 permit creation, and fake acceptance with the already-recorded state, operations, permits, and calls. Only after the original module is reaped should the owner decide whether one isolated C-W7 reproduction under Python 3.14 and the matching Python 3.12 control is warranted, each on its own reserved worker database. No reproduction was launched for this diagnosis.

## Terminal traceback addendum

The Python 3.14 module later completed: 57 tests in 1754.943 seconds, one failure. C-W7 failed at its **first** assertion, line 532, for the `exit_at_lookup` campus: `_states(a.card)` returned `[]` instead of `[('claimed', 1)]`. This is a joined read of attempts and outbox rows for that card; it does not by itself distinguish an undiscovered card, an episode that did not dispatch, an organ error, or an unexpected child exit. The assertion printed only the child's stderr tail, containing a Starlette `httpx` deprecation warning. It did not print the child's return code or captured stdout/beat report. The `exit_before_accept`, pre-commit, lease-expiry and recovery checks were never reached in this method. Python 3.12 passed C-W7 in its separate full module run; its module had a different failure, outside this diagnosis.

The narrow next observation, if the owner authorizes an isolated reproduction, is the first campus immediately after `cutc_child` returns: capture `child.returncode`, `child.stdout` (including `CUTC_CHILD_BEATS` and `errors`), episode phase, card overlay, a direct attempt/outbox read, and fake calls before any next campus or lease wait. Exit 32 plus a missing joined attempt would point to inconsistent readback or unexpected rollback; exit 0 with no attempt would point to discovery/due/organ classification; another exit code would point to child setup or hook failure. These are discriminating possibilities, not diagnoses. No reproduction or live DB inspection was performed here.
