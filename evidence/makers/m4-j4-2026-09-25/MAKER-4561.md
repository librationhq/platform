*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# MAKER 4561: shard 3's red after journey 4 joined it

*Worker 4561 (Opus 5.5, xhigh). Brief: `briefs/shard3-isolation-MAKER-4561.md`. Written 2026-09-25, about 17:5x UTC (the last `date -u` I ran read `Fri Sep 25 17:50:40 UTC 2026`). I spawned no agents. I pushed my own branch only, opened no pull request and landed nothing.*

## Verdict in one paragraph

**No module leaks into another.** The red is **not caused by test order**. It comes from **Linux versus macOS**, and it lives in a **test fixture**, not in the product. The fixture is `test_living_loop.FakeProvider.close()`, which journey 4 borrows as its "dead" provider. On Linux, the fixture's accept thread is already blocked in `accept()` when `close()` runs, and a bare `close()` does not wake it. The socket keeps listening, and the **first connect is answered** with a confident U1. After that the port goes quiet. The result is that card 1's U1 succeeds, round 2's three steps are refused (`transport_error` ×3), and the durable breaker holds `[ok, bad, bad, bad]`. With `min_samples` 4 and 3/4 ≥ `error_rate_to_open` 0.5, the breaker opens. Round 3 then abstains `breaker_open`. That produces exactly the payload CI printed: `cause ['breaker_open','transport_error']`, `gated_at_u1: False`, `steps_degraded ['u2','u3','u4','u6','u7','u8']`. macOS wakes the accept on close, so every Mac run was green. **The cure is one `shutdown(SHUT_RDWR)` before the close, in the shared fixture.** Journey 4 alone and shard 3 in CI's form were both red on a Linux Python 3.12 harness before the cure and green after it.

**The brief's reading of the diff is reversed, so here is the correction.** In unittest's `assertEqual` diff, `-` is the **first** argument, which is the actual value, and `+` is the second, the expected value. The test asserted `(degraded["cause"], degraded["needs_operator"]) == (["transport_error"], True)`. So the actual value was `(['breaker_open','transport_error'], True)`, and the payload printed as the message confirms `'cause': ['breaker_open', 'transport_error']`. The breaker opened **too early**, on the first outage card. It did not fail to open.

## The tip

- Built on `origin/main` = `96a6c05129f70a03cc4f224ec58ea096cd113305`.
- Branch `claude/shard3-isolation-4561`, worktree `~/Work/.libration-platform-worktrees/shard3-isolation-4561`:
  - `060969d2`: the journey-4 module commit, cherry-picked.
  - `755d8797`: the cure.
- **Deviation from the brief's step 1, disclosed.** Cherry-picking `03422817` onto main **conflicts** on `ARCHITECTURE_MAP.md`, so I aborted it. I cherry-picked `f9831ee0` instead: #247's rebased copy, whose body reads `(cherry picked from commit 0342281703344fbfb28d2c7e63fd1fd76ceea805)`.
  - `git diff --quiet f9831ee0 060969d2` → `060969d2 tree == f9831ee0 tree`.
  - `git diff --stat 5be8218d HEAD -- packages evals tools`, run before the cure, printed nothing.
  - The journey-4 module's sha256 on my HEAD is `51e788f53c9acc0b`, the same as at `5be8218d`. **Its docstring is untouched.**

## The reproduction

**What CI printed, copied from the logs:**
- #246 (merge `cf29f68`), shard 3: `Ran 442 tests in 478.188s` / `FAILED (failures=1)` / `statespec-shards: RED ❌ · SHARD 3/6 ONLY · 22 of 130 modules · 442 tests · 6 shards · wall 479.6s`.
- #247 (run 36165553696, job 108172314898, merge `3dcca87`): the same payload line, `Ran 442 tests in 469.122s`, `FAILED (failures=1)`, `RED ❌ · SHARD 3/6 ONLY · 22 of 130 modules · 442 tests`.

The runner prints only the last 25 lines, so the test's name was not in either CI log. It comes from my reproduction below.

**On macOS, CI's form (Python 3.12.14 venv with CI's pinned deps), at `060969d2` before the cure:** `SPINE_SHARDS=6 SPINE_SHARD_INDEX=3 venv312/bin/python evals/statespec_shards.py` →
`statespec-shards: GREEN ✅ · SHARD 3/6 ONLY · 22 of 130 modules · 442 tests · 6 shards · wall 397.4s`. It is green on a Mac. This machine's `python3` is 3.14.3. CI runs 3.12, which is why I built the 3.12 venv.

