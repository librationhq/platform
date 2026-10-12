*Saved verbatim by the orchestrating hand from worker 4908's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:40 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed.*

# MAKER 4908: FD1c cure round 2 report

**Where I worked.** All work is in W `/Users/deepankerseth/Work/.libration-platform-worktrees/fd1c-python-r2` on branch `claude/fd1c-python-4908`. I built on the FD1c tip `3cc18d0e4c5aec67a3a9468c0d0cc8b5f32b3bcd`. HEAD is now **`138247d9d4e612a50c222105170344838bb5474e`**.

**Not pushed.** The brief said local only. Nothing was fetched, `session.py` was never run, and neither was the full oracle. I never touched the sibling worktree `fd1c-python-4855`.

**Tree and container.** At the end, `git status --porcelain --ignored` printed nothing. `docker ps -a | grep -c 4908` reads `0` at 06:38 IST (by `date`).

**Oracle caveat.** Python here is 3.14 and CI runs 3.12, so these are not the same oracle.

## Commits (numstat)

| sha | subject (short) | numstat |
|---|---|---|
| `302a17f62` | B2: nothing is deleted at the issued window | app.py 7/5, web_attempts.py 15/11, test_fd1c_native_gate.py 72/4 |
| `4fb867cbf` | A2: a contradicted queue row no longer refuses the arriving report | damper.py 14/4, test_fd1c_native_gate.py 44/0 |
| `e275f847e` | A4: a closed issuance is logged | member_front_door.py 9/1, test_fd1c_native_gate.py 8/1 |
| `c18c5d06e` | the count pins | test_access_matrix.py 13/2, test_tenant_coherence.py 19/4 |
| `85fdd4cb8` | B3: native help moves to `/report/emergency-help` | ARCHITECTURE_MAP.md 5/5, member_front_door.py 5/3, test_fd1c_native_gate.py 8/1, test_journey_1_member_reports.py 1/1 |
| `7c285acd2` | A8: the origin and binding cannot outlive the class | test_fd1c_native_gate.py 15/3 |
| `138247d9d` | prose: the docstring's not-witnessed list | test_fd1c_native_gate.py 4/1 |

## Files at HEAD (sha256 first 16 hex, line count)

| sha256 | lines | file |
|---|---|---|
| `ae7b4f715af3d6ef` | 1681 | ARCHITECTURE_MAP.md |
| `967c56d8aed1ab5b` | 1802 | packages/spine/api/app.py |
| `f92501deb2766888` | 454 | packages/spine/api/member_front_door.py |
| `4fa886e17b8f5ec5` | 1432 | packages/spine/intake/damper.py |
| `601c090962ee3166` | 806 | packages/spine/intake/web_attempts.py |
| `d4ddaa4490b37266` | 502 | packages/spine/tests/test_access_matrix.py |
| `df8cbf3287288b92` | 776 | packages/spine/tests/test_fd1c_native_gate.py |
| `fb3aea824dd8ecfc` | 838 | packages/spine/tests/test_journey_1_member_reports.py |
| `dd466e466e2629a9` | 559 | packages/spine/tests/test_tenant_coherence.py |

## The cures, each witness red then green (verbatim)

### B2 (`302a17f62`): a slow composer keeps the report

**The cure.**
- The window DELETE in `Authority.cleanup` is removed (door option 1). The window now lives only in the count (`web_attempts.py:505-515`).
- ISSUED attempts leave only through the existing clock DELETE.
- A `ponytail:` line names the ceiling (`web_attempts.py:441-445`): rows live to their issued clock, so the worst case is a 1000-per-hour crawler for the clock's 30 days, about 720,000 rows. A shorter issued clock in the approved policy is the upgrade.

**Option 2 not built.** I did not build re-issue or re-render of posted words, as the hand directed.

