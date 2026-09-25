*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# MAKER 4583: a stop during the worker's reconnect backoff is honoured (door 4564 A1), and journey 4's not-walked heading (door 4577 A4)

Written 2026-09-26 03:2x IST (clock read at 21:53:19 UTC, 2026-09-25) by maker 4583 (Opus 5.5). I spawned no agents. I door nothing here: this is a claim for a door.

## 1 · The tip and the commits

- **Built on:** `4002d60b48bdc1e00a9c345a476c9874dc9cff8e`, the tip of `claude/land-worker-db-restart-v2-2026-09-25` (#257's branch). `git rev-parse` of both answered that sha.
- **Worktree:** `~/Work/.libration-platform-worktrees/worker-stop-4583`, branch `claude/worker-stop-4583`, created with `git worktree add -b claude/worker-stop-4583 … 4002d60b48bd…`.
- **Commits, in order:**
  1. `0ae7ebfd104b87c389caf685103dbbfd7b0adf95` · `fix: a stop during the worker's reconnect backoff is honoured (door 4564 A1)`. Touches `packages/spine/worker.py` and `packages/spine/tests/test_worker_seams.py`.
  2. `8c4182e24139e40e3548ac8d05f753559c5bdf6f` · `docs: journey 4's not-walked heading says which legs are walked elsewhere (door 4577 A4)`. Touches `packages/spine/tests/test_journey_4_maintainer_recovers.py` only.
- **Pushed:** `claude/worker-stop-4583` at **`8c4182e24139e40e3548ac8d05f753559c5bdf6f`**. `git ls-remote origin refs/heads/claude/worker-stop-4583` answered `8c4182e24139e40e3548ac8d05f753559c5bdf6f	refs/heads/claude/worker-stop-4583`.
- **Trailers**, contiguous, in both commits, as `git interpret-trailers --parse` read them for check_landing:
  - `Landing-Basis: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 4002d60b`
  - `Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>` (a deviation from the brief's form; see §8)
  - `Claude-Session: https://claude.ai/code/session_01MFUVHVfGpZ7YgBvUT5U49C`

### Files changed (`git diff --numstat 4002d60b HEAD`; sha256 first 16 hex from `shasum -a 256`; lines from `wc -l`, at HEAD)

| file | + | − | lines at HEAD | sha256 (16) |
|---|---|---|---|---|
| `packages/spine/worker.py` | 13 | 1 | 2248 | `65b549f12d0dddc3` |
| `packages/spine/tests/test_worker_seams.py` | 65 | 1 | 690 | `72c0c729636c7acd` |
| `packages/spine/tests/test_journey_4_maintainer_recovers.py` | 1 | 2 | 561 | `0894fdc97b5c57cf` |

No sealed path is touched. No SQL statement is added or edited, so `test_tenancy_guard` was not required and was not run. No line carrying ⌁ or ⚑ is touched: `worker.py:497` carries one, and `git diff | grep -c '⌁\|⚑'` answered `0`.

## 2 · The diff explained

**The product: `packages/spine/worker.py`, `run_forever`'s `except WORLD` branch, one hunk.** Before the change, the branch ended with `time.sleep(BACKOFF_SECONDS)` and looped straight back to `_connect`. The new code:

```python
                deadline = time.monotonic() + BACKOFF_SECONDS
                while not _stop_requested() and time.monotonic() < deadline:
                    time.sleep(1)
                if _stop_requested():
                    log.info("beat: stop requested during the reconnect "
                             "backoff — exiting")
                    return {}  # no beat ran
```

- The backoff is slept in 1 s slices, and `_stop_requested()` is read before every slice and once more before the loop returns to `_connect`.
- On a stop, it logs one line and returns from `run_forever`, which is how a stop between beats leaves (`main` then returns 0). It returns `{}` because no beat ran. `main` ignores the value, and no caller reads it on this path, because `--once` raises before the backoff.
- The mark is not touched. `conn` has already been closed and set to `None` above the sleep, so no connection or transaction is open in the backoff. The `finally` finds `conn is None`.
- `--once` is unchanged: `if once: raise` still comes first.
- A comment block names the door and carries the ceiling: `# ponytail: 1 s slices, so a stop waits up to one; an Event the handler sets if that second ever matters.`
- Nothing else changes. The inter-beat `time.sleep(interval)`, the signal handler and the reconnect itself are untouched.

**The witness: `packages/spine/tests/test_worker_seams.py`.** Every existing test line and assertion is unchanged.
- **The class docstring** gains **F5**, written before the cure: "a stop during the reconnect backoff waits for the database (door 4564 A1) …". F4's closing `.` became `;` to continue the list. That is the file's one deleted line.
- **The module docstring** gains one sentence saying what the module now witnesses (§3.15, the announcing sentence).
- **The new test** is `StandingWorkerReconnects.test_a_STOP_during_the_BACKOFF_EXITS_0_with_the_server_DOWN`:
  - a real `python3 -m packages.spine.worker --interval 1` process, launched the same way as the restart test;
  - its mark read back as moved twice;
  - `docker stop` of `db_util.CONTAINER`, its own container, as F2 does with `docker restart`;
  - it waits until the worker has logged `reconnecting in`, so the SIGTERM lands in the backoff and not in a beat;
  - SIGTERM, then it asserts exit code `0` within `worker.BACKOFF_SECONDS / 3` (10 s at 30), and that the stop line was logged.
- **The container comes back** through a cleanup that runs `docker start` and then `self._mark()`, which retries until the server answers.
  - It is registered first, so it runs after the worker is reaped, on green and on red alike.
  - This keeps the class's expectation that the server is up for `test_an_ERROR_on_a_LIVE_connection_stays_ONE_ORGANS`, which runs after it alphabetically.
- **stderr is read with `os.pread`**, never `seek`. The child shares the file description's offset, so a parent `seek(0)` would let the child's next line overwrite the file's head.

**The docs: `packages/spine/tests/test_journey_4_maintainer_recovers.py`.** The heading only; see §4.

## 3 · Red first, then green

**Red on 4002d60b's worker.** The witness was written, and `git diff --quiet -- packages/spine/worker.py` answered exit 0 (the file was byte-identical to 4002d60b's). Then:

`SPINE_TEST_WORKER=4583 PYTHONPATH=<worktree> python3 -m unittest -v packages.spine.tests.test_worker_seams.StandingWorkerReconnects.test_a_STOP_during_the_BACKOFF_EXITS_0_with_the_server_DOWN` → exit 1:

```
AssertionError: None != 0 : SIGTERM in the backoff with the server down: exit None (None: still alive) 10.0 s later
...
beat: the world failed (OperationalError) — reconnecting in 30s
beat: stop requested — finishing the current organ
...
Ran 1 test in 33.919s

FAILED (failures=1)
```

**Green on the cured worker.** Same command → exit 0:

```
test_a_STOP_during_the_BACKOFF_EXITS_0_with_the_server_DOWN (packages.spine.tests.test_worker_seams.StandingWorkerReconnects.test_a_STOP_during_the_BACKOFF_EXITS_0_with_the_server_DOWN) ... ok
Ran 1 test in 22.253s
OK
```

**The before-and-after seconds.** These come from my scratch driver, `…/scratchpad/4583/measure_stop.py`, which follows door 4564's shape: `docker stop` under a standing `--interval 1` worker; SIGTERM once the reconnect line is seen; the server kept down for up to 45 s after the SIGTERM, then `docker start`. The figures are my own script's claim (§3.4) and a door should re-derive them. The output files are `measure-before.txt` and `measure-after.txt` in the same directory.

- **Before** (worker.py at 4002d60b; driver exit 0):
  ```
  reconnect line seen: True (0.4 s after docker stop was called)
  45.0 s after SIGTERM with the server down: exited=False
  docker start rc: 0 at 45.0 s after SIGTERM
  exited rc=0 60.0 s after SIGTERM
  stop lines: 0 | reconnect lines: 2
  ```
  This agrees with door 4564's own figures: 45 s alive, exit at 59.9 s.
- **After** (cured; driver exit 0):
  ```
  reconnect line seen: True (0.4 s after docker stop was called)
  exited rc=0 0.9 s after SIGTERM, the server still down
  stop lines: 1 | reconnect lines: 1
  ```
  The driver also prints `exited rc=0 1.2 s after SIGTERM` after its `docker start` line. That line is an artefact of the driver: the process had already exited at 0.9 s, and `wait()` returned at once after the restart call. The figure is **0.9 s, with the server still down**.

**One sabotage beyond the red.** This shows that the check before the reconnect bites on its own. The diff is `…/scratchpad/4583/sabotage-no-exit.diff` (sha256 16 `371a6b7e717c4827`): the cure with the `if _stop_requested(): … return {}` block removed and the slices kept.
- The witness went red: exit 1, `AssertionError: None != 0 : SIGTERM in the backoff with the server down: exit None (None: still alive) 10.0 s later`, `Ran 1 test in 31.618s`, `FAILED (failures=1)`.
- The worker's log held 31 `reconnecting in` lines within the bound: without the exit, a stopped worker loops into `_connect` with no backoff at all.
- The cure was restored from a copy, and `cmp` answered exit 0. Every run in §5 is on the restored bytes.

## 4 · Journey 4's heading, before and after (commit 2; one file; no assertion or test line changed)

Before (lines 44–45):
```
**LEGS NOT WALKED — the tree cannot walk them, so they are named, never
stubbed:**
```
After (line 44):
```
**LEGS THIS REHEARSAL DOES NOT WALK — some are walked elsewhere, named per bullet:**
```

Why it was false, from the sources:
- The database-restart bullet beneath it says "walked by the tree: `test_worker_seams.py::StandingWorkerReconnects`".
- The release bullet names `test_migration_release`. That is door 4577's A4, read in its report: "It was already untrue of the 'release applied to a database' bullet, which names `test_migration_release` (line 78)".
- For the G-J4-b bullet, door 4553's A2 (`evidence/doors/m4-j4-2026-09-25/DOOR-4553.md:217–218`) says uvicorn is pinned, so "the API as a real process is walkable".

The new heading does not claim that G-J4-b is walked elsewhere, only that the tree's other walks are named per bullet. The new line is 83 characters; the file already had 13 lines over 79, and nothing enforces a width.

## 5 · The runs (all with `SPINE_TEST_WORKER=4583`, container `spine-intake-test-pg-4583`, `PYTHONPATH=<worktree>`, on the final bytes: the tree equalled HEAD 8c4182e2 after both commits, `git status --porcelain` 0 lines)

| # | command | exit | verbatim result line(s) |
|---|---|---|---|
| 1 | `python3 -m unittest -v packages.spine.tests.test_worker_seams.StandingWorkerReconnects` | 0 | `test_a_KILLED_connection_then_a_RESTARTED_server_RECONNECT … ok` · `test_a_STOP_during_the_BACKOFF_EXITS_0_with_the_server_DOWN … ok` · `test_an_ERROR_on_a_LIVE_connection_stays_ONE_ORGANS … ok` · `Ran 3 tests in 85.390s` · `OK` |
| 2 | `python3 -m unittest packages.spine.tests.test_worker_seams` | 0 | `Ran 16 tests in 106.517s` · `OK` |
| 3 | `python3 -m unittest packages.spine.tests.test_journey_4_maintainer_recovers` | 0 | `Ran 1 test in 27.269s` · `OK` |
| 4 | `python3 -m unittest packages.spine.tests.test_living_loop packages.spine.tests.test_journey_4_maintainer_recovers packages.spine.tests.test_worker_seams` (one process) | 0 | `Ran 37 tests in 172.614s` · `OK` |
| 5 | `python3 <worktree>/tools/archmap.py --check` | 0 | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| 6 | `python3 <worktree>/evals/check_landing.py --base 4002d60b --head HEAD` | 0 | `check_landing: base 4002d60b  head HEAD  2 commit(s)  3 path(s)` … `check_landing: ✓ all five checks clean` |
| 7 | `python3 <worktree>/evals/check_landing.py --base origin/main --head HEAD` (local `origin/main` = `3978695a`; not fetched) | 1 | `check_landing: ✗ REFUSED — git did not confirm base origin/main as an ancestor of head HEAD. Both shas are in this checkout, so this is the range as given.` |
| 8 | push, run only after `check_landing … --base 4002d60b --head HEAD > file 2>&1 \|\| exit 1` (its own exit status, no pipe) | 0 | `* [new branch]        claude/worker-stop-4583 -> claude/worker-stop-4583` |
| 9 | `git -C <worktree> status --porcelain` | — | 0 lines |
| 10 | `docker rm -f -v spine-intake-test-pg-4583` | 0 | `spine-intake-test-pg-4583`; `docker ps -a --filter name=spine-intake-test-pg-4583` then listed 0 |

- **Run 7 is the refusal the brief predicted.** Against origin/main the checker refuses ancestry, because this branch's base is #257's tip, which is not yet on main: `git merge-base --is-ancestor 4002d60b origin/main` exited 1. It clears only when #257 merges; the landing then cuts from main and cherry-picks.
- **Run 1's first test sends SIGTERM with the database up.** Its F4 assertion (exit 0) held, so the stop path with the server up is unchanged by this cure.
- **Earlier, single-test runs** (§3): the red run exited 1, the green run 0, and the sabotage run 1.

## 6 · The proposed ledger row text (a delta, not a paste; no state move)

G-J4-d, **description**, one sentence inserted before "AMBER:":

> A stop during the reconnect backoff is honoured (door 4564 A1; maker 4583): run_forever sleeps the backoff in 1 s slices and reads the stop flag between them and before the reconnect, so a SIGTERM while the database is down exits 0 without waiting for it to answer.

- **Witness column, unioned:** add `tests/test_worker_seams.py::StandingWorkerReconnects::test_a_STOP_during_the_BACKOFF_EXITS_0_with_the_server_DOWN`.
- **Evidence column:** add the tracked path of whichever door reviews this unit, once it lands.
- **State:** AMBER stays. The module is HEDGED, and the new witness is again a real process whose exit code and log are read back, which is no §2 artifact.

## 7 · What I did not establish, and what I observed outside the unit

- **CI and Python 3.12 are not established.** Every run above was on this machine, under `python3` = `Python 3.14.3` with Docker `29.8.0`. I did not parse or run the files under 3.12.
- **The doctrine's S2 is not established.** I did not run E\* on the red (no cure) or on the sabotage. By reading, no E\* test stops a database under a standing worker, but that is a reading, not a measurement.
- **"The mark untouched" is not separately asserted.** The server is down for the whole stop path, and the process has exited before it comes back, so an assertion that the mark did not move would pass under any cure; it would be decoration. The property holds by construction: `conn` is `None` in the backoff.
- **By reading only, not measured: a stop between beats also waits for its sleep.**
  - `time.sleep(interval)` between beats is resumed after the handler (PEP 475), so it waits up to `interval` seconds (default `BEAT_SECONDS` = 30) and then one beat whose organs are all skipped, before `run_forever` returns.
  - With the default interval that sits near the 30 s supervisor stop timeout door 4564 cites.
  - It predates G-J4-d and the brief said no other behaviour changes, so I did not touch it. If it matters, it is a follow-up unit for the orchestrator to dispatch, and the same sliced sleep would cure it.
- **The other journeys carry the same heading phrase.** `test_journey_1_member_reports.py:73`, `test_journey_3_recipient_guided.py:57` and `test_journey_5_verifier_establishes.py:36` carry "LEGS NOT WALKED — the tree cannot walk them …". I did not check whether any of them is false there, and did not touch them.
- **A transient process, not mine as far as I can establish.** One `ps` after the container removal matched one `[p]ackages.spine.worker` process. A re-check seconds later matched none, and whose it was is not established. My own tests reap theirs in cleanups, and I killed nothing.

## 8 · What the brief asked that I did not do, and why

- **The `Co-Authored-By` trailer's form.** The brief gives `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. The harness's attribution instruction for this session gives `Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>`, and the base commit `46c272e4` in this same session uses that form. I followed the harness. check_landing parses the key, and it passed.
- **The heading is one line, but not the maker's proposed wording.** Maker 4572's proposed one-liner, which door 4577 quotes ("LEGS NOT WALKED HERE — named, never stubbed; where another module of the tree walks one, its bullet names it"), was not used. I used the brief's wording.
- **Door 4564's A7, A8 and A10 were not acted on:** logging `exc` rather than its class, `standing.poll()` in F1's message, and a `tearDownClass` stop. None is in this brief.
- Everything else the brief asked was done.

## 9 · Revert

```
git -C "~/Work/Libration AI Platform" revert --no-edit 8c4182e24139e40e3548ac8d05f753559c5bdf6f 0ae7ebfd104b87c389caf685103dbbfd7b0adf95
```

This reverts the heading first, then the fix and its witness. Once the landing cherry-picks them, use the landed shas.

## 10 · Cost

- **Agents:** one, this maker. None spawned.
- **Tokens:** not measured as billing. The context counter the harness shows read 14,957,917 left at my first turn and 14,841,735 at the sabotage read-back, so about 116,000 context tokens were consumed by then; the report's writing is not counted.
- **Wall clock:** about 20 minutes, from the worktree created at about 21:36 UTC to the clock read of 21:53:19 UTC, plus the report.
- **Test wall clock:** the sum of the `Ran … in` lines is 479.6 s: 33.919 + 22.253 + 31.618 + 85.390 + 106.517 + 27.269 + 172.614 (red, green, sabotage, runs 1–4). The sum was computed by `grep -h '^Ran ' <the seven run files> | awk '{gsub("s","",$5); t+=$5} END {printf "sum %.1f\n", t}'`, which printed `sum 479.6`. The two driver runs add about 60 s and about 5 s.

## Scratch (`/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/4583/`)

`red-new-test.txt`, `green-new-test.txt`, `sabotage-no-exit.diff`, `sabotage-no-exit-run.txt`, `measure_stop.py`, `measure-before.txt`, `measure-after.txt`, `run1-class.txt`, `run2-worker-seams.txt`, `run3-journey4.txt`, `run4-three-modules.txt`, `archmap.txt`, `check-landing.txt`, `check-landing-prepush.txt`, `check-landing-vs-main.txt`, `push.txt`, `msg1.txt`, `msg2.txt`, `worker.py.cured`.
