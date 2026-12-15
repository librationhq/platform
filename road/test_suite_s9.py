"""Regression and adversarial tests for Post-M37 section 9 Batch B (#2505, #2506, #2507, #2508).

Covers cross-seam invariants across road/suite.py, road/suite_annotations.py, and road/unittest_receipt.py.
Standard library only; runs on Python 3.12 and Python 3.14.
"""
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import suite  # noqa: E402
import suite_annotations  # noqa: E402
import unittest_receipt  # noqa: E402


def _make_git_tree(root: Path, test_files: dict[str, str]) -> tuple[Path, str]:
    tree = root / "tree"
    (tree / "packages" / "spine" / "tests").mkdir(parents=True)
    (tree / "packages" / "__init__.py").write_text("", encoding="utf-8")
    (tree / "packages" / "spine" / "__init__.py").write_text("", encoding="utf-8")
    (tree / "packages" / "spine" / "tests" / "__init__.py").write_text("", encoding="utf-8")
    for name, content in test_files.items():
        (tree / "packages" / "spine" / "tests" / name).write_text(content, encoding="utf-8")
    git = ["git", "-C", str(tree)]
    env = dict(
        os.environ,
        GIT_AUTHOR_NAME="Fictional Tester",
        GIT_AUTHOR_EMAIL="fictional@example.invalid",
        GIT_COMMITTER_NAME="Fictional Tester",
        GIT_COMMITTER_EMAIL="fictional@example.invalid",
    )
    subprocess.run([*git, "init", "-q"], check=True, env=env)
    subprocess.run([*git, "add", "."], check=True, env=env)
    subprocess.run([*git, "commit", "-q", "-m", "fictional test tree"], check=True, env=env)
    sha = subprocess.check_output([*git, "rev-parse", "HEAD"], text=True, env=env).strip()
    return tree, sha


def _parse_annotations(lines: list[str]) -> list[dict]:
    out = []
    for line in lines:
        if not line.startswith("::"):
            continue
        meta, _, msg = line[2:].partition("::")
        level, _, rest = meta.partition(" ")
        attrs = {}
        for part in rest.split(","):
            if "=" in part:
                k, v = part.split("=", 1)
                attrs[k] = v
        out.append(dict(annotation_level=level, title=attrs.get("title", ""), message=msg))
    return out


