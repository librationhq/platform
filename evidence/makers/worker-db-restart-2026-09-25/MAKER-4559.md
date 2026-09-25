*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# MAKER 4559: the standing worker survives a database restart (G-J4-d)

I wrote this report on 2026-09-25; the clock read `2026-09-25T17:28:41Z` in the command before I wrote it. Maker: worker 4559 (Opus 5.5, xhigh). I spawned no agents. My scratch folder is `<scratchpad>/4559/`; every file named `4559/…` below is there, and none of them is committed. Container: `spine-intake-test-pg-4559` (port 10060), used by one run at a time and gone at the end.

## 1 · The tip

- `git rev-parse origin/main` at my start (the clock read `2026-09-25T17:03:18Z`): **`96a6c05129f70a03cc4f224ec58ea096cd113305`**. I built on it. A second fetch before I built anything read the same sha.
- Worktree: `~/Work/.libration-platform-worktrees/worker-db-restart-4559`, on branch `claude/worker-db-restart-4559`. I created it with the brief's exact `git worktree add` command. Every command used an absolute path or `git -C`.
- **Journey 4 is not on `main` at this tip.** Its module and the `G-J4-d` row exist only on `origin/claude/land-m4-j4-2026-09-25` (`9dbf34ed325cd9b517d380628e59a012d8d9a421`). I read the row there. I ran the module from there against my cure without committing it (§4.3).

## 2 · The change: `packages/spine/worker.py`, +18 / −1, three hunks

**Hunk 3 is the cure.** It adds lines to `beat`'s inner `organ()` helper, right after the organ's own `try/except`:

```python
        if conn.closed:
            raise psycopg.OperationalError(
                f"the connection closed during the {name} organ")
```

Line by line:
- `if conn.closed:` is psycopg 3's own property. Its source, as installed here (psycopg 3.3.4), is `return self.pgconn.status == BAD`.
  - It is True once libpq has seen the connection die: a terminated backend, a server shutdown, or a lost socket. The door's capture shows this state: after the first failure, every later organ read `the connection is closed`, which is `_check_connection_ok`'s sentence for `BAD`.
  - It is False for a statement timeout, a lock timeout or a deadlock. Each of those is an `OperationalError`, so each is in `damper.WORLD`, but each leaves a live connection behind.
  - **I keyed the check on the connection's state and not on the exception's class for that reason.** A class-keyed cure (`isinstance(exc, WORLD)`) would end the whole beat, and skip the chain, on one organ's lock timeout. §3's sabotage s1 is that design, and the witness refuses it.
- The check runs after every branch: a normal return, a `_Partial`, or any other `Exception`. So it also catches a death that an organ's inner per-card `except Exception` swallowed while the organ still returned normally.
- `raise psycopg.OperationalError(...)` is a class `WORLD` holds, so `run_forever`'s existing `except WORLD` catches it. That handler logs `beat: the world failed (OperationalError) — reconnecting in 30s`, closes the connection, sleeps `BACKOFF_SECONDS` and calls `_connect` again. If the cure raised any class outside `WORLD`, the process would end instead (sabotage s3).
- The comment block above the `if` names the finding (G-J4-d; maker 4547, door 4553), says why the check is keyed on `closed`, and carries the ceiling as a `ponytail:` line. The ceiling: it sees only a death psycopg has noticed. A half-open socket (a partition, with no RST and no FIN) hangs the organ instead. The upgrade path is TCP keepalives in the DSN.

**Hunks 1 and 2 are the docstrings (§3.7, §3.15).**
- The module's "EVERY ORGAN IS ISOLATED" paragraph gains three lines: "**The world is not an organ** (G-J4-d): a connection that died fails every organ after it and every beat after that, so it leaves the beat for `run_forever`'s reconnect."
- `beat`'s "ISOLATION IS THE CONTRACT" paragraph: one line was re-wrapped (the −1) and two were added: "The one exception is the world: a connection closed under an organ raises out of the beat, as `OperationalError`, for `run_forever` to reconnect."
- Neither changed line carries ⌁ or ⚑.

**What is unchanged:**
- `run_forever`, `_connect`, `_mark_beat` and the mark's own `except`: byte-identical.
- Every other organ path.
- No dependency, no migration, and no SQL added to product code.

