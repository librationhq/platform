# DOOR 4584: the RLS probe's gating and ceilings (maker 4581; prior door 4563)

Door 4584 (Opus 5.5, xhigh). I built none of this unit and spawned no agents.
- **Worktree:** `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4584-rls-gating`, detached at the tip. Removed at the end with `git worktree remove` (exit 0); `worktree list | grep -c door-4584` = 0.
- **Container:** `spine-intake-test-pg-4584` (`SPINE_TEST_WORKER=4584`, port 10085). Every run ended in `stop_db()`. At the end, `docker ps -a --filter name=spine-intake-test-pg-4584` printed 0 lines.
- **Scratch:** `/private/tmp/claude-501/-Users-deepankerseth/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4584/`. It holds `drive.py`/`drive.txt`, `drive2.py`/`drive2.txt`, `colacl.py`/`colacl.txt`, the run captures, and the base module as `base/test_rls_probe_base.py`.
- **Time:** the first `date -u` reading was 2026-09-25T21:43:11Z, a few minutes after I read the brief. The worktree was removed at 21:52:01Z.
- **Read first:** THE_HANDOFF §2, §3, §5 and §8 (including the §8.8 index); TESTING_DOCTRINE §1–§3; maker 4581's report, whole; door 4563's report and its re-check, whole.

## The tip and the bytes

- **The refs at my start.** `git rev-parse origin/main origin/claude/rls-probe-4581` gave `12c32372f789ede7bfac8d35fc22a2e88f0478b7` and `cfde9033ba5ccb8e63b3501416a7e4c6641f64ab`. The tip is one commit, and its parent (`%P`) is `12c32372…`.
- **The diff.** `git diff --stat 12c32372 HEAD` gives `packages/spine/tests/test_rls_probe.py | 65 +++++++++++++++++++++++++---------`, one file, +49/−16. `--name-status` gives only `M packages/spine/tests/test_rls_probe.py`.
- **The module.** It is 337 lines at the tip, sha256 `1a93ecc324ec515a…`. The base is 304 lines, sha256 `31ce0de9b07aa090…`. Both agree with the maker's report.
- **Main moved during my review.** At 21:51Z, `ls-remote` gave `refs/heads/main` = `3978695a7583…`. That is three commits past `12c32372` (the worker-reconnect landing, G-J4-d). They touch 9 paths, and none is the probe; the list is in A2. `refs/heads/claude/rls-probe-4581` is still `cfde9033…`.

## Red first, driven by me (one database, each plant in its own rolled-back transaction)

**Method.**
- `drive.py` builds one fresh database with `start_db()`.
- For each plant it opens `conn.transaction(force_rollback=True)`, plants as `postgres`, and runs the four test methods of the base module (the bytes of `12c32372`) and then the four of the tip module.
- Separately, in a fresh rolled-back transaction, it calls each module's `probe()` directly on the planted table.
- T13, T13b, T14, T15 and P8 are door 4563's SQL, copied from its `4563r/tx.py` (lines 26–27, 58–68). X is the fictional tenant `00000000-0000-4000-8000-0000000000c3`.
- M-rows are my own plants.
- Command: `SPINE_TEST_WORKER=4584 /usr/bin/time -p python3 <scratch>/drive.py > drive.txt 2>&1`, which returned `exit 0` with `real 49.18`.
- `drive2.py` ran M7–M9 the same way, with `probe()` only, and returned `exit 0`.

