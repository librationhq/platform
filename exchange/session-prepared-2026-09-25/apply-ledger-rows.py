#!/usr/bin/env python3
"""The hand's ledger append for rulings 115–118 (2026-09-25), applied to a checkout's exchange/CAPABILITY_LEDGER.md:
supersede G-J1-b (ruling 116 answered its question) and append four rows in their class blocks; then the caller regenerates
the counts block from the test's own __main__ and runs the module. Usage: python3 apply-ledger-rows.py <worktree> <pr-number-or-'this landing'>"""
import sys, pathlib, re
W = pathlib.Path(sys.argv[1]); landing = sys.argv[2] if len(sys.argv) > 2 else "this landing"
p = W / "exchange" / "CAPABILITY_LEDGER.md"; t = p.read_text(encoding="utf-8")
# 1. supersede G-J1-b in place (append-only in spirit: the row stays, its state and evidence change)
rows = t.splitlines()
def find(prefix):
    idx = [i for i, l in enumerate(rows) if l.startswith(prefix)]
    assert len(idx) == 1, (prefix, idx); return idx[0]
i = find("| G-J1-b |"); cells = [c.strip() for c in rows[i].strip().strip("|").split("|")]
assert cells[-1] == "WAITS-FOUNDER", cells[-1]
cells[-2] = "exchange/RULINGS_2026-09-25.md; exchange/DOCKET-2026-09-25.md"  # ruling 116 answered the question this row waited on; the docket names the landing
cells[-1] = "SUPERSEDED→G-J1-b2"
rows[i] = "| " + " | ".join(cells) + " |"
new = {
 "journey": [
  "| G-J1-b2 | journey | Email opt-out is per channel, as today (ruling 116): \"email opt-out arrives with the first email's own link\". Not built: no production route lets a member opt out of email before a first email (ruling 116's own question) and the email body has no opt-out logic (door 4537 A6). Owed: the opt-out link in every first email and the witness that using it withholds email and nothing else | — |  | n/a | exchange/RULINGS_2026-09-25.md | RED |",
  "| J-1.outsider | journey | Failure path, the outside reporter (ruling 117): a card with no dispatched audience re-enters triage with the reporter told so; the reporter is never left with silence. One unit after U11i's return lands | — |  | n/a | exchange/RULINGS_2026-09-25.md | RED |",
 ],
 "loop": [
  "| L-S4.machine-done | loop | Machine-`done` stays (ruling 115): a `system_job` may assert `work_done` with itself named as the actor, and the proof records that no human asserted the completion. Owed: the witness for both clauses on the sealed event and in the export a stranger verifies | — |  | n/a | unsettled: the store accepts a machine done today (docket 2026-09-24 line 22) but whether the sealed event names `system_job` and the proof says no human asserted it is not established; a witness unit is owed (ruling 115) | AMBER |",
  "| L-S7.zero-audience | loop | The zero-audience rest (ruling 118): a card whose audience count is zero after `protect_complete` rests as `resolved_pending_proof` only when no draft is armed and no recall is in flight; otherwise it stays active and says why — evaluate on every act (U11f part 2's shape). The proof never claims protection a recall undid | — |  | n/a | exchange/RULINGS_2026-09-25.md | RED |",
 ],
}
# 2. append each row after the last row of its class
for cls, lines in new.items():
    last = max(i for i, l in enumerate(rows) if re.match(r"^\| [^|]+ \| " + cls + r" \|", l))
    for k, line in enumerate(lines): rows.insert(last + 1 + k, line)
txt="\n".join(rows)+"\n"
note="*Note, 2026-09-25 (records door 4537, A7): `exchange/investigations/capability-map-INV-4526.md` lands with two restoration notes at its head (the reboot of 07:30 IST); the pinned digest `2483f33da7a73bfb…` is of its body, lines 3–770; the whole file hashes `f70824a4b17de7f4…`.*\n"
i=txt.index("\n## What a row is"); txt=txt[:i]+"\n"+note+txt[i:]
p.write_text(txt, encoding="utf-8")
print("ledger: G-J1-b superseded; 4 rows appended (journey 2, loop 2); the map's pin note added")
