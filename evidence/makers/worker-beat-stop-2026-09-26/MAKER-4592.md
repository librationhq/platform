*Landed copy: 1 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# MAKER 4592: a stop during the sleep between beats is honoured (door 4588's A1)

Written 2026-09-26 05:4x IST (the clock read 00:11:55 UTC on 2026-09-26 just before writing) by maker 4592 (Opus 5.5).
- I spawned no agents. I did not land, open a pull request, touch main, amend, or force-push.
- Every figure below is copied from a capture in my scratch directory, `/private/tmp/claude-501/-Users-<user>/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4592/`. Each row names its file.

## 1 · The tip and the base

- **The base.** `git fetch origin claude/land-worker-stop-2026-09-25`, then `git rev-parse origin/claude/land-worker-stop-2026-09-25` answered `c8a14e00452baa179447144a8e5bf94045d4a9b4`. That is the base the brief names, and it carries `abe663fd` (`git log --oneline -5` lists it).
- **The worktree.** `git worktree add -b claude/worker-beat-stop-4592 ~/Work/.libration-platform-worktrees/worker-beat-stop-4592 c8a14e00…`. HEAD read `c8a14e00`, and the porcelain printed 0 lines.
- **The commit.** One commit: `d6008485f20b453a7c95aea0e739aa7265db455e`, `fix: a stop between the worker's beats is honoured (door 4588 A1)`.
- **The push.** `git push -u origin claude/worker-beat-stop-4592` exited 0 (`* [new branch] claude/worker-beat-stop-4592 -> claude/worker-beat-stop-4592`). `git -C <wt> ls-remote origin refs/heads/claude/worker-beat-stop-4592` answered `d6008485f20b453a7c95aea0e739aa7265db455e`.
- **The files changed.** From `git diff --numstat c8a14e00 HEAD`, then `git show HEAD:<path> | wc -l` and `| shasum -a 256 | cut -c1-16`:

| path | + / − | lines at HEAD | sha256 (16 hex) | blob |
|---|---|---|---|---|
| `packages/spine/worker.py` | 20 / 7 | 2261 | `85eecff924624537` | `7d0df32a` (base `d1353c6f`) |
| `packages/spine/tests/test_worker_seams.py` | 66 / 1 | 755 | `c6123a8068bd7aa0` | `ee5135ed` (base `05977ac9`) |

- **His marks.** `git diff | grep -c '⌁\|⚑'` printed `0`.
- **The revert.** `git revert d6008485`. That restores both files to the base's blobs. It deletes the new test together with the cure, so no test is left red.

## 2 · The diff, line by line

**The helper.** It is new, and sits in `worker.py` directly after `_stop_requested`:

```python
def _sleep_unless_stopped(seconds: float) -> bool:
    """`run_forever`'s one sleep, between beats and in the backoff: …"""
    # ponytail: 1 s slices, so a stop waits up to one; an Event the handler
    # sets if that second ever matters.
    deadline = time.monotonic() + seconds
    while not _stop_requested() and time.monotonic() < deadline:
        time.sleep(1)
    return _stop_requested()
```

- **The loop.** This is `abe663fd`'s backoff loop, with `BACKOFF_SECONDS` replaced by the argument `seconds`. Its final `if _stop_requested():` became `return _stop_requested()`.
- **The ponytail line.** It moved here from the backoff; its words are unchanged. The ceiling is the same: a stop waits up to one slice.
- **The docstring.** It says why the helper exists: a bare `time.sleep` resumes after the handler (PEP 475) and sleeps out the whole span.

**Call site 1: between beats** (`run_forever`, the `try` body).
- Before: `time.sleep(interval)`.
- After: `if _sleep_unless_stopped(interval): log.info("beat: stop requested between beats — exiting"); return out`, with a two-line comment above it naming door 4588 A1.
- What that does:
  - A stop during the sleep returns the **last completed beat's** report. No further `beat` runs, so the organs are not called again and `_mark_beat` does not stamp again.
  - `main` ignores the return value and returns 0, as before.
  - The new log line replaces what the old path told the reader: the old skipped beat's `stopped_before` line was the only sign of the stop.
- With no stop, the helper sleeps from `interval` up to `interval` + 1 s, the same arithmetic door 4588 §3 derived for the backoff. With `--interval 1` it is one 1 s slice, as before. I did not time the cadence with no stop.
- `if once or _stop_requested(): return out` still comes first and is byte-identical. So `--once`, and a stop that arrived during a beat, return before any sleep, as before.

**Call site 2: the backoff** (`except WORLD`).
- Before: `deadline = …; while …: time.sleep(1); if _stop_requested():`.
- After: `if _sleep_unless_stopped(BACKOFF_SECONDS):`.
- The comment above it (door 4564 A1) is kept. The log line `beat: stop requested during the reconnect backoff — exiting` and `return {}  # no beat ran` are kept byte-identical. `if once: raise` still comes before it.
- The behaviour is the same by construction: the same loop, the same flag read after it. The backoff witness ran green on these bytes (§5).