| plant | on main (12c32372) | on the tip (cfde9033) | what the tip names (copied from drive.txt / drive2.txt) |
|---|---|---|---|
| T0, no plant | ok ×4 | ok ×4 | `probe(spine.reports) -> []` |
| **T14**: `REVOKE UPDATE`; `GRANT UPDATE (tenant_id)`; P8 | **ok ×4**. `probe -> []`: the defect | **EVERY_POLICY FAIL** (the other three ok) | `row-level security does not isolate tenants for spine_app: {'spine.reports': ['tenant B RELABELLED a row to tenant A (1)']}` |
| **T15**: anchor `coalesce(nullif(current_setting('app.tenant_id', true), '')::uuid, X)` | **ok ×4**. `probe -> []`: the defect | **EVERY_POLICY FAIL**, and both BITES controls FAIL (`intake_meta.content_keys leaks before the sabotage`) | `{'intake_meta.content_keys': ['no tenant context: spine.current_tenant() answers 00000000-0000-4000-8000-0000000000c3'], 'intake_meta.report_meta': [...` Per-table sweep: `tip under T15, per table: 54 tables; anchor defect named: 54; otherwise 0 []` |
| **P8 alone** | EVERY_POLICY FAIL | **EVERY_POLICY FAIL** (still red) | `{'spine.reports': ['tenant B RELABELLED a row to tenant A (1)']}` |
| **T13** (UPDATE WITH CHECK through a definer function asking "has rows") | ok ×4 | **ok ×4** (still green) | `probe -> []` |
| **T13b** (the same as FOR INSERT) | ok ×4 | **ok ×4** (still green) | `probe -> []` |
| M1: UPDATE on every column but `tenant_id`, plus `FOR UPDATE USING (true) WITH CHECK (tenant rule)` | ok ×4 (UPDATE skipped) | EVERY_POLICY FAIL | `tenant B's UPDATE REACHED rows not its own (new row violates row-level security policy for table "reports")`, reached through `SET "report_id" = DEFAULT` |
| M2: UPDATE on `content_text` only, plus P8 (safe: B cannot write `tenant_id`) | ok ×4 | ok ×4 | `probe -> []`. No false red. |
| M3: no UPDATE at all (safe) | ok ×4 | EVERY_POLICY FAIL | `not probed … {'spine.reports': 'spine_app may UPDATE none of its columns'}`: the named false red |
| M4: the **policy** expression (not the anchor) falls back to X | ok ×4 | ok ×4 | `probe -> []`: inside the ponytail's stated ceiling |
| M5: an RLS table **without** `tenant_id`, UPDATE granted | FAIL, not probed (`tenant B could not seed its own row: column "tenant_id" … does not exist`) | FAIL, not probed (`tenant A could not seed its row: …`) | no ERROR: the gate returned `('owner_id',)` and did not raise |
| M6: table UPDATE plus a redundant column grant, plus P8 | FAIL | FAIL | RELABELLED (1) |
| M7: no UPDATE at all **and** `tenant_isolation USING (true) WITH CHECK (true)` (a real leak) | `probe -> ["tenant B WROTE a row carrying tenant A's id", "tenant B READS tenant A's row", "no tenant context READS tenant A's row"]` | `probe -> NotProbed: spine_app may UPDATE none of its columns` | **the leak is no longer named** (A1) |
| M8: the ALL policy replaced by `FOR SELECT USING (true)` plus a `FOR INSERT` tenant rule, with no UPDATE policy (a real read leak) | `NotProbed: tenant B's UPDATE reached not even its own row …` | the same | this branch dates from a40ed397; the new docstring now calls it a false red (A1) |
| M9: a second policy `FOR INSERT WITH CHECK (true)` | `["tenant B WROTE a row carrying tenant A's id"]` | the same | proves the INSERT half of failure mode 3's parenthetical |

- **T14 and T15 are refused on the tip, and each names its table or its anchor.** T14 names `spine.reports`. T15 names the anchor's answer on each of the 54 tables.
- **P8 alone is still red.**
- **T13 and T13b are still green.** Failure mode 3's parenthetical (`WITH CHECK (true)` on the ALL policy or on a second policy scoped to INSERT or to UPDATE; test_rls_probe.py:21-22) claims neither, because neither is `WITH CHECK (true)`.
- **The ponytail names T13 and T13b.** "a policy expression that opens only for rows or tenants the probe never creates (another tenant's existing rows, …)" (:53-55) covers both, so both are inside the stated ceiling.
- **Residue.** Before and after the whole run on one database, every item was `same`:
  - CHECK + FK constraints: 258
  - triggers: `A` 405 / `O` 40
  - `pg_policies` md5: `01385f8c…`
  - spine_app: `(False, False)`
  - RLS tables: 54
  - anchor md5: `230e822a…`
  - table ACL md5 over `spine`/`intake_meta`: `17cd1a41…`
  - column ACL md5: `51f714ed…`

## The docstring against the assertions (tip line numbers)

- **Failure mode 2 (:15-20).**
  - The read openings (`USING (true)`, a second permissive policy, RLS disabled, the anchor): held by `seen()` under B and under no tenant (:226-233), `self.rls` with the "its table has no RLS" entry (:287-288), and the globals test (:266-272). This was unchanged, and door 4563 drove it (P1, T10, P3).
  - The new sentence ("The anchor is also asked directly (B's tenant under B, NULL under none)") is proved by :228-231, where `(anchor := …) != (tenant or None)` appends a defect. T15 is red on 54 of 54 tables.
  - "one that falls back to a tenant the probe never seeds reads no row of A's" is true. T15 passes the base.
