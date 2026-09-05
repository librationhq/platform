# 4a window — records edits: F-010 into FORKS.md (after F-009, at EOF) + header count; inventory clause beside F-009. Usage: python3 window-4a-records-edits.py <dir> <entry-file>
import sys
D, E = sys.argv[1], sys.argv[2]
q = f"{D}/FORKS.md"; f = open(q, encoding="utf-8").read()
old_hdr = "**Open forks: 3 (F-007, opened 2026-09-01; F-008, opened 2026-09-02; F-009, opened 2026-09-02)"
new_hdr = "**Open forks: 4 (F-007, opened 2026-09-01; F-008, opened 2026-09-02; F-009, opened 2026-09-02; F-010, opened 2026-09-02)"
assert f.count(old_hdr) == 1, "FORKS header not found once"
f = f.replace(old_hdr, new_hdr, 1)
last = f.rfind("\n## "); assert f[last+1:].startswith("## F-009 ·"), "F-009 is not the last section"
assert "## F-010" not in f, "F-010 already present"
entry = open(E, encoding="utf-8").read().rstrip("\n") + "\n"
f = f.rstrip("\n") + "\n\n" + entry
assert f.count("## F-010 ·") == 1
open(q, "w", encoding="utf-8").write(f)
p = f"{D}/FORK_INVENTORY.md"; t = open(p, encoding="utf-8").read()
k = t.find("**F-009 (added 2026-09-02, FORKS.md)**"); assert k > 0, "F-009 inventory clause not found"
line_end = t.find("\n", k); assert line_end > 0
assert "**F-010" not in t, "F-010 clause already present"
clause = (" · **F-010 (added 2026-09-02, FORKS.md)** how does a machine-routed card (no ratified class on its chain) get its issue class for verification? — "
          "*Rec 1* (A) the machine's class stands: `walk.py` seals the leaf it routed on and attestation reads it as `leaf_source: machine` · "
          "*Rec 2* (B) a human names the class first (widen §5.9's ratify to `active`, or a triage hold at attestation) — "
          "Today's build is neither: arc 4a refuses the card and it has no lawful exit")
t = t[:line_end] + clause + t[line_end:]
assert t.count("**F-010 (added 2026-09-02, FORKS.md)**") == 1
open(p, "w", encoding="utf-8").write(t)
print("records edits applied: F-010 appended after F-009; header 3→4; inventory clause on the Batch-2 line")
