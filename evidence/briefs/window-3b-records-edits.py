# 3b window — records edits only (inventory move + F-009 (B) sharpening). Usage: python3 window-3b-records-edits.py <dir>
import sys
D=sys.argv[1]
# 1. FORK_INVENTORY.md: move the F-009 clause from the COMPOSITION tail to Batch 2 (beside F-007/F-008)
p=f"{D}/FORK_INVENTORY.md"; t=open(p,encoding="utf-8").read()
clause_start=t.rfind(" · **F-009 (added 2026-09-02, FORKS.md)**")
assert clause_start>0, "F-009 tail clause not found"
clause_end=t.find("\n", clause_start); clause_end = len(t) if clause_end<0 else clause_end
clause=t[clause_start:clause_end]
assert "Today's build is neither" in clause, "F-009 clause lacks its tail"
t=t[:clause_start]+t[clause_end:]                       # remove from the tail
k=t.find("**F-008 (added 2026-09-02, FORKS.md)**"); assert k>0, "F-008 batch-2 clause not found"
line_end=t.find("\n", k); assert line_end>0
assert "console close — Today's build is neither" in t[k:line_end], "F-008 clause tail missing"
t=t[:line_end]+clause+t[line_end:]                       # append beside F-008 on the batch-2 line
assert t.count("**F-009 (added 2026-09-02, FORKS.md)**")==1, "F-009 clause count != 1 after move"
open(p,"w",encoding="utf-8").write(t)
# 2. FORKS.md: one sentence on F-009 option (B) — the driven YES collision
q=f"{D}/FORKS.md"; f=open(q,encoding="utf-8").read()
i=f.find("## F-009 ·"); assert i>0, "F-009 section not found"
anchor="  collision with STOP/START/HELP handling in the same webhook — a new\n  free-text classification surface on a safety channel. Buys: no new page."
j=f.find(anchor, i); assert j>0, "F-009 (B) anchor not found"
add=("  collision with STOP/START/HELP handling in the same webhook — a new\n"
     "  free-text classification surface on a safety channel; driven at `bee235f`,\n"
     "  `sms_inbound` already treats a bare `YES` as a START synonym, so the natural\n"
     "  affirmative reply is pre-empted by consent handling. Buys: no new page.")
f=f[:j]+add+f[j+len(anchor):]
assert f.count("bare `YES` as a START synonym")==1
open(q,"w",encoding="utf-8").write(f)
print("records edits applied")