**On Linux, CI's form (my harness: `python:3.12-slim` = CPython 3.12.14, CI's pip line copied, docker CLI on the host socket, openssl, git), at `060969d2` before the cure:**
- Journey 4 **alone** (`python -m unittest packages.spine.tests.test_journey_4_maintainer_recovers`, `SPINE_TEST_WORKER=4561`):
  ```
  FAIL: test_a_MAINTAINER_brings_a_FAILED_campus_back_and_a_STRANGER_verifies_the_night (packages.spine.tests.test_journey_4_maintainer_recovers.MaintainerRecovers.test_a_MAINTAINER_brings_a_FAILED_campus_back_and_a_STRANGER_verifies_the_night)
    File "/h/wt/packages/spine/tests/test_journey_4_maintainer_recovers.py", line 328, in test_a_MAINTAINER_brings_a_FAILED_campus_back_and_a_STRANGER_verifies_the_night
  AssertionError: Tuples differ: (['breaker_open', 'transport_error'], True) != (['transport_error'], True)
  + (['transport_error'], True) : {'cause': ['breaker_open', 'transport_error'], 'gated_at_u1': False, 'needs_operator': True, 'steps_degraded': ['u2', 'u3', 'u4', 'u6', 'u7', 'u8']}
  Ran 1 test in 15.738s
  FAILED (failures=1)
  ```
- Shard 3 in CI's form (`SPINE_SHARDS=6 SPINE_SHARD_INDEX=3 python evals/statespec_shards.py`, container `spine-intake-test-pg-3`, the one the runner names): the same FAIL at line 328 with the same `+` payload, then
  `Ran 442 tests in 325.635s` / `FAILED (failures=1)` / `statespec-shards: RED ❌ · SHARD 3/6 ONLY · 22 of 130 modules · 442 tests · 6 shards · wall 326.2s`.

The failing test's full name is `packages.spine.tests.test_journey_4_maintainer_recovers.MaintainerRecovers.test_a_MAINTAINER_brings_a_FAILED_campus_back_and_a_STRANGER_verifies_the_night`.

## The bisection: what leaks

**Nothing leaks, so there was nothing to bisect.** The brief's step 2 rested on "the failing module alone is green". That holds **only on macOS**. On Linux the module is red alone, with CI's exact diff, so no earlier module is needed. Shard 3's only failure on Linux is this module. I did not run the bisection by halves, and I say so here rather than stretch it.

**The mechanism, measured with a stdlib probe.** The probe lifts `FakeProvider`, `_confident`, `_chunk`, `_frame` and `_ECHO` verbatim by AST from the file under test, calls `FakeProvider()` then `.close()` exactly as the witnesses do, then connects and sends an HTTP request:

| platform · interpreter | `close()` as it was on `060969d2` | with `shutdown(SHUT_RDWR)` first |
|---|---|---|
| Linux · 3.12.14 (container) | `answered=200` of 200 | `refused=200` of 200 |
| macOS · 3.14.3 | `refused=200` of 200 | `refused=200` of 200 |
| macOS · 3.12.14 | `refused=200` of 200 | `refused=200` of 200 |

A second probe measured two connects per fake, 50 ms apart, on the uncured file:
- Linux: `{('answered', 'refused'): 99, ('refused', 'refused'): 1}`. The first connect is answered and the port then goes quiet; 1 in 100 raced to a clean refusal.
- macOS: `{('refused', 'refused'): 100}`.

`shutdown()` on a listening socket: macOS raises `OSError errno=57` (ENOTCONN), which the cure catches; Linux raises nothing.

**The chain in the product, read from the code and matching the payload field by field:**
- `pipeline._run_pass` gates on U1 only when U1 abstains (`_gated`). An answered U1 gives `gated_at_u1: False`, and the pass runs on.
- Round 2's `u2`, `u3` and `u4` each `admit()` while the breaker is closed (one sample, under the floor). Each connects, is refused, and `record(False)`s.
- `DbProviderHealth.record` sees 4 samples with 3 bad. `BREAKER` has `min_samples` 4 and `error_rate_to_open` 0.5, so it sets `opened_at`.
- Round 3's `u6`, `u7` and `u8` fail `admit()` → `Abstained(cause="breaker_open")`.
- U5 is structurally skipped, so it is not in `steps_degraded`.

**The breaker behaved exactly as ruled. There is no product finding.**