Every other exception keeps today's per-organ isolation, as the brief requires. Existing witnesses show it for `RuntimeError` (`test_living_loop`'s `_boom`) and `ValueError` (the seams swap tests). The new F3 witness shows it for an `OperationalError`-class error on a live connection.

## 3 · The witness: `packages/spine/tests/test_worker_seams.py`, +129 / −0

**Why this module and not journey 4's:**
- The unit is the worker's own seam: a real `python3 -m packages.spine.worker` process, the class `ProcessEntryAnchors` already exercises. This is where the worker's process-entry witnesses live.
- Journey 4's module is not on `main` at my tip. A witness placed there would depend on an unlanded branch.
- Journey 4 walks a story on the living loop's campus, and this leg needs no story.

The module docstring gains one paragraph. `subprocess`, `time` and `REPO` are added for the new class `StandingWorkerReconnects`. Its docstring enumerates the failure modes, which I wrote before the cure:
- **F1:** the backend is terminated, and the reconnect never fires.
- **F2:** the server restarts.
- **F3:** the cure over-reaches onto a live connection's `OperationalError`.
- **F4:** the cure raises outside `WORLD`.

**`test_a_KILLED_connection_then_a_RESTARTED_server_RECONNECT`** (F1, F2, F4):
- It starts a real `python3 -m packages.spine.worker --interval 1` (cwd = repo, a minimal env: `PATH`, `SPINE_DATABASE_URL`, `SPINE_TENANT_ID` = the 0001 seed campus). stderr goes to a temp file, not a pipe that can fill.
- It waits until the mark moves twice.
- **F1:** it runs `pg_terminate_backend(pid, 5000)` over every other client backend. This form waits for the backend to exit, so nothing still in flight can move the mark after the baseline read. It asserts ≥ 1 backend was killed, then asserts the mark moves past the baseline within `worker.BACKOFF_SECONDS + 30` s.
- **F2:** `docker restart <its own container>` (exit 0 asserted), then the same bound.
- **F4:** the same process is still alive, exits 0 on SIGTERM, and logged `the world failed (OperationalError) — reconnecting` at least twice.
- The mark is read on a fresh connection each time, with connect retried while the server restarts.
- A cleanup kills the process if the test fails.

**`test_an_ERROR_on_a_LIVE_connection_stays_ONE_ORGANS`** (F3):
- On a connection from `worker._connect` (the tenant GUC set), `_expire` is patched to raise `psycopg.errors.QueryCanceled` (asserted to be an instance of `worker.WORLD`).
- One in-process `beat` must record `errors["lifecycle"] == "QueryCanceled: …"`, reach its last organ (`"page" in out`), stamp the mark (`last_beat` not in errors), and leave the connection open.

## 4 · Evidence

Every test run used `SPINE_TEST_WORKER=4559 PYTHONPATH=<worktree> python3 -m unittest …`, with output captured to `4559/<name>.out`. I read each `exit=$?` directly, never through a pipe.

### 4.1 Red first, on origin/main's worker

- Before each red run, `git -C <wt> diff --quiet origin/main -- packages/spine/worker.py` → `worker-unchanged-exit=0`.
- **`red_on_main.out`**, my first run: `Ran 2 tests in 77.088s` / `FAILED (failures=2)`.
  - F1 was red as designed.
  - F3 failed on **my fixture, not the product**: a bare `psycopg.connect` has no `app.tenant_id`, so organs raised `ValueError: this session has no tenant context` and so did the mark.
  - I changed the fixture to `worker._connect(db_util.DSN, db_util.TENANT)`, the worker's own connect. This is disclosed here and is not a product change.
- **`red_on_main2.out`**, the red of record: `exit=1`, `Ran 2 tests in 77.365s`, `FAILED (failures=1)`.
  - `test_a_KILLED_connection_then_a_RESTARTED_server_RECONNECT ... FAIL`, with `AssertionError: unexpectedly None : its connection terminated, the worker never reconnected: the mark stood at 2026-09-25 17:12:28.563883+00:00 for 60 s`
  - `test_an_ERROR_on_a_LIVE_connection_stays_ONE_ORGANS ... ok`. This is expected: today's code keeps isolation. This test guards the cure; it does not witness the defect.
