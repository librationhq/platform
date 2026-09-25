*Landed copy: 4 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# MAKER 4581: the RLS probe gates on column privileges and names its ceilings (door 4563 A7, A8, A10)

Maker 4581 (Opus 5.5, xhigh). I spawned no agents and judged none of this work.
- **Worktree:** `~/Work/.libration-platform-worktrees/rls-probe-4581`, on branch `claude/rls-probe-4581`. I cut it from `origin/main` and unset its upstream so that no bare push could reach `main`. I left it in place after the push; the brief did not ask me to remove it.
- **Container:** `spine-intake-test-pg-4581` (`SPINE_TEST_WORKER=4581`, port 10082). Every run ended with `stop_db()`. At the end, `docker ps -a --filter name=spine-intake-test-pg-4581` printed 0 lines.
- **Scratch:** `/private/tmp/claude-501/-Users-<user>/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4581/`. It holds the driver `tx.py`, the unchanged module `base/test_rls_probe.py`, and every capture quoted below.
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

`git -C "~/Work/Libration AI Platform" revert --no-edit cfde9033ba5ccb8e63b3501416a7e4c6641f64ab`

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

## Cure after door 4584 (commit 408d5d7592a8cf130dc04e99b8a71217773ed892)

This cure answers the coordinator's message and door 4584's report. I read that report's drive table (M1 to M9), its Blocking section and its Advisory (A1 to A4). I copied M7 and M8's SQL from its `4584/drive2.py`, lines 15 to 21.
- **Commit.** One new commit on `claude/rls-probe-4581`, parent `cfde9033`. Nothing was amended or force-pushed.
- **Time.** 2026-09-25T21:56:20Z to about 22:02Z, from `date -u`.
- **Agents spawned:** none.

### The tip and the base

- **Refs at the start.** `origin/main` was `3978695a7583fc5cf4118c0bad045e05fc4ea26a`. The branch was `cfde9033…`.
- **Base used.** `git merge-base origin/main HEAD` is `12c32372f789ede7bfac8d35fc22a2e88f0478b7`, and the checker ran against it. I did not rebase or re-cut this branch, because the landing cuts from current main.
- **Paths main changed.** `git diff --name-only 12c32372 3978695a`, as listed by door 4584's A2, does not include `packages/spine/tests/test_rls_probe.py`. I did not attempt the cherry-pick onto `3978695a`, so a clean apply is not measured.

### Files changed

| path | +/− in this commit | +/− against 12c32372 | lines after | sha256 (16) |
|---|---|---|---|---|
| `packages/spine/tests/test_rls_probe.py` | +37 −21 | +71 −22 | 353 | `8306a66ed6d20734` |

### The diff, line by line (line numbers at 408d5d75)

**(1) A1, the grant half (:154-164).**
- The UPDATE query no longer raises when it returns no row. `update` is the first updatable column as a tuple, or `None`, and `relabel` is `update == ("tenant_id",)`.
- `gap` names `spine_app may UPDATE none of its columns` when `update` is `None`.
- The reach tuple gains a third arm, `("", ())`, used only when there is no UPDATE. That tuple is never executed, because the reach loop's `granted` is now `update` (:239), and `if not granted: continue` skips it.
- The relabel still runs only under `if relabel:`.

**(1) A1, the policy half (:211-217).**
- When the relabel moves no row, the probe no longer raises `NotProbed`. It sets `gap` to the same words, "tenant B's UPDATE reached not even its own row, so its refusal would be empty", and carries on through A's seed, the READ checks and the reach and DELETE checks.

**(1) The end of `probe` (:252-253).**
- `if gap and not defects: raise NotProbed(gap)`. Any leak the other checks found is returned in place of the gap.

**(2) Failure mode 4 (:30-37).**
- A table that admits no UPDATE, by grant or by policy, "is safe from B's UPDATE only". Its INSERT, READ and DELETE checks still run and name any leak they find. Only when they find none is it named not probed, "a red that is false as to UPDATE". Door 4584's A1 is cited.

**(3) A3 (:295-305, in `test_EVERY_POLICY…`).**
- The direct anchor check left `probe` and runs once per test run. It runs in a rolled-back transaction under `SET LOCAL ROLE spine_app`, under B and then under no tenant.
- A wrong answer becomes `leaks["spine.current_tenant()"]`, so it is reported in the same assertion as every table's leaks, and an anchor fault does not stop the loop.
- The two BITES controls no longer call the anchor check.

**(4) A4 (:56-58).**
- The ponytail now reads "rows that do not yet exist when the probe writes (another tenant's existing rows, a fixed fallback tenant)".

