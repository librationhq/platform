# DOOR 4564: the standing worker survives a database restart (G-J4-d; maker 4559)

I wrote this report on 2026-09-25; the clock read `2026-09-25T18:03:14Z` in the command that wrote it. Door: worker 4564 (Opus 5.5, xhigh). I made nothing in this unit and spawned no agents. I worked in a throwaway worktree: `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4564-worker-restart`, detached at the tip. The brief told me to swap `packages/spine/worker.py` there for the red run and the sabotages. Each swap was restored from a scratch copy of the tip's bytes (`cmp` exit 0), and `git status --porcelain` was empty afterwards. I removed the worktree at the end. I used only the container `spine-intake-test-pg-4564` (port 10065) and removed it at the end. Every driver, diff and run log named below is in `<scratchpad>/4564/`, where `<scratchpad>` = `/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad`. None of them is committed.

## 1 · The tip and the bytes

- `git fetch origin`, then `git rev-parse` at 17:31:52Z:
  - `origin/claude/worker-db-restart-4559` = `f3051bc205f7b7c2e1d1aab04c45a6262f795255`, the brief's tip.
  - `origin/main` = `96a6c05129f70a03cc4f224ec58ea096cd113305`, its one parent.
  - `origin/claude/land-m4-j4-2026-09-25` = `9dbf34ed325cd9b517d380628e59a012d8d9a421`.
- `git diff --numstat origin/main HEAD`:
  - `129 0 packages/spine/tests/test_worker_seams.py`
  - `18 1 packages/spine/worker.py`
  - No other path changed, so there is no migration, no dependency and no sealed path.
- The sha256 of `worker.py` at HEAD is `2e8eac4d783b4c10…`, which matches the maker's §5.
- **The only non-comment product change** is `worker.py:1543-1545`, inside `beat`'s `organ()`, after its `try/except`:
  ```python
  if conn.closed:
      raise psycopg.OperationalError(
          f"the connection closed during the {name} organ")
  ```
  Everything else in `worker.py` is docstring or comment: the module's paragraph at 236-238, `beat`'s at 1508-1510, and the comment block at 1534-1542. `run_forever` (2079-2120), `_connect` (352) and `_mark_beat` (1466) are byte-identical to main's. The commit message's claims about the change match the diff.

## 2 · The cure's shape: keyed on `conn.closed`, and that is right

