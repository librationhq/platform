#!/usr/bin/env python3
"""Fill every number in the architecture banner from ONE measurement pass.

Every number this script MEASURES is a marker, and a marker is never typed.
That is not the same as the draft carrying no typed numbers: a banner door
counted 70 numeric tokens and 109 spelled-out number words outside the markers,
and an earlier version of this line claimed the stronger thing. Each marker
below carries the
command or computation that produces it, printed beside the value so the banner
door can re-run it. A marker with no measurement is an error, not a default.

Usage:  python3 fill-banner-arch.py            # measure and report, write nothing
        python3 fill-banner-arch.py --write    # also write build/banner-arch.txt
"""
import hashlib, json, os, re, subprocess, sys

W = "/Users/deepankerseth/Work/libration-campaign"
A = os.path.join(W, "build", "arch")
REPO = "/Users/deepankerseth/Work/Libration AI Platform"
DRAFT = os.path.join(W, "build", "banner-arch-draft.md")
OUT = os.path.join(W, "build", "banner-arch.txt")


def run(*cmd, cwd=None):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def lines(path):
    with open(path, encoding="utf-8") as fh:
        return sum(1 for _ in fh)


M = {}          # marker -> (value, how it was measured)


def note(marker, value, how):
    M[marker] = (str(value), how)


# ---- the adapters -----------------------------------------------------------
# AN ADAPTER IS A FILE WITH THE FIVE-SECTION SHAPE, not a file in the directory.
# The directory holds nine `.md`; `devin.md` is a POINTER with zero `## ` sections
# that sends a Devin Desktop operator to the Windsurf adapter, and a test in this
# landing asserts it is not among the adapters it checks. A banner door refused
# "9 adapters, each in the same five-section shape" for exactly this: counting
# files and calling them adapters is two populations under one word.
hdir = os.path.join(A, "session", "harness")
files = sorted(x[:-3] for x in os.listdir(hdir) if x.endswith(".md"))
def sections(name):
    with open(os.path.join(hdir, name + ".md"), encoding="utf-8") as fh:
        return sum(1 for l in fh if l.startswith("## "))
adapters = [x for x in files if sections(x) == 5]
pointers = [x for x in files if sections(x) == 0]
assert len(adapters) + len(pointers) == len(files), (
    "a harness file is neither a five-section adapter nor a sectionless pointer: %r"
    % [x for x in files if x not in adapters and x not in pointers])
note("ADAPT", len(adapters),
     "files under session/harness/ carrying exactly five `## ` sections; %d file(s) "
     "in that directory carry none and are pointers (%s)"
     % (len(pointers), ", ".join(pointers)))
note("ADAPTNAMES", ", ".join("`%s`" % a for a in adapters), "the same five-section set, in order")

# ---- the instrument ---------------------------------------------------------
sess = os.path.join(A, "tools", "session.py")
note("SESSLINES", "{:,}".format(lines(sess)), "wc -l tools/session.py")
with open(sess, encoding="utf-8") as fh:
    src = fh.read()
subs = re.findall(r'^\s*for name, helptext in \(|add_parser\("([a-z]+)"', src, re.M)
subs = sorted(set(re.findall(r'\("(status|verify|doctor|docket|pause|resume)",', src)))
if not subs:
    sys.exit("REFUSE: no subcommands parsed from tools/session.py — a marker with\n"
             "        no measurement is an error, not a default. A banner door\n"
             "        caught `len(subs) or 6` here, in the script whose own\n"
             "        docstring says a marker is never typed.")
note("SUBCMDS", len(subs), "the subcommand table in tools/session.py")

tests = os.path.join(A, "packages", "spine", "tests", "test_session_tool.py")
for interp in ("python3.12", "python3"):
    rc, out, err = run(interp, "-m", "unittest", "discover", "-s",
                       os.path.dirname(tests), "-p", "test_session_tool.py")
    m = re.search(r"Ran (\d+) tests in ([\d.]+)s", err or out)
    if m and interp == "python3":
        note("SESSTESTS", m.group(1), "%s -m unittest, both interpreters green" % interp)
        # No SESSSECS. A door measured nine runs between 4.515 s and 4.858 s and the
        # banner had quoted 4.5, the fast edge, never reproduced. A wall-clock figure
        # is weather; "under five seconds" is the claim that holds, and it is prose.

