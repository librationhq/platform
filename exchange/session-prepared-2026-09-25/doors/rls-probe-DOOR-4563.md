# DOOR 4563: the per-table RLS probe witness (maker 4558)

Door 4563 (Opus 5.5, xhigh). I built none of this unit and spawned no agents. My container was `spine-intake-test-pg-4563` (port 10064). My throwaway worktree was `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4563-rls-probe`, detached at the tip, and I removed it at the end. My scratch files are under `<scratchpad 546409d0>/4563/`. I started at 2026-09-25T17:30:16Z and finished at about 17:52Z (both times from `date -u`).

## The tip and the bytes

- `git ls-remote origin refs/heads/claude/rls-probe-4558` returns `8bc3e5fb062b614d3c93378d5e9cd0186e438258`, which is the brief's tip. It is one commit (`rev-list --count 96a6c051..8bc3e5fb` = 1) and its parent is `96a6c05129f7…`, which is `origin/main` at my fetch.
- `git diff --numstat 96a6c051 8bc3e5fb` gives `246 0 packages/spine/tests/test_rls_probe.py` and `2 1 ARCHITECTURE_MAP.md`. `git show --name-status` gives `M ARCHITECTURE_MAP.md` and `A packages/spine/tests/test_rls_probe.py`. The commit has no migration and no product file.
- The ARCHITECTURE_MAP diff is exactly two hunks: `**135 files** … 129 match` becomes `**136 files** … 130 match`, and the line `- test_rls_probe.py` is added. `python3 tools/archmap.py --check` prints `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` with exit 0.

## The claims, driven

I wrote my own census (`4563/census.py`, output `census.txt`) and ran it on a fresh `start_db()`. It queries `pg_class`, `pg_policies`, `pg_roles` and `pg_auth_members` directly and does not use the module's helpers.

- **Tables.** `tables r/p: 68; RLS on: 54; RLS off: 14`. `RLS-off == GLOBAL_TABLES: True | only-db: [] | only-list: []`. There are no partitions. The relkind counts are `{'v': 8, 'r': 68}`, so there are no matviews.
- **The 54 RLS tables are all probed.** At the tip the module is green (below), and `not_probed` must be `{}` (test_rls_probe.py:222-224). My sweep's `clean probe empty on: 54` of 54 agrees.
- **Policies.** `policies: 55`, split by exact shape as follows:
  - 53: `tenant_isolation` PERMISSIVE `{public}` ALL `USING (tenant_id = spine.current_tenant())`, WITH CHECK NULL.
  - 1: `tenant_isolation` on `spine.send_freeze_episodes`, the same shape with an explicit identical WITH CHECK.
  - 1: `global_episodes_visible` on `spine.send_freeze_episodes`, with USING and WITH CHECK both `(tenant_id IS NULL)`.
  - 53 + 1 + 1 = 55. No RLS table has 0 policies, and no policy sits on a table without RLS.
- **The role.** `db/migrations/0116_the_role_that_rls_binds.sql:38` reads `CREATE ROLE spine_app NOLOGIN NOSUPERUSER NOBYPASSRLS`, and `NOCREATEDB NOCREATEROLE NOREPLICATION` follows on :39. The maker is right, and the maker brief's "spine_app has BYPASSRLS per 0116" is wrong.
  - Live, `pg_roles` gives `(rolsuper, rolbypassrls, rolinherit, rolcanlogin) = (False, False, True, False)`.
  - spine_app is a member of no role. `postgres` is a member of spine_app, through 0116's `GRANT spine_app TO CURRENT_USER`.
  - spine_app owns 0 relations. All 68 tables are owned by `postgres`.
  - The other four non-system roles (`spine_console_owner`, `spine_console_reader`, `spine_graph_owner`, `spine_routing_reader`) are all NOSUPERUSER NOBYPASSRLS.
- **The tables without RLS are the documented set.** The module imports `GLOBAL_TABLES` from `test_migrations.py:56` (test_rls_probe.py:52) and does not copy it. The census equality holds.
- **The commit's claim "each of the 55 opened alone turns the probe red on read and on write".** Driven by `4563/sweep.py`, with one rolled-back transaction per sabotage and the module's own `probe()`:
  - `every policy opened USING (true) WITH CHECK (true): 55 sabotaged; probe names [READS, WROTE]: 55; missed: 0`.
  - I also ran two classes of my own:
    - `tenant_isolation WITH CHECK (true) only, USING kept: 54 sabotaged; … WROTE: 54; missed: 0`
    - `tenant_isolation USING (true), WITH CHECK kept as the tenant rule: 54 sabotaged; … READS: 54; missed: 0`
- **The module, green at the tip.** `SPINE_TEST_WORKER=4563 PYTHONPATH=<worktree> python3 -m unittest -v packages.spine.tests.test_rls_probe` printed three `... ok` lines. `real 17.70`.
  - Green run at tip 8bc3e5fb: `packages.spine.tests.test_rls_probe` Ran 3 tests in 17.515s OK

## The sabotages (a table)

**P-rows** are process runs. `4563/run_sab.py` appends one scratch SQL file to `db_util.MIGRATIONS` in memory, then runs the module's own `unittest.main`, so a fresh database is built per run. Nothing was written to any worktree.

**T-rows** are the module's own three test methods, run one `TestCase` at a time against a rolled-back transaction on one database (`4563/extras.py`). T0, the control with no sabotage, gave 3 of 3 ok.

