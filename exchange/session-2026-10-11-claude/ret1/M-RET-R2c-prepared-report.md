*Saved verbatim by the orchestrating hand from worker 5002's SubagentHandback message (M-RET-R2c, the cured successor SQL prepared and proved, not run; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:51 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5002: R2-c is prepared, proved on the harness baseline, and the pin chain is re-cut to name it. Nothing was run against the fixture: R4, the installer, the backend, any capture and the fixture image were all left alone.

Two things stop this from being clean:
- **The fictional register test is RED on R2-c.** R2-c carries a ten-digit integer that the telephone scan flags by shape. It came over from R2 unchanged.
- **Removing line 2239, as briefed, breaks four row locks at run time.** The install passes; the locks fail later. Probe output is in §3 below.

Clock (`date`): 16:27:41 IST at start, 16:49:54 IST at end, 2026-10-11. Local only: no push, no fetch, no pull request. Nothing was pushed.

## Base, branch, commits
- **Base:** `claude/ret1-install-4934`. `git rev-parse HEAD` printed `26d8042cae19280ff0e6e58aa6ec6ebd7771ff3f`, which is the authority-record commit.
- **Worktree:** `/Users/deepankerseth/Work/.libration-platform-worktrees/ret1-r2c-5002`, created with `git worktree add … -b claude/ret1-r2c-5002 26d8042ca…`, which printed "HEAD is now at 26d8042ca".
- **Commits**, oldest first. Each ends with the two trailers.
  1. `9fbc47cae`: R2-c.sql.
  2. `bc7d21e63`: the chain re-pin.
  3. `546a9c4a8`: the cure record.
  4. `b8eb06a86`: the record's §7, the register finding.
- **Tip:** `b8eb06a86ff77858d3a3217d53846510bec989c3`.

## Files changed (`git diff --numstat 26d8042ca HEAD`; sha256 first 16 hex; bytes)
| added | removed | path (all under exchange/ret1-install-2026-10-11/) | sha256/16 | bytes |
|---|---|---|---|---|
| 2241 | 0 | R2-c.sql | e85fab91fa141d0a | 206569 |
| 137 | 0 | R2c-CURE-RECORD.md | a0f75b324dfe4358 | 16891 |
| 1 | 1 | ret1_owned_backend_r4.py | 0404ca3028011f71 | 37836 |
| 6 | 6 | INSTALLER-ADMISSION.json | e6e777f8da2ce160 | 52268 |
| 2 | 2 | BACKEND-ADMISSION.json | 99a8b3298fddf833 | 540 |
| 6 | 6 | CONFIG.json | 1bfbf9e61262e1df | 52172 |
| 2 | 2 | launch-r4.py | f68c271cbf1fd27a | 12746 |
| 1 | 1 | DISPATCH-ARGV.json | 5ffad4f8b9758588 | 1368 |

Nothing changed outside the unit. `db/migrations`, P, canon and sealed files were not touched. `git status --porcelain | wc -l` printed 0.

## 1. R2-c
- **R2 re-measured.** `wc -c -l` printed `2242  206470`; `shasum -a 256` printed `9ac2ae9518f10b79ccac435f24e7f2eb93a78132f2867a5d1ac1ef7054245432`. That matches, so no STOP.
- **R2-c measured.** `wc -c -l` printed `2241  206569`; `shasum -a 256` printed `e85fab91fa141d0a134ccd87f746fb94531c8e36773e66d279132cb05d53d6de`.
- **`diff R2 R2-c`** exited 1 with exactly four hunks: `158c158`, `815c815`, `1806c1806`, `2239d2238`.
  - **158:** the same ALTER gains `,ADD COLUMN report_id uuid;`, followed by a same-line comment: `-- ponytail: column only; OV-1's 0129:90-97 (985fec626) adds it with the FK to spine.reports and the CHECK; reconcile with OV-1 if either lands on main`.
  - **815 and 1806:** `(CASE WHEN s.projection_paused THEN 'paused' ELSE 'running' END) THEN`.
  - **2239:** `GRANT UPDATE(updated_at) ON spine.cards …` is deleted.
- The full diff is pasted in R2c-CURE-RECORD.md §1, with the investigator's reasons cited by line (INV:11–13, :28, :43, :65).