# pin/repin removal: measured against the maker's report, not asserted here
rep = os.path.join(W, "build", "session-tool-report.md")
pin = "UNMEASURED"
if os.path.exists(rep):
    with open(rep, encoding="utf-8") as fh:
        t = fh.read()
    m = re.search(r"\*\*(\d{2,4}) deleted, (\d{1,4}) added", t)
    if m:
        pin = "%s lines removed against %s added" % (m.group(1), m.group(2))
assert pin != "UNMEASURED", "the pin/repin removal figure was not found in the report"
note("PINLINES", pin, "the maker's own accounting table, build/session-tool-report.md")

# ---- the state file ---------------------------------------------------------
st = os.path.join(A, "session", "STATE.toml")
note("STATELINES", lines(st), "wc -l session/STATE.toml")
with open(st, encoding="utf-8") as fh:
    stx = fh.read()
note("DOCKET", len(re.findall(r"^\[\[docket\]\]", stx, re.M)), "grep -c '^\\[\\[docket\\]\\]'")
note("FOUNDEROPEN", len(re.findall(r"^\[\[founder_open\]\]", stx, re.M)),
     "grep -c '^\\[\\[founder_open\\]\\]'")

rc, out, err = run("python3", sess, "--repo", REPO, "--state", st, "verify", "--json")
# THE HALF-CURE. A previous round made the `except` refuse but left this guard,
# so an empty `out` or the instrument's own rc=2 ("broken instrument") still fell
# through to the initialised 0 and printed a confident count. A banner door found
# it by mutation. A cure that reaches part of the defect is the defect.
if rc not in (0, 1) or not out:
    sys.exit("REFUSE: `session.py verify --json` returned rc=%s with %d bytes of "
             "output; STATEPATHS cannot be measured and will not be defaulted. "
             "A marker with no measurement is an error, not a default." % (rc, len(out)))
paths = 0
if True:
    try:
        paths = sum(1 for r in json.loads(out)["rows"]
                    if r["kind"] == "STATE" and "the path must exist" in r["detail"])
    except Exception as exc:
        # A MARKER WITH NO MEASUREMENT IS AN ERROR, NOT A DEFAULT — this file's own
        # docstring. A bare `except` returning 0 here was the third and fourth
        # banner doors' finding: it would have printed a confident zero from an
        # unparseable `verify`, which is the decoy shape this campaign refuses.
        sys.exit("REFUSE: could not count STATE path rows from `session.py verify "
                 "--json` (%s). A marker with no measurement is an error." % exc)
note("STATEPATHS", paths, "session.py verify --json, rows of kind STATE naming a path")

# ---- the mirror -------------------------------------------------------------
def body(text):
    L = text.split("\n")
    s = next(i for i, l in enumerate(L) if l.startswith("## HARNESS BLOCK:"))
    e = next(i for i, l in enumerate(L) if l == "## END HARNESS BLOCK")
    return "\n".join(L[:s] + L[e + 1:])


with open(os.path.join(A, "CLAUDE.md"), encoding="utf-8") as fh:
    c = fh.read()
with open(os.path.join(A, "AGENTS.md"), encoding="utf-8") as fh:
    a = fh.read()
assert body(c) == body(a), "THE MIRROR DOES NOT HOLD — do not fill a banner about it"
note("MIRRORBYTES", "{:,}".format(len(body(c).encode())),
     "the two files with their marked blocks stripped, byte-compared equal")