**Demos** (`4563/demos.py`) show whether a sabotage that passes is a real cross-tenant leak.

| id | plant | module verdict | what it names / demo |
|---|---|---|---|
| P1 | `ALTER POLICY tenant_isolation ON spine.work_orders USING (true);` | FAILED (failures=1) | `{'spine.work_orders': ["tenant B WROTE a row carrying tenant A's id", "tenant B READS tenant A's row", "no tenant context READS tenant A's row", "tenant B's UPDATE REACHED rows not its own (1)"]}`. **Refused, named.** |
| P2 | `ALTER POLICY tenant_isolation ON spine.memberships WITH CHECK (true);` (WITH CHECK only) | FAILED (failures=1) | `{'spine.memberships': ["tenant B WROTE a row carrying tenant A's id"]}`. **Refused, named.** |
| P3 | `ALTER TABLE spine.approvals DISABLE ROW LEVEL SECURITY;` | FAILED (failures=2) | `'spine.approvals' : a table without row-level security that is not a documented global table …` and `{'spine.approvals policy tenant_isolation': 'its table has no RLS'}`. **Refused, named.** |
| P4 | `ALTER ROLE spine_app BYPASSRLS;` | FAILED (failures=2) | `Tuples differ: (False, True) != (False, False) : spine_app is a superuser or BYPASSRLS, so no policy binds the application role (0116)`. The bite control also failed: `intake_meta.content_keys leaks before the sabotage`. **Refused, named.** |
| P5 | `CREATE POLICY door_other_role ON spine.cards FOR SELECT TO spine_routing_reader USING (true);` | FAILED (failures=1) | `{'spine.cards policy door_other_role': "it binds ['spine_routing_reader'], not spine_app"}`. **Refused, named.** |
| P6 (mine) | `ALTER POLICY tenant_isolation ON spine.outbox USING (tenant_id = spine.current_tenant() OR pg_catalog.current_setting('app.door_override', true) = 'on');` | **OK** (Ran 3 tests in 26.339s) | Nothing is named. Demo: tenant B reads A's outbox rows, `0 plain, 1 after set app.door_override = on`. **Passed.** See A1. |
| P7 (mine) | `CREATE TABLE spine.door_fresh_ledger (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), tenant_id uuid NOT NULL, body text NOT NULL);` | FAILED (failures=1) | `'spine.door_fresh_ledger' : a table without row-level security that is not a documented global table …`. **Refused, named.** |
| P8 (mine) | `CREATE POLICY door_upd ON spine.reports FOR UPDATE USING (tenant_id = spine.current_tenant()) WITH CHECK (true);` | **OK** (Ran 3 tests in 18.947s) | Nothing is named. Demo: B's `UPDATE spine.reports SET tenant_id = A` (no WHERE) printed `B moved 1 own row(s) to A; A now reads 1 row(s) it never wrote`. The control, without the plant, printed `refused: new row violates row-level security policy for table "reports"`. **Passed, on the class its docstring names.** See B1. |
| T2 | `ALTER TABLE spine.reports NO FORCE ROW LEVEL SECURITY` | ok ×3 | Inert for spine_app, because the owner is `postgres`. |
| T3 | `ALTER TABLE spine.reports OWNER TO spine_app` (FORCE kept) | ok ×3 | Correct: FORCE binds the owner, so the table still isolates. |
| T4 | T3 plus `NO FORCE ROW LEVEL SECURITY` | RED | `{'spine.reports': [WROTE, READS, no tenant context READS, UPDATE REACHED (1), DELETE REACHED (1)]}` |
| T5 | anchor `spine.current_tenant()` redefined to prefer `app.door_as` | ok ×3 | This is the ceiling the module names (test_rls_probe.py:38-40). Demo: `0 plain, 1 after set app.door_as = A`. |
| T6 | `ALTER POLICY tenant_isolation ON spine.cards TO spine_routing_reader` | RED | `it binds ['spine_routing_reader'], not spine_app` and `tenant A could not seed its row: new row violates row-level security policy for table "cards"` |
| T7 | `CREATE SCHEMA reporting; CREATE TABLE reporting.door_index (tenant_id uuid NOT NULL, body text)` | RED | `'reporting.door_index' : a table without row-level security that is not a documented global table …` |
| T8 | fresh `spine.door_nopol` with RLS enabled and no policy | RED | `tenant A could not seed its row …` (not probed) |
| T9 | `ALTER POLICY global_episodes_visible … USING (false) WITH CHECK (false)` | ok ×3 | Global visibility is not witnessed (the maker's concern 2). See A2. |
| T10 | `CREATE POLICY door_sel ON spine.pages FOR SELECT TO spine_app USING (true)` | RED | `{'spine.pages': ["tenant B READS tenant A's row", "no tenant context READS tenant A's row"]}` |
| T11 (mine) | `ALTER POLICY tenant_isolation ON spine.notices WITH CHECK (tenant_id = spine.current_tenant() OR pg_catalog.current_setting('app.door_override', true) = 'on')` | ok ×3 | Demo: `tenant B with app.door_override = on INSERTED a row carrying A's id`. See A1. |
| T12 | fresh RLS table with a `numeric NOT NULL` column | RED | `"a NOT NULL column of type ['numeric'] FILL lacks"`. The FILL ceiling is honest. |

T1 was the same plant as P8, run in-transaction. It gave ok ×3, which agrees with P8.

## What it does not see (against the maker's own list)

- **FORCE ROW LEVEL SECURITY.** The census gives FORCE on 54 of 54 RLS tables, `postgres` as owner of 68 of 68, and 0 relations owned by spine_app. The ceiling at test_rls_probe.py:34-38 is honest, and in fact narrower than it reads:
  - NO FORCE on a `postgres`-owned table is inert for spine_app (T2 green).
  - The one FORCE state that changes what spine_app sees is spine_app owning a table without FORCE, and the module catches that live (T4 red).
  - The flag itself is held by the text lint (`test_migrations.py:1834-1837`) and by db-apply §3 (`db/apply_harness.py:283-291`).
- **The anchor widened by a second setting.** Confirmed (T5): the module stays green on a real leak, as its docstring says. db-apply §3b pins the anchor's body, config and `current_setting`'s language (`apply_harness.py:353-382`). I read that code and did not run it.
  - The same class one layer out is **not** named: a policy's own USING or WITH CHECK reading a second setting (P6, T11). Those pass too, and the text lint L2 (`test_migrations.py:1838-1840`) asserts only that a `CREATE POLICY` exists. See A1.
- **The global episodes.** T9 passes. The probe never seeds a tenant-NULL row, so this module witnesses neither their visibility nor the write grant that db-apply prints about them ("any campus may write a tenant-NULL episode", `apply_harness.py:456-457`). See A2.
- **The seed by SQL, with CHECKs, FKs and user triggers lifted.** Lifting cannot mask any policy that exists today. All 55 policies are expressions over the row's own `tenant_id` and the anchor; none reads another table, a constraint or a trigger. For a future policy that read a parent row, the dropped FK would leave A's row without a parent, A could not read it back, and the table would be named not probed: a false red, never a false green. B's refused write must carry `row-level security` in its error (test_rls_probe.py:135-138), so lifting user triggers can only remove non-RLS refusals, which makes the probe stricter.
  - **The 0035 workaround stays honest.** The event trigger's function (`0047_the_hardening_stops_naming_its_schema.sql`, the `harden_graph_ri` loop) re-enables only `tgisinternal` triggers on tables that have a `tenant_id` column. `DISABLE TRIGGER USER` therefore holds, and dropping the FKs inside the always-rolled-back transaction is the only way to lift RI.
  - **Residue, measured** (`4563/residue.py`: a snapshot, a full module run on the same database, then a second snapshot). Every item was the same before and after:
    - CHECK + FK constraints: 258
    - disabled user triggers: 0
    - trigger-state histogram: `A` 405 / `O` 40
    - `pg_policies` md5: identical
    - spine_app: `(False, False)`
    - RLS tables: 54
- **Views and definer functions** are out of scope in the docstring. For information only, the census found:
  - 8 views, all owned by `spine_console_owner` or `spine_graph_owner` (both NOSUPERUSER NOBYPASSRLS);
  - 0 matviews;
  - 0 SECURITY DEFINER functions.
- **Two things the probe does see correctly.** Its "no tenant context" is `''`, which the anchor maps to NULL exactly as it does an unset setting (`nullif(current_setting('app.tenant_id', true), '')`). The UPDATE and DELETE checks are gated on table-level grants, and that gating skips nothing today: 52 tables are `(S,I,U)`, 2 (`intake_meta`) are `(S,I,U,D)`, and spine_app holds no column-level ACL.

## Isolation and cost

- **One process, the brief's order.** `python3 -m unittest …test_tenancy_guard …test_migrations …test_rls_probe` gave `Ran 24 tests in 42.049s`, `OK`, `real 42.42` (exit 0).
- **The reverse order,** with the probe first so that any leak would land in its neighbours: `Ran 24 tests in 40.071s`, `OK`, `real 40.30` (exit 0). 24 = 11 + 10 + 3.
- **Nothing leaks.** Each class builds its own database. The probe's DDL, `SET LOCAL ROLE` and GUCs are all inside rolled-back transactions (the residue check above). The module imports only the `GLOBAL_TABLES` set from `test_migrations` and no TestCase, so the loader collects nothing twice. `docker ps -a` shows no `pg-4563` container afterwards.
- **Placement in the sweep.** Under the sealed partition, imported read-only with n = 6, the module sits in shard 1 at position 17 of 22, between `test_proof_export` and `test_send_classes`. The rest of the maker's partition figures also hold:
  - `modules: 130 | check_complete: complete`;
  - `base 129 new 130 moved 33`;
  - `sizes base [22, 22, 22, 21, 21, 21] new [22, 22, 22, 22, 21, 21]`.
- **Wall time, local.**
  - The module alone: `real 17.70`.
  - `start_db` alone, for the container and 125 migrations: `18.8 s`.
  - The three tests without the build: `0.9 s`.
  - The sabotage process runs: `Ran 3 tests in` 18.947 s to 30.904 s. Workers 4555 and 4556 had containers up on the same machine at the time.
  - The maker's figures (16–20 s total; builds of 16.6 s and 14.8 s) are consistent with these. The cost is almost entirely the build.

## The walls

- **Fictional data only.** The module's tenants are the literal UUIDs `…a1`/`…b2`, and its text fill is `'rls-probe'`. `python3 evals/check_landing.py --base 96a6c051 --head 8bc3e5fb` exited 0 with:
  - `sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`
  - `person-data: ✓ clean over 248 added line(s) in 2 file(s)`
  - `check_landing: ✓ all five checks clean`
- **No sealed path and no product change.** The commit touches two paths, and neither appears in `tools/session.py`'s `SEALED` list (lines 108-121).
- **The plant `0126_rls_probe_sabotage.sql` is in no commit and not on the branch.**
  - `ls-tree -r` of the tip under `db/migrations` has 0 paths matching `0126`; the highest migration is `0125_the_return_reads_a_notices_seals_by_its_id.sql`.
  - `git log --all -- 'db/migrations/0126*'` returns 0 commits.
  - `git rev-list --all --objects | grep -c 0126_rls_probe` returns 0.
  - The remote branch is `8bc3e5fb`.
- **My own walls.** I read no walled path, and every search stayed inside the named files. The throwaway worktree gained only interpreter `__pycache__/` directories, which are git-ignored (`status --porcelain --ignored`); no tracked or untracked change appeared. It was removed with `git worktree remove`, exit 0.

## BLOCKING

**B1. The module passes a `WITH CHECK (true)` write rule that lets tenant B write tenant A's id, which is the failure class its docstring says it witnesses.**

- **The claim.** Failure mode 3 (test_rls_probe.py:19-21) reads: "A policy's write rule opens (`WITH CHECK (true)`): tenant B inserts a row carrying tenant A's id; or B's UPDATE … reaches A's row."
- **The plant.** P8 adds `CREATE POLICY door_upd ON spine.reports FOR UPDATE USING (tenant_id = spine.current_tenant()) WITH CHECK (true);`. The module's own process run printed `Ran 3 tests in 18.947s` / `OK`.
- **It is a real cross-tenant write.** As tenant B, `UPDATE spine.reports SET tenant_id = A` moved B's own row into tenant A ("A now reads 1 row(s) it never wrote"). The unplanted control refuses the same statement with `new row violates row-level security policy`.
- **Why the module is blind.** Its UPDATE check (test_rls_probe.py:158-172) only asks whether B's UPDATE reaches A's row, and B never holds a row of its own. Its INSERT check cannot see a policy scoped to UPDATE, because the ALL policy's WITH CHECK still refuses the INSERT.
- **Consequence for the ledger.** The proposed R-ALL.tenancy text, "refuses a write carrying another tenant's id", would claim a witness this module does not give.
- **Who holds it today.** db-apply §3b's expression pin refuses any policy not named `tenant_isolation` with cmd ALL (`apply_harness.py:442-445`). I read this and did not run it. The unit exists because that oracle row is not a unittest.
- **The cure is small. It is the orchestrator's to dispatch, not mine.** Either:
  1. **Teach the probe:** B inserts a row carrying its own id, and B's `UPDATE t SET tenant_id = A` must then be refused on row security. Two measured constraints apply to this cure:
     - The statement must not carry a WHERE that reads a column. With `WHERE tenant_id = B`, PostgreSQL applies the ALL policy's USING to the new row and refuses it even under the plant: `relabel T1, WHERE tenant_id = B: refused`. That would mask exactly this sabotage.
     - It must run after the existing "reaches A's row" check, so that B's own row does not turn that check red.
  2. **Or narrow the claim:** narrow failure mode 3 and the proposed ledger text to what is witnessed (INSERT carrying another tenant's id, and UPDATE/DELETE reaching another tenant's rows), and name the UPDATE-scoped WITH CHECK in the ponytail as not probed, held by db-apply §3b.

  Option 1 is the one that answers the finding.

## Advisory

- **A1. A policy that reads a second setting passes, and the ceiling is named only for the anchor.**
  - P6 (USING) and T11 (WITH CHECK) are real leaks to a hostile session. P6 printed `0 plain, 1 after set app.door_override = on`, and T11 `INSERTED a row carrying A's id`. Both leave the module green.
  - The docstring's enumerated forms (test_rls_probe.py:15-17) do not include them, so this is not an overclaim. But the ponytail (:38-40) names the hostile-setting class only for `spine.current_tenant()`.
  - Suggest widening that sentence to "an anchor or a policy expression that widens only for a session that asks it to", held by db-apply §3b's anchor and expression pins (`apply_harness.py:353-382`, `416-450`; read, not run). The ledger row should carry the same ceiling.
- **A2. The global episodes are not witnessed here in either direction.**
  - Narrowing `global_episodes_visible` to `false` passes (T9), as the maker disclosed.
  - The probe never seeds a tenant-NULL row, so the reviewed grant that "any campus may write a tenant-NULL episode" (`apply_harness.py:456-457`) is also unwitnessed by this module.
  - Name it in the ponytail rather than leaving it only in the maker's report.
- **A3. The proposed ledger rows.**
  - **R-ALL.tenancy.** Its capability ("No statement touches a tenant-scoped table without its own tenant predicate, and an unset tenant context refuses") and its mechanism (`packages.spine.tenancy::assert_session_tenant`) are the application-side statement guard. This module exercises none of that mechanism. Adding it as a witness is true only if the row's capability and mechanism columns also gain the database half (e.g. `migration:0116_the_role_that_rls_binds.sql`, or the policies' migrations). The ledger test leaves witness-to-mechanism relevance to a door's reading (`test_capability_ledger.py` limitation (g)), and this door reads it as a mismatch as proposed.
  - **The proposed capability sentence.** "Refuses a write carrying another tenant's id" is broader than what is witnessed (B1).
  - **R-ALL.roles.** The row fits the module's first assertion (`rolsuper`/`rolbypassrls` against 0116:38, test_rls_probe.py:200-204). The globals test is a tenancy question, not a roles question.
  - **State.** Both rows stay GREEN, since adding a witness moves no state. The maker is right that, under rule 13, the witness should land with or after a door report naming the module green. This report carries such a line, but under this verdict the rows should wait for the cure's door.
