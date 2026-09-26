#!/usr/bin/env python3
"""Copy one agent report into a landing worktree. Evidence copies redact the build machine's account name (records door 4537, B4) and say so. A copy already on main keeps main's bytes as a byte-prefix and is only appended to (the CI records door's 3b on #232: a landed disclosure line is never rewritten)."""
import sys, os, pathlib, subprocess
src, dst, W = sys.argv[1:4]; user = os.environ["USER"].encode()
HOME = b"/Users/" + user; SCR = b"-Users-" + user
raw = pathlib.Path(src).read_bytes()
import glob, re
# the co-founder's name is never written in this script: it is derived from the memory file's slug outside the repository (records door 4578 B2; records door 4604 B2)
_slug = [pathlib.Path(f).stem for f in glob.glob(os.path.expanduser("~/.claude/projects/-Users-deepankerseth/memory/libration-cofounder-*.md"))]
_NAME = re.compile(rb"\b" + rb"( ".join(re.escape(w.capitalize().encode()) for w in _slug[0].split("-")[2:]) + rb")?\b", re.I) if _slug else None
# the person-data guard's own email rule, imported from the landing worktree so the copy redacts exactly what the landing checker refuses (registered fictional domains stay)
sys.path.insert(0, W)
from packages.spine import pii as _pii
def _refused(m): return not _pii.registered_email(m.group(0))
def redact(b):
    b = b.replace(HOME, b"~").replace(SCR, b"-Users-<user>")
    b = _NAME.sub(b"[the co-founder]", b) if _NAME else b
    return _pii.EMAIL.sub(lambda m: b"[an address-shaped token the person-data guard refuses, redacted]" if _refused(m) else m.group(0), b)
def count(b): return b.count(HOME) + b.count(SCR)
def count_name(b): return len(_NAME.findall(b)) if _NAME else 0
def count_email(b): return sum(1 for m in _pii.EMAIL.finditer(b) if _refused(m))
out = pathlib.Path(W) / dst; out.parent.mkdir(parents=True, exist_ok=True)
# every copy is redacted and disclosed, whatever its destination (records door 4562, B1: the evidence/-only rule let seven exchange/ copies and a handoff note land unredacted on #248)
on_main = subprocess.run(["git", "-C", W, "cat-file", "-e", f"origin/main:{dst}"], capture_output=True).returncode == 0
red = redact(raw)
if on_main:
    M = subprocess.run(["git", "-C", W, "show", f"origin/main:{dst}"], capture_output=True, check=True).stdout
    B = M[M.index(b"\n\n") + 2:] if M.startswith(b"*Landed copy") else M
    if not red.startswith(B):
        print(f"REFUSED: main's copy of {dst} is not a byte-prefix of the report as the agent wrote it (redacted) — the earlier text changed; inspect by hand, never overwrite"); sys.exit(2)
    # the raw prefix that redacts to B: try each possible occurrence count
    k = next((len(B) + n * (len(HOME) - 1) for n in range(count(raw) + 1) if redact(raw[:len(B) + n * (len(HOME) - 1)]) == B), None)
    if k is None:
        print(f"REFUSED: could not align the raw report with main's copy of {dst}"); sys.exit(2)
    tail_raw = raw[k:]; n_tail = count(tail_raw); ne_tail = count_email(tail_raw); tail = redact(tail_raw)
    if ne_tail:
        tail = (f"*Landed copy, appended section: {ne_tail} address-shaped token(s) the person-data guard refuses are written as [an address-shaped token the person-data guard refuses, redacted] in this section.*\n\n").encode() + tail
    if n_tail:
        tail = (f"*Landed copy, appended section: {n_tail} occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this section (records door 4537, B4: the account name in such a path is person-data by shape); the first line's count covers the copy landed before this section.*\n\n").encode() + tail
    out.write_bytes(M + tail); print(f"  extended: {dst} (main's {len(M)} bytes kept as a byte-prefix; {len(tail)} bytes appended; account-name occurrences redacted in the appended section: {n_tail})")
else:
    n = count(raw); nn = count_name(raw); ne = count_email(raw)
    parts = []
    if ne: parts.append(f"{ne} address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay")
    if n: parts.append(f"{n} occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape)")
    if nn: parts.append(f"{nn} occurrence(s) of the co-founder's name are written as [the co-founder] (records door 4578, B2; whether a first name alone is inside the class is the founder's fork 1)")
    head = (f"*Landed copy: " + "; ".join(parts) + " in this copy; nothing else differs from the report the agent wrote.*\n\n").encode() if parts else b""
    out.write_bytes(head + red); print(f"  new: {dst} (account-name occurrences redacted: {n}; co-founder-name occurrences redacted: {nn}; address-shaped tokens redacted: {ne})")
