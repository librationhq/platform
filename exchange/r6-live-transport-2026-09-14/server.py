"""Fictional local browser/API/PG witness; no provider, deployment or auth bypass."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SERVER = ROOT / "exchange/r6-last-inch-binding-2026-09-14"
WORKER = 4273
CONTAINER = f"spine-intake-test-pg-{WORKER}"
PORT = 5501 + WORKER
LABEL = "r6-live-transport"
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
# Do not inherit any actual runtime/provider configuration into the fixture.
for name in list(os.environ):
    if name.startswith("SPINE_"):
        del os.environ[name]
os.environ["SPINE_TEST_WORKER"] = str(WORKER)
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


manifest = json.loads((SERVER / "source-manifest.json").read_text())
for name, binding in manifest["files"].items():
    actual = ROOT / name
    if binding["source_sha256"] is None:
        assert not actual.exists(), name
    else:
        assert hashlib.sha256(actual.read_bytes()).hexdigest() == binding["source_sha256"], name
    assert hashlib.sha256((SERVER / "files" / name).read_bytes()).hexdigest() == binding["candidate_sha256"], name
assert hashlib.sha256((SERVER / "candidate.patch").read_bytes()).hexdigest() == (
    "a63a7805fd770ec15f220c1f61188d22bc96afb7411fbb7cf2d8e36a6ad27493")

names = subprocess.run(["docker", "ps", "-a", "--format", "{{.Names}}"],
                       check=True, capture_output=True, text=True).stdout.splitlines()
assert CONTAINER not in names, "Assigned worker occupied; no replacement permitted"
for port in (PORT, 4180):
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", port))

import packages.spine.notify as notify
notify.restore_reach_review = load("packages.spine.notify.restore_reach_review",
    SERVER / "files/packages/spine/notify/restore_reach_review.py")
notify.restore_reach = load("packages.spine.notify.restore_reach",
    SERVER / "files/packages/spine/notify/restore_reach.py")
import packages.spine.api as api
api.console_api = load("packages.spine.api.console_api",
    SERVER / "files/packages/spine/api/console_api.py")
from packages.spine.tests import db_util
original_run = db_util._run


def bounded_run(*command, **kwargs):
    if command[:3] == ("docker", "run", "-d"):
        command = list(command)
        command[3:3] = ["--pull=never", "--memory=1g", "--cpus=2", "--pids-limit=256",
                       "--label", f"libration.candidate={LABEL}"]
        command[command.index("-p") + 1] = f"127.0.0.1:{PORT}:5432"
    return original_run(*command, **kwargs)


db_util._run = bounded_run
fixture_module = load("packages.spine.tests.test_console_escalations",
    SERVER / "files/packages/spine/tests/test_console_escalations.py")
from packages.spine.api.app import app
from packages.spine.api.session import require_operator
from fastapi import Depends, FastAPI
import uvicorn

fixture = None
tasks = {}
fixture_app = FastAPI(title="Fictional transport witness")
try:
    fixture_module.Escalations.setUpClass()
    fixture = fixture_module.Escalations()
    for suffix in ("normal", "changed"):
        tasks[suffix] = fixture._a_task_on_the_seat(f"example-browser-{suffix}")

    @fixture_app.get("/fixture/evidence")
    def evidence(operator=Depends(require_operator)):
        # Only these two known fictional tasks; no arbitrary query or dataset.
        return {name: {"task_id": task, "record": fixture._task_row(task),
                       "staged": fixture._staged(task)}
                for name, task in tasks.items()}

    @fixture_app.post("/fixture/change-owner")
    def change_owner(operator=Depends(require_operator)):
        with fixture.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET owner_ref = 'r-okafor' "
                        "WHERE tenant_id = %s AND notice_id = (SELECT notice_id "
                        "FROM spine.restore_reach_tasks WHERE tenant_id = %s "
                        "AND task_id = %s)",
                        (fixture_module.T1, fixture_module.T1, tasks["changed"]))
        return {"fixture": "changed", "field": "notice_owner_ref", "value": "r-okafor"}

    print(json.dumps({"ready": True, "worker": WORKER, "tasks": tasks,
                      "backend_patch": "a63a7805fd770ec15f220c1f61188d22bc96afb7411fbb7cf2d8e36a6ad27493"}), flush=True)
    # Mount the unchanged product app after fixture-only controls. Its SPA
    # fallback would otherwise consume these later-added GET routes.
    fixture_app.mount("/", app)
    uvicorn.run(fixture_app, host="127.0.0.1", port=4180, log_level="info")
finally:
    if fixture is not None:
        (HERE / "database-result.json").write_text(json.dumps(
            {name: {"task_id": task, "record": fixture._task_row(task),
                    "staged": fixture._staged(task)} for name, task in tasks.items()},
            indent=2, default=str) + "\n")
        fixture_module.Escalations.tearDownClass()
    inspection = subprocess.run(["docker", "inspect", "--format",
        '{{index .Config.Labels "libration.candidate"}}', CONTAINER],
        capture_output=True, text=True)
    if inspection.returncode == 0:
        assert inspection.stdout.strip() == LABEL, "Ownership changed; refusing cleanup"
        subprocess.run(["docker", "rm", "-f", "-v", CONTAINER], check=True)
    remaining = subprocess.run(["docker", "ps", "-a", "--format", "{{.Names}}"],
        check=True, capture_output=True, text=True).stdout.splitlines()
    assert CONTAINER not in remaining, "Owned test database cleanup failed"
    print("Owned fixture database absent after cleanup.", flush=True)
