*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

#!/usr/bin/env python3
"""Root integration of doored cure branches into the active product checkout W2 —
local commits only, no push, no pull request.

Refusals, in order: W2 must be clean at the pinned base; every branch tip must equal
the sha its door signed (a moved tip is a refusal, never a re-read); every cherry-pick
must apply without conflict (a conflict aborts and leaves W2 exactly as found). Then the
derived ARCHITECTURE_MAP.md is regenerated with the repository's own tool, `--check`
must exit 0, and the regeneration is committed as its own record with the message file
given. Every step prints the sha it produced; the receipt is written beside this script.

Usage: integrate-cures.py <releases.json> <map-commit-message-file> <receipt.json>
  releases.json: {"base": "<sha>", "branches": [["<branch>", "<doored tip sha>"], ...],
                  "skip": ["<sha of a commit that changes ONLY ARCHITECTURE_MAP.md>", ...]}
A skipped commit is refused unless its whole numstat is the derived map: parallel branches
each regenerate the map from their own base, those commits collide, and the map is
regenerated here from the integrated tree instead (v2, 2026-09-30).
"""
import json, os, subprocess, sys, pathlib
from datetime import datetime, timezone

# The target is W2 unless INTEGRATE_TARGET names a scratch worktree for a dry run (v3, 2026-09-30).
W2 = os.environ.get("INTEGRATE_TARGET", "~/.codex/worktrees/platform-landing/Libration AI Platform")
release = json.loads(pathlib.Path(sys.argv[1]).read_text())
msg_file = pathlib.Path(sys.argv[2]); receipt_path = pathlib.Path(sys.argv[3])
BASE = release["base"]; SKIP = set(release.get("skip", [])); stamp = lambda: datetime.now(timezone.utc).isoformat()

def git(*args, check=True):
    return subprocess.run(["git", "-C", W2, *args], capture_output=True, text=True, check=check)

receipt = {"started": stamp(), "base": BASE, "picked": [], "map": None}
head = git("rev-parse", "HEAD").stdout.strip()
assert head == BASE, f"REFUSE: W2 HEAD {head} != base {BASE}"
assert not git("status", "--porcelain", "--untracked-files=all").stdout.strip(), "REFUSE: W2 tree dirty"
# "ff": [branch, doored tip] — a LINEAR stack on the base is integrated by fast-forward, so the shas the
# doors signed are the shas integrated; refused unless the base is an ancestor of the tip (v3).
if release.get("ff"):
    branch, tip = release["ff"]
    actual = git("rev-parse", branch).stdout.strip()
    assert actual == tip, f"REFUSE: {branch} is at {actual}, the door signed {tip}"
    assert git("merge-base", "--is-ancestor", BASE, tip, check=False).returncode == 0, f"REFUSE: {BASE} is not an ancestor of {tip}"
    assert not git("rev-list", "--merges", f"{BASE}..{tip}").stdout.strip(), "REFUSE: the stack contains a merge commit"
    stack = git("rev-list", "--reverse", f"{BASE}..{tip}").stdout.split()
    git("merge", "--ff-only", tip)
    assert git("rev-parse", "HEAD").stdout.strip() == tip, "fast-forward did not land on the doored tip"
    for c in stack:
        receipt["picked"].append({"branch": branch, "source": c, "integrated": c, "fast_forward": True,
                                  "subject": git("log", "-1", "--format=%s", c).stdout.strip()})
        print(f"fast-forwarded {c[:12]} ({branch})")
for branch, tip in release.get("branches", []):
    actual = git("rev-parse", branch).stdout.strip()
    assert actual == tip, f"REFUSE: {branch} is at {actual}, the door signed {tip}"
    commits = git("rev-list", "--reverse", f"{BASE}..{tip}").stdout.split()
    assert commits, f"REFUSE: {branch} has no commits over the base"
    for c in commits:
        if c in SKIP:
            names = git("show", "--numstat", "--format=", c).stdout.split()[2::3]
            assert names == ["ARCHITECTURE_MAP.md"], f"REFUSE: skipped commit {c} changes {names}, not the derived map alone"
            receipt["picked"].append({"branch": branch, "source": c, "integrated": None, "skipped": "derived map; regenerated below",
                                      "subject": git("log", "-1", "--format=%s", c).stdout.strip()})
            print(f"skipped {c[:12]} ({branch}): the derived map, regenerated after the picks")
            continue
        r = git("cherry-pick", c, check=False)
        if r.returncode:
            print(r.stdout, r.stderr, file=sys.stderr)
            git("cherry-pick", "--abort", check=False)
            receipt.update({"refused": f"cherry-pick of {c} from {branch} conflicted; aborted", "completed": stamp()})
            receipt_path.write_text(json.dumps(receipt, indent=2) + "\n"); sys.exit(2)
        new = git("rev-parse", "HEAD").stdout.strip()
        receipt["picked"].append({"branch": branch, "source": c, "integrated": new,
                                  "subject": git("log", "-1", "--format=%s", new).stdout.strip()})
        print(f"picked {c[:12]} ({branch}) -> {new}")
assert not git("status", "--porcelain", "--untracked-files=all").stdout.strip(), "tree dirty after picks"

# The derived map: regenerate with the tree's own tool, check, commit as its own record.
before = subprocess.run(["python3", "tools/archmap.py", "--check"], cwd=W2, capture_output=True, text=True)
gen = subprocess.run(["python3", "tools/archmap.py"], cwd=W2, capture_output=True, text=True, check=True)
pathlib.Path(W2, "ARCHITECTURE_MAP.md").write_text(gen.stdout)
after = subprocess.run(["python3", "tools/archmap.py", "--check"], cwd=W2, capture_output=True, text=True)
assert after.returncode == 0, f"archmap --check still refuses after regeneration:\n{after.stdout}{after.stderr}"
numstat = git("diff", "--numstat").stdout.strip()
if numstat:
    git("add", "ARCHITECTURE_MAP.md")
    git("commit", "-q", "-F", str(msg_file))
    receipt["map"] = {"check_before": before.returncode, "check_before_lines": before.stdout.strip().splitlines()[:3],
                      "numstat": numstat, "commit": git("rev-parse", "HEAD").stdout.strip(), "check_after": after.returncode}
    print("map regenerated and committed:", receipt["map"]["commit"])
else:
    receipt["map"] = {"check_before": before.returncode, "numstat": "", "commit": None, "check_after": after.returncode}
    print("map unchanged; nothing to commit")
assert not git("status", "--porcelain", "--untracked-files=all").stdout.strip(), "tree dirty at end"
receipt.update({"head": git("rev-parse", "HEAD").stdout.strip(), "tree": git("rev-parse", "HEAD^{tree}").stdout.strip(),
                "upstream": git("rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}", check=False).stderr.strip() or "configured",
                "completed": stamp()})
receipt_path.write_text(json.dumps(receipt, indent=2) + "\n")
print(json.dumps(receipt, indent=2))
