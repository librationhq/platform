*Saved verbatim by the orchestrating hand from worker 4908's SubagentHandback message (cure round 3; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:21 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed.*

# MAKER 4908, FD1c cure round 3: report

**Where:** worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/fd1c-python-r2`, branch `claude/fd1c-python-4908`. Built on `138247d9d4e612a50c222105170344838bb5474e`; HEAD is now **`410cb41a0ea2aaf1a13679e42723b6dd20a88388`**.

**State at the end:** not pushed. `git status --porcelain --ignored` is empty, and the 4908 container count is `0` (07:20 IST by `date`). Every module ran alone in its own shell call, with `SPINE_TEST_WORKER=4908`. Python here is 3.14; CI runs 3.12.

## Commits

| sha | item | numstat |
|---|---|---|
| `c0022e714` | 1: only row faults are quarantined | damper.py 21/3, test_fd1c_native_gate.py 53/0 |
| `edf4b5632` | 2: "quarantining … (commits with the arriving submission)" | damper.py 5/2, test_fd1c_native_gate.py 8/2 |
| `054b65e25` | 3: container and connection become class cleanups | test_fd1c_native_gate.py 4/5 |
| `b5cdf640f` | 4: the clock witness sees the issued-clock clause | test_fd1c_native_gate.py 5/3 |
| `1bd0d15e3` | 5: the clock witness cleans up after itself | test_fd1c_native_gate.py 17/7 |
| `410cb41a0` | 6: the surface record names the two invisible grants | test_access_matrix.py 6/1 |

Files at HEAD (sha256 first 16 hex, then line count):
- `damper.py`: `c2975a0c8dce9ad7`, 1453 lines
- `test_fd1c_native_gate.py`: `e8e1e9ef600c8376`, 846 lines
- `test_access_matrix.py`: `0efd2d01b23b9336`, 507 lines

## Each item, red then green (verbatim)

**1, door 4915's A1.**
- **Change:** `_ROW_LINEAGE_FAULTS = {FD1C_LINEAGE_CONFLICT, FD1C_LINEAGE_STATE}` (`damper.py:936`).
  - Inside a submission, any other lineage failure logs tenant, channel, overflow id and class, leaves the row queued, and `break`s without raising (`:1023-1035`).
  - A `continue` would re-claim the same row, because the savepoint rollback releases its lock.
  - The worker still raises.
- **Witness:** `test_an_owner_failure_leaves_the_queued_report_queued` (`test_fd1c_native_gate.py:795`). The source owner returns `None` only when report and overflow are both set. Then:
  - the worker raises `FD1C_LINEAGE_POLICY`;
  - the native POST returns 303, delta 1;
  - the quarantine count is 0;
  - the row is `(None, 1)`;
  - the log line is exact;
  - once the owner answers, the worker lands the report and links it.
- **Red:** `Ran 1 test in 16.842s` / `FAILED (failures=1)`, `1 != 0 : a report the owner could not associate was quarantined`.
- **Green**, together with the contradicted-row witness: `Ran 2 tests in 20.118s` / `OK`.
- **Sabotage** (quarantine everything): `Ran 1 test in 16.843s` / `FAILED (failures=1)`, same line. Restored, `cmp` 0.
- `test_damper`: `Ran 57 tests in 20.246s` / `OK`.

**2, door 4915's A2.**
- **Change:** the line now reads "quarantining a queued report on a receipt-lineage row fault (commits with the arriving submission): tenant=… channel=… overflow=… refusal=…" (`damper.py:1037-1044`).
- **Witness:** the contradicted-row witness now asserts the exact `logged.output`. This replaces its two not-in checks for story and contact; exact equality is stricter.
- **Red:** `Ran 1 test in 19.027s` / `FAILED (failures=1)`, `Lists differ: ['ERR[29 chars]er:queued report quarantined on a receipt-line…'] != ['ERR[29 chars]er:quarantining a queued report on…`.
- **Green:** `Ran 1 test in 18.166s` / `OK`.

**3, door 4915's A4.**
- **Change:** `addClassCleanup(db_util.stop_db)` and `addClassCleanup(cls.conn.close)` (`:121`, `:131`); `tearDownClass` is removed.
- **One deviation from the brief:** `stop_db` is registered just *before* `start_db`, not after. That way a start that fails after `docker run` is also removed; `stop_db` is `docker rm -f -v` and harmless when no container exists.
- **Evidence:** the scratch `a8_driver.py`, extended to report the connection and the container.
  - Red: `Ran 0 tests in 17.762s` / `FAILED (errors=1)` (the injected fault), `connection open: True`, `container after: spine-intake-test-pg-4908`.
  - Green: `Ran 0 tests in 17.292s` / `FAILED (errors=1)`, `origin leaked: False | binding leaked: False`, `connection open: False`, `container after:` (empty).
- An ordinary test of the class: `Ran 1 test in 16.971s` / `OK`, container count 0.

**4, door 4915's A5 and door 4916's A2.**
- **Change:** the row now takes `metadata_clock_id = AUTHORITY._profile.metadata_clock_id` (running), with the expired clock as `issued_clock_id` only.
- **Sabotage:** the clause `OR (a.state='ISSUED' AND c.clock_id=a.issued_clock_id)` removed.
  - Old witness: `Ran 1 test in 16.438s` / `OK` (blind).
  - New witness: `Ran 1 test in 16.357s` / `FAILED (failures=1)`, `1 != 0 : an attempt outlived its expired issued clock`.
  - Restored, `cmp` 0.
- **Green:** `Ran 1 test in 16.713s` / `OK`.

**5, door 4916's A1.**
- **Change:** a `try/finally` deletes the witness's attempt row (by `attempt_id`) and its expired clock row.
- **Sabotage:** the cleanup call removed from `issue()`, with the clock witness and the cap test run together.
  - Before the change: `Ran 2 tests in 31.014s` / `FAILED (failures=2)`, the clock line plus `1001 != 1000 : issuance did not close at the profile's cap`.
  - After the change: `Ran 2 tests in 44.895s` / `FAILED (failures=1)`, the clock line only.
  - Restored, `cmp` 0.
- **Green:** `Ran 2 tests in 47.170s` / `OK`.

**6, door 4916's A3.**
- **Change, text only:** the record (`test_access_matrix.py:263-269`) now also names `UPDATE(state)` (a column grant below table granularity, the header's point 3) and EXECUTE on `spine.current_tenant()` (0129:161). The surface sweep covers relkind r, v, m and p only, so it never sees that function. Both wait on item 13. No pin value moved.
- **Run:** `Ran 6 tests in 16.076s` / `FAILED (failures=3)`. These are exactly:
  - `test_NO_application_role_may_WRITE_anywhere`
  - `test_every_GRANTED_cell_is_PINNED_with_a_reason`
  - the totals test, failing on `6 != 5 : the role count moved to 6`

## Final runs, on HEAD

| module | rc | result |
|---|---|---|
| test_fd1c_native_gate | 0 | `Ran 16 tests in 48.279s` / `OK` |
| test_damper | 0 | `Ran 57 tests in 19.612s` / `OK` |
| test_journey_1_member_reports | 0 | `Ran 1 test in 20.351s` / `OK` |
| test_health_seam | 0 | `Ran 31 tests in 16.541s` / `OK` |
| test_access_matrix | 1 | `Ran 6 tests in 16.076s` / `FAILED (failures=3)`: the expected three above. The final tree has no change to this file after that run. |
| test_tenant_coherence | 0 | `Ran 6 tests in 15.340s` / `OK` |
| test_suite_integrity | 0 | `Ran 6 tests in 35.430s` / `OK` |
| `tools/archmap.py --check` | 0 | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`. No map change was needed. |

## Draft `CHECKER_CHANGES.md` entry (yours to number and apply)

> ## N · 2026-10-11 — FD1c: the count pins move with migration 0129; the native gate's witnesses follow cure rounds 2 and 3 (rulings 64 and 89)
>
> - **What changed:**
>   - `test_tenant_coherence.py`: governed edges 53 → 58 and internal RI triggers 456 → 480, each with its movement record.
>   - `test_access_matrix.py`: surfaces 85 → 86. The record names the cleanup role's three table cells and the two grants the matrix cannot see, `UPDATE(state)` (column) and EXECUTE on `spine.current_tenant()` (function). Those cells, the role-count pin (5) and both role tests are untouched, pending the founder's ruling on the cleanup principal.
>   - `test_journey_1_member_reports.py`: `GET /emergency-help` becomes `GET /report/emergency-help`.
>   - `test_fd1c_native_gate.py` changes:
>     - **Spec flip:** the cap leg goes `(2, committed)` → `(cap + 2, committed)` (the window deletion is removed).
>     - **The four new witness groups:**
>       - (1) the slow composer, `test_a_slow_composer_keeps_the_report_when_someone_else_issues`;
>       - (2) the clock witness, `test_an_abandoned_attempt_leaves_with_its_issued_clock`. Round 3 gives it a running metadata clock, so the issued-clock clause is seen alone, and a `finally` cleanup;
>       - (3) the contradicted row, `test_a_contradicted_queue_row_does_not_refuse_the_arriving_report`. Round 3 adds the exact log assertion. Its round-3 companion is `test_an_owner_failure_leaves_the_queued_report_queued`;
>       - (4) the log line: the exact WARNING asserted in the cap test.
>     - **Plus:**
>       - the help-link assertions: every page's header link and the form's `?return=` link at `/report/emergency-help`;
>       - the class-cleanup restoration assert;
>       - round 3's class cleanups for the container and the connection.
> - **Why:** doors 4897, 4898, 4915 and 4916. Every number was read from a module run.
> - **Commits (maker 4908):** `302a17f62`, `4fb867cbf`, `e275f847e`, `c18c5d06e`, `85fdd4cb8`, `7c285acd2`, `138247d9d`, `c0022e714`, `edf4b5632`, `054b65e25`, `b5cdf640f`, `1bd0d15e3`, `410cb41a0`.
> - **The doors:** 4915 and 4916 SAFE on `138247d9d`. Round 3 is owed its doors.
> - **Disclosed narrowing:** the cap leg's coverage of the cleanup call moved to the clock witness, and its sabotage bites. Journey 1's digest moves `288dffad…` → `fb3aea82…`; the ruling-194 re-binding is owed.
> - **Revert:** `git revert` of the landed commits, newest first.
> - **Digest:** (the hand's).

## Not done, and why

- **Excluded by the brief:** 4915 A3 (the overflow id stays in the log), A6, B2 option 2, item 13, the renumber and the re-binding.
- **Item 3:** registered before `start_db`, not after (reason above).
- **Item 2's assertion:** it did not exist before this round; I added it to the contradicted-row witness.
- **Slips:** none new this round. Every test command still uses `cd W && …`, guarded by `&&`.

## Revert

`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/fd1c-python-r2 revert --no-edit 138247d9d4e612a50c222105170344838bb5474e..410cb41a0ea2aaf1a13679e42723b6dd20a88388`

**Branch sha:** `410cb41a0ea2aaf1a13679e42723b6dd20a88388`, local only, not pushed.