`conn.closed` in psycopg 3.3.4 (the pinned version, `pyproject.toml`, CI's install line) is `return self.pgconn.status == BAD`. I printed its source from the installed package.

**Probe** (`probe_shape.py`, `probe_kill.py`; my container only; each on a `worker._connect` connection). Its output, copied:

| # | what I did | exception (in `WORLD`?) | `closed` after |
|---|---|---|---|
| P1 | `SET statement_timeout=100; SELECT pg_sleep(1)` | `QueryCanceled` (True) | **False**, status OK |
| P2 | `lock_timeout=100` against an `ACCESS EXCLUSIVE` holder | `LockNotAvailable` (True) | **False** |
| P3 | a crosswise deadlock inside `conn.transaction()` | `DeadlockDetected` (True) | **False** |
| P4 | `pg_cancel_backend` from another session | `QueryCanceled` (True) | **False** |
| P5 | `pg_terminate_backend(pid,5000)` while idle, then use | `AdminShutdown` (True) | **True**, BAD. Before the use: **False** |
| P6 | terminated mid-statement inside `with conn.transaction()` | `AdminShutdown` (True) | **True** |
| P7 | terminated while idle, first use inside `conn.transaction()` | `AdminShutdown` (True) | **True** |
| P8 | terminated, then three uses each swallowed by `except Exception` | `AdminShutdown`, `OperationalError` ×2 | **True** |
| P9 | `docker restart` of the server, then use | `AdminShutdown` (True) | **True**. Before the use: **False** |
| P10 | `docker kill` (SIGKILL) of the container, then use | `AdminShutdown` "unexpected postmaster exit" (True) | **True** |

**So:**
- **A statement timeout, a lock timeout, a deadlock and a `QueryCanceled` all leave the connection live.** Each stays one organ's error, as the comment says.
- **A terminated backend, a server restart and a killed server all set BAD.** This happens at the next use, including inside `with conn.transaction()`: psycopg's rollback on a BAD connection does not reset the status (P6, P7).
- **libpq does not notice a death asynchronously** (P5 and P9, "before the use: False"). That is why the check has to follow an organ that used the connection, and it does.

**The paths that leave `closed` False after a real death:**
- **(i) A death that no organ touched in this beat.** The mark (`worker.py:1632-1635`) is outside `organ()`, and its own `except Exception` swallows. A death first noticed by `_mark_beat` therefore raises only at the next beat's first organ that uses the database: one interval later, 30 s by default.
  - That delay is bounded. It is not a wedge: `lifecycle`, `last_inch`, `chain`, `workorder` and `stale` take no seam, so they always run.
  - `organ()`'s two early returns, `_stop_requested()` and an unconfigured seam at 1521-1526, skip the check. That is harmless, because such an organ never touched the connection.
- **(ii) A half-open socket.** This is the maker's named ceiling. I did not drive it (see Could not verify).

**Does the raise reach `except WORLD` in every mode?** Yes.
- It propagates from `organ()` to `beat` to `run_forever:2101`, which sits inside the `try` whose `except WORLD` is at 2106. `psycopg.OperationalError` is in `damper.WORLD` (`intake/damper.py:139`). Nothing in `beat` wraps the `organ(...)` calls.
- **Standing:** the handler logs, closes, sets `conn = None`, sleeps `BACKOFF_SECONDS` and reconnects (2107-2117). Measured in §4.
- **`--once`:** `if once: raise` (2115-2116) sends it out of `main`, so the exit is non-zero with a traceback.
  - I judge this **an ordinary consequence, not a behaviour change for him to rule on.** That branch is the module's own designed posture for a world failure under `--once`. It is already the path a `_connect` failure takes.
  - Before the cure, the same beat exited 0 with every organ in `errors`: a success code over a beat that ran on a corpse.
  - No product or infra caller runs `--once`. `infra/fargate.tf:56` runs the standing form. The tip has three test call sites of `main(["--once"])` (`git grep -e '--once'`). `test_living_loop.py:1677` and `test_worker_seams.py:289` (`ProcessEntryAnchors._main`) run on a live database. `test_worker_seams.py:244` is refused at boot before any connection, with `_connect` a tripwire.
  - It should be disclosed in the landing's record (A2).

## 3 · Red first, re-driven, and the sabotages (S1)

Each variant is one hunk applied by `sabotage.py` to the tip's bytes. Each diff is kept as `<variant>.diff`; its sha256 is given as the first 16 hex. Each run was `SPINE_TEST_WORKER=4564 PYTHONPATH=<wt> python3 -m unittest -v packages.spine.tests.test_worker_seams.StandingWorkerReconnects > run_<v>.out 2>&1`, and each exit status was read as `rc=$?` before any other command.

| variant | the one hunk | exit | result line | which test, verbatim |
|---|---|---|---|---|
| **s0 the cure removed** (`3cda5617243a3106`) | the three lines deleted; the test kept. The non-comment diff against main is then empty | 1 | `Ran 2 tests in 89.847s` / `FAILED (failures=1)` | F1: `AssertionError: unexpectedly None : its connection terminated, the worker never reconnected: the mark stood at 2026-09-25 17:38:49.074749+00:00 for 60 s`. That is the maker's sentence. F3 `ok` |
| **green** (the tip, restored) | none | 0 | `Ran 2 tests in 87.359s` / `OK` | both `... ok` (17:40:13Z–17:41:41Z) |
| **(a) keyed on `isinstance(exc, WORLD)`** (`1b9522af5078f684`) | check removed; `if isinstance(exc, WORLD): raise psycopg.OperationalError(...)` in the `except Exception` branch | 1 | `Ran 2 tests in 92.681s` / `FAILED (errors=1)` | **refused by F3**: `psycopg.errors.QueryCanceled: canceling statement due to statement timeout` then `psycopg.OperationalError: the connection closed during the lifecycle organ`. F1/F2 `ok` |
| **(b) raises `RuntimeError`** (`b763571ac64d7d4a`) | `psycopg.OperationalError(` → `RuntimeError(` | 1 | `Ran 2 tests in 87.226s` / `FAILED (failures=1)` | **refused by F1**: `…the worker never reconnected: the mark stood at 2026-09-25 17:43:41.755688+00:00 for 60 s` |
| **(c) check inside the `except` branch only** (`06952e93164f191e`) | the check moved under `except Exception` | 0 | `Ran 2 tests in 85.661s` / `OK` | **passes** |
| **(d, mine) the reconnect keeps the corpse** (`304a51b997b7dcf4`) | `run_forever`'s `conn = None` deleted from the `except WORLD` branch | 1 | `Ran 2 tests in 81.864s` / `FAILED (failures=1)` | **refused by F1**: `…the mark stood at 2026-09-25 17:46:30.397788+00:00 for 60 s` |
| **(e, mine) the check only after the mark** (`f2760bae2770fa6c`) | the organ check removed; `if conn.closed: raise psycopg.OperationalError(...)` before `beat`'s `return out` | 0 | `Ran 2 tests in 83.796s` / `OK` | **passes** |

After the batch: `restored-cmp-exit=0`, and `git status --porcelain` printed nothing.

**What the two passes mean.** The class pins three things: the reconnect happens (s0, b, d), a live connection's error stays one organ's (a), and the raise is in `WORLD` (b). It does **not** pin *where* the raise happens:
- **(e)** runs every later organ against the corpse and raises at the end of the beat.
- **(c)** misses a death that an organ's per-card `except` swallowed while the organ still returned normally. The next organ that raises, or the next beat, catches it instead.
- **Neither contradicts a sentence the docstrings or the comment make.** Under both, "a connection closed under an organ raises out of the beat, as `OperationalError`, for `run_forever` to reconnect" (`beat`'s docstring) and "keyed on `closed`" still hold.
- **(c) does defeat a sentence in the maker's report** (§2: "So it also catches a death that an organ's inner per-card `except Exception` swallowed while the organ still returned normally"). That sentence is true of the code by reading (the check follows every branch), but no witness holds it. That is advisory A4, not a finding against a docstring.

**S2** (no E\* test refuses these sabotages) was not measured by the maker and not by me.

## 4 · The witness's honesty

**The F1 kill cannot reach the test's own reader or another shard.**
- The kill (`test_worker_seams.py:575-580`) runs on a connection to `db_util.DSN`, which is the shard's own server (`db_util.py:24-27`: container `spine-intake-test-pg-<SPINE_TEST_WORKER>`, port `5501+N`).
- It excludes its own `pg_backend_pid()`, and `backend_type = 'client backend'` excludes the server's own processes.
- `_mark` (526-535) opens its connection in a `with` block, which closes it before returning, so no reader is open when the kill runs.
- `ProcessEntryAnchors`'s class connection is closed by its `addClassCleanup` before this class's `setUpClass`, and `start_db()` replaces that container anyway.
- My timing driver's kill counted `killed=1` in both runs: the worker's one connection. That also makes the test honest in the other direction. The mark can move after `dead` only on a new connection, and F4's "≥ 2 reconnect lines" check backs it.

**F2's `docker restart` cannot hit a neighbour.**
- The CI shards are separate jobs on separate `ubuntu-latest` runners (`ai-code-gates.yml`, job `gates`, `runs-on: ubuntu-latest`, `matrix.shard: [1..6]`, `SPINE_SHARD_INDEX: ${{ matrix.shard }}`).
- `statespec_shards.run_shard` gives each shard `SPINE_TEST_WORKER=<k>` (`evals/statespec_shards.py:351`), so its container is `spine-intake-test-pg-<k>`.
- Locally, `land.sh` runs the six shards on one machine but in six containers, and `docker restart` names only `db_util.CONTAINER`. So F2 restarts its own container on CI and locally.
- The residual is the pre-existing one: two processes given the same worker id already destroy each other through `start_db()`'s `docker rm -f` (`statespec_shards.py`'s "HONEST RESIDUAL").
- At n = 6 today, `test_worker_seams` is the **last** of shard 3's 22 modules (`discover()`/`partition()` driven by import, `problems []`). Nothing in its shard runs after it on the restarted container. The partition moves when journey 4's module lands.

**The 60 s bound per leg.** `measure_recovery.py`, my container, the tip's bytes, output copied:
- beats `mark-to-mark gaps (s): 1.02, 1.02, 1.02, 1.02`, so a beat takes about 0.02 s here;
- `F1 run 1: killed=1; mark moved 31.2s…` and `F1 run 2: killed=1; mark moved 30.7s…`;
- `F2 run 1: docker restart exit=0 took 0.3s; mark moved 30.3s…` and `F2 run 2: … 30.2s…`;
- `worker exit=0; reconnecting lines=4`.

Recovery is `BACKOFF_SECONDS` plus one beat. **The slack is 28.8–29.8 s** against the 60 s bound, which is roughly what the maker reported (27 s). A CI runner would have to add about 29 s to one beat plus one connect before the bound bites. I did not observe a CI runner.

**The shard's runtime against the oracle's timeout.**
- The cap is `run_evals.py:267`, `subprocess.run(..., timeout=1800)` per oracle row. The `spine-statespec` row is `python3 evals/statespec_shards.py` (`run_evals.py:65`). The `gates` job sets no `timeout-minutes`.
- Shard 3's "Run the oracle" step on the three latest green `main` runs, from `gh run view <id> --json jobs` (`ci_<id>.tsv`):
  - **574 s** on 36145808852 (head `96a6c051`);
  - **522 s** on 36139260366 (head `f714b7ff`);
  - **604 s** on 36136111431 (head `7ce68558`).
  - The largest step of any shard in those three runs is 784 s (shard 2, 36145808852).
- The class ran 81.9–92.7 s in my seven runs; green was 87.359 s. So shard 3 lands near 600–700 s (522 + 81.9 to 604 + 92.7), and even the slowest shard plus the class is under 880 s (784 + 92.7). That is **well inside 1800 s**. The step also contains the oracle's other rows, so the statespec row alone is smaller still.

**One imprecision (A8).** Under (b) the process *died*, but F1's message says "the worker never reconnected: the mark stood…". The failure is right; the cause is not distinguished.

## 5 · Isolation in one process

`iso_run.py` loads the three modules into one `unittest` suite, in the order given, runs it, and then prints what the process still carries: whether `worker._expire` is the original function object, `worker._STOPPING`, the live threads and the runner's children. `iso_both.sh` then counts `packages.spine.worker` processes whose environment names my port (10065) and lists my container.

**Forward** (`test_worker_seams`, then `test_living_loop`, then `test_terminal_organ`), 17:54:33Z–17:57:19Z, `exit=0`:
```
Ran 58 tests in 166.184s
OK
RESULT: ran=58 failures=0 errors=0 skipped=0 ok=True
_expire is the original: True (function)
worker._STOPPING: False
threads alive: ['MainThread']
child processes of this runner: []
```
Afterwards, worker processes on port 10065: `0`. My container: none listed, because `test_terminal_organ`'s `tearDownClass` runs `stop_db()`.

**Reverse** (`test_terminal_organ`, then `test_living_loop`, then `test_worker_seams`), 17:57:19Z–18:00:24Z, `exit=0`:
```
Ran 58 tests in 184.251s
OK
RESULT: ran=58 failures=0 errors=0 skipped=0 ok=True
_expire is the original: True (function)
worker._STOPPING: False
threads alive: ['MainThread']
child processes of this runner: []
```
Afterwards, worker processes on port 10065: `0`. My container: `spine-intake-test-pg-4564 Up 32 seconds`.

**Nothing leaks from the new class.**
- The `_expire` patch is undone by its `with` block.
- No standing worker survives. The green path stops it by SIGTERM; a failing test's `reap` cleanup kills it.
- The test process's own `_STOPPING` is untouched, because the signal goes to the child.
- `test_living_loop` sets `os.environ["SPINE_DATABASE_URL"]` and `SPINE_TENANT_ID` in-process and never restores them. That predates this unit, and it cannot reach the new test, which builds its child's environment explicitly (the reverse order is green).

**The one thing left is the container, in the reverse order only.** `test_worker_seams` never calls `stop_db()`: neither `ProcessEntryAnchors` (before this unit) nor the new class does. So when the module runs last in a process, its container is left behind, already restarted by F2. That is the suite's known pattern (`statespec_shards.sweep`'s docstring: "35 classes never stop the container they started"). The sharded runner's `sweep()` removes it by name; a hand-run leaves it (A10).

