# MAKER 4581: the RLS probe gates on column privileges and names its ceilings (door 4563 A7, A8, A10)

Maker 4581 (Opus 5.5, xhigh). I spawned no agents and judged none of this work.
- **Worktree:** `/Users/deepankerseth/Work/.libration-platform-worktrees/rls-probe-4581`, on branch `claude/rls-probe-4581`. I cut it from `origin/main` and unset its upstream so that no bare push could reach `main`. I left it in place after the push; the brief did not ask me to remove it.
- **Container:** `spine-intake-test-pg-4581` (`SPINE_TEST_WORKER=4581`, port 10082). Every run ended with `stop_db()`. At the end, `docker ps -a --filter name=spine-intake-test-pg-4581` printed 0 lines.
- **Scratch:** `/private/tmp/claude-501/-Users-deepankerseth/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4581/`. It holds the driver `tx.py`, the unchanged module `base/test_rls_probe.py`, and every capture quoted below.
- **Time:** 2026-09-25T21:25:20Z to about 21:40Z, from `date -u`.
- **Read first:** THE_HANDOFF §2, §3, §5 and §8 (including the §8.8 index); TESTING_DOCTRINE §1–§3; door 4563's report, all of it, including "Re-check of a40ed397" and its Advisory.

## The tip

- **`origin/main`:** `12c32372f789ede7bfac8d35fc22a2e88f0478b7`. I read it at the fetch, again before the checker, and again at the end with `ls-remote`. It did not move.
- **The module on main:** `packages/spine/tests/test_rls_probe.py`, 304 lines, sha256 `31ce0de9b07aa090`. That is the same sha the door recorded at a40ed397.
- **The pins the ponytail cites:** db-apply's pins at main are unchanged. `apply_harness.py:353` is `anchor = psql(`, `:382` is `return 1`, `:416` is `quals = psql(`, and `:450` is `return 1`. I read them and did not run them.

## Files changed

| path | +/− | lines after | sha256 (16) |
|---|---|---|---|
| `packages/spine/tests/test_rls_probe.py` | +49 −16 | 337 | `1a93ecc324ec515a` |

That is one file, with no migration, no product file and no sealed path. `ARCHITECTURE_MAP.md` is unchanged: the module's name did not change, and `archmap --check` is byte-equal.

## The diff, line by line