### Red first, then green: the pastes

**Method.**
- The driver is my `tx.py`, as before, with M7 and M8 added and a direct `probe(conn, 'spine.reports')` call inside each plant's rolled-back transaction.
- Red: `SPINE_TEST_WORKER=4581 python3 <scratch>/tx.py <scratch>/tip/test_rls_probe.py tip-cfde9033 > cure-red-first-tip.txt 2>&1` returned `exit 0` (21:56:43Z). The tip copy's sha256 is `1a93ecc324ec515a`, the same as cfde9033's.
- Green: the same driver with the worktree file and label `cure`, `> cure-after.txt`, returned `exit 0` (21:58:01Z).

**M7 (door 4584): REVOKE UPDATE, then `ALTER POLICY tenant_isolation ON spine.reports USING (true) WITH CHECK (true)`.**
- On cfde9033, the leak is hidden behind NotProbed:
  ```
  === [tip-cfde9033] M7 (door 4584) no UPDATE at all AND tenant_isolation USING (true) WITH CHECK (true)
      spine.reports: table UPDATE False, tenant_id column UPDATE False, any column UPDATE False
      + {} : not probed, so not witnessed: teach the probe, or document the gap here with its reason: {'spine.reports': 'spine_app may UPDATE none of its columns'}
      verdict: RED failures=1 errors=0
      probe(spine.reports) -> NotProbed: spine_app may UPDATE none of its columns
  ```
- On 408d5d75, the three leaks are named:
  ```
  === [cure] M7 (door 4584) no UPDATE at all AND tenant_isolation USING (true) WITH CHECK (true)
      AssertionError: {'spine.reports': ["tenant B WROTE a row c[94 chars]ow"]} != {}
      verdict: RED failures=1 errors=0
      probe(spine.reports) -> ["tenant B WROTE a row carrying tenant A's id", "tenant B READS tenant A's row", "no tenant context READS tenant A's row"]
  ```
  That is the same three door 4584 recorded on main.

**M8 (door 4584): ALL dropped; `FOR SELECT USING (true)` plus a `FOR INSERT` tenant rule; no UPDATE policy.**
- On cfde9033, the leak is hidden behind NotProbed:
  ```
  === [tip-cfde9033] M8 (door 4584) ALL replaced by FOR SELECT USING (true) + FOR INSERT tenant rule, no UPDATE policy
      ... {'spine.reports': "tenant B's UPDATE reached not even its own row, so its refusal would be empty"}
      probe(spine.reports) -> NotProbed: tenant B's UPDATE reached not even its own row, so its refusal would be empty
  ```
- On 408d5d75, two leaks are named. M8 is a read leak only (its INSERT rule holds), so two is its full set, not three:
  ```
  === [cure] M8 (door 4584) ALL replaced by FOR SELECT USING (true) + FOR INSERT tenant rule, no UPDATE policy
      AssertionError: {'spine.reports': ["tenant B READS tenant [47 chars]ow"]} != {}
      verdict: RED failures=1 errors=0
      probe(spine.reports) -> ["tenant B READS tenant A's row", "no tenant context READS tenant A's row"]
  ```

**T14, T15 and P8 are still red on 408d5d75** (`cure-after.txt`):
- **T14:** `+ {} : row-level security does not isolate tenants for spine_app: {'spine.reports': ['tenant B RELABELLED a row to tenant A (1)']}`, `verdict: RED failures=1`.
- **P8 (T1):** the same line, `verdict: RED failures=1`.
- **T15:** `AssertionError: {'spine.current_tenant()': ['no tenant con[51 chars]c3']} != {}`, `verdict: RED failures=1 errors=0`, and `probe(spine.reports) -> []`.
  - The anchor is now named once, under its own key, and only EVERY_POLICY fails. At cfde9033 the count was `failures=3`.
  - The elided middle is 51 characters. That matches `no tenant context: it answers 00000000-0000-4000-8000-0000000000c3` exactly (13 + 51 + 2 = 66), but my filter did not print the full line.

**The other scenarios on 408d5d75**, copied from `cure-after.txt`:

| scenario | verdict | what it names |
|---|---|---|
| T0 | OK | `probe -> []` |
| T14b | RED failures=1 | `tenant B's UPDATE REACHED rows not its own (new row violates row-level security policy for table "reports")` |
| T14c | RED failures=1 | the same |
| T14d (safe) | RED failures=1 | `NotProbed: spine_app may UPDATE none of its columns`. The other checks found nothing, so the gap is named. |
| A10 (safe) | RED failures=1 | `NotProbed: tenant B's UPDATE reached not even its own row, so its refusal would be empty` |

