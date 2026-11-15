*Carried by the landing engine, the account's home directory written as `<HOME>` (ruling 287), 1 time; the original's sha256 is `f3e3bc7ddf9aede6`, as this directory's README records.*

*Saved verbatim from the report of maker 8322 on DB-APPLY-READINESS-RACE; nothing below this line is added or removed.*

# 8322 DB-APPLY-READINESS-RACE maker report

## Status

The mechanism root read is driven and holds on this host: BASE's probe was true on the entrypoint's temporary server in 6 of 10 starts, and in each of those 6 a statement sent right after it met `FATAL:  the database system is shutting down` (item 2). The cure, a second query over TCP to 127.0.0.1 in the same attempt, was never true on the temporary server in 20 starts (item 4). Branch `claude/db-apply-readiness-8322`, head `8b04398b357a93e3bead153b730c543d35a0e0cc`, three commits, not pushed (the brief says do not push). Status word on the last line.

## Base main and local date

- BASE (main at start): `4c3a9b289ac0c328bc59679bdd5708d24f4c5fc6`, read 21:29:20Z (`git ls-remote`).
- Main moved during my clock: `33b9030a3efc285677eee109540082eaf4c6dd20` read 22:55:36Z (HR2-TELL-FIRST), `3e25b552e6e5472707296d6f68d5093a53110a17` read 23:47Z and `868ae69cbd334e317cebb54915ae6e6ce03f82d5` read 01:07Z (two records parts). None changed a path of mine or anything under `db/` (`git diff --stat 4c3a9b289 origin/main -- db` empty at each reading; the both-sides set of the two name lists is empty), so no replay. Main before the final dries: `COMPLETION.json` (`main_before_final_dries`).
- Local date of every dry: 2026-11-15 (IST).

## Branch head and commits