**Docstring, failure mode 2 (+3 lines)**
- Added: the anchor is also asked directly (B's tenant under B, NULL under none), because an anchor that falls back to a tenant the probe never seeds reads no row of A's (T15).

**Docstring, failure mode 3 (A7, A8)**
- The parenthetical now reads "`WITH CHECK (true)` on the ALL policy or on a second policy scoped to INSERT or to UPDATE". That is the brief's wording. It no longer claims every opening of a second policy, so T13 and T13b are not claimed.
- "Where UPDATE is granted" becomes "where UPDATE on `tenant_id` is granted (to the table or to that column alone)".
- The reach becomes "B's UPDATE (of any column spine_app may update) or DELETE (where granted)".

**Docstring, failure mode 4 (A10, and A8's no-UPDATE case)**
- Added: a table that admits no UPDATE at all is also named as not probed and is red. That covers no UPDATE by grant (spine_app may update none of its columns) and no UPDATE by policy (B's UPDATE reaches not even its own row).
- It says such a table is safe, so the red is a false red, named so the gap is written into the module rather than skipped.

**Docstring, ponytail (A7)**
- The ceiling sentence now also names "a policy expression that opens only for rows or tenants the probe never creates (another tenant's existing rows, a fixed fallback tenant)". Both ceilings are held by db-apply §3b's pins, with the same line ranges.
- The upgrade path is named. For existing rows, it is to ask the INSERT and the relabel again with A's row present, once the unique-key collisions that ordering brings are handled (maker 4567 measured them).
- A fixed fallback tenant in a policy expression is left to the pins alone. The probe cannot guess the tenant.

**Code, the gates (`probe`, new lines 138–157)**
- DELETE keeps its table-level `has_table_privilege` check, now in a query of its own.
- UPDATE is asked per column, in one catalog query:
  - The query is `SELECT attname FROM pg_attribute WHERE attrelid = %s::regclass AND attnum > 0 AND NOT attisdropped AND has_column_privilege(%s, attrelid, attnum, 'UPDATE') ORDER BY attname <> 'tenant_id', attnum LIMIT 1`.
  - If it returns no row, the probe raises `NotProbed("spine_app may UPDATE none of its columns")`.
  - `relabel` is true when the column returned is `tenant_id`.
- The reach statement is:
  - `UPDATE {table} SET tenant_id = %s` with `(A,)`, as before, when tenant_id may be updated;
  - otherwise `UPDATE {table} SET "<first updatable column>" = DEFAULT`.
- Both are constants and neither reads a column. The module's own comment at the relabel says why this matters: reading a column adds the SELECT policy's USING, and that masks an opened UPDATE USING.

**Code, the relabel gate (line 180)**
- `if update:` becomes `if relabel:`.

**Code, the anchor check (lines 228–231, in the loop over B and no tenant, running as spine_app)**
- The loop now runs `SELECT spine.current_tenant()::text`. If the answer is not `(tenant or None)`, it appends `"{label}: spine.current_tenant() answers {anchor}"`.

**Code, the reach tuple (line 236)**
- `("UPDATE", f"UPDATE {table} SET tenant_id = %s", (A,), update)` becomes `("UPDATE", *reach, True)`.
- `True` is correct here: a table with no updatable column has already raised.

## Red first, then green: the pastes

**Method.**
- Driver: `tx.py`. It builds one fresh database. For each scenario it opens `conn.transaction(force_rollback=True)`, plants the sabotage as `postgres`, and runs the module's four test methods on that connection, the same way as door 4563's `tx.py`.
- Base run: the unchanged bytes (`git show 12c32372:…` → `base/test_rls_probe.py`).
- New run: the worktree file.
- The plant is always on `spine.reports`. X is the fictional tenant `00000000-0000-4000-8000-0000000000c3`.
- The driver also prints the three literal privilege functions for `spine.reports` beside each verdict.
- Commands:
  - `SPINE_TEST_WORKER=4581 python3 <scratch>/tx.py <scratch>/base/test_rls_probe.py base > red-first-base.txt 2>&1`, which returned `exit 0` (started 21:32:10Z).
  - The same with the worktree file and label `new` > `after-new.txt`, which returned `exit 0` (started 21:34:11Z).

**The scenarios.**
- **T0:** no plant.
- **T1 (= P8):** `CREATE POLICY door_upd ON spine.reports FOR UPDATE USING (tenant_id = spine.current_tenant()) WITH CHECK (true)`.
- **T14 (the door's):** `REVOKE UPDATE ON spine.reports FROM spine_app`, then `GRANT UPDATE (tenant_id) ON spine.reports TO spine_app`, then P8.
- **T14b:** the same column-only grant, plus `CREATE POLICY door_reach … FOR UPDATE USING (true) WITH CHECK (tenant_id = spine.current_tenant())`.
- **T14c:** UPDATE revoked, then granted on every column except `tenant_id`, plus `door_reach`.
- **T14d:** UPDATE revoked on every column. This state is safe.
- **T15 (the door's):** `spine.current_tenant()` replaced by `coalesce(nullif(current_setting('app.tenant_id', true), '')::uuid, X)`.
- **A10:** `tenant_isolation` dropped and replaced by a FOR SELECT and a FOR INSERT policy, with no UPDATE policy. This state is safe.

**T14: red first, then green.**
- Base, the defect:
  ```
  === [base] T14 UPDATE granted on the tenant_id column only, plus P8
      spine.reports: table UPDATE False, tenant_id column UPDATE True, any column UPDATE True
      test_EVERY_POLICY_hides_tenant_As_row_from_B_and_REFUSES_Bs_write (...) ... ok
      Ran 4 tests in 1.746s
      OK
  ```
- New, the relabel refused by the probe:
  ```
  === [new] T14 UPDATE granted on the tenant_id column only, plus P8
      spine.reports: table UPDATE False, tenant_id column UPDATE True, any column UPDATE True
      test_EVERY_POLICY_hides_tenant_As_row_from_B_and_REFUSES_Bs_write (...) ... FAIL
      + {} : row-level security does not isolate tenants for spine_app: {'spine.reports': ['tenant B RELABELLED a row to tenant A (1)']}
      Ran 4 tests in 1.613s
      FAILED (failures=1)
  ```

**T15: red first, then green.**
- Base, the defect:
  ```
  === [base] T15 anchor falls back to a fixed tenant X when none is set
      test_EVERY_POLICY_hides_tenant_As_row_from_B_and_REFUSES_Bs_write (...) ... ok
      Ran 4 tests in 1.878s
      OK
  ```
- New, the anchor named:
  ```
  === [new] T15 anchor falls back to a fixed tenant X when none is set
      test_EVERY_POLICY_hides_tenant_As_row_from_B_and_REFUSES_Bs_write (...) ... FAIL
      ... row-level security does not isolate tenants for spine_app: {'intake_meta.content_keys': ['no tenant context: spine.current_tenant() answers 00000000-0000-4000-8000-0000000000c3'], 'intake_meta.report_meta': ['no tenant context: spine.current_tenant() answers 00000000-0000-4000-8000-0000000000c3'], 'spine.ai_prose': [...
      Ran 4 tests in 2.470s
      FAILED (failures=3)
  ```
- My driver cuts each line at 900 characters, so this capture does not establish how many tables the new run names.
- `failures=3` is right for this plant. Both BITES controls also call `probe`, and each gains the anchor defect. The relabel control's diff reads `['tenant B RELABELLED a row to tenant A (1)', 'no tenant context: spine.current_tenan[45 chars]0c3'] != ['ten[34 chars] (1)']`.

**The other scenarios**, verdicts copied from the two captures:

| scenario | base (12c32372) | new (cfde9033) | what the new bytes name |
|---|---|---|---|
| T0 | OK | OK | nothing |
| T1 (= P8) | FAILED (failures=1) | FAILED (failures=1) | `['tenant B RELABELLED a row to tenant A (1)']` |
| T14b | **OK** | FAILED (failures=1) | `["tenant B's UPDATE REACHED rows not its own (new row violates row-level security policy for table \"reports\")"]` |
| T14c | **OK** | FAILED (failures=1) | the same REACHED line, reached through `SET <first column> = DEFAULT` with no relabel asked |
| T14d (safe) | OK | FAILED (failures=1) | `{'spine.reports': 'spine_app may UPDATE none of its columns'}`: a named false red, which the brief asked for |
| A10 (safe) | FAILED (failures=1) | FAILED (failures=1) | unchanged: `"tenant B's UPDATE reached not even its own row, so its refusal would be empty"`, now named in failure mode 4 as a false red |

**The driver's own measurement.** The driver also ran `has_column_privilege('spine_app', 'spine.reports', 'no_such_column', 'UPDATE')` and printed: `raises: UndefinedColumn column "no_such_column" of relation "reports" does not exist`.

## The runs

Each run used `SPINE_TEST_WORKER=4581 PYTHONPATH=<worktree>` and no `cd`. The module resolved from the worktree: `m.__file__` = `…/rls-probe-4581/packages/spine/tests/test_rls_probe.py`.

- **The module alone** (21:35:16Z): `python3 -m unittest -v packages.spine.tests.test_rls_probe`
  - `Ran 4 tests in 21.509s` / `OK` / `real 21.71`, exit 0.
- **One process** (21:35:43Z): `python3 -m unittest packages.spine.tests.test_tenancy_guard packages.spine.tests.test_migrations packages.spine.tests.test_rls_probe`
  - `Ran 25 tests in 42.999s` / `OK` / `real 43.23`, exit 0.
- **The walls' SQL rule:** `python3 -m unittest packages.spine.tests.test_suite_integrity`
  - `Ran 6 tests in 29.823s` / `OK` / `real 30.02`, exit 0.
- **The architecture map:** `python3 <worktree>/tools/archmap.py --check`
  - `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **The landing checker:** `python3 <worktree>/evals/check_landing.py --base origin/main --head HEAD`
  - Exit 0. This was its own command, not a pipe, and the push was gated on it.
  - `check_landing: base origin/main  head HEAD  1 commit(s)  1 path(s)`
  - `• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`
  - `• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse``
  - `• person-data: ✓ clean over 49 added line(s) in 1 file(s) (...)`
  - `check_landing: ✓ all five checks clean`
- **The push:** `git -C <worktree> push origin refs/heads/claude/rls-probe-4581:refs/heads/claude/rls-probe-4581`
  - `* [new branch]        claude/rls-probe-4581 -> claude/rls-probe-4581`, exit 0.
- **The remote ref:** `ls-remote` gives `cfde9033ba5ccb8e63b3501416a7e4c6641f64ab	refs/heads/claude/rls-probe-4581`.
- **The tree:** `git status --porcelain --untracked-files=all` printed 0 lines, before and after the push.
- **The trailers**, from `git interpret-trailers --parse`, contiguous:
  ```
  Landing-Basis: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 12c32372
  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  Claude-Session: https://claude.ai/code/session_01MFUVHVfGpZ7YgBvUT5U49C
  ```
- **The subject** is the brief's, verbatim.

## The ledger

No ledger row changes, and no state or witness moves. `test_EVERY_POLICY_hides_tenant_As_row_from_B_and_REFUSES_Bs_write` keeps its class and name. It is green at the new tip (above). Door 4563's A9 precisions to the ledger rows are not part of this unit, and I did not make them.

## What the brief asked that I did not do literally, and why

1. **The two gates are one query, not the two named functions.**
   - The brief named `has_column_privilege(ROLE, table, 'tenant_id', 'UPDATE')` and `has_any_column_privilege(ROLE, table, 'UPDATE')`. I wrote `has_column_privilege(ROLE, attrelid, attnum, 'UPDATE')` over the table's live columns, with `tenant_id` sorted first.
   - `relabel` holds exactly when the first function would be true.
   - A row exists exactly when the second would be true, for any table with at least one column.
   - **Why.**
     - The name form raises `UndefinedColumn` on a missing column (measured, above). On an RLS table without `tenant_id`, that would abort the whole loop with an ERROR instead of naming the table.
     - The query also returns the column the reach must SET.
   - **Evidence that they agree.** In every scenario the driver printed the two literal functions, and the new module's behaviour matched them:
     - T14 and T14b (`tenant_id` True, any True): the relabel or the reach ran.
     - T14c (False, True): the reach ran and the relabel did not.
     - T14d (False, False): named as not probed.
   - **Not driven:** the "cannot raise on a table without `tenant_id`" property holds by construction. I did not drive a table without `tenant_id`.
2. **The reach statement changed. The brief did not ask for this.**
   - Once the reach is gated on any column, a table where spine_app may update some columns but not `tenant_id` would run `SET tenant_id = A` and hit a permission error.
   - The reach counts every error as REACHED (`except psycopg.Error as e: reached = e`). The result would be a false leak, and the leak would be mislabelled.
   - I found this by reading the code; I did not drive the permission-error case itself.
   - With the change, T14c's red is on row security (quoted above).
3. **The anchor check is not two lines.**
   - It is one query, one comparison, and the defect append that every check here carries: four physical lines.
   - It runs once per table, inside the probe as spine_app, not once per test. So under T15 every probed table is named, and the two BITES controls also redden.
   - Only its no-tenant half is red first under T15. The B half ("with B set it is B") passes under T15, and I drove no sabotage that reddens that half alone. It is the same loop line, and failure mode 2's words already covered it.
   - If the orchestrator wants only the red-first half, removing the B half is a one-line condition.
4. **A table with no UPDATE at all is now red (T14d). The brief asked for this, but it has a consequence.**
   - A future append-only table from which a hand revokes UPDATE will redden the module until the module is taught. Before this change, that table was skipped silently, which was safe.
   - This is the same kind of named false red as A10. I flag it so the choice stays the orchestrator's.
5. **The `Co-Authored-By` trailer uses the brief's spelling.** The harness's attribution note asked for `Claude Opus 5.5 (1M context)`, but I used the brief's `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Door 4563's A6 records that `check_landing` passes both spellings, and it passed here.
6. **Runs I did not make.**
   - I ran no E\* test, so signal condition S2 is not established for these plants.
   - I did not run db-apply; its pins were read, not run.
   - I have no CI run and no Python 3.12 run. Every timing here is local: macOS, Docker 29.8.0, `pgvector/pgvector:pg18`, Python 3.14.
   - I did not establish whether `test_tenancy_guard` or `test_migrations` build their own database in the one-process run.

## Revert

The branch is unlanded, so there is nothing to revert on main. If this commit lands and must be undone:

`git -C "/Users/deepankerseth/Work/Libration AI Platform" revert --no-edit cfde9033ba5ccb8e63b3501416a7e4c6641f64ab`

## The branch

`claude/rls-probe-4581` is at `cfde9033ba5ccb8e63b3501416a7e4c6641f64ab`. It is one commit, and its parent is `12c32372f789ede7bfac8d35fc22a2e88f0478b7`. It is pushed and not landed; I opened no pull request.

## Cost

- **Agents spawned:** 0.
- **Tool uses:** about 30.
- **Tokens:** about 136k of context. This is read from the harness's remaining-token counter: 14,957,912 at the first reading after the brief and 14,819,795 before this report. It is a context measure, not a billing measure.
- **Wall time:** 21:25:20Z to about 21:40Z.
- **Docker builds started by my commands:** at least 4:
  - the base driver run;
  - the new driver run;
  - the module alone;
  - the one-process run, which adds at least the probe's own build.

  `test_suite_integrity` ran for 30.02 s real and 28.43 s user. Whether it started a container is not established. Every build used only `spine-intake-test-pg-4581`, and I touched no other worker's container.