- **F2 alone on main's worker.** The committed test stops at F1 on main, so I ran a scratch driver (`4559/f2_only_driver.py`) that runs only the restart leg. Result `f2_only_on_main.out`: `exit=1`, `Ran 4 tests in 156.728s`, `FAILED (failures=2, skipped=1)`.
  - Importing the class into the driver made unittest run the committed class as well, which reproduced F1's red: `…the mark stood at 2026-09-25 17:15:26.793260+00:00 for 60 s`.
  - The restart leg's own lines:
    ```
    docker restart exit 0
    alive: True
    exit: 0
    reconnecting lines: 0
    beat lines carrying OperationalError: 62
    AssertionError: unexpectedly None : F2 alone: the mark stood at 2026-09-25 17:14:07.112116+00:00 for 60 s
    ```

### 4.2 Green on the cure, and the sabotages (S1)

- **`green_class.out`**, the cure applied: `exit=0`, `Ran 2 tests in 82.713s`, `OK`. Both tests `... ok`.
- **s1, the class-keyed over-reach** (`4559/s1.diff`, sha256 `c19ea56d2486d9bd`): `if isinstance(exc, WORLD): raise` inserted in `organ()`'s `except Exception`.
  - `s1.out`: `exit=1`, `Ran 2 tests in 82.193s`, `FAILED (errors=1)`.
  - F3 errors with `psycopg.errors.QueryCanceled: canceling statement due to statement timeout`; F1 and F2 stay ok.
- **s3, the cure raising outside `WORLD`** (`4559/s3.diff`, sha256 `161d405065d0e05d`): `raise psycopg.OperationalError(` → `raise RuntimeError(`.
  - `s3.out`: `exit=1`, `Ran 2 tests in 79.510s`, `FAILED (failures=1)`, with `AssertionError: unexpectedly None : its connection terminated, the worker never reconnected: the mark stood at 2026-09-25 17:20:33.287138+00:00 for 60 s`. The process died on the `RuntimeError`.
- **s0, the cure removed,** is origin/main itself (§4.1).
- **Restore:** after each sabotage I copied `4559/worker.cured.py` back and ran `cmp` → `restored-cmp-exit=0`. The cured file's sha256 is `2e8eac4d783b4c10` both in scratch and at HEAD.
- **S2 (no E\* test refuses these sabotages) was not measured.** Running E\* is beyond the brief's module list. For s0 only, the fact that `main`'s own oracle landed with the defect present suggests no E\* test refuses it. That is an inference, not a measurement.

### 4.3 The modules the brief names, on the cure

These ran on the final bytes, which are the committed bytes.

