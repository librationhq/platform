*Saved verbatim by the orchestrating hand from worker 4916's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:56 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# Door 4916: ruling 64(b), the instrument vantage over the FD1c cure round 2 checker edits

**What I checked:** branch `claude/fd1c-python-4908`, tip `138247d9d4e612a50c222105170344838bb5474e`, compared with `3cc18d0e4`. The delta touches 9 files (`git diff --stat`). I ran everything on `git archive` exports at `<scratch>/4916/{tip,before}`, with the walled paths removed before I opened anything. Settings: `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4916`, Python 3.14, one module per call. The subject worktree is still clean at the same HEAD, and my container `spine-intake-test-pg-4916` is gone (`docker ps -a` empty).

## Mandate, item by item

**1. The pins (58, 480, 86): all three re-measured and confirmed.**
- `0129_member_web_attempts.sql` is byte-identical before and after (`cmp` passed, and `diff -rq db/` shows no change). So 0129 was already in place at `3cc18d0e4`, and the delta only moves the pins up to it.
- The CREATE TABLE has six FKs. One is `tenant_id→tenants` (0129:32). The other five are composite: (0129:60–64)
  - `(tenant_id, initial_report_id)` and `(tenant_id, current_report_id)` → `reports`
  - `(tenant_id, issued_clock_id)`, `(tenant_id, metadata_clock_id)` and `(tenant_id, source_clock_id)` → `retention_clocks`
- Querying the catalog on the live DB gave the same six constraints.
- **Governed edges.** I ran the module's own predicate (`test_tenant_coherence.py:258-270`): **58 in total, 53 excluding `member_web_attempts`**. It is 5 and not 6 because that predicate excludes `spine.tenants` (`:270`).
- **Internal RI triggers.** Again the module's own predicate (`:363-377`): **480 in total, 456 excluding the table's constraints**. 0129's constraints own exactly 24 internal triggers, all `tgenabled='A'`: 12 on `member_web_attempts`, 6 on `retention_clocks`, 4 on `reports` and 2 on `tenants`. That is 6 FKs × 4.
- **Surfaces.** The module's own `_surfaces` query (`test_access_matrix.py:162-168`) gives **86 in total, 85 excluding the table**.
- **Surface record checked against the DB and 0129:**
  - The table is tenant-scoped, with `relrowsecurity` and `relforcerowsecurity` both `t|t` (0129:91-92).
  - `has_table_privilege` for `spine_app` gives exactly SELECT, INSERT and UPDATE. That matches 0129:147-148 (REVOKE ALL, then GRANT S/I/U).
- **Runs:** `test_tenant_coherence` gave `Ran 6 tests in 15.712s / OK`.
- **Verdict:** both movement records are true.

**2. The flipped cap leg: an honest restatement, not a weakening.**
- BEFORE `:522` asserted `(2, committed)`, which pinned the window DELETE that the B2 cure removes (`web_attempts.py` diff at the old cleanup body). AFTER `:554` asserts `(cap + 2, committed)`.
- **The cleanup call: the old leg's coverage really did move to the new witness.** I removed `authority.cleanup(conn)` (`web_attempts.py:495`):
  - Full module: `FAIL: test_an_abandoned_attempt_leaves_with_its_issued_clock … 1 != 0 : an attempt outlived its expired issued clock`. The cap test also failed (`1001 != 1000`), but only because the failed witness left its row behind (see A1).
  - Cap test run alone under the same sabotage: `Ran 1 test … OK`. So the cap witness no longer bites on the cleanup call. The new witness is the only one that does, exactly as the maker says.
- **The window filter: the cap witness still bites.** I removed `AND a.issued_at_canonical::timestamptz>=%s` (`:514`): `FAIL: test_reporting_cannot_be_closed_by_abandoned_attempts … 503 != 303 : abandoned attempts closed reporting for good`. That was the only failure.
- **The flipped leg has signal in its new direction.** I put BEFORE's window DELETE back: `(2, 9) != (1002, 9)` at the cap leg, plus `(403, None) != (303, …)` in the slow-composer witness.
- **What the old leg witnessed that is no longer witnessed:** "an abandoned attempt is gone within the issued window". That stopped being a property of the code when the cure landed, and the maker's draft entry discloses the flip as a spec change (report:179, :184). The storage ceiling this creates (about 720,000 rows over a 30-day clock, `web_attempts.py` cleanup comment) is a behaviour question for door 4915, not an instrument weakening.

**3. Every assertion in the native gate module (AST inventory).**
- I counted every `assert*`/`fail*` call and every `assert` statement, normalised:
  - BEFORE: 108. AFTER: 125, which is 108 − 1 removed + 18 added.
  - Test methods: 12 before, 15 after.
- **Removed: 1.** BEFORE `:522` `(2, committed)`, replaced by `:554`. What covers it now is laid out under item 2.
- **Changed in effect, not in text: 1.** The pages loop now fetches `/report/emergency-help` (`:439`). The old path `/emergency-help` is now the SPA's route, and `test_health_seam.py:561` covers it.
- **Added: 18.**
  - `_restore`'s leak assert (`:147-149`).
  - 3 in the slow-composer witness (`:578`).
  - 1 in the clock witness (`:607`).
  - 8 in the contradicted-row witness (`:734`).
  - 2 help-link assertions (`:456`, `:477`).
  - 3 in the cap test (`assertLogs`, the exact log line, the `cap+2` leg).