Branch `claude/db-apply-readiness-8322` off BASE in `F/clone` (F = <HOME>/Work/libration-worktrees/db-apply-readiness-8322). Head `8b04398b357a93e3bead153b730c543d35a0e0cc`.
- `78d48248e` "db-apply: wait for the server that stays before the first migration (DB-APPLY-READINESS-RACE)": `db/apply_harness.py`, `packages/spine/tests/test_migrations.py`, `exchange/CHECKER_CHANGES.md`, `tools/landing/manifests/db-apply-readiness-race.toml`.
- `a5046c0d8` "db-apply-readiness-race manifest: the address in its substance in code quotes": the manifest (the engine's `check` refused a number outside a quotation).
- `8b04398b3` "db-apply-readiness-race manifest: the loopback address named in words": the manifest (the engine's `check` refused the quoted address as a bare number).

Files over BASE (`git diff --numstat 4c3a9b289 8b04398b3`; lines and sha256, first 16 hex, of the head's blob):
- `db/apply_harness.py`: +35 -22, 3136 lines, sha256 3069b0fb6582630d
- `exchange/CHECKER_CHANGES.md`: +15 -0, 3904 lines, sha256 7439932e6f2c4ae9
- `packages/spine/tests/test_migrations.py`: +74 -0, 2350 lines, sha256 d68408f3f3a3d5fa
- `tools/landing/manifests/db-apply-readiness-race.toml`: +80 -0, 80 lines, sha256 87e8689281fa5935

Revert of the branch (nothing landed): `git -C F/clone branch -D claude/db-apply-readiness-8322` (unpushed). After a landing, the register entry's reviewed-reversal line governs.

## 1 Preconditions and base

`evidence/preconditions.txt`, verbatim lines:
- `Sat Nov 14 21:29:20 UTC 2026` / `Sun Nov 15 02:59:20 IST 2026`
- `1256ddcffc9075f1d8648170b71f57bd7c8d135dcf14fdead51a85ed700e3583  …/8322/BRIEF.md` (equal to the digest given)
- `GATE-ACTIVE: absent`, `HOLD-READERS-6319: EXISTS`, `DRAIN: absent`, `NO-NEW-WORKERS: absent`
- `Python 3.14.3` (/opt/homebrew/bin/python3), `Python 3.12.14` (W/6406/venv312/bin/python)
- `docker ps -a` names: six, none holding 8322
- `4c3a9b289ac0c328bc59679bdd5708d24f4c5fc6	refs/heads/main`
- `gh pr list --repo librationhq/platform --state open`: empty output, rc 0.
STARTED: `2026-11-14T21:28:48.459872+00:00`. Clone made exactly as the brief's four commands (`fetch rc=0`, `origin/main` = BASE); `gc.auto 0` and `maintenance.auto false` set in it; only `refs/heads/main` ever fetched.

The second bite, read by me: `gh run view` of main's push run and its job "shard 3 of 6", as the brief names them, with `--log-failed` (rc 0, 41 lines, `evidence/main-4c3a9b289-shard3-log-failed.txt`): `• gate: db-apply               $ python3 db/apply_harness.py`, `✗ FAIL (exit 1)`, `✗ psql failed (as postgres):` with the first bytes of `0001_tenants_and_rls.sql`, then `psql: error: connection to server on socket "/var/run/postgresql/.s.PGSQL.5432" failed: FATAL:  the database system is shutting down`. The first bite (`W/6319/ci-shard4-pr408-db-apply-shutting-down.log` lines 258 to 262) has the same four lines.

## 2 The fault driven

The image, from the harness: `IMAGE = "pgvector/pgvector:pg18"` (BASE line 165); `docker image inspect`: Entrypoint `["docker-entrypoint.sh"]`, Cmd `["postgres"]`, arm64. Its entrypoint (`evidence/image-entrypoint.sh.txt`, 390 lines, sha256 cf794be0187333ef…, read by `docker run --rm --entrypoint sh … cat`):
- line 298, `docker_temp_server_start`: `set -- "$@" -c listen_addresses='' -p "${PGPORT:-5432}"` (comment above: "does not listen on external TCP/IP and waits until start finishes"), started by `pg_ctl -D "$PGDATA" -o … -w start` (lines 304 to 307);
- line 312, `docker_temp_server_stop`: `pg_ctl -D "$PGDATA" -m fast -w stop`;
- `_main` (lines 356 to 366): `pg_setup_hba_conf`, `docker_temp_server_start`, `docker_setup_db` (creates `POSTGRES_DB`), `docker_process_init_files`, `docker_temp_server_stop`; then line 385 `exec "$@"` starts the server that stays.
- The server that stays reads `postgresql.conf.sample` line 60: `listen_addresses = '*'`; the image holds no init file (`/docker-entrypoint-initdb.d/` empty).

The drive: `scripts/race_inside.py base 10 runs/item2-base-natural-k6.jsonl 6`, container `spine-scratch-pg-8322` started with the harness's own flags (`docker run -d --rm -e POSTGRES_PASSWORD=scratch -e POSTGRES_DB=spine pgvector/pgvector:pg18`), then six shell loops inside it, each running BASE's probe back to back with `current_setting('listen_addresses')` and `pg_postmaster_start_time()` in the same call, stamped by the container's clock; on a loop's first true answer it sends one statement exactly as `psql()` sends a migration. Tally (`scripts/tally.py`, `evidence/item2-tally.txt`):
- `TOTAL {"starts": 10, "probe_true_on_temp_starts": 6, "first_true_on_temp_starts": 6, "follow_met_shutdown_starts": 6, "true_on_temp_polls": 10, "polls": 4563}`
- BASE's probe true on the temporary server (listen_addresses empty): 10 of 4,563 polls, in 6 of 10 starts; in each of those 6 the first true answer of the start came from the temporary server.
- Window from BASE's probe first true to the first answer of the server that stays (container clock, end of call to end of call), in the six starts where it opened: start 0 14.32 s, start 1 20.90 s, start 2 15.44 s, start 3 24.08 s, start 4 9.18 s, start 7 15.26 s (0 in starts 5, 6, 8 and 9, whose first true answer came from the server that stays). Per start, the tally's line, e.g. `start 3: polls 423 true 243 on_temp 3 on_real 240 first_true temp window_s 24.077 follows rc [2, 2, 2, 0, 0, 0]`.
- In each of the 6 starts the statement sent right after the temporary server's true answer exited 2 with `psql: error: connection to server on socket "/var/run/postgresql/.s.PGSQL.5432" failed: FATAL:  the database system is shutting down`; every statement sent after a true answer from the server that stays exited 0.
- Docker probe before the drive: 0.193 s. The drive's loops are six at once on a loaded host, so the windows measured are this host's under that load, not CI's.
Two host-side tries came first (one start each): `race_drive.py` polling by `docker exec` from the host every 40 ms (docker probe 2.89 s; each exec took about five seconds; no true answer on the temporary server; its in-flight cap was added after a first try queued thousands of polls and was stopped by me), and one in-container loop (no true answer on the temporary server). Their records: `runs/trial-base.jsonl`, `runs/trial-inside.jsonl`.

## 3 The change

`db/apply_harness.py`: the loop of BASE lines 713 to 721 moves into `wait_for_spine(runner=run, pause=time.sleep)` (head lines 675 to 706), which `main()` calls in its place (head lines 733 to 734: `if not wait_for_spine(): return 1`). Each of the ninety attempts runs BASE's query (`docker exec <container> psql -U postgres -d spine -qtAc "SELECT 1"`) and, when it exits 0, `docker exec -e PGPASSWORD=scratch <container> psql -h 127.0.0.1 -U postgres -d spine -qtAc "SELECT 1"`; both must exit 0; else `pause(1)`. After ninety, BASE's line `` db-apply: ✗ the scratch `spine` database never answered `` and False. The comment above the loop moves with it; its sentence "this waits for THE PROPERTY IT ACTUALLY NEEDS" is cut and replaced by the two answers and why. No sleep added, no migration retried.

Why the new wait cannot be true of the temporary server on this image: the entrypoint starts it with `-c listen_addresses=''` (line 298), so it has no TCP socket and `psql -h 127.0.0.1` is refused while it runs; the only server started after `docker_temp_server_stop` is `exec "$@"` (line 385), which listens on `'*'`, and nothing restarts it.

An image whose entrypoint has no temporary server: the first server to answer is the one that stays; if it listens on 127.0.0.1 (the PostgreSQL default `listen_addresses = 'localhost'` does) the wait ends at its first answer, as BASE's did; if it never answers over TCP the wait ends after ninety attempts with BASE's failure line and the leg exits 1; it cannot wait forever (ninety attempts, each `docker exec` bounded at thirty seconds by `run()`'s existing timeout, which raises the existing `✗ step timed out` exit). The witness `test_no_temporary_server_ends_at_the_first_answer` drives the first case; `test_no_server_ever_ends_with_the_failure_line` the last. No container drive of an image without a temporary server was made: a whole harness run took 400 to 540 seconds on this host tonight, and the clock went to the runs item 4 asks; this case rests on the reading above and on the witness.

## 4 The cure driven

The same program with the head's pair: `scripts/race_inside.py head 20 runs/item4-head-natural-k6.jsonl 6` (each loop runs BASE's socket query and, when it exits 0, the TCP query to 127.0.0.1 with the scratch password; a line is true only when both exit 0; identity from the TCP call; the socket half's identity kept beside it). Docker probe before: 0.162 s. `scripts/tally_head.py` (`evidence/item4-tally-head.txt`):
`TOTAL {"starts": 20, "pair_true": 600, "pair_true_on_temp": 0, "socket_true_on_temp": 18, "socket_true_on_temp_with_pair_true": 0, "starts_with_socket_true_on_temp": 12, "follow_nonzero": 0}`
- the head's pair was true 600 times, never with the temporary server answering;
- in 12 of the 20 starts the socket half (BASE's probe) answered from the temporary server, 18 times in all, and each time the TCP half was refused, so the pair was false;
- the 120 statements sent right after a loop's first true pair all exited 0 (`follow statements 120 exit 0 120`).

`python3 db/apply_harness.py` whole, `scripts/harness5.py`, in `F/wt-merged`: the head merged with main as it stood at the start of the runs (BASE; main then moved to `33b9030a3` and `3e25b552e`, neither changing any path under `db/`), with one scratch-only change, `CONTAINER = "spine-scratch-pg-8322"`, so that the runs touch no container but mine (the harness's own name is shared by every gate on this host). Five completed runs, each exit 0, each ending `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL` after `• 0137: …` and `• 0138: …` (`runs/item4-merged-*.log`):
- run 0, start 22:55:37Z, docker 0.485 s, `exit 0 duration 539.1s`;
- run 1, start 23:04:38Z: stopped by root at about 23:10Z (SIGTERM, `exit -15 duration 310.8s`) when the second harness's gate marker appeared; not a red and not counted; I removed the container it left;
- run 2, start 23:26:21Z, docker 1.648 s, `exit 0 duration 433.5s`;
- run 3, start 23:33:35Z, docker 0.414 s, `exit 0 duration 407.0s`;
- run 4, start 23:40:22Z, docker 0.261 s, `exit 0 duration 423.0s`;
- run 5 (in run 1's place, `runs/item4-merged-extra-0.log`), start 23:47:27Z, docker 0.423 s, `exit 0 duration 660.4s`.
BASE's file five times (`F/wt-base-run`, BASE with the same one-line container rename), five completed runs, each `exit 0` ending `db-apply: GREEN …` (`runs/item4-base-*.log`): run 0 start 23:58:29Z docker 0.521 s `duration 526.2s`; run 1 start 00:07:15Z stopped by root at about 00:08Z (`exit -15 duration 72.4s`), not a red and not counted, its container removed by me; run 2 start 00:26:58Z docker 0.061 s `duration 414.8s`; run 3 start 00:33:54Z docker 0.397 s `duration 447.1s`; run 4 start 00:41:23Z docker 1.818 s `duration 486.5s`; run 5 (in run 1's place) start 00:49:33Z docker 0.228 s `duration 649.2s`. None of BASE's five was red. That proves nothing either way: item 2 measured the window BASE's probe can fall into, and a whole harness run polls once a second by `docker exec`, so on this host a red at BASE is rare; the five greens neither show the fault absent nor the cure needed.

## 5 The witness

`packages/spine/tests/test_migrations.py` (chosen by search: `git grep -l -E 'apply_harness'` over `packages/spine/tests evals tools db` gives eleven test modules; only this one reads the harness's own bytes, at its test of `named=` citations, and no module imports the harness; it holds no database and no time bound) gains class `TestScratchReadinessWait`: a stand-in runner that answers each `docker exec … psql … -d spine` by the state of the current attempt (no server; the temporary server, which answers the socket query only once `spine` exists and never the TCP one; the server that stays, which answers both), a stand-in pause that advances the attempt, and stdout captured. Four tests: the wait does not return while only the temporary server answers and returns at the first attempt of the server that stays (and the stand-in did let the temporary server answer the socket query, so the test drove something); with no temporary server it returns at the first answer; with the temporary server forever, and with no server ever, it returns False after ninety pauses printing exactly BASE's failure line. No container, no time bound.
- Head, 3.14 (`evidence/item5-head-3.14.txt`): `Ran 4 tests in 0.141s`, `OK`, `exit 0`.
- BASE as it is (`F/wt-base-pure`, BASE plus the head's test module): `Ran 4 tests in 0.115s`, `FAILED (errors=4)`, each `AttributeError: module 'db.apply_harness' has no attribute 'wait_for_spine'` (the seam does not exist at BASE).
- BASE's logic behind the same seam (`F/wt-base`: BASE's loop lines 713 to 721 moved verbatim into a `wait_for_spine` of the same signature, scratch only): `FAILED (failures=2)`: `test_temporary_server_alone_never_ends_the_wait` `AssertionError: 5 != 11` (it returned at the first attempt the temporary server answered) and `test_temporary_server_forever_ends_with_the_failure_line` `AssertionError: True is not false`. Red on behaviour.
- Sabotages of my change at the head (`scripts/sab8322.py`, `F/wt-sab`, each applied alone and restored): S1 the TCP query deleted; S2 `-h 127.0.0.1` pointed at the socket directory `/var/run/postgresql`; S3 `and` turned to `or`. Each: `FAILED (failures=2)`, the same two tests, `5 != 11` and `True is not false` (`evidence/item5-sabotages.txt`).

## 6 The rows

Tree: `F/wt-rows`, the head `8b04398b3` merged with main `3e25b552e` (`git merge`, rc 0, merge commit `512b38e8e`, parents `8b04398b3` and `3e25b552e`; never pushed; a first build of it on `33b9030a3` was replaced before any row ran).
Search: `git grep -l -E 'apply_harness' <head> -- packages/spine/tests evals tools db` names eleven test modules, then `evals/run_evals.py`, two manifests, migration comments and records. Read for what each imports or runs: only `test_migrations` reads the harness's bytes (its line 1741 `read_text()`), and none imports it before this unit. Then, by the module-list note, modules that read or scan a path the unit changed: the register (`git grep -l CHECKER_CHANGES` gives `test_appeals` and `test_overlay_release`, both in comments only, and `test_landing_engine`, which writes fixture registers), the manifests folder (`test_landing_engine` opens `staging-1.toml` and `landing-engine.toml` by name only), and the tree-walking invariants the oracle runs over every added line.
- Kept: `packages.spine.tests.test_migrations` (the witness; reads and now imports the harness); `test_fictional_register` and `test_pii` (the oracle's pii-lint, over every tracked text the unit adds); `test_suite_integrity` (the suite's own structure, which a new test class enters); `test_tenancy_guard` (the walls' rule for any change that adds a SQL statement: the wait adds a second `SELECT 1`).
- Set aside: `test_console_escalations`, `test_graph_release`, `test_landing_control`, `test_memberships`, `test_policy_floors`, `test_reason_visible`, `test_rls_probe`, `test_schema_immutability`, `test_send_deferral`, `test_staging_kept` (they name the harness in comments or docstrings and neither import it nor read its bytes); `test_appeals`, `test_overlay_release` (the register in a comment); `test_landing_engine` (fixture registers, and only the two named manifests).
Each row: `scripts/rows.sh` → `scripts/runmod.sh` (SPINE_TEST_WORKER=8322, PYTHONDONTWRITEBYTECODE=1, one module at a time, whole; markers, the unittest count and the Docker probe read before each start; full output `runs/rows-<module>-<version>.txt`):
- `test_migrations-3.14: start 2026-11-15T01:00:29Z ceiling 1 oracle 0 docker 1.254684 Python 3.14.3 Ran 14 tests in 2.773s OK exit 0`
- `test_fictional_register-3.14: start 2026-11-15T01:00:36Z ceiling 1 oracle 0 docker 0.169699 Python 3.14.3 Ran 13 tests in 98.369s OK exit 0`
- `test_pii-3.14: start 2026-11-15T01:02:17Z ceiling 1 oracle 0 docker 0.694187 Python 3.14.3 Ran 18 tests in 119.628s OK exit 0`
- `test_suite_integrity-3.14`: the run started 01:04:23Z was stopped by root at about 01:07Z, not a red, not counted (`runs/rows-test_suite_integrity-3.14-stopped-by-root.txt`); run again: `test_suite_integrity-3.14: start 2026-11-15T01:46:33Z ceiling 2 oracle 0 docker 0.494969 Python 3.14.3 Ran 6 tests in 428.356s OK exit 0`
- `test_tenancy_guard-3.14: start 2026-11-15T01:32:34Z ceiling 0 oracle 0 docker 0.044763 Python 3.14.3 Ran 11 tests in 101.068s OK exit 0`
- `test_migrations-3.12: start 2026-11-15T01:34:20Z ceiling 2 oracle 0 docker 0.667993 Python 3.12.14 Ran 14 tests in 3.269s OK exit 0`
- `test_fictional_register-3.12: start 2026-11-15T01:34:26Z ceiling 2 oracle 0 docker 0.359318 Python 3.12.14 Ran 13 tests in 93.276s OK exit 0`
- `test_pii-3.12: start 2026-11-15T01:36:03Z ceiling 2 oracle 0 docker 0.191452 Python 3.12.14 Ran 18 tests in 89.704s OK exit 0`
- `test_suite_integrity-3.12: start 2026-11-15T01:37:39Z ceiling 2 oracle 0 docker 0.370721 Python 3.12.14 Ran 6 tests in 404.636s OK exit 0`
- `test_tenancy_guard-3.12: start 2026-11-15T01:44:26Z ceiling 2 oracle 0 docker 0.245462 Python 3.12.14 Ran 11 tests in 116.818s OK exit 0`
No red, so no classing was owed. `python3 tools/archmap.py --check` at the head: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `exit 0`.
What main moved after the rows tree's main: `git diff --name-only 3e25b552e 868ae69cb` names `session/HANDOFF_LOG.md` and 86 paths under `evidence/`, and nothing under `db`, `packages`, `tools` or the register (`… -- db packages tools exchange/CHECKER_CHANGES.md | wc -l` → `0`). Per module: `test_migrations` reads `db/migrations`, the harness and its own file (none moved); `test_suite_integrity` reads the test modules under `packages/spine/tests` (none moved); `test_tenancy_guard` reads SQL in `db/migrations` and the spine's modules (none moved); `test_fictional_register` and `test_pii` read every tracked file through `git ls-files`, so the log and the 86 evidence files are among their inputs and these two rows do not cover them; those files were gated by the landings that brought them, and CI's oracle re-reads them on this unit's pull request.

## 7 Survey of other waits

One row each, cure nothing (lines at BASE; main's landings since changed none of these files):
- `packages/spine/tests/db_util.py` `_fresh_container` lines 221 to 228: up to sixty `docker exec <c> pg_isready -U postgres` a second apart, then `time.sleep(2)`, then the first migration by `docker exec -i … psql` over the socket. The temporary server can satisfy `pg_isready` (it answers on the socket; this container sets no `POSTGRES_DB`, so its temporary phase holds no database creation, only the stop). What stands between it and the same failure: the two-second sleep alone; on this host the temporary server's stop took longer than that in my trials (in the first host-side trial the container log shows `shutting down` refusals from 21:37:32 to the stop at 21:37:34.855, and the server that stays ready at 21:37:37.610), so a loaded runner can meet the same `shutting down` or a missing socket. Not driven.
- `evals/tranche/run62.sh` lines 47 to 55: sixty `pg_isready -q` a second apart with no sleep after, then every migration by `docker exec -i … psql` over the socket. Same exposure, without even the sleep. A hand-run script (not named by the oracle or any workflow; `git grep run62 -- .github evals/run_evals.py scripts` prints nothing).
- `.github/`: no workflow starts a database service or waits for one (`git grep -n -i -E 'postgres|pg_|docker' -- .github` names only `deploy-gate-a.yml`'s `docker build` and `docker push`); CI's databases are the harness's and `db_util`'s own containers.
- `scripts/`: no database wait found by `git grep -n -E 'pg_isready|SELECT 1"|docker run'`.

## 8 Ruling 64 table

What the db-apply leg checks, around the wait, at BASE (`4c3a9b289`) and at the head (`8b04398b3`):
- docker daemon unavailable → exit 1 with the protocol lines: BASE 678 to 682; head 712 to 716; unchanged.
- egress probe or pull failure → exit 1: BASE 685 to 692; head 719 to 726; unchanged.
- `docker run` failure → `run(check=True)` raises: BASE 695 to 697; head 729 to 731; unchanged.
- a `docker exec` of the wait exceeding thirty seconds → `✗ step timed out` exit: BASE 714 to 716 through `run()` 173 to 177; head 696 to 702 through the same `run()` (now two calls per attempt, each bounded at thirty).
- the wait never satisfied → `` db-apply: ✗ the scratch `spine` database never answered ``, exit 1: BASE 719 to 721 after ninety attempts; head 705 to 706 and 733 to 734 after ninety attempts.
- the wait satisfied → the migrations and every probe, from `captured.migrations` on: BASE 723 onward; head 736 onward; byte-identical (the diff of the file has no hunk after the call).
What changed: only when the wait is satisfied: BASE, the socket query alone; head, the socket query and the TCP query in the same attempt. A run the head's wait admits is a run BASE's wait admits (the head's condition implies BASE's), so nothing a landing had to pass before is easier to pass now; a container whose server answers on the socket and never on TCP is now refused where BASE went on. The longest the wait can take before it gives up grows (two bounded calls per attempt). The module's assertion count (`scripts/asserts8322.py`, `evidence/asserts.txt`): BASE `assert call sites 34; test methods 10; 'skip' occurrences 3`; head `assert call sites 50; test methods 14; 'skip' occurrences 3`; `git diff` of the module removes 0 lines.

## 9 Screens and scans

Over BASE..`8b04398b3` (`evidence/scans/`), tools run as installed:
- `r241_screen.py <clone> <head> --frm <BASE>` (sha256 e712834801a0dfbe…): `FAILING HITS: 6 | by class: {'BRANCH-MESSAGE': 1, 'PRIOR': 5} | T1 1 T2 5 | messages 3`, exit 0; no NEW row. Locations: BRANCH-MESSAGE commit message 1 (`78d48248e`) line 8; PRIOR `tools/landing/manifests/db-apply-readiness-race.toml:39` and `:63`, `exchange/CHECKER_CHANGES.md:3897`, `:3898`, `:3902`.
- `push_scan.py` (sha256 9e80d041a1f4b4c9…): `push set 4c3a9b289..8b04398b3: 26 objects {'commit': 3, 'tree': 17, 'blob': 6}; commits 3`, `walled paths: 0`, `hits by class: {'person-data:email': 3}` at the three commit messages (the no-reply co-author trailer); exit 0.
- `wall_paths.py` (sha256 ec76e45ba034bf66…): `wall paths: 0 of 4 changed paths; control-character paths: 0`, exit 0.
- `person_terms.py` range mode (sha256 2187bec73edf7ae0…): `person terms: NEW 0, INHERITED 0, over 26 new object(s) of 4c3a9b289..8b04398b3`, exit 0. File mode over this report and its save: `COMPLETION.json` (`person_terms_file_mode`).

## 10 Manifest and records

`tools/landing/manifests/db-apply-readiness-race.toml`, modelled on `records-gate-route.toml` and `banner-copies-endings.toml` at BASE: title and substance stating the ordinary path; branch; `tip = "self"`; base BASE; rulings `64 286` with their cites (`exchange/RULINGS_2026-09-24.md:78` opening `## 64 · `, `exchange/RULINGS_2026-10-14.md:31` opening `**286 — `); `[records]` with `final_maker` `exchange/session-2026-10-11-claude/M-DB-APPLY-READINESS-RACE-8322-report.md`, `sha256 = "at-dry"`, `lane = []`, `not_carried = []`; one `[[merge.file]]` row, the register's `register-append` with `clean_ok`; `revert` in the precedent's reviewed-reversal form. The both-sides set (merge base BASE; the unit's 4 paths against main's name list at each reading up to `868ae69cb`, intersection none): no other row owed. The register entry: main's form asks one for this path: `evals/check_landing.py` holds no rule naming the register or `db/` (its checks are sealed paths, append-only, trailers, digests, person data, the trail); the register's own head says every change to a checker or gate that lands by the hand is entered, and each of main's last three landings that changed `db/apply_harness.py` (`dde7590` F-3, `1a5434f` F-2, `4f1b815` F-B1) added an entry to `exchange/CHECKER_CHANGES.md` in the same landing. So one entry is appended (provisional 66), with a reviewed-reversal revert line. `ARCHITECTURE_MAP.md`: `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `exit 0` (unchanged, not in the diff). The save `saves/M-DB-APPLY-READINESS-RACE-8322-report.md` (the unit-form line, one empty line, this file's bytes) is written by `scripts/close.py` and copied into my stand-in hand `F/s/hand` only (a byte copy of H's record folder, `diff -rq` rc 0); its check with control: `COMPLETION.json`. Nothing was put in H's record folder.

## 11 Sweep

Every sentence the unit adds, read against main `868ae69cb` (whose landings since BASE changed none of the files they describe): the comment above the wait, the function's docstring, the test class's docstring, the register entry, the manifest's fields, the commit messages. The false sentence of BASE's comment ("this waits for THE PROPERTY IT ACTUALLY NEEDS: that the `spine` database exists and answers a query"), false after item 2, is cut and replaced by the two answers. The rest of BASE's comment is kept as written; its `db_util.start_db()` `sleep(2)` reference is still true at main (item 7). "only the server started after that answers over TCP" is true of this image (lines 298, 385; conf sample line 60) and is stated of "the entrypoint". The register entry's "What now refuses that passed" (a server that answers on the socket and never on TCP) is driven by `test_temporary_server_forever_ends_with_the_failure_line`; its "Ceiling" (two bounded calls per attempt) is read from the code. No sentence states main's state; no count the engine prints is typed.

## 12 Two dries

`scripts/dries.py` (8282's, re-pointed; `scripts/SOURCES.txt`): stand-in origins (bare repositories sharing my clone's objects) holding main as it is (i) and main plus one `land:` commit appending one fictional register entry (ii), each with my branch at the head; the stand-in hand `F/s/hand` (a byte copy of H's record folder, plus the save); `check` then `dry` under main's engine and under the head's engine (the unit changes no engine file, so the two are the same bytes); main's `carry.guard` over each dry's texts. All on local date 2026-11-15.
The interim pair on the main of the hour, read immediately before: `3e25b552e6e5472707296d6f68d5093a53110a17	refs/heads/main` at 00:11Z (05:39 IST), over an interim save of this report (`dries/interim2.log`):
- `stand-in i engine main check: exit 0 | CHECK: every pre-merge refusal passed for DB-APPLY-READINESS-RACE on main at 3e25b552e; register entry 66 is next; nothing written`
- `stand-in i engine main dry: exit 0 | DRY RUN — nothing written in <clone>. Would insert 69 banner lines + 1 blank at fix_plan.md line 19, directly under the Now anchor (longest line 78); would append the six-line entry after the log's line 1981. The code PR: its diff, measured as the CI door measures it, is 60,258 bytes, … | PACKAGE 7390ceb652288043`; landing message 9,803 bytes; `guard i main: rc 0 | … guard passed over 8 texts`
- `stand-in ii engine main check: exit 0 | CHECK: every pre-merge refusal passed for DB-APPLY-READINESS-RACE on main at 6093d6e2e; register entry 67 is next; nothing written`
- `stand-in ii engine main dry: exit 0 | … 60,261 bytes … | PACKAGE 1aeb837631571d9b`; landing message 9,815 bytes; guard rc 0.
- The head's engine: the same CHECK lines and the same PACKAGE on each; `END … worst 0`.
An earlier pair on BASE (`dries/interim.log`, 22:23Z) also exited 0 (PACKAGE `32fb967f309199ab` and `daebe3af74312bcd`), after two refusals of my manifest by `check` that the second and third commits cured.
The final pair runs after this file's last byte over the save of these bytes (`scripts/close.py`); its lines, main read immediately before, the local date and each landing message's byte length are in `COMPLETION.json` (`final_dries`). The PACKAGE moves with the report's final bytes, so the final pair's PACKAGE differs from the interim pair's.

## Waits

- HOLD-READERS-6319 stood at my precondition reading (21:29:20Z) and was gone at 21:31:06Z; I started no container before 21:31:06Z.
- HOLD-READERS-6319 again from before 21:41:51Z to 21:44:51Z: my in-container trial's runner waited (recorded by it).
- GATE-ACTIVE from 22:09:11Z (my item-2 runner's first reading of it) to 22:28:12Z (its resumption): the tenth start of item 2 waited; no test, module or container of mine ran in it.
- GATE-ACTIVE from 23:07:56Z (root's message; root stopped my merged harness run 1 at about 23:10Z) to 23:26:19Z (`WAIT 2026-11-14T23:09:48+00:00 -> 2026-11-14T23:26:19+00:00` in my runner).
- HOLD-READERS-6319 and GATE-ACTIVE from about 00:08Z (root stopped my BASE harness run 1) to 00:26:58Z (`WAIT 2026-11-15T00:08:28+00:00 -> 2026-11-15T00:26:58+00:00`).
- HOLD-READERS-6319 and GATE-ACTIVE from about 01:07Z (root stopped my `test_suite_integrity` 3.14 module, started 01:04:23Z; recorded `runs/rows-test_suite_integrity-3.14-stopped-by-root.txt`, not a red, not counted) to 01:32:34Z (my rows runner's next start; its last `WAIT` line 01:32:03Z).
Total, from the listed ends: 3 min 0 s + 19 min 1 s + 18 min 23 s + 18 min 30 s + 25 min 10 s = 84 min 4 s (the hold standing at my precondition reading, gone by 21:31:06Z, is not counted: nothing of mine was waiting on it). Mandatory stop, extended by the waits: 02:52:52Z. No ceiling wait (the unittest count read 0 to 2 at every start).

## Not established

- CI: nothing ran on Linux; the 3.12 rows are the macOS venv. The race's rate on CI's runners is not measured; my windows are this host's, with six probe loops loading the container.
- Whether BASE's probe, polled by `docker exec` from the host as the harness polls, meets the temporary server on this host: two host-side tries saw no such answer (each exec took seconds on a saturated Docker VM); the in-container drive is the measurement.
- That BASE's whole harness can go red on this host: its five completed runs were green (item 4); the fault is shown by item 2's drive, not by a red BASE run here.
- An image without a temporary server was not driven (item 3).

## Slips

- At 22:40Z I started a one-second `docker run --rm --name spine-scratch-pg-8322 … sh -c grep` while my item-4 drive held that name: Docker refused it with a name conflict and nothing ran; I ran the same read under `spine-intake-test-pg-8322` (one second, removed), beside the drive.
- One command wrote a scratch file at `/tmp/x` (empty, removed in the same command) outside my folder.
- My first trial of `race_drive.py` queued polls without bound; I stopped it by its task, removed its container, and checked no process of it remained.
- Two manifest commits followed the first: I committed the manifest before running `check` on it, and the engine refused it twice on its wording of the loopback address.
- Commits carry the host's default author identity (as the precedent makers' do).

## For root

- Your reading holds, driven: BASE's probe met the temporary server in 6 of 10 starts here and the next statement met "shutting down" every time; the temporary server runs with `listen_addresses=''` (entrypoint line 298).
- The cure asks the same query over TCP to 127.0.0.1 in the same attempt; 20 starts, never true on the temporary server; 5 whole runs green at merged.
- Branch head `8b04398b3`, not pushed; main moved three times under it with no path of mine touched; no replay, no both-sides row.
- The register entry is owed by main's form (three precedent landings on the harness each carried one); it is appended as provisional 66.
- The worst-case wait before the failure line grows (two bounded calls per attempt); attempts and pause unchanged.
- Survey: `db_util._fresh_container` and `evals/tranche/run62.sh` wait on `pg_isready`, which the temporary server satisfies; db_util's `sleep(2)` is all that stands between it and the same failure. Not cured, not driven.
- The harness's container name is shared by every gate on this host: I ran it only under a scratch rename.

COMPLETE