- **Failure mode 3 (:21-27).** Every sentence is proved:
  - `WITH CHECK (true)` on the ALL policy: door 4563's P2 and its open sweep.
  - On a second INSERT policy: M9, WROTE.
  - On a second UPDATE policy: P8, and 54 of 54 in my sweep.
  - "where UPDATE on `tenant_id` is granted (to the table or to that column alone)": `if relabel:` (:180), with `relabel = column[0] == "tenant_id"` (:153). T14 is red, and the T14 sweep gave `54 tables; probe returns exactly ['tenant B RELABELLED a row to tenant A (1)']: 54; otherwise 0 []`.
  - "each must be refused on row security": :177-179 and :200-203.
  - "B's UPDATE (of any column spine_app may update) … reaches A's row": the reach runs whenever the gate returned a row (:151-157, :236). M1 is red through a non-`tenant_id` column. This reads correctly as the gate's condition: an RLS USING clause does not depend on which column is SET, so one column stands for any.
  - "DELETE (where granted)": the table-level `has_table_privilege` at :138-140. DELETE has no column form.
- **Failure mode 4 (:28-34).**
  - The pre-existing sentences are proved by :223-225, :216, :192-193, :122, :284-286 and :298-300.
  - The new sentence has two halves:
    - The grant half ("spine_app may update none of its columns") is proved by :151-152, and M3 and my no-UPDATE sweep are red (`named 'may UPDATE none of its columns': 54`).
    - The policy half is proved by :205-208 (door 4563's A10 drive, and M8).
  - **"that table is safe, so the red is a false red" is a claim beyond the assertions.** The module never establishes that the table is safe. In the grant case it raises before the INSERT, READ and DELETE checks run, and M7 shows a table with no UPDATE that leaks on read and write, which the tip names only as the "false red". M8 shows the same for the policy half. That is A1.
- **The ponytail (:44-66).**
  - The FORCE paragraph and the global-episodes paragraph are unchanged.
  - The new ceiling sentence (:51-57) is honest:
    - a second setting: door 4563's T5, P6 and T11;
    - another tenant's existing rows: T13 and T13b, green on the tip;
    - a fixed fallback tenant in a policy expression: M4, green on the tip.
  - The anchor with a fixed fallback is correctly **no longer** listed, since :228-231 now catches it.
  - The cited pins are right at both `12c32372` and the tip: `apply_harness.py:353` is `anchor = psql(`, `:382` is `return 1`, `:416` is `quals = psql(`, and `:450` is `return 1`. `git diff --quiet 12c32372 HEAD -- db/apply_harness.py` exits 0.
  - I read in the code that the expression pin requires every non-global policy to be `tenant_isolation`/`ALL` with qual and with_check equal to `TENANT_QUAL`, which would refuse T13, T13b and M4. I did not run it.
  - The upgrade path (:57-60) is a stated ceiling, not a claim.

## The gates (:138-157)

- **The census on a fresh database** (`drive.py`): `RLS tables 54; with tenant_id 54; table-level UPDATE 54; column UPDATE on tenant_id 54; any-column UPDATE 54; DELETE 2; column ACLs on RLS tables 46`.
- **The tip's gate agrees with the literal functions on every table.** `tip gate over 54: returns a row 54; row is tenant_id (relabel) 54; agrees with has_column_privilege(tenant_id) AND has_any_column_privilege on 54`.
- **The 46 column ACLs** (`colacl.py`) sit on 7 tables, all `spine_console_owner` with `r` (SELECT). `column ACL entries naming spine_app on RLS tables: 0`. Door 4563's "spine_app holds no column-level ACL" holds.
- **Per state, on `spine.reports`**, the literal functions against the gate's row (copied):
  - table-level grant (T0): `table UPDATE True | column tenant_id UPDATE True | any column UPDATE True | tip gate row ('tenant_id',)`, so the relabel and the reach both run.
  - column grant on `tenant_id` only (T14): `False | True | True | ('tenant_id',)`, so the relabel runs.
  - column grant on other columns only (M1, M2): `False | False | True | ('report_id',)` and `('content_text',)`, so the reach runs through `SET "<col>" = DEFAULT` and the relabel does not.
  - no grant (M3): `False | False | False | None`, so the table is named not probed.
- **The by-name form raises; the gate does not.** On a table without `tenant_id` (M5), the by-name form raises: `column tenant_id UPDATE raises UndefinedColumn: column "tenant_id" of relation "door_notenant" does not exist`. The gate returns `('owner_id',)` and does not raise. The comment's "cannot raise" (:144-145) holds, driven. The maker had not driven it.
- **Under RLS.** The privilege functions read ACLs, not rows. The gate runs as `postgres` before `SET LOCAL ROLE` and names `spine_app` explicitly. Its answer was identical under every policy plant (T0, P8, T13, T13b, T15, M4 all `('tenant_id',)`). spine_app is a member of no role (door 4563's census), so no inherited grant enters.
- **Nothing is skipped silently.**
  - `tip clean probe: 54 RLS tables; empty 54; not probed 0 {}; defects {}`: 54 probed, as before.
  - With UPDATE revoked on each table in turn, all 54 are named not probed. Before this change, such a table's UPDATE was skipped unnamed.

## The runs

- **The module alone** (21:46:41Z): `SPINE_TEST_WORKER=4584 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<worktree> /usr/bin/time -p python3 -m unittest -v packages.spine.tests.test_rls_probe`
  - Four `... ok` lines, `Ran 4 tests in 19.411s`, `OK`, `real 19.61`, exit 0.
  - The module resolved to the worktree: `m.__file__` is `…/door-4584-rls-gating/packages/spine/tests/test_rls_probe.py`, sha `1a93ecc324ec515a`.
- **One process** (21:47:07Z): `… python3 -m unittest packages.spine.tests.test_tenancy_guard packages.spine.tests.test_migrations packages.spine.tests.test_rls_probe`
  - `Ran 25 tests in 37.774s`, `OK`, `real 38.01`, exit 0.
- **The maker's figures** were `real 21.71` (alone) and `real 43.23` (one process). Mine are in line with them, all local.
- `python3 <worktree>/tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **`python3 <worktree>/evals/check_landing.py --base origin/main --head HEAD`, with origin/main = `12c32372`:** exit 0.
  - `1 commit(s)  1 path(s)`
  - `sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`
  - `trailers: ✓ 1 commit(s)`
  - `person-data: ✓ clean over 49 added line(s) in 1 file(s)`
  - `check_landing: ✓ all five checks clean`
- **The same command after main moved** (origin/main = `3978695a`): exit 1, `check_landing: ✗ REFUSED — git did not confirm base origin/main as an ancestor of head HEAD`. See A2.
- **The tree.** `git status --porcelain --untracked-files=all` printed 0 lines. `--ignored` shows only `__pycache__/` directories. They came from my first driver run, before I set `PYTHONDONTWRITEBYTECODE`, and are git-ignored.
- **The container.** `docker ps -a --filter name=spine-intake-test-pg-4584` printed 0 lines at the end.

## The ledger

- **The clause stays true under the new gating.** `exchange/CAPABILITY_LEDGER.md:304` (R-ALL.tenancy, the same bytes on `12c32372` and on `3978695a`) reads: "B's UPDATE relabelling its own row to tenant A is refused on row security, where UPDATE is granted (all 54 today); B's UPDATE (and DELETE, where granted) reaches none of A's rows".
  - The relabel now runs where UPDATE on `tenant_id` is granted. The census gives 54 by that reading and 54 by the table-level reading.
  - The reach runs where any column may be updated: 54.
  - The maker is right that no row, state or witness moves. `test_EVERY_POLICY_…` keeps its class and name, and it is green at the tip.
- **The optional precision.** If the next records landing wants the clause to mirror the gate, the change is "where UPDATE **on tenant_id** is granted (all 54 today)". That is two words; I found no one-word change that says it.
- **An optional new clause.** The module now also witnesses the anchor itself: B's tenant under B, NULL under none. A records landing may add that clause; the choice is the orchestrator's.

## The walls

- **Fictional data only.** The module's tenants are the literal `…a1`/`…b2` UUIDs. My plants add only the fictional `…c3`. `check_landing`'s person-data check is clean over the 49 added lines.
- **No product change and no sealed path.** The one path is under `packages/spine/tests/`, and none of the 12 `SEALED` entries (`tools/session.py:108`) is touched.
- **My own walls.**
  - I opened nothing under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env` or the vault.
  - **One slip to disclose.** My first search for the ledger clause was a `grep -rn … --include=*.md` over the worktree without the walled-path exclusions. zsh refused it before it ran (`no matches found: --include=*.md`), and it printed nothing. I re-ran it as `git grep … -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!*.env'`.
  - I wrote nothing in any worktree and touched no other worker's container. The one `git fetch origin main` updated only the remote-tracking ref.

## BLOCKING

**None.** Nothing in this change lets a leak pass green that `12c32372` refused. Every plant red on main is red on the tip, and T14, T15 and M1 flip from green to red. The one regression (A1) changes what a red names, not whether it is red. I weighed it as blocking and did not block, because:
- the verdict is red in both M7 and M8;
- no table is in either state today (54 of 54 grant UPDATE);
- the harm needs a further edit, which would itself be doored.

This is the same measure door 4563 applied to its latent false green T14 (A8, advisory).

## Advisory

- **A1. The new "no UPDATE" refusal hides real leaks on the same table, and the docstring calls that red a false red.** This is the strongest advisory; I recommend the cure before landing.
  - **The measurement.** M7 (UPDATE revoked, `tenant_isolation` opened to `USING (true) WITH CHECK (true)`):
    - Main names `["tenant B WROTE a row carrying tenant A's id", "tenant B READS tenant A's row", "no tenant context READS tenant A's row"]`.
    - The tip names only `NotProbed: spine_app may UPDATE none of its columns`, because :151-152 raises before the INSERT (:171-179), READ (:226-233) and DELETE checks run.
    - M8 (the policy half, from a40ed397) behaves the same on both, and B reads A's row there too.
  - **The claim.** The new failure-mode-4 sentence (:31-34), "that table is safe, so the red is a false red", is therefore false for both states. The module's own message invites "teach the probe, or document the gap here".
  - **Why it matters next.** The maker's item 4 predicts that a future append-only table with UPDATE revoked will arrive. A hand reading this docstring could exempt that table and lose its read and insert witness with it.
  - **The cure** is small, and it is the orchestrator's to dispatch:
    1. When the gate returns no row, skip only the relabel and the reach. Run the INSERT, READ and DELETE checks. Then return any defects, or raise the named NotProbed if there are none. The policy-half NotProbed at :205-208 could likewise be deferred until after the READ checks.
    2. Narrow the sentence to "safe from B's UPDATE".
- **A2. Main moved to `3978695a` during this review, and the branch must be re-cut before it lands.**
  - `check_landing --base origin/main --head HEAD` now refuses: the base is not an ancestor. The landing-branch rule is to cut from current main and cherry-pick.
  - The 9 paths main changed are all disjoint from this unit's one path:
    - `evidence/doors/worker-db-restart-2026-09-25/DOOR-4564.md`, `…/DOOR-4577.md`
    - `evidence/makers/worker-db-restart-2026-09-25/MAKER-4559.md`, `…/MAKER-4572.md`
    - `exchange/CAPABILITY_LEDGER.md` (not the R-ALL.tenancy row)
    - `packages/spine/tests/test_journey_4_maintainer_recovers.py`
    - `packages/spine/tests/test_worker_seams.py`
    - `packages/spine/worker.py`
    - `session/HANDOFF_LOG.md`
  - Re-run the checker on the re-cut.
- **A3. The anchor check runs once per table, inside `probe`.** Under T15 it emits 54 identical lines, and both BITES controls also go red. It is correct and the maker disclosed it. A single check in the test would say the same thing once. This is cosmetic.
- **A4. A wording precision in the ponytail (:53-55).** "rows or tenants the probe never creates (another tenant's existing rows …)": the probe does create A's row, only after its writes. "rows that do not yet exist when the probe writes" would say exactly what T13 and T13b exploit. The claim as written is not false.

## Could not verify

- **That db-apply refuses T13, T13b, T15, M4, or T14's policy half.** I read the pins (`apply_harness.py:353-382`, `416-450`) and did not run db-apply; my brief does not name it.
- **CI.** Every timing here is local: macOS, Docker 29.8.0, Python 3.14. I did not run CI's Python 3.12 or measure the time on CI's runner.
- **Signal condition S2.** I ran no E\* test on any plant, so it is not established.
- **The one-process run's builds.** `test_tenancy_guard` calls `start_db()` (`test_tenancy_guard.py:268`). I did not establish whether `test_migrations` builds its own database there.
- **The re-cut.** I did not attempt a cherry-pick onto `3978695a`, because it would write. A clean apply is inferred from the disjoint paths, not measured.

## Cost

- **Agents spawned:** 0.
- **Tool uses:** about 32.
- **Tokens:** about 160k of context, read from the harness's remaining-token counter: 14,987,336 after reading the brief and 14,827,839 before writing this report. It is a context measure, not a billing measure.
- **Wall time:** 2026-09-25T21:43:11Z (the first `date -u`) to about 21:56Z.
- **Docker:** only `spine-intake-test-pg-4584` was used, for at least 5 builds: `drive.py`, `colacl.py`, the module alone, the one-process run (at least the probe's own build and `test_tenancy_guard`'s), and `drive2.py`. I touched no other worker's container.

SAFE

## Re-check of 408d5d75 (the cure)

Door 4584 again (Opus 5.5, xhigh), at the coordinator's request, re-checking maker 4581's cure of my A1, A3 and A4. I spawned no agents, and I read the maker's section "## Cure after door 4584" whole.
- **Worktree:** `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4584-rls-recheck`, detached at the tip. Removed with `git worktree remove` (exit 0); `worktree list | grep -c door-4584` = 0.
- **Container:** `spine-intake-test-pg-4584`. At the end, `docker ps -a --filter name=spine-intake-test-pg-4584` printed 0 lines.
- **Scratch:** the same `4584/` directory. New files: `drive3.py`/`drive3.txt`, `base/test_rls_probe_cfde.py` (the bytes of `cfde9033`), `re-run-alone.txt`, `re-run-one-process.txt`, `re-check-landing.txt`, `re-archmap.txt`.
- **Time:** 2026-09-25T22:02:43Z to about 22:10Z, both from `date -u`.

### The tip

- **Refs.** `ls-remote` gives `408d5d7592a8cf130dc04e99b8a71217773ed892 refs/heads/claude/rls-probe-4581`, and `main` is `3978695a…`. I read both at the start and again at 22:07Z; neither moved.
- **Ancestry.** `408d5d75`'s parent is `cfde9033…`, and `git merge-base origin/main HEAD` is `12c32372…`.
- **Diff.** `diff --stat cfde9033 HEAD` gives `test_rls_probe.py | 58`, +37/−21. Against `12c32372` it is +71/−22, and `--name-status` gives only `M packages/spine/tests/test_rls_probe.py`.
- **The module.** It is 353 lines, sha256 `8306a66ed6d20734…`. Both agree with the maker.

### (1) M7 and M8 on 408d5d75

**Method.** `drive3.py` uses one database. Each plant goes in its own rolled-back transaction and is judged by the four methods of three versions: main `12c32372`, the first tip `cfde9033`, and the cure `408d5d75`. Each version's `probe(spine.reports)` is also called directly. The SQL is mine, from `drive2.py`, and the maker says it copied that same SQL. The command was `SPINE_TEST_WORKER=4584 python3 <scratch>/drive3.py > drive3.txt 2>&1`, which returned `exit 0` with `real 85.93`.

| plant | main 12c32372 | first tip cfde9033 | cure 408d5d75 |
|---|---|---|---|
| M7: no UPDATE + `tenant_isolation USING (true) WITH CHECK (true)` | `["tenant B WROTE a row carrying tenant A's id", "tenant B READS tenant A's row", "no tenant context READS tenant A's row"]` | `NotProbed: spine_app may UPDATE none of its columns` | **the same three as main**; EVERY_POLICY FAIL names them |
| M8: ALL → `FOR SELECT USING (true)` + `FOR INSERT` tenant rule | `NotProbed: tenant B's UPDATE reached not even its own row …` | the same NotProbed | **`["tenant B READS tenant A's row", "no tenant context READS tenant A's row"]`**. The INSERT rule holds, so there is no WROTE. |
| M8s (mine, safe): the same with a SELECT tenant rule | NotProbed (policy gap) | the same | the same NotProbed. The gap is named when nothing else is found. |
| M3 (safe): no UPDATE | ok ×4 | NotProbed (grant gap) | NotProbed (grant gap), `methods ok 3 of 4` |
| M10 (mine): no UPDATE + `FOR DELETE USING (true)`, DELETE granted | `["tenant B's DELETE REACHED rows not its own (1)"]` | `NotProbed: spine_app may UPDATE none of its columns` | **`["tenant B's DELETE REACHED rows not its own (1)"]`** |
| M11 (mine): policy gap + `FOR UPDATE USING (tenant_id = A) WITH CHECK (true)`, where B's UPDATE reaches A's row but not its own | NotProbed (policy gap) | NotProbed (policy gap) | **`["tenant B's UPDATE REACHED rows not its own (1)"]`**. Better than main: the reach now runs after the policy gap. |

**The per-table sweeps on the cure** (copied):
- `cure sweep M7 on each (no UPDATE + tenant_isolation opened): 54 tables; as expected 54; otherwise 0 []`. "As expected" means the list names both READS and WROTE.
- `cure sweep M8 on each (ALL -> SELECT USING (true) + INSERT tenant rule): 54 tables; as expected 54; otherwise 0 []`. "As expected" means READS and no WROTE.
- `cure sweep M8s on each (safe: …): 54 tables; as expected 54`. Each is named with the policy gap.
- `cure sweep no UPDATE on each (safe): 54 tables; as expected 54`. Each is named with the grant gap.

The maker's figures (M7 names three, M8 names two, M8's INSERT rule holds) are confirmed.

### (2) T14, T15 and P8; T13 and T13b

- **T14:** the cure gives `probe -> ['tenant B RELABELLED a row to tenant A (1)']`, and EVERY_POLICY FAIL names `{'spine.reports': [...]}`. Main is ok ×4. `cure sweep T14 on each: 54 tables; as expected 54`.
- **T15:** the cure's EVERY_POLICY FAIL reads `row-level security does not isolate tenants for spine_app: {'spine.current_tenant()': ['no tenant context: it answers 00000000-0000-4000-8000-0000000000c3']}`.
  - The anchor is named once. `methods ok 3 of 4`, and the BITES controls are ok.
  - `cure under T15, probe per table: empty 54 of 54`.
  - Main is ok ×4, so T15 is still red first.
- **P8 alone:** red on all three versions, naming RELABELLED (1). `cure sweep P8 on each: 54 tables; as expected 54`.
- **T13 and T13b:** ok ×4 on all three versions, with `probe -> []`. They are still inside the ponytail's ceiling ("another tenant's existing rows", :57-58), and failure mode 3's parenthetical (:21-22) still claims only `WITH CHECK (true)`.
- **The rest of my first table on the cure.**
  - M1 is red (REACHED).
  - M2 is ok ×4, so no false red.
  - M4 is ok ×4, inside the ceiling.
  - M9 is red (WROTE).
  - T0 is ok ×4.
  - `cure clean probe: empty 54; other []`.
- **Residue.** Every item was the same before and after: 258 constraints; triggers `A` 405 / `O` 40; `pg_policies` md5 `01385f8c…`; `(False, False)`; 54 RLS tables; anchor md5 `230e822a…`; table-ACL md5 `17cd1a41…`.

### (3) Failure mode 4 (:28-37)

- **The sentence now reads:** "A table that admits no UPDATE at all, by grant … or by policy …, is safe from B's UPDATE only: its INSERT, READ and DELETE checks still run and name any leak they find, and only when they find none is it named not probed, a red that is false as to UPDATE".
- **Every clause is held by the code:**
  - The grant gap no longer raises. It is `gap = None if update else …` (:159), and the reach is skipped because `granted` is `update` (:239).
  - The policy gap sets `gap` in place of raising (:215-217), and the reach still runs after it (M11 is red on the cure).
  - `if gap and not defects: raise NotProbed(gap)` is at :252-253.
- **It is driven true:**
  - INSERT: M7 WROTE.
  - READ: M7 and M8 READS.
  - DELETE: M10 REACHED.
  - The gap alone: M3 and M8s, 54 of 54 each.
- **"Safe from B's UPDATE" holds in the probe's measure.** The grant gap means B holds no UPDATE privilege. The policy gap is named only after the reach, too, finds nothing.

### (4) A3 and A4, as taken

- **A3 is taken.** The direct anchor check left `probe` and runs once in `test_EVERY_POLICY…` (:295-305), as spine_app in a rolled-back transaction. It is keyed `spine.current_tenant()`, and T15 names it once (above).
  - Failure mode 2's "The anchor is also asked directly (B's tenant under B, NULL under none)" (:18-20) is still true, at its new site.
