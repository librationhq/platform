*Landed copy: 4 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# MAKER 4558: the per-table RLS probe (report)

Worker id 4558. Branch `claude/rls-probe-4558`. Worktree `~/Work/.libration-platform-worktrees/rls-probe-4558`. Container `spine-intake-test-pg-4558` (port 10059). Started 2026-09-25T17:03:09Z and finished 2026-09-25T17:24:43Z (both from `date -u`). I spawned no agents.

## The tip

- `git rev-parse origin/main` after fetch: `96a6c05129f70a03cc4f224ec58ea096cd113305`.
- Worktree: `git -C "~/Work/Libration AI Platform" worktree add -b claude/rls-probe-4558 ~/Work/.libration-platform-worktrees/rls-probe-4558 96a6c05129f70a03cc4f224ec58ea096cd113305`. I gave the sha where the brief said `origin/main`; it is the same commit. Result line: `HEAD is now at 96a6c051 evidence: journey 2's door (4552), the maker's report, the J-2 ledger rows, the log line`.
- **Branch sha pushed:** `8bc3e5fb062b614d3c93378d5e9cd0186e438258`. `git ls-remote origin refs/heads/claude/rls-probe-4558` returns `8bc3e5fb062b614d3c93378d5e9cd0186e438258	refs/heads/claude/rls-probe-4558`.

## The unit

### Files changed (`git diff --numstat origin/main HEAD`)

| file | added / removed | lines at HEAD | sha256 (first 16 hex, at HEAD) |
|---|---|---|---|
| `packages/spine/tests/test_rls_probe.py` (new) | 246 / 0 | 246 | `e80096587338b91b` |
| `ARCHITECTURE_MAP.md` (regenerated) | 2 / 1 | 1421 | `7c1b852ce5a70716` (base: `9600063b40baf522`) |

`ARCHITECTURE_MAP.md` has exactly two changes, both produced by `python3 tools/archmap.py`. Line 838 goes from `**135 files** … 129 match test*.py` to `**136 files** … 130 match test*.py`, and the line `` - `test_rls_probe.py` `` is added after line 940. I made no migration and no product change, and I touched no sealed path.

### How the module works

Everything below happens in `RowLevelSecurityProbe` at run time:

1. **Setup.** `setUpClass` calls `db_util.start_db()`, the same fixture that `test_tenancy_guard` uses. I added no new mechanism. It then reads every table in every non-system schema from `pg_class` (relkind `r`/`p`) along with `relrowsecurity`. It also reads every policy from `pg_policies`. None of these lists is typed into the module.
2. **The role.** The module probes as `spine_app` and reaches it with `SET LOCAL ROLE`. This is the role 0116 creates for the application: `0116_the_role_that_rls_binds.sql:38` reads `CREATE ROLE spine_app NOLOGIN NOSUPERUSER NOBYPASSRLS`. **The brief says "spine_app has BYPASSRLS per 0116". That is not what the file says: 0116 makes it NOBYPASSRLS.** Because `spine_app` already has the properties a probe role needs, I created no probe role. Probing `spine_app` itself also means a migration that flips it to BYPASSRLS turns the module red. The test asserts `(rolsuper, rolbypassrls) == (False, False)` from `pg_roles`, which also witnesses 0116:38 (4539's U6: "No unit test reads `spine_app.rolbypassrls`").
3. **`probe(conn, table)`, one rolled-back transaction per table.**
   - It checks that `spine_app` holds SELECT and INSERT on the table. If it does not, the table is recorded as not probed.
   - It lifts the table's CHECK and FOREIGN KEY constraints by dropping them, and runs `DISABLE TRIGGER USER`. The foreign keys have to be dropped: they cannot be disabled because 0035's event trigger `graph_ri_stays_always` (with 0047's predicate) puts every internal trigger back to ALWAYS after any DDL. I measured this: after `DISABLE TRIGGER ALL`, the RI triggers still read `tgenabled = A`.
   - It builds one INSERT that fills every NOT NULL column without a default by its type (the `FILL` map covers nine types). A column type the map does not cover makes the table not probed.
   - **As tenant B, before tenant A's row exists,** it inserts a row carrying A's id. Row-level security must refuse this, and the message must contain `row-level security`. Any other outcome is a defect.
   - **As A,** it seeds the row. It then requires that A reads exactly 1 row back. This is the guard against an empty witness.
   - **As B, and with no tenant context,** it counts rows `WHERE tenant_id = A`. The count must be 0.
   - **As B,** it runs `UPDATE t SET tenant_id = A` with no WHERE, and `DELETE FROM t` where DELETE is granted (the two `intake_meta` tables). Each must reach 0 rows.
4. **The three tests.**
   - `test_the_TABLES_WITHOUT_RLS_are_exactly_the_DOCUMENTED_GLOBALS`: the tables without RLS must equal `test_migrations.GLOBAL_TABLES`, which is imported rather than copied. A documented global that goes missing also turns this red, so the enumeration cannot be blind unnoticed.
   - `test_EVERY_POLICY_hides_tenant_As_row_from_B_and_REFUSES_Bs_write`: the role assertion, then `probe` on every RLS table. Three things are red: any defect; any table or policy the probe cannot reach (a policy that binds a role other than `public` or `spine_app`, or a policy on a table without RLS); any table that is not probed. All of these land in a single `not_probed` dictionary, which must be `{}`.
   - `test_the_probe_BITES_on_a_policy_opened_to_USING_true`: the in-module control under PR-17. It takes the first `cmd = 'ALL'` policy, which is `intake_meta.content_keys` / `tenant_isolation`, and checks the probe finds it clean. It then opens that policy with `USING (true) WITH CHECK (true)` inside a rolled-back transaction and requires the probe to report both the read defect and the write defect.

### Failure modes, written before the code

The module docstring lists them:

1. `spine_app` gains SUPERUSER or BYPASSRLS.
2. A policy's read rule opens: `USING (true)`, a second permissive policy, RLS disabled, or an anchor that answers other than the session's tenant.
3. A policy's write rule opens: `WITH CHECK (true)`, or B's UPDATE or DELETE reaches rows.
4. The probe proves nothing: A cannot read its own row, a table cannot be seeded, or a policy binds another role. Each of these is named and red.
5. A table without RLS that is not documented.

Deliberate ceilings are marked `ponytail:` in the module: FORCE is not probed, an anchor that widens only for a session that asks it to is not probed, views are out of scope, and `FILL` covers nine types.

## Evidence

Every command below ran with `SPINE_TEST_WORKER=4558 PYTHONPATH=<worktree>`. I copied the result lines from the capture files in `<scratchpad>/4558/`.

### 1. The module is green

`python3 -m unittest packages.spine.tests.test_rls_probe`:
- run2: `Ran 3 tests in 16.006s` / `OK` (`real 16.15`)
- final: `Ran 3 tests in 20.487s` / `OK` (`real 20.92`)
- run1 was the first attempt: `Ran 3 tests in 17.660s` / `FAILED (failures=1)`. At that point `DISABLE TRIGGER ALL` was being undone by 0035's event trigger, so every table reported `tenant A could not seed its row: … violates foreign key constraint "…_tenant_id_fkey"` and was named not probed. The not-probed guard behaved as designed. The cure was to drop the foreign keys instead of disabling them.

### 2. What it covered, enumerated

Source: `sweep.py` in scratch, output `sweep2.txt`, which runs the module's own `_tables`/`probe` over a fresh `start_db()`. Result lines:
- `tables in non-system schemas: 68; RLS: 54; without RLS: 14`
- `policies: 55`
- `clean tables with a defect or not probed: 0`
- `policies opened to USING (true) WITH CHECK (true): 55; probe red on read AND write: 55; missed: 0`

The 54 RLS tables were probed, and each printed `isolates` (`grep -c '^  clean .*: isolates$'` → `54`): intake_meta.content_keys, intake_meta.report_meta, spine.ai_prose, spine.ai_runs, spine.anchor_supersessions, spine.appeals, spine.approval_tokens, spine.approvals, spine.assertion_ratifications, spine.assignment_states, spine.audiences, spine.card_merkle, spine.cards, spine.chain_state, spine.channel_suppressions, spine.checkpoints, spine.coherence_tasks, spine.declared_dependencies, spine.dek_registry, spine.delivery_projections, spine.derivation_rules, spine.endpoint_suppressions, spine.escalation_tasks, spine.event_staging, spine.events, spine.graph_edges, spine.graph_nodes, spine.graph_releases, spine.impact_deltas, spine.impact_snapshots, spine.intake_overflow, spine.legal_holds, spine.member_contacts, spine.memberships, spine.notices, spine.oncall_contacts, spine.operators, spine.outbox, spine.pages, spine.pipeline_claims, spine.report_media, spine.reports, spine.restore_reach_tasks, spine.retention_clocks, spine.retention_pauses, spine.routing_records, spine.send_freeze_episodes, spine.staging_quarantine, spine.tenant_send_freeze, spine.tenants, spine.witness_acks, spine.work_orders, spine.workorder_create_leases, spine.workorder_projections.

The 55 policies split as 54 + 1 = 55:
- 54 `tenant_isolation` policies, one per RLS table, all ALL / PERMISSIVE / `{public}` (`grep -c 'policy tenant_isolation (ALL, PERMISSIVE'` → `54`). 53 of them have `with_check` NULL. The one on `spine.send_freeze_episodes` has an explicit `WITH CHECK`, per the survey's policy Counter.
- 1 `global_episodes_visible` on `spine.send_freeze_episodes`, with USING and WITH CHECK both `(tenant_id IS NULL)`.

The 14 tables without RLS equal `test_migrations.GLOBAL_TABLES`: spine.ai_model_prices, ai_model_routing, event_literals, notice_templates, ontology_types, provider_health, releases, schema_migrations, send_classes, send_policy, taxonomy_leaves, taxonomy_vocab, verification_map, verification_params.

### 3. Red first: the module against throwaway sabotages

Each sabotage was one line in a throwaway `db/migrations/0126_rls_probe_sabotage.sql`, which was removed after every run.

- **R1, the brief's sabotage:** `ALTER POLICY tenant_isolation ON spine.reports USING (true);`
  - `Ran 3 tests in 18.164s` / `FAILED (failures=1)`
  - `FAIL: test_EVERY_POLICY_hides_tenant_As_row_from_B_and_REFUSES_Bs_write`
  - `… : row-level security does not isolate tenants for spine_app: {'spine.reports': ["tenant B WROTE a row carrying tenant A's id", "tenant B READS tenant A's row", "no tenant context READS tenant A's row", "tenant B's UPDATE REACHED rows not its own (1)"]}`
  - Restoring the policy (removing the file) gives the green final run in §1.
- **R2:** `CREATE POLICY leak ON spine.reports TO spine_console_reader USING (true);`
  - `FAILED (failures=1)`: `not probed, so not witnessed: … {'spine.reports policy leak': "it binds ['spine_console_reader'], not spine_app"}`
- **R3:** `ALTER ROLE spine_app BYPASSRLS;`
  - `FAILED (failures=2)`: `Tuples differ: (False, True) != (False, False) : spine_app is a superuser or BYPASSRLS, so no policy binds the application role (0116)`. The bite control also went red on its pre-sabotage clean check.
- **R4:** `ALTER TABLE spine.notices DISABLE ROW LEVEL SECURITY;`
  - `FAILED (failures=2)`: `'spine.notices' : a table without row-level security that is not a documented global table …` and `{'spine.notices policy tenant_isolation': 'its table has no RLS'}`.

**The plant, named at the coordinator's request.** The throwaway migration file held the four statements above, one per run. The R3 run held `ALTER ROLE spine_app BYPASSRLS;`. What it proved: the probe goes red when the application role carries BYPASSRLS, with the role assertion failing on `(False, True) != (False, False)`. The file was deleted after each run with `rm -f`. It was never staged, committed or pushed. `ls db/migrations/0126*` → `no matches found`. `git status --porcelain --untracked-files=all` before the commit printed only `?? packages/spine/tests/test_rls_probe.py`, and after the commit it prints nothing. I made no further plant in the migrations directory.

### 4. Every assertion class bites

Source: `classes.py` in scratch, output `classes.txt`. Every sabotage below ran in a rolled-back transaction, and I recorded what the module's own `probe()` returned for the table:

- `write-only WITH CHECK (true): 54 tenant_isolation policies; exactly the named defect(s): 54; otherwise: 0`
- `read-only USING (true), WITH CHECK kept: 54 …; exactly the named defect(s): 54; otherwise: 0`
- `RLS disabled: 54 …; exactly the named defect(s): 54; otherwise: 0`
- On `spine.reports` unless noted:
  - BYPASSRLS → read, no-context, write and UPDATE defects.
  - Anchor answers a constant tenant → the same four.
  - Anchor answers NULL → `NOT PROBED: tenant A could not seed its row`.
  - Second permissive `FOR SELECT USING (true)` → read and no-context.
  - `FOR INSERT WITH CHECK (true)` → `tenant B WROTE`.
  - `FOR UPDATE USING (true)` → `tenant B's UPDATE REACHED rows not its own (1)`.
  - On `intake_meta.content_keys`, `FOR DELETE USING (true)` → `tenant B's DELETE REACHED rows not its own (1)`.
  - Policy dropped → not probed.
  - INSERT revoked from `spine_app` → `NOT PROBED: spine_app holds no INSERT on it`.
- **Two cases that `probe()` passes:**
  - A policy `TO spine_console_reader` returns `isolates (green)` from `probe()`. The test still refuses it through the roles check (R2 above).
  - An anchor widened only for a session that sets `app.override` returns `isolates (green)`. This is a named ceiling (see open concerns).

### 5. The other modules the brief allows are green

- `test_tenancy_guard`: `Ran 11 tests in 19.591s` / `OK`
- `test_migrations`: `Ran 10 tests in 0.353s` / `OK`
- `test_suite_integrity`: `Ran 6 tests in 29.191s` / `OK`

This includes `test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE`: the new class calls `start_db()`.

### 6. The sweep's discovery and partition

Source: `partition.py` in scratch, which imports the sealed `evals/statespec_shards.py` read-only:
- `discover() at worktree: 130 modules; base listing: 129`
- `added: ['test_rls_probe'] removed: []`
- `check_complete(new): complete`
- `new module's shard: 1`
- `base modules whose shard changed (round-robin re-deal after the insertion): 33`
- `shard sizes base: [22, 22, 22, 21, 21, 21] new: [22, 22, 22, 22, 21, 21]`

Discovery changes by the new module only. The partition rule is unchanged: it is sealed and I did not touch it. However, its alphabetical round-robin deals every module after the insertion point one place on, so 33 existing modules change shard. By construction, any new test module does this. I state it so that "unchanged but for the new module" is not read as "no module moved".

### 7. Time budget

- The module takes `Ran 3 tests in` 16.006 s to 20.487 s across the seven runs above.
- The container build alone took 16.6 s and 14.8 s (`up.py`: `up spine-intake-test-pg-4558 10059 16.6 s`, then `… 14.8 s`).
- The row cap is `run_evals.py:267` `timeout=1800`.
- The doctrine §8.1 CI baseline, copied: `step mean per shard 611.6 / 661.2 / 524.1 / 543.5 / 548.1 / 569.0 s; max 663 / 733 / 606 / 645 / 615 / 696 s`. The largest shard max, 733 s, plus one module of about 21 s is still far under 1800 s.
- **Not established:** the module's time on CI's runner, and the per-shard CI runtime after the re-deal. All of my timings are local (macOS arm64, Docker 29.8.0, `pgvector/pgvector:pg18`, PostgreSQL 18.6).

### 8. `tools/archmap.py --check`

- Before regeneration: exit 1, `committed: **135 files** … generated: **136 files**`.
- After `python3 tools/archmap.py > ARCHITECTURE_MAP.md` (generated to scratch first, diffed, then copied in): `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `exit=0`.

### 9. check_landing and the push

I gated the push on the checker's exit status with `if`, not through a pipe:
- `if python3 <worktree>/evals/check_landing.py --base origin/main --head HEAD > …; then … git -C <worktree> push -u origin claude/rls-probe-4558 …; fi`
- `check_landing exit=0`, then `push exit=0`
- Checker lines:
  - `sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`
  - `append-only: ✓ 2 path(s) checked`
  - `trailers: ✓ 1 commit(s)`
  - `digests: ✓ 0 claim(s) added`
  - `person-data: ✓ clean over 248 added line(s) in 2 file(s)`
  - `check_landing: ✓ all five checks clean`

The commit's trailers, as `git log -1 --format=%(trailers)` prints them:
```
Landing-Basis: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 96a6c051
Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01TayfHYr8WPeTGUg6qGAN8N
```
`exchange/RULINGS_2026-09-25.md` exists at the tip (`git cat-file -e` exit 0).

### 10. Cleanup

- `docker ps -a` shows no container matching 4558: `tearDownClass`'s `stop_db()` and the scripts' `stop_db()` removed each one, with `-v`.
- The worktree is clean at `8bc3e5fb`.
- Scratch files are only under `<scratchpad>/4558/`: `up.py`, `survey.py`, `sweep.py`, `classes.py`, `partition.py`, `commit-msg.txt` and the run captures.

## What the brief asked that I did not do, and why

1. **Seeding through the product's own write path, where one exists.** I did not do this. Every table is seeded by SQL under `spine_app` holding tenant A's context, with the table's CHECKs, foreign keys and user triggers lifted inside the probe's rolled-back transaction. My reasons:
   - The object under test is the policy, and those constraints decide whether a row may exist, never who may see it.
   - Product write paths would bind the probe to the whole loop.
   - A generic seed is what keeps "a new table is probed the day it lands" true.
   The module docstring says this.
2. **Creating a probe role.** I did not create one. `spine_app` already has NOSUPERUSER and NOBYPASSRLS (0116:38), and probing it is stronger than probing a test-only role, as R3 shows.
3. **FORCE ROW LEVEL SECURITY is not probed live.** FORCE binds only a table's owner, and every probed table is owned by `postgres`, a superuser who bypasses RLS regardless. The text lint and db-apply §3 hold FORCE. This is marked `ponytail:` in the module.
4. **The commit trailer.** The brief gave `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. I wrote `Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>`. That is the attribution line my harness instructs, and the maker commits on main already carry it (for example `f2c00a6e` and `fe0aba24`). `check_landing` reads the key, not the value, and passed. If the orchestrator wants the exact brief spelling, that is a re-cut, not an amend.
5. **Signal condition S2 (no E\* test refuses the sabotage).** I did not re-measure it, because I ran only the modules the brief allows. It rests on the investigators' own words.
   - 4538, R5: "no unittest anywhere catches a tenant policy opened to `USING (true)` on those 44 tables".
   - 4539, §3: "Every DB test connects as `postgres` (superuser, BYPASSRLS), and no product path switches to `spine_app`. A policy relaxed to `true` is visible only to `db/apply_harness.py` §3b".
   - 4539 also lists under could-not-verify that the db-apply harness itself was not run, so "whether it actually refuses each of those σ is **not established**". That hedge stands as theirs.
6. **Ledger rows.** Per the brief, I did not edit `exchange/CAPABILITY_LEDGER.md` or its ids file. The proposed rows are below.

## Proposed ledger rows (text only; no state move)

- **R-ALL.tenancy** (state stays GREEN). The witness column gains `tests/test_rls_probe.py::RowLevelSecurityProbe::test_EVERY_POLICY_hides_tenant_As_row_from_B_and_REFUSES_Bs_write`. The capability could add: "…and, as the application role `spine_app`, every row-level-security policy hides one tenant's row from another tenant and from a session with no tenant, and refuses a write carrying another tenant's id (54 tables, 55 policies at `96a6c051`, enumerated at run time)". The evidence column gains this unit's door report once one exists.
- **R-ALL.roles** (state stays GREEN). The witness column gains the same test; its first assertion reads `spine_app`'s `rolsuper`/`rolbypassrls` against migration `0116_the_role_that_rls_binds.sql`. It also gains `tests/test_rls_probe.py::RowLevelSecurityProbe::test_the_TABLES_WITHOUT_RLS_are_exactly_the_DOCUMENTED_GLOBALS` if the orchestrator reads the exemption set as a roles question. The evidence column gets the door report.
- **Order matters.** Under rule 13 of `test_capability_ledger`, a GREEN row's evidence must hold a line naming each witness module beside a green run marker. So these witness additions should land together with, or after, a door report that ran `test_rls_probe` green. Added earlier, they would turn the ledger's own test red. I have not proved any state move.
- Per the doctrine's §5 carve-out, this module witnesses a privacy boundary. Whether it joins the carve-out list is the orchestrator's decision (a dated append), not mine.

## Cost

- Agents spawned: 0.
- Tokens: not measured by me. The harness holds the count.
- Wall clock: 2026-09-25T17:03:09Z to 17:24:43Z.
- Docker: one container name (`spine-intake-test-pg-4558`), rebuilt by every run listed in Evidence and by `up.py` twice. I did not count the builds exactly. No other worker's container was touched.

## Open concerns

1. **The anchor ceiling.** An anchor (`spine.current_tenant()`) redefined to widen only for a session that asks it to (my measurement: coalescing a second setting `app.override`) leaves this module green. The only holder of that case is db-apply §3b's pin on the anchor's body and language, which was not run here.
2. **The global episodes are not probed positively.** The probe asserts isolation only. It does not assert that `global_episodes_visible` keeps tenant-NULL episodes readable by every campus. Opening that policy to `USING (true)` is caught (it is one of the 55 in the sweep). Narrowing it to `false` is a functional regression that this module would not see.
3. **The roles check can over-report.** It names any policy whose roles are not `public` or `spine_app` as not probed, including a hypothetical policy on a group role that `spine_app` inherits. That errs toward red. There is none today.
4. **The partition re-deal** (§6 above) moves 33 modules between shards. The per-shard runtime after the move is not measured.
5. **Seeding lifts constraints.** Constraint lifting takes ACCESS EXCLUSIVE locks on each table inside the probe's own transaction. That is safe only because every test class owns its database. The module inherits the one-process-per-database law and adds nothing to it.
6. **For the door, the maker's disclosure.** A door should re-derive items 1–5 above and the "not established" CI timing before anything else.

## Revert

`git revert 8bc3e5fb062b614d3c93378d5e9cd0186e438258` restores `ARCHITECTURE_MAP.md` and removes the module. The branch is not landed, so until it is, not merging it is the revert.

/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/rls-probe-MAKER-4558.md
