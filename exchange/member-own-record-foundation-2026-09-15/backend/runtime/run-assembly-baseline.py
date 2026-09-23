"""Root-review-required member own-record baseline runtime on a fresh owned fictional worker.

No helper import, migration discovery, image pull, volume mount or live service.
The parent controls PostgreSQL and cleanup; a bounded child imports only named
repository modules and invokes the explicitly selected TestClient regressions.
"""
import argparse
import hashlib
import importlib.abc
import importlib.util
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import time
import unittest
from uuid import uuid4

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
IMAGE = "sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a"
PYTHON = Path("/private/tmp/libration-r6-py312-olh27u7l/bin/python")
MANIFEST = HERE / "assembly-baseline-runtime-sources.json"
sys.dont_write_bytecode = True


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def unchanged(path, expected):
    try:
        return digest(path) == expected
    except OSError:
        return False


def inputs():
    manifest = json.loads(MANIFEST.read_text())
    if digest(Path(__file__)) != manifest["harness_sha256"]:
        raise RuntimeError("Harness differs from its reviewed manifest")
    if (Path(sys.executable).resolve() != PYTHON.resolve()
            or sys.version_info[:3] != (3, 12, 14)
            or digest(PYTHON) != manifest["python"]["sha256"]):
        raise RuntimeError("Use the exact reviewed cached Python executable")
    for name, entry in manifest["inputs"].items():
        path = (ROOT / entry["path"]).resolve()
        if not path.is_relative_to(ROOT) or digest(path) != entry["sha256"]:
            raise RuntimeError("Source differs from its reviewed binding: " + name)
    return manifest


def child(args):
    manifest = inputs()
    output = HERE / args.run
    if not output.is_dir():
        raise RuntimeError("Only the reviewed parent creates the output directory")
    port = 5501 + args.worker
    expected_dsns = {
        "MEMBER_RECORD_ADMIN_DSN": f"postgresql://postgres:test@127.0.0.1:{port}/postgres?connect_timeout=3",
        "MEMBER_RECORD_APP_DSN": f"postgresql://member_report_candidate:test@127.0.0.1:{port}/postgres?connect_timeout=3",
    }
    if any(os.environ.get(key) != value for key, value in expected_dsns.items()):
        raise RuntimeError("Child database bindings must be the parent's assigned loopback fixture")
    bindings = {name: (ROOT / manifest["inputs"][key]["path"]).resolve()
                for name, key in manifest["imports"].items()}

    class BoundedImports(importlib.abc.MetaPathFinder):
        def find_spec(self, fullname, path=None, target=None):
            if fullname == "packages" or fullname.startswith("packages."):
                if fullname not in bindings:
                    raise ImportError("Unbound repository import: " + fullname)
                source = bindings[fullname]
                entry = manifest["inputs"][manifest["imports"][fullname]]
                if digest(source) != entry["sha256"]:
                    raise ImportError("Repository import changed: " + fullname)
                return importlib.util.spec_from_file_location(
                    fullname, source,
                    submodule_search_locations=[] if source.name == "__init__.py" else None)

    # No repository path is added to sys.path; the finder is the only package door.
    sys.meta_path.insert(0, BoundedImports())
    names = manifest["suites"][args.suite]
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in names)
    with (output / "tests.txt").open("x") as stream:
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    runtime = {}
    for name, module in tuple(sys.modules.items()):
        filename = getattr(module, "__file__", None)
        if not filename:
            continue
        actual = Path(filename).resolve()
        if actual.is_relative_to(ROOT) and actual != Path(__file__).resolve():
            if name not in bindings or actual != bindings[name]:
                raise RuntimeError("Unbound loaded repository module: " + name)
            runtime[name] = {"path": str(actual.relative_to(ROOT)), "sha256": digest(actual)}
    record = {"tests_run": result.testsRun, "failures": len(result.failures),
              "errors": len(result.errors), "skipped": len(result.skipped),
              "successful": result.wasSuccessful() and not result.skipped,
              "selected_tests": names, "loaded_modules": runtime,
              "python": sys.version, "transport": "FastAPI TestClient ASGI; real PostgreSQL"}
    (output / "child-results.json").write_text(json.dumps(record, indent=2) + "\n")
    return 0 if record["successful"] and result.testsRun == len(names) else 1