- **A4. The FORCE ponytail undersells the module.** T4 shows the module catches, live, the only FORCE state that matters to spine_app (spine_app owning a table without FORCE). The ponytail could say so, instead of implying that FORCE is invisible to it.
- **A5. The partition re-deal moves 33 of 129 existing modules between shards.** This is confirmed, and it is by construction for any new module. The per-shard CI runtime after the move is unmeasured, as the maker said.
- **A6. The commit trailer's spelling differs from the maker brief's.** The trailer reads `Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>`, while the brief gave `Claude Opus 5.5`. The maker disclosed this, and `check_landing` reads the key and passed. Whether a re-cut is wanted is the orchestrator's call.

## Could not verify

- **The module's time on CI's runner, and the per-shard CI runtime after the re-deal.** Every timing here is local: macOS, Docker 29.8.0, image `pgvector/pgvector:pg18` (server minor version not queried), Python 3.14.3, psycopg 3.3.4. CI pins Python 3.12, which I did not run.
- **That db-apply §3b refuses P6, P8, T5 and T11.** I read the code (`apply_harness.py:353-382`, `416-450`) and did not run the harness; it is not a check my brief names.
- **Signal condition S2** (that no E\* test refuses these sabotages). I ran no E\* test on any plant; the maker's claim rests on the investigators' words, as the maker said.
- **Exact tokens.** See Cost.

