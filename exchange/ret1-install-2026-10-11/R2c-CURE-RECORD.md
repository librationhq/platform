# RET-1 R2-c: the cured retention successor, proved on the harness baseline, the pin chain re-cut (prepared, NOT run)

Maker 5002, 2026-10-11, clock read with `date` (16:27 IST at the start, 16:44 IST when this was written). Branch `claude/ret1-r2c-5002`, built on `claude/ret1-install-4934` at `26d8042cae19280ff0e6e58aa6ec6ebd7771ff3f` (the run's authority record). Local only: no push, no fetch. This is option (a) of the founder's batch item 20 (H:`exchange/session-2026-10-11-claude/FOUNDER-BATCH-2026-10-11.md:207`), **prepared for a door and for his word, not run.** H is the hand's worktree, `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211`. **C** is `/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923`. **P** is C:`exchange/session-prepared-2026-09-25` and it is frozen; nothing in it was edited. "INV" is investigator 4986's report, H:`exchange/session-2026-10-11-claude/ret1/INV-RET-R2-schema.md`, cited by line. Fictional data only.

**No run was made.** Ruling 250 (H:`exchange/RULINGS_2026-10-11.md:65`) allowed one installation run on R4 "as prepared". That run happened (`RUN-2026-10-11.md`) and failed at SUCCESSOR on this schema mismatch. Any cure changes the bytes it covered. Whether a second run may happen on cured bytes is founder item 20, and it waits on his word. So I did not launch R4, the installer, the backend, any capture or the fixture image. The only database I started was the test harness's own (§2).

## 1. R2-c.sql: R2 with four line changes

R2 is P:`source/ret1-rx2-report-2026-10-03/migration/UNALLOCATED.sql`. Re-measured before use: 206,470 B, 2,242 lines, sha256 `9ac2ae9518f10b79ccac435f24e7f2eb93a78132f2867a5d1ac1ef7054245432`. That matches INV:5.

R2-c is `R2-c.sql` in this directory: **206,569 B, 2,241 lines, sha256 `e85fab91fa141d0a134ccd87f746fb94531c8e36773e66d279132cb05d53d6de`.**

| R2 line | change | why (INV) |
|---|---|---|
| 158 | the same `ALTER TABLE spine.intake_overflow` gains `,ADD COLUMN report_id uuid` | No baseline migration and nothing in R2 creates `intake_overflow.report_id`. Yet R2's grant at 231 names it, which fails at DDL time, and eight function uses read or write it (INV:11–12). The only commit that adds the column is OV-1's unlanded `0129` (INV:43). The line carries a `ponytail:` comment: column only, since OV-1's `0129:90–97` (`985fec626`) adds it together with the FK to `spine.reports` and the CHECK. If either lands on main, the two must be reconciled (INV:65). |
| 815 | `CASE … END` inside the IF condition parenthesised | PL/pgSQL ends an IF condition at the first `THEN` outside parentheses, so `retention_private.evaluate` failed with "syntax error at end of input" (INV:28). |
| 1806 | the same, in `retention_private.clock_mutation_guard` | the same reason (INV:28) |
| 2239 | `GRANT UPDATE(updated_at) ON spine.cards …` removed | `spine.cards` has no `updated_at`, and no ref adds one, so the line fails at DDL time (INV:13). **§3 shows what this removal costs at run time.** |

`diff` R2 → R2-c, pasted whole (exit 1, four hunks):
```
158c158
< ALTER TABLE spine.intake_overflow ADD COLUMN completed_claim_id uuid,ADD COLUMN binding_version smallint,ADD COLUMN source_receipt_id uuid;
---
> ALTER TABLE spine.intake_overflow ADD COLUMN completed_claim_id uuid,ADD COLUMN binding_version smallint,ADD COLUMN source_receipt_id uuid,ADD COLUMN report_id uuid; -- ponytail: column only; OV-1's 0129:90-97 (985fec626) adds it with the FK to spine.reports and the CHECK; reconcile with OV-1 if either lands on main
815c815
<  c.state IS DISTINCT FROM CASE WHEN s.projection_paused THEN 'paused' ELSE 'running' END THEN
---
>  c.state IS DISTINCT FROM (CASE WHEN s.projection_paused THEN 'paused' ELSE 'running' END) THEN
1806c1806
<   NEW.expires_at IS DISTINCT FROM s.projected_deadline OR NEW.state IS DISTINCT FROM CASE WHEN s.projection_paused THEN 'paused' ELSE 'running' END THEN
---
>   NEW.expires_at IS DISTINCT FROM s.projected_deadline OR NEW.state IS DISTINCT FROM (CASE WHEN s.projection_paused THEN 'paused' ELSE 'running' END) THEN
2239d2238
< GRANT UPDATE(updated_at) ON spine.cards TO spine_retention_owner,spine_ov1b_owner;
```

## 2. Pass C, re-run on the harness baseline

- **Harness.** `packages/spine/tests/db_util.py` `start_db()` as worker 5002: container `spine-intake-test-pg-5002`, port 10503, image `pgvector/pgvector:pg18`, `server_version_num` 180006. It applied this worktree's 128 `db/migrations` files in sorted order and returned.
- **Baseline equals the run's.** The 128 files, compared with `RUN-2026-10-11/NATIVE.json`'s `BASELINE_1…128` `stdin_sha256` and `stdin_bytes`: **0 mismatches**, 973,880 B in all.
- **plpython3u is absent in the harness image**: `pg_available_extensions` has 0 rows for it. So the proof ran on a **scratch copy only**, never on R2-c itself. In that copy, line 13 (`CREATE EXTENSION IF NOT EXISTS plpython3u;`) was commented out and each of the five PL/Python bodies (R2 lines 316, 343, 1438, 1471, 1509) was replaced by a plpgsql stub that raises. **The five PL/Python bodies were not run.** Pass C's scratch changes were the same (INV:34).
- **Red first: R2 with only those scratch changes**, one transaction (R2's own `BEGIN`…`COMMIT`), `docker exec -i spine-intake-test-pg-5002 psql -X -U postgres -d postgres -v ON_ERROR_STOP=1 -q < R2-scratch.sql`. It printed `exit=3`, 0 B of stdout and 72 B of stderr:
  ```
  ERROR:  column "report_id" of relation "intake_overflow" does not exist
  ```
  `cmp` against the run's `RUN-2026-10-11/148.stderr` exited 0, so the bytes are identical. A recount afterwards matched the baseline counts exactly (`diff` exit 0): the transaction rolled back.
- **Green: R2-c with the same scratch changes**, the same command on `R2c-scratch.sql`. It printed **`exit=0`, 0 B of stdout and 0 B of stderr**, so there are no last lines to paste. Afterwards `retention_private` exists and `spine.intake_overflow.report_id` exists.

Counts before and after. Each row is defined by its own query over `pg_proc` or `pg_trigger`:

| count (definition) | before | after | change |
|---|---:|---:|---:|
| functions in schema `spine` | 84 | 112 | +28 |
| functions in schema `retention_private` | 0 | 40 | +40 |
| functions in non-system schemas, excluding extension members | 84 | 152 | **+68** |
| functions in non-system schemas, including extension members (INV's 121 → 189) | — | 189 | — |
| non-internal triggers on tables in schema `spine` | 101 | 128 | +27 |
| non-internal triggers on all non-system tables | 101 | 140 | **+39** |

INV:32 reports +68 and +39, and they match the bold rows. Restricted to schema `spine` alone, the changes are +28 and +27. INV's 121 is 84 plus the 37 extension-member functions. I measured that after the install, not before (the before value is a difference, not a reading).

Teardown: `db_util.stop_db()`, then `docker ps -a --format '{{.Names}}' | grep -c 5002` printed **0**.

## 3. Finding: removing line 2239 leaves four row locks without privilege

R2's own comment above the line says what the grant was for (R2:2236–2238). PostgreSQL's row lock needs UPDATE on at least one column, and the grant was there to support the existing `FOR UPDATE` calls. Four `PERFORM 1 FROM spine.cards … FOR UPDATE` statements remain in R2-c, at R2 lines 296, 619, 990 and 1564. Each sits in a `SECURITY DEFINER` function owned by one of the two roles:
- `retention_private.lock_source` and `retention_private.register_source` are owned by `spine_retention_owner` (R2:2020, 2096);
- `spine.overflow_create_envelope` and `retention_private.prose_core` are owned by `spine_ov1b_owner` (R2:2059, 2159).

R2 grants those roles only SELECT and INSERT on `spine.cards` (R2:222, 229, 230). On the R2-c database:
- `has_column_privilege(…,'UPDATE')` returns false for every column of `spine.cards` for both roles, and `has_table_privilege(…,'spine.cards','UPDATE')` is `f` for both.
- `BEGIN; SET LOCAL ROLE spine_retention_owner; SELECT 1 FROM spine.cards WHERE false FOR UPDATE; ROLLBACK;` gives `ERROR:  permission denied for table cards` and `exit=3`. The same with `spine_ov1b_owner` gives the same error and `exit=3`.
- Counter-probe, in a transaction that was rolled back: after `GRANT UPDATE(created_at) ON spine.cards TO spine_retention_owner`, the same lock ran (`lock_with_one_column_grant_ran`). Afterwards `has_column_privilege` read `f` again, so the grant did not persist.

So the install passes, but **each of the four functions will raise at its lock at run time**. Their handlers map the error to `RET_DATABASE_FAILURE`. That last step is inferred from the role probe and the handlers' text; I did not call the functions, because a report row would have to exist first. Pass C could not see this, because PL/pgSQL checks privileges only when a statement runs.

My brief prescribed removing the line, and R2-c removes it. **A cure that keeps the lock would replace `updated_at` with a column `spine.cards` actually has** (it has `card_id, tenant_id, base, resolve, protect, overlay, prior_terminal, stale_pending, created_at, implicated_refs` on main, plus R2's `overflow_claim_id, overflow_binding_version`). Which column, and whether the installed guards then deny the unrelated updates that grant would allow, is a door's and the hand's call, not mine. I did not make that change.

## 4. The pin chain, re-cut in order (each digest feeds the next)

Every path in the chain still names the **`ret1-install-4934` worktree**, as before. So the chain reads true at dispatch only once that worktree holds these bytes, for example by fast-forwarding `claude/ret1-install-4934` to this branch. I did not touch that worktree.

| # | file : pin | before | after |
|---|---|---|---|
| 0 | `R2-c.sql` (new) | — | `e85fab91fa141d0a134ccd87f746fb94531c8e36773e66d279132cb05d53d6de`, 206,569 B |
| 1 | `ret1_owned_backend_r4.py` :113, the successor's sha, bytes and source_path | `9ac2ae95…`, `206470`, `migration/UNALLOCATED.sql` | `e85fab91…`, `206569`, `exchange/ret1-install-2026-10-11/R2-c.sql`, plus a `ponytail:` comment on the same line about :499 |
|   | file sha256 | `3f04cc413e8b6d2d06d4280ed3790af8c47deb3fc4a7b6730d03a382e6bb961f` | `0404ca3028011f71accfd11eb27697d42b3ebb990effc061a5996f23b1846826` |
| 2 | `INSTALLER-ADMISSION.json`: `ordered_sql[128]` (bytes, path, sha256, source_path), `successor_sha256`, `verdict` | R2 at P's path; `SOURCE_READY_FOR_NATIVE_QUALIFICATION` | R2-c at the 4934 worktree's path; `PREPARED_PENDING_DOOR` |
|   | file sha256 | `152db9549795bb6df50dae34c7ea7206759b977a3ca384b30dbb4931d9e58cfe` | `e6e777f8da2ce16013ab1d69368991267e56ad8f7f6b81effaa34722bff0c299` |
| 3 | `BACKEND-ADMISSION.json`: `source_sha256`, `verdict` | `3f04cc41…`; `SOURCE_READY_FOR_NATIVE_QUALIFICATION` | `0404ca30…`; `PREPARED_PENDING_DOOR` |
|   | file sha256 | `63870141e550335d0df42e07fece747d49989441d61e1dc522d0f98e380a72b0` | `99a8b3298fddf83385a224abbaf82d96ec376f0dd8490788bfe1a15e9e9c8351` |
| 4 | `CONFIG.json`: `sql_files[128]` (the same four fields as in 2), `backend_qualification.sha256`, `installer_qualification.sha256` | R2; `63870141…`; `152db954…` | R2-c; `99a8b329…`; `e6e777f8…` |
|   | file sha256 | `0bbea5f22a26a4718bb3a6dfb0e90f2a07ef6730d3a161f6b3dd4dccd92affcc` | `1bfbf9e61262e1dfd5f70792f3cc8c95119d7e3a7dde41a98e5608fa3d3d7cd5` |
| 5 | `launch-r4.py`: `CONFIG_SHA`, `BACKEND_SHA` | `0bbea5f2…`, `3f04cc41…` | `1bfbf9e6…`, `0404ca30…` |
|   | file sha256 | `1025baab9439e6cdc06325c43e7e0fe5847e5e338ffbcb34253e51a697d80e90` | `f68c271cbf1fd27ad1f65e90d61d74ae777b85ed3cddf400489281b3ebd08386` |
| 6 | `DISPATCH-ARGV.json`: `argv[7]` | `1025baab…` | `f68c271c…` |
|   | file sha256 | `7d7988adc7e6d17c807b486798d62b60c847364aa084961fb50858875e3d329d` | `5ffad4f8b9758588b25791195d56eae30eb73b5ff03c04aa215642881f40ecc6` |

**Not moved, by design: R4 :499.** It requires the case allocation's `sql_successor_sha256` to equal `9ac2ae95…` (R2). That value is emitted and checked by two frozen files in P:
- `source/ret1-u4-fixture-2026-10-03/case_allocation.py:13`, `SQL_SHA256` (written at :66, checked at :73);
- `source/ret1-u4-fixture-2026-10-03/legacy_seed_runner_r5.py:25`, `SQL` (checked at :324).

Both are bound by sha (R4:129 pins the allocator; CONFIG pins the runner). Moving :499 alone would make R4 refuse at `PYTHON_PREINSTALL_VERIFY` with `RET1_BACKEND_PREINSTALL_MAP`. **This is the pin that lives inside P, so I stopped on it.** As prepared, the allocation will name R2's digest while R2-c is installed. The allocation is made before the successor runs, and the only thing it checks about the successor is that `retention_private` is absent (`case_allocation.py:50, :64`). Closing the gap needs a new allocator and runner outside P carrying R2-c's digest, plus their own admission. INV listed :499 among the pins to move (INV:58); it can only move that way.

**The admissions go back to `PREPARED_PENDING_DOOR`.** Door 4935 reviewed R4 at `3f04cc41…` and the chain that named R2. It reviewed neither R2-c nor this R4. A verdict of `SOURCE_READY_FOR_NATIVE_QUALIFICATION` whose `review_ref` points at that door would claim a review that did not happen. Pending is the state the unit's maker first committed (`5b3be7726`; `DISPATCH.md` §0), and R4:79 refuses any dispatch on it (`RET1_BACKEND_QUALIFICATION_SCOPE`). `review_ref` is unchanged and still names door 4935's report. The door that turns these admissions replaces it with its own, as `DISPATCH.md` §0 steps 1–4 describe.

**The chain was checked read-only.** `verify_chain.py` (a scratch script) reads every pin the backend and the launcher read, with the 4934 worktree's paths read from this worktree. It imports nothing and starts nothing.
- On this branch: 17 PASS, `RESULT GREEN`, exit 0.
- On the pre-cut chain (a `git archive` of `9fbc47cae`): `RESULT RED (2 failed)`, exit 1. The two failures were "both admissions PREPARED_PENDING_DOOR" and "CONFIG sql_files[128] = R2-c".
- On a copy with one byte appended to R2-c: `RESULT RED (1 failed)`.

## 5. What a second run would still need (none of it done here)

1. A door, from a checker that built none of this, over the four-line diff, §3 and the chain. R2's own checker was the Codex-era door (INV:63).
2. The founder's word on item 20 (ruling 250 covered one run, and it is spent).
3. The 4934 worktree holding these bytes. The hand then turns both admissions as `DISPATCH.md` §0 describes.
4. **A fresh output home.** The first run's home, `<scratchpad>/4934/ret1-full-install-output-20261011`, exists (`ls -d` printed it). R4:164 refuses an existing home with `RET1_BACKEND_CAPTURE_EXISTS`, so `CONFIG.json` `output_dir` and `launch-r4.py` `OUTPUT` need a new path. A fresh `instance_id` would keep the two runs' labels apart. Both are further pins in the chain, and I did not move them.
5. `DISPATCH.md` §4 step 6 and `HANDOFF.md` §2 still describe R2 as the successor. Those records were left as they are, and this file is the later word.

## 6. Not established

- Whether R2-c installs in the pinned image `sha256:be00fbbf…` with real PL/Python, and how the five bodies behave there. The harness has no plpython3u.
- Whether R2-c installs over the rows the R5 preinstall seeds. The harness database carried only main's seed.
- Whether any of the 68 functions behaves correctly at run time. §3 shows four that cannot take their lock.
- Whether the founder will want (a), (b2) or neither.

## 7. Added 16:48 IST: the fictional register reds on R2-c (inherited from R2)

`packages.spine.tests.test_fictional_register`, run as worker 5002 on this branch, gave `Ran 13 tests` and `FAILED (failures=1)`. The failing test was `test_every_telephone_number_is_in_the_fictional_register`, and the only file it names is `exchange/ret1-install-2026-10-11/R2-c.sql`.

- **The hit.** It is one bare ten-digit run, class "bare ten-digit run", at R2-c line 1499. That line is inside the PL/Python body of `retention_private.run_valid`, in the range check `0 <= v[k] <= <N>` for `tokens_in`, `tokens_out` and `latency_ms`. Compared as an integer without printing it, the value equals 2^31−1, the 32-bit signed maximum.
- **Where it comes from.** R2 carries the same hit on the same line, so it is inherited byte for byte and none of the four cures touches it. It is an integer limit, not a telephone number. The register flags it by shape.
- **Not cured here.** There are two cures, and neither is mine to make:
  - a row in the register's `_VERBATIM_RECORD`, which is a checker change;
  - a fifth line change in R2-c, for example writing the bound as `2**31-1`, which goes past the four cures founder item 20 names.
- **The other modules** are green: `packages.spine.tests.test_suite_integrity` ran 6 tests, OK, and `tools/archmap.py --check` exited 0.