**Not touched.** The signal handler, `beat`, `_mark_beat`, `_connect`, `main`, and `packages/spine/intake/worker.py`. That last file installs no signal handler, and door 4588 §6 put it out of this unit. No SQL was added or edited, so `test_tenancy_guard` was not required.

## 3 · The witness and what it reads back

**Its name.** `packages.spine.tests.test_worker_seams.StandingWorkerReconnects.test_a_STOP_BETWEEN_BEATS_EXITS_0_and_the_MARK_STAYS`. It sits in the same class as maker 4583's backoff witness and reuses its `_mark` and `_moved`.

**The failure modes, written before the cure** (they are added to the class docstring as F6–F8; the module header gains two sentences):
- **F6.** The sleep between beats waits the interval out.
- **F7.** One more beat, with every organ skipped, still stamps the mark.
- **F8.** The cure over-reaches: the sliced sleep returns without a stop, and the worker beats again inside its interval.

**What the test does:**
1. It reads the mark by SQL before starting (`before`), so a mark left by an earlier test is never taken as this process's.
2. It starts a real `python3 -m packages.spine.worker --interval 20`, with stderr going to a file.
3. It waits up to 60 s for a mark later than `before` (`first`), read by SQL.
4. It sleeps 1 s. The mark is the beat's last statement, so the worker is now inside its sleep. It asserts the mark is still `first` (**F8**), and counts the `beat: {` lines so far.
5. It sends SIGTERM, then asserts **exit 0 within `interval / 4` = 5 s** (**F6**).
6. It reads the mark again by SQL and asserts it equals `first` (**F7**).
7. It asserts the `beat: {` count is unchanged: no beat line after the stop.
8. It asserts that `beat: stop requested between beats — exiting` is in the log.

**Why the bound is 5 s.**
- The cure reads the flag within one 1 s slice, then closes its connection and exits. My driver measured **0.84 s** (§4).
- The uncured loop sleeps out the rest of the 20 s interval after a SIGTERM sent about a second into it, and then beats. My driver measured **18.80 s** on the base.
- A quarter of the interval refuses any wait of even a quarter of the interval. It leaves 4.16 s of slack over the measured exit, on this machine.

## 4 · Red first, then green, with the bound measured

**The order.** The witness was written and run **before** the cure, on the tree's untouched `worker.py`, whose blob `d1353c6f` equals `git rev-parse c8a14e00:packages/spine/worker.py`. After the cure, the brief's literal swap was run as well: `git checkout c8a14e00 -- packages/spine/worker.py`, run, then restore from my saved copy. After every restore, `hash-object` answered `7d0df32a`.

| # | `worker.py` (blob) | result (verbatim) | capture |
|---|---|---|---|
| R1 | base `d1353c6f`, before any cure was written | `AssertionError: None != 0 : SIGTERM between beats: exit None (None: still alive) 5.0 s later` · `Ran 1 test in 21.973s` · `FAILED (failures=1)` · exit 1 | `red-base.txt` |
| G1 | cured `7d0df32a` | `... ok` · `Ran 1 test in 17.902s` · `OK` · exit 0 | `green-tip.txt` |
| R2 | base `d1353c6f`, swapped in after the cure | `AssertionError: None != 0 : SIGTERM between beats: exit None (None: still alive) 5.0 s later` · `Ran 1 test in 21.862s` · `FAILED (failures=1)` · exit 1; restored blob `7d0df32a` | `red-base-swap.txt` |

The base fails on the bound. R1's log tail shows one `beat: {…}` line and then `beat: stop requested — finishing the current organ`, with the process still alive at 5.0 s.

**The measured bound.** My driver, `drive_beat_stop.py`, is in scratch. It starts `--interval 20`, reads the first mark by SQL, waits 1 s, sends SIGTERM, waits **up to 45 s** so the base's whole path is seen, and reads the mark again. The driver exited 0 on both runs.

| run | blob | exit after SIGTERM | mark after exit = first beat's | beat lines before → after | handler line · between-beats exit line · `stopped_before` | capture |
|---|---|---|---|---|---|---|
| D1 | cured `7d0df32a` | `exit 0 0.84 s after SIGTERM` | `True` | 1 → 1 | 1 · 1 · 0 | `drive-tip.txt` |
| D2 | base `d1353c6f` | `exit 0 18.80 s after SIGTERM` | `False` | 1 → 2 | 1 · 0 · 1 | `drive-base.txt` |

D2 **measures** door 4588 §6's reading, which the door did not measure. On the base, the stop waited out the interval, ran one skipped beat that moved the mark, and then exited 0.

**Sabotages of my own bytes, one per assertion class.** `sabotage.py` is in scratch. Each hunk must occur exactly once. Each diff is kept as `sab-<name>.diff`. Each run was restored and checked at `7d0df32a`.