## 6 · The maker's open concerns, judged

1. **SIGTERM during the backoff.** I measured it with `measure_sigterm.py`: `docker stop` of my server under a standing `--interval 1` worker, SIGTERM once the worker has noticed, then time the exit.
   - **Cured:** `reconnect line seen before SIGTERM: True (0.8s after stop)`, then `45 s after SIGTERM with the database down: exited=False`. After `docker start` at 45.3 s: `exited=True rc=0 59.9s after SIGTERM`.
   - **Pre-cure (s0 applied, then restored, `cmp` 0):** `exited=True rc=0 after 0.6s`, `reconnecting lines=0`.
   - So the stop during an outage goes from 0.6 s to "not until the database answers". This is a real, newly reachable regression, and it is honestly disclosed.
   - **My judgment: a follow-up unit, advisory here, not blocking.**
     - No transaction is open during the backoff: `conn` is closed and set to `None` before the sleep. A supervisor's SIGKILL, ECS's default after 30 s (`fargate.tf` sets no `stopTimeout`: `git show <tip>:infra/fargate.tf | grep -i 'stopTimeout\|stop_timeout'` found nothing in its 97 lines, grep exit 1), therefore loses nothing. The module's own posture says a supervisor restarting a dead worker is recoverable.
     - The deploy check that depends on a clean exit (`infra/README.md` step 5, "stop the task once and watch it exit SIGTERM-clean between organs") runs with the database up. There the cure changes nothing: F4 exits 0.
     - Blocking would hold a P1 cure (a worker that never recovers) hostage to a P2 one-line follow-up. The follow-up: check `_stop_requested()` in the `WORLD` branch before and after the sleep, and sleep in slices. Its witness would be this driver's shape.
