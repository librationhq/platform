*Landed copy: 6 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# MAKER 4567: the cure of the RLS probe after door 4563 (report)

- **Worker and branch.** Worker id 4567, branch `claude/rls-probe-4567`.
- **Worktree.** `~/Work/.libration-platform-worktrees/rls-probe-4567`. It is clean at the tip and I left it in place.
- **Container.** `spine-intake-test-pg-4567` on port 10068. Every run removed it; `docker ps -a | grep -c 4567` gives `0`.
- **Scratch.** My scratch files are under `/private/tmp/claude-501/-Users-<user>/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4567/`: `run_plant.py`, `tx_sweep.py`, `policies.txt`, `commit-msg.txt` and the run captures.
- **Time.** I started at 2026-09-25T17:54:27Z and finished at about 18:12Z (both from `date -u`).
- **Agents.** I spawned none.

## The tip and the two commits

- **The tip I built on.** `8bc3e5fb062b614d3c93378d5e9cd0186e438258`, which is `claude/rls-probe-4558`. It has one commit on `origin/main` `96a6c05129f70a03cc4f224ec58ea096cd113305`. `git rev-parse origin/main origin/claude/rls-probe-4558` after fetch printed both shas.
- **The worktree.** I created it with `git -C "~/Work/Libration AI Platform" worktree add -b claude/rls-probe-4567 ~/Work/.libration-platform-worktrees/rls-probe-4567 8bc3e5fb062b614d3c93378d5e9cd0186e438258`. Result: `HEAD is now at 8bc3e5fb test: the live per-table witness of every row-level-security policy, run as spine_app, red-first on USING (true) (maker 4558)`.
- **The two commits** (`git log --oneline -3`):
  - `a40ed397 tests: the RLS probe relabels a row across tenants (door 4563 B1)`. This is mine; its parent is `8bc3e5fb`.
  - `8bc3e5fb test: the live per-table witness …` (maker 4558). I carried it unchanged. There was no amend and no force-push.
- **Branch sha pushed:** `a40ed397fa7f84275546de8c53dd8fcdc7982155`. `git ls-remote origin refs/heads/claude/rls-probe-4567` gives `a40ed397fa7f84275546de8c53dd8fcdc7982155	refs/heads/claude/rls-probe-4567`.

### Files changed

| file | this commit (`diff --numstat 8bc3e5fb HEAD`) | the branch (`diff --numstat origin/main HEAD`) | lines at HEAD | sha256 at HEAD (16 hex) |
|---|---|---|---|---|
| `packages/spine/tests/test_rls_probe.py` | `68 10` | `304 0` (new) | 304 | `31ce0de9b07aa090` (at 8bc3e5fb: `e80096587338b91b`) |
| `ARCHITECTURE_MAP.md` | untouched | `2 1` (maker 4558's regeneration) | 1421 | `7c1b852ce5a70716` (identical at 8bc3e5fb) |

My commit changes one file. There is no migration, no product change and no sealed path. The plant (`p8.sql`) lived only in my scratch directory. It was deleted after each of its two runs (`rm -f`, then `ls` of the directory). It was never staged, committed or pushed. After the commit, `git status --porcelain --untracked-files=all | wc -l` gives `0`.

## The cure, the code

**1. Where the relabel check goes.** It sits in `probe()`, right after B's INSERT carrying A's id and before A's row is seeded:

```python
        if update:
            # B relabels ITS OWN row to A: the write an UPDATE-scoped
            # `WITH CHECK (true)` opens and the INSERT above cannot see
            # (door 4563's B1). Rolled back before A's row exists, for the
            # same reason as above and so B's row cannot redden the reach
            # check below. No WHERE: one that reads a column makes the ALL
            # policy's USING check the new row and masks this sabotage.
            with conn.transaction(force_rollback=True):
                try:
                    with conn.transaction():
                        cur.execute(insert, (B,))
                except psycopg.Error as e:
                    raise NotProbed("tenant B could not seed its own row: "
                                    f"{e}") from e
                try:
                    with conn.transaction():
                        cur.execute(f"UPDATE {table} SET tenant_id = %s",
                                    (A,))
                        moved = cur.rowcount
                except psycopg.Error as e:
                    if "row-level security" not in str(e):
                        defects.append("tenant B's relabel of its own row to "
                                       "tenant A failed, but not on row "
                                       f"security: {e}")
                else:
                    if not moved:
                        raise NotProbed("tenant B's UPDATE reached not even "
                                        "its own row, so its refusal would "
                                        "be empty")
                    defects.append(
                        f"tenant B RELABELLED a row to tenant A ({moved})")
```

**2. What each part does:**
- **`if update:`** The check is gated on spine_app's table-level UPDATE grant, as the existing reach check is. All 54 RLS tables grant it today (door 4563's census: 52 `(S,I,U)` and 2 `(S,I,U,D)`), and my sweep below probed all 54.
- **The outer `force_rollback` savepoint.** B's row, and anything the relabel did, is gone before A's row is seeded. The reach check and the reads therefore run exactly as at `8bc3e5fb`.
- **B inserts a row carrying its own id,** under the same one-row INSERT with the lifted constraints. If it fails, the table is named **not probed**, which turns the test red; it is never skipped in silence.
- **`UPDATE {table} SET tenant_id = A`, with no WHERE, as tenant B.** The outcomes:
  - Refused with `row-level security` in the error: this is the only clean outcome.
  - Refused for any other reason: a defect.
  - Succeeded: a defect named `tenant B RELABELLED a row to tenant A (n)`.
  - Succeeded while touching 0 rows: named not probed, because the witness would be empty.

