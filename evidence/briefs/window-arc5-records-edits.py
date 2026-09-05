# ARC 5 window — records edits: (1) the F-010 (A) precision amendment (strike-and-amend in place) in FORKS.md + FORK_INVENTORY.md; (2) F-011 appended after F-010, header 4→5, inventory clause beside F-010. Usage: python3 window-arc5-records-edits.py <dir> <F-011 entry file>
import sys
D, E = sys.argv[1], sys.argv[2]
q = f"{D}/FORKS.md"; f = open(q, encoding="utf-8").read()
i = f.find("## F-010 ·"); assert i > 0, "F-010 section not found"
old = ("**(A) The machine's class stands, and the record says so.** `walk.py`\n"
       "  seals the leaf it routed on into `route.resolved`'s payload (additive —\n")
new = ("**(A) The machine's class stands, and the record says so.** ~~`walk.py`~~\n"
       "  **`route/apply.py::route_card` — handed the leaf by `walk.py` (the #91\n"
       "  records door, 2026-09-02: the caller was named as the sealer)** seals\n"
       "  the leaf it routed on into `route.resolved`'s payload (additive —\n")
assert f.count(old) == 1 and f.find(old) > i, "F-010 (A) span not found once inside F-010"
f = f.replace(old, new, 1); assert f.count("~~`walk.py`~~") == 1
old_hdr = "**Open forks: 4 (F-007, opened 2026-09-01; F-008, opened 2026-09-02; F-009, opened 2026-09-02; F-010, opened 2026-09-02)"
new_hdr = "**Open forks: 5 (F-007, opened 2026-09-01; F-008, opened 2026-09-02; F-009, opened 2026-09-02; F-010, opened 2026-09-02; F-011, opened 2026-09-02)"
assert f.count(old_hdr) == 1, "FORKS header not found once"; f = f.replace(old_hdr, new_hdr, 1)
last = f.rfind("\n## "); assert f[last+1:].startswith("## F-010 ·"), "F-010 is not the last section"
assert "## F-011" not in f, "F-011 already present"
entry = open(E, encoding="utf-8").read().rstrip("\n") + "\n"
f = f.rstrip("\n") + "\n\n" + entry; assert f.count("## F-011 ·") == 1
open(q, "w", encoding="utf-8").write(f)
p = f"{D}/FORK_INVENTORY.md"; t = open(p, encoding="utf-8").read()
old2 = "*Rec 1* (A) the machine's class stands: `walk.py` seals the leaf it routed on"
new2 = "*Rec 1* (A) the machine's class stands: ~~`walk.py`~~ **`route/apply.py::route_card`** seals the leaf it routed on"
assert t.count(old2) == 1, "inventory F-010 phrase not found once"; t = t.replace(old2, new2, 1)
k = t.find("**F-010 (added 2026-09-02, FORKS.md)**"); assert k > 0
line_end = t.find("\n", k); assert line_end > 0; assert "**F-011" not in t
clause = (" · **F-011 (added 2026-09-02, FORKS.md)** does a roster withdrawal during a hold withhold the held row? — "
          "*Rec 1* (A) the roster's word wins at the drive: re-resolve the live contact and withhold `no_endpoint` when none exists · "
          "*Rec 2* (B) the row's frozen address is the identity; send — "
          "Today's build is neither: arc 5 sends to the frozen address, as HEAD did")
t = t[:line_end] + clause + t[line_end:]; assert t.count("**F-011 (added 2026-09-02, FORKS.md)**") == 1
open(p, "w", encoding="utf-8").write(t)
print("records edits applied: F-010 (A) amended; F-011 appended after F-010; header 4→5; two inventory edits on the Batch-2 line")