2. **`--once` exits non-zero on a mid-beat death.** Judged in §2: an ordinary consequence of `run_forever`'s own `if once: raise`, and arguably a correction, since before it was a 0 over a dead beat. Disclose it; no fork.
3. **The beat that noticed the death is not logged as a beat.** Confirmed by reading.
   - `beat` raises before `_log_beat` (2101-2102), so that beat's `out` is dropped, including what earlier organs moved in it. `run_forever` logs only `type(exc).__name__` (2107-2108), so the organ named in the new message never reaches the log.
   - That is operator readout, not data: the rows are in the database. Advisory (A7). Logging `exc` rather than its class name would carry the organ.
4. **The half-open-socket ceiling.** It predates the cure (a half-open socket hangs any organ with or without it), and the `ponytail:` line names it. I did not drive it.
   - By reading only: libpq's keepalives default on, with the OS idle time, and `_connect` sets none. On a Linux task, a partition would therefore surface after TCP's retransmission or keepalive give-up (minutes to hours), not never.
   - That is a claim from defaults, **not a measurement**. A follow-up (`keepalives_idle`/`tcp_user_timeout` in the DSN) is the maker's own upgrade path.
5. **Journey 4's docstring goes stale.** The exact bullet that becomes false is in `packages/spine/tests/test_journey_4_maintainer_recovers.py` on `claude/land-m4-j4-2026-09-25` (`9dbf34ed`), lines 47-55, under "LEGS NOT WALKED":
   > `* **a database restart under a standing worker** (J-4's "restarts are handled"): `beat` isolates every organ's exception, the world's included, so `run_forever`'s `WORLD` reconnect never fires. Measured by the maker's probe on a bare campus, not by this module: … its mark never moved again (40 s observed, past `BACKOFF_SECONDS`). Owed: a world failure inside a beat reaches the reconnect;`
   - The same branch's `exchange/CAPABILITY_LEDGER.md:325` (the `G-J4-d` row's capability, "today beat's organ isolation catches it, every organ reports OperationalError on every beat and the mark never moves again") becomes false with it.
   - Whichever lands second must correct both (A5).
   - On `main`, `evidence/maps/journeys-2026-09-24.md:687` ("**Database restart: handled** (reconnect loops)") becomes true only when this lands, and only up to concern 4's ceiling.
