#!/usr/bin/env python3
"""The founder's act on the sealed set (ruling 99 of 2026-09-24; extended by rulings 106 and 107 of 2026-09-25): ONE pointer paragraph,
byte-identical in AGENTS.md and CLAUDE.md (the mirrored pair; ruling 4 of 2026-09-05), placed after the paragraph
"**The constitution binds first.** …" in both. If a file POINTER.md sits beside this script, ITS text (his own words, one paragraph ending in a newline) is placed instead of the
proposal below. Refuses on a dirty tree, on an anchor that does not occur exactly once in each file, if the paragraph is already
present, or if `exchange/CAPABILITY_LEDGER.md` is not in the tree (the paragraph names it; it lands with unit M-2). Runs the mirror test afterwards. Run from the worktree's top level.
"""
import pathlib, re, subprocess, sys
ROOT = pathlib.Path.cwd()
def die(m): print("REFUSED:", m); sys.exit(2)
LINE = ("**The testing doctrine binds every agent (ruling 99 of 2026-09-24):** `exchange/TESTING_DOCTRINE.md` — "
        "enumerate the ways a thing can fail before writing it, then the code, then the witness that bites, red first; "
        "end-to-end tests are the primary verdict and end in a verifiable artifact; a test of a part in isolation exists "
        "only as the named witness of a written failure mode; a test is deleted only as a checker change with the "
        "evidence the doctrine requires. **The ledger's tail role is retired (rulings 106 and 107 of 2026-09-25):** the live "
        "state is `session/HANDOFF_LOG.md`, newest at the bottom; the open goals are the red rows of `exchange/CAPABILITY_LEDGER.md`, "
        "kept honest by the oracle; `fix_plan.md`'s head and tail banners are history, not the restore point.\n")
HERE = pathlib.Path(__file__).resolve().parent
if (HERE/"POINTER.md").is_file(): LINE = (HERE/"POINTER.md").read_text(encoding="utf-8")
ANCHOR = re.compile(r"(\*\*The constitution binds first\.\*\*.*?\n)\n", re.S)
top = subprocess.run(["git","rev-parse","--show-toplevel"],capture_output=True,text=True)
if top.returncode!=0 or pathlib.Path(top.stdout.strip()).resolve()!=ROOT: die("run this from the worktree's top level (git rev-parse --show-toplevel)")
st = subprocess.run(["git","status","--porcelain"],capture_output=True,text=True)
if st.returncode!=0: die("git status failed; not a git worktree?")
if st.stdout.strip(): die("dirty tree; commit or set aside first")
if not (ROOT/"exchange"/"CAPABILITY_LEDGER.md").is_file(): die("exchange/CAPABILITY_LEDGER.md is not in this tree: the paragraph names it; land unit M-2 first")
if not LINE.endswith("\n") or "\n" in LINE[:-1]: die("the paragraph must be one line ending in a newline")
# every check on both files first; then both writes
staged = {}
for name in ("AGENTS.md","CLAUDE.md"):
    p = ROOT/name; t = p.read_text(encoding="utf-8")
    if LINE in t: die(f"{name}: the pointer is already present")
    hits = ANCHOR.findall(t)
    if len(hits)!=1: die(f"{name}: the anchor occurs {len(hits)}× (expected 1)")
    staged[name] = ANCHOR.sub(lambda m: m.group(1)+"\n"+LINE+"\n", t, count=1)
for name, new in staged.items():
    (ROOT/name).write_text(new, encoding="utf-8"); print("placed in", name)
r = subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_door_files"],capture_output=True,text=True)
out=(r.stderr or r.stdout).strip().splitlines(); print("mirror test:", "OK" if r.returncode==0 else "FAILED", out[-1] if out else "(no output)")
sys.exit(r.returncode)