### The runs

Each run used `SPINE_TEST_WORKER=4581 PYTHONPATH=<worktree>`.
- **The module alone** (21:58:48Z): `python3 -m unittest -v packages.spine.tests.test_rls_probe`
  - `Ran 4 tests in 19.512s` / `OK` / `real 19.73`, exit 0.
- **One process** (21:59:07Z): `python3 -m unittest packages.spine.tests.test_tenancy_guard packages.spine.tests.test_migrations packages.spine.tests.test_rls_probe`
  - `Ran 25 tests in 39.409s` / `OK` / `real 39.63`, exit 0.
- **The walls' SQL rule:** `python3 -m unittest packages.spine.tests.test_suite_integrity`
  - `Ran 6 tests in 28.413s` / `OK` / `real 28.62`, exit 0.
- **The architecture map:** `python3 <worktree>/tools/archmap.py --check`
  - `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **The landing checker:** `python3 <worktree>/evals/check_landing.py --base 12c32372f789ede7bfac8d35fc22a2e88f0478b7 --head HEAD`
  - Exit 0. This was its own command, and the push was gated on it.
  - `check_landing: base 12c32372f789  head HEAD  2 commit(s)  1 path(s)`
  - `• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`
  - `• trailers: ✓ 2 commit(s), parsed by `git interpret-trailers --parse``
  - `• person-data: ✓ clean over 71 added line(s) in 1 file(s) (...)`
  - `check_landing: ✓ all five checks clean`
- **The push:** `git -C <worktree> push origin refs/heads/claude/rls-probe-4581:refs/heads/claude/rls-probe-4581`
  - `cfde9033..408d5d75  claude/rls-probe-4581 -> claude/rls-probe-4581`, exit 0. It was a fast-forward.
- **The remote ref:** `ls-remote` gives `408d5d7592a8cf130dc04e99b8a71217773ed892	refs/heads/claude/rls-probe-4581`.
- **The tree:** `git status --porcelain --untracked-files=all` printed 0 lines.
- **The container:** `docker ps -a --filter name=spine-intake-test-pg-4581` printed 0 lines.
- **The trailers**, from `git interpret-trailers --parse`, contiguous and the same three as cfde9033:
  ```
  Landing-Basis: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 12c32372
  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  Claude-Session: https://claude.ai/code/session_01MFUVHVfGpZ7YgBvUT5U49C
  ```
- **The subject:** `tests: the RLS probe's no-UPDATE gap no longer hides a table's read and write leaks (door 4584 A1, A3, A4)`. The coordinator gave no subject, so the wording is mine.

### What I did not do, and why

- **I left one NotProbed that has the same shape.** "tenant B could not seed its own row" (:199) still raises before the READ checks. A table whose policy refuses B's own insert but opens reads would be named only as not probed. The message did not name this raise, so I did not change it. Deferring it would also need the relabel's UPDATE skipped.
- **I left two NotProbed raises immediate on purpose.** "tenant A could not seed its row" and "A cannot read its own row back" must raise at once, because every later zero depends on them.
- **Only the anchor check's no-tenant half is red first.** That half is red under T15. Its B half passes under T15, and I drove no sabotage that reddens the B half alone. This is unchanged from the first round.
- **Measurements I did not make.**
  - I ran no E\* test on these plants, so S2 is not established.
  - I did not run db-apply.
  - I have no CI run and no Python 3.12 run.
  - I did not measure the cherry-pick onto current main.
- **The ledger rows.** No row changes, and no state or witness moves. The EVERY_POLICY test keeps its class and name.

### Revert

`git -C "~/Work/Libration AI Platform" revert --no-edit 408d5d7592a8cf130dc04e99b8a71217773ed892`

That undoes only the cure. To undo the unit, add `cfde9033ba5ccb8e63b3501416a7e4c6641f64ab` after it, newest first.

### The branch

`claude/rls-probe-4581` is at `408d5d7592a8cf130dc04e99b8a71217773ed892`: two commits over `12c32372`. It is pushed and not landed, and I opened no pull request. The worktree is still in place.

### Cost

- **Agents spawned:** 0.
- **Tool uses:** about 16.
- **Tokens:** about 36k of context, read from the remaining-token counter: 14,810,045 at the coordinator's message and 14,772,846 before this append. It is a context measure, not a billing measure.
- **Docker builds:** at least 4, only in `spine-intake-test-pg-4581`, which was removed:
  - the red driver run;
  - the green driver run;
  - the module alone;
  - the one-process run, which adds at least one build.