**The witnesses.**
- `test_a_slow_composer_keeps_the_report_when_someone_else_issues` (`test_fd1c_native_gate.py:578`): issue B; at +3601 s another client's `GET /report` returns 303; B's POST must answer 303 to its receipt, with reports delta 1.
- **The cap witness's last leg changed** (`:554`). It asserted the deleted state `(2, committed)`, which is exactly the behaviour the cure removes. It now asserts `(cap + 2, committed)`, so it is a second witness of this cure.
- That change cost the cleanup call its only biting leg. So a new witness, `test_an_abandoned_attempt_leaves_with_its_issued_clock` (`:607`), holds it: an in-window ISSUED row on an expired clock (inserted as the test's superuser) is gone after the next issuance. This one is green both before and after the cure; it bites only under sabotage.

**Results.**
- Red before: `Ran 3 tests in 33.636s` / `FAILED (failures=2)`, with `AssertionError: Tuples differ: (403, None) != (303, '/report/attempts/e982684d-…/receipt')` and `AssertionError: Tuples differ: (2, 0) != (1002, 0)`.
- Green after: `Ran 3 tests in 54.007s` / `OK`.
- Sabotage, window DELETE restored: `Ran 1 test in 17.056s` / `FAILED (failures=1)`, the 403 tuple.
- Sabotage, cleanup call removed from `issue()`: `Ran 1 test in 16.900s` / `FAILED (failures=1)`, `AssertionError: 1 != 0 : an attempt outlived its expired issued clock`.
- Both sabotages restored; `cmp` 0.

### A2 (`4fb867cbf`): a poisoned row must not take down the arriving report

**How the drain is reached.** `submit_report` calls `_drain_locked` opportunistically (`damper.py:807-811`). The worker path is `drain_overflow` (`:927-929`, called from `worker.py:171`).

**The cure.**
- `_drain_locked` gains `opportunistic=False`, and `submit_report` passes `True`.
- The re-raise is now `if lineage_phase and not opportunistic: raise` (`:1002`). Inside a submission, a non-WORLD lineage failure falls through to the existing quarantine: the payload is kept in `staging_quarantine` and the queue row is deleted.
- One `logging.getLogger(__name__).error` line (`:1017-1022`) carries tenant, channel, overflow id and exception class only.
- A WORLD failure still raises on both paths. The worker still raises loudly.

**Seam choice.** Quarantine-and-continue, not leave-queued, because the claim lock is released when the savepoint rolls back. A `continue` that left the row queued would re-claim the same row, and the queue behind it would never drain.

**The witness.** `test_a_contradicted_queue_row_does_not_refuse_the_arriving_report` (`:734`):
- land one report; drain the queue; queue one web report;
- as superuser, set its attempt's `current_report_id` to the landed report;
- the worker drain must raise `FD1C_LINEAGE_CONFLICT`;
- a native submit (cap patched to 1000) must answer 303 with reports delta 1;
- one quarantine row must exist for the overflow;
- the log must carry no words or contact.

**Results.**
- Red before: `Ran 1 test in 17.875s` / `FAILED (failures=1)`, `AssertionError: Tuples differ: (503, None) != (303, '/report/attempts/0bad3f37-…/receipt')`.
- Green after: `Ran 1 test in 16.388s` / `OK`.
- Sabotage, raise restored for submissions: `Ran 1 test in 16.545s` / `FAILED (failures=1)`, the 503 tuple.
- Sabotage, the worker quarantines too: `Ran 1 test in 16.289s` / `FAILED (failures=1)`, `AssertionError: RuntimeError not raised`.
- Both restored; `cmp` 0.
- `test_damper`: `Ran 57 tests in 19.672s` / `OK`. No prior test covered the loud worker path; this witness now does.

### A4 (`e275f847e`): a closed cap is visible to the operator

**The cure.** `report_entry` now sets `ctx = None` first. Its catch-all logs `"native issuance refused: tenant=%s refusal=%s"` with the campus id and the exception class (`member_front_door.py:345-354`), using the `logging.getLogger(__name__)` pattern from `app.py`.

**The witness.** The cap test's closed GET asserts the exact `logged.output` (`test_fd1c_native_gate.py:524-535`), so no other field can slip in.

**Results.**
- Red before (log absent, which is also the sabotage): `Ran 1 test in 31.652s` / `FAILED (failures=1)`, `AssertionError: no logs of level WARNING or higher triggered on packages.spine.api.member_front_door`.
- Green after: `Ran 1 test in 49.181s` / `OK`.

### Count pins (`c18c5d06e`): each number read from a run

**`test_tenant_coherence`.**
- Governed edges move 53 → 58 (`:285`) and internal RI triggers 456 → 480 (`:396`), each with a movement record prepended in maker 4718's style.
- 0129's six FKs are at `0129:32` and `:60-64`. Five are composite governed edges: →reports twice (`initial_report_id`, `current_report_id`) and →retention_clocks three times (`issued_clock_id`, `metadata_clock_id`, `source_clock_id`).
- The sixth, tenant_id→tenants, is the registry's own edge and is not governed. Six FKs × 4 = +24 triggers.
- Before: `Ran 6 tests in 15.755s` / `FAILED (failures=2)` (`480 != 456`, `58 != 53`). After: `Ran 6 tests in 15.916s` / `OK`.

**`test_access_matrix`.**
- The surface total moves 85 → 86 (`:254`), with a record: tenant-scoped, RLS ENABLED and FORCED; spine_app's S/I/U is 0129's own GRANT; the cleanup role's cells are not pinned.
- Before (file at HEAD): `Ran 6 tests in 16.462s` / `FAILED (failures=3)`, `86 != 85`.
- After: `Ran 6 tests in 16.570s` / `FAILED (failures=3)`.

**The access matrix ends with 3 failures, not the 2 the brief expected.** The totals test's next pin is the **role count**, `5` at `:380`. Its message says it "does not move without a decision record", and it now reads `6 != 5 : the role count moved to 6`. That number is the same founder decision as the cleanup principal (batch item 13), so I left it alone. The three failures are:
1. `test_NO_application_role_may_WRITE_anywhere`
2. `test_every_GRANTED_cell_is_PINNED_with_a_reason`
3. `test_the_TOTALS_are_pinned_so_an_UNGRANTED_surface_still_MOVES_one`, now failing on the role count; its surface pin passes.

### B3 (`85fdd4cb8`): native help no longer shadows the SPA

**The cure.**
- The route moves to `/report/emergency-help` (`member_front_door.py:320-322`).
- The header link moves (`:243`), and so does the form's `?return=` link (`:289`).
- Journey 1's `SESSIONLESS` entry becomes `"GET /report/emergency-help"` (`test_journey_1_member_reports.py:219`).
- `test_health_seam.py` is untouched.

**The witness.** The page-list test (`test_fd1c_native_gate.py:433-475`) GETs the new path, asserts every page's header link, and asserts the form's `?return=` link.

**Results.**
- Red, `test_health_seam`: `Ran 31 tests in 17.549s` / `FAILED (failures=1)`, `test_a_console_DEEP_LINK_serves_the_shell_and_not_a_404 … (path='/emergency-help')`, `AssertionError: 'spa-shell-fixture' not found in "<!doctype html>…<title>Emergency help`.
- Red, the page-list witness: `Ran 1 test in 16.565s` / `FAILED (failures=7)`: `404 != 200` at page='help', and the link is missing on the other six.
- Green: `test_health_seam` `Ran 31 tests in 17.228s` / `OK`; `test_fd1c_native_gate` `Ran 15 tests in 51.215s` / `OK`; journey 1 `Ran 1 test in 20.397s` / `OK`.

**Journey 1's digest moved again**: `288dffad88fc25e2…` → `fb3aea824dd8ecfc…`. The ruling-194 re-binding is yours.

**The map.** `ARCHITECTURE_MAP.md` is regenerated: five `member_front_door.py` line numbers (1677-1681).

### A8 (`7c285acd2`): environment cannot leak between modules

**The cure.**
- `cls.addClassCleanup(cls._restore)` is now the first line of `setUpClass`, ahead of the origin assignment and `start_db()` (`test_fd1c_native_gate.py:110-118`).
- `_restore` (`:141-148`) calls `_forget()` if the imports happened, pops the origin, and ends in one `assert` that the origin and the binding are gone.
- `tearDownClass` keeps only `conn.close()` and `stop_db()`.

**The witness is a scratch driver, not committed**: `scratchpad/4908/a8_driver.py`. Driving the class's own failing `setUpClass` from inside its module would restart the container that module runs on. The driver patches `_serve` to raise after the binding, runs one test, then asks the process.

**Results.**
- Red: `Ran 0 tests in 16.274s` / `FAILED (errors=1)`, `origin leaked: True | binding leaked: True`.
- Green: `Ran 0 tests in 16.896s` / `FAILED (errors=1)` (the injected fault), `origin leaked: False | binding leaked: False`.
- Sabotage, the pop removed: `Ran 1 test in 16.950s` / `FAILED (errors=1)`, `AssertionError: FD1c's origin or binding outlived its class`. Restored; `cmp` 0.

## Final module table (on W at `138247d9d`, sequential, worker 4908)

| module | rc | result |
|---|---|---|
| test_fd1c_native_gate | 0 | `Ran 15 tests in 53.765s` / `OK` |
| test_journey_1_member_reports | 0 | `Ran 1 test in 21.445s` / `OK` |
| test_tenant_coherence | 0 | `Ran 6 tests in 16.075s` / `OK` |
| test_access_matrix | 1 | `Ran 6 tests in 16.602s` / `FAILED (failures=3)`: the two role tests plus the totals role-count pin (`6 != 5`) |
| test_rls_probe | 0 | `Ran 5 tests in 17.462s` / `OK` |
| test_damper | 0 | `Ran 57 tests in 21.647s` / `OK` |
| test_api | 0 | `Ran 23 tests in 36.482s` / `OK` |
| test_migrations | 0 | `Ran 10 tests in 0.431s` / `OK` |
| test_archmap | 0 | `Ran 13 tests in 5.471s` / `OK` |
| `tools/archmap.py --check` | 0 | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| test_suite_integrity | 0 | `Ran 6 tests in 37.576s` / `OK` |
| test_tenancy_guard (my tests add SQL) | 0 | `Ran 11 tests in 17.143s` / `OK` |
| test_stranger | 1 | `Ran 34 tests in 1.495s` / `FAILED (errors=44)`, all 44 `Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py` |
| test_health_seam | 0 | `Ran 31 tests in 17.384s` / `OK` |

**On `test_stranger`.** It is the same standing refusal class. It is **not** unchanged by me: the B3 rename, which you directed, moved journey 1's digest again. The re-binding is yours.

## Draft `CHECKER_CHANGES.md` entry (yours to number and apply)

> ## N · 2026-10-11 — FD1c's count pins move with migration 0129; the native gate's cap leg and journey 1's help route follow the cures (rulings 64 and 89)
>
> - **What changed:**
>   - `packages/spine/tests/test_tenant_coherence.py`: governed foreign-key pin 53 → 58, and internal RI trigger pin 456 → 480, each with its movement record. 0129's `spine.member_web_attempts` adds five composite tenancy-carrying edges (→reports ×2, →retention_clocks ×3) and six FKs ×4 RI triggers.
>   - `packages/spine/tests/test_access_matrix.py`: surface total 85 → 86 for the same table (tenant-scoped, RLS ENABLED and FORCED). The cleanup role's cells, the role-count pin (5) and both role tests are untouched, pending the founder's ruling on the cleanup principal.
>   - `packages/spine/tests/test_fd1c_native_gate.py`: the cap witness's last leg now expects `(cap + 2, committed)` where it expected `(2, committed)`, because the B2 cure removes the window deletion it witnessed. New witnesses hold the cleanup call, the lineage split and the log line.
>   - `packages/spine/tests/test_journey_1_member_reports.py`: the `SESSIONLESS` entry `GET /emergency-help` becomes `GET /report/emergency-help` (B3).
> - **Why:** doors 4897 (B2, A2, A4, could-not-verify) and 4898 (B2, B3, A8). Each number was read from a module run.
> - **Commits (maker 4908, branch `claude/fd1c-python-4908`):** `302a17f62`, `c18c5d06e`, `85fdd4cb8`.
> - **The doors:** owed (one ordinary, one bypass).
> - **Disclosed narrowing:** none intended. The cap leg's flipped expectation is a spec change, and its former coverage of the cleanup call moves to `test_an_abandoned_attempt_leaves_with_its_issued_clock`, whose sabotage bites. Journey 1's digest moves `288dffad…` → `fb3aea82…`, so a ruling-194 re-binding is owed.
> - **Revert:** `git revert` of the landed commits, newest first.
> - **Digest:** (the hand's).

## Every sentence of prose I changed

**`web_attempts.py:171-172`**
- Was: "past it the attempt is abandoned and the next cleanup deletes it."
- Now: "How long an ISSUED attempt counts against the cap. Past it the attempt stops counting but stays sendable until its issued clock expires."

**`web_attempts.py:437-445`.** The "Abandoned: … Deleted, not CLOSED …" comment is replaced by:
- "Nothing is deleted for being older than the issued window: a slow composer's attempt looks exactly like an abandoned one (door 4897's B2). The window only stops an attempt counting against the cap (issue())."
- plus the `ponytail:` line quoted under B2.

**`web_attempts.py:491-494`.** "so abandoned attempts leave before the cap is counted" becomes "so attempts whose clock has expired leave before the cap is counted; a refused cleanup refuses issuance. Abandoned attempts inside their clock stay and are kept out of the count by the window filter below."

**`app.py:1689-1696`.** "the next issuance's cleanup deletes it (its form then answers 503; the person's words survive only in their browser)" becomes: "it is not deleted for that: it stays sendable until the attempt clock above expires, when the cleanup deletes it. … and a slow composer's report still lands. The storage ceiling is a crawler at the cap for the clock's 30 days (about 720,000 rows). The approved policy names the real window and clock."

**`damper.py:939-942`.** Appended: "the standing worker raises it loudly; inside a submission it is quarantined like poison, because R2-2 above outranks it."

**New comments** at:
- `member_front_door.py:320-321` (the SPA owns `/emergency-help`);
- `:346-348` (the log line);
- the test docstrings and comments named above.

**`test_fd1c_native_gate.py:25-30`.** "are not witnessed by this module" becomes "…, except three slices: legacy and queued drains with the web authority stopped or restarted, one contradicted queue lineage met inside a submission and by the worker, and the issued clock as the bound on abandoned attempts."

## Not done, and why

- **The role-count pin, the two role tests, grants, and the law's text:** left for the founder (item 13). See the 3-failure note above.
- **B2 option 2 (re-render posted words):** deferred by the hand. A restart still loses composers' words (door 4897's B2 note).
- **Renumbering 0129, PS rows, the `CHECKER_CHANGES` and `PROVISIONAL_SETTINGS` edits, and `stranger_sources.json`:** these are the hand's.
- **Prose I left alone:** `member_front_door.py:35-36` says "only a synthetic campus can be bound". The help route still serves on every deployment, now at `/report/emergency-help` (door 4898 B3's second half). The cure you set moves the route; it does not gate it. Same for `app.py`'s `_member_web_startup` docstring "the native routes on their honest 503 page" (the help route answers 200). Neither was made false by my cures.
- **`test_console_route_guard`:** not run (not on the list).
- **Follow-ups for your list (I did none of them):**
  - door A1: 1000 unauthenticated GETs per hour keep native issuance closed; a per-client or human-presence bound is an activation condition;
  - door A2: the synthetic flag is checked only at startup;
  - door A4: a same-generation DB-level relink exists but is unreachable over HTTP;
  - door A6: cleanup DELETE 2 is a sequential scan, and two clock rows per startup are never retired. The B2 cure removed DELETE 2 itself, but the storage ceiling above replaces that concern.

## Slips, disclosed

1. **Overlapping runs.** Twice I put two module runs in one tool block, so they could overlap on one container: coherence with access matrix, and health_seam with the page-list test. I re-ran each alone, and only the solo runs are reported above.
2. **`cd` in chains.** My test commands used `cd W && python3 -m unittest …`. The `&&` means nothing runs if the `cd` fails.
3. **Stale map at two commits.** `ARCHITECTURE_MAP.md` was stale at `e275f847e` and `c18c5d06e`: the log line shifted the route line numbers. `85fdd4cb8` regenerates it, and that commit's message says so.
4. **Harmless failed call.** One `sub.py` call failed with `$W` unset: `FileNotFoundError` on `/packages/…`, and no file was touched.

## Revert

`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/fd1c-python-r2 revert --no-edit 3cc18d0e4c5aec67a3a9468c0d0cc8b5f32b3bcd..138247d9d4e612a50c222105170344838bb5474e`

**Branch sha:** `138247d9d4e612a50c222105170344838bb5474e`, local only, not pushed.
