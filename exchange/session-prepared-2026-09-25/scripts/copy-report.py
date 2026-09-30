#!/usr/bin/env python3
"""Copy one agent report into a landing worktree. Evidence copies redact the build machine's account name (records door 4537, B4) and say so. A copy already on main keeps main's bytes as a byte-prefix and is only appended to (the CI records door's 3b on #232: a landed disclosure line is never rewritten).

    copy-report.py <src> <dst> <landing worktree> [--machine-numbers <file.tsv>]

A phone-shaped run the person-data guard refuses is REFUSED (exit 2, nothing written, the source path and line numbers printed, never the digits) unless the --machine-numbers list names it: one row per run, tab-separated — source path, line number, sha256 of the run as it stands in the source line, and a kind word (e.g. github-review-id) — which the hand writes after verifying each run at its origin; this script checks only the match (records door 4710, A1 on part 15)."""
import sys, os, pathlib, subprocess, hashlib
src, dst, W = sys.argv[1:4]; user = os.environ["USER"].encode(); opt = sys.argv[4:]
if opt and (len(opt) != 2 or opt[0] != "--machine-numbers"): sys.exit("usage: copy-report.py <src> <dst> <landing worktree> [--machine-numbers <file.tsv>]")
# (line, sha256) -> kind, for the rows of the list that name this source file
# ponytail: the digest pins a run, it hides nothing (a ten-digit run's sha256 is reversible by enumeration), so the list holds only runs verified as machine numbers; key it with an HMAC if a list must ever name anything else
LISTED = {(int(n), h): kind for p, n, h, kind in (r.split("\t") for r in (open(opt[1]).read().splitlines() if opt else []) if r.strip()) if os.path.realpath(p) == os.path.realpath(src)}
HOME = b"/Users/" + user; SCR = b"-Users-" + user
raw = pathlib.Path(src).read_bytes()
import glob, re
# the co-founder's name is never written in this script: it is derived from the memory file's slug outside the repository (records door 4578 B2; records door 4604 B2)
_slug = [pathlib.Path(f).stem for f in glob.glob(os.path.expanduser("~/.claude/projects/-Users-" + user.decode() + "/memory/libration-cofounder-*.md"))]
_NAME = re.compile(rb"\b" + rb"( ".join(re.escape(w.capitalize().encode()) for w in _slug[0].split("-")[2:]) + rb")?\b", re.I) if _slug else None
# the person-data guard's own email rule, imported from the landing worktree so the copy redacts exactly what the landing checker refuses (registered fictional domains stay)
sys.path.insert(0, W)
from packages.spine import pii as _pii
def _refused(m): return not _pii.registered_email(m.group(0))
def _pre(b):
    b = b.replace(HOME, b"~").replace(SCR, b"-Users-<user>")
    b = _NAME.sub(b"[the co-founder]", b) if _NAME else b
    return _pii.EMAIL.sub(lambda m: b"[an address-shaped token the person-data guard refuses, redacted]" if _refused(m) else m.group(0), b)
# every refused run is marked here; only gate() decides which may be WRITTEN, so align() can still read a mark main already carries
def redact(b): return _pii.PHONE.sub(_mark, _pre(b))
# a listed phone-shaped run keeps every digit, with a middle dot after its fifth: the precedent's marked redaction (evidence/doors/banner-door-evidence3.md)
def _phone(t): return not _pii.ALLOWED_PHONE.search(t)
def _mark(m):
    t = m.group(0)
    if not _phone(t): return t
    i = [j for j, c in enumerate(t) if 48 <= c <= 57][4] + 1
    return t[:i] + "\u00b7".encode() + t[i:]
def gate(b, first):
    """The kinds of the refused phone-shaped runs in b (the source bytes this copy writes, from source line `first`), each as "source line N: kind"; exit 2, writing nothing, if any is not on the list."""
    kinds, bad = [], []
    for n, line in enumerate(b.split(b"\n"), first):
        for m in _pii.PHONE.finditer(_pre(line)):
            if not _phone(m.group(0)): continue
            kind = LISTED.get((n, hashlib.sha256(m.group(0)).hexdigest()))
            kinds.append(f"source line {n}: {kind}") if kind else bad.append(n)
    if bad:
        print(f"REFUSED: {src}: a phone-shaped run the person-data guard refuses, not on the --machine-numbers list, at source line(s) {', '.join(map(str, sorted(set(bad))))}; nothing written"); sys.exit(2)
    return kinds
