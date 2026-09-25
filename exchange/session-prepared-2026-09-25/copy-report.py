#!/usr/bin/env python3
"""Copy one agent report into a landing worktree. Evidence copies redact the build machine's account name (records door 4537, B4) and say so. A copy already on main keeps main's bytes as a byte-prefix and is only appended to (the CI records door's 3b on #232: a landed disclosure line is never rewritten)."""
import sys, os, pathlib, subprocess
src, dst, W = sys.argv[1:4]; user = os.environ["USER"].encode()
HOME = b"/Users/" + user; SCR = b"-Users-" + user
raw = pathlib.Path(src).read_bytes()
def redact(b): return b.replace(HOME, b"~").replace(SCR, b"-Users-<user>")
def count(b): return b.count(HOME) + b.count(SCR)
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
    tail_raw = raw[k:]; n_tail = count(tail_raw); tail = redact(tail_raw)
    if n_tail:
        tail = (f"*Landed copy, appended section: {n_tail} occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this section (records door 4537, B4: the account name in such a path is person-data by shape); the first line's count covers the copy landed before this section.*\n\n").encode() + tail
    out.write_bytes(M + tail); print(f"  extended: {dst} (main's {len(M)} bytes kept as a byte-prefix; {len(tail)} bytes appended; account-name occurrences redacted in the appended section: {n_tail})")
else:
    n = count(raw)
    head = (f"*Landed copy: {n} occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*\n\n").encode() if n else b""
    out.write_bytes(head + red); print(f"  new: {dst} (account-name occurrences redacted: {n})")