6. **CI not observed.** The same holds for me. I parsed both changed files under `/opt/homebrew/bin/python3.12` (`3.12 parse ok`, exit 0 for each) because CI runs 3.12. I did not run the class under 3.12 (no psycopg installed for it) or on Linux.

## 7 · The walls

- `python3 -B <wt>/evals/check_landing.py --base origin/main --head HEAD` ran as its own command, `rc=$?` → **`check-exit=0`**:
  ```
  • sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
  • append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  • trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  • digests: ✓ 0 claim(s) added, 0 checkable against the tree
  • person-data: ✓ clean over 147 added line(s) in 2 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
  check_landing: ✓ all five checks clean
  ```
- `python3 -B <wt>/tools/archmap.py --check` → **`archmap-exit=0`**, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- **No migration, no dependency:** `--numstat` names two paths, neither under `db/migrations` nor a `pyproject.toml`.
- **Fictional data:** the witness uses the 0001 seed campus `db_util.TENANT` and no person. The person-data check is clean.
- **Porcelain:** `git status --porcelain` printed nothing after the sabotage batch, after the pre-cure SIGTERM run's restore, and after the isolation runs (each time it printed `porcelain-end` with nothing before it).
- **Containers and processes:** `docker rm -f -v spine-intake-test-pg-4564` → `rm-exit=0`. `docker ps -a --filter name=spine-intake-test-pg-4564` → 0 lines. Worker, unittest and driver processes naming port 10065 → `0`. `git worktree remove` → exit 0, and `worktree list | grep -c door-4564` → `0`. The branch under review still reads `f3051bc205f7b7c2e1d1aab04c45a6262f795255` on the remote (`git ls-remote`, 18:01:04Z). I wrote nothing to `main` or to the branch.

