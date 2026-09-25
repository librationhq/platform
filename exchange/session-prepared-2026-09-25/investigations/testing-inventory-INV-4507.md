# THE TESTING INVENTORY — ruling 99's program, step 2 (INV-4507)

*Investigator 4507 (report-only). I made nothing and changed nothing in any repository; I ran tests in a scratch worktree and wrote only under `…/scratchpad/4507/` and this file. Every number below carries its definition and the command that produced it; what I could not establish is said so, in the section and again under "Could not measure".*

## 0. The tree inventoried

- **Tree:** `origin/main` = **`cc207fd5e66645188f922f54b4ccd6929262b01d`** ("evidence: door 4479's report on U2h (a2acd700) — from its own text:", committed 2026-09-24 17:39:57 +0530), read by `git -C "/Users/deepankerseth/Work/Libration AI Platform" fetch origin` then `git rev-parse origin/main` at 2026-09-24 13:27:15 UTC. `main` has since moved (run 36005818363 on `d54b97b9` was in progress at 13:27 UTC); nothing here describes `d54b97b9`.
- **Worktree:** `/Users/deepankerseth/Work/.libration-platform-worktrees/inv-4507`, detached at that sha. **Disclosed incident:** between 13:57:08 and 13:57:25 UTC (the start of `test_proof_verify`'s run and the failed start of the next module) the worktree directory was removed by something other than me — `git worktree list` no longer named it, and the entries under `.libration-platform-worktrees/` had fallen from 54 (listed at 13:27) to 28 (listed at 13:58), so it went in a wider sweep that I did not observe; my serial run failed with `FileNotFoundError` on its `cwd` at the module after `test_proof_verify`. I re-created it at the same sha (`git worktree add … cc207fd5…`) and resumed from `test_provider`; no result was mixed across the two checkouts except that the timing column for 80 modules comes from the first checkout and for 42 from the second (identical bytes; both at `cc207fd5`).
- **The doctrine read:** `exchange/TESTING_DOCTRINE.md` is **not** on `origin/claude/checkpoint-continuation-20260923` (tip `8bd6039e`, "record: ruling 99 …"; `git show …:exchange/TESTING_DOCTRINE.md` → *path does not exist*). I read the only copy that exists: the **untracked** file in the orchestrator's worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/TESTING_DOCTRINE.md` (`git status` → `??`; 68 lines; sha256 `ee9f9ec7765b1592b5572fafc522b610273e41afe665f85976a5e17f24e69238`; mtime 2026-09-24 18:56:04 +0530). Its §1–§7 are what this report answers to; if the committed file differs, re-read §2 and §5 against it. Ruling 99 itself was read from `exchange/RULINGS_2026-09-24.md` at `8bd6039e`.
- **Local machine:** Python **3.14.3** (`/opt/homebrew/bin/python3`; CI uses 3.12 — `.github/workflows/ai-code-gates.yml:51-53`), docker 29.8.0, 10 CPUs, Node v26.0.0; psycopg/fastapi/uvicorn/httpx installed, `procrastinate` absent (no test imports it: `git grep -n procrastinate -- packages/spine/tests` → nothing). `coverage` is **not installed** and nothing was installed (the network wall), so coverage was measured with a stdlib `sys.monitoring` tracer (§2). Other workers' containers were running on the same machine during my runs (e.g. `spine-intake-test-pg-4506`), so the local timings carry that contention.
- **Walls kept:** no walled path opened; every search in this report excludes `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/` (the `git grep` commands carry `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` or search only `packages/`, `web/`, `evals/`, `verifier/`). Two test modules execute **copies** of `scripts/land.sh` and `crucible/boot.sh` inside `mkdtemp` repositories with no network (`test_landing_control.py:29-33, 179-217, 525-536` (a `file://` bare remote, a recording `gh` at `:538-546`); `test_crucible_boot.py:3-12, 30-35, 135`); I ran them as the oracle does, one module per process — they never touch this repository, its remote, or `main`. Say so if the never-line is meant to cover even those copies; then their two timing rows are the only numbers to discard.

## 1. Every test module

**Definitions and commands.**
- *Modules:* the runner's own discovery — `discover()` in `evals/statespec_shards.py:204-265` (glob `test*.py` under `packages/spine/tests/`, `:140`) → **122 modules**. There is no `--list` flag; the partition was reproduced by importing the runner and calling its own functions: `python3 -c "import sys; sys.path.insert(0,'evals'); import statespec_shards as s; m=s.discover(); sh=s.partition(m, 6); assert not s.check_complete(m, sh)"` (CI sets `SPINE_SHARDS: 6`, `.github/workflows/ai-code-gates.yml:105-107`; the partition is heavy-first round-robin, `evals/statespec_shards.py:268-282`). Shard sizes 21/21/20/20/20/20.
- *Tests (loader):* `unittest.defaultTestLoader.loadTestsFromName("packages.spine.tests.<m>").countTestCases()` for each module, from the worktree root → **2,464 tests**. Cross-check: an AST index of every `test*` method in a `TestCase` subclass gives the same 2,464.
- *Ran / local result:* `SPINE_TEST_WORKER=4507 PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v --durations 0 packages.spine.tests.<m>`, **one module per process, serially**, `docker rm -f -v spine-intake-test-pg-4507` before and after each (`scratchpad/4507/run_modules.py`). Every module ran; every result is `OK`; every "Ran N" equals the loader's count; no skips were reported.
- *Wall s:* `time.time()` around that one subprocess (includes interpreter start, imports, every `start_db()` container build and 124 migrations, the tests, teardown). Measured once per module on this machine (10 CPUs, Python 3.14.3), with other workers' containers running.
- *PostgreSQL:* **measured** — the number of `create` events for `spine-intake-test-pg-4507` in a `docker events --filter type=container --filter event=create` stream falling inside the module's run window (trace pass; `scratchpad/4507/pg.py`). "yes" = at least one container built. The static `start_db()` call-site count (AST) is beside it.
- *Network:* no in-process test can leave the machine — `packages/spine/tests/__init__.py:64-100` replaces `socket.socket.connect`/`connect_ex` for the whole package with a refusal of every non-loopback address (armed before any test module imports). Subprocess tools (static AST scan of `subprocess.*` first arguments) are local: `git` (throwaway repos, `file://` remotes), `openssl` (local CA ceremonies), `bash`, `python`. So the network column is **no** for every module; loopback use (PostgreSQL on 127.0.0.1, the TestClient, local fake providers/IdPs) is not network.
- *CI shard:* the slot in the reproduced partition; five modules also run again, inside every one of the six shard jobs, as wired gate-check rows (`evals/run_evals.py:120-146`).

### 1a. The Python suite — one row per module (the record)

| module | tests (loader) | ran (local) | local result | CI shard | PostgreSQL | pg containers built (measured) | start_db() sites (static) | subprocess tools (static) | wall s (local, 1 module/process) |
|---|---:|---:|---|---:|---|---:|---:|---|---:|
| test_access_matrix | 6 | 6 | OK | 6 | yes | 1 | 1 | — | 15.81 |
| test_adapter_sources | 17 | 17 | OK | 1 | no | 0 | 0 | — | 0.1 |
| test_api | 23 | 23 | OK | 2 | yes | 2 | 2 | — | 33.79 |
| test_appeal_permanence | 9 | 9 | OK | 3 | yes | 1 | 1 | — | 15.4 |
| test_assignment | 28 | 28 | OK | 4 | yes | 1 | 1 | — | 15.79 |
| test_assignment_words | 5 | 5 | OK | 5 | yes | 1 | 1 | — | 15.26 |
| test_campus_window | 6 | 6 | OK | 6 | yes | 1 | 1 | — | 15.6 |
| test_cascade | 14 | 14 | OK | 1 | no | 0 | 0 | — | 0.08 |
| test_cascade_cancel | 22 | 22 | OK | 2 | yes | 1 | 1 | — | 16.38 |
| test_cascade_wire | 12 | 12 | OK | 3 | yes | 1 | 1 | — | 15.94 |
| test_channel_suppressions | 13 | 13 | OK | 4 | yes | 3 | 3 | — | 46.99 |
| test_check_landing | 85 | 85 | OK | 5 | no | 0 | 0 | git, python | 36.9 |
| test_check_record | 2 | 2 | OK | 6 | no | 0 | 0 | — | 0.28 |