## 2. Pass C, re-run by me
- **Baseline check.** The worktree's 128 migrations against NATIVE.json's BASELINE_1…128 `stdin_sha256`/`stdin_bytes`: `pinned BASELINE entries: 128 | worktree migrations: 128` / `mismatches: 0 | total bytes: 973880`.
- **Harness start.** `db_util.start_db()` as worker 5002 printed `spine-intake-test-pg-5002 10503 pgvector/pgvector:pg18 128 …/ret1-r2c-5002` and then `start_db returned`.
- **Baseline counts.** `server 180006`, `plpython3u_available 0`. plpython3u is ABSENT from the harness image.
- **What the proof ran on.** A SCRATCH COPY only: line 13's `CREATE EXTENSION` commented out, and the five PL/Python bodies replaced by plpgsql stubs that raise. R2-c itself carries no stub. **The five PL/Python bodies were not run.**
- **RED first: R2 with the same scratch changes.** Command: `docker exec -i spine-intake-test-pg-5002 psql -X -U postgres -d postgres -v ON_ERROR_STOP=1 -q < R2-scratch.sql`. It ran in one transaction, R2's own BEGIN…COMMIT.
  - Output: `exit=3`, `stdout_bytes=0 stderr_bytes=72`, `ERROR:  column "report_id" of relation "intake_overflow" does not exist`.
  - `cmp` against the run's `RUN-2026-10-11/148.stderr` printed `cmp_exit=0`, so the bytes are identical.
  - A recount afterwards gave `diff_exit=0` against the baseline counts, so the transaction rolled back.
- **GREEN: R2-c with the same scratch changes.** The same command printed `exit=0`, `stdout_bytes=0 stderr_bytes=0`. There are no last lines to paste.
- **Counts before → after.** Each count is one query over pg_proc or pg_trigger.

| count | before | after | change |
|---|---:|---:|---:|
| functions in `spine` | 84 | 112 | +28 |
| functions in `retention_private` | 0 | 40 | +40 |
| functions in non-system schemas, excluding extension members | 84 | 152 | **+68** |
| non-internal triggers on `spine` tables | 101 | 128 | +27 |
| non-internal triggers on all non-system tables | 101 | 140 | **+39** |

  - The bold rows match the investigator's +68 and +39.
  - The investigator's 121→189 includes extension members. I measured 189 after the install with that definition.
  - On schema `spine` alone, the changes are +28 and +27.
- **Teardown.** `db_util.stop_db()` printed `stop_db returned`, then `containers_5002=0`. At the very end it again printed `containers_5002=0`.

## 3. Finding: line 2239's removal (R2c-CURE-RECORD §3)
- **Where the locks are.** Four `PERFORM 1 FROM spine.cards … FOR UPDATE` statements remain, at R2 lines 296, 619, 990 and 1564. Each is inside a SECURITY DEFINER function owned by `spine_retention_owner` (lock_source, register_source) or `spine_ov1b_owner` (overflow_create_envelope, prose_core).
- **Why they fail.** R2 gives those two roles only SELECT and INSERT on cards. PostgreSQL's row lock needs UPDATE on at least one column, which is what R2's own comment at 2236–2238 says the grant was for.
- **Privilege probe.** For both roles, `has_table_privilege(...,'UPDATE')` is `f` and no column of cards has UPDATE.
- **Lock probe.** `BEGIN; SET LOCAL ROLE spine_retention_owner; SELECT 1 FROM spine.cards WHERE false FOR UPDATE; ROLLBACK;` gave `ERROR:  permission denied for table cards`, `exit=3`. The same with `spine_ov1b_owner` gave the same error, `exit=3`.
- **Counter-probe**, rolled back: after `GRANT UPDATE(created_at)`, the lock ran (`lock_with_one_column_grant_ran`). Afterwards `grant_rolled_back|f`.
- **What this means.** The install passes, but the four functions will raise at their locks at run time. That is inferred from the role probe; I did not call the functions.
- **The cure, not made.** Grant UPDATE on a column cards actually has, in place of `updated_at`. Which column to use is a door's and the hand's call, so I built the deletion the brief prescribes.

## 4. The pin chain, in order
Each "before" line was pasted from the file; full digests are in the record's §4. The re-pin script printed:
1. **R4 :113.** Before: `ref['sha256']!='9ac2ae95…' or ref['bytes']!=206470 or ref['source_path']!='migration/UNALLOCATED.sql'`. After: `e85fab91…`, `206569`, `exchange/ret1-install-2026-10-11/R2-c.sql`, plus a same-line `ponytail:` comment about :499. File `3f04cc41…` → `0404ca30…`.
2. **INSTALLER-ADMISSION.** `ordered_sql[128]` (bytes, path, sha256, source_path), `successor_sha256` and verdict. `before 152db9549795… after e6e777f8da2c…`.
3. **BACKEND-ADMISSION.** `source_sha256` and verdict. `before 63870141e550… after 99a8b3298fdd…`.
4. **CONFIG.** `sql_files[128]` and both admission digests. `before 0bbea5f22a26… after 1bfbf9e61262…`.
5. **launch-r4.py.** CONFIG_SHA and BACKEND_SHA. `before 1025baab9439… after f68c271cbf1f…`.
6. **DISPATCH-ARGV argv[7].** `argv[7] before: 1025baab…` → `after: f68c271c…`. File `before 7d7988adc7e6… after 5ffad4f8b975…`.

