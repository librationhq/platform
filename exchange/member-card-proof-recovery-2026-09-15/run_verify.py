"""Finite, no-service proof verifier rehearsal. No DB, network or installation."""
from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest

sys.dont_write_bytecode = True
BASE = Path(__file__).resolve().parent
REPO = BASE.parent.parent
MANIFEST_SHA = "4c7da7b0478ae49b06ccfd443f906388aef5d2c7c56b0a1e4ab45fad5689bbdd"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def hashes(files):
    return {entry["path"]: hashlib.sha256(Path(entry["path"]).read_bytes()).hexdigest()
            for entry in files}


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in {"baseline", "candidate"}:
        raise SystemExit("usage: run.py baseline|candidate NEW_OUTPUT_DIRECTORY_NAME")
    mode, output_name = sys.argv[1:]
    if not output_name or Path(output_name).name != output_name or output_name in {".", ".."}:
        raise SystemExit("output must be a new directory immediately inside this packet")
    raw = (BASE / "RUNTIME-SOURCES.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != MANIFEST_SHA:
        raise SystemExit("runtime manifest drift")
    files = json.loads(raw)["files"]
    before = hashes(files)
    if any(before[e["path"]] != e["sha256"] for e in files):
        raise SystemExit("bound source or executable drift")
    output = BASE / output_name
    output.mkdir()
    started = time.monotonic()
    result = {"mode": mode, "scope": "independent verifier, actual local TSA; no database or service",
              "manifest_sha256": MANIFEST_SHA,
              "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "before": before, "success": False}
    stream = io.StringIO()
    scratch = tempfile.TemporaryDirectory(prefix="proof-runtime-", dir=output)
    scratch_path = Path(scratch.name)
    try:
        # This process has no need for the user's environment or OpenSSL config.
        os.environ.clear()
        os.environ.update(PATH="/opt/homebrew/bin:/usr/bin:/bin", LANG="C",
                          OPENSSL_CONF="/dev/null", TMPDIR=str(scratch_path))
        subject = (REPO / "exchange/member-system-proof-preparation-2026-09-15/candidate01/inputs/packages/spine/proof/verify.py" if mode == "baseline" else
                   BASE / "candidate01/verify.py")
        verifier = load("qualified_subject", subject)
        suite_module = load("independent_contract_tests", REPO / "exchange/member-system-proof-preparation-2026-09-15/review-one/test_tenant_head_independent.py")
        suite_module.configure(verify_export=verifier.verify_export,
                               openssl_path="/opt/homebrew/bin/openssl", scratch_root=str(scratch_path))
        card_module = load("card_verifier_contracts", BASE / "verifier-tests/card_verifier_contracts.py")
        card_module.configure(verify_export=verifier.verify_export,
                              openssl_path="/opt/homebrew/bin/openssl", scratch_root=str(scratch_path))
        suite = unittest.TestSuite([
            unittest.defaultTestLoader.loadTestsFromModule(suite_module),
            unittest.defaultTestLoader.loadTestsFromModule(card_module)])
        verdict = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
        result.update(tests_run=verdict.testsRun, failures=len(verdict.failures),
                      errors=len(verdict.errors), skipped=len(verdict.skipped),
                      tests_successful=verdict.wasSuccessful())
    except BaseException as exc:
        result["runtime_error"] = type(exc).__name__
        raise
    finally:
        try:
            after = hashes(files)
            result["drift"] = [path for path, value in before.items() if after[path] != value]
            result["final_hashes_complete"] = True
        except BaseException as exc:
            result.update(final_hashes_complete=False, final_hash_error=type(exc).__name__)
        finally:
            try:
                scratch.cleanup()
            finally:
                result["scratch_removed"] = not scratch_path.exists()
                result["elapsed_seconds"] = time.monotonic() - started
                result["success"] = bool(result.get("tests_successful")
                    and result.get("final_hashes_complete") and not result.get("drift")
                    and result["scratch_removed"] and "runtime_error" not in result)
                (output / "tests.txt").write_text(stream.getvalue())
                (output / "RESULTS.json").write_text(json.dumps(result, indent=2) + "\n")
                print(json.dumps({k: v for k, v in result.items() if k != "before"}))
    return 0 if result["success"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
