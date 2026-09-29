"""Door 4678 re-check σ applier: one exact one-hunk replacement in the SCRATCH worktree
(…/4678/recheck/wt); refuses unless the target occurs exactly once."""
import sys
from pathlib import Path
S = Path(sys.argv[1]); name = sys.argv[2]
f = S / "recheck/wt/packages/spine/triage/handoff.py"
assert "gh-cut-c-performer" not in str(f.resolve())
SIGMAS = {
 # E-W1 (R1): drop sweep's entry check
 "ew1": ('    with conn.cursor() as cur:  # R1: the enclosure, before any nomination or write\n'
         '        assert_session_tenant(cur, t)\n        _fictional(cur, t)\n', ''),
 # E-W5 (R3): pass 5's owed loop without _isolated
 "ew5": ('        _isolated(conn, t, ep, out, lambda: _page_owed(conn, t, ep, contact, ack, pages), classify=False)',
         '        _page_owed(conn, t, ep, contact, ack, pages)'),
 # E-W6 (R5): the latest attempt, whatever its index
 "ew6": ('_CURRENT = "(a.attempt_id IS NULL OR a.contact_index=h.contact_index)"',
         '_CURRENT = "true"'),
 # E-W6b (R5 keeps what worked): forget the no-attempt case
 "ew6b": ('_CURRENT = "(a.attempt_id IS NULL OR a.contact_index=h.contact_index)"',
          '_CURRENT = "(a.contact_index=h.contact_index)"'),
 # E-W7 (R6): drop the IDLE check in _enter
 "ew7": ('        _unless_idle(conn)\n        if conn.closed:  # as U8: nothing is written; the world path reconnects',
         '        if conn.closed:  # as U8: nothing is written; the world path reconnects'),
}
old, new = SIGMAS[name]
text = f.read_text()
assert text.count(old) == 1, (name, text.count(old))
f.write_text(text.replace(old, new))
print("applied", name)
