#!/usr/bin/env bash
# THE PROOF the architecture exists for: pause in one harness, resume in another.
#
# Run AFTER the architecture merges. It clones main to a path the state file does
# not name, and drives the instrument there — because "works on the machine that
# built it" is exactly what this landing was refused for once already.
#
# Usage: bash prove-pause-resume.sh
set -uo pipefail
D="${LIBRATION_REPO:-/Users/deepankerseth/Work/Libration AI Platform}"
T="$(mktemp -d /tmp/resume-proof.XXXXXX)"
fail=0
say() { printf '%s\n' "$*"; }
ck()  { if [ "$2" = "$3" ]; then say "  ✓ $1: $2"; else say "  ✗ $1: got $2, want $3"; fail=$((fail+1)); fi; }

say "== 1 · a clone at a path the state file does not name =="
git -C "$D" rev-parse --short HEAD | sed 's/^/     source tip: /'
# CLONE MAIN EXPLICITLY. `git clone <path>` takes the source's CURRENT HEAD, and
# after a gate the source sits on the landing branch — so a plain clone would test
# the branch and call it main. Caught by dry-running this script before the merge.
git clone -q --branch main "$D" "$T/clone" || { say "  ✗ clone of main failed"; exit 1; }
say "     clone at: $T/clone"
ck "clone is on main" "$(git -C "$T/clone" rev-parse --abbrev-ref HEAD)" "main"
ck "clone tip == origin/main" "$(git -C "$T/clone" rev-parse --short HEAD)" "$(git -C "$D" rev-parse --short origin/main)"

say ""
say "== 2 · the door and the instrument arrived =="
for f in START_HERE.md tools/session.py session/STATE.toml session/HANDOFF_LOG.md; do
  [ -f "$T/clone/$f" ] && say "  ✓ $f" || { say "  ✗ $f MISSING"; fail=$((fail+1)); }
done
ck "adapters" "$(ls "$T/clone"/session/harness/*.md 2>/dev/null | wc -l | tr -d ' ')" "9"
ck "rule dirs" "$(ls -d "$T/clone"/.cursor "$T/clone"/.devin "$T/clone"/.windsurf 2>/dev/null | wc -l | tr -d ' ')" "3"

say ""
say "== 3 · the instrument runs IN THE CLONE, with no ambient help =="
cd "$T/clone" || exit 1
for cmd in "--help" "status" "docket" "verify"; do
  out="$(env -u LIBRATION_REPO -u LIBRATION_SESSION_REPO python3 tools/session.py $cmd 2>&1)"
  rc=$?
  n=$(printf '%s' "$out" | wc -l | tr -d ' ')
  say "  session.py $cmd -> exit $rc, $n lines"
  printf '%s\n' "$out" | tail -3 | sed 's/^/       /'
done

say ""
say "== 4 · verify's own accounting, from the clone =="
env -u LIBRATION_REPO python3 tools/session.py verify 2>&1 | grep -E 'checks hold|FAILED|WARN' | sed 's/^/  /'

say ""
say "== 5 · the mirror holds in the clone =="
python3 - "$T/clone" <<'PY'
import sys, os
c = sys.argv[1]
def body(p):
    out, skip = [], False
    for l in open(os.path.join(c, p), encoding="utf-8"):
        if l.startswith("## HARNESS BLOCK:"): skip = True; continue
        if l.startswith("## END HARNESS BLOCK"): skip = False; continue
        if not skip: out.append(l)
    return "".join(out).encode()
a, b = body("AGENTS.md"), body("CLAUDE.md")
print(f"  {'✓' if a==b else '✗'} shared body identical: {len(a)} bytes")
PY

say ""
say "== 6 · the three suites pass in the clone =="
env -u LIBRATION_REPO python3 -m unittest packages.spine.tests.test_session_tool \
    packages.spine.tests.test_door_files packages.spine.tests.test_adapter_sources 2>&1 | tail -3 | sed 's/^/  /'

say ""
say "== 7 · NOTHING SKIPS — the defect CI caught, retested here =="
env -u LIBRATION_REPO python3 -m unittest packages.spine.tests.test_suite_integrity 2>&1 | tail -3 | sed 's/^/  /'

say ""
if [ "$fail" = "0" ]; then say "PROOF: structural checks passed. Clone kept at $T/clone for the cold agent."
else
  say "PROOF: $fail structural check(s) FAILED. Clone at $T/clone"
  # A records door found this printing FAILED and exiting 0. A proof that
  # cannot fail its caller is not a proof.
  echo "$T/clone" > /tmp/resume-proof-clone.txt
  exit 1
fi
echo "$T/clone" > /tmp/resume-proof-clone.txt