- **A4 is taken, but only in part. See A5.**

### (5) Runs

- **The module alone** (22:06:25Z): `SPINE_TEST_WORKER=4584 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<worktree> /usr/bin/time -p python3 -m unittest -v packages.spine.tests.test_rls_probe`
  - `Ran 4 tests in 20.565s`, `OK`, 4 `... ok`, `real 20.77`, exit 0.
  - The module resolved to the worktree, sha `8306a66ed6d20734`.
- **One process** (22:06:53Z): `… python3 -m unittest packages.spine.tests.test_tenancy_guard packages.spine.tests.test_migrations packages.spine.tests.test_rls_probe`
  - `Ran 25 tests in 40.386s`, `OK`, `real 40.65`, exit 0.
- **The maker's figures** were `real 19.73` and `real 39.63`. All timings are local.
- **`python3 <worktree>/evals/check_landing.py --base 12c32372f789ede7bfac8d35fc22a2e88f0478b7 --head HEAD`:** exit 0, run as its own command.
  - `2 commit(s)  1 path(s)`
  - `sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`
  - `trailers: ✓ 2 commit(s)`
  - `person-data: ✓ clean over 71 added line(s) in 1 file(s)`
  - `check_landing: ✓ all five checks clean`
- `tools/archmap.py --check`: `byte-equal to regeneration`, exit 0.
- **The tree:** `git status --porcelain --untracked-files=all` printed 0 lines.
- **The container:** removed, as above.
- **The ledger.** R-ALL.tenancy's clause (`exchange/CAPABILITY_LEDGER.md:304`) is unaffected by the cure and stays true. The relabel gate and the reach gate are as in the first review, and a table with no UPDATE is still red. No row moves.
- **The walls.** The plants use only the fictional `…a1`/`…b2`/`…c3` tenants. There is no product path and no sealed path. I opened no walled path and wrote nothing in any worktree.