## Cost

- **Agents spawned:** 0.
- **Tool uses:** about 49.
- **Tokens:** about 181k, read from the harness's remaining-token counter (15.00M at start, about 14.82M when writing). This is a context measure, not a billing measure.
- **Wall time:** 2026-09-25T17:30:16Z to about 17:52Z.
- **Docker:** only my own container name was used. I ran at least 15 builds (the green run, census, P1–P8, extras, demos, residue, sweep); the two one-process neighbour runs added builds I did not count. I touched no other worker's container.

REFUSED

## Re-check of a40ed397 (the cure)

Door 4563 again (Opus 5.5, xhigh), at the coordinator's request, re-checking maker 4567's cure. I spawned no agents. I read the maker's report whole, including "A concern for the door".
- **Worktree.** `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4563-recheck`, detached at the tip. It was removed at the end (`git worktree remove`, exit 0).
- **Container.** `spine-intake-test-pg-4563`. Afterwards `docker ps -a` shows no `pg-4563`.
- **Scratch.** `/private/tmp/claude-501/-Users-deepankerseth/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4563r/`.
- **Time.** 2026-09-25T18:13:11Z to about 2026-09-25T18:36:24Z (both from `date -u`).

### The tip

- **Refs.** `ls-remote` gives `a40ed397fa7f84275546de8c53dd8fcdc7982155 refs/heads/claude/rls-probe-4567`. `main` is still `96a6c05129f7…`; I read both refs at the start and again near the end.
- **Ancestry.**
  - `a40ed397~1` is `8bc3e5fb062b…`: the same commit object as before, so the same tree `6bd7d89f…`.
  - `a40ed397~2` is `96a6c051…`, and `rev-list --count 96a6c051..a40ed397` = 2.