**Why it looked like order dependence.** The module has **never run green on CI**:
- `gh run list --branch claude/m4-j4-maintainer-recovers-4547` returned `[]`.
- Among the last 30 `ai-code-gates.yml` runs, the only two on a j4 branch are 36164277629 (#246, `9dbf34ed`) and 36165553696 (#247, `5be8218d`). Both were `failure`, both on shard 3.

So "sat in shard 6 before" can only be a partition computed locally. It was never a green CI run. That goes no further than the runs I queried.

## The cure (the diff explained)

The one product-free change is `packages/spine/tests/test_living_loop.py`, `FakeProvider.close()`, +21/−1:
- `self.sock.shutdown(socket.SHUT_RDWR)` before `self.sock.close()`. It sits in its own `try/except OSError`, because macOS raises ENOTCONN on a listener.
- A docstring paragraph carrying the measurement above.
- A `ponytail:` comment naming the ceiling (measured on Linux and macOS only) and the upgrade path: a port that never listened, meaning bound, read, closed, with no accept thread.

**Why here and not in journey 4:**
- Both dead-wire callers route through this one method: journey 4 at line 312 (`dead.close()`) and the living loop's `test_a_DEAD_WIRE…` at line 2151.
- The method's own docstring promised "A later connect is REFUSED", which was false on Linux.
- Journey 4's module is untouched, as the brief required for its docstring.

**What did not change:** no product byte, no `evals/statespec_shards.py` (sealed), no partition, no SQL. `test_tenancy_guard` was therefore not required.

**No new isolated test.** Under the doctrine (§1 S2), a fixture unit test "close() refuses the next connect" would be REDUNDANT with journey 4, which is the end-to-end witness that bites this on Linux: red before, green after, above and below. On macOS it could never be red.

## The proof (verbatim result lines, all on `755d8797`)

| run | where | result |
|---|---|---|
| shard 3, CI's form | Linux · py3.12.14 harness | `• shard 3/6: 22 modules   442 tests    468.6s  ✓` / `statespec-shards: GREEN ✅ · SHARD 3/6 ONLY · 22 of 130 modules · 442 tests · 6 shards · wall 468.6s` |
| shard 3, CI's form | macOS · py3.12.14 venv | `• shard 3/6: 22 modules   442 tests    414.2s  ✓` / `statespec-shards: GREEN ✅ · SHARD 3/6 ONLY · 22 of 130 modules · 442 tests · 6 shards · wall 414.2s` |
| journey 4 alone (the failing module) | Linux · py3.12.14 | `Ran 1 test in 24.705s` / `OK` |
| journey 4 alone | macOS · py3.14.3 | `Ran 1 test in 35.268s` / `OK` |
| test_living_loop alone (the module I touched) | Linux · py3.12.14 | `Ran 20 tests in 51.670s` / `OK` |
| test_living_loop alone | macOS · py3.14.3 | `Ran 20 tests in 44.346s` / `OK` |
| probe on the committed file | Linux · 3.12.14 / macOS · 3.14.3 | `linux py3.12.14 as-is trials=200 refused=200` / `darwin py3.14.3 as-is trials=200 refused=200` |
| `python3 tools/archmap.py --check` | macOS | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0) |
| `python3 evals/check_landing.py --base origin/main --head HEAD` | macOS | `check_landing: ✓ all five checks clean` (exit 0; the push was gated on its exit status, with `\|\| exit 1` and no pipe) |

"Failing module green after the journey-4 module" does not apply, because the failing module *is* journey 4. The journey-4 module's 34 sabotages were not re-run, as the brief directed.

## Files changed on the branch against `origin/main` (numstat · lines at HEAD · sha256 first 16)

