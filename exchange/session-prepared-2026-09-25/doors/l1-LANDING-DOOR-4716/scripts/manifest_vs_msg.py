import subprocess, re, sys, json
WT, INV = sys.argv[1], sys.argv[2]
BASE, PH, HEAD = "6192c2f387c141a850ca3008d9726615b879fdcc", "e94eab45ff480e524376188650a68f1fc332e17a", "1fa2dde9a10c098befbaa2ecd1abc0e25f7d7ca3"
def out(*a): return subprocess.run(["git", "-C", WT, *a], capture_output=True, check=True).stdout
msg = out("log", "-1", "--format=%B", HEAD).decode()
rows = re.findall(r"^- `([^`]+)` — (.*)$", msg, re.M)
print("manifest rows in message:", len(rows))
inv = json.load(open(INV))["units"][:20]
picks = [p for u in inv for p in u["picks"]]
carried = out("rev-list", "--reverse", BASE + ".." + PH).decode().split()
touch = {}
for p, c in zip(picks, carried):
    for f in out("diff", "--name-only", "--no-renames", p + "^", p).decode().split():
        touch.setdefault(f, []).append((p, c))
bad = []
for f, rest in rows:
    m = re.match(r"blob `([0-9a-f]{12})` at the maker commit `([0-9a-f]{8})` .*?, `([0-9a-f]{12})` at the landing head \((.*)\)$", rest)
    if f == "ARCHITECTURE_MAP.md":
        mm = re.search(r"maker commit `([0-9a-f]{8})`", rest); last = touch[f][-1][0][:8]
        if mm.group(1) != last: bad.append((f, "map maker", mm.group(1), last))
        continue
    if not m: bad.append((f, "unparsed", rest[:80])); continue
    bm, mk, bh, kind = m.groups()
    p, c = touch[f][-1]
    rbm = out("rev-parse", "%s:%s" % (p, f)).decode()[:12]; rbh = out("rev-parse", "%s:%s" % (PH, f)).decode()[:12]
    if (bm, mk, bh) != (rbm, p[:8], rbh): bad.append((f, (bm, mk, bh), (rbm, p[:8], rbh)))
    if kind.startswith("DIFFERS"):
        n = int(re.search(r"(\d+) picked commits", kind).group(1)); lines = int(re.search(r"(\d+) lines in all", kind).group(1))
        tot = 0
        for pp, cc in touch[f]:
            d = out("diff", "--no-color", "--no-renames", pp + "^", pp, "--", f).split(b"\n")
            tot += sum(1 for l in d if (l[:1] in (b"+", b"-")) and not l.startswith(b"+++") and not l.startswith(b"---"))
        if (n, lines) != (len(touch[f]), tot): bad.append((f, "multi counts", (n, lines), (len(touch[f]), tot)))
        print("  multi", f, "msg", (n, lines), "mine", (len(touch[f]), tot))
print("row mismatches:", bad)