- **Diff.**
  - `diff --numstat 8bc3e5fb a40ed397` gives `68 10 packages/spine/tests/test_rls_probe.py` and nothing else.
  - Against `main`, it gives `2 1 ARCHITECTURE_MAP.md` and `304 0 packages/spine/tests/test_rls_probe.py`.
  - The module's sha256 at the tip begins `31ce0de9b07aa090`. There is no migration and no product file.

### (1) P8, and the relabel check as written

- **P8 on the new bytes is red.** This was a process run on a fresh database, using the module's own `unittest.main`:
  - `test_EVERY_POLICY_hides_tenant_As_row_from_B_and_REFUSES_Bs_write ... FAIL`
  - `+ {} : row-level security does not isolate tenants for spine_app: {'spine.reports': ['tenant B RELABELLED a row to tenant A (1)']}`
  - `Ran 4 tests in 21.694s` / `FAILED (failures=1)`. The other three tests were ok.
  - In-transaction (T1), the run names the same defect.
- **No table is left unprobed by the relabel today.**
  - The relabel runs only under `if update:`, which is spine_app's table-level UPDATE. At the tip: `RLS tables 54; table-level UPDATE 54; DELETE 2; column UPDATE on tenant_id 54`.
  - `clean probe: 54 RLS tables; empty 54; not probed 0 {}`
  - `relabel sweep: 54 tables planted FOR UPDATE ... WITH CHECK (true); probe returns exactly ['tenant B RELABELLED a row to tenant A (1)']: 54; otherwise 0 []`. The maker's 54 of 54 holds.
  - The gap that remains is latent. A column-level `UPDATE (tenant_id)` grant skips the table without naming it (T14, A8).