class SuiteSection9HardeningTests(unittest.TestCase):
    def test_2505_post_result_nonzero_exits_stay_completed_with_error_annotation(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            tree, sha = _make_git_tree(
                root,
                {
                    "test_empty_2505.py": "import unittest\n",
                    "test_atexit_2505.py": (
                        "import atexit, os, unittest\n"
                        "class FictionalPassThenAtexit(unittest.TestCase):\n"
                        "    def test_ok(self):\n"
                        "        atexit.register(os._exit, 1)\n"
                        "        self.assertTrue(True)\n"
                    ),
                },
            )
            # Case 1: Empty module -> Python 3.12+ exits 5 with result(tests=0, success=True)
            rdir_empty = root / "r_empty"
            with unittest_receipt.prepare(rdir_empty, [(1, ["packages.spine.tests.test_empty_2505"])], 1000) as pinned:
                code, ran, _per, _kept = suite.run_group(
                    tree, ["test_empty_2505"], worker=1, echo=None, receipt_dir=pinned
                )
            self.assertEqual(code, 5)
            self.assertEqual(ran, 0)
            receipt, _ = suite_annotations.collect(tree, rdir_empty, sha, None)
            lane = receipt["lanes"][0]
            self.assertEqual(lane["state"], "completed")
            self.assertEqual(lane["exit"], 5)
            self.assertEqual(lane["result"], {"tests": 0, "success": True})
            lines = list(suite_annotations.publish(receipt))
            annots = _parse_annotations(lines)
            errors = [a for a in annots if a["annotation_level"] == "error"]
            self.assertEqual(len(errors), 1)
            self.assertIn("exited with code 5 after running 0 tests", errors[0]["message"])
            decoded = suite_annotations.read_annotations(annots, sha)
            self.assertEqual(decoded["transport"], "complete")

            # Case 2: Passing test + atexit os._exit(1) -> result(tests=1, success=True), exit(code=1)
            rdir_atexit = root / "r_atexit"
            with unittest_receipt.prepare(rdir_atexit, [(1, ["packages.spine.tests.test_atexit_2505"])], 1001) as pinned:
                code, ran, _per, _kept = suite.run_group(
                    tree, ["test_atexit_2505"], worker=1, echo=None, receipt_dir=pinned
                )
            self.assertEqual(code, 1)
            self.assertEqual(ran, 1)
            receipt2, _ = suite_annotations.collect(tree, rdir_atexit, sha, None)
            lane2 = receipt2["lanes"][0]
            self.assertEqual(lane2["state"], "completed")
            self.assertEqual(lane2["exit"], 1)
            self.assertEqual(lane2["result"], {"tests": 1, "success": True})
            lines2 = list(suite_annotations.publish(receipt2))
            annots2 = _parse_annotations(lines2)
            errors2 = [a for a in annots2 if a["annotation_level"] == "error"]
            self.assertEqual(len(errors2), 1)
            self.assertIn("exited with code 1 after 1 passing tests", errors2[0]["message"])
            self.assertEqual(suite_annotations.read_annotations(annots2, sha)["transport"], "complete")

            # Negative control: forged exit(0) after result(success=False) MUST remain state="invalid"
            rdir_forged = root / "r_forged"
            with unittest_receipt.prepare(rdir_forged, [(1, ["packages.spine.tests.test_atexit_2505"])], 1002):
                pass
            rows = [
                {"event": "start", "worker": 1, "modules": ["packages.spine.tests.test_atexit_2505"]},
                {"event": "failure", "kind": "assertion", "test": "packages.spine.tests.test_atexit_2505.F.t",
                 "module": "packages.spine.tests.test_atexit_2505", "assertion": None},
                {"event": "result", "tests": 1, "success": False},
                {"event": "exit", "code": 0},
            ]
            (rdir_forged / "worker-1.jsonl").write_text(
                "".join(json.dumps(r) + "\n" for r in rows), encoding="ascii"
            )
            receipt3, _ = suite_annotations.collect(tree, rdir_forged, sha, None)
            self.assertEqual(receipt3["lanes"][0]["state"], "invalid")

    def test_2506_shared_max_workers_bound_enforced_across_cli_cmd_run_and_prepare(self):
        self.assertEqual(unittest_receipt.MAX_WORKERS, 16)
        self.assertEqual(suite.MAX_WORKERS, 16)
        self.assertEqual(suite_annotations.MAX_WORKERS, 16)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            tree, _sha = _make_git_tree(
                root,
                {"test_ok_2506.py": "import unittest\nclass Ok(unittest.TestCase):\n    def test_ok(self): pass\n"},
            )
            # CLI refuses --workers 17 and --workers 0
            for bad in ("0", "17", "100"):
                with self.subTest(bad_workers=bad):
                    res = subprocess.run(
                        [sys.executable, "-B", str(HERE / "suite.py"), "run", "--tree", str(tree), "--workers", bad],
                        capture_output=True,
                        text=True,
                    )
                    self.assertEqual(res.returncode, 2)
                    self.assertIn("1 and 16", res.stderr)

            # Direct Python cmd_run refuses workers=17 or non-int bool
            for bad_val in (0, 17, True):
                with self.subTest(cmd_run_workers=bad_val):
                    with self.assertRaises(ValueError):
                        suite.cmd_run(tree, "1/1", workers=bad_val)

            # unittest_receipt.prepare refuses 17 lanes, empty lanes, out-of-range worker ID, duplicate worker ID
            # without creating the receipt directory on disk.
            bad_lane_sets = [
                [],
                [(i, ["packages.spine.tests.test_ok_2506"]) for i in range(1, 18)],
                [(17, ["packages.spine.tests.test_ok_2506"])],
                [(0, ["packages.spine.tests.test_ok_2506"])],
                [(1, ["packages.spine.tests.test_ok_2506"]), (1, ["packages.spine.tests.test_ok_2506"])],
                [(True, ["packages.spine.tests.test_ok_2506"])],
            ]
            for idx, bad_lanes in enumerate(bad_lane_sets):
                rdir = root / f"bad_lanes_{idx}"
                with self.subTest(bad_lanes_idx=idx):
                    with self.assertRaises(ValueError):
                        unittest_receipt.prepare(rdir, bad_lanes, 1000)
                    self.assertFalse(rdir.exists())

    def test_2507_dotted_method_load_normalizes_activity_module_for_annotations(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            # Simulate a LADDER-style dotted test method target that aborts during load.
            tree, sha = _make_git_tree(
                root,
                {
                    "test_ladder_2507.py": (
                        "import os, unittest\n"
                        "os._exit(0)\n"
                        "class FictionalLadder(unittest.TestCase):\n"
                        "    def test_step(self): pass\n"
                    ),
                },
            )
            rdir = root / "r_ladder"
            target = "packages.spine.tests.test_ladder_2507.FictionalLadder.test_step"
            mod_name = "packages.spine.tests.test_ladder_2507"
            with unittest_receipt.prepare(rdir, [(1, [mod_name])], 1003) as pinned:
                unittest_receipt.begin("worker-1.jsonl", 1, [mod_name], dir_fd=pinned.dir_fd)
                cmd = unittest_receipt.command(rdir / "worker-1.jsonl", [target])
                proc = subprocess.run(cmd, cwd=tree, capture_output=True, text=True)
                unittest_receipt.verify_and_finish(
                    "worker-1.jsonl",
                    proc.returncode,
                    worker=1,
                    modules=[mod_name],
                    dir_fd=pinned.dir_fd,
                    pinned_dir=pinned,
                )

            rows = [json.loads(line) for line in (rdir / "worker-1.jsonl").read_text(encoding="ascii").splitlines()]
            load_rows = [r for r in rows if r.get("event") == "module" and r.get("phase") == "load"]
            self.assertEqual(len(load_rows), 1)
            self.assertEqual(load_rows[0]["module"], mod_name)

            receipt, _ = suite_annotations.collect(tree, rdir, sha, None)
            lane = receipt["lanes"][0]
            self.assertEqual(lane["state"], "no_result")
            self.assertEqual(lane["activity"], {"module": mod_name, "phase": "load", "open": True})

    def test_2508_premature_os_exit_zero_fails_closed_in_run_group_and_preserves_signal(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            tree, sha = _make_git_tree(
                root,
                {
                    "test_premature_zero_2508.py": (
                        "import os, unittest\n"
                        "class FictionalPrematureZero(unittest.TestCase):\n"
                        "    def test_abort_zero(self):\n"
                        "        os._exit(0)\n"
                    ),
                    "test_sigkill_2508.py": (
                        "import os, signal, unittest\n"
                        "class FictionalSigkill(unittest.TestCase):\n"
                        "    def test_kill_self(self):\n"
                        "        os.kill(os.getpid(), signal.SIGKILL)\n"
                    ),
                },
            )
            # Premature os._exit(0) -> run_group MUST return non-zero code (1), never 0,
            # while keeping recorded exit(code=0) so suite_annotations sees state="no_result".
            rdir_zero = root / "r_zero"
            with unittest_receipt.prepare(rdir_zero, [(1, ["packages.spine.tests.test_premature_zero_2508"])], 1004) as pinned:
                code, ran, _per, _kept = suite.run_group(
                    tree, ["test_premature_zero_2508"], worker=1, echo=None, receipt_dir=pinned
                )
            self.assertEqual(code, 1)
            self.assertEqual(ran, 0)
            receipt_zero, _ = suite_annotations.collect(tree, rdir_zero, sha, None)
            self.assertEqual(receipt_zero["lanes"][0]["state"], "no_result")
            self.assertEqual(receipt_zero["lanes"][0]["exit"], 0)

            # Negative signal exit (-SIGKILL) -> run_group preserves negative signal exit code.
            rdir_sig = root / "r_sig"
            with unittest_receipt.prepare(rdir_sig, [(1, ["packages.spine.tests.test_sigkill_2508"])], 1005) as pinned:
                code_sig, ran_sig, _per, _kept = suite.run_group(
                    tree, ["test_sigkill_2508"], worker=1, echo=None, receipt_dir=pinned
                )
            self.assertLess(code_sig, 0)
            self.assertEqual(ran_sig, 0)
            receipt_sig, _ = suite_annotations.collect(tree, rdir_sig, sha, None)
            self.assertEqual(receipt_sig["lanes"][0]["state"], "interrupted")
            self.assertEqual(receipt_sig["lanes"][0]["exit"], code_sig)


if __name__ == "__main__":
    unittest.main()
