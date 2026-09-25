# DOOR 4568: the living loop's dead-wire fake on Linux (maker 4561)

*Door 4568 (Opus 5.5, xhigh). I built none of this. Clock: first `date -u` 2026-09-25T17:55:54Z, last 2026-09-25T18:23:05Z. I spawned no agents. I wrote nothing on main or the branch, and nothing in any worktree. My captures are under `/private/tmp/claude-501/-Users-deepankerseth/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4568/`, the session scratchpad, which is volatile.*

## The tip and the bytes

- `git fetch` gave `origin/claude/shard3-isolation-4561` = `755d87978741cffc0940147414475a121059e697` and `origin/main` = `96a6c05129f70a03cc4f224ec58ea096cd113305`. `git log origin/main..tip` shows two commits, `060969d2` then `755d8797`. `060969d2`'s parent is `96a6c051`.
- **Throwaway worktrees**, both detached and both removed at the end (`git worktree remove` exit 0 on each; `git status --porcelain` was empty on each just before):
  - `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4568-shard3` at `755d8797`
  - `…/door-4568-shard3-before` at `060969d2`
- **Journey 4's blob is the same in all four commits.** `git rev-parse <c>:packages/spine/tests/test_journey_4_maintainer_recovers.py` gives `1def9c7c706ec0d21b5d87e063729b120ab91100` for `03422817`, `f9831ee0`, `060969d2` and `755d8797`.
- `git diff --numstat origin/main 755d8797`:
  - `2 1 ARCHITECTURE_MAP.md`
  - `559 0 packages/spine/tests/test_journey_4_maintainer_recovers.py`
  - `21 1 packages/spine/tests/test_living_loop.py`
- **sha256 at the tip (first 16 hex) and `wc -l`.** All three match the maker's table.
  - `test_living_loop.py`: `cc01ad9dc1d4d219`, 2862 lines
  - journey 4: `51e788f53c9acc0b`, 559 lines
  - `ARCHITECTURE_MAP.md`: `e7320bd80d95e582`, 1421 lines

## The cause re-derived (pasted lines, both platforms)

**The harness.** I rebuilt the maker's harness from its own dockerfile. Its sha256 is `b4c50fe9348d81ef…` and `in_container.sh` is `3f738a7089cc15b4…`, the same prefixes the maker's report gives. The image was tagged `spine-linux-4568:py312`, and I wrote my own `run_linux.sh` and `in_container.sh` naming the container `spine-linux-4568-*`. Inside it:
- `Python 3.12.14`
- `Linux 7.0.12-linuxkit aarch64`
- `OpenSSL 3.5.7`

CI's log (`shard3-246.log`:16/147) reads `Image: ubuntu-24.04` and `/opt/hostedtoolcache/Python/3.12.14/x64`. **So my harness is Linux, but it is not CI's kernel or architecture.** macOS runs used the host's `python3` = 3.14.3.

**At `060969d2` (before the cure), Linux, journey 4 alone** (`SPINE_TEST_WORKER=4568 python -m unittest packages.spine.tests.test_journey_4_maintainer_recovers`, exit 1):
```
FAIL: test_a_MAINTAINER_brings_a_FAILED_campus_back_and_a_STRANGER_verifies_the_night (packages.spine.tests.test_journey_4_maintainer_recovers.MaintainerRecovers.test_a_MAINTAINER_brings_a_FAILED_campus_back_and_a_STRANGER_verifies_the_night)
  File "/h/wt/packages/spine/tests/test_journey_4_maintainer_recovers.py", line 328, in test_a_MAINTAINER_brings_a_FAILED_campus_back_and_a_STRANGER_verifies_the_night
AssertionError: Tuples differ: (['breaker_open', 'transport_error'], True) != (['transport_error'], True)
- (['breaker_open', 'transport_error'], True)
+ (['transport_error'], True) : {'cause': ['breaker_open', 'transport_error'], 'gated_at_u1': False, 'needs_operator': True, 'steps_degraded': ['u2', 'u3', 'u4', 'u6', 'u7', 'u8']}
Ran 1 test in 20.780s
FAILED (failures=1)
```
The `+` payload is character-for-character the one in CI's #246 log (`shard3-246.log`:265).

**At `755d8797` (the tip), Linux, journey 4 alone** (exit 0): `Ran 1 test in 33.632s` / `OK`. macOS 3.14.3 at the tip (exit 0): `Ran 1 test in 33.286s` / `OK`.

**Probe 1: the maker's own probe** (`probe_dead_wire.py`, sha256 `b3ce0f5f9b4b6639…`, 200 trials). It lifts the class by AST from the file at each commit.