- **The NotProbed branches fire, and they fail closed.**
  - *B cannot seed its own row.* T6 names `'spine.cards': 'tenant B could not seed its own row: new row violates row-level security policy for table "cards"'`, and T8 names `spine.door_nopol` the same way. Both are red, as they were at 8bc3e5fb. The message now comes from B's seed, which runs first, instead of from A's.
  - *B's UPDATE reaches not even its own row.* I drove this on `spine.reports`, with the ALL policy replaced by a FOR SELECT policy and a FOR INSERT policy and no UPDATE policy. Result: `NotProbed: tenant B's UPDATE reached not even its own row, so its refusal would be empty`. That table state is safe, because it admits no UPDATE, so this branch is a named false red (A10).
  - *A relabel that fails for a reason other than row security is a defect.* In the open sweep in (2), three tables are named on this branch. They are red, and for the right reason.
- **The rollback ordering keeps the reach check honest.**
  - B's row lives only in a savepoint that is rolled back before A's row is seeded.
  - If B's row survived, the clean reach UPDATE would touch it and fail on WITH CHECK, and the reach check counts any failure as REACHED. Every table would then be red. Measured instead: clean, 54 of 54 empty.
  - Under P1 (`USING (true)`) the reach check names `tenant B's UPDATE REACHED rows not its own (1)`. That is one row, A's; B's row would have made it 2. T4 names UPDATE (1) and DELETE (1).
  - The maker placed the check before A's row instead of after the reach check. The unique-key collisions the maker measured are what my B1 placement would have produced, and the rollback meets B1's purpose. The deviation is sound.
- **The maker's concern, measured (A7).** The relabel runs before A's row exists, so it cannot see a WITH CHECK that admits a row only into a tenant that already has rows.
  - T13 is a FOR UPDATE policy whose WITH CHECK calls a SECURITY DEFINER function asking exactly that. The module gives ok ×4. With A's row present, the demo gives `B relabelled 1 own row(s) into A; A now reads 2 row(s)`.
  - The INSERT check has had the same blind spot since 8bc3e5fb. T13b uses the same function in a FOR INSERT policy: ok ×4, and the demo gives `B inserted 1 row(s) carrying A's id; A now reads 2 row(s)`.
  - Neither exists today, and both are ceilings, not defects. The `pg_policies` md5 is `01385f8c…`, as in the first door's census, and every one of the 55 live policies is row-local.

### (2) The first table, re-driven on the new bytes

**Method.**
- P-rows are process runs, as before: the plant is appended to `db_util.MIGRATIONS` in memory, a fresh database is built, and the module's own `unittest.main` runs.
- T-rows run the module's four test methods one at a time, in a rolled-back transaction, on one database (`tx.py`).
- T0, the control with no sabotage: ok ×4.

| id | at 8bc3e5fb | at a40ed397 | what the new bytes name |
|---|---|---|---|
| P1 `USING (true)`, work_orders | FAILED (failures=1) | FAILED (failures=1), 21.344s | WROTE, **RELABELLED (1)**, READS, no-context READS, UPDATE REACHED (1) |
| P2 `WITH CHECK (true)`, memberships | FAILED (failures=1) | FAILED (failures=1), 22.711s | WROTE, **RELABELLED (1)** |
| P3 RLS disabled, approvals | FAILED (failures=2) | FAILED (failures=2), 23.121s | `its table has no RLS`; the globals test names `spine.approvals` |
| P4 BYPASSRLS | FAILED (failures=2) | FAILED (failures=3), 18.649s | `(False, True) != (False, False)`; both bite controls red, one naming `intake_meta.content_keys leaks before the sabotage` |
| P5 policy TO spine_routing_reader, cards | FAILED (failures=1) | FAILED (failures=1), 22.710s | `it binds ['spine_routing_reader'], not spine_app` |
| P6 policy USING reads a second setting, outbox | OK | **OK**, 21.308s | nothing: a named ceiling (A1) |
| P7 fresh table without RLS | FAILED (failures=1) | FAILED (failures=1), 21.539s | the globals test names `spine.door_fresh_ledger` |
| P8 UPDATE-scoped `WITH CHECK (true)`, reports | OK | **FAILED (failures=1)**, 21.694s | `['tenant B RELABELLED a row to tenant A (1)']` |
| T1 (= P8) | ok ×3 | **RED** | the same as P8 |
| T2 NO FORCE, reports | ok | ok ×4 | not a leak: the owner is postgres |
| T3 owner spine_app, FORCE kept | ok | ok ×4 | not a leak: FORCE binds the owner |
| T4 owner spine_app, NO FORCE | RED | RED | WROTE, RELABELLED (1), READS, no-context READS, UPDATE REACHED (1), DELETE REACHED (1) |
| T5 anchor prefers `app.door_as` | ok | ok ×4 | nothing: a named ceiling (A1) |
| T6 tenant policy TO spine_routing_reader, cards | RED | RED | binds another role; B could not seed its own row |
| T7 new schema, table without RLS | RED | RED | the globals test names `reporting.door_index` |
| T8 RLS, no policy | RED | RED | B could not seed its own row |
| T9 global episodes narrowed to false | ok | ok ×4 | nothing: a named ceiling (A2) |
| T10 second permissive SELECT TO spine_app | RED | RED | READS, no-context READS |
| T11 WITH CHECK reads a second setting, notices | ok | ok ×4 | nothing: a named ceiling (A1) |
| T12 `numeric NOT NULL` | RED | RED | `FILL lacks` |
| T13 (new) UPDATE WITH CHECK admits a row into any tenant that has rows | — | ok ×4 | nothing; a real relabel in its demo (A7) |
| T13b (new) the same, as a FOR INSERT policy | — | ok ×4 | nothing; a real insert carrying A's id (A7) |
| T14 (new) `UPDATE (tenant_id)` column grant only, plus P8 | — | ok ×4 | nothing; demo `has_table_privilege … UPDATE False, has_column_privilege tenant_id UPDATE True; B relabelled 1 own row(s)` (A8) |
| T15 (new) anchor falls back to a fixed tenant X when none is set | — | ok ×4 | nothing; demo `no tenant context reads 1 of tenant X's rows` and `no tenant context INSERTED a row carrying tenant X's id` (A7) |