- `packages/spine/tests/test_living_loop.py`: +21 −1 · 2862 lines · `cc01ad9dc1d4d219` (**my change**)
- `packages/spine/tests/test_journey_4_maintainer_recovers.py`: +559 −0 · 559 lines · `51e788f53c9acc0b` (cherry-picked, byte-equal to #247's)
- `ARCHITECTURE_MAP.md`: +2 −1 · 1421 lines · `e7320bd80d95e582` (cherry-picked with the module)

**Scratch instruments** (in `…/546409d0-…/scratchpad/4561/`, not in the repository):

| file | lines | sha256 (first 16) |
|---|---|---|
| `probe_dead_wire.py` | 62 | `b3ce0f5f9b4b6639` |
| `probe_second_connect.py` | 37 | `a2bd9f0d53c2819d` |
| `run_mods.py` | 11 | `f9df3ab4820fcd87` |
| `linux-harness/harness.dockerfile` | 11 | `b4c50fe9348d81ef` |
| `linux-harness/in_container.sh` | 9 | `3f738a7089cc15b4` |
| `linux-harness/run_linux.sh` | 14 | `38f9d80fb60e1b27` |

The full run captures are beside them: `shard3-py312-run1.out`, `linux-j4-alone-before.out`, `linux-shard3-before.out`, `linux-j4-alone-after.out`, `linux-shard3-after.out`, `linux-living-loop-alone-after.out`, `mac-j4-alone-after.out`, `mac-living-loop-alone-after.out`, `shard3-py312-mac-after.out`, `check_landing.out`, `check_landing2.out`, and `shard3-247.log`.

## What the brief asked that I did not do, and deviations

- **Bisection by halves (step 2): not run.** Its premise, green alone, is false on CI's platform (see above).
- **Cherry-pick source:** `f9831ee0`, not `03422817`, because `03422817` conflicts on `ARCHITECTURE_MAP.md`. The trees are proven equal above.
- **Containers beyond `-4561`:**
  - The CI-form runs used `spine-intake-test-pg-3`, the name the brief's command implies. I checked `docker ps -a` for a `-3` before each run; there was none.
  - The Linux harness ran as `spine-linux-4561-*` (`--rm`) from an image `spine-linux-4561:py312`. The probes ran as `spine-probe-4561` (`--rm`).
  - At the end: `-3` was swept by the runner, `docker rm -f -v spine-intake-test-pg-4561`, and the image was deleted. `docker ps -a` then listed no `-3` or `4561` container.
  - The image can be rebuilt with `docker build -t spine-linux-4561:py312 -f linux-harness/harness.dockerfile linux-harness`.
  - The harness mounts the host docker socket and uses host networking. The worktree was mounted **read-only**. `/Users` targets cannot be bind-mounted on this Docker Desktop, so `in_container.sh` symlinks the main `.git` to the path the worktree's `.git` file names.
- **Not CI's machine.** The harness is Docker Desktop's Linux VM kernel, and its OpenSSL is 3.5.7; CI's is Ubuntu's and was not observed by me. It is a Linux reproduction, not CI itself.
- **Two `cd`s, both disclosed.** Both were in read-only commands: one printed the shard-3 partition (`cd <worktree> && python3 -c …`), the other digested my scratch files (`cd <scratch>/4561 && …`). No record or commit command depended on the directory.
- **Attribution trailer:** `Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>`, the harness's line and the one the cherry-picked commit carries, instead of the brief's text without "(1M context)". `check_landing` accepts both.
- **Scratchpad:** the harness moved the session scratchpad mid-task to `…/383a960a-…/scratchpad`. I kept every file, and this report, under the brief's `…/546409d0-…/scratchpad/` so the paths in the brief stay true.

## Open concerns

1. **The living loop's dead-wire witness was almost certainly passing on CI against a live wire.** `test_a_DEAD_WIRE_is_recorded_by_the_DURABLE_breaker` asserts only that the *last* outcome is `False`. The probe says its first connect was answered on Linux, and U1 answered then round 2 refused still ends in `False`. **This is inferred from the probe and not measured on that test.** After this cure its wire is dead on Linux too. Strengthening its assertion (for example, `gated_at_u1` or `back.connections`) is a separate unit, if wanted.
2. **§3.13 has a new species:** a local green is not a CI green for **kernel** reasons as well as interpreter ones. A standing Linux harness would let makers and doors see this before CI does. I built one only in scratch; putting it in the repository was not asked.
3. **No product finding.** The durable breaker opened exactly per `BREAKER`. The only defect was the fixture's claim that its wire was dead.

## Revert

`git revert 755d87978741cffc0940147414475a121059e697` (restores `FakeProvider.close()`). Nothing has landed. Dropping the branch also undoes it.

## Cost

- One maker session. No agents spawned.
- Wall clock about 17:16 to 17:51 UTC: the first `date -u` read `Fri Sep 25 17:16:39 UTC 2026` and the last read `Fri Sep 25 17:50:40 UTC 2026`.
- Tokens: the harness's remaining-token counter fell from 15,000,000 to about 14,746,900, roughly 253k. That is the harness counter, not a billed measurement.
- Test time: 4 shard-3 runs in CI's form, one before and one after the cure on each platform (2 on macOS + 2 on Linux = 4). There were 5 single-module runs: journey 4 on Linux before; journey 4 on Linux and macOS after; test_living_loop on Linux and macOS after. One more Linux attempt died at import on a bad mount (`ModuleNotFoundError: No module named 'packages'`) before I fixed the harness. Plus the probes.

## The branch pushed

`claude/shard3-isolation-4561` at `755d87978741cffc0940147414475a121059e697` (confirmed by `git ls-remote origin refs/heads/claude/shard3-isolation-4561`).
