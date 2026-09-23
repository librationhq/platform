"""Finite file-binding check; imports no application or runtime harness."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BACKEND = HERE.parent / "backend"
digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()

manifest = json.loads((BACKEND / "sources.json").read_text())
captured = json.loads((BACKEND / "run02/inputs.json").read_text())
runtime = json.loads((BACKEND / "run02/runtime-sources.json").read_text())
result = {
    "input_entries": len(manifest["inputs"]),
    "source_drift": [
        name for name, entry in manifest["inputs"].items()
        if digest(ROOT / entry["path"]) != entry["sha256"]
    ],
    "captured_manifest_equal": captured == manifest,
    "harness_matches": digest(BACKEND / "run.py") == manifest["harness_sha256"],
    "runtime_entries": len(runtime),
    "runtime_binding_drift": [
        name for name, entry in runtime.items()
        if entry != manifest["inputs"].get(name)
    ],
    "sources_manifest_sha256": digest(BACKEND / "sources.json"),
    "results_sha256": digest(BACKEND / "run02/results.json"),
    "tests_log_sha256": digest(BACKEND / "run02/tests.txt"),
}
print(json.dumps(result, indent=2))
raise SystemExit(0 if not result["source_drift"]
                 and result["captured_manifest_equal"]
                 and result["harness_matches"]
                 and not result["runtime_binding_drift"] else 1)