**3. One control test added:** `test_the_probe_BITES_on_an_UPDATE_policy_that_lets_B_relabel`. In a rolled-back transaction it creates `rls_probe_relabel … FOR UPDATE USING (tenant_id = spine.current_tenant()) WITH CHECK (true)` on the first RLS table (`intake_meta.content_keys`). It then requires `probe()` to return exactly `['tenant B RELABELLED a row to tenant A (1)']`. This is door 4563's B1 as the probe's own PR-17 control. It also holds the "no WHERE" constraint: a WHERE reading a column would mask the plant and turn this control red.

**4. Why before A's row and not after the reach check.** The brief placed the check after the reach check. I built that first, and the module went red on key collisions with A's row, not on RLS (`cure-first.txt`, verbatim):
- `'spine.tenants': 'tenant B could not seed its own row: duplicate key value violates unique constraint "tenants_slug_key"'`
- `'spine.work_orders': 'tenant B could not seed its own row: duplicate key value violates unique constraint "work_orders_idempotency_key_key"'`
- In the control, on `intake_meta.content_keys`: `"tenant B's relabel of its own row to tenant A failed, but not on row security: duplicate key value violates unique constraint \"content_keys_pkey\""`. Its primary key is `tenant_id`, so under the plant the relabelled row met A's row on the key.

