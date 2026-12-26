"""Adversarial attack witnesses for PR #1711 R3 at f08fb666.

Covers three defects on strictly fictional trees (no database, no container):
1. road/suite_annotations.py caps every JSONL event line at MAX_EVENT=8192 even
   though read_plan allows 128 KiB lanes.json and unittest_receipt.begin writes
   all assigned modules into one "start" line. On supported default runs
   (road/suite.py --job 1/1 --workers 1 or evals/statespec_shards.py
   SPINE_SHARDS=2) at realistic module counts (200-360 modules, well under this
   repository's 484 modules), publish marks valid lanes "invalid" and drops all
   failure annotations.
2. road/suite_annotations.py checks folder.is_symlink() and opens children via
   unpinned paths instead of pinning receipt_dir with unittest_receipt.pin_directory
   and dir_fd:
   - zero-race CLI bypass via --receipt-dir <symlink>/sub/..
   - deterministic TOCTOU parent-directory symlink swap during collect() that
     substitutes a forged green worker receipt from an outside directory.
3. evals/statespec_shards.py receipt mode (SPINE_TEST_RECEIPT_DIR) leaves
   returncode=0 when a worker records a failure and exits 0 without a "result"
   event (os._exit(0)), marking the incomplete shard ok and exiting 0 (GREEN)
   whenever a sibling shard ran at least one test.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[3]
SUITE = REPO / "road" / "suite.py"
ANNOTATIONS = REPO / "road" / "suite_annotations.py"
SHARDS = REPO / "evals" / "statespec_shards.py"

if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
if str(REPO / "road") not in sys.path:
    sys.path.insert(0, str(REPO / "road"))

from road import suite_annotations, unittest_receipt  # noqa: E402


def _make_git_tree(root, modules):
    tests = root / "packages" / "spine" / "tests"
    tests.mkdir(parents=True, exist_ok=True)
    (tests / "__init__.py").write_text("", encoding="ascii")
    for mod, code in modules.items():
        (tests / f"{mod}.py").write_text(code, encoding="ascii")
    git = ["git", "-C", str(root)]
    subprocess.run([*git, "init", "--quiet"], check=True, capture_output=True)
    subprocess.run([*git, "add", "-A"], check=True, capture_output=True)
    subprocess.run(
        [*git, "-c", "user.name=Example", "-c", "user.email=example@example.edu",
         "commit", "--quiet", "-m", "Fictional witness tree"],
        check=True, capture_output=True,
    )
    return subprocess.run(
        [*git, "rev-parse", "HEAD"], check=True, capture_output=True, text=True,
    ).stdout.strip()


def _parse_annotations(stdout):
    rows = []
    for line in stdout.splitlines():
        matched = re.fullmatch(r"::(notice|error) (.*?)::([^\r\n]*)", line)
        assert matched is not None, line
        level, fields, message = matched.groups()
        kv = dict(field.split("=", 1) for field in fields.split(","))
        rows.append(dict(
            title=kv["title"],
            path=kv.get("file", ".github"),
            start_line=int(kv.get("line", "1")),
            message=message.replace("%0D", "\r").replace("%0A", "\n").replace("%25", "%"),
            annotation_level={"error": "failure", "notice": "notice"}[level],
        ))
    return rows


class SuiteReceiptAttack1711R3(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.env = {
            k: v for k, v in os.environ.items()
            if k not in ("SPINE_TEST_RECEIPT_DIR", "SPINE_SHARD_INDEX", "SPINE_SHARDS")
        }
        self.env["PYTHONDONTWRITEBYTECODE"] = "1"

    def test_suite_annotations_accepts_start_event_for_realistic_module_count(self):
        tree = self.root / "tree-200"
        mods = {
            f"test_fictional_module_case_{i:03d}": (
                "import unittest\n"
                "class Case(unittest.TestCase):\n"
                "    def test_ok(self):\n"
                "        self.assertEqual(1, 1)\n"
            )
            for i in range(200)
        }
        mods["test_fictional_module_case_199"] = (
            "import unittest\n"
            "class Case(unittest.TestCase):\n"
            "    def test_fails(self):\n"
            "        self.assertEqual(1, 2)\n"
        )
        commit = _make_git_tree(tree, mods)
        receipts = self.root / "suite-receipts"
        ran = subprocess.run(
            [sys.executable, str(SUITE), "run", "--tree", str(tree),
             "--receipt-dir", str(receipts)],
            cwd=tree, env=self.env, capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(ran.returncode, 1, ran.stdout + ran.stderr)
        start_line = (receipts / "worker-1.jsonl").read_bytes().splitlines(keepends=True)[0]
        self.assertGreater(len(start_line), 8192)

        published = subprocess.run(
            [sys.executable, str(ANNOTATIONS), "publish", "--tree", str(tree),
             "--commit", commit, "--receipt-dir", str(receipts)],
            env=self.env, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(published.returncode, 0, published.stderr)
        annotations = _parse_annotations(published.stdout)
        errors = [row for row in annotations if row["annotation_level"] == "failure"]
        self.assertEqual(
            len(errors), 1,
            f"publish dropped the real failure annotation for a 200-module lane: {annotations}",
        )
        read_back = subprocess.run(
            [sys.executable, str(ANNOTATIONS), "read", "--commit", commit],
            input=json.dumps(annotations), env=self.env, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(read_back.returncode, 0, read_back.stdout + read_back.stderr)
        report = json.loads(read_back.stdout)
        lane, = report["receipt"]["lanes"]
        self.assertEqual(lane["state"], "completed", lane)
        self.assertEqual(lane["result"], {"tests": 200, "success": False})
        self.assertEqual(len(lane["failures"]), 1)

    def test_suite_annotations_refuses_dotdot_symlink_receipt_dir(self):
        tree = self.root / "tree-dotdot"
        commit = _make_git_tree(tree, {
            "test_example": "import unittest\nclass C(unittest.TestCase):\n    def test_ok(self): pass\n",
        })
        outside = self.root / "outside-victim"
        (outside / "sub").mkdir(parents=True)
        (outside / "lanes.json").write_text(
            json.dumps({"started_at": 1000, "lanes": ["1:packages.spine.tests.test_example"]}),
            encoding="ascii",
        )
        (outside / "worker-1.jsonl").write_text(
            json.dumps({"event": "start", "worker": 1, "modules": ["packages.spine.tests.test_example"]}) + "\n"
            + json.dumps({"event": "result", "tests": 1, "success": True}) + "\n"
            + json.dumps({"event": "exit", "code": 0}) + "\n",
            encoding="ascii",
        )
        link = self.root / "receipts-link"
        os.symlink(outside, link)
        traversal = link / "sub" / ".."

        with self.assertRaises(OSError):
            with unittest_receipt.pin_directory(traversal):
                pass

        published = subprocess.run(
            [sys.executable, str(ANNOTATIONS), "publish", "--tree", str(tree),
             "--commit", commit, "--receipt-dir", str(traversal)],
            env=self.env, capture_output=True, text=True, timeout=20,
        )
        self.assertEqual(
            published.returncode, 2,
            f"publish traversed symlink via <symlink>/sub/..: rc={published.returncode} out={published.stdout!r}",
        )
        self.assertEqual(published.stdout, "")

        checked = subprocess.run(
            [sys.executable, str(ANNOTATIONS), "checkpoint", "--tree", str(tree),
             "--commit", commit, "--receipt-dir", str(traversal), "--after", "0"],
            env=self.env, capture_output=True, text=True, timeout=20,
        )
        self.assertEqual(
            checked.returncode, 2,
            f"checkpoint traversed symlink via <symlink>/sub/..: rc={checked.returncode} out={checked.stdout!r}",
        )
        self.assertEqual(checked.stdout, "")

    def test_suite_annotations_collect_pins_dir_fd_against_parent_symlink_swap(self):
        tree = self.root / "tree-swap"
        commit = _make_git_tree(tree, {
            "test_a": "import unittest\nclass A(unittest.TestCase):\n    def test_a(self): pass\n",
            "test_b": "import unittest\nclass B(unittest.TestCase):\n    def test_b(self): pass\n",
        })
        real_dir = self.root / "real-receipts"
        real_dir.mkdir()
        (real_dir / "lanes.json").write_text(
            json.dumps({
                "started_at": 1000,
                "lanes": ["1:packages.spine.tests.test_a", "2:packages.spine.tests.test_b"],
            }),
            encoding="ascii",
        )
        (real_dir / "worker-1.jsonl").write_text(
            json.dumps({"event": "start", "worker": 1, "modules": ["packages.spine.tests.test_a"]}) + "\n"
            + json.dumps({"event": "result", "tests": 1, "success": True}) + "\n"
            + json.dumps({"event": "exit", "code": 0}) + "\n",
            encoding="ascii",
        )
        (real_dir / "worker-2.jsonl").write_text(
            json.dumps({"event": "start", "worker": 2, "modules": ["packages.spine.tests.test_b"]}) + "\n"
            + json.dumps({"event": "module", "module": "packages.spine.tests.test_b", "phase": "test"}) + "\n"
            + json.dumps({
                "event": "failure", "kind": "assertion",
                "test": "packages.spine.tests.test_b.B.test_b",
                "assertion": {"path": "packages/spine/tests/test_b.py", "line": 1},
            }) + "\n"
            + json.dumps({"event": "module_end", "module": "packages.spine.tests.test_b", "phase": "test"}) + "\n"
            + json.dumps({"event": "result", "tests": 1, "success": False}) + "\n"
            + json.dumps({"event": "exit", "code": 1}) + "\n",
            encoding="ascii",
        )
        forged_dir = self.root / "forged-dir"
        forged_dir.mkdir()
        (forged_dir / "worker-2.jsonl").write_text(
            json.dumps({"event": "start", "worker": 2, "modules": ["packages.spine.tests.test_b"]}) + "\n"
            + json.dumps({"event": "result", "tests": 1, "success": True}) + "\n"
            + json.dumps({"event": "exit", "code": 0}) + "\n",
            encoding="ascii",
        )

        # Hold the TOCTOU window open deterministically between opening worker-1 and worker-2.
        real_open = os.open
        swapped = [False]

        def swap_after_worker_1(path, *args, **kwargs):
            fd = real_open(path, *args, **kwargs)
            if not swapped[0] and Path(os.fsdecode(path)).name == "worker-1.jsonl":
                swapped[0] = True
                real_dir.rename(self.root / "real-receipts-moved")
                os.symlink(forged_dir, real_dir)
            return fd

        with patch("os.open", side_effect=swap_after_worker_1):
            try:
                receipt, _ = suite_annotations.collect(tree, real_dir, commit, None)
            except (OSError, ValueError):
                return
        worker2 = receipt["lanes"][1]
        self.assertFalse(
            worker2["state"] == "completed" and worker2["result"] == {"tests": 1, "success": True},
            f"collect() followed swapped parent symlink and accepted forged green worker-2: {worker2}",
        )

    def test_oracle_receipt_mode_rejects_shard_exiting_zero_without_result(self):
        tree = self.root / "tree-exit0"
        _make_git_tree(tree, {
            "test_a_passes": (
                "import unittest\n"
                "class A(unittest.TestCase):\n"
                "    def test_pass(self):\n"
                "        self.assertTrue(True)\n"
            ),
            "test_b_fails_then_exits_zero": (
                "import os\n"
                "import unittest\n"
                "class B(unittest.TestCase):\n"
                "    def test_1_fails(self):\n"
                "        self.fail('fictional failure before premature exit')\n"
                "    def test_2_exits_zero(self):\n"
                "        os._exit(0)\n"
            ),
        })
        receipts = self.root / "oracle-receipts"
        env = dict(
            self.env,
            SPINE_TESTS_ROOT=str(tree),
            SPINE_SHARDS="2",
            SPINE_SHARD_LOCK=str(self.root / "lock"),
            SPINE_TEST_RECEIPT_DIR=str(receipts),
        )
        ran = subprocess.run(
            [sys.executable, str(SHARDS)],
            cwd=tree, env=env, capture_output=True, text=True, timeout=30,
        )
        self.assertNotEqual(
            ran.returncode, 0,
            f"oracle receipt mode exited 0 despite a failing shard exiting without a result:\n{ran.stdout}{ran.stderr}",
        )
        self.assertNotIn("GREEN", ran.stdout)


if __name__ == "__main__":
    unittest.main()
