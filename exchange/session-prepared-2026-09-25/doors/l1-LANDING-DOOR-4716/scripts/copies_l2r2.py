import subprocess, re, sys, os, glob, pathlib
W, C, REPORT = sys.argv[1], sys.argv[2], sys.argv[3]
HEAD, PREF = "1305f5325e67720d5364f158fe1dc202df6f1f79", "exchange/session-prepared-2026-09-25/"
def g(repo, *a): return subprocess.run(["git", "-C", repo, *a], capture_output=True, check=True).stdout
rows = [(s, d, "bdbf3926754d3deb48fe650cbd2a03431e063da0") for s, d in re.findall(r"^\| `((?:doors|makers)/[^`]+)` \| `(evidence/[^`]+)` \|", open(REPORT).read(), re.M)]
rows.append(("doors/stranger-explain-verdict-BYPASS-DOOR-4704/REPORT.md", "evidence/doors/stranger-explain-verdict-2026-09-30/BYPASS-4704-ruling-123.md", "47cb3ba1104eebc52d07196a63e96e06986dc132"))
landed = g(W, "diff", "--name-only", "--diff-filter=A", "22509dff", HEAD).decode().split()
print("rows", len(rows), "landed added", len(landed), "unmapped", sorted(set(landed) - {d for s, d, p in rows}))
sys.path.insert(0, W); from packages.spine import pii
user = os.environ["USER"].encode()
slug = [pathlib.Path(f).stem for f in glob.glob(os.path.expanduser("~/.claude/projects/-Users-" + user.decode() + "/memory/libration-cofounder-*.md"))]
NAME = re.compile(rb"\b" + rb"( ".join(re.escape(w.capitalize().encode()) for w in slug[0].split("-")[2:]) + rb")?\b", re.I) if slug else None
shape = re.compile(rb"^[0-9a-f]{64}  \S+$", re.M)
M = re.compile(rb"vault|dossier|answers|sealed[- ]lane|founder[- ]lane|sheets/|2_Internal|5_Axis|2_Business|3_Data_Governance|(?<![\w.])\.env\b", re.I)
NEG = re.compile(rb"\b(no|not|never|none|nothing|without|walls?|walled|did not|opened no)\b", re.I)
eq = 0
for s, d, pin in rows:
    src = g(C, "show", "%s:%s%s" % (pin, PREF, s)); got = g(W, "show", "%s:%s" % (HEAD, d))
    prev = subprocess.run(["git", "-C", W, "show", "403aa7bb:" + d], capture_output=True)
    same306 = (prev.returncode == 0 and prev.stdout == got)
    eq += got == src
    hits = [l for l in got.split(b"\n") if M.search(l)]
    print("%-66s @%s byte-equal=%s same-as-#306=%s acct=%d cof=%d refused=%d nonfict=%d shape=%d markers=%d(non-walls %d)" % (
        d.replace("evidence/", ""), pin[:8], got == src, same306 if prev.returncode == 0 else "new", got.count(user), len(NAME.findall(got)) if NAME else -1,
        sum(1 for m in pii.EMAIL.finditer(got) if not pii.registered_email(m.group(0))),
        sum(1 for line in got.decode("utf-8", "replace").splitlines() if pii.non_fictional_pii(line)),
        len(shape.findall(got)), len(hits), sum(1 for l in hits if not NEG.search(l))))
print("byte-equal", eq, "of", len(rows))
