"""Ruling 123's reproduction: tools/stranger.py::check_source(root=...) over
roots assembled OUTSIDE the worktree from git objects (nothing in any tree is
edited). Imported from the scratch worktree at the tip."""
import json, subprocess, sys, tempfile
from pathlib import Path
W = sys.argv[1]
sys.path.insert(0, W)
from tools import stranger
from packages.spine.tests import stranger_capture as capture
def blob(rev, path):
    return subprocess.run(["git", "-C", W, "show", f"{rev}:{path}"],
                          capture_output=True, check=True).stdout
tipc = json.loads(blob("6d4a0260", "tools/stranger_sources.json"))
J1 = "packages/spine/tests/test_journey_1_member_reports.py"
def root(contract_rev, files_rev, override=None):
    d = Path(tempfile.mkdtemp(dir=sys.argv[2]))
    for name in list(tipc["files"]) + ["tools/stranger_sources.json"]:
        rev = contract_rev if name == "tools/stranger_sources.json" else files_rev
        if override and name in override:
            rev = override[name]
        p = d / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(blob(rev, name))
    return d
cases = [
  ("tip contract, tip files", "6d4a0260", "6d4a0260", None),
  ("origin/main contract, tip files", "origin/main", "6d4a0260", None),
  ("base 923b9b40 contract, tip files", "923b9b40", "6d4a0260", None),
  ("tip contract, tip files but base's journey-1", "6d4a0260", "6d4a0260", {J1: "923b9b40"}),
  ("base contract, base files (control)", "923b9b40", "923b9b40", None),
]
for label, c, f, o in cases:
    try:
        got = stranger.check_source(root=root(c, f, o))
        print(f"{label}: PASS — {len(got['files'])} files, required_ids {len(got['required_ids'])}")
    except capture.Refused as exc:
        print(f"{label}: REFUSED — {exc}")
