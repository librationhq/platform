"""Attack on #1284, round 1: a proof receipt certifies a floor that no run on
the tree being reported showed.

`tools/acceptance_coverage.py --proof <receipt>` prints `MEASUREMENT TEST`
for a floor, and exits 0, whenever the receipt's fields match the marked test
files' bytes, lines and names. Nothing in the receipt binds it to the code the
test measures, or to a run at all. The tool's own docstring says "stale,
incomplete, or forged receipts exit 2". Each test below builds a fictional
tree whose AC-5 test FAILS on that tree (a live `--run-proof` says so, exit 2)
and shows that `--proof` still reports the floor measured:

- a receipt the tool itself wrote before the product code the test measures
  changed (stale: the test file's bytes did not change);
- a receipt written by hand for a test that never ran (forged).

Either way the report says a promise to a person (AC-5: a raw report reaches
the operator within five seconds while the model is down) is witnessed when
the only run on this tree says it is broken.
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import textwrap
import unittest

REPO = Path(__file__).resolve().parents[3]
TOOL = REPO / "tools" / "acceptance_coverage.py"
TRACKED_ISSUES = (576, 587, 588, 589, 577, 581, 590, 591,
                  582, 583, 584, 592, 593, 594, 595, 596)
AC5_ISSUE = 577
CERTIFIED = "AC-5  MEASUREMENT TEST"

FLOOR_TEST = """
    import unittest

    from packages.spine import landing


    class FloorAC5(unittest.TestCase):
        # acceptance-floor: AC-5 measurement
        def test_a_raw_report_reaches_the_operator_within_five_seconds(self):
            self.assertLessEqual(landing.seconds_to_operator(), 5.0)
"""


def _tool(*args: str) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    return subprocess.run([sys.executable, str(TOOL), *args],
                          capture_output=True, text=True, env=env, timeout=120)


def _issues(root: Path) -> Path:
    """A fictional snapshot: AC-5's issue closed, every other one open."""
    path = root / "issues.json"
    path.write_text(json.dumps([
        {"number": n, "state": "closed" if n == AC5_ISSUE else "open"}
        for n in TRACKED_ISSUES]), encoding="utf-8")
    return path


def _product(tree: Path, seconds: str) -> None:
    """The fictional product code the floor's test measures."""
    (tree / "packages" / "spine" / "landing.py").write_text(
        f"def seconds_to_operator():\n    return {seconds}\n", encoding="utf-8")


def _tree(root: Path, seconds: str) -> Path:
    tree = root / "tree"
    tests = tree / "packages" / "spine" / "tests"
    tests.mkdir(parents=True)
    for rel in ("packages", "packages/spine", "packages/spine/tests"):
        (tree / rel / "__init__.py").write_text("", encoding="utf-8")
    _product(tree, seconds)
    (tests / "test_floor_ac5.py").write_text(
        textwrap.dedent(FLOOR_TEST).lstrip("\n"), encoding="utf-8")
    return tree


class AReceiptCertifiesOnlyWhatARunOnThisTreeShowed(unittest.TestCase):
    def test_a_stale_receipt_does_not_certify_a_floor_whose_test_now_fails(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            issues = _issues(root)
            tree = _tree(root, "4.5")
            test_file = tree / "packages/spine/tests/test_floor_ac5.py"
            before = test_file.read_bytes()
            receipt = root / "receipt.json"
            wrote = _tool("--tree", str(tree), "--issues", str(issues),
                          "--write-proof", str(receipt))
            if not receipt.is_file():
                # A tool that keeps no receipt has none to replay.
                self.assertNotEqual(wrote.returncode, 0, wrote.stdout)
                return
            self.assertEqual(wrote.returncode, 0, wrote.stdout + wrote.stderr)
            # The product regresses: the floor's own test file is untouched
            # (a different length, so no cached bytecode can stand in).
            _product(tree, "600.0")
            self.assertEqual(test_file.read_bytes(), before)
            live = _tool("--tree", str(tree), "--issues", str(issues),
                         "--run-proof")
            self.assertEqual(live.returncode, 2,
                             "precondition: the floor's test fails on this "
                             f"tree: {live.stdout}{live.stderr}")
            replay = _tool("--tree", str(tree), "--issues", str(issues),
                           "--proof", str(receipt))
            self.assertNotIn(CERTIFIED, replay.stdout,
                             "a receipt from before the product changed "
                             "certifies AC-5 on a tree where its test fails")
            self.assertNotEqual(replay.returncode, 0, replay.stdout)

    def test_a_hand_written_receipt_does_not_certify_a_test_that_never_ran(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            issues = _issues(root)
            tree = _tree(root, "600.0")
            rel = "packages/spine/tests/test_floor_ac5.py"
            raw = (tree / rel).read_bytes()
            [cls] = [n for n in ast.parse(raw).body
                     if isinstance(n, ast.ClassDef)]
            [method] = [n for n in cls.body if isinstance(n, ast.FunctionDef)]
            live = _tool("--tree", str(tree), "--issues", str(issues),
                         "--run-proof")
            self.assertEqual(live.returncode, 2,
                             "precondition: the floor's test fails on this "
                             f"tree: {live.stdout}{live.stderr}")
            forged = root / "forged.json"
            forged.write_text(json.dumps({
                "schema_version": 1, "tool": "tools/acceptance_coverage.py",
                "tests": [{
                    "module": "packages.spine.tests.test_floor_ac5",
                    "class_name": cls.name, "method_name": method.name,
                    "qualname": f"{cls.name}.{method.name}", "rel_path": rel,
                    "sha256": hashlib.sha256(raw).hexdigest(),
                    "firstlineno": method.lineno,
                    "end_lineno": method.end_lineno,
                    "status": "passed", "body_line_executed": True,
                    "completed_return": True, "escaped_exception": False,
                    "trace_intact": True, "skipped": 0, "failures": 0,
                    "errors": 0, "expected_failures": 0,
                    "unexpected_successes": 0, "collected_instances": 1,
                }],
            }), encoding="utf-8")
            replay = _tool("--tree", str(tree), "--issues", str(issues),
                           "--proof", str(forged))
            self.assertNotIn(CERTIFIED, replay.stdout,
                             "a receipt no run wrote certifies AC-5 for a "
                             "test that fails on this tree")
            self.assertNotEqual(replay.returncode, 0, replay.stdout)


if __name__ == "__main__":
    unittest.main()