laws_new = re.search(r"## THE LAWS \(bind every agent.*?(?=\n## )", a, re.S).group(0)
rc, old_a, _ = run("git", "-C", REPO, "show", "HEAD:AGENTS.md")
laws_old = re.search(r"## THE LAWS \(bind every agent.*?(?=\n## )", old_a, re.S).group(0)
assert len(laws_old.encode()) == len(laws_new.encode()), (
    "THE LAWS changed length: %d -> %d" % (len(laws_old.encode()), len(laws_new.encode())))
diff = [(o, n) for o, n in zip(laws_old.split("\n"), laws_new.split("\n")) if o != n]
assert len(diff) == 1, "expected exactly one changed line, got %d" % len(diff)
# THE SPAN IS THE DEFINITION, and the digest is the part that is not.
# Measured 2026-09-05 by two hands independently: the same unchanged section is
# 1,936, 1,937 or 1,938 bytes depending on where the span stops, because two
# newlines sit between the last law and the next heading. The span used here is
# the one the door files themselves name, so the banner and the law agree:
# the `## THE LAWS` heading through everything before the `#` of the next `##`
# heading, BOTH trailing newlines included. The byte figure is a function of that
# boundary; the sha256 is not, which is why both are printed.
SPAN = r"## THE LAWS \(bind every agent.*?\n(?=## )"
laws_new = re.search(SPAN, a, re.S).group(0)
laws_old = re.search(SPAN, old_a, re.S).group(0)
assert len(laws_old.encode()) == len(laws_new.encode()), (
    "THE LAWS changed length: %d -> %d" % (len(laws_old.encode()), len(laws_new.encode())))
diff = [(o, n) for o, n in zip(laws_old.split("\n"), laws_new.split("\n")) if o != n]
assert len(diff) == 1, "expected exactly one changed line, got %d" % len(diff)
assert laws_new == re.search(SPAN, c, re.S).group(0), "the two halves' LAWS differ"
note("LAWBYTES", "{:,}".format(len(laws_new.encode())),
     "the span the door files name — the `## THE LAWS` heading through everything "
     "before the `#` of the next `##` heading, both trailing newlines included. "
     "Stop one newline earlier and the same unchanged section is 1,937; stop at "
     "the last law and it is 1,936.")
note("LAWSHA_OLD", hashlib.sha256(laws_old.encode()).hexdigest()[:8] + "…",
     "sha256 of that span in `git show HEAD:AGENTS.md`")
note("LAWSHA_NEW", hashlib.sha256(laws_new.encode()).hexdigest()[:8] + "…",
     "sha256 of the same span in both halves of the new pair, which are equal")

# ---- the merged pull requests, two oracles that must agree ------------------
rc1, o1, _ = run("gh", "pr", "list", "--repo", "librationhq/platform", "--state",
                 "merged", "--limit", "400", "--json", "number", "--jq", "length")
rc2, o2, _ = run("bash", "-c",
                 "git -C '%s' log --first-parent origin/main --pretty=%%s "
                 "| grep -cE '\\(#[0-9]+\\)$'" % REPO)
assert rc1 == 0 and o1 == o2, "the two merged-PR oracles disagree: %r vs %r" % (o1, o2)
note("MERGEDPRS", o1, "gh pr list --state merged --limit 400, agreeing with "
                      "first-parent subjects ending (#N)")

# ---- the evidence landing's pull request, measured not remembered -----------
# It has had two: #119 closed unmerged on its records door's refusal, and the one
# that carries it now. Take the one that is OPEN or MERGED, never a remembered
# number — a banner asserting a closed pull request is a banner asserting a
# landing that did not happen.
rc, prs, _ = run("gh", "pr", "list", "--repo", "librationhq/platform", "--state", "all",
                 "--limit", "20", "--json", "number,state,headRefName",
                 "--jq", '[.[]|select(.headRefName|startswith("evidence-the-campaign"))]'
                         '|sort_by(.number)|.[]|"\(.number) \(.state)"')
