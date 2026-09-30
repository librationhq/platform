# door 4716, item 4: the evidence copies against C's originals at the maker's pin. Read-only; prints no value of any person-data.
import subprocess, re, sys, os, glob, pathlib, hashlib
WT, C, REPORT = sys.argv[1], sys.argv[2], sys.argv[3]
PIN, HEAD, PREF = "c7aad0fc922752e78d5b1639df7fa1e2fe44ebb9", "1fa2dde9a10c098befbaa2ecd1abc0e25f7d7ca3", "exchange/session-prepared-2026-09-25/"
def git(repo, *a): return subprocess.run(["git", "-C", repo, *a], capture_output=True, check=True).stdout
rows = re.findall(r"^\| (?:`[^`]+`|(?:doors|makers)/\S+?\.md(?: \(T\))?) \| ([DM]) (\S+) \|", open(REPORT).read(), re.M)
srcs = re.findall(r"^\| ((?:doors|makers)/\S+?\.md)( \(T\))? \| ([DM]) (\S+) \|", open(REPORT).read(), re.M)
print("maker table rows:", len(rows), "with a P source:", len(srcs))
landed = [p for p in git(WT, "diff", "--name-only", "--diff-filter=A", "e94eab45", HEAD).decode().split()]
mapped = {("evidence/doors/" if d == "D" else "evidence/makers/") + p: (s, bool(t)) for s, t, d, p in srcs}
msgcopy = "evidence/makers/r16-part1-2026-09-30/R7-INTEGRATION-MESSAGE.md"
print("landed added:", len(landed), " unmapped:", sorted(set(landed) - set(mapped) - {msgcopy}), " mapped-not-landed:", sorted(set(mapped) - set(landed)))
PFX = b"[sha256 line, transformed at landing] "
eq, teq, bad = 0, 0, []
firstlines = {}
for dst, (src, t) in sorted(mapped.items()):
    orig = git(C, "show", "%s:%s%s" % (PIN, PREF, src))
    cur = git(C, "show", "d5d224a9:%s%s" % (PREF, src))
    if orig != cur: bad.append((dst, "source moved between c7aad0fc and d5d224a9"))
    got = git(WT, "show", "%s:%s" % (HEAD, dst))
    if not t:
        if got == orig: eq += 1
        else: bad.append((dst, "not byte-equal"))
        continue
    first, rest = got.split(b"\n\n", 1)
    firstlines[dst] = first
    n = rest.count(b"\n" + PFX) + (1 if rest.startswith(PFX) else 0)
    back = rest.replace(PFX, b"")
    m = re.search(rb"prefixed (\d+) line", first); sh = re.search(rb"sha256 ([0-9a-f]{64})", first)
    pth = re.search(rb"The original is `([^`]+)`", first); cm = re.search(rb"at commit `([0-9a-f]{40})`", first)
    ok = back == orig and m and int(m.group(1)) == n and sh and sh.group(1).decode() == hashlib.sha256(orig).hexdigest() \
         and pth and pth.group(1).decode() == PREF + src and cm and cm.group(1).decode() == PIN and b"claude/checkpoint-continuation-20260923" in first
    # every remaining line of the original's digest shape is prefixed in the copy
    shape = re.compile(rb"^[0-9a-f]{64}  \S+$", re.M)
    left = len(shape.findall(got)); inorig = len(shape.findall(orig))
    if ok and left == 0 and inorig == n: teq += 1
    else: bad.append((dst, "transform", back == orig, m and int(m.group(1)), n, sh and sh.group(1).decode() == hashlib.sha256(orig).hexdigest(), left, inorig))
    print("  T", dst, "prefixed", n, "orig shape lines", inorig, "left in copy", left, "first-line count", m and int(m.group(1)))
print("byte-equal", eq, "transform-equal", teq, "bad", bad)
# #52's message copy
raw = git(WT, "log", "-1", "--format=%B", "dedb9b2348e1ca6d21e257206b641fc69df990c0")
got = git(WT, "show", "%s:%s" % (HEAD, msgcopy))
parts = got.split(b"\n\n", 2)
sys.path.insert(0, WT)
from packages.spine import pii
red = pii.EMAIL.sub(lambda mm: b"[an address-shaped token the person-data guard refuses, redacted]" if not pii.registered_email(mm.group(0)) else mm.group(0), raw)
print("#52 copy: paragraphs[1] is a Landed-copy line:", parts[1].startswith(b"*Landed copy"), " body == redacted raw:", parts[2] == red, " body == redacted raw minus trailing newline:", parts[2].rstrip(b"\n") == red.rstrip(b"\n"), " refused tokens in raw:", sum(1 for mm in pii.EMAIL.finditer(raw) if not pii.registered_email(mm.group(0))))
# scans over all 58 copies: account name, co-founder name (derived as copy-report derives it), refused addresses, digest-shape lines
user = os.environ["USER"].encode()
slug = [pathlib.Path(f).stem for f in glob.glob(os.path.expanduser("~/.claude/projects/-Users-" + user.decode() + "/memory/libration-cofounder-*.md"))]
NAME = re.compile(rb"\b" + rb"( ".join(re.escape(w.capitalize().encode()) for w in slug[0].split("-")[2:]) + rb")?\b", re.I) if slug else None
print("co-founder name pattern derivable:", NAME is not None)
tot = {"account": 0, "cofounder": 0, "refused_addr": 0, "digest_shape": 0, "nonfictional_lines": 0}
hits = []
shape = re.compile(rb"^[0-9a-f]{64}  \S+$", re.M)
for dst in landed:
    b = git(WT, "show", "%s:%s" % (HEAD, dst))
    a = b.count(user); c = len(NAME.findall(b)) if NAME else 0
    r = sum(1 for mm in pii.EMAIL.finditer(b) if not pii.registered_email(mm.group(0)))
    d = len(shape.findall(b))
    nf = sum(1 for line in b.decode("utf-8", "replace").splitlines() if pii.non_fictional_pii(line))
    for k, v in (("account", a), ("cofounder", c), ("refused_addr", r), ("digest_shape", d), ("nonfictional_lines", nf)):
        tot[k] += v
        if v: hits.append((dst, k, v))
print("scan totals over", len(landed), "copies:", tot)
for h in hits: print("   hit", h)