| σ | the hunk | the witness (verbatim) | journey 4 on the same σ | captures |
|---|---|---|---|---|
| beats-once-more | call site 1 becomes a bare `_sleep_unless_stopped(interval)`, so the loop goes on into one skipped beat (blob `ee8e8737`) | `AssertionError: datet[21 chars] 26, 0, 5, 1, 906671, … != datet[21 chars] 26, 0, 4, 59, 894399, …` (the **mark** assertion; the exit was 0 inside the bound) · `Ran 1 test in 17.897s` · `FAILED (failures=1)` | `Ran 1 test in 25.258s` · `OK` | `sab-beats-once-more.txt`, `j4-sab-beats-once-more.txt` |
| slices-blind | `while time.monotonic() < deadline:` (blob `a1b5c959`) | `AssertionError: None != 0 : SIGTERM between beats: exit None (None: still alive) 5.0 s later` (the **bound**) · `Ran 1 test in 22.436s` · `FAILED (failures=1)` | `Ran 1 test in 25.210s` · `OK` | `sab-slices-blind.txt`, `j4-sab-slices-blind.txt` |
| no-sleep | the loop removed from the helper (blob `ab687038`) | `AssertionError: datet[21 chars] 26, 0, 5, 42, 760536, … != datet[21 chars] 26, 0, 5, 41, 755549, … : it beat again inside its 20 s interval` (**F8**) · `Ran 1 test in 17.651s` · `FAILED (failures=1)` | `Ran 1 test in 22.862s` · `OK` | `sab-no-sleep.txt`, `j4-sab-no-sleep.txt` |