## 8 · The proposed row

**AMBER is right, and the ledger's own rules force it regardless of the three reasons.**
- `test_capability_ledger.py`'s `HEDGED` names the whole module `"tests/test_worker_seams.py"`. The rule refuses "GREEN resting only on witnesses a door could not verify", and both witnesses are in that module.
- GREEN also needs a witness that is E\* or carve-out. Neither test is in E\* (TESTING_DOCTRINE §2, §8.7: E\* grows only by a dated append).

The three reasons, each against what the witness proves:
1. **"No door has run the witness."** It was true when written. A door has now run it (this report), so the hand should drop this reason when the row lands, or it goes stale on arrival.
2. **"No §2 artifact: the mark is read back by SQL."** True. The mark does have a reader, the console's `/health` read of `last_beat_at` (`api/console_api.py:419-439`), and the witness does not use it. Reading the mark through that route is the upgrade path to a §2 artifact. It would still not be E\* until a dated append admits it.
3. **"The module is HEDGED."** True and binding, though the hedge's ground is the OpenSSL verifier path and this class never drives it. The maker says so. Making the hedge per-test is a checker change for the hand.

**The row's text, checked against `_check_row` on the j4 branch by reading:**
- `packages.spine.worker::beat` and `::run_forever` import (driven: both callable).
- Both witness names are defined in the class (`ast` driven: `test_a_KILLED_connection_then_a_RESTARTED_server_RECONNECT`, `test_an_ERROR_on_a_LIVE_connection_stays_ONE_ORGANS`).
- The floor `n/a` is lawful for a `journey` row.
- The evidence cell `<the door's report, once a door has run it>` is a placeholder the test would refuse. It must become the tracked path of this report.
- "Built (f3051bc2)" names a sha that will not be on `main` if the landing cherry-picks, which is the landing-branch rule. See A6.
- The ceiling clause ("a half-open socket is not detected") fits AMBER's "only part is built".

## BLOCKING

**None.**

## Advisory

