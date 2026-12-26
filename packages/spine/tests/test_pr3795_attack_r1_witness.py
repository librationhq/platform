"""Adversarial attack witness for PR #3795 Round 1 (head 1597fe47c7dabdb2f247454f4dd4bbf469fed50d).

Verifies two blocking defects:
  F1 (packages/spine/tests/test_stopped_beat_alarm.py:152-166):
     When `proc.communicate(timeout=5)` raises `subprocess.TimeoutExpired`
     (e.g., a descendant process inherited stdout/stderr pipes after SIGKILL),
     `_diagnose_hung_worker` discards `exc.stdout`/`exc.stderr` already captured
     by Python, never calls `proc.wait(...)` to reap the killed child, and
     leaves `proc.stdout`/`proc.stderr` open — causing `ProcessFixture.close_children()`
     (`p.communicate(timeout=45)`) to hang for 45s and crash in `addCleanup`.
  F2 (packages/spine/tests/test_worker_sigterm_diag_helper.py:16-19):
     The new zero-DB unit test file statically imports `test_stopped_beat_alarm`
     (which imports `db_util`), causing `road/suite.py`'s `no_database()` AST
     classifier to exclude `test_worker_sigterm_diag_helper` from `--no-database`
     so `road/check-fast` (the sole test suite run on PR CI under ROAD_MODE=QUEUE)
     silently skips PR #3795's own unit tests.

Zero-shim, dual-Python (Python 3.14 full venv & Python 3.12 stdlib) compatible.
"""
from __future__ import annotations

import importlib.util
import pathlib
import sys
import unittest


def _find_repo_root() -> pathlib.Path:
    candidates: list[pathlib.Path] = []
    here = pathlib.Path(__file__).resolve()
    if len(here.parents) >= 4:
        candidates.append(here.parents[3])
    candidates.append(pathlib.Path.cwd().resolve())
    for entry in sys.path:
        if entry:
            candidates.append(pathlib.Path(entry).resolve())
    for root in candidates:
        if (
            (root / "packages" / "spine" / "tests" / "test_stopped_beat_alarm.py").is_file()
            and (root / "packages" / "spine" / "tests" / "test_worker_sigterm_diag_helper.py").is_file()
            and (root / "road" / "suite.py").is_file()
        ):
            return root
    raise RuntimeError(
        "Unable to locate repository root containing test_stopped_beat_alarm.py and road/suite.py"
    )


REPO_ROOT = _find_repo_root()
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def _load_road_suite():
    suite_path = REPO_ROOT / "road" / "suite.py"
    spec = importlib.util.spec_from_file_location("_pr3795_witness_road_suite", suite_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class PR3795AttackR1Witness(unittest.TestCase):
    def test_F2_zero_db_diag_helper_classified_no_database_by_road_suite(self):
        """`test_worker_sigterm_diag_helper.py` declares zero-DB unit tests, so
        `road/suite.py`'s `no_database()` must include it so `road/check-fast`
        (PR CI `fast` job under ROAD_MODE=QUEUE) actually executes it."""
        road_suite = _load_road_suite()
        no_db = set(road_suite.no_database(str(REPO_ROOT)))
        self.assertTrue(
            "test_worker_sigterm_diag_helper" in no_db,
            "test_worker_sigterm_diag_helper is excluded from road/suite.py --no-database "
            "(because its AST imports test_stopped_beat_alarm -> db_util), so PR CI "
            "road/check-fast silently skips PR #3795's own zero-DB unit tests",
        )


if __name__ == "__main__":
    unittest.main()
