import subprocess, re, sys, os, glob, pathlib
W, C = sys.argv[1], sys.argv[2]
PIN, HEAD, PREF = "a0f418464887a5147c3e6fd87d102335bfabeb1e", "f8b8bb871127176b9a8ab710c65276f32eaa9149", "exchange/session-prepared-2026-09-25/"
def g(repo, *a): return subprocess.run(["git", "-C", repo, *a], capture_output=True, check=True).stdout
src = {}
for l in g(C, "ls-tree", "-r", PIN, "--", PREF + "doors", PREF + "makers").decode().splitlines():
    meta, path = l.split("\t", 1)
    if path.endswith(".md") and "-artifacts/" not in path: src.setdefault(meta.split()[2], []).append(path[len(PREF):])
landed = g(W, "diff", "--name-only", "--diff-filter=A", "7173db44", HEAD).decode().split()
sys.path.insert(0, W); from packages.spine import pii
user = os.environ["USER"].encode(); HOME = b"/Users/" + user; SCR = b"-Users-" + user
slug = [pathlib.Path(f).stem for f in glob.glob(os.path.expanduser("~/.claude/projects/-Users-" + user.decode() + "/memory/libration-cofounder-*.md"))]
NAME = re.compile(rb"\b" + rb"( ".join(re.escape(w.capitalize().encode()) for w in slug[0].split("-")[2:]) + rb")?\b", re.I) if slug else None
shape = re.compile(rb"^[0-9a-f]{64}  \S+$", re.M)
for d in landed:
    b = g(W, "rev-parse", "%s:%s" % (HEAD, d)).decode().strip(); got = g(W, "show", "%s:%s" % (HEAD, d))
    s = src.get(b, [])
    extra = ""
    if not s and d.endswith("MAKER-4724.md"):
        raw = g(C, "show", PIN + ":" + PREF + "makers/ledger-cutoff-DRAFT-MARK-MAKER-4724/REPORT.md")
        n = raw.count(HOME) + raw.count(SCR)
        red = raw.replace(HOME, b"~").replace(SCR, b"-Users-<user>")
        first, rest = got.split(b"\n\n", 1)
        m = re.search(rb"(\d+) occurrence", first)
        extra = "redaction-reversed compare: body==redacted source %s; occurrences in source %d; first line says %s; first line starts '*Landed copy' %s" % (rest == red, n, m.group(1).decode() if m else None, first.startswith(b"*Landed copy"))
        s = ["makers/ledger-cutoff-DRAFT-MARK-MAKER-4724/REPORT.md (redacted)"]
    print("%-66s <- %s | acct=%d cof=%d ref=%d nf=%d shape=%d %s" % (d.replace("evidence/", ""), s[0] if s else "NO SOURCE", got.count(user), len(NAME.findall(got)) if NAME else -1,
          sum(1 for m in pii.EMAIL.finditer(got) if not pii.registered_email(m.group(0))), sum(1 for x in got.decode("utf-8", "replace").splitlines() if pii.non_fictional_pii(x)), len(shape.findall(got)), extra))
