"""Capture only the brief's exact clean unittest command; no fallback."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import subprocess
import time

W = Path("/Users/deepankerseth/.codex/worktrees/qg1-session-guard/Libration AI Platform")
E = W / "exchange/qg1-session-repair-2026-10-02"
manifest = json.loads((E / "frozen-inputs.json").read_text())
for relative, expected in manifest["sources"].items():
    actual = hashlib.sha256((W / relative).read_bytes()).hexdigest()
    if actual != expected:
        raise SystemExit("Frozen source identity drift: " + relative)
if hashlib.sha256(Path(__file__).read_bytes()).hexdigest() != manifest["capture_sha256"]:
    raise SystemExit("Frozen capture identity drift")
output = E / "repaired-run.json"
if output.exists():
    raise SystemExit("Repaired-run evidence already exists; refusing repeat")
start = datetime.now(timezone.utc).isoformat()
clock = time.monotonic()
try:
    run = subprocess.run(manifest["argv"], cwd=str(W), env=manifest["child_env"],
                         capture_output=True, text=True, timeout=240)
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
               "argv": manifest["argv"], "cwd": str(W),
               "child_env": manifest["child_env"],
               "frozen_manifest_sha256": hashlib.sha256((E / "frozen-inputs.json").read_bytes()).hexdigest()})
output.write_text(json.dumps(result, indent=2, ensure_ascii=True) + "\n")
print(json.dumps({k: result[k] for k in ("exit_code", "timed_out", "utc_start", "utc_end", "monotonic_seconds")}, indent=2))
raise SystemExit(result["exit_code"])