| module | exit | result line |
|---|---|---|
| `test_worker_seams` (whole) | 0 | `Ran 15 tests in 103.391s` / `OK` |
| `test_living_loop` | 0 | `Ran 20 tests in 39.235s` / `OK` |
| `test_terminal_organ` | 0 | `Ran 23 tests in 21.493s` / `OK` |
| `test_journey_4_maintainer_recovers` (from the landing branch, see below) | 0 | `Ran 1 test in 26.301s` / `OK` |
| `test_tenancy_guard` (the walls' SQL rule; my test adds test-side SQL) | 0 | `Ran 11 tests in 17.241s` / `OK` |
| `test_suite_integrity` (same rule; my new class touches the database and builds its own) | 0 | `Ran 6 tests in 26.958s` / `OK` |

How journey 4 ran:
- I copied `origin/claude/land-m4-j4-2026-09-25:packages/spine/tests/test_journey_4_maintainer_recovers.py` into the worktree, untracked. The blob id matched the branch's: `git hash-object` gave `1def9c7c706ec0d21b5d87e063729b120ab91100` = `rev-parse` of the branch path.
- I ran it, then removed it (`rm-exit=0`) and its `.pyc`.
- `git status --porcelain` then listed only my two modified files.

### 4.4 The sweep and the map

- **The map:** `python3 <wt>/tools/archmap.py --check` → `archmap-exit=0`, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- **The sweep.** I drove `statespec_shards`' `discover()`, `partition()` and `check_complete()` by import, with n from `main()`'s own formula. I did not run its `main()`, which is the full oracle. Result, `sweep-exit=0`:
  ```
  discovered: 129 modules; test_worker_seams in discover(): True
  n=6: check_complete problems=[]; shard sizes [22, 22, 22, 21, 21, 21]; test_worker_seams in shard [3]
  ```
  "As before" is by the file set: `git diff --name-status origin/main HEAD` → `M packages/spine/tests/test_worker_seams.py`, `M packages/spine/worker.py`. No module was added or removed. I did not run discovery on origin/main's tree separately.

### 4.5 Commit, checker, push

- `git -C <wt> commit -q -F 4559/commit_msg.txt` → `commit-exit=0`, HEAD `f3051bc205f7b7c2e1d1aab04c45a6262f795255`.
- The trailers, parsed (`%(trailers)`), form one contiguous block:
  - `Landing-Basis: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 96a6c051`
  - `Co-Authored-By: Claude Opus 5.5 (1M context) <…>`
  - `Claude-Session: https://claude.ai/code/session_01TayfHYr8WPeTGUg6qGAN8N`
- `python3 <wt>/evals/check_landing.py --base origin/main --head HEAD` ran as its own command. The push ran only if `rc` was 0. Result `check-exit=0`, last line `check_landing: ✓ all five checks clean`. Its lines include:
  - `sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`
  - `trailers: ✓ 1 commit(s), parsed by git interpret-trailers --parse`
  - `person-data: ✓ clean over 147 added line(s) in 2 file(s)`
- `git -C <wt> push -u origin claude/worker-db-restart-4559` → `push-exit=0`, ` * [new branch]        claude/worker-db-restart-4559 -> claude/worker-db-restart-4559`.
- `git ls-remote --heads origin claude/worker-db-restart-4559` → `f3051bc205f7b7c2e1d1aab04c45a6262f795255	refs/heads/claude/worker-db-restart-4559`.
- `git -C <wt> status --porcelain` after the push printed nothing (the next line was `porcelain-end`).
- **Cleanup:**
  - `ps` showed no `packages.spine.worker` or `unittest` process left.
  - `docker rm -f -v spine-intake-test-pg-4559` → `rm-exit=0`.
  - `docker ps -a --filter name=spine-intake-test-pg-4559 | wc -l` → `0`.

## 5 · Files, revert, branch

Definitions: `git diff --numstat 96a6c051 HEAD`; lines = `git show HEAD:<f> | wc -l`; sha256 = the first 16 hex of `git show HEAD:<f> | shasum -a 256`.

| file | +/− | lines at HEAD | sha256 (16 hex) |
|---|---|---|---|
| `packages/spine/worker.py` | +18 / −1 | 2236 | `2e8eac4d783b4c10` |
| `packages/spine/tests/test_worker_seams.py` | +129 / −0 | 626 | `2ae9d6397cd3f977` |

- **Revert:** `git revert f3051bc205f7b7c2e1d1aab04c45a6262f795255` (history is append-only: no branch delete, no force).
- **Branch sha pushed:** `f3051bc205f7b7c2e1d1aab04c45a6262f795255` on `claude/worker-db-restart-4559`.

## 6 · What the brief asked that I did not do, and why

- **`Co-Authored-By` spelling.** The brief spelled it `Claude Opus 5.5 <…>`. I used the harness's attribution line, `Claude Opus 5.5 (1M context) <…>`, which is the spelling this session's earlier maker commits on `main` carry (`fe0aba24`, `f2c00a6e`). The checker reads `Landing-Basis` and the session trailer, and passed. If the brief's spelling is required, the cure is a new commit, never an amend.
- **Journey 4 was not run from my branch,** because it is not on my base. It ran from the landing branch's exact blob, placed untracked in my worktree and removed (§4.3).
- **The witness's red on main shows F1 only; F2 is shown red by a scratch driver.** The committed test stops at its first failure (§4.1).
- **S2 of the doctrine was not measured** (§4.2).
- **`evals/statespec_shards.py`'s `main()` was not run.** It is the full oracle. I drove its discovery by import (§4.4).
- **I did not edit `exchange/CAPABILITY_LEDGER.md`.** The proposed row is in §7.

## 7 · Proposed `G-J4-d` row (text only; the ledger is not mine to edit)

The state I can prove is **AMBER**, and not GREEN, for three reasons:
- no door has run the witness;
- the witness drives a real worker process but ends in no §2 artifact: the mark is read back by SQL, not through its reader;
- `test_worker_seams` is on the ledger's module-wide `HEDGED` list, so this module cannot carry a GREEN row while that list stands, although this class does not drive the verifier path.

A state changes only by a landing whose door cites the witness. The evidence cell is therefore left for the door's report.

```
| G-J4-d | journey | A standing worker survives a database restart: a world failure inside a beat reaches run_forever's reconnect. Built (f3051bc2): beat's organ() raises OperationalError out of the beat when its connection is closed, so run_forever reconnects after BACKOFF_SECONDS; every other exception, a live connection's OperationalError included, stays one organ's error. AMBER: the witness is a real worker process whose mark is read back by SQL (no §2 artifact), its module is HEDGED, and a half-open socket is not detected (the ponytail ceiling) | packages.spine.worker::beat; packages.spine.worker::run_forever | tests/test_worker_seams.py::StandingWorkerReconnects::test_a_KILLED_connection_then_a_RESTARTED_server_RECONNECT; tests/test_worker_seams.py::StandingWorkerReconnects::test_an_ERROR_on_a_LIVE_connection_stays_ONE_ORGANS | n/a | <the door's report, once a door has run it> | AMBER |
```

## 8 · Cost

- **Tokens:** the session counter read `14,962,462` left at my first read and `14,788,616` left before writing this report, so about **173,800 tokens**. This is a context-token counter, not an API bill.
- **Tool uses:** about **68**, counted by hand from this conversation (±3). There is no machine counter.
- **Wall time:** from `2026-09-25T17:03:18Z` (the start command) to `2026-09-25T17:28:41Z`, **25 min 23 s** before writing this report. About 13 min of that was test runs, including three whole-class runs of about 80 s for red, green and the two sabotages.
- **Oracle runtime this adds:** the new class ran in 82.713 s alone, including its `start_db()`, and the whole module in 103.391 s. The module sits in shard 3 at n=6.
  - A lighter option, not taken: drop the F2 restart leg, saving about 33 s. F1 and F2 reach the cure by the same path (the connection goes `BAD`); F2 adds realism, not a different code path in the cure.
  - Shortening `BACKOFF_SECONDS` for the test would need a new knob, which is a behaviour change, so I did not take it.

## 9 · Open concerns

1. **A stop during a backoff is now reachable and is not honoured promptly.** This is `run_forever` as it was, not changed by me. Its `WORLD` branch sleeps `BACKOFF_SECONDS` and loops without checking `_stop_requested()`. After a SIGTERM during an outage, the process retries `_connect` every 30 s and exits only once the database answers. Before this cure that branch was unreachable from a live beat, so the path is newly live. It is a one-line follow-up unit (check the stop in the `WORLD` branch). I left it alone because the brief says no other behaviour changes. A supervisor's stop timeout would SIGKILL it.
2. **Under `--once`, a connection that dies mid-beat now exits non-zero** with the traceback. That is `run_forever`'s own `if once: raise`. Before, it returned the report with every organ's error and exited 0.
3. **The beat that noticed the death is not logged as a beat.** `beat` raises before `_log_beat`, so the operator sees only `beat: the world failed (OperationalError) — reconnecting in 30s`. The organ name is in the exception's message, and `run_forever` logs only the class name.
4. **The ceiling (the `ponytail:` line):** a half-open socket, with no RST and no FIN, is not detected. The organ hangs on it. TCP keepalives in the DSN are the upgrade path.
5. **Journey 4's docstring goes stale once both land.** On the landing branch it says "`beat` isolates every organ's exception, the world's included, so `run_forever`'s `WORLD` reconnect never fires" and lists the leg as not walked. It stays green with this cure (§4.3), but whichever of the two lands second should correct that bullet, or a follow-up should. The ledger's J-4 "restarts are handled" and the journeys map's "Database restart: handled (reconnect loops)" (`evidence/maps/journeys-2026-09-24.md`, cited by door 4553) become true for the database half only when this lands. That remains true only up to the ceiling in item 4.
6. **CI is not observed.** `docker restart` of the shard's own container and `pg_terminate_backend(pid, timeout)` (PostgreSQL ≥ 14; the image is pg18) ran on this machine only. The bound (`BACKOFF_SECONDS + 30` = 60 s per leg) leaves about 27 s of slack over the roughly 31–33 s recovery measured here. That margin was not measured on a CI runner.
7. **The hedge.** Any row this witness carries stays AMBER while `test_worker_seams` is on the module-wide `HEDGED` list (§7). Making the hedge per-test is a checker question for the hand, not mine.
