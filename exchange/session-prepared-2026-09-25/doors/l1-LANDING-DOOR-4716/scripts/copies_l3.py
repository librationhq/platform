import subprocess, re, sys, os, glob, pathlib
W, C, LSR = sys.argv[1], sys.argv[2], sys.argv[3]
PIN, HEAD, PREF = "4aa97d7cc300493c0707e68c3a91ef2ff55b05d7", "779af58f48c1a4e877e835f5e13aab569a1a99f9", "exchange/session-prepared-2026-09-25/"
def g(repo, *a): return subprocess.run(["git", "-C", repo, *a], capture_output=True, check=True).stdout
src = {}
for l in g(C, "ls-tree", "-r", PIN, "--", PREF + "doors", PREF + "makers").decode().splitlines():
    meta, path = l.split("\t", 1)
    if path.endswith(".md") and "-artifacts/" not in path: src.setdefault(meta.split()[2], []).append(path[len(PREF):])
landed = [l for l in g(W, "diff", "--name-only", "--diff-filter=A", "d5093afc", HEAD).decode().split()]
sys.path.insert(0, W); from packages.spine import pii
user = os.environ["USER"].encode()
slug = [pathlib.Path(f).stem for f in glob.glob(os.path.expanduser("~/.claude/projects/-Users-" + user.decode() + "/memory/libration-cofounder-*.md"))]
NAME = re.compile(rb"\b" + rb"( ".join(re.escape(w.capitalize().encode()) for w in slug[0].split("-")[2:]) + rb")?\b", re.I) if slug else None
shape = re.compile(rb"^[0-9a-f]{64}  \S+$", re.M)
M = re.compile(rb"vault|dossier|answers|sealed[- ]lane|founder[- ]lane|sheets/|2_Internal|5_Axis|2_Business|3_Data_Governance|(?<![\w.])\.env\b", re.I)
NEG = re.compile(rb"\b(no|not|never|none|nothing|without|walls?|walled|did not|holds? remain|waive\w*|WAIVED)\b", re.I)
matched, disc = 0, 0
for d in landed:
    b = g(W, "rev-parse", "%s:%s" % (HEAD, d)).decode().strip(); got = g(W, "show", "%s:%s" % (HEAD, d))
    s = src.get(b, [])
    matched += bool(s); disc += got.startswith(b"*Landed copy")
    hits = [l for l in got.split(b"\n") if M.search(l)]
    print("%-70s <- %s | acct=%d cof=%d ref=%d nf=%d shape=%d mk=%d(nonwalls %d)" % (d.replace("evidence/", ""), (s[0] if s else "NO SOURCE AT PIN"), got.count(user), len(NAME.findall(got)) if NAME else -1,
        sum(1 for m in pii.EMAIL.finditer(got) if not pii.registered_email(m.group(0))), sum(1 for x in got.decode("utf-8", "replace").splitlines() if pii.non_fictional_pii(x)), len(shape.findall(got)), len(hits), sum(1 for l in hits if not NEG.search(l))))
print("landed", len(landed), "byte-equal to a source at pin", matched, "first-line disclosures", disc)
refs = {l.split()[1][11:]: l.split()[0] for l in open(LSR) if l.split()[1].startswith("refs/heads/")}
for s in "b9a4a9ef 452bc9c7 2e140b58 b0208d8b 24438a0f e676fb82 73717c11 3c87ab30 91b29587 fab50cd5".split():
    f = subprocess.run(["git", "-C", W, "rev-parse", s + "^{commit}"], capture_output=True).stdout.decode().strip()
    on = [r for r, t in refs.items() if r.startswith("codex/") and subprocess.run(["git", "-C", W, "merge-base", "--is-ancestor", f, t]).returncode == 0]
    print("  %s on remote codex refs: %s" % (s, on[:3]))
