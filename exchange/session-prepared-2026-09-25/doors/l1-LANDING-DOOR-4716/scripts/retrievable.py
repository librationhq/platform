import subprocess, re, sys, json
WT, INV, LSR = sys.argv[1], sys.argv[2], sys.argv[3]
HEAD = "1fa2dde9a10c098befbaa2ecd1abc0e25f7d7ca3"
refs = {}
for l in open(LSR):
    sha, ref = l.split()
    if ref.startswith("refs/heads/"): refs[ref[11:]] = sha
def rc(*a): return subprocess.run(["git", "-C", WT, *a], capture_output=True).returncode
def full(s): return subprocess.run(["git", "-C", WT, "rev-parse", "--verify", s + "^{commit}"], capture_output=True).stdout.decode().strip()
msg = subprocess.run(["git", "-C", WT, "log", "-1", "--format=%B", HEAD], capture_output=True).stdout.decode()
named = re.search(r"Backup refs, pushed before the cut.*?remote ref: (.*?)\.\n", msg, re.S).group(1).split(", ")
print("backup refs named in message:", len(named))
missing = [b for b in named if b not in refs]
print("named but absent on remote:", missing)
codex = {k: v for k, v in refs.items() if k.startswith("codex/")}
print("codex/* refs on remote:", len(codex), "not named in message:", sorted(set(codex) - set(named)))
signed = "989a8d42 37b4be3a 891cf747 c94da155 4aca8539 8ea5a6f8 dbbe5a29 6fffab7b 25dc69f7 3314aa48 82dce495 df20d00c 5a89646f cb37bcd2 ae19132e 43456879 e956e6be 1296b7a7 b2abf8b4 67b51cf5 7eb61363 f72717b4 4189f050 cc50e961 543f302c 95f65585 3a1c4021 dedb9b23 0ae84714 6fffab7b".split()
inv = json.load(open(INV))["units"][:20]
picks = [p for u in inv for p in u["picks"]]
# maker commits named in the message's manifest rows
mk = set(re.findall(r"at the maker commit `([0-9a-f]{8})`", msg))
def where(s):
    f = full(s)
    if not f: return None
    return [r for r, t in refs.items() if (r.startswith("codex/") or r == "main") and rc("merge-base", "--is-ancestor", f, t) == 0]
for label, group in (("door-signed/named shas", sorted(set(signed))), ("inventory picks", picks), ("manifest maker commits", sorted(mk))):
    miss = []
    for s in group:
        w = where(s)
        if not w: miss.append(s[:8])
    print(label, len(set(group)), "not an ancestor of any remote codex/* ref:", miss)
