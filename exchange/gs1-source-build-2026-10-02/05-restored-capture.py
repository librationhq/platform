"""One frozen GS-1 unittest capture; exclusive output, no fallback."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import subprocess
import time

G = Path("/Users/deepankerseth/Work/.libration-platform-worktrees/gs1-grave-stems-witness-4814")
E = G / "exchange/gs1-source-build-2026-10-02"
inputs = E / "05-restored-manifest.json"
manifest_bytes = inputs.read_bytes()
manifest = json.loads(manifest_bytes)
for relative, identity in manifest["sources"].items():
    data = (G / relative).read_bytes()
    if len(data) != identity["bytes"] or hashlib.sha256(data).hexdigest() != identity["sha256"]:
        raise SystemExit("Frozen source identity drift: " + relative)
if hashlib.sha256(Path(__file__).read_bytes()).hexdigest() != manifest["capture_sha256"]:
    raise SystemExit("Frozen capture identity drift")
output = E / "05-restored-result.json"
with output.open("x", encoding="utf-8") as evidence:
    start = datetime.now(timezone.utc).isoformat()
    clock = time.monotonic()
    try:
        run = subprocess.run(manifest["argv"], cwd=manifest["cwd"],
                             env=manifest["child_env"], capture_output=True,
                             text=True, timeout=240)
        result = {"exit_code": run.returncode, "timed_out": False,
                  "stdout": run.stdout, "stderr": run.stderr}
    except subprocess.TimeoutExpired as exc:
        def text(value):
            return value.decode("utf-8", "replace") if isinstance(value, bytes) else (value or "")
        result = {"exit_code": 124, "timed_out": True,
                  "stdout": text(exc.stdout), "stderr": text(exc.stderr)}
    result.update({"utc_start": start,
                   "utc_end": datetime.now(timezone.utc).isoformat(),
                   "monotonic_seconds": time.monotonic() - clock,
                   "argv": manifest["argv"], "cwd": manifest["cwd"],
                   "child_env": manifest["child_env"],
                   "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest()})
    evidence.write(json.dumps(result, indent=2, ensure_ascii=True) + "\n")
print(json.dumps({key: result[key] for key in ("exit_code", "timed_out", "utc_start", "utc_end", "monotonic_seconds")}, indent=2))
raise SystemExit(result["exit_code"])
