"""Finite, reviewed-only runtime: an explicitly assigned local fictional worker.

No repository scanner, db_util, full app import, external provider, image pull,
volume mount, or existing database. Source hashes bind every repository import.
Invoke only after the orchestrator reads this file and assigns --worker.
"""
import argparse
import hashlib
import importlib.abc
import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
IMAGE = "sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker", type=int, required=True)
    parser.add_argument("--run", required=True)
    args = parser.parse_args()
    if not (4000 <= args.worker <= 5000) or not args.run.isalnum():
        raise SystemExit("A reviewed worker and simple run name are required.")
    output = HERE / args.run
    output.mkdir(exist_ok=False)
    sources = json.loads((HERE / "sources.json").read_text())
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    manifest_digest = digest(HERE / "sources.json")
    for entry in sources["inputs"].values():
        assert digest(ROOT / entry["path"]) == entry["sha256"], entry["path"]
    assert digest(HERE / "run.py") == sources["harness_sha256"]
    (output / "inputs.json").write_text(json.dumps(sources, indent=2) + "\n")
    for name in tuple(os.environ):
        if name.startswith("SPINE_") or name.startswith("MEMBER_TEST_"):
            del os.environ[name]
    name = f"spine-member-candidate-{args.worker}"
    label = f"member-session-foundation-20260915-{args.worker}"
    port = 5501 + args.worker
    admin = f"postgresql://postgres:test@127.0.0.1:{port}/postgres"
    os.environ.update({"SPINE_TENANT_ID": "00000000-0000-4000-8000-000000000001",
                       "SPINE_DATABASE_URL": f"postgresql://member_candidate:test@127.0.0.1:{port}/postgres",
                       "MEMBER_TEST_ADMIN_DSN": admin,
                       "SPINE_SESSION_SECRET": "fictional-operator-test-key-only"})
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(ROOT))
    bindings = {key: ROOT / entry["path"] for key, entry in sources["inputs"].items()
                if key == "packages" or key.startswith("packages.")}

    class BoundedImports(importlib.abc.MetaPathFinder):
        def find_spec(self, fullname, path=None, target=None):
            if fullname == "packages" or fullname.startswith("packages."):
                if fullname not in bindings:
                    raise ImportError("Unbound repository import: " + fullname)
                candidate = bindings[fullname]
                return importlib.util.spec_from_file_location(
                    fullname, candidate,
                    submodule_search_locations=[] if candidate.name == "__init__.py" else None)

    sys.meta_path.insert(0, BoundedImports())

    def docker(*command, data=None, timeout=30):
        return subprocess.run(["docker", *command], input=data, text=True,
                              capture_output=True, check=True, timeout=timeout)

    def present():
        return name in docker("ps", "-a", "--format", "{{.Names}}").stdout.splitlines()

    owned = False
    results = {"worker": args.worker, "container": name, "image": IMAGE,
               "scope": "0001 + 0092 + unnumbered member candidate; ordinary regression only"}
    try:
        assert not present(), "Worker already exists; refusing to touch it"
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", port))
        assert docker("image", "inspect", IMAGE, "--format", "{{.Id}}").stdout.strip() == IMAGE
        docker("run", "-d", "--pull=never", "--name", name,
               "--label", "libration.candidate=" + label, "--memory=768m", "--cpus=1",
               "--pids-limit=128", "-e", "POSTGRES_PASSWORD=test",
               "-p", f"127.0.0.1:{port}:5432", IMAGE)
        owned = True
        for _ in range(30):
            ready = subprocess.run(["docker", "exec", name, "pg_isready", "-U", "postgres"],
                                   capture_output=True, timeout=5)
            if ready.returncode == 0:
                break
            time.sleep(1)
        else:
            raise RuntimeError("Fictional PostgreSQL did not become ready")
        for key in ("migration_zero", "operator_directory", "candidate_sql", "fixture_sql"):
            sql = ROOT / sources["inputs"][key]["path"]
            docker("exec", "-i", name, "psql", "-U", "postgres", "-v", "ON_ERROR_STOP=1", "-q",
                   data=sql.read_text())
        path = ROOT / sources["inputs"]["tests"]["path"]
        spec = importlib.util.spec_from_file_location("prospective_member_tests", path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        suite = unittest.defaultTestLoader.loadTestsFromModule(module)
        with (output / "tests.txt").open("x") as stream:
            result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
        results.update({"tests_run": result.testsRun, "failures": len(result.failures),
                        "errors": len(result.errors), "skipped": len(result.skipped),
                        "successful": result.wasSuccessful()})
        runtime = {}
        for module_name, loaded in tuple(sys.modules.items()):
            if module_name == "packages" or module_name.startswith("packages."):
                actual = Path(loaded.__file__).resolve()
                assert module_name in bindings and actual == bindings[module_name].resolve()
                runtime[module_name] = {"path": str(actual.relative_to(ROOT)), "sha256": digest(actual)}
        (output / "runtime-sources.json").write_text(json.dumps(runtime, indent=2) + "\n")
    except BaseException as exc:
        results["run_error"] = type(exc).__name__
        raise
    finally:
        drift = [entry["path"] for entry in sources["inputs"].values()
                 if digest(ROOT / entry["path"]) != entry["sha256"]]
        if digest(HERE / "run.py") != sources["harness_sha256"]:
            drift.append("run.py")
        if digest(HERE / "sources.json") != manifest_digest:
            drift.append("sources.json")
        results["source_stable"] = not drift
        results["source_drift"] = drift
        if drift:
            results["successful"] = False
        if owned:
            actual = docker("inspect", "--format", "{{index .Config.Labels \"libration.candidate\"}}", name).stdout.strip()
            assert actual == label, "Ownership label changed; refusing removal"
            docker("rm", "-f", "-v", name)
            results["owned_worker_removed"] = not present()
        (output / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results))
    return 0 if results["successful"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
