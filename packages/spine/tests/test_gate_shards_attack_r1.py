# THE ATTACK ON #857, ROUND ONE: the oracle's shards dealt by measured seconds (#856).
#
# The runner now deals each module to the lightest shard so far, by the seconds in
# `road/suite_weights.tsv`. A module of 0.0 s leaves its shard's load at zero, so
# the next module goes to that same shard again; when fewer of the tree's modules
# weigh more than zero than there are shards, at least one shard is dealt NOTHING.
# `check_complete` still passes (every module is in exactly one shard of the
# partition), the clamp still passes (the width is not above the module count),
# and the leg for the empty shard then starts `python -m unittest` with no module
# named. With no module named, unittest runs DISCOVERY from the folder it starts
# in, the repository root, which reaches every test module through
# `packages/__init__.py`. The empty slice runs the whole tree, and the run as a
# whole runs each module in more than one leg.
#
# Main's deal (round-robin over a width clamped to the module count) could never
# leave a shard empty; `road/suite.py`, whose deal this one follows, drops an
# empty group (`if g`) and refuses an empty job.
#
# SHARD-SAFE BY CONSTRUCTION, as `test_gate_shards.py` is: the runs here use a
# scratch tree in a private `mkdtemp`, a lock file inside it, and a PATH that
# holds a decoy `docker` and nothing else. No database, no port, no real docker.
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = pathlib.Path(__file__).resolve().parents[3]
RUNNER = REPO / "evals" / "statespec_shards.py"

#: A module that writes down that it ran, in the log of the leg that ran it.
RAN = """import os
import unittest


class Ran(unittest.TestCase):
    def test_ran(self):
        with open(os.environ["RAN_LOG"], "a") as log:
            log.write(__name__.rsplit(".", 1)[-1] + "\\n")
"""


def _tree(weights: dict) -> pathlib.Path:
    """A scratch repository: the package tree with one module per weight, a copy
    of the runner at `evals/` (so the copy's own REPO is this tree and it acts as
    the real gate: lock, weights guard, sweep), the weights file, and a decoy
    `docker` that does nothing."""
    root = pathlib.Path(tempfile.mkdtemp(prefix="libration-shards-attack-"))
    tests = root / "packages" / "spine" / "tests"
    tests.mkdir(parents=True)
    for pkg in (root / "packages", root / "packages" / "spine", tests):
        (pkg / "__init__.py").write_text("")
    for module in weights:
        (tests / f"{module}.py").write_text(RAN)
    (root / "evals").mkdir()
    shutil.copy(RUNNER, root / "evals" / RUNNER.name)
    (root / "road").mkdir()
    (root / "road" / "suite_weights.tsv").write_text(
        "# road/suite_weights.tsv: module, seconds. A scratch copy.\n"
        + "".join(f"{m}\t{s}\n" for m, s in weights.items()))
    decoy = root / "decoy-bin"
    decoy.mkdir()
    (decoy / "docker").write_text("#!/bin/sh\nexit 0\n")
    (decoy / "docker").chmod(0o755)
    return root


def _leg(root: pathlib.Path, k: int, width: int):
    """One CI leg: the oracle's own knobs, SPINE_SHARDS and SPINE_SHARD_INDEX."""
    log = root / f"ran-by-leg-{k}.log"
    env = dict(os.environ, SPINE_TESTS_ROOT=str(root), SPINE_SHARDS=str(width),
               SPINE_SHARD_INDEX=str(k), SPINE_SHARD_LOCK=str(root / "lock"),
               PATH=str(root / "decoy-bin"), RAN_LOG=str(log))
    done = subprocess.run([sys.executable, str(root / "evals" / RUNNER.name)],
                          cwd=root, env=env, text=True, capture_output=True,
                          timeout=120)
    ran = log.read_text().split() if log.exists() else []
    return done, ran


class EmptyShardTest(unittest.TestCase):
    @unittest.expectedFailure
    def test_a_shard_the_weights_leave_EMPTY_runs_NO_module_of_another_leg(self):
        """Six modules, six legs, as on CI. One module weighs 5.0 s and five
        weigh 0.0 s (the real file has eleven such rows). The deal gives the
        first leg the 5.0 s module, the second leg the five others, and legs 3
        to 6 nothing; each of those runs every module of the tree. Each module
        must run in exactly one leg, or a leg must fail: never twice, never a
        green leg that ran nothing of its own.
        OPEN, not blocking: no weights file that `road/suite.py weights` writes
        from a run of today's suite has fewer measured modules above zero than
        shards, and only a change to road/suite_weights.tsv (WALL-CHECKS) can
        bring one; on the real suite the empty leg runs the whole suite in one
        process and ends as TIMEOUT, red.
        EXPECTED_FAILURE: #TBD-empty-shard, the runner never starts a shard the deal left empty as `python -m unittest` with no module named (it refuses the empty shard, or deals every shard a module), so every module runs in exactly one leg whatever the weights
        EXPECTED_FAILURE_PATH: evals/statespec_shards.py
        """
        weights = {"test_m1": "5.0", "test_m2": "0.0", "test_m3": "0.0",
                   "test_m4": "0.0", "test_m5": "0.0", "test_m6": "0.0"}
        root = _tree(weights)
        legs = {k: _leg(root, k, 6) for k in range(1, 7)}
        said = "\n".join(f"leg {k}: exit {d.returncode}, ran {r}; "
                         + " | ".join(line for line in d.stdout.splitlines()
                                      if "SHARD" in line)
                         for k, (d, r) in legs.items())
        for k, (done, ran) in legs.items():
            with self.subTest(leg=k):
                if done.returncode == 0:
                    self.assertTrue(ran, f"leg {k} exited 0 and ran nothing:\n{said}")
        runs = [m for _, ran in legs.values() for m in ran]
        twice = sorted({m for m in runs if runs.count(m) > 1})
        self.assertEqual(
            twice, [],
            "modules ran in MORE THAN ONE leg while `check_complete` passed: "
            "a shard the weights left empty started `python -m unittest` with no "
            f"module named, which is discovery of the whole tree:\n{said}")
        if any(done.returncode for done, _ in legs.values()):
            return
        self.assertEqual(sorted(runs), sorted(weights),
                         f"every leg was green and a module did not run:\n{said}")


if __name__ == "__main__":
    unittest.main()
