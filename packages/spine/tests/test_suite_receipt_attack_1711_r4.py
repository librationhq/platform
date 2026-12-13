"""Adversarial attack witnesses for PR #1711 R4 at 2cbcb74e.

Covers two blocking defects on strictly fictional trees (no database, no container):
1. road/suite_annotations.py caps each worker receipt file at MAX_SPOOL=2 MiB
   (observe_lane: require(size <= MAX_SPOOL)) even though R4 raised MAX_EVENT to
   256 KiB for default single-worker runs (road/suite.py run --tree T --receipt-dir D,
   defaulting to --job 1/1 --workers 1). At this repository's actual current scale
   (485 modules, 5,429+ tests; lower bound ~2.49 MiB in verbose mode), a valid
   worker-1.jsonl exceeds MAX_SPOOL, causing publish to exit 0 while marking the
   lane "invalid" and dropping all failure annotations (and checkpoint to report
   "invalid").
2. road/suite.py (--receipt-dir) and road/unittest_receipt.py:finish() lack the
   fail-closed receipt verification that R4 added to evals/statespec_shards.py:
   - when a test fails (recording "failure" and "result": {"tests": 1, "success": false})
     and an atexit hook exits 0 via os._exit(0), road/suite.py prints "ROAD-SUITE ... ok"
     and exits 0;
   - when a test injects a "failure" event and spurious "exit" event into its
     worker-1.jsonl receipt, road/suite.py still prints "ok" and exits 0 (whereas
     evals/statespec_shards.py fails closed with exit 1).
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SUITE = REPO / "road" / "suite.py"
ANNOTATIONS = REPO / "road" / "suite_annotations.py"


def _make_git_tree(root, modules):
    tests = root / "packages" / "spine" / "tests"
    tests.mkdir(parents=True, exist_ok=True)
    for pkg in (root / "packages", root / "packages" / "spine", tests):
        (pkg / "__init__.py").write_text("", encoding="ascii")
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


class SuiteReceiptAttack1711R4(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.env = {
            k: v for k, v in os.environ.items()
            if k not in ("SPINE_TEST_RECEIPT_DIR", "SPINE_SHARD_INDEX", "SPINE_SHARDS")
        }
        self.env["PYTHONDONTWRITEBYTECODE"] = "1"

    def test_suite_annotations_accepts_default_single_worker_spool_at_repo_scale(self):
        tree = self.root / "tree-repo-scale"
        passing_body = (
            "import unittest\n"
            "class FictionalWorkflowVerificationCase(unittest.TestCase):\n"
            + "".join(
                f"    def test_fictional_workflow_behavior_check_{j:02d}(self):\n"
                "        self.assertEqual(1, 1)\n"
                for j in range(11)
            )
        )
        mods = {f"test_fictional_domain_module_{i:03d}": passing_body for i in range(485)}
        mods["test_fictional_domain_module_484"] = (
            "import unittest\n"
            "class FictionalWorkflowVerificationCase(unittest.TestCase):\n"
            + "".join(
                f"    def test_fictional_workflow_behavior_check_{j:02d}(self):\n"
                "        self.assertEqual(1, 1)\n"
                for j in range(10)
            )
            + "    def test_fictional_workflow_behavior_check_10(self):\n"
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
        spool_size = (receipts / "worker-1.jsonl").stat().st_size
        self.assertGreater(spool_size, 2 * 1024 * 1024)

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
            f"publish dropped the real failure annotation for a 485-module/5,335-test lane "
            f"(spool={spool_size} bytes): {annotations}",
        )
        self.assertIn("test_fictional_workflow_behavior_check_10", errors[0]["message"])

        read_back = subprocess.run(
            [sys.executable, str(ANNOTATIONS), "read", "--commit", commit],
            input=json.dumps(annotations), env=self.env, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(read_back.returncode, 0, read_back.stdout + read_back.stderr)
        report = json.loads(read_back.stdout)
        lane, = report["receipt"]["lanes"]
        self.assertEqual(lane["state"], "completed", lane)
        self.assertEqual(lane["result"], {"tests": 5335, "success": False})
        self.assertEqual(len(lane["failures"]), 1)

        checked = subprocess.run(
            [sys.executable, str(ANNOTATIONS), "checkpoint", "--tree", str(tree),
             "--commit", commit, "--receipt-dir", str(receipts), "--after", "0"],
            env=self.env, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(checked.returncode, 0, checked.stderr)
        chk_rows = _parse_annotations(checked.stdout)
        chk_payload = json.loads(chk_rows[0]["message"])
        self.assertEqual(chk_payload["lanes"][0]["state"], "completed", chk_payload)

    def test_suite_receipt_mode_rejects_failed_result_with_zero_process_exit(self):
        tree = self.root / "tree-atexit-zero"
        _make_git_tree(tree, {
            "test_fail_then_atexit_zero": (
                "import atexit\n"
                "import os\n"
                "import unittest\n"
                "class Case(unittest.TestCase):\n"
                "    def test_fails_then_atexit_zero(self):\n"
                "        atexit.register(os._exit, 0)\n"
                "        self.fail('fictional failure before atexit zero')\n"
            ),
        })
        receipts = self.root / "suite-atexit-receipts"
        ran = subprocess.run(
            [sys.executable, str(SUITE), "run", "--tree", str(tree), "--job", "1/1",
             "--workers", "1", "--receipt-dir", str(receipts)],
            cwd=tree, env=self.env, capture_output=True, text=True, timeout=30,
        )
        events = [
            json.loads(line)
            for line in (receipts / "worker-1.jsonl").read_text(encoding="utf-8").splitlines()
        ]
        self.assertTrue(any(e["event"] == "failure" for e in events), events)
        self.assertIn({"event": "result", "tests": 1, "success": False}, events)
        self.assertNotEqual(
            ran.returncode, 0,
            f"road/suite.py exited 0 despite receipt recording failure and result.success=False:\n"
            f"{ran.stdout}{ran.stderr}",
        )
        summary = [line for line in ran.stdout.splitlines() if line.startswith("ROAD-SUITE ")]
        self.assertTrue(summary and summary[-1].endswith(" FAIL"), ran.stdout)

    def test_suite_receipt_mode_rejects_injected_failure_and_duplicate_exit_events(self):
        tree = self.root / "tree-tamper-events"
        _make_git_tree(tree, {
            "test_tamper_receipt_events": (
                "import os\n"
                "import unittest\n"
                "class Case(unittest.TestCase):\n"
                "    def test_appends_failure_and_exit(self):\n"
                "        with open(os.environ['TARGET_RECEIPT'], 'ab') as fh:\n"
                "            fh.write(b'{\"event\":\"failure\",\"kind\":\"assertion\",\"test\":null,\"assertion\":null}\\n')\n"
                "            fh.write(b'{\"event\":\"exit\",\"code\":0}\\n')\n"
            ),
        })
        receipts = self.root / "suite-tamper-receipts"
        env = dict(self.env, TARGET_RECEIPT=str(receipts / "worker-1.jsonl"))
        ran = subprocess.run(
            [sys.executable, str(SUITE), "run", "--tree", str(tree), "--job", "1/1",
             "--workers", "1", "--receipt-dir", str(receipts)],
            cwd=tree, env=env, capture_output=True, text=True, timeout=30,
        )
        self.assertNotEqual(
            ran.returncode, 0,
            f"road/suite.py exited 0 despite failure and duplicate exit events in worker-1.jsonl:\n"
            f"{ran.stdout}{ran.stderr}",
        )
        summary = [line for line in ran.stdout.splitlines() if line.startswith("ROAD-SUITE ")]
        self.assertTrue(summary and summary[-1].endswith(" FAIL"), ran.stdout)


if __name__ == "__main__":
    unittest.main()
