# DOOR 4588: a stop during the worker's reconnect backoff (branch `claude/worker-stop-4583`, tip `8c4182e2`; maker 4583; the finding is door 4564's A1)

Written 2026-09-26 03:52 IST (clock read at 22:22:36 UTC, 2026-09-25) by door 4588 (Opus 5.5).
- I made nothing in this unit and spawned no agents.
- I wrote nothing on main or on the branch under review.
- Every figure below is copied from a capture in my scratch directory, `/private/tmp/claude-501/-Users-deepankerseth/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4588/`. Each row names its file.

## 1 · The tip and the bytes

- **The tip.** `git rev-parse claude/worker-stop-4583 origin/claude/worker-stop-4583` answered `8c4182e24139e40e3548ac8d05f753559c5bdf6f` for both. `git ls-remote origin refs/heads/claude/worker-stop-4583` answered the same sha, at the start and again at the end.
- **The commits.** `git log --oneline -3 8c4182e2` lists:
  - `8c4182e2 docs: … (door 4577 A4)`
  - `0ae7ebfd fix: … (door 4564 A1)`
  - `4002d60b cure: … (G-J4-d), with its witness`
- **My worktree.** `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4588-worker-stop`, made by `git worktree add --detach … 8c4182e2`.
  - `git status --porcelain` printed 0 lines when it was made.
  - I removed it at the end: `git worktree remove` exited 0, and `ls` then answered "No such file or directory".
- **The diff.** `git diff --numstat 4002d60b HEAD`:
  - `1 2` on `test_journey_4_maintainer_recovers.py`
  - `65 1` on `test_worker_seams.py`
  - `13 1` on `worker.py`
  - By commit: `0ae7ebfd` touches `worker.py` and `test_worker_seams.py`; `8c4182e2` touches only `test_journey_4_maintainer_recovers.py`.
- **The maker's file table, re-derived.** I ran `git show 8c4182e2:<path> | shasum -a 256 | cut -c1-16` and `| wc -l`. All three rows agree with maker 4583's §1:
  - `worker.py`: `65b549f12d0dddc3`, 2248 lines
  - `test_worker_seams.py`: `72c0c729636c7acd`, 690 lines
  - `test_journey_4_maintainer_recovers.py`: `0894fdc97b5c57cf`, 561 lines
- **The blobs of `worker.py`.** `d75d8f8b` at 4002d60b and `d1353c6f` at the tip, from `git rev-parse <sha>:packages/spine/worker.py`.
- **His marks.** `grep -c '⌁\|⚑'` over `git diff 4002d60b HEAD` printed `0`.

## 2 · Red first, re-derived, with the seconds

**The test.** `SPINE_TEST_WORKER=4588 PYTHONPATH=<worktree> python3 -m unittest -v packages.spine.tests.test_worker_seams.StandingWorkerReconnects.test_a_STOP_during_the_BACKOFF_EXITS_0_with_the_server_DOWN`.