| file | Linux py3.12.14 (my harness) | Linux py3.14.7 (`python:3.14-slim`, interpreter control) |
|---|---|---|
| `060969d2` as-is | `answered=199 refused=1` | `answered=199 refused=1` |
| `060969d2` + shutdown patch | — | `refused=200` |
| `755d8797` as-is | `refused=200` | `refused=200` |

**Probe 2: my own probe** (`probe_4568.py`). It imports the **real** `FakeProvider` from the worktree, with no lifting. Per trial it does `FakeProvider()`, then `close()`, waits 100 ms, then makes two connects 50 ms apart. It records the pair, `connections`, and whether the accept thread is alive after close. N=200, pasted verbatim, both pre-close waits (0 s and 0.01 s) giving the same result:
- Linux, `060969d2`: `linux py3.12.14 N=200 pre-close-sleep=0.0 pairs={('answered', 'refused'): 200} {'connections=1': 200} {'accept-thread-alive-after-close': 200} shutdown-on-listener: no error`
- Linux, `755d8797`: `linux py3.12.14 N=200 pre-close-sleep=0.0 pairs={('refused', 'refused'): 200} {'connections=0': 200} {'accept-thread-gone-after-close': 200} shutdown-on-listener: no error`
- macOS, `060969d2`: `darwin py3.14.3 N=200 pre-close-sleep=0.0 pairs={('refused', 'refused'): 200} {'connections=0': 200} {'accept-thread-gone-after-close': 200} shutdown-on-listener: OSError errno=57 (Socket is not connected)`
- macOS, `755d8797`: the same line as macOS at `060969d2`.