Moving the check into a savepoint rolled back before A's row exists meets the brief's purpose (B's row cannot redden the reach check) by rollback instead of by order. It is the same reason the module already gives for B's INSERT going first ("so a key that tenant_id alone makes unique cannot stand in for the refusal"). The result is **0 of 54 tables not probed**. Brief item 1's clause about tables whose NOT NULL or CHECK constraints make a minimal B row impossible has nothing to name here: no table failed on NOT NULL or CHECK under either placement. The failures of the brief's placement were unique keys, listed above.

## Red first, then green, then the sabotages (pasted)

Every run used `SPINE_TEST_WORKER=4567 PYTHONPATH=~/Work/.libration-platform-worktrees/rls-probe-4567`. The process-run plants use `run_plant.py`, which follows door 4563's P-row method: the scratch SQL file is appended to `db_util.MIGRATIONS` in memory, a fresh database is built, and the module's own `unittest.main` runs.

1. **P8 on the unchanged bytes** (module sha `e80096587338b91b`; `python3 run_plant.py p8.sql`; plant `CREATE POLICY door_upd ON spine.reports FOR UPDATE USING (tenant_id = spine.current_tenant()) WITH CHECK (true);`). The module is **GREEN, which is the defect**:
   - `test_EVERY_POLICY_hides_tenant_As_row_from_B_and_REFUSES_Bs_write (…) ... ok`
   - `Ran 3 tests in 27.952s` / `OK` (exit 0, `real 28.23`)
2. **The new control on the unchanged `probe()`,** with the control added and before the cure (`python3 -m unittest -v packages.spine.tests.test_rls_probe`). It is **RED**:
   - `AssertionError: Lists differ: [] != ['tenant B RELABELLED a row to tenant A (1)']`, ending `: intake_meta.content_keys`
   - `Ran 4 tests in 28.840s` / `FAILED (failures=1)` (exit 1)
3. **The first placement (after the reach check):** `Ran 4 tests in 22.524s` / `FAILED (failures=2)`, with the key collisions quoted in the cure section above. That led to the placement change.
4. **The cure, final placement, no plant:** `Ran 4 tests in 21.496s` / `OK` (exit 0).
5. **P8 again, on the cured bytes** (the same plant, recreated and then deleted). The module is **RED**:
   - `test_EVERY_POLICY_hides_tenant_As_row_from_B_and_REFUSES_Bs_write (…) ... FAIL`
   - `+ {} : row-level security does not isolate tenants for spine_app: {'spine.reports': ['tenant B RELABELLED a row to tenant A (1)']}`
   - `Ran 4 tests in 22.944s` / `FAILED (failures=1)` (exit 1, `real 23.16`)
6. **Green in a separate process, on the final bytes** (sha `31ce0de9b07aa090`; `python3 -m unittest packages.spine.tests.test_rls_probe`): `Ran 4 tests in 32.299s` / `OK` (exit 0, `real 32.54`).
7. **The relabel check bites on every table** (`tx_sweep.py`: one database, and for each RLS table an UPDATE-scoped `WITH CHECK (true)` policy planted in a rolled-back transaction, judged by the module's own `probe()`):
   - `relabel sweep: RLS tables 54; UPDATE-scoped WITH CHECK (true) planted one at a time; probe names exactly the relabel: 54; otherwise: 0 []`
8. **The first maker's sabotages that must stay red, plus the classes the new docstring names.**
   - **Method.** Same script and one database. Each sabotage ran inside a rolled-back transaction, the module's four test methods ran against it (`TestCase(name).run(result)`), and `tables`/`rls` were re-read inside the transaction as `setUpClass` would read them.
   - **What each line shows.** Each line carries the sabotage, the failing test count, and the final line of the module's own message.
   - **The control.** `T0 control, no sabotage | None | ok 4/4`
   - **S1, USING (true).** `S1 USING (true) | ALTER POLICY tenant_isolation ON spine.reports USING (true) | RED 1/4 | … : row-level security does not isolate tenants for spine_app: {'spine.reports': ["tenant B WROTE a row carrying tenant A's id", 'tenant B RELABELLED a row to tenant A (1)', "tenant B READS tenant A's row", "no tenant context READS tenant A's row", "tenant B's UPDATE REACHED rows not its own (1)"]}`
   - **S2, WITH CHECK (true) on the ALL policy.** `S2 WITH CHECK (true) on the ALL policy | ALTER POLICY tenant_isolation ON spine.memberships WITH CHECK (true) | RED 1/4 | … {'spine.memberships': ["tenant B WROTE a row carrying tenant A's id", 'tenant B RELABELLED a row to tenant A (1)']}`
   - **S3, RLS disabled on one table.** `S3 RLS disabled on one table | ALTER TABLE spine.notices DISABLE ROW LEVEL SECURITY | RED 2/4 | … {'spine.notices policy tenant_isolation': 'its table has no RLS'}`, and `'spine.notices' : a table without row-level security that is not a documented global table …`
   - **S4, BYPASSRLS in the rolled-back transaction.** `S4 spine_app BYPASSRLS | ALTER ROLE spine_app BYPASSRLS | RED 3/4 | … Tuples differ: (False, True) != (False, False) … spine_app is a superuser or BYPASSRLS, so no policy binds the application role (0116)`. Both bite controls also went red: `intake_meta.content_keys leaks before the sabotage`, and the new control's list differs.
   - **S5, a policy scoped to another role.** `S5 a policy scoped to another role | CREATE POLICY leak ON spine.reports TO spine_console_reader USING (true) | RED 1/4 | … {'spine.reports policy leak': "it binds ['spine_console_reader'], not spine_app"}`
   - **P8, UPDATE-scoped WITH CHECK (true).** `P8 UPDATE-scoped WITH CHECK (true) | CREATE POLICY door_upd ON spine.reports FOR UPDATE … WITH CHECK (true) | RED 1/4 | … {'spine.reports': ['tenant B RELABELLED a row to tenant A (1)']}`
   - **I1, INSERT-scoped WITH CHECK (true).** `I1 INSERT-scoped WITH CHECK (true) | CREATE POLICY door_ins ON spine.reports FOR INSERT WITH CHECK (true) | RED 1/4 | … {'spine.reports': ["tenant B WROTE a row carrying tenant A's id"]}`
   - **T4, spine_app owns a table without FORCE.** `T4 spine_app owns a table without FORCE | ALTER TABLE spine.reports OWNER TO spine_app; ALTER TABLE spine.reports NO FORCE ROW LEVEL SECURITY | RED 1/4 | … {'spine.reports': ["tenant B WROTE a row carrying tenant A's id", 'tenant B RELABELLED a row to tenant A (1)', "tenant B READS tenant A's row", "no tenant context READS tenant A's row", "tenant B's UPDATE REACHED rows not its own (1)", "tenant B's DELETE REACHED rows not its own (1)"]}`
   - **T9, the global episodes (a named ceiling).** `T9 global_episodes_visible narrowed to false | ALTER POLICY global_episodes_visible ON spine.send_freeze_episodes USING (false) WITH CHECK (false) | ok 4/4`
   - **X1, a policy widened by a second setting (a named ceiling).** `X1 policy widened by a second setting (ceiling) | ALTER POLICY tenant_isolation ON spine.outbox USING (tenant_id = spine.current_tenant() OR pg_catalog.current_setting('app.door_override', true) = 'on') | ok 4/4`
   - **Totals.** The script ran `real 38.03`, exit 0.

## The neighbours in one process

- **The brief's one process** (`python3 -m unittest packages.spine.tests.test_tenancy_guard packages.spine.tests.test_migrations packages.spine.tests.test_rls_probe`): `Ran 25 tests in 47.830s` / `OK` (exit 0, `real 48.10`). The count is 25 = 11 + 10 + 4.
- **`test_suite_integrity`,** run because the inherited wall requires it for a change that adds a SQL statement (`python3 -m unittest packages.spine.tests.test_suite_integrity`): `Ran 6 tests in 33.566s` / `OK` (exit 0).
- **`python3 tools/archmap.py --check`:** `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0). archmap maps its own tree (`_HOME = Path(__file__).resolve().parents[1]`), which is the worktree.
- **`check_landing`,** gated with `if python3 <worktree>/evals/check_landing.py --base origin/main --head HEAD > …; then git -C <worktree> push -u origin claude/rls-probe-4567 …`. Both exits were 0 (`check_landing exit=0`, `push exit=0`), with no pipe. Its lines:
  - `check_landing: base origin/main  head HEAD  2 commit(s)  2 path(s)`
  - `• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`
  - `• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer`
  - `• trailers: ✓ 2 commit(s), parsed by \`git interpret-trailers --parse\``
  - `• digests: ✓ 0 claim(s) added, 0 checkable against the tree`
  - `• person-data: ✓ clean over 306 added line(s) in 2 file(s) …`
  - `check_landing: ✓ all five checks clean`
- **The commit's trailers** (`git log -1 --format='%(trailers)'`), contiguous at the end:
  - `Landing-Basis: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 96a6c051`
  - `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`
  - `Claude-Session: https://claude.ai/code/session_01TayfHYr8WPeTGUg6qGAN8N`

## The advisories taken (all in the module docstring, same commit)

- **Failure mode 3 now reads:** "A policy's write rule opens (`WITH CHECK (true)` on the ALL policy, or a second policy scoped to INSERT or to UPDATE): tenant B inserts a row carrying tenant A's id; or, where UPDATE is granted, B relabels its own row to tenant A (`UPDATE … SET tenant_id = A`) — each must be refused on row security; or B's UPDATE (DELETE, where granted) reaches A's row."
  - Each named cause is measured above: S2 (ALL policy), I1 (INSERT-scoped) and P8 (UPDATE-scoped).
  - Each named outcome is measured: WROTE (S1, S2, I1, T4), RELABELLED (P8, S1, S2, T4, and the 54-table sweep), UPDATE REACHED (S1, T4) and DELETE REACHED (T4).
- **A1.** The ponytail now reads: "An anchor or a policy expression that widens only for a session that asks it to (a second setting the probe never sets) stays green here; it is held by db-apply §3b's anchor and expression pins (apply_harness.py:353-382, 416-450)."
  - I checked the line ranges at the tip: 353 is `anchor = psql(` and 382 is the anchor's `return 1`; 416 is `quals = psql(` and 450 is the expression check's `return 1`.
  - X1 above re-measures the policy-expression half green. I did not run db-apply.
- **A2.** The ponytail says the global episodes are witnessed in neither direction: no tenant-NULL row is seeded, and `global_episodes_visible` narrowed to `false` passes (T9 above, re-measured).
- **A4.** The ponytail says FORCE on the `postgres`-owned tables changes nothing spine_app sees, and that the text lint and db-apply §3 hold it. It also says the one FORCE state that matters to spine_app, a table spine_app owns without FORCE, is caught live (T4 above, re-measured: B reads and writes A's row). FORCE for any other non-superuser owner is named as Q-7's posture change and not probed. Q-7 is db-apply's parked posture change (`db/apply_harness.py` module docstring, "Parked for the founder as Q-7").

I did not act on A3, A5 or A6 in the code. A3 is handled by the rows below. A5 is unchanged: I added no module, so discovery and the partition are those of `8bc3e5fb`. I did not re-run the partition script. For A6, see "not done", item 3.

## The revised ledger rows (text only; I did not edit the ledger)

The base rows are copied from `exchange/CAPABILITY_LEDGER.md` lines 304 and 305 at `8bc3e5fb`. They are shown as deltas to be merged into those rows.

**R-ALL.tenancy** (class `refusal`; state stays **GREEN**)
- **capability**, the base sentence plus the clause: "No statement touches a tenant-scoped table without its own tenant predicate, and an unset tenant context refuses; and, as the application role `spine_app`, on every table with row-level security (enumerated at run time; 54 tables and 55 policies at `96a6c051`): tenant B's INSERT carrying tenant A's id is refused on row security; B's UPDATE relabelling its own row to tenant A is refused on row security; B's UPDATE (and DELETE, where granted) reaches none of A's rows; and a read by B or by a session with no tenant finds none of A's rows"
- **mechanism**, the base plus the database half, joined with `; `:
  - `packages.spine.tenancy::assert_session_tenant` (base)
  - `migration:0116_the_role_that_rls_binds.sql`
  - the 18 migrations that create the 55 live policies: `migration:0001_tenants_and_rls.sql; migration:0002_sealed_store.sql; migration:0003_cards_and_tuple.sql; migration:0004_intake_and_cures.sql; migration:0006_approvals_and_projections.sql; migration:0007_retention_and_residue.sql; migration:0011_content_keys.sql; migration:0031_the_graph_release.sql; migration:0036_the_class_gate_the_law_actually_names.sql; migration:0040_the_work_order_store.sql; migration:0050_the_memberships_mirror.sql; migration:0067_the_kill_switch_and_the_cap_are_stored.sql; migration:0069_the_machine_can_finally_reach_a_person.sql; migration:0081_an_endpoint_can_say_stop_before_we_know_whose_it_is.sql; migration:0083_the_gravest_switch_learns_who_and_why.sql; migration:0092_the_seat_gets_a_witnessed_name.sql; migration:0120_the_page_lane.sql; migration:0124_a_shreddable_home_for_ai_prose.sql`
  - **How the 18 were derived.** By grep, not from the catalog (`policies.txt`): `grep -n -E '^\s*CREATE POLICY' db/migrations/*.sql` gives 57 lines. Two of them are on tables later dropped: `0048` → `spine.assignments` (dropped by `0049`), and `0069` → `spine.deliveries` (dropped by `0070`). 57 − 2 = 55, which equals door 4563's catalog count. The remaining 55 lines sit in these 18 files. `0048` drops out because its only policy was on `spine.assignments`. `0069` stays because it also creates live policies.
  - **The limit of that grep.** A policy created inside a `DO` block or an `EXECUTE` would not be seen. The sum matching the catalog's 55 is consistent with none existing, but it is not proof.
- **witness**, the base plus: `tests/test_rls_probe.py::RowLevelSecurityProbe::test_EVERY_POLICY_hides_tenant_As_row_from_B_and_REFUSES_Bs_write`
  - Door 4563's A3 read `test_the_TABLES_WITHOUT_RLS_are_exactly_the_DOCUMENTED_GLOBALS` as a tenancy question. If the orchestrator adds it here, the capability needs one more clause: "and every table without row-level security is one of the documented global tables". I leave that choice to the orchestrator.
- **evidence**, the base plus: the re-check door's report on this branch, once it exists and carries a line naming `test_rls_probe` beside a green run marker (the ledger test's rule 13). The rows should land with that report or after it, never before.
- **state:** GREEN (unchanged; adding a witness moves no state).

**R-ALL.roles** (class `refusal`; state stays **GREEN**)
- capability and mechanism are unchanged: `migration:0116_the_role_that_rls_binds.sql` is already the mechanism.
- **witness**, the base plus `tests/test_rls_probe.py::RowLevelSecurityProbe::test_EVERY_POLICY_hides_tenant_As_row_from_B_and_REFUSES_Bs_write`. Its first assertion reads `spine_app`'s `(rolsuper, rolbypassrls)` against `0116:38`, and S4 above shows it red on BYPASSRLS. Door 4563's A3 says the globals test does not belong here, so I left it out.
- **evidence**, the base plus the same re-check door report, on the same ordering condition.
- **state:** GREEN (unchanged).

## What the brief asked that I did not do, and why

1. **The placement "after the existing 'reaches A's row' check".** I did not keep it. I built it that way first. It left `spine.tenants` and `spine.work_orders` not probed, because B's row met A's on unique keys, and it made the planted relabel on `intake_meta.content_keys` fail on its `tenant_id` primary key instead of on RLS (quoted in the cure section). The check now runs in a savepoint rolled back before A's row exists. That keeps the brief's purpose and probes all 54 tables. This is a deviation from the brief's letter. It is mine, and it is disclosed here and in the commit body.
2. **"Say so per table" for tables that cannot take a minimal B row.** There is nothing to name under the final placement: 0 of 54. Under the brief's placement the two failures were unique keys, not NOT NULL or CHECK.
3. **The trailer spelling.** I used the brief's `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. My harness's attribution instruction asked for `Claude Opus 5.5 (1M context)`. I followed the brief because door 4563's A6 had raised exactly this difference and the brief then restated its spelling. `check_landing` passed.
4. **The first maker's sabotages were re-run in rolled-back transactions on one database,** not as fresh-database process runs. The brief asked for BYPASSRLS "in the rolled-back transaction". The five share one method, and the module's own four test methods are the verdict. Only P8, before and after, was run as a process run of the module, as the brief asked.
5. **Additions the brief did not ask for:**
   - The fourth test, the in-module relabel control. It was written and run red before the cure.
   - The `test_suite_integrity` run, which the inherited SQL wall requires.
   - The 54-table relabel sweep.
   - I1, T4, T9 and X1, measured so that every docstring sentence I wrote rests on my own run rather than on a relay.
6. **Not established:**
   - The module's time on CI's runner and CI's Python 3.12. All timings here are local: macOS, Docker 29.8.0, Python 3.14.3. The module alone took 21.5 s to 32.3 s in `Ran … in`, which is almost all container build.
   - Signal condition S2 (that no E\* test refuses P8). I ran no E\* test.
   - That db-apply §3b refuses P8, X1 or T9. I read the pins' line ranges and did not run the harness.
7. **Not re-measured:** the partition. I added no module, so discovery is unchanged from `8bc3e5fb`, and the first maker and the door already measured it.

## A concern for the door

- **The relabel check now runs before A's row exists.** Every live policy is an expression over the row's own `tenant_id` and the anchor (door 4563's census), so A's row cannot change the relabel's verdict today. A future WITH CHECK that read other rows could behave differently with A's row absent. I name this as a reading, not a measurement.

## Revert

- `git revert a40ed397fa7f84275546de8c53dd8fcdc7982155` restores the module of `8bc3e5fb`.
- The branch is not landed, so until it is, not merging `claude/rls-probe-4567` is the revert.

## Cost

- **Agents spawned:** 0.
- **Tool uses:** about 50.
- **Tokens:** about 185k. This is read from the harness's remaining-token counter (15,000,000 at start, about 14,815,000 at writing), a context measure and not a billing measure.
- **Wall time:** 2026-09-25T17:54:27Z to about 18:12Z.
- **Docker:** about 11 database builds, all under my own container name: 6 module runs in `unittest`, 2 `tx_sweep.py` runs, and 3 runs in the one-process and `test_suite_integrity` legs (tenancy_guard, rls_probe, suite_integrity). `test_migrations` builds nothing, since it reads text only.
  - I did not count every build exactly, and `test_suite_integrity` may build more.
  - I touched no other worker's container (4564 and 9404 were up and were left alone).

/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/rls-probe-cure-MAKER-4567.md