def parent(args):
    manifest = inputs()
    manifest_hash = digest(MANIFEST)
    output = HERE / args.run
    output.mkdir(exist_ok=False)
    (output / "inputs.json").write_text(json.dumps(manifest, indent=2) + "\n")
    name = f"spine-member-record-pg-{args.worker}"
    label = "member-record-" + str(uuid4())
    port = 5501 + args.worker
    started = time.monotonic()
    deadline = started + 180
    may_own = False
    record = {"worker": args.worker, "container": name, "label": label, "image": IMAGE,
              "suite": args.suite, "successful": False,
              "schema": "Inherited historical130 + member SQL + predecessor role/witness + explicit own-record grants/audit-fault fixture; not current migrations",
              "role_scope": "member_report_candidate inherits spine_app; not a read-only-role boundary",
              "notice_evidence": "Direct canonical synthetic read fixtures; not run_send or real ingestion qualification",
              "database_binding": "127.0.0.1:" + str(port), "public_http_listener": False}

    def docker(*command, data=None, timeout=30, cleanup=False, check=True):
        remaining = 30 if cleanup else deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("Fixture exceeded its 180-second wall budget")
        return subprocess.run(["docker", *command], input=data, text=True,
                              capture_output=True, check=check, timeout=min(timeout, remaining))

    def present(cleanup=False):
        return name in docker("ps", "-a", "--format", "{{.Names}}", cleanup=cleanup).stdout.splitlines()

    try:
        if present():
            raise RuntimeError("Assigned worker already exists; refusing to touch it")
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", port))
        if docker("image", "inspect", IMAGE, "--format", "{{.Id}}").stdout.strip() != IMAGE:
            raise RuntimeError("The exact approved image is not cached")
        may_own = True  # Cleanup still checks the unique label after an uncertain create.
        docker("run", "-d", "--pull=never", "--name", name,
               "--label", "libration.candidate=" + label, "--memory=1g", "--cpus=2",
               "--pids-limit=256", "-e", "POSTGRES_PASSWORD=test",
               "-p", f"127.0.0.1:{port}:5432", IMAGE)
        readiness = time.monotonic() + 30
        while time.monotonic() < readiness:
            ready = docker("exec", name, "pg_isready", "-h", "127.0.0.1", "-U", "postgres",
                           timeout=3, check=False)
            if ready.returncode == 0:
                break
            time.sleep(0.2)
        else:
            raise TimeoutError("Owned fictional PostgreSQL did not become ready")
        applied = []
        for key in manifest["sql_order"]:
            entry = manifest["inputs"][key]
            sql = (ROOT / entry["path"]).read_text()
            docker("exec", "-i", name, "psql", "-X", "-U", "postgres", "-v", "ON_ERROR_STOP=1", "-q",
                   data=sql, timeout=30)
            applied.append(key)
        record["applied_sql"] = applied
        admin = f"postgresql://postgres:test@127.0.0.1:{port}/postgres?connect_timeout=3"
        app = f"postgresql://member_report_candidate:test@127.0.0.1:{port}/postgres?connect_timeout=3"
        child_env = {"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "LANG": "en_US.UTF-8",
                     "PYTHONDONTWRITEBYTECODE": "1", "PYTHONNOUSERSITE": "1", "PYTHONUNBUFFERED": "1",
                     "MEMBER_RECORD_ADMIN_DSN": admin, "MEMBER_RECORD_APP_DSN": app,
                     "SPINE_DATABASE_URL": app, "SPINE_SESSION_SECRET": "fictional-session-key-only"}
        with (output / "child-terminal.txt").open("x") as stream:
            process = subprocess.Popen([str(PYTHON), str(Path(__file__)), "--child",
                                        "--worker", str(args.worker), "--run", args.run,
                                        "--suite", args.suite], cwd=HERE, env=child_env,
                                       stdout=stream, stderr=subprocess.STDOUT,
                                       start_new_session=True)
            record["child_pid"] = process.pid
            try:
                child_exit = process.wait(timeout=min(90, max(0.1, deadline - time.monotonic())))
            finally:
                # Only this newly started child owns this process-group id.
                # On interruption/deadline, terminate that live group and reap
                # the child before attempting its database cleanup.
                if process.poll() is None:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait(timeout=5)
                record["child_process_terminated"] = process.poll() is not None
        record["child_exit_code"] = child_exit
        if (output / "child-results.json").is_file():
            child_record = json.loads((output / "child-results.json").read_text())
            record["tests"] = {k: child_record[k] for k in
                               ("tests_run", "failures", "errors", "skipped", "successful")}
            record["successful"] = child_exit == 0 and child_record["successful"]
    except BaseException as exc:
        record["run_error"] = type(exc).__name__
        record["error_detail"] = str(exc)
    finally:
        drift = [key for key, entry in manifest["inputs"].items()
                 if not unchanged(ROOT / entry["path"], entry["sha256"])]
        if not unchanged(Path(__file__), manifest["harness_sha256"]):
            drift.append("run.py")
        if not unchanged(MANIFEST, manifest_hash):
            drift.append("assembly-baseline-runtime-sources.json")
        record["input_changes"] = drift
        record["owned_worker_absent"] = not may_own
        try:
            if may_own:
                if present(cleanup=True):
                    actual = docker("inspect", "--format", "{{index .Config.Labels \"libration.candidate\"}}",
                                    name, cleanup=True).stdout.strip()
                    if actual != label:
                        raise RuntimeError("Worker ownership changed; refusing removal")
                    docker("rm", "-f", "-v", name, cleanup=True)
                record["owned_worker_absent"] = not present(cleanup=True)
        except BaseException as exc:
            record["cleanup_error"] = type(exc).__name__ + ": " + str(exc)
        record["seconds"] = time.monotonic() - started
        record["successful"] = bool(record["successful"] and not drift and record["owned_worker_absent"])
        (output / "results.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps({k: record[k] for k in ("successful", "suite", "seconds", "input_changes", "owned_worker_absent")}))
    return 0 if record["successful"] else 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker", type=int, required=True)
    parser.add_argument("--run", required=True)
    parser.add_argument("--suite", choices=("ordinary", "cursor-boundaries", "all"), required=True)
    parser.add_argument("--child", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker != 4324 or not args.run.isascii() or not args.run.isalnum():
        raise SystemExit("A root-assigned worker and simple run name are required")
    return child(args) if args.child else parent(args)


if __name__ == "__main__":
    raise SystemExit(main())
