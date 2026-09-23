"""Finite in-memory source overlay, real fictional PostgreSQL, owned cleanup."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--old", action="store_true")
parser.add_argument("--integration", action="store_true")
parser.add_argument("--worker", type=int, required=True)
args = parser.parse_args()
assert 4000 < args.worker < 5000
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
os.environ["SPINE_TEST_WORKER"] = str(args.worker)
container = f"spine-intake-test-pg-{args.worker}"
port = 5501 + args.worker
manifest = json.loads((HERE / "source-manifest.json").read_text())
for name, expected in manifest["files"].items():
    source = ROOT / name
    if expected["source_sha256"] is None:
        assert not source.exists(), name
    else:
        assert hashlib.sha256(source.read_bytes()).hexdigest() == expected["source_sha256"], name
    assert hashlib.sha256((HERE / "files" / name).read_bytes()).hexdigest() == expected["candidate_sha256"], name

names = subprocess.run(["docker", "ps", "-a", "--format", "{{.Names}}"],
                       text=True, capture_output=True, check=True).stdout.splitlines()
if container in names:
    raise SystemExit("Assigned worker is already occupied; refusing to touch it")
with socket.socket() as probe:
    probe.bind(("127.0.0.1", port))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


if not args.old:
    import packages.spine.notify as notify
    notify.restore_reach_review = load("packages.spine.notify.restore_reach_review",
        HERE / "files/packages/spine/notify/restore_reach_review.py")
    notify.restore_reach = load("packages.spine.notify.restore_reach",
        HERE / "files/packages/spine/notify/restore_reach.py")
    import packages.spine.api as api
    api.console_api = load("packages.spine.api.console_api",
        HERE / "files/packages/spine/api/console_api.py")

from packages.spine.tests import db_util
original_run = db_util._run


def bounded_run(*command, **kwargs):
    if command[:3] == ("docker", "run", "-d"):
        command = list(command)
        command[3:3] = ["--pull=never", "--memory=1g", "--cpus=2", "--pids-limit=256",
                         "--label", "libration.candidate=r6-last-inch-review"]
        command[command.index("-p") + 1] = f"127.0.0.1:{port}:5432"
    return original_run(*command, **kwargs)


db_util._run = bounded_run
if not args.old:
    import packages.spine.tests as test_package
    test_package.test_console_escalations = load(
        "packages.spine.tests.test_console_escalations",
        HERE / "files/packages/spine/tests/test_console_escalations.py")
module = load("packages.spine.tests.restore_reach_review_candidate",
              HERE / "files/packages/spine/tests/test_restore_reach_review.py")
suite = unittest.defaultTestLoader.loadTestsFromTestCase(module.RestoreReachReview)
if args.old:
    # The regression is the old authenticated HTTP write accepting a proposal
    # with no review at all. Do not call the absent preparation route first.
    def missing_review_cannot_close(self):
        task = self._task()
        response = self.client.post(
            f"/api/console/escalations/{task}/resolve",
            json={"reason": "Reached by the residence desk"})
        self.assertEqual(response.status_code, 422, response.text)
        self._unchanged(task)
    module.RestoreReachReview.test_baseline_missing_review = missing_review_cannot_close
    suite = unittest.TestSuite([module.RestoreReachReview("test_baseline_missing_review")])
if args.integration:
    assert not args.old
    suite = unittest.TestSuite([suite, unittest.defaultTestLoader.loadTestsFromTestCase(
        test_package.test_console_escalations.Escalations)])
    reasons = load("packages.spine.tests.test_reason_visible",
        HERE / "files/packages/spine/tests/test_reason_visible.py")
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(reasons.Routes))
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(
        reasons.TheEdgeRefusesControlCharactersWithWords))
    loop = load("packages.spine.tests.test_full_loop_rehearsal",
        HERE / "files/packages/spine/tests/test_full_loop_rehearsal.py")
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(loop.FullLoopRehearsal))
try:
    print(f"Python {sys.version}; worker {args.worker}; candidate={not args.old}", flush=True)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
finally:
    cleanup = subprocess.run(["docker", "rm", "-f", "-v", container],
                             text=True, capture_output=True)
    remaining = subprocess.run(["docker", "ps", "-a", "--format", "{{.Names}}"],
                               text=True, capture_output=True, check=True)
    if container in remaining.stdout.splitlines():
        raise RuntimeError("Owned PostgreSQL container cleanup failed")
    print("Owned PostgreSQL container absent after cleanup.", flush=True)
raise SystemExit(0 if result.wasSuccessful() else 1)