- **A1. SIGTERM during the backoff is not honoured until the database answers**, and that path is newly reachable (maker's concern 1).
  - Measured, not inferred: cured `exited=False` 45.2 s after SIGTERM with the database down, then `rc=0` at 59.9 s after `docker start`; pre-cure `rc=0` after 0.6 s.
  - Not blocking: no transaction is open in the backoff; supervisors SIGKILL (ECS default 30 s); the deploy check runs with the database up.
  - **Dispatch it as a follow-up unit.** Check `_stop_requested()` in `run_forever`'s `WORLD` branch around a sliced sleep. `measure_sigterm.py`'s shape is its witness.
- **A2. `--once` now exits 1 with a traceback on a mid-beat connection death**, where it used to exit 0 with every organ in `errors`. This is the module's own `if once: raise`, not a fork. The landing's record should say so in one sentence.
- **A3. A death first noticed by the mark is raised one beat late.** `_mark_beat` sits outside `organ()`, and its `except` (1632-1635) swallows. Bounded at one interval (30 s default), never a wedge. Sabotage (e) shows the class accepts a check placed after the mark as well.
- **A4. The class passes sabotages (c) and (e):** it pins *that* the worker reconnects and *that* a live connection's error stays one organ's, not *where* the raise happens.
  - The maker's report §2 claims the check "also catches a death that an organ's inner per-card `except Exception` swallowed while the organ still returned normally". That is true by reading and has no witness.
  - A small in-process witness would pin it: an organ whose `fn` closes the connection and returns normally, so `beat` must raise. (c) would go red under it. Not a docstring claim, so not blocking.
- **A5. Two records on `claude/land-m4-j4-2026-09-25` go false when both land**, and whichever lands second corrects them:
  - the journey-4 docstring bullet at `test_journey_4_maintainer_recovers.py:47-55`;
  - the `G-J4-d` row's capability at `exchange/CAPABILITY_LEDGER.md:325`.
- **A6. The proposed row needs three edits at landing.**
  - Replace the evidence placeholder with the tracked door report's path.
  - Drop "no door has run the witness".
  - Re-point "Built (f3051bc2)" at the sha that reaches `main`, since the landing cuts from main and cherry-picks.
- **A7. The beat that noticed the death leaves no beat line**, and `run_forever` logs only the exception's class, so the organ named in the new message is lost to the operator. Logging `exc` rather than `type(exc).__name__` at 2107-2108 would carry it. Readout only.
- **A8. F1's failure sentence does not distinguish a dead worker from a standing mark.** Under (b) the process had died, and the message still read "never reconnected". Adding `standing.poll()` to the message would name the cause.
- **A9. My own slips, disclosed.**
  - Three times I ran a read-only command chain that began with `cd` into my worktree: a `grep` of `statespec_shards.py`, the `statespec_shards` import, and a `grep` of the tests directory. None of them wrote anything: two `grep`s, and `python3 -B`.
  - The errors ledger names a `cd` in a chain as a paid-for mistake. I used `git -C` and absolute paths for everything else.
- **A10. `test_worker_seams` stops no container it starts.** Neither `ProcessEntryAnchors` (before this unit) nor the new class calls `stop_db()`. A process whose last module is this one therefore leaves `spine-intake-test-pg-<N>` running, and after this unit it has also been restarted (measured in the reverse order, §5).
  - The sharded runner's `sweep()` reclaims it by name.
  - A `tearDownClass` calling `db_util.stop_db()` on the new class would stop it adding to a hand-run's residue. It is optional, and the pattern predates this unit.

## Could not verify

- **CI.** I did not observe the class on `ubuntu-latest` under Python 3.12 with Linux Docker; I only parsed the two files under 3.12. The 28.8–29.8 s slack is measured on this machine only.
- **S2.** I did not run E\* on any sabotage, so whether any end-to-end test also refuses s0, (a), (b) or (d) is not established. The maker did not measure it either.
- **F2 red on `main` alone.** I did not re-drive it. The committed class stops at F1 on main, which I did re-drive. F2's red on main rests on the maker's scratch driver (`4559/f2_only_driver.py`).
- **A pure lost socket.** A death with no FATAL message (an RST or silence) is not established. My `docker kill` still delivered "terminating connection due to unexpected postmaster exit", so P10 is a server death, not a bare socket loss. The half-open case was not driven, and §6.4's minutes-to-hours figure comes from OS defaults, not a measurement.
- **The other callers of `beat`.** I did not run `test_confession`, journeys 1, 2 and 5, `test_paging` or `test_stale_clock` on the cure. By reading, none passes a closed connection to `beat`, and the cure changes behaviour only when `conn.closed` is True.
- **Journey 4's module on the cure.** I did not run it. The maker ran the branch's blob untracked.

## Cost

- **Tokens:** the session counter read `14,987,704` left at my first read after the brief and `14,727,180` before this write, so about **260,524 tokens**. This is a context-token counter, not an API bill.
- **Tool uses:** about **130**, counted by hand from this conversation (±5). There is no machine counter.
- **Wall time:** from `2026-09-25T17:31:52Z` (my first command) to `2026-09-25T18:03:14Z` (this write).
  - About 21 min of that was database-backed runs (608.5 s + 147 s + 110 s + 351 s, plus the probes, about 1 min):
    - seven whole-class runs of 81.9–92.7 s: the red, the green and five sabotages;
    - the recovery driver (17:49:10Z–17:51:37Z);
    - two SIGTERM drivers (17:51:48Z–17:53:11Z and 17:53:19Z–17:53:46Z);
    - two three-module runs (166 s and 184 s);
    - the two probes.
- **Not delegated:** nothing; I spawned no agents.

SAFE