**How the bytes were swapped.**
- In: `git -C <wt> checkout <sha> -- packages/spine/worker.py`, with the blob hash checked each time.
- Out: `git -C <wt> checkout HEAD -- …`. After each restore, `hash-object` answered `d1353c6f` (HEAD's blob) and the porcelain printed 0 lines.

| # | `worker.py` bytes (blob) | the test (exit; verbatim) | capture |
|---|---|---|---|
| T1 | 4002d60b's (`d75d8f8b`): RED | exit 1 · `AssertionError: None != 0 : SIGTERM in the backoff with the server down: exit None (None: still alive) 10.0 s later` · `Ran 1 test in 31.723s` · `FAILED (failures=1)` | `red-test.txt` |
| T2 | the tip (`d1353c6f`): GREEN | exit 0 · `… ... ok` · `Ran 1 test in 22.277s` · `OK` | `green-test.txt` |
| T3 | the maker's sabotage: his diff applied to 4002d60b's bytes, which gives `9ace9922`, the blob his diff's index line names. The `if _stop_requested(): … return {}` block is removed and the slices are kept. | exit 1 · the same `AssertionError: None != 0 : … exit None (None: still alive) 10.0 s later` · `Ran 1 test in 33.855s` · `FAILED (failures=1)` | `sabotage-maker-no-exit.diff`, `sabotage-maker-run.txt` |
| T4 | MY sabotage (a): the slices are blind to the flag, `while time.monotonic() < deadline:` (`2bd30c62`). The check after the loop is kept. | exit 1 · `AssertionError: None != 0 : … exit None (None: still alive) 10.0 s later` · `Ran 1 test in 32.231s` · `FAILED (failures=1)` | `sabotage-door-slices-blind.diff`, `sabotage-door-slices-blind-run.txt` |
| T5 | MY sabotage (b): the stop exits non-zero, `return {}` → `raise SystemExit(1)` (`2db7e9d3`) | exit 1 · `AssertionError: 1 != 0 : SIGTERM in the backoff with the server down: exit 1 (None: still alive) 1.0 s later` · `Ran 1 test in 23.685s` · `FAILED (failures=1)` | `sabotage-door-exit-1.diff`, `sabotage-door-exit-1-run.txt` |

So the witness pins each of the cure's three parts:
- the read between slices (T4);
- the exit before `_connect` (T3);
- the exit code (T5).

**My driver.** `drive_stop.py` is my own; I did not reuse the maker's. It does this:
- It launches a standing `python3 -m packages.spine.worker --interval 1` and reads two mark moves by SQL.
- It runs `docker stop` on `spine-intake-test-pg-4588`.
- It stamps every line of the worker's stderr with the second it first appeared, polling every 0.05 s.
- **Mode `stop`:** SIGTERM at the first reconnect line.
- **Mode `backoff`:** no SIGTERM until the third reconnect line. This measures the backoff's length twice, and the worker's CPU time across it by `ps -o time=`. Then SIGTERM.
- In both modes the server stays down for up to 45 s after the SIGTERM, then `docker start`.
- The mark read after the restart is compared with the wall clock at the `docker start` call.
- The driver exited 0 in all four runs.

| run | bytes | SIGTERM landed | alive with the server down | exit | mark stamped after the restart | lines (stop-in-backoff · handler · reconnect) | capture |
|---|---|---|---|---|---|---|---|
| D1 | 4002d60b | first backoff | `45.03 s after SIGTERM with the server down: exited=False` | `exited rc=0 60.02 s after SIGTERM` (`docker start` at 45.22 s) | `True` | 0 · 1 · 2 | `drive-base-stop.txt` |
| D2 | 4002d60b | third backoff | `45.04 s … exited=False` | `exited rc=0 60.06 s after SIGTERM` (`docker start` at 45.18 s) | `True` | 0 · 1 · 4 | `drive-base-backoff.txt` |
| D3 | tip | first backoff | none: it had exited | `exited rc=0 0.97 s after SIGTERM, the server still down` | `False` (the mark after the restart equals the mark read before the stop) | 1 · 1 · 1 | `drive-tip-stop.txt` |
| D4 | tip | third backoff | none: it had exited | `exited rc=0 1.03 s after SIGTERM, the server still down` | `False` (equal, as in D3) | 1 · 1 · 3 | `drive-tip-backoff.txt` |

**Against the maker's figures.** Agreement is within 0.1 s.
- **Before:** his were `45.0 s … exited=False` and `exited rc=0 60.0 s`. Mine were 45.03 / 60.02 (D1) and 45.04 / 60.06 (D2).
- **After:** his was `0.9 s`. Mine were 0.97 (D3) and 1.03 (D4).
- **What D2 and D4 add**, which the maker did not drive: a stop in a *later* backoff is honoured too. That is a backoff after a failed `_connect`, not after a beat's death.

## 3 · The cure's shape

**One hunk, and nothing else in `worker.py`.**
- `git diff 4002d60b HEAD -- packages/spine/worker.py` is one hunk (`@@ -2114,7 +2114,19 @@`) in `run_forever`'s `except WORLD` branch.
- It replaces `time.sleep(BACKOFF_SECONDS)` with a comment block, the sliced loop and the exit check.
- The inter-beat sleep, the signal handler, `beat`, `_connect` and `main` are all outside the hunk.

**The arithmetic.**
- The code is `deadline = time.monotonic() + BACKOFF_SECONDS`, then `while not _stop_requested() and time.monotonic() < deadline: time.sleep(1)`.
- With no stop, the last slice starts before the deadline and lasts one second. So the backoff lasts at least `BACKOFF_SECONDS`, and less than `BACKOFF_SECONDS` + 1 s.
- Measured gaps between reconnect lines, with the server down: base `30.01 30.00` (D2); tip `30.03 30.10` (D4). The backoff is unchanged within a second.

**No busy loop.**
- Each iteration sleeps one second.
- Worker CPU across two full backoffs: `0.01` s on the base and `0.00` s on the tip (`ps -o time=`, 0.01 s resolution; D2, D4).

**The stop is checked before `_connect`.**
- The `if _stop_requested():` check sits after the loop. It runs before `while True` goes back round to `if conn is None: conn = _connect(...)`.
- T3 shows that this check bites on its own.
- A SIGTERM can land after that check, during `_connect`:
  - if the server is down, the connect fails and the next backoff exits at once (D4's shape);
  - if the server is up, the connect succeeds and one beat runs with every organ skipped. That is the same as a stop between beats.

**The exit path, compared with a stop between beats.**
- **The exit code is identical.** Both return from `run_forever`, and `main` then runs `return 0` (its last line). T5 pins it.
- **The mark is not identical, and correctly so.**
  - A stop between beats is honoured only after `time.sleep(interval)` and one more `beat`, whose organs are all skipped (`organ()` appends each to `stopped_before`).
  - That beat still stamps the mark, because `_mark_beat` is deliberately not an organ (the comment above it in `beat` says so).
  - The backoff stop runs no beat, so the mark stays at the last completed beat (D3, D4: `False`).
  - The base's eventual exit went through that skipped beat and stamped the mark after the restart (D1, D2: `True`).
  - The commit message says "returns, as a stop between beats does (exit 0 from main)" and "the mark is not touched". Each is true as scoped.
- **Does the unasserted mark matter? No.**
  - The server is stopped for the whole path, so nothing can write the mark while the witness watches.
  - A sabotage could move the mark only by staying alive until the server returns, and the exit-within-10-s assertion already refuses every such sabotage (T3, T4).
  - An assertion on the mark would therefore decorate. I agree with maker 4583's §7.

**`--once` is unchanged.**
- `if once: raise` still comes before the new block, and is byte-identical.
- `test_living_loop`'s `run_forever(..., once=True)` (`test_living_loop.py:1700`) ran green in run 4.

**The ponytail names the ceiling:** "1 s slices, so a stop waits up to one; an Event the handler sets if that second ever matters." I measured 0.97 s and 1.03 s.

**No in-process caller patches `time.sleep` around the backoff.**
- I ran `git grep` for `run_forever|BACKOFF_SECONDS|patch.*sleep|worker\.time`, with the walls excluded.
- The only in-process callers are:
  - `test_living_loop.py:1700`, with `once=True`, which raises before the backoff;
  - `test_worker_seams.py:279`, a spy over the real function.
- So moving from one sleep to a monotonic deadline cannot turn a patched no-op sleep into a 30 s spin.

**The test file's other lines are unchanged.**
- I compared the ASTs of `test_worker_seams.py` at 4002d60b and at the tip, with module and class docstrings set aside and the new method removed. The result was `every pre-existing test and helper identical (docstrings aside): True`.
- The class holds three tests:
  - `test_a_KILLED_connection_then_a_RESTARTED_server_RECONNECT`
  - `test_a_STOP_during_the_BACKOFF_EXITS_0_with_the_server_DOWN`
  - `test_an_ERROR_on_a_LIVE_connection_stays_ONE_ORGANS`
- The cleanup `start` is registered first, so it runs after `reap` (cleanups run last-in, first-out). The test after it found its server up (run 1).

## 4 · The heading (commit 8c4182e2)

**One file, and the docstring only.**
- `git show --stat 8c4182e2` printed `packages/spine/tests/test_journey_4_maintainer_recovers.py | 3 +--` and `1 file changed, 1 insertion(+), 2 deletions(-)`.
- I compared the module's AST with its docstring removed, at 0ae7ebfd and at 8c4182e2. The results:
  - `code outside the module docstring identical: True`
  - the new line is inside the module docstring: `True`
  - the old heading is gone: `True`

**The words.**
- Before: `**LEGS NOT WALKED — the tree cannot walk them, so they are named, never stubbed:**`
- After: `**LEGS THIS REHEARSAL DOES NOT WALK — some are walked elsewhere, named per bullet:**`

**Each of the ten bullets, and whether it names where the leg is walked:**
  1. **A database restart under a standing worker (G-J4-d).** It names `test_worker_seams.py::StandingWorkerReconnects`, and the class exists (`test_worker_seams.py:511`). Walked elsewhere, and named.
  2. **A claimant dying while it holds its lease.** It says "dispatch.py's NO REAPER" and names no walker.
  3. **A send crash mid-fan-out.** It says "`resume_send` and `mark_ambiguous` have no production caller" and names no walker (see A6).
  4. **An ambiguous send.** It says there is no producer, and names no walker (see A6).
  5. **A repeatedly refused item.** It says there is no dead-letter, and names no walker.
  6. **A watcher that pages on a stopped beat.** It says "nothing watches `last_beat_at`" and names no walker.
  7. **The API as a real process (G-J4-b).** It says "the worker runs as a real process here; the API does not" and names no walker.
     - No walker exists. No test under `packages/spine/tests` launches uvicorn: a `git grep` for `"-m", "uvicorn"`, `'uvicorn'` and `api.app:app` found only `test_health_seam.py` reading the Dockerfile's CMD (lines 891–912).
     - The heading does not claim this leg is walked. Door 4553's A2 said only that it is *walkable* (`evidence/doors/m4-j4-2026-09-25/DOOR-4553.md:217–218`), and the maker cites those lines correctly.
  8. **A database restore.** It says there is no restore target, and names no walker.
  9. **The release applied to a database (G-J4-a).** It names `test_migration_release`, "in its own container". The module exists, with `MigrationReleaseTests` at `test_migration_release.py:85`, whose tests include `test_current_corpus_bootstrap_and_unchanged_repeat`. Walked elsewhere, and named.
  10. **A worker dying between routing and drafting.** It says there is no automated recovery, and names no walker.

**Verdict on the words.**
- "Some are walked elsewhere, named per bullet" is true of the two bullets that name a walker (1 and 9), and of G-J4-b (7), which I searched.
- I did not search the rest of the tree for walkers of bullets 2–6, 8 and 10 (A6).
- The old heading's "the tree cannot walk them" was false for bullets 1, 7 and 9, and it is gone.
- The commit message's account holds against the bytes: A4's three grounds, and "Docstring only: no assertion, no test line and no other file changed".

## 5 · The runs

All on the tip's bytes, with `SPINE_TEST_WORKER=4588`, `PYTHONPATH=<worktree>` and container `spine-intake-test-pg-4588`. `python3` is 3.14.3 on this machine, as it was for the maker; Docker is `29.8.0`.

| # | command | exit | verbatim | capture |
|---|---|---|---|---|
| 1 | `python3 -m unittest -v packages.spine.tests.test_worker_seams.StandingWorkerReconnects` | 0 | three `... ok` (the names in §3) · `Ran 3 tests in 86.598s` · `OK` | `run1-class.txt` |
| 2 | `python3 -m unittest packages.spine.tests.test_worker_seams` | 0 | `Ran 16 tests in 105.721s` · `OK` | `run2-worker-seams.txt` |
| 3 | `python3 -m unittest packages.spine.tests.test_journey_4_maintainer_recovers` | 0 | `Ran 1 test in 27.437s` · `OK` | `run3-journey4.txt` |
| 4 | `python3 -m unittest packages.spine.tests.test_living_loop packages.spine.tests.test_journey_4_maintainer_recovers packages.spine.tests.test_worker_seams` (one process) | 0 | `Ran 37 tests in 173.339s` · `OK` | `run4-three-modules.txt` |
| 5 | `python3 <wt>/tools/archmap.py --check` | 0 | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` | `archmap.txt` |
| 6 | `python3 <wt>/evals/check_landing.py --base 4002d60b --head HEAD` | 0 | `check_landing: base 4002d60b  head HEAD  2 commit(s)  3 path(s)` … `person-data: ✓ clean over 79 added line(s) in 3 file(s)` … `check_landing: ✓ all five checks clean` | `check-landing-base.txt` |
| 7 | `python3 <wt>/evals/check_landing.py --base origin/main --head HEAD` (origin/main fetched: `3978695a`) | 1 | `check_landing: ✗ REFUSED — git did not confirm base origin/main as an ancestor of head HEAD. Both shas are in this checkout, so this is the range as given.` | `check-landing-main.txt` |
| 8 | `git -C <wt> status --porcelain` (after every restore and all runs) | 0 | 0 lines; HEAD `8c4182e2` | `porcelain.txt` |

**Is the base an ancestor of main now? No.**
- `git merge-base --is-ancestor 4002d60b origin/main` exited 1.
- `git merge-base --is-ancestor origin/main HEAD` exited 1.
- `git merge-base 4002d60b origin/main` answered `12c32372`.
- G-J4-d reached main by cherry-pick (`d5bc8390`, `6b9448d1`, `3978695a` on top of `12c32372`), not by a merge of 4002d60b.
- **The three paths this unit touches are byte-identical on 4002d60b and origin/main.** `git diff --stat 4002d60b origin/main -- <the three paths>` printed nothing and exited 0.
- So a landing cut from main, with the two commits cherry-picked, applies them to the bytes they were made and tested on. Run 7's refusal clears only on that landing branch (A5).

**Python 3.12.** The three files parse under `/opt/homebrew/bin/python3.12` (`Python 3.12.14`). The tests cannot run there: `ModuleNotFoundError: No module named 'psycopg'`.

**Cleanup.**
- `pgrep -fl packages.spine.worker` exited 1 before the container's removal, so no worker process was left.
- `docker rm -f -v spine-intake-test-pg-4588` exited 0. `docker ps -a --filter name=spine-intake-test-pg-4588` then listed 0.

## 6 · The maker's follow-up, by reading

**What the tip's `run_forever` does on a stop between beats:**
- After a beat it runs `if once or _stop_requested(): return out`, then `time.sleep(interval)`.
- A SIGTERM during that sleep runs the handler, which sets `_STOPPING` and logs "stop requested — finishing the current organ".
- The sleep then resumes for its remainder. PEP 475 has `time.sleep` retry after a handler that does not raise.
- Then the loop runs one more `beat`: every `organ()` skips, `_mark_beat` still stamps the mark, and `_log_beat` logs the `stopped_before` line. The stop check then returns.
- So a stop between beats waits up to `interval` (default `BEAT_SECONDS` = 30), then runs one skipped beat, which moves the mark once more.
- I did not measure this.

**Is it the same shape?** Yes, in form. It is an unsliced sleep in `run_forever` that does not read the stop flag, and the same sliced sleep would cure it. One helper used at both sleeps would be the shortest diff.

**It is not the same severity:**
- It is bounded by `interval`. The backoff wait was bounded only by how long the outage lasted.
- It predates G-J4-d: `time.sleep(interval)` came in with `b6f7a37a` (2026-08-13), by `git log -S`.
- At the default interval it sits at the ~30 s supervisor stop timeout that door 4564 cited. A supervisor could SIGKILL a worker whose sleep began just before the SIGTERM.
- It belongs on the owed list as its own unit, not as a blocker here.

**The sibling worker is not the same case.**
- `packages/spine/intake/worker.py`'s `run_forever` has the same `time.sleep(BACKOFF_SECONDS)` shape.
- It installs no signal handler: `grep -n 'signal\|STOP'` found only a docstring word on line 5.
- So SIGTERM's default action ends it at once.

## 7 · The proposed G-J4-d sentence (maker's §6)

> A stop during the reconnect backoff is honoured (door 4564 A1; maker 4583): run_forever sleeps the backoff in 1 s slices and reads the stop flag between them and before the reconnect, so a SIGTERM while the database is down exits 0 without waiting for it to answer.

**True to the witness and the bytes.**
- The witness asserts exit 0 within 10 s of a SIGTERM sent in the backoff, with the server stopped, and the stop line logged (T2).
- A sabotage pins each clause: "between them" (T4), "before the reconnect" (T3), "exits 0" (T5).
- "1 s slices" describes the code; no test asserts it. I measured 0.97 s and 1.03 s (D3, D4).

**Its placement, and the state.**
- On origin/main the row (`exchange/CAPABILITY_LEDGER.md:325`) is AMBER.
- The proposal moves no state. It inserts the sentence before "AMBER:", unions the new witness's name into the witness column (the name matches the test's real name), and keeps AMBER.
- That is right: the new witness again reads a process's exit code and log, which is no §2 artifact.

**One clause beside it goes stale:** the sentence that announces the witness (A4).

## 8 · The walls

**The unit.**
- It touches three paths, all under `packages/spine/`, and none in the sealed set. check_landing's sealed check printed "✓ none of the 12 sealed paths touched, no never-open lane touched".
- There is no `⌁` or `⚑` in the diff (count 0).
- The person-data check is clean over 79 added lines. The new test uses `db_util.TENANT`, the fictional seed tenant, and names no person.

**My own reading.**
- I opened nothing under `sheets/`, `exchange/founder-lane/` or `exchange/sealed-lane/`, and no `*DOSSIER*`, `crucible/ANSWERS*` or `.env` file, and nothing in the vault.
- Every repository-wide `git grep` carried the exclusions. The others were limited to `packages/spine/tests` or to a single file.
- One `git ls-files | grep test_migration_release` listed tracked names only, and printed one test path.

**My writes.**
- I wrote only in my throwaway worktree and in my scratch directory.
- In the worktree: the base swap and three sabotages. Each was restored and checked by blob hash. The porcelain printed 0 lines at the end, and the worktree is removed.
- main (`3978695a`) and the branch (`8c4182e2`) are unmoved, by `git ls-remote`.

## BLOCKING

**None.**

## Advisory

- **A1. The stop between beats (the maker's follow-up) has the same shape, is bounded and is older. Owe it as its own unit.**
  - §6 confirms it by reading only: the stop waits up to `interval`, then stamps the mark through a beat whose organs are all skipped.
  - The natural cure is one helper used at both sleeps.
- **A2. "Identical to a stop between beats" holds for the exit code, not for the mark. Say so wherever the landing restates it.**
  - Between beats, the exit goes through a skipped beat that stamps the mark.
  - In the backoff, no beat runs and the mark stays at the last completed beat (D3/D4 `False`, against D1/D2 `True`).
  - The commit message scopes its words correctly. A landing message or ledger sentence saying "exits exactly as a stop between beats" without that scope would be false about the mark.
  - The unasserted mark does not matter (§3): no sabotage that passes the 10 s exit bound can write to a stopped server.
- **A3. The maker's "31 `reconnecting in` lines within the bound" is a floor, not a count.**
  - The test's failure message carries `said()[-2000:]`, the last 2,000 characters of the log.
  - The line `beat: the world failed (OperationalError) — reconnecting in 30s\n` is 64 characters, and 2,000 / 64 = 31.25 (`python3 -c` printed `64 31.25`). So the tail holds 31 whole lines, whatever the true number is.
  - My re-drive of his sabotage also gives 31: `grep -c 'reconnecting in' sabotage-maker-run.txt` printed `31`.
  - The finding itself stands: without the exit, a stopped worker re-enters `_connect` with no backoff. Only the figure needs "at least".
- **A4. The row's AMBER clause announces one witness, and there will be two (§3.15).**
  - Line 325 reads "AMBER: the witness is a real worker process whose mark is read back by SQL".
  - After the union, the new witness reads an exit code and a log line, not the mark.
  - Wording such as "the witnesses are real worker processes whose mark, exit code and log are read back (no §2 artifact)" keeps the clause true.
  - At landing, the evidence column also needs this door's tracked path, as the maker says.
- **A5. The branch cannot land as it stands. The landing must cut from main and cherry-pick, then re-run check_landing against origin/main.**
  - Maker 4583's §5 row 7 said the refusal "clears only when #257 merges". #257 has merged, but by cherry-pick, so the refusal does not clear on this branch: run 7 exited 1, and 4002d60b is not an ancestor of `3978695a`.
  - The three touched paths are byte-identical on 4002d60b and origin/main, so the cherry-pick lands on the same bytes and my runs hold for it.
  - The trailers read `… at 4002d60b`, which is true of where the commits were made. Whether the landing restates the basis is the orchestrator's call.
- **A6. The heading's promise, "named per bullet", is verified for the named bullets and for G-J4-b. I did not search the tree for the other seven.**
  - `resume_send` and `mark_ambiguous` are exercised in-process by other modules, among them `test_send_worker.py`, `test_send_deferral.py` and `test_epoch_hold.py` (by `git grep -l`). For example, `test_send_worker.py:474` describes `resume_send` after a thaw.
  - I did not establish whether any of them walks the *leg*: a send crash mid-fan-out, or an ambiguous send. If one does, its bullet should name it under the new heading.
  - A unit test does not contradict the bullets' own claim, "no production caller".
  - The other three journeys still carry the old phrase (the maker's §7). They are outside this unit and I did not check them.
- **A7. My own slips, disclosed.**
  - **A `cd` in a chain.** One command chain began with `cd` into my scratch directory: a python edit of my own driver, then an `ast.parse`. It wrote only my scratch file and ran no git act. The errors ledger names a `cd` in a chain as a paid-for mistake (E-3). Every other command used `git -C` and absolute paths.
  - **Writes in a worktree.** This door's standing rule says a door writes nothing in any worktree. The brief's red-first and sabotage mandate needed product bytes written in my own throwaway worktree. I restored each write, checked it by blob hash, and removed the worktree.

## Could not verify

- **CI (ubuntu, Python 3.12, Linux Docker).**
  - Every run was on this machine, under `python3` 3.14.3 with Docker 29.8.0.
  - Under 3.12.14 the three files only parse. `psycopg` is not installed there, so nothing ran.
  - The test has about 9 s of slack under its 10 s bound (the driver measured 0.97 s and 1.03 s). That slack is measured on this machine only.
- **S2 (TESTING_DOCTRINE §1).**
  - I did not run E\* on T1's bytes or on any sabotage, so whether an end-to-end test also refuses the missing exit is not established by measurement.
  - By reading, journey 4's ⑤ stops a worker with its database up, which none of these sabotages touch. That is a reading, not a run.
- **The stop between beats (§6).** It is not measured. It rests on a reading of the code and of PEP 475's retry, not on a timing.
- **Other walkers (A6).** Whether another test walks the send-crash or ambiguous-send leg is not established.
- **The worker's CPU in the backoff.** It is `ps -o time=` at 0.01 s resolution across two backoffs, not a profile.

## Cost

- **Agents:** one, this door. I spawned none.
- **Tokens:** not measured as billing. The harness's context counter read 14,987,342 left after I read the brief, and 14,848,955 left at the last reading before I wrote this report. So about 138,387 context tokens were consumed. Writing the report is not counted.
- **Wall clock:** `date -u` read `21:57:04 UTC` (2026-09-25) when the worktree was made, and `22:17:48 UTC` when it was removed. That is about 21 minutes, plus the report.
- **Test wall clock:** `sum 536.9 over 9 runs`, from `grep -H '^Ran ' <the nine run files> | awk '{gsub("s","",$5); t+=$5} END {…}'`.
  - The nine runs are T1–T5 and runs 1–4: 31.723 + 22.277 + 33.855 + 32.231 + 23.685 + 86.598 + 105.721 + 27.437 + 173.339.
  - The four driver runs are not in the sum. Each run's own stamps are in its capture.

SAFE
