# door 4716, L2: the 8 evidence copies vs sources at bdbf3926, and scans. Read-only; prints no person-data value.
import subprocess, re, sys, os, glob, pathlib
W, C, REPORT = sys.argv[1], sys.argv[2], sys.argv[3]
PIN, HEAD, PREF = "bdbf3926754d3deb48fe650cbd2a03431e063da0", "403aa7bb62f216f4212c0c666f9f0141a197476a", "exchange/session-prepared-2026-09-25/"
def g(repo, *a): return subprocess.run(["git", "-C", repo, *a], capture_output=True, check=True).stdout
rows = re.findall(r"^\| `((?:doors|makers)/[^`]+)` \| `(evidence/[^`]+)` \|", open(REPORT).read(), re.M)
landed = g(W, "diff", "--name-only", "--diff-filter=A", "8b1996495ad7d25970cd037a87fcb54bebb2627a", HEAD).decode().split()
print("table rows", len(rows), "landed added", len(landed), "unmapped", sorted(set(landed) - {d for s, d in rows}))
sys.path.insert(0, W); from packages.spine import pii
user = os.environ["USER"].encode()
slug = [pathlib.Path(f).stem for f in glob.glob(os.path.expanduser("~/.claude/projects/-Users-" + user.decode() + "/memory/libration-cofounder-*.md"))]
NAME = re.compile(rb"\b" + rb"( ".join(re.escape(w.capitalize().encode()) for w in slug[0].split("-")[2:]) + rb")?\b", re.I) if slug else None
shape = re.compile(rb"^[0-9a-f]{64}  \S+$", re.M)
M = re.compile(rb"Libration Docs|2_Internal|5_Axis|2_Business|3_Data_Governance|1_Truth|2_Strategy|founder-lane|sealed-lane|sheets/|DOSSIER|ANSWERS|(?<![\w.])\.env\b")
NEG = re.compile(rb"\b(no|not|never|none|nothing|without|walls?|walled|did not)\b", re.I)
eq = 0
for s, d in rows:
    src = g(C, "show", "%s:%s%s" % (PIN, PREF, s)); got = g(W, "show", "%s:%s" % (HEAD, d))
    same_c7 = subprocess.run(["git", "-C", C, "show", "c7aad0fc:%s%s" % (PREF, s)], capture_output=True)
    eq += got == src
    hits = [l for l in got.split(b"\n") if M.search(l)]
    print("%-70s byte-equal=%s first-line-disclosure=%s acct=%d cofounder=%d refused=%d nonfict=%d digest-shape=%d markers=%d (non-walls %d) exists@c7aad0fc=%s" % (
        d, got == src, got.startswith(b"*Landed copy"), got.count(user), len(NAME.findall(got)) if NAME else -1,
        sum(1 for m in pii.EMAIL.finditer(got) if not pii.registered_email(m.group(0))),
        sum(1 for line in got.decode("utf-8", "replace").splitlines() if pii.non_fictional_pii(line)),
        len(shape.findall(got)), len(hits), sum(1 for l in hits if not NEG.search(l)), same_c7.returncode == 0))
print("byte-equal", eq, "of", len(rows))