**Read-only chain check.** `verify_chain.py` (scratch; imports nothing, starts nothing):
- this branch: 17 PASS, `RESULT GREEN`, exit 0, re-run at the tip with the same result;
- a `git archive` of the pre-cut chain: `RESULT RED (2 failed)`, exit 1;
- a copy with one byte appended to R2-c: `RESULT RED (1 failed)`.

## 5. Module runs
- `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5002 PYTHONPATH=<worktree> python3 -P -m unittest packages.spine.tests.test_fictional_register`:
  - result: `Ran 13 tests` / `FAILED (failures=1)`, at the final tip as well;
  - failing test: `test_every_telephone_number_is_in_the_fictional_register`, `Lists differ: ['exchange/ret1-install-2026-10-11/R2-c.sql'] != []`;
  - the hit: one bare ten-digit run at R2-c:1499, inside `run_valid`'s PL/Python range check for tokens_in, tokens_out and latency_ms;
  - compared as an integer without printing it, the value equals 2^31−1, so it is not a telephone number;
  - R2 has the same hit on the same line, and no other file is named.
- `… packages.spine.tests.test_suite_integrity`: `Ran 6 tests` / `OK`, exit 0.
- `python3 -P tools/archmap.py --check`: exit 0, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- No spine test changed. test_tenancy_guard was not run: this unit adds no SQL under `packages/`, only the exchange file, and the brief did not list it.

## What I did not do, or did beyond the brief, and why
- **R4 :499 is NOT moved.** Its value, R2's digest, is emitted and checked by two files in the frozen P: `case_allocation.py:13` (`SQL_SHA256`, used at :66 and :73) and `legacy_seed_runner_r5.py:25` (`SQL`, used at :324). Both are pinned by sha. Moving :499 alone makes R4 refuse at PYTHON_PREINSTALL_VERIFY with `RET1_BACKEND_PREINSTALL_MAP`. I stopped on that pin as the brief says. As prepared, the allocation will name R2 while R2-c installs. Closing that needs a new allocator and runner outside P, with their own admission.
- **Beyond the brief: both admissions are now `PREPARED_PENDING_DOOR`.** Door 4935 reviewed neither R2-c nor the new R4. `review_ref` is unchanged, and R4:79 refuses dispatch until a door turns them, as DISPATCH.md §0 describes.
- **Also beyond the brief:**
  - CONFIG's two admission digests moved. They follow necessarily from the re-pin.
  - The successor's `source_path` is renamed to R2-c's repo-relative path.
  - Two `ponytail:` comments were added, one in R2-c:158 and one on R4:113.
- **The chain's paths still name the ret1-install-4934 worktree.** It reads true only after that worktree holds these bytes, for example a fast-forward of its branch to this tip. I did not touch it.
- **Not cured: the register red.** The cure is either a `_VERBATIM_RECORD` row, which is a checker change, or a fifth line in R2-c, which goes past item 20's four. Neither is mine to make.
- **Not cured: the line-2239 runtime defect** (§3).
- **Not done: the second run's other prerequisites.** The first run's output home exists, so R4:164 would refuse with `RET1_BACKEND_CAPTURE_EXISTS`. `output_dir`, `OUTPUT` and possibly `instance_id` need fresh values. DISPATCH.md and HANDOFF.md still describe R2, and were left as records.
- **Not established:**
  - whether R2-c installs in the pinned image with real PL/Python;
  - whether it installs over the R5 preinstall's rows;
  - whether the five PL/Python bodies behave correctly at run time.

## Disclosures
- **E-3 class.** One command chain began with `cd /dev/null 2>/dev/null;`. It failed, because the target is not a directory. That chain only hashed absolute paths and wrote nothing.
- **Walled paths.** A scratch sabotage copy made with `cp -R <worktree>/exchange` duplicated `exchange/founder-lane/` and `exchange/sealed-lane/` into `<scratchpad>/5002/sab-root`. I never opened or printed their contents; I only saw the two directory names via `ls -d`. I removed the copy in the same minute.
- **E-11 class.** The §7 time label was first written as "16:5x". I corrected it to 16:48 from `date` before committing.
- **Pipes.** Two pipes (`diff | grep -c`, `verify | grep`) were read by their printed lines, not by exit status.
- **What I read.** In H: the four reports, RULINGS_2026-10-11.md:65, FOUNDER-BATCH-2026-10-11.md:207, and a grep hit in STATE. Nothing was fetched, and no other walled path was opened.
- **Scratch.** Files remain in `<scratchpad>/5002/`: stub.py, repin.py, verify_chain.py, the two scratch SQL copies, probe outputs and red-root.

**Revert:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ret1-r2c-5002 revert --no-edit 26d8042ca..b8eb06a86`. The branch is local and unmerged.

Record: /Users/deepankerseth/Work/.libration-platform-worktrees/ret1-r2c-5002/exchange/ret1-install-2026-10-11/R2c-CURE-RECORD.md

b8eb06a86ff77858d3a3217d53846510bec989c3