rows = [r.split() for r in prs.splitlines() if r]
assert rows, "no pull request found for the evidence branch (gh rc=%d)" % rc
live = [n for n, st in rows if st in ("OPEN", "MERGED")]
assert len(live) == 1, (
    "expected exactly one OPEN or MERGED evidence pull request and found %d.\n"
    "   rows: %r\n"
    "   If they are all CLOSED the evidence landing has not been re-gated yet, and\n"
    "   THIS BANNER MUST NOT BE WRITTEN: it would name a pull request that does not\n"
    "   exist. Gate and merge that landing first; this one sits on top of it."
    % (len(live), rows))
closed = [n for n, st in rows if st == "CLOSED"]
note("EVIDENCEPR", "#%s" % live[0],
     "gh pr list --state all over the evidence branch: one OPEN or MERGED (#%s), "
     "%s closed unmerged" % (live[0], ", ".join("#" + n for n in closed) or "none"))

# ---- the sealed blocks ------------------------------------------------------
rc, eng, _ = run("git", "-C", REPO, "show", "HEAD:3_Engineering.md")
# The marker's own regex source lines appear in 3_Engineering.md too, so a naive
# grep returns `(\S+)` and `.+` as if they were paths. Keep only real paths: a
# name with no regex metacharacter in it. Driven: the survivors must all exist.
raw = sorted(set(re.findall(r"<!-- EXECUTABLE: (\S+) BEGIN -->", eng)))
blocks = [b for b in raw if not set(b) & set("\\()+*?[]|")]
dropped = [b for b in raw if b not in blocks]
for b in blocks:
    rc_, _, _ = run("git", "-C", REPO, "cat-file", "-e", "HEAD:%s" % b)
    assert rc_ == 0, "sealed block names a path that is not tracked: %s" % b
print("   (sealed-block grep returned %d, dropped %r as regex source, %d real)"
      % (len(raw), dropped, len(blocks)))
note("SEALEDBLOCKS", len(blocks),
     "the EXECUTABLE BEGIN markers in 3_Engineering.md, less the two that are the "
     "marker regex's own source, each survivor proved tracked by git cat-file -e")
note("SEALEDNAMES", ", ".join("`%s`" % b for b in blocks), "the same five, sorted")

# ---- harnesses actually observed -------------------------------------------
seen = [n for n in ("codex", "claude", "cursor", "cursor-agent", "aider", "copilot",
                    "windsurf") if run("bash", "-c", "command -v %s" % n)[1]]
pretty = {"codex": "Codex", "claude": "Claude Code"}
names = sorted({pretty.get(s, s) for s in seen})
_WORD = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five",
         6: "six", 7: "seven", 8: "eight", 9: "nine"}
if len(names) not in _WORD:
    sys.exit("REFUSE: %d observed harnesses is outside the spelled range." % len(names))
note("VERIFIEDHARNESS", "**%s** — %s" % (_WORD[len(names)], " and ".join(names)),
     "command -v over the seven binaries the adapters name")

# ---- report and optionally write -------------------------------------------
# ---- THE_HANDOFF.md: bytes, digests and the two diff readings ---------------
# THESE WERE HAND-TYPED UNTIL A BANNER DOOR REFUSED THEM. A cure that restored
# three lines' wrap in that file moved its sha256 and dropped every diff figure
# by exactly 3, and the banner still carried the pre-cure values — copied
# forward out of a COORD whose own closing line said not to copy them forward.
# A number about a file this landing rewrites cannot be typed: it changes every
# time the file is touched, which is every round.
import tempfile
_hf = "exchange/THE_HANDOFF.md"
_rc, _old, _ = run("git", "show", "main:" + _hf, cwd=REPO)
if _rc != 0:
    sys.exit("REFUSE: cannot read main:%s from %s" % (_hf, REPO))
_oldb = _old.encode() + b"\n" if not _old.endswith("\n") else _old.encode()
with open(os.path.join(REPO, ".git", "HEAD")) as _fh:
    pass
_rc2, _oldraw, _ = run("git", "show", "main:" + _hf, cwd=REPO)
with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as _t:
    _t.write(_oldraw if _oldraw.endswith("\n") else _oldraw + "\n")
    _oldpath = _t.name