### BLOCKING

**None.** My A1 is cured:
- M7 names its three leaks, and M8 its two, on `spine.reports` and on all 54 tables.
- A gap is named only when nothing else is found.
- No plant that `12c32372` or `cfde9033` refused passes the cure.
- The cure also names M10 and M11, which `cfde9033` hid behind NotProbed. `12c32372` named M10 but not M11.

### Advisory

- **A5. My A4 was taken too widely, and the ponytail's fixed-fallback example no longer fits its description (:56-58).**
  - The cure replaced "rows or tenants the probe never creates" with "rows that do not yet exist when the probe writes", and kept both examples.
  - My A4 proposed that phrase only for T13 and T13b.
  - A fixed fallback tenant in a policy expression (M4) is a read opening for a tenant the probe never uses. Its rows never exist, which is not "not yet when the probe writes".
  - The sentence's verdict is still true: M4 stays green on the cure. So this is a wording fault in a named ceiling, not an overclaim.
  - **Suggested wording:** "opens only for rows that do not yet exist when the probe writes, or for a tenant the probe never uses (another tenant's existing rows; a fixed fallback tenant)".
- **A6. One early NotProbed still has A1's shape.** The maker disclosed it; I did not drive it.
  - "tenant B could not seed its own row" (:199-200) raises before the READ checks. A policy that refuses B's own insert while admitting A's would therefore have a read leak named only as not probed. The test would still be red.
  - Failure mode 4 claims no safety for a table that "cannot be seeded", so this is not an overclaim.
  - Deferring it would also need the relabel's UPDATE skipped, as the maker says.