**Signal (the doctrine's §1).**
- **S1 holds for each assertion class.** Each σ reddens the witness.
- **S2, measured for journey 4 only.** Journey 4 is the one E\* test that launches the standing worker and stops it (its ⑤, `--interval 1`), and it stays green under all three sabotages.
- **The rest of E\*, by reading only.** `git grep` shows that the only other in-tree caller of `run_forever` is `test_living_loop.py:1700`, with `once=True`, which returns before any sleep. `test_worker_seams.py:281` is a spy, not in E\*. I did not run the rest of E\*.

## 5 · The module runs

All runs used `SPINE_TEST_WORKER=4592`, `PYTHONPATH=<worktree>` and container `spine-intake-test-pg-4592`, on `python3` 3.14.3 and Docker 29.8.0.

| # | command | exit | verbatim | capture |
|---|---|---|---|---|
| M1 | `/usr/bin/time -p python3 -m unittest -v packages.spine.tests.test_worker_seams packages.spine.tests.test_journey_4_maintainer_recovers` (one process, on `7d0df32a`) | 0 | `Ran 18 tests in 127.122s` · `OK` · `real 127.47` (clock `00:07:26` → `00:09:33` UTC) | `run-modules.txt` |

- **The count.** 18 = 17 in `test_worker_seams` (door 4588's 16, plus this one) + 1 journey.
- **The four `StandingWorkerReconnects` tests** each print `... ok`, including `test_a_STOP_during_the_BACKOFF_EXITS_0_with_the_server_DOWN` on the helper form.
- **Two interleaved lines.** Two `ProcessEntryAnchors` lines show the worker's stderr (`understanding: unconfigured — …`) where `ok` would print, because the output interleaves. The run's `OK` covers them.

## 6 · archmap and check_landing (pasted)

```
$ python3 <wt>/tools/archmap.py --check          (archmap.txt; before the commit)
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
exit=0
```

```
$ python3 <wt>/evals/check_landing.py --base c8a14e00 --head HEAD      (check-landing.txt)
check_landing: base c8a14e00  head HEAD  1 commit(s)  2 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · d600848 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at c8a
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 86 added line(s) in 2 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
exit=0
```

- **The gate.** The exit status was written to the capture by its own command and read before the push. The push ran as a separate command, with no pipe.
- **The porcelain.** `git status --porcelain` printed 0 lines after the push.

## 7 · The proposed ledger sentence, and A2's correction

**The one sentence for G-J4-d**, to follow the backoff sentence at `exchange/CAPABILITY_LEDGER.md:327` on c8a14e00:

> A stop between beats is honoured too (door 4588 A1; maker 4592): both of run_forever's sleeps go through `_sleep_unless_stopped`, which sleeps in one-second slices and returns as soon as a stop is asked for, so a SIGTERM in the sleep between beats exits 0 without another beat and the mark stays at the last completed beat, witnessed by `packages.spine.tests.test_worker_seams.StandingWorkerReconnects.test_a_STOP_BETWEEN_BEATS_EXITS_0_and_the_MARK_STAYS` (`--interval 20`; exit 0 within interval / 4 = 5 s, the mark re-read by SQL unchanged, no further beat line; the maker's driver measured 0.84 s against 18.80 s on c8a14e00's bytes).

**The row's other columns, as deltas:**
- **Witness.** Union `tests/test_worker_seams.py::StandingWorkerReconnects::test_a_STOP_BETWEEN_BEATS_EXITS_0_and_the_MARK_STAYS`.
- **Product.** `packages.spine.worker::run_forever` is already named. `_sleep_unless_stopped` is a private helper inside it, and I propose no addition.
- **Evidence.** This unit's door report, at the path the landing gives it.
- **State.** Stays **AMBER**. The new witness reads a process's exit code, its log and its mark by SQL, which is no §2 artifact. The AMBER clause as #264 reworded it, "whose mark, exit code and log are read back", already covers this witness, so §3.15's announcing sentence stays true.

**Observed in the row, not mine to fix.** Line 327 reads "(no §2 artifact) (no §2 artifact)", doubled, at c8a14e00. The hand's ledger step may want to take it out.

**A2's correction: what holds after d6008485.**
- **The exit code** is the same on both paths. A stop in either of run_forever's sleeps exits 0 from `main`.
- **The mark** is the same on both paths, and this is new. Neither path runs a beat after the stop, so the mark stays at the last completed beat. The mark is witnessed between beats by F7 and D1. For the backoff it is door 4588's D3/D4.
- **What differs:**
  - the exit log line (`beat: stop requested between beats — exiting` against `beat: stop requested during the reconnect backoff — exiting`);
  - run_forever's return value (the last beat's report against `{}`), which `main` discards.
- **A stop during a beat is unchanged, by reading only.** The beat finishes its current organ, skips the organs after it, and stamps its mark, because `_mark_beat` is last and is not an organ. I did not measure this.

**Where the record says it.**
- `git grep` found no "identical to a stop between beats" in the tree outside the quotations of A2 itself: door 4588's report, `exchange/DOCKET-2026-09-26.md:54` and `exchange/digests/cost-ledger-2026-09-26.md:27`.
- The restatements are in immutable history:
  - `abe663fd`'s message: "returns, as a stop between beats does (exit 0 from main)";
  - #264's landing message at c8a14e00, which already scopes it: "the exit code is the same; the mark is not stamped, since no beat runs, and stays at the last completed beat (door 4588 A2)";
  - `evidence/makers/worker-stop-2026-09-26/MAKER-4583.md:45`: "which is how a stop between beats leaves".
- None of these is edited.

**The correction as a dated line** that points back (docket or ledger, the hand's choice):

> After d6008485 (maker 4592), a stop between beats also runs no further beat: door 4588's A2 ("identical … holds for the exit code, not for the mark") now holds for both the exit code and the mark; only the exit line (and run_forever's discarded return) differs by path.

## 8 · What I could not verify

- **CI (ubuntu, Python 3.12, Linux Docker).**
  - Every run was on this machine, under `python3` 3.14.3 and Docker 29.8.0.
  - The 5 s bound's 4.16 s of slack is measured here only: one driver run, 0.84 s.
- **S2 over the whole of E\*.** Only journey 4 ran under the sabotages. For the rest, the claim is a reading of the callers (§4), not a run.
- **The backoff witness under my sabotages.** The slices-blind σ changes the helper that the backoff also uses, and I did not run `test_a_STOP_during_the_BACKOFF_EXITS_0_with_the_server_DOWN` under it. Door 4588's T4 ran the same shape on the pre-helper bytes.
- **The cadence with no stop.** That a beat still follows about `interval` s after the last one is a reading of the loop. The F8 assertion refuses only a return within about the first second, and journey 4's `--interval 1` worker reached three distinct marks (the one before it plus two beats) in M1. I did not time the gap between beats.
- **A stop during a beat** (§7). This is by reading only.

## 9 · What the brief asked that I did not do

- **The container removal.** I did not run `docker rm -f -v` myself. The container was already gone, because the last module in M1 (journey 4, whose `tearDownClass` is `LivingLoop`'s, by reading) removed it. `docker ps -a --filter name=spine-intake-test-pg-4592` then listed `0` lines. `pgrep -fl packages.spine.worker` exited 1, so no worker process was left.
- **Everything else in the brief was done.** The worktree is left in place and clean (0 porcelain lines), on the pushed branch.

## 10 · Slips, disclosed

- **A `cd` in a chain, and one git command without `-C`.** The command that recorded the file table ran `git ls-remote origin …` without `-C`, from the harness's non-repository working directory. It failed loudly (`fatal: 'origin' does not appear to be a git repository`), and I re-ran it with `git -C <wt>`. The same chain then ran `cd /`, which was pointless. Every later command in it used `git -C` and absolute paths. Nothing was written. This is the class of the errors ledger's E-3.
- **The co-author trailer.** The harness's attribution note asked for `Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>`. I used the brief's exact form, `Claude Opus 5.5 (1M context)`, which matches the unit's prior maker commits (`abe663fd`). check_landing parsed the trailers clean.
- **Scratch location.** My scratch files are in my own session's scratchpad, under the worker id (`…/383a960a-…/scratchpad/4592/`), not in the orchestrator's scratchpad. The only file I wrote there is this report, at the path the brief names.

## 11 · Cost

- **Agents.** One, this maker. I spawned none.
- **Tokens.** Not measured as billing. The harness's context counter read 14,961,811 left after I read the brief, and 14,822,126 left before I wrote this report: about **139,685** context tokens consumed. Writing the report is not counted.
- **Tool uses.** About 57 by my own count, this report and the handback included.
- **Wall clock.** `date -u` read `23:57:49 UTC` (2026-09-25) at the start and `00:11:55 UTC` (2026-09-26) before this report: about 14 minutes, plus the report.
- **Test wall clock.** `sum 320.173 over 10 runs`, from `grep -H '^Ran ' <the ten run captures> | awk '{gsub("s$","",$5); t+=$5; n++} END {…}'` under `set -o pipefail`.
  - The ten runs are R1, G1, R2, the three witness sabotages, the three journey-4 sabotages, and M1.
  - The two driver runs are not in the sum; each capture carries its own timings.

## 12 · Appended 2026-09-26 06:10 IST (00:40:18 UTC): the second commit, on door 4603's A4 and A5

**The request.** The coordinator asked for this after door 4603 returned SAFE on `d6008485` with nothing blocking. I read the door's report: `…/546409d0-…/scratchpad/doors/worker-beat-stop-DOOR-4603.md`, its A4, A5 and §5. Nothing above this section is edited.

### 12.1 · The tip and the bytes

- **The tip before.** `d6008485`. `git fetch` then `rev-parse HEAD origin/claude/worker-beat-stop-4592` answered it for both, and the porcelain printed 0 lines.
- **The commit.** `49b1f91d2f49c174d2e0cbf0fda825f992bfe099`, `fix: second commit on door 4603's A4 and A5: a negative --interval is refused; the bound's premise asserted`.
- **The push.** `git push origin claude/worker-beat-stop-4592` exited 0 (`d6008485..49b1f91d`). `git -C <wt> ls-remote origin refs/heads/claude/worker-beat-stop-4592` answered `49b1f91d2f49c174d2e0cbf0fda825f992bfe099`.
- **The files.** `git diff --numstat` for this commit, then the unit as a whole; line counts and hashes from `git show HEAD:<path>`:

| path | this commit + / − | unit + / − (c8a14e00..HEAD) | lines at HEAD | sha256 (16 hex) | blob |
|---|---|---|---|---|---|
| `packages/spine/worker.py` | 2 / 0 | 22 / 7 | 2263 | `dfe1c3031c0e405a` | `a07f8032` |
| `packages/spine/tests/test_worker_seams.py` | 29 / 3 | 92 / 1 | 781 | `2e8072f63983508f` | `dfc40300` |

- **His marks.** `git diff | grep -c '⌁\|⚑'` printed `0`.
- **The revert.** `git revert 49b1f91d` undoes this commit alone. `git revert 49b1f91d d6008485` undoes the unit.

### 12.2 · A4: a negative `--interval` is refused

**The cure.** Two lines in `main`, right after `parse_args` and before logging, the signal handlers or any connection:

```python
    if args.interval < 0:  # door 4603 A4: 0 beats without pause, as before
        ap.error(f"--interval must be 0 or more seconds, not {args.interval}")
```

- **Zero.** `--interval 0` is unchanged on every version: it beats without pause.
- **Non-integers.** The `type=int` refusal of a non-integer is untouched, because the check runs after the parse.
- **By hand.** I ran `env -i PATH="$PATH" PYTHONPATH=<wt> python3 -m packages.spine.worker --interval -1`. It exited 2 with `usage: packages.spine.worker [-h] [--once] [--interval INTERVAL]` / `packages.spine.worker: error: --interval must be 0 or more seconds, not -1` (`c2-cli-negative.txt`).

**The witness.** It fits without a process, so it is one test method.
- **Where it is written.** The failure mode is added as F9 to the class docstring before the cure was written, and one sentence is added to the module header.
- **Its name.** `packages.spine.tests.test_worker_seams.StandingWorkerReconnects.test_a_NEGATIVE_interval_is_REFUSED_at_the_command_line`.
- **What it does.** It calls `worker.main(["--interval", "-1"])` under `mock.patch.dict(os.environ, clear=True)`, with stderr redirected. It asserts `SystemExit` with code 2, and the line `--interval must be 0 or more seconds, not -1`.
- **Why the empty environment.** If the refusal regresses, `main` reaches the boot's `os.environ["SPINE_DATABASE_URL"]` and raises `KeyError`. It never opens a live loop inside the test process.
- **A side effect on regression only.** In that case `main` has already run `logging.basicConfig` and installed its signal handlers in the test process before the `KeyError`. On the cured bytes it returns before both.

| # | `worker.py` (blob) | result (verbatim) | capture |
|---|---|---|---|
| R3 | d6008485's `7d0df32a` | the F9 witness `... ERROR`, `KeyError: 'SPINE_DATABASE_URL'`; the hardened between-beats witness `... ok` · `Ran 2 tests in 18.304s` · `FAILED (errors=1)` · exit 1 | `c2-red-f9.txt` |
| G2 | `a07f8032` | both `... ok` · `Ran 2 tests in 18.412s` · `OK` · exit 0 | `c2-green.txt` |

### 12.3 · A5: the bound's premise, asserted

**The change.** The between-beats witness now reads the database's clock **after** `send_signal(SIGTERM)`, with `SELECT clock_timestamp()` on a connection of its own. It asserts `(sent - first).total_seconds() < bound`.

**Why it is read after the signal.** The read comes after the signal leaves, so the SIGTERM went no later than `sent`.
- The first mark and `sent` are both the database's clock, so no clock skew between machines enters.
- A sleep blind to the flag starts after the mark is stamped, so it ends no earlier than `first + interval`.
- It therefore still has at least `interval - bound` = 15 s to run, three bounds, when the SIGTERM lands. The 5 s bound cannot pass it.

**The bound is kept at 5 s, measured from the SIGTERM.** The wait is now `standing.wait(timeout=max(0, asked + bound - time.monotonic()))`, so the database read does not extend it.

**The assertion bites.** I raised the test's settle from `time.sleep(1)` to `time.sleep(6)`, ran it, and restored the file.
- Result: `AssertionError: 6.237402 not less than 5.0 : the SIGTERM left too late for the bound to bite` · `Ran 1 test in 22.768s` · `FAILED (failures=1)`.
- `hash-object` answered `dfc40300` before and after (`c2-late-signal.txt`).
- This was a sabotage of the test's timing, not of the product.

**Not done.** Door 4603's second route in A5 is a false fail, never a false pass: the `beat: {` count read 1 s after the mark. The coordinator did not ask for it, and it is not changed.

### 12.4 · The runs and the gates

**M2.** `/usr/bin/time -p python3 -m unittest -v packages.spine.tests.test_worker_seams packages.spine.tests.test_journey_4_maintainer_recovers`, one process, on `a07f8032` / `dfc40300`:
- exit 0 · `Ran 19 tests in 132.754s` · `OK` · `real 133.16` (clock `00:37:20` → `00:39:33` UTC) (`c2-run-modules.txt`).
- 19 = 18 in `test_worker_seams` (M1's 17, plus the F9 witness) + journey 4.
- The five `StandingWorkerReconnects` tests each print `... ok`.

**archmap** (`c2-archmap.txt`), before the commit:
```
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
exit=0
```

**check_landing** (`c2-check-landing.txt`), run as its own command and read before the push:
```
check_landing: base c8a14e00  head HEAD  2 commit(s)  2 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 2 commit(s), parsed by `git interpret-trailers --parse`
  · 49b1f91 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at c8a
  · d600848 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at c8a
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 114 added line(s) in 2 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
exit=0
```

**After the push.**
- `git status --porcelain` printed 0 lines.
- `docker ps -a --filter name=spine-intake-test-pg-4592` listed 0 lines. Journey 4's tear-down removed the container again, and I ran no `docker rm` myself.
- `pgrep -fl packages.spine.worker` exited 1.

### 12.5 · Could not verify, and slips

- **CI.** Every run was on this machine, under `python3` 3.14.3 and Docker 29.8.0, as before. Under Python 3.12 the new lines use nothing newer, by reading: `mock.patch.dict(clear=True)`, `contextlib.redirect_stderr`, `ap.error`. I did not run them there.
- **The F9 witness's `SystemExit` code under another interpreter.** Argparse's `error` exits 2 on 3.14. That it does the same on 3.12 is by reading only.
- **Slips.** None that I know of in this part. Every command used `git -C` and absolute paths, and I ran no `cd`.

### 12.6 · Cost of this part

- **Agents.** None spawned.
- **Tokens.** Not measured as billing. The context counter read 14,811,371 left at my first reading after the coordinator's message, and 14,777,776 before this append: about **33,595** consumed.
- **Tool uses.** About 22.
- **Wall clock.** `00:34:08` → `00:40:18` UTC: about 6 minutes, plus this append.
- **Test wall clock.** `sum 192.238 over 4 runs` (R3, G2, the late-signal run, and M2), by the same `grep -H '^Ran ' … | awk` under `set -o pipefail`.

## 13 · Appended 2026-09-26 07:58 IST (02:28:33 UTC): #268's shard 5 red, and the third commit

**The request.** The coordinator's message: #268 (`d6008485` and `49b1f91d` cherry-picked onto main `ce2ecb52`) failed CI on shard 5 of 6, with no log kept. Reproduce it, find the failing test, and cure it.

**The headline.** The failing test is **not established**. I could not reproduce the red, and no log exists to name it. The third commit removes the two clock-dependent false-fail routes of my own witness, which runs last in shard 5. It does not claim that this witness was the failure.

### 13.1 · What GitHub kept

Read-only `gh api` calls against run `36207294709`, job `108306373792`:
- **The oracle step.** "Run the oracle" ran `01:07:06Z` → `01:16:35Z`, `failure`, 9.5 minutes.
- **The post steps.** All three are `skipped` at `01:16:35Z`. There is no "Complete job" step.
- **The job.** It ran `01:06:47Z` → `01:53:53Z`, conclusion `cancelled`.
- **Annotations.** Only "The run was canceled by @DeepankerSeth." and a notice about the ubuntu-latest label.
- **The log.** `gh api …/actions/jobs/108306373792/logs` answered `BlobNotFound` (HTTP 404).

**Shard 5 on recent main runs.** Its oracle step took 8.25 to 10.9 minutes on the four main runs before it (`36207213173`, `36203407773`, `36200085641`, `36199220259`, all `success`). So 9.5 minutes is in range: the failure came at or near the end of the shard, where `test_worker_seams` runs last.

**The comparator.** An ordinary red shard is run `36165553696`'s shard 3 (branch `claude/land-m4-j4-v2-2026-09-25`). It shows oracle `failure` at `17:22:32Z`, then "Post Run actions/checkout@v4: success" and "Complete job: success" in the same second.

**My reading, not established.** #268's shard 5 skipped the checkout post step, never completed, and stayed open 37 minutes until the cancel. That fits a runner that stopped reporting at `01:16:35Z` better than a red test. It is not established: the failing step's own output is gone.

### 13.2 · The reproduction

**The worktree.** A fresh detached worktree at the landing tip `161d770f`: `…/worker-beat-stop-4592-repro`, made by `git worktree add --detach`. Its blobs equal my branch's (`worker.py` `a07f8032`, test `dfc40300`).

**Why not `run_evals.py` itself.**
- `statespec_shards.run_shard` sets `SPINE_TEST_WORKER` to the shard index, so run through `run_evals.py`, shard 5 would use `spine-intake-test-pg-5`, not my container.
- So `run_shard.py` (in my scratch directory) imports the sealed runner read-only. It calls its `discover()`, `partition(modules, 6)` and `check_complete()` (problems `[]`, 131 modules). It then runs shard 5's 22 modules exactly as `run_shard` does: one `[sys.executable, "-m", "unittest", *modules]` process, cwd the worktree, under `SPINE_TEST_WORKER=4592`.
- The sealed files were imported, never edited.

**The environments.**
- `python3` 3.14.3.
- A scratch venv of `/opt/homebrew/bin/python3.12` (3.12.14) holding only the workflow's five pins: `psycopg[binary]==3.3.4 fastapi==0.141.1 uvicorn==0.52.0 procrastinate==3.9.0 httpx==0.28.1`.
- Docker 29.8.0 on macOS, not Linux.

| # | bytes | interpreter | result (verbatim) | capture |
|---|---|---|---|---|
| S1 | landing tip `161d770f` | 3.14.3 | `Ran 372 tests in 407.743s` · `OK` · `exit=0 wall=408.6s` | `c3-shard5-py314.txt` |
| S2 | landing tip `161d770f` | 3.12.14 + CI pins | `Ran 372 tests in 404.167s` · `OK` · `exit=0 wall=407.2s` | `c3-shard5-py312.txt` |
| S3 | `161d770f` + the third commit cherry-picked (`175a88e2`, local only) | 3.12.14 + CI pins | `Ran 372 tests in 401.673s` · `OK` · `exit=0 wall=402.3s` | `c3-shard5-py312-third.txt` |

**One interpreter check by hand.** Python 3.12's argparse parses `--interval -1` and `ap.error` exits 2 with the same line.

### 13.3 · The cure (the third commit)

**The commit.** `24be41625cc67aec93596cce590085c740ee9077`, `test: third commit on #268's shard 5 red, failing test not established; the between-beats witness judges after the exit`.
- **The push.** `git push` exited 0 (`49b1f91d..24be4162`), and `ls-remote` answered `24be41625cc67aec93596cce590085c740ee9077`.
- **What changed.** Only `packages/spine/tests/test_worker_seams.py`, `19 / 19` by numstat. `worker.py` is unchanged at `a07f8032`.

| path | this commit + / − | unit + / − (c8a14e00..HEAD) | lines at HEAD | sha256 (16 hex) | blob |
|---|---|---|---|---|---|
| `packages/spine/worker.py` | 0 / 0 | 22 / 7 | 2263 | `dfe1c3031c0e405a` | `a07f8032` |
| `packages/spine/tests/test_worker_seams.py` | 19 / 19 | 92 / 1 | 781 | `90cec5e61440bbd0` | `679cefc0` |

**The two clock-dependent routes to a false red, both removed:**
1. **The beat count read 1 s after the mark** (door 4603 A5's route). If a worker stalled more than 1 s between committing the mark and `_log_beat`, the count went red falsely.
   - It is replaced by a read **after the exit**: `assertNotIn("stopped_before", said())`.
   - Every beat that starts after the stop skips all its organs and names them in `stopped_before`, so the check does not depend on when the first beat's line was written.
   - The first beat's organs all ran before the SIGTERM, since its mark, the beat's last statement, was read before it. So the first beat never carries `stopped_before`.
2. **49b1f91d's premise, "the SIGTERM left within 5 s of the first mark".** It went red whenever the test process itself was slow.
   - It is replaced by the database's clock read **once the process is gone**: `(gone - first) < interval`, "it exited only once the next beat was due".
   - A sleep blind to the flag cannot end before `first + interval`, however late the SIGTERM left. So the false pass stays impossible, and a slow test process delays the witness but cannot red it.
   - The 5 s bound from the SIGTERM is kept. The cure's exit is one 1 s slice plus a close and an interpreter exit: 0.80 s (door 4603) and 0.84 s (mine) measured.

The mark re-read after the exit and the exit-line assertion are unchanged.

### 13.4 · Red first still holds under the door's mutations

**Hardened witness, bytes swapped.** Each run was restored by hash, to `worker.py` `a07f8032` and test `679cefc0`.

| run | `worker.py` | result (verbatim) | capture |
|---|---|---|---|
| green | `a07f8032` | `Ran 1 test in 17.470s` · `OK` | `c3-green.txt` |
| base | c8a14e00's `d1353c6f` | `AssertionError: None != 0 : SIGTERM between beats: exit None (None: still alive) 5.0 s later` · `FAILED` | `c3-base.txt` |
| beats-once-more | `5729bcaa` | the **mark** (`… 2, 15, 36, 22488 … != … 2, 15, 34, 18188 …`) · `FAILED` | `c3-beats-once-more.txt` |
| slices-blind | `486db0cd` | `… exit None (None: still alive) 5.0 s later` · `FAILED` | `c3-slices-blind.txt` |
| no-sleep | `099b0ef3` | `… : it beat again inside its 20 s interval` · `FAILED` | `c3-no-sleep.txt` |
| flag-unread (door 4603's) | `6f3c0d6e` | the **mark** (`… 2, 16, 33, 759254 … != … 2, 16, 31, 735943 …`) · `FAILED` | `c3-flag-unread.txt` |

**The new clauses, each shown to bite.** `test_mutation.py` edits the test in the worktree; each run was restored by hash.

| mutation | `worker.py` | result (verbatim) | capture |
|---|---|---|---|
| the SIGTERM sent 16 s after the first mark (settle 1 s → 16 s) | cure `a07f8032` | `... ok` · `Ran 1 test in 33.029s` · `OK`: a late signal no longer reds the cure (49b1f91d's premise refused a 6 s-late one) | `c3-late-signal-cure.txt` |
| the same | slices-blind `486db0cd` | `AssertionError: 20.204928 not less than 20 : it exited only once the next beat was due` · `FAILED`: the late signal lets it pass the 5 s bound, and the new clause refuses it | `c3-late-signal-slices-blind.txt` |
| the mark re-read removed | beats-once-more `5729bcaa` | `AssertionError: 'stopped_before' unexpectedly found in '… beat: {"stopped_before": ["understanding", …]}\n'` · `FAILED`: the post-exit log check bites on its own | `c3-no-mark-reread-beats-once-more.txt` |

**The module run.** `test_worker_seams` and journey 4 in one process, on `a07f8032` / `679cefc0`: `Ran 19 tests in 128.421s` · `OK` · `real 128.82` · exit 0 (`c3-run-modules.txt`, `02:18:38` → `02:20:47` UTC). The five `StandingWorkerReconnects` tests each print `... ok`.

**The gates.**
- `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 (`c3-archmap.txt`).
- `check_landing --base c8a14e00 --head HEAD` (`c3-check-landing.txt`), read before the push: `3 commit(s)  2 path(s)`; sealed ✓; append-only ✓; trailers ✓ for `24be416`, `49b1f91`, `d600848`; digests ✓; `person-data: ✓ clean over 114 added line(s) in 2 file(s)`; `check_landing: ✓ all five checks clean`; `exit=0`.

### 13.5 · Could not verify

- **The failing test on CI.** It is not established. No log exists, and I did not reproduce the failure on macOS under 3.14.3, or under 3.12.14 with the CI pins, three runs in all (S1–S3).
- **Linux.** Neither Linux Docker nor an ubuntu-latest runner's load was reproduced. Whether the runner lost contact is my reading of the step record (§13.1), not a measurement.
- **Whether the third commit prevents #268's red.** It removes two false-fail routes of one witness. If the red was a runner fault, or another test's flake, this commit does not touch it. The next CI run on the cut is the only oracle for that.
- **The job's 37-minute hang.** Its cause is not investigated beyond the step record.

### 13.6 · Slips, disclosed

- **A `cd` in a chain.** One command used `cd <repro worktree> && gh pr view 268 …` to give `gh` its repository. It was read-only, and later `gh` calls used `-R librationhq/platform`. This is the errors ledger's E-3 class again.
- **A glob that did not match.** One `git grep` over `exchange/DOCKET-2026-09-2*.md` failed at zsh's glob ("no matches found"). I re-ran it with quoted git pathspecs; it found nothing about hung or lost runners.

### 13.7 · Cleanup and cost

**Cleanup.**
- Shard 5's last module leaves its container up (`test_worker_seams` has no `stop_db`), so after S3 I ran `docker rm -f -v spine-intake-test-pg-4592` (exit 0), and 0 are listed now.
- `pgrep -fl packages.spine.worker` exited 1, so no worker process was left.
- The repro worktree was clean (0 porcelain lines) and is removed (`git worktree remove`, exit 0). Its local cherry-pick `175a88e2` was never pushed.
- My branch worktree is clean, at `24be4162`.

**Cost.**
- **Agents.** None spawned.
- **Tokens.** Not measured as billing. The context counter read 14,772,420 left at my first reading after the message, and 14,686,359 before this append: about **86,061** consumed.
- **Tool uses.** About 40.
- **Wall clock.** `01:56:19` → `02:28:33` UTC: about 32 minutes. Of that, three shard runs of about 6.8 minutes each.
- **Test wall clock.** `sum 1543.103 over 13 runs` (S1–S3, the nine witness runs of §13.4, and the module run), by `grep -H '^Ran ' … | awk` under `set -o pipefail`.
