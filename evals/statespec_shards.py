#!/usr/bin/env python3
"""statespec_shards.py — the state-spec suite, run as N sharded processes.

**THE ONE-TEST-PROCESS LAW IS KEPT HERE, NOT BENT.** Its intent is DATABASE
ISOLATION PER PROCESS: no test may ever see another test's rows, so each
module builds a PRISTINE database in `setUpClass` and owns it alone. Giving
each worker process its OWN container and its OWN port preserves that
invariant exactly — after this change there is still precisely ONE process
per database. What changed is how many (process, database) pairs are alive at
once, which is a throughput fact the law never spoke to. If a future change
ever puts two processes on one database, THAT breaks the law; this does not.

WHY IT EXISTS (the founder's ruled lever 2, 2026-08-11): the suite's ~19
minutes is not its assertions. 56 of its modules stand up a PRISTINE
container and apply 88 migrations before their first assert — 64 `start_db()`
call sites in all, because several modules build one per TestCase — at
roughly 20 seconds each, one after another after another. That is the
overwhelming majority of the wall clock, it was embarrassingly parallel, and
it was serialized by exactly two constants in
`packages/spine/tests/db_util.py`.

WORKERS ARE NUMBERED FROM 1. Worker 0 is the legacy identity
(`spine-intake-test-pg` on 5501) and is deliberately left free, so a hand-run
`python3 -m unittest discover -s packages/spine/tests -t .` on the same
machine cannot collide with a shard run — and so the un-sharded path stays
byte-for-byte what it always was.

Knobs:
  SPINE_SHARDS      worker count (default: min(6, cpus - 2), at least 1)
  SPINE_TESTS_ROOT  import root to run from (default: this repo)
"""
from __future__ import annotations

import ast
import os
import pathlib
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

REPO = pathlib.Path(__file__).resolve().parents[1]
ROOT = pathlib.Path(os.environ.get("SPINE_TESTS_ROOT", REPO))
TESTS = ROOT / "packages" / "spine" / "tests"
PKG = "packages.spine.tests"

#: **`test*.py`, NOT `test_*.py`.** That is `unittest discover`'s OWN default
#: pattern, and the one-character gap `test_suite_integrity.py` was written
#: about: a `testfoo.py` is RUN by discovery and MISSED by the narrower
#: spelling. This runner REPLACES discovery, so anything narrower here would
#: silently drop a module out of the gate — the exact failure that file exists
#: to make impossible.
GLOB = "test*.py"

#: Seeded first, largest first, so the known-heavy modules land on DIFFERENT
#: workers instead of stacking behind one another.
#:
#: **MEASURED — and it corrects the assumption this list was built on.** At
#: six workers the wall is NOT set by the slowest single module. It is set by
#: a worker's share of the 64 container builds — about 11 modules at ~20s of
#: setup apiece — so the floor is roughly (64 × 20s) / N, not the length of
#: `test_pipeline`. Spreading the heavy modules still earns its keep (it is
#: what stops one shard carrying two of them), but the way to go materially
#: faster from here is more workers or fewer rebuilds, never a cleverer order.
#: File size is also only a proxy for cost; the honest weight would be each
#: module's `start_db()` count, which is left for the founder to rule on
#: rather than swapped in silently.
HEAVY = ("test_pipeline", "test_workorder", "test_console", "test_damper",
         "test_confession")

_RAN = re.compile(r"^Ran (\d+) tests? in ", re.M)


def discover() -> list[str]:
    """Every module the suite would run, by module name.

    AST-parsed before a single container is built: a module that no longer
    parses is otherwise an import error fifteen seconds into a worker, and a
    syntax error should cost nothing.
    """
    modules = []
    for path in sorted(TESTS.glob(GLOB)):
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        modules.append(path.stem)
    return modules


def partition(modules: list[str], n: int) -> list[list[str]]:
    """Deterministic split: heavy modules first (largest first, name as the
    tie-break), then the rest alphabetically, dealt round-robin.

    Deterministic on purpose — the same tree must produce the same shards on
    every run and on every machine, or a flake becomes unreproducible and a
    green run stops meaning the same thing twice.
    """
    heavy = sorted((m for m in HEAVY if m in modules),
                   key=lambda m: (-(TESTS / f"{m}.py").stat().st_size, m))
    rest = sorted(set(modules) - set(heavy))
    shards: list[list[str]] = [[] for _ in range(n)]
    for i, module in enumerate(heavy + rest):
        shards[i % n].append(module)
    return shards