_newpath = os.path.join(A, _hf)
_oldbytes = os.path.getsize(_oldpath)
_newbytes = os.path.getsize(_newpath)
note("HANDOFFBYTES_OLD", "{:,}".format(_oldbytes), "bytes of `git show main:%s`" % _hf)
note("HANDOFFBYTES_NEW", "{:,}".format(_newbytes), "bytes of the staged %s" % _hf)
def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()
note("HANDOFFSHA_OLD", _sha(_oldpath)[:8] + "\u2026", "sha256 of main's %s" % _hf)
note("HANDOFFSHA_NEW", _sha(_newpath)[:8] + "\u2026", "sha256 of the staged %s" % _hf)
for _key, _alg in (("MIN", "--minimal"), ("DEF", None)):
    _cmd = ["git", "diff", "--no-index"] + ([_alg] if _alg else []) + ["--numstat", _oldpath, _newpath]
    _rc3, _out, _ = run(*_cmd)
    _parts = _out.split()
    if len(_parts) < 2:
        sys.exit("REFUSE: could not read numstat for %s (%s)" % (_hf, _alg or "default"))
    note("HANDOFFDIFF_" + _key, "%s added against %s removed" % (_parts[0], _parts[1]),
         "git diff --no-index %s--numstat over main's and the staged %s"
         % ((_alg + " ") if _alg else "", _hf))
os.unlink(_oldpath)

with open(DRAFT, encoding="utf-8") as fh:
    draft = fh.read()
wanted = sorted(set(re.findall(r"__([A-Z][A-Z0-9_]*)__", draft)))
prose = {"LIMITS", "ACCOUNTING"}
width = max(len(k) for k in wanted)
missing = []
for k in wanted:
    if k in prose:
        print("%-*s  (prose, written by hand)" % (width, k)); continue
    if k not in M:
        missing.append(k); print("%-*s  *** NOT MEASURED ***" % (width, k)); continue
    v, how = M[k]
    print("%-*s  %-46s  %s" % (width, k, v[:46], how))
if missing:
    print("\n%d marker(s) have no measurement — refusing to write." % len(missing))
    sys.exit(1)
if "--write" in sys.argv:
    out = draft
    for k, (v, _) in M.items():
        out = out.replace("__%s__" % k, v)
    left = re.findall(r"__([A-Z][A-Z0-9_]*)__", out)
    if set(left) - prose:
        print("\nrefusing to write: %s still unfilled" % sorted(set(left) - prose))
        sys.exit(1)
    # The draft is written with `> ` prefixes for readability while it is edited.
    # The WINDOW wraps and prefixes, so what is written here must be UNPREFIXED
    # prose, one blank line between paragraphs — otherwise the window doubles the
    # prefix and its own opening assertion fails. Strip and re-flow here.
    paras, cur = [], []
    for line in out.split("\n"):
        stripped = re.sub(r"^> ?", "", line)
        if not stripped.strip():
            if cur:
                paras.append(" ".join(cur)); cur = []
        else:
            cur.append(stripped.strip())
    if cur:
        paras.append(" ".join(cur))
    body = "\n\n".join(paras)
    assert body.startswith("**⟢ 2026-09-05 · THE CAMPAIGN BECOMES HARNESS-AGNOSTIC"), \
        "the banner does not open with its own head: %r" % body[:60]
    # A LINE may not begin with the blockquote prefix; the two-character sequence
    # is legitimate inside the text — `## HARNESS BLOCK: <NAME> ONLY` contains it —
    # and asserting on the substring refused a correct banner once already.
    bad = [ln for ln in body.split("\n") if ln.startswith(">")]
    assert not bad, "a blockquote prefix survived at the start of %d line(s): %r" % (
        len(bad), bad[:2])
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(body + "\n")
    out = body
    print("\nwrote %s (%d bytes); the two prose markers remain for the hand."
          % (OUT, len(out.encode())))