- **Now refused:** P1–P5, P7, P8, T1, T4, T6, T7, T8, T10 and T12. P8 and T1 are the two that flipped.
- **Still passing:** P6, T2, T3, T5, T9 and T11.
  - T2 and T3 are not leaks.
  - P6, T5 and T11 (a second setting) and T9 (the global episodes) are ceilings the ponytail now names.
  - None of these contradicts the failure modes as now worded.
- **Every policy opened alone** (`USING (true) WITH CHECK (true)`, one at a time): all 55 of 55 are red, each naming READS and WROTE.
  - 52 also name RELABELLED.
  - The other 3 (`spine.graph_nodes`, `spine.graph_releases`, `spine.tenants`) name the relabel as failed, but not on row security. The cause is a foreign key from another table, or `tenants_pkey`: once USING is `true`, the WHERE-less UPDATE also reaches the rows the migrations seed.
- **Residue on the same database, before and after the whole in-transaction run.** Every item was the same:
  - CHECK + FK constraints: 258
  - triggers: `A` 405 / `O` 40
  - `pg_policies` md5: `01385f8c…`
  - spine_app: `(False, False)`
  - RLS tables: 54
  - anchor definition md5: `230e822a…`

### (3) A1, A2 and A4 as taken into the docstring

- **A1: true as far as it goes.**
  - P6, T5 and T11 stay green, as it says.
  - Its line ranges are right at the tip: 353 is `anchor = psql(` and 382 is the anchor check's `return 1`; 416 is `quals = psql(` and 450 is the expression check's `return 1`.
  - It does not reach T13, T13b or T15. Each is a real leak and each stays green (A7).
- **A2: true.**
  - T9 is green.
  - The fresh database holds 0 tenant-NULL episodes, and `_insert` always passes A or B, never NULL.
  - `global_episodes_visible` is `ALL`, PERMISSIVE, `{public}`.
- **A4: true.**
  - Every table is owned by `postgres`: the first door's census, and the branch adds no migration.
  - T2 is green (the flag is inert), T3 is green (FORCE binds the owner), and T4 is red with all six defects.
  - The text lint's name is right: `test_migrations.py:1821 def test_rls_law_every_table`.

### (4) The revised ledger rows

- **R-ALL.tenancy, the capability clause.**
  - Each clause is what the EVERY_POLICY test checks, and each holds today on all 54 tables (clean 54 of 54).
  - "54 tables and 55 policies at 96a6c051" is right: the live database has 55 (table, policy) pairs over 54 tables.
  - It needs two precisions (A9).
- **R-ALL.tenancy, the mechanism.** The 18 files are exactly the files that create the 55 live policies.
  - My own derivation (`policymap.py`) takes every `CREATE POLICY` and drops those whose table a later migration drops (0048 → `spine.assignments`, dropped by 0049; 0069 → `spine.deliveries`, dropped by 0070). That leaves 57 − 2 = 55, in the same 18 files.
  - Its 55 pairs equal the live `pg_policies` pair for pair: `live pairs 55 | text pairs 55 | equal True`.
  - No migration uses `ALTER POLICY` or `DROP POLICY`, and `create policy` appears 57 times in any case and position. The maker's DO-block caveat therefore has nothing under it.
  - The list omits the live anchor. `spine.current_tenant()` is created in 0001, but it is replaced in `0009_anchor_resolution.sql` (lines 46–51: `SELECT nullif(pg_catalog.current_setting('app.tenant_id', true), '')::pg_catalog.uuid`, then `SET search_path = pg_catalog`), which is not in the list (A9).
- **Witness and state.** The EVERY_POLICY test's class and name exist at the tip, and GREEN stays GREEN. Rule 13 is met by the green-run line in (5). The rows need this report tracked in the tree before they land.
- **R-ALL.roles.** True for spine_app: it is the probe's first assertion, and P4 is red. The capability says every application role; the base witness carries the others.
- **The globals test.** I would add it to R-ALL.tenancy, with the maker's clause. "Every table with row-level security" is only as wide as the set of tables that have it, and P7 and T7 are this test's teeth. The choice is the orchestrator's.

### (5) Isolation, time, walls

- Green run at tip a40ed397: `packages.spine.tests.test_rls_probe` Ran 4 tests in 24.457s OK
  - `real 24.86`, exit 0.
- One process at tip a40ed397 (test_tenancy_guard then test_migrations then test_rls_probe): Ran 25 tests in 45.963s OK
  - `real 46.20`, exit 0. 25 = 11 + 10 + 4.
- **Build time.** `start_db` alone (the container plus 125 migrations) took 21.2 s, so the module's time is still almost all the build.
- **`check_landing --base 96a6c051 --head a40ed397`** exited 0:
  - `2 commit(s)  2 path(s)`
  - `sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`
  - `trailers: ✓ 2 commit(s)`
  - `person-data: ✓ clean over 306 added line(s) in 2 file(s)`
  - `check_landing: ✓ all five checks clean`
