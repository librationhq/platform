*Saved verbatim by the orchestrating hand from worker 4916's second SubagentHandback message (the re-check at 410cb41a0; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:27 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# Door 4916 re-check (ruling 64(b)): the checker edits on `claude/fd1c-python-4908` at `410cb41a0ea2aaf1a13679e42723b6dd20a88388`, over `138247d9d`

All four of my round-2 advisories are cured, no pin value moved, and no check got weaker. The access matrix still fails exactly the three expected tests.

**How I checked:** a fresh `git archive` export at `<scratch>/4916/tip3`, walled paths removed before I opened anything. Settings: `SPINE_TEST_WORKER=4916`, `PYTHONDONTWRITEBYTECODE=1`, Python 3.14, one module per shell call. The subject worktree is clean and still at HEAD `410cb41a0`. My container is removed: the last `docker ps -a` filter returned nothing.

**1. Assertion inventory of the native gate module: 125 → 134.** I counted with my own AST script, which lists every `assert*`/`fail*` call and every `assert` statement.
- **Removed: 1.** The loop `assertNotIn(private, " ".join(logged.output))` over STORY and CONTACT in the contradicted-row witness.
- **Added: 10.**
  - 1 is the exact `assertEqual(logged.output, [...])` that replaces the removed check.
  - 9 are in the new `test_an_owner_failure_leaves_the_queued_report_queued`.
- The sum holds: 125 − 1 + 10 = 134. Test methods go from 15 to 16.
- The clock witness's assertion text is unchanged; it only moved inside the `try`.

**2. The clock witness now sees the issued-clock clause alone (my A2).** The attempt row's metadata clock is now `AUTHORITY._profile.metadata_clock_id`, the binding's running clock. Only its issued clock is expired.
- I removed `(a.state='ISSUED' AND c.clock_id=a.issued_clock_id)` from `web_attempts.py:433-434` and ran the full module: `FAIL: test_an_abandoned_attempt_leaves_with_its_issued_clock … 1 != 0 : an attempt outlived its expired issued clock`, `FAILED (failures=1)`.
- In round 2 the same sabotage left this witness green. It now bites.

**3. The `try/finally` stops the spread into the cap test (my A1).** I removed `authority.cleanup(conn)` from `issue()` (`web_attempts.py:495`) and ran the full module.
- Only the clock witness failed (`1 != 0`, `FAILED (failures=1)`).
- In round 2 the same sabotage also failed the cap test (`1001 != 1000`). That second failure is gone.
- The `finally` deletes both the attempt row and its expired clock.

**4. The exact log assertion is stricter, not narrower.** The new assertion pins the whole of `logged.output` as one exact line: fixed text plus `tenant={T1}` and `overflow={overflow}`. STORY (`:55`, "The ramp at the east entrance…") and CONTACT (`:57`, `member@example.edu`) cannot be inside that line, so the old not-in checks are implied. It also refuses any second log line and any change to the wording. Nothing the two removed checks caught is lost.

**5. The class cleanups: nothing lost.** `tearDownClass` used to do `conn.close()` and then `db_util.stop_db()`.
- Both are now class cleanups. `stop_db` is registered before `start_db` and `conn.close` right after the connect.
- Cleanups run last-in, first-out, so the order is `conn.close`, then `stop_db`, then `_restore`. That is the same order as before.
- They also run when setUpClass raises, which the old teardown did not.
- My container was gone after the module run: the `docker ps -a` filter was empty.

**6. The surface record's two new clauses are true, and no pin moved (my A3).**
- The clauses name:
  - `UPDATE(state)` as a column grant (0129:159), below the table granularity described in point 3 of the header (`test_access_matrix.py:39`);
  - EXECUTE on `spine.current_tenant()` (0129:161) as a function grant. The matrix sweeps only relkinds `r,v,m,p` (`:164`), so it never sees functions.
- Only the message string changed: 1 assertion removed, 1 added, and the pin is still `86` (`:254`).
- The other pins are untouched: roles `5` (`:385`), and the floors `>= 4` (`:198`) and `>= 40` (`:201`).

**7. The access matrix still fails exactly the three expected tests.** `Ran 6 tests / FAILED (failures=3)`:
- `test_NO_application_role_may_WRITE_anywhere`
- `test_every_GRANTED_cell_is_PINNED_with_a_reason`
- `test_the_TOTALS_…`, failing at `6 != 5 : the role count moved to 6 …`. Its surface assertion comes first in the same test and passes.

**8. The drafted CHECKER_CHANGES entry now lists every group (my A4)** (`M-FD1c-3-cure-report.md:94` onward). It names:
- the spec flip;
- four witness groups: the slow composer, the clock witness, the contradicted row with its round-3 companion, and the log line;
- the help-link assertions, the restoration assert, and the round-3 cleanups.

The full module run at the tip passes: `Ran 16 tests in 49.666s / OK`.

## BLOCKING

**None.**

## Advisory

- **A1. The draft entry hides the one assertion this round removed.** It says round 3 "adds the exact log assertion", but that assertion *replaces* the STORY/CONTACT `assertNotIn` loop. The "Disclosed narrowing" line does not mention the removal either.
  - The replacement is stricter (item 4), so nothing is narrowed. But a checker-change record should name what it removes.
  - Cure: in group (3), write "replaces the two not-in checks with the exact log line (stricter: it implies both)".

## Could not verify

- Python 3.12, the CI version: every run here was on 3.14.
- The full oracle: not run, as the brief requires.
- Whether the new owner-failure witness has signal under the doctrine (a sabotage of its code turning it red), and the `damper.py` behaviour it covers: both are door 4915's lane, so I ran no sabotage against it.

SAFE