**The same mechanism, seen inside the product** (my `deadwire_measure.py`, which wraps the living loop's dead-wire test in-process only):
- Linux at `060969d2`, test alone:
  `DEADWIRE PASS | fake.connections=1 | outcomes=[True, False, False, False] | degraded=[{'cause': ['breaker_open', 'transport_error'], 'gated_at_u1': False, 'needs_operator': True, 'steps_degraded': ['u2', 'u3', 'u4', 'u6', 'u7', 'u8']}] | runs(step,cause)=[('u1', None), ('u2', 'transport_error'), ('u3', 'transport_error'), ('u4', 'transport_error'), ('u5', 'not_dispatched'), ('u6', 'breaker_open'), ('u7', 'breaker_open'), ('u8', 'breaker_open')]`
- The same line in the whole module's order.
- `BREAKER` in `packages/spine/understand/pipeline.py`:127–134 has `error_rate_to_open` 0.5 and `min_samples` 4. So `[ok, bad, bad, bad]` gives 3/4 ≥ 0.5, the breaker opens, and u6–u8 abstain `breaker_open`. That matches the chain in the maker's report field by field.

**Is the bare `close()` the whole cause? Within what I measured, yes.**
- On Linux, the accept thread stays blocked after `close()` (200 of 200 alive). The socket still accepts **one** connect (199–200 of 200 answered) and refuses the next (200 of 200).
- On macOS, the thread is gone and the first connect is refused (200 of 200).
- Linux on 3.14.7 answers too, so the cause is the **kernel, not the interpreter**.
- After the cure, the Linux degraded payload equals macOS's: `gated_at_u1: True`, `steps_degraded ['u1']`, `connections=0`, outcomes `[False]`.
- Shard 3 is green on Linux (below). So on my harness, no other platform difference reddens anything in the shard.

## The cure's shape

- **Linux.** `shutdown(SHUT_RDWR)` on the listener raises nothing, and the blocked `accept()` returns an error: the thread is gone 100 ms after `close()` in 200 of 200 trials. Both later connects are refused (200 of 200).
- **macOS.** It raises `OSError errno=57`, and the `except OSError: pass` catches it (`test_living_loop.py`:315–318). `close()` still runs in its own try, as before.
- **The accept thread's join.** There is none before or after. The thread is a daemon and now ends on both platforms, which I measured. A join would add nothing.
- **Accepted connections.** Each is closed in `_answer`'s `finally` (unchanged). A dead fake now accepts none (`connections=0`, 200 of 200). `shutdown` on the listener does not touch sockets it has already accepted.
- **Every other caller** is one of 8 `self.addCleanup(fake.close)` sites in `test_living_loop.py` (lines 1820, 1878, 1938, 2087, 2113, 2216, 2281, 2390), plus journey 4's `back` at 349–350. For them, the change only ends the accept thread at teardown. I infer from the same mechanism, but did not measure for live fakes, that before the cure each such teardown on Linux left the thread blocked and the listener open until process exit.
- **`FakeProvider` users.** Only `test_living_loop.py` and journey 4 use it (`git grep -n FakeProvider` with the wall exclusions). Journeys 1–3 import the module but not the class.
- **The docstring's promise** ("A later connect is REFUSED") now holds on both platforms I measured: Linux 3.12.14 and 3.14.7, and macOS 3.14.3.
- **The docstring's measurement is the maker's own and matches its report.** The report's table has Linux 200 of 200 answered and 200 of 200 refused with the shutdown, macOS 200 of 200 both ways, and the second probe's `{('answered','refused'): 99, ('refused','refused'): 1}`. It is a one-run count of a racy quantity. My re-runs of the maker's probe gave 199 of 200, and my own probe gave 200 of 200. See A1 for its CI clause.

## No assertion weakened

- `git diff 060969d2 755d8797` is **one hunk** (`grep -c '^@@'` gives `1`), entirely inside `FakeProvider.close`.
- Changed lines matching `assert`, `def test` or `self.fail`: `0`.
- No test function, assertion, threshold or expected value changed. `git diff --name-only origin/main 755d8797` names the three files above. There is no product byte and no SQL.
- Journey 4's blob equals `03422817`'s (`1def9c7c…`, above).
- `python3 <wt>/evals/check_landing.py --base origin/main --head HEAD` exited 0 (it resolves its repo from its own path):
  - `sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`
  - `check_landing: ✓ all five checks clean`
- `python3 <wt>/tools/archmap.py --check` exited 0: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.

## The suite on the cure

- **Shard 3 on Linux at the tip.** I ran the runner's own functions under my worker id, not its `main()`. `main()` names the container after the shard index (`spine-intake-test-pg-3`, `evals/statespec_shards.py` `run_shard`, line 351 `SPINE_TEST_WORKER=str(worker)`), and the brief gives me `-4568`.
  - `shard3_as_4568.py` imports the sealed runner (a read) and calls its `discover()`, `partition(mods, 6)` and `check_complete()` (clean). The HEAVY names are all present.
  - It then calls its own `run_shard(4568, shard[2])`: one process, the same `python -m unittest` over the same 22 modules in the same order, the same cwd.
  - `partition: 130 modules, shard 3 = 22 modules: [...]` lists exactly the brief's 22.
  - Result: `Ran 442 tests in 431.825s` / `OK` / `door-4568 shard3-as-4568: exit=0 modules=22 wall=433.0s`.
  - The runner's own `statespec-shards: GREEN …` summary line was **not** produced by me. See Could not verify.
- **`test_living_loop` alone at the tip.**
  - Linux: `Ran 20 tests in 36.604s` / `OK`
  - macOS 3.14.3: `Ran 20 tests in 49.498s` / `OK`
  - At `060969d2` on Linux, in the measuring wrapper: `Ran 20 tests in 38.208s` / `OK`
- **`test_a_DEAD_WIRE_is_recorded_by_the_DURABLE_breaker`, before and after, Linux:**

  | commit | `fake.connections` | outcomes | `gated_at_u1` | test |
  |---|---|---|---|---|
  | `060969d2` | 1 | `[True, False, False, False]` | False | PASS |
  | `755d8797` | 0 | `[False]` | True | PASS |

  macOS gives the "after" row at both commits. **Its assertion is honest about what its docstring claims**, which is that the durable breaker recorded the refusal: an in-memory breaker leaves the row empty, and `assertTrue(outcomes)` catches that. It cannot tell a dead wire from a wire that answered U1, and on Linux before the cure it passed against exactly that (see A2).

## The concerns and deviations judged

1. **The maker's inference is now measured on my Linux harness.** The dead-wire witness passed at `060969d2` with the first connect answered. On CI itself it is still inferred (Could not verify).
2. **A standing Linux harness** is the hand's records and instrument question. The rebuilt harness reproduced CI's exact diff in about 21 s. It also has a lock gap (A3).
3. **No product finding. I agree.** The breaker opened exactly per `BREAKER`.

**Deviations:**
- **`f9831ee0` instead of `03422817`.** `git diff --quiet f9831ee0 060969d2` exits 0, and both trees are `208b5ab7666b1a99c7f80196aad380b8d98858d5`. `f9831ee0`'s parent is `96a6c051`. The two sources' map hunks differ only in the base's file count (131→132 against 135→136) and list the same added file. The deviation is sound.
- **`spine-intake-test-pg-3`.** The runner forces this name. Today no `-3` exists (`docker ps -a`, at 17:58Z and at the end). See A3.
- **The two read-only `cd`s.** Disclosed by the maker; I cannot see its transcript (A4).
- **The trailer** reads `Co-Authored-By: Claude Opus 5.5 (1M context) …` on both commits, contiguous with `Landing-Basis` and `Claude-Session`, and `check_landing` passes it (A5).

## The walls

- I opened nothing under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env` or the vault. Every `git grep` carried the exclusions.
- No person-data was printed. The only data I read is the fixture's fictional text.
- My only container name was `spine-intake-test-pg-4568` (`SPINE_TEST_WORKER=4568`), plus `--rm` harness containers `spine-linux-4568-*` and `spine-probe*-4568`.
- **At the end:**
  - `docker rm -f -v spine-intake-test-pg-4568`
  - Images `spine-linux-4568:py312` and `python:3.14-slim` deleted. I pulled the latter at 18:04Z for the interpreter control; its `LastTagTime` was `2026-09-25T18:04:43Z`, and no container used it.
  - `docker ps -a` lists 0 names matching `4568` or `pg-3$`, and `docker images` lists 0 matching.
  - Both worktrees removed, with empty `git status --porcelain` before removal.
- I pushed nothing and committed nothing.

## BLOCKING

**None.**

## Advisory

- **A1. The docstring's clause about CI is an inference until a CI shard runs on the cure.** "It is what reddened journey 4's outage leg on CI" rests on three things: CI's payload being identical to the Linux reproduction (`shard3-246.log`:265), and the mechanism on two Linux interpreters.
  - The harness is linuxkit aarch64. CI is ubuntu-24.04 x64.
  - No CI run exists on the branch. `gh run list --branch claude/shard3-isolation-4561` gives `[]`, and the workflow triggers only on pull requests and pushes to main.
  - The landing's body should carry it that way until the PR's shard 3 is green.
  - "200 of 200" is one run of a racy count. Re-runs give 199–200.
- **A2. The dead-wire witness cannot tell dead from answered-once, and a follow-up is optional.** It passed at `060969d2` on Linux with `fake.connections=1` and `gated_at_u1: False`, so it cannot tell a dead wire from one that answered U1.
  - Journey 4's outage leg (`cause == ['transport_error']` ×4, outcomes `[False]*4`) now refuses that fixture regression end to end on Linux: red at `060969d2`, measured.
  - Adding `fake.connections == 0` to the living-loop test would therefore witness a fixture defect that an end-to-end test already refuses. The doctrine's signal (§1) is defined over product sabotage, so it would add no signal.
  - This is the hand's call. It is not owed by this unit.
- **A3. The harness form escapes the runner's lock.** Inside the container, `/tmp/spine-shard-gate.lock` is container-private. A CI-form run from the harness under `-3`/port 5504 is therefore outside the runner's one-run-at-a-time `flock` for host-side runs. The maker mitigated this with a `docker ps -a` check before each run.
  - Several workers' test containers were up while I ran: `-4564`, `-4565`, `-4567`, `-9404`.
  - If a standing harness is built (concern 2), it should either share the host lock or run a slice through the runner's own `run_shard` under the worker's own id, as I did.
- **A4. One of the maker's two disclosed `cd`s went into the worktree** (`cd <worktree> && python3 -c …`), against its brief's "never `cd` into the worktree".
  - It was read-only, and the maker says no record depended on it.
  - I cannot verify this from outside its transcript.
- **A5. The trailer text differs from the brief's.** It reads `Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>`, not the brief's text. `check_landing` accepts it, and the cherry-picked commit carries the same line. No action is needed.

## Could not verify

- **CI's own kernel and CI's verdict on the cure.** I did not observe them. My Linux was Docker Desktop's linuxkit 7.0.12 aarch64 with Python 3.12.14 (plus 3.14.7). CI is ubuntu-24.04 x64, Python 3.12.14, and no CI run exists on this branch. That the dead-wire witness passed **on CI** against an answered U1 is still inferred. I measured it on my Linux harness only.
- **The runner's own `statespec-shards: … SHARD 3/6 ONLY …` summary line for the tip.** I did not produce it. I ran the runner's `run_shard` under worker 4568 to keep off `spine-intake-test-pg-3` while other workers were active. The maker's report carries that line from its own run.
- **Parts of the maker's account I did not re-derive:**
  - its macOS Python 3.12.14 runs
  - its `cd`s and its container sweep at the time
  - its claim that journey 4 never ran green on CI
  - the leak behaviour for **live** fakes before the cure, which I inferred from the mechanism and did not measure

## Cost

- **Tokens:** the harness's remaining-token counter read 14,987,691 after I read the brief and 14,843,657 at the last check, so about 144k. That is the harness counter, not a billed figure.
- **Tool uses:** about 68.
- **Wall time:** 17:55:54Z to 18:23:05Z, about 27 minutes.
- **Test time on Linux:**
  - journey 4 twice
  - the dead-wire test three times
  - `test_living_loop` once
  - shard 3 once (433 s)
  - probes: 4 runs of mine, 6 of the maker's
- **Test time on macOS:**
  - journey 4 once
  - `test_living_loop` once
  - the dead-wire test twice
  - 4 probe runs
- No agents were spawned.

SAFE