- **A7. The branch still has to be cut from current main before it lands (carried from A2).**
  - `check_landing` against the merge-base `12c32372` is clean. Main is `3978695a`, and its 9 changed paths are disjoint from this unit's one path.
  - Re-run the checker on the re-cut.

### Could not verify

- **That db-apply refuses M4, T13, T13b, T15, or the P8 half of T14.** I read the pins and did not run db-apply.
- **CI.** I did not run CI's Python 3.12 or measure the time on CI's runner. Every timing is local: macOS, Docker 29.8.0, Python 3.14.
- **Signal condition S2.** I ran no E\* test on any plant.
- **The anchor check's B half has no red-first plant.** Under T15 only the no-tenant half is red, and I drove no plant that reddens the B half alone; the maker disclosed the same.
- **The cherry-pick onto `3978695a`.** I did not attempt it.
- **Whether `test_migrations` builds its own database in the one-process run.**

### Cost

- **Agents spawned:** 0.
- **Tool uses:** about 12 for the re-check.
- **Tokens:** about 50k of context, read from the harness's remaining-token counter: 14,816,915 at the coordinator's message and 14,766,362 before this append. It is a context measure, not a billing measure.
- **Wall time:** 22:02:43Z to about 22:10Z.
- **Docker:** only `spine-intake-test-pg-4584` was used, for at least 4 builds: `drive3.py`, the module alone, and the one-process run (at least 2). I touched no other worker's container.

SAFE
