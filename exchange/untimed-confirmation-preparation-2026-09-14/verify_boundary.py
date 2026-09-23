"""Read-only finite source verification; output only in this packet directory."""
import sys
sys.dont_write_bytecode = True
import hashlib
import json
import pathlib
import subprocess
from datetime import datetime, timezone

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

source_names = {
    *(f"web/src/console/{n}.tsx" for n in (
        "CaseRoom", "ConsoleShell", "Dispatch", "Escalations", "Holds", "Quarantine")),
    "design/console/DESIGN.md", "ARCHITECTURE.md",
    "packages/spine/tests/test_console_design.py",
    "packages/spine/tests/test_reason_visible.py",
    "web/src/console/console-tokens.css", "web/src/console/console-shell.css",
    "web/src/console/reason.ts", "web/src/console/lexicon.ts",
    "web/package.json", "web/vitest.config.ts",
}
frozen_names = {
    "db/migrations/0124_the_review_opening_stays_private.sql",
    "evidence/briefs/approval-review-2026-09-14.md",
    *(f"evidence/captures/approval-review-{n}-2026-09-14.txt"
      for n in ("privacy-red", "red", "ui-red")),
    "evidence/doors/approval-review-design-2026-09-14.md",
    "packages/spine/api/console_api.py", "packages/spine/approval_lock.py",
    "packages/spine/criteria/people.py", "packages/spine/notify/approval_review.py",
    "packages/spine/notify/compose.py",
    *(f"packages/spine/tests/test_{n}.py" for n in (
        "approval_review", "console_approve", "console_reject", "full_loop_rehearsal",
        "living_loop", "notify_compose", "reason_visible")),
    "web/src/console/ApprovalReview.test.tsx", "web/src/console/CaseRoom.test.tsx",
    "web/src/console/CaseRoom.tsx",
}
inventory = json.loads((HERE / "inventory.json").read_text())["sources"]
frozen_path = pathlib.Path("/Users/deepankerseth/Work/libration-campaign/approval-integrity-2026-09-14/code-review-two-cure-manifest-final.json")
frozen = json.loads(frozen_path.read_text())["submitted_files"]
assert set(inventory) == source_names
assert set(frozen) == frozen_names
def unchanged(names, baseline):
    return {name: sha(ROOT / name) == baseline[name] for name in sorted(names)}
def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()
primary = pathlib.Path("/Users/deepankerseth/Work/Libration AI Platform")
result = {
    "measured_at_utc": datetime.now(timezone.utc).isoformat(),
    "instrument": "hashlib on explicit allowlists; read-only git",
    "sources_unchanged": unchanged(source_names, inventory),
    "frozen_manifest": str(frozen_path),
    "frozen_submitted_21_unchanged": unchanged(frozen_names, frozen),
    "primary": {"branch": git(primary, "branch", "--show-current"),
                "head": git(primary, "rev-parse", "HEAD"),
                "porcelain": git(primary, "status", "--porcelain")},
    "worktree_head": git(ROOT, "rev-parse", "HEAD"),
    "limits": "No parked package, secret, protected lane or vault content inspected. Not runtime, full-oracle, conformance or landing evidence.",
}
assert all(result["sources_unchanged"].values())
assert all(result["frozen_submitted_21_unchanged"].values())
(HERE / "boundary-verification.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, indent=2))