def count(b): return b.count(HOME) + b.count(SCR)
# every redaction is line-local (no pattern crosses a newline), so main's copy is rebuilt line by line (door 4708 A5)
DISCLOSURE = re.compile(rb"\*Landed copy[^\n]*\*\n\n")
def align(raw, M):
    """The length of the raw prefix that main's copy M is made of: each raw line redacted, with this script's own disclosure paragraphs skipped wherever they were inserted; None if M is not that."""
    pos = k = 0; lines = raw.splitlines(keepends=True)
    for line in lines:
        r = redact(line)
        while pos < len(M) and not M.startswith(r, pos):
            d = DISCLOSURE.match(M, pos)
            if not d: return None
            pos = d.end()
        if pos == len(M): return k
        pos += len(r); k += len(line)
    # ponytail: main's copy ending inside a line, or running past the source, is refused, never guessed; realign the last line by characters if a copy ever lands mid-line
    return k if pos == len(M) else None
def count_name(b): return len(_NAME.findall(b)) if _NAME else 0
def count_email(b): return sum(1 for m in _pii.EMAIL.finditer(b) if _refused(m))
out = pathlib.Path(W) / dst
# every copy is redacted and disclosed, whatever its destination (records door 4562, B1: the evidence/-only rule let seven exchange/ copies and a handoff note land unredacted on #248)
on_main = subprocess.run(["git", "-C", W, "cat-file", "-e", f"origin/main:{dst}"], capture_output=True).returncode == 0
red = redact(raw)
if on_main:
    M = subprocess.run(["git", "-C", W, "show", f"origin/main:{dst}"], capture_output=True, check=True).stdout
    k = align(raw, M)
    if k is None:
        print(f"REFUSED: main's copy of {dst} is not the report as the agent wrote it (redacted, with this script's disclosures) up to some line — the earlier text changed; inspect by hand, never overwrite"); sys.exit(2)
    tail_raw = raw[k:]; kinds = gate(tail_raw, raw[:k].count(b"\n") + 1); np_tail = len(kinds)
    n_tail = count(tail_raw); ne_tail = count_email(tail_raw); nn_tail = count_name(tail_raw); tail = redact(tail_raw)
    if np_tail:
        tail = (f"*Landed copy, appended section: {np_tail} phone-shaped token(s) the person-data guard refuses are written with a middle dot after their fifth digit in this section, every digit kept (a marked redaction), each named by the landing's --machine-numbers list ({'; '.join(kinds)}).*\n\n").encode() + tail
    if nn_tail:
        tail = (f"*Landed copy, appended section: {nn_tail} occurrence(s) of the co-founder's name are written as [the co-founder] in this section (records door 4578, B2).*\n\n").encode() + tail
    if ne_tail:
        tail = (f"*Landed copy, appended section: {ne_tail} address-shaped token(s) the person-data guard refuses are written as [an address-shaped token the person-data guard refuses, redacted] in this section.*\n\n").encode() + tail
    if n_tail:
        tail = (f"*Landed copy, appended section: {n_tail} occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this section (records door 4537, B4: the account name in such a path is person-data by shape)" + ("; the first line's count covers the copy landed before this section" if M.startswith(b"*Landed copy") else "") + ".*\n\n").encode() + tail
    out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(M + tail); print(f"  extended: {dst} (main's {len(M)} bytes kept as a byte-prefix; {len(tail)} bytes appended; redacted in the appended section: account-name occurrences {n_tail}, address-shaped tokens {ne_tail}, co-founder-name occurrences {nn_tail}, phone-shaped tokens marked {np_tail})")
else:
    kinds = gate(raw, 1); np_ = len(kinds)
    n = count(raw); nn = count_name(raw); ne = count_email(raw)
    parts = []
    if ne: parts.append(f"{ne} address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay")
    if n: parts.append(f"{n} occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape)")
    if nn: parts.append(f"{nn} occurrence(s) of the co-founder's name are written as [the co-founder] (records door 4578, B2; whether a first name alone is inside the class is the founder's fork 1)")
    if np_: parts.append(f"{np_} phone-shaped token(s) the person-data guard refuses are written with a middle dot after their fifth digit, every digit kept (a marked redaction), each named by the landing's --machine-numbers list ({'; '.join(kinds)})")
    head = (f"*Landed copy: " + "; ".join(parts) + " in this copy; nothing else differs from the report the agent wrote.*\n\n").encode() if parts else b""
    out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(head + red); print(f"  new: {dst} (account-name occurrences redacted: {n}; co-founder-name occurrences redacted: {nn}; address-shaped tokens redacted: {ne}; phone-shaped tokens marked: {np_})")