def check_complete(modules: list[str], shards: list[list[str]]) -> list[str]:
    """EVERY discovered module in EXACTLY ONE shard, or the runner refuses.

    A sharded gate that quietly drops a module reports precisely what a gate
    that ran everything reports: silence. Refusing to start is the only
    honest answer, because a partial run that prints GREEN is worse than no
    run at all.
    """
    assigned = [m for shard in shards for m in shard]
    problems = []
    if missing := sorted(set(modules) - set(assigned)):
        problems.append(f"discovered but assigned to NO shard: {missing}")
    if dupes := sorted({m for m in assigned if assigned.count(m) > 1}):
        problems.append(f"assigned to MORE THAN ONE shard: {dupes}")
    if extra := sorted(set(assigned) - set(modules)):
        problems.append(f"assigned but NOT discovered: {extra}")
    return problems


def run_shard(worker: int, modules: list[str]):
    """One worker: its own process, its own container, its own port."""
    env = dict(os.environ, SPINE_TEST_WORKER=str(worker))
    started = time.monotonic()
    proc = subprocess.run(
        [sys.executable, "-m", "unittest", *(f"{PKG}.{m}" for m in modules)],
        cwd=ROOT, env=env, capture_output=True, text=True)
    return worker, modules, proc, time.monotonic() - started


def main() -> int:
    modules = discover()
    requested = os.environ.get("SPINE_SHARDS")
    n = int(requested) if requested else min(6, (os.cpu_count() or 3) - 2)
    n = max(1, min(n, len(modules)))

    shards = partition(modules, n)
    if problems := check_complete(modules, shards):
        print("statespec-shards: ✗ REFUSING TO RUN — the partition is not "
              "the suite:")
        for problem in problems:
            print(f"    {problem}")
        return 2

    print(f"statespec-shards: {len(modules)} modules across {n} workers "
          f"(containers spine-intake-test-pg-1..{n}, ports 5502..{5501 + n})")
    wall = time.monotonic()
    results = []
    with ThreadPoolExecutor(max_workers=n) as pool:
        futures = [pool.submit(run_shard, i + 1, shard)
                   for i, shard in enumerate(shards)]
        for future in as_completed(futures):
            worker, mods, proc, seconds = future.result()
            ran = sum(int(m) for m in _RAN.findall(proc.stdout + proc.stderr))
            ok = proc.returncode == 0
            print(f"• shard {worker}/{n}: {len(mods):>2} modules  "
                  f"{ran:>4} tests  {seconds:7.1f}s  "
                  f"{'✓' if ok else f'✗ FAIL (exit {proc.returncode})'}")
            if not ok:
                tail = (proc.stdout + proc.stderr).strip().splitlines()[-25:]
                print("    " + "\n    ".join(tail))
            results.append((worker, ran, seconds, ok))

    results.sort()
    total_tests = sum(r[1] for r in results)
    times = [r[2] for r in results]
    # A shard that ran NOTHING is a shard whose silence reads like a pass.
    ok = all(r[3] for r in results) and total_tests > 0
    print(f"statespec-shards: {'GREEN ✅' if ok else 'RED ❌'} · "
          f"{len(modules)} modules · {total_tests} tests · "
          f"{n} shards · wall {time.monotonic() - wall:.1f}s · "
          f"per-shard {'/'.join(f'{t:.1f}' for t in times)}s "
          f"(slowest {max(times):.1f}s, idlest {min(times):.1f}s)")

    # **THE SUITE HAS 64 `start_db()` CALL SITES AND 29 `stop_db()` ONES** —
    # 35 classes never stop the container they started. Under ONE container
    # name that leaked exactly one, and the next run's `docker rm -f` ate it.
    # Under N workers it leaks N, every run, and they sit there holding
    # memory and a port until something removes them (measured: four
    # survivors after a GREEN run). Sweeping the workers THIS runner owns is
    # safe — two concurrent shard runs would already have destroyed each
    # other inside `start_db`'s own `docker rm -f`, so these names can never
    # belong to a stranger. Worker 0, the hand-run legacy container, is
    # never named here and never touched.
    #
    # **ONLY AFTER THE REAL SUITE.** A scratch-root run builds no container,
    # so it has nothing to clean — and the witness in `test_gate_shards.py`
    # spawns exactly such a run FROM INSIDE A SHARD. Unguarded, that nested
    # run would delete `spine-intake-test-pg-1` while shard 1 was still using
    # it: a green suite made red by its own witness.
    if ROOT == REPO:
        subprocess.run(["docker", "rm", "-f",
                        *(f"spine-intake-test-pg-{w + 1}" for w in range(n))],
                       capture_output=True)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