- **Moved:** `_forget()` and the env pop went from `tearDownClass` into the class cleanup, which is registered first (`:117`). That makes the teardown stronger, not weaker.
- **Runs:** `Ran 15 tests in 49.093s / OK`.

**4. Journey 1's row: the old guarantee still holds.**
- The census is exact set equality (`test_journey_1_member_reports.py:544`), and every GET in it is probed with her ids, checking for contacts, words and ids (`:549-563`).
- The 1-line change is a data change only: 96 asserts before, 96 after, 0 removed, 0 added.
- **Runs:** journey 1 gave `Ran 1 test in 20.496s / OK`. This run had no `web/dist` in the export, so the SPA-key branch did not apply.
- `test_health_seam.py` is unchanged (`cmp` passed). It still pins `/emergency-help` as an SPA deep link (`:561`) and gave `Ran 31 tests / OK`.

**5. The access matrix at the tip: three failures, and the surface pin passes.**
- **Runs:** `Ran 6 tests / FAILED (failures=3)`:
  1. `test_NO_application_role_may_WRITE_anywhere`, on the cleanup role's DELETE on `member_web_attempts`.
  2. `test_every_GRANTED_cell_is_PINNED_with_a_reason`, on three appeared cells: S/D on `member_web_attempts` and S on `retention_clocks`.
  3. `test_the_TOTALS_…`, failing at the role pin `:380` with `6 != 5 : the role count moved to 6 … does not move without a decision record`. Its surface assertion at `:254` comes first in the same method and passes.
- No cleanup-role cell is in GRANTED. The only mentions of that role are inside the record string at `:257` and `:263`.
- The role pin and its message are unchanged (the diff has one hunk, at the surface pin).

**6. Shape.**
- In `test_tenant_coherence` and `test_access_matrix`, only the numbers and the message strings changed. Each new record is prepended, and the old record is kept after "Before:". No SQL, derivation or list changed.
- Untouched (`diff -rq` gave no output for any of them): `evals/`, `tools/`, every other test file, and the files that hold `UNRULED` lists (`test_console_panel_sentences.py`, `test_criteria_expand.py`, `test_migrations.py`).
- `tools/archmap.py --check`: `ARCHITECTURE_MAP.md is byte-equal to regeneration`. Only line numbers moved, and there are still 5 shapes.

## BLOCKING

**None.**

## Advisory

- **A1. The new clock witness does not clean up after a failure, so one red spreads into a second test.**
  - Under the cleanup sabotage, the row it left behind made the cap test fail as well (`1001 != 1000`), because `held` (`:519`) counts ISSUED rows of every age. The new witness also leaves its expired `retention_clocks` row in place for the rest of the class.
  - Cure: wrap `test_an_abandoned_attempt_leaves_with_its_issued_clock` (`:607`) in `try/finally`, deleting its attempt row by `attempt_id`.
- **A2. The witness's name promises more than it can show: it does not separate the issued-clock branch.**
  - The test sets `issued_clock_id = metadata_clock_id = clock` (`:635`). I removed the `(a.state='ISSUED' AND c.clock_id=a.issued_clock_id)` branch (`web_attempts.py:433-434`) and the witness stayed green (`Ran 1 test / OK`).
  - This is not new: BEFORE witnessed no such branch either. The fictional binding also uses one clock for both slots (`app.py:1737-1738`).
  - Cure: give the row a separate metadata clock that has not expired, so only the issued-clock branch can remove it.
- **A3. The surface record leaves out two of the cleanup role's grants.**
  - The record at `test_access_matrix.py:263-266` lists "SELECT and DELETE on it, SELECT on spine.retention_clocks". 0129 also grants `UPDATE(state)` (0129:159) and EXECUTE on `spine.current_tenant()` (0129:161).
  - I measured the column grant: `has_table_privilege(…,'UPDATE')=f`, `has_column_privilege(…,'state','UPDATE')=t`. So this matrix cannot see it, which is the table-granularity limit `:39-41` already admits.
  - Cure: one clause naming `UPDATE(state)` as a column grant outside this matrix's granularity and pending item 13. Add the same clause to the draft CHECKER_CHANGES entry.
- **A4. The draft CHECKER_CHANGES entry undercounts the new witnesses.**
  - It names three: the cleanup call, the lineage split and the log line (report:179). The AST shows 18 added assertion calls. Missing from the entry: the slow-composer witness, the two help-link assertions, and the class-cleanup leak assert.
  - Cure: list all four groups by name.
- **A5. Journey 1 is a bound file, and its re-binding (ruling 194) is the hand's.** I ran no binding checker.

## Could not verify

- Python 3.12, the CI version: every run here was on 3.14.
- Journey 1 with a built `web/dist`, which `land.sh` builds and where the census's SPA-key branch applies. My export had no build.
- Any binding or pin checker for journey 1's new digest (`fb3aea82…`).
- The full oracle: not run, as the brief requires.
- Behaviour beyond what the instruments touch: that is door 4915's lane.

SAFE