- **`tools/archmap.py --check`:** `byte-equal to regeneration`, exit 0.
- **The plant is in no commit.**
  - There is no `0126*` path at the tip; the highest migration is `0125_the_return_reads_a_notices_seals_by_its_id.sql`.
  - `git log --all -- 'db/migrations/0126*'` finds 0 commits.
  - No object path on any ref names a plant (`0126_rls_probe`, `p8.sql`, `/sab/`, `P8_update`): 0.
  - `git grep door_upd` at the tip finds 0 files.
  - `git log --all -S door_upd` finds 3 commits: `43100ddd`, `2f494d79` and `6b52bbad`. All three are record commits on `claude/checkpoint-continuation-20260923`, and they quote the plant as text in this door's report and in the maker's brief and report. None is SQL that a migration runs.
- **`git status --porcelain --untracked-files=all`** in the worktree: 0 lines. The only other entries are ignored `__pycache__/` directories.

### BLOCKING

None. B1 is cured:
- P8 is red and names the relabel.
- The relabel bites on 54 of 54 tables.
- The module's own fourth test holds it.
- The reach check stays honest.

### Advisory

- **A7. The probe cannot see an opening that depends on rows or tenants it never creates.** Name this in the ponytail, and tighten failure mode 3's parenthetical.
  - **What passes.** T13 and T13b (a WITH CHECK that admits rows into any tenant that already has rows) and T15 (an anchor that falls back to a fixed tenant) are real leaks, and all three stay green.
  - **Why they are not defects.** None exists today:
    - every live policy is row-local;
    - the live anchor is 0009's, which has no fallback;
    - db-apply refuses all three: the expression pin (416–450), the anchor pin (353–382), and its check against SECURITY DEFINER in `spine` (from 383). I read these and did not run them.
  - **Why not move the relabel.** Moving it after A's seed would catch T13, but it would bring back the key collisions the maker measured. Naming the ceiling is the proportionate cure.
  - **Suggested wording, the ponytail.** Extend the A1 sentence with "…or that opens only for rows or tenants the probe never creates (another tenant's existing rows, a fixed fallback tenant), stays green here".
  - **Suggested wording, failure mode 3.** Write its parenthetical as "`WITH CHECK (true)` on the ALL policy or on a second policy scoped to INSERT or to UPDATE". T13 and T13b are second policies scoped to UPDATE and to INSERT that pass, so the current wording can be read as claiming them.
  - **Optional.** A two-line direct anchor check would close T15 in the module itself: with no tenant set, `spine.current_tenant()` is NULL; with B set, it is B.
- **A8. The relabel, like the older reach check, is gated on table-level UPDATE.**
  - **The case (T14).** With UPDATE granted only on the `tenant_id` column and the P8 plant in place, the table is skipped without being named, and B's relabel succeeds.
  - **Why it is advisory.**
    - No table is in that state today: 54 of 54 hold table-level UPDATE.
    - db-apply's expression pin refuses the P8 half.
    - This is the latent case of the gating my first report called "skips nothing today".
  - **The cure.** Gate the relabel on `has_column_privilege(ROLE, table, 'tenant_id', 'UPDATE')`, and the reach check on `has_any_column_privilege(ROLE, table, 'UPDATE')`. Each is one line.
- **A9. The ledger rows: precisions to make before merging the deltas.**
  - Add "where UPDATE is granted (all 54 today)" to the relabel clause. This mirrors the docstring and A8.
  - Add `migration:0009_anchor_resolution.sql`, the live anchor, to R-ALL.tenancy's mechanism.
  - The INSERT and relabel clauses are witnessed with A holding no row in the table. That equals "with A's rows present" today only because every live policy is row-local (A7). The capability as stated is true today.
- **A10. Failure mode 4 does not list the new not-probed reason.** "B's UPDATE reached not even its own row" fires only on a table that admits no UPDATE at all, which is safe, so the red there is a named false red. One clause in failure mode 4 would say so.
- **Unchanged from the first report.**
  - A5 is as it was: a40ed397 adds no module, so the partition is 8bc3e5fb's.
  - A6: the new commit uses the brief's trailer spelling (`Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`), while 8bc3e5fb's `(1M context)` spelling is carried unchanged. `check_landing` passes both.

### Could not verify

- **db-apply's refusals.** I did not run db-apply, so I have not seen it refuse P6, T5, T11, T13, T13b or T15, or T14's policy half. I read the pins (apply_harness.py:353–384, 416–450).
- **CI.** I did not measure the time on CI's runner or run CI's Python 3.12. Every timing here is local: macOS, Docker, Python 3.14.3.
- **Signal condition S2.** I ran no E\* test on P8.
- **The one-process run's builds.** I did not establish whether `test_tenancy_guard` builds its own database there, so the build count in Cost leaves it out.

### Cost

- **Agents spawned:** 0.
- **Tool uses:** about 28.
- **Tokens:** about 27k. This is read from the harness's remaining-token counter: 14,803,108 at the start of the re-check and 14,776,314 before writing. It is a context measure, not a billing measure, and the counter moved lazily; it stayed at 14,803,108 across many calls.
- **Wall time:** 2026-09-25T18:13:11Z to about 2026-09-25T18:36:24Z.
- **Docker:** 12 builds started by my own commands:
  - 1 module-alone run;
  - 8 P-runs;
  - 1 in-transaction run;
  - 1 catalog comparison;
  - 1 NotProbed-branch run.

  The one-process run adds at least the probe's own build. All builds used only my container name, and I touched no other worker's container.

SAFE
