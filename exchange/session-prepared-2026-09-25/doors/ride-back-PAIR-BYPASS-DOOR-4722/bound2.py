import json, subprocess, hashlib, sys
WT = sys.argv[1]
base, tip = "6d4a0260", "5e1e4c4f"
def git(*a):
    return subprocess.run(["git", "-C", WT, *a], capture_output=True)
tipc = json.loads(git("show", f"{tip}:tools/stranger_sources.json").stdout)
basec = json.loads(git("show", f"{base}:tools/stranger_sources.json").stdout)
print("files", len(tipc["files"]))
for p, d in tipc["files"].items():
    rc = git("diff", "--quiet", base, tip, "--", p).returncode
    h = hashlib.sha256(git("show", f"{tip}:{p}").stdout).hexdigest()
    print(f"{rc} {'EQ' if h == d else 'NE'} base_digest_same={basec['files'][p] == d} {p}")
print("contract diff rc", git("diff", "--quiet", base, tip, "--", "tools/stranger_sources.json").returncode)
print("reviewed_base same", basec["reviewed_base"] == tipc["reviewed_base"], "required_ids same", basec["required_ids"] == tipc["required_ids"], len(tipc["required_ids"]))
print("keys same", list(basec) == list(tipc), "file order same", list(basec["files"]) == list(tipc["files"]))
moved = [p for p in tipc["files"] if basec["files"][p] != tipc["files"][p]]
print("moved digests", moved)
