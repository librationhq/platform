"""Door 4678's σ applier: one exact one-hunk replacement in the SCRATCH worktree's
handoff.py; refuses unless the target occurs exactly once. Never the maker's worktree."""
import sys
from pathlib import Path
S = Path(sys.argv[1]); name = sys.argv[2]
f = S / "wt/packages/spine/triage/handoff.py"
assert "gh-cut-c-performer-4677" not in str(f.resolve()), "never the maker's worktree"
SIGMAS = {
 # (i) C-W16a: settle `pending` regardless of eh_invalid_reason
 "w16a": ('                        ("pending" if reason is None else "cancelled", t, attempt))',
          '                        ("pending", t, attempt))'),
 # (ii) C-W11: trust the nomination, skip the re-read's qualification under ROWS(ep)
 "w11": ('''                " WHERE h.tenant_id=%s AND h.episode_id=%s AND h.phase IN ('queued','awaiting_human')"
                " AND NOT h.recovery_pending AND h.next_due_at<=clock_timestamp() AND NOT EXISTS("
                "SELECT 1 FROM spine.emergency_handoff_attempts y JOIN spine.emergency_handoff_outbox z"
                " ON (z.tenant_id,z.attempt_id)=(y.tenant_id,y.attempt_id) WHERE y.tenant_id=h.tenant_id"
                " AND y.episode_id=h.episode_id AND z.state IN ('claimed','reconcile'))", (t, ep)).fetchone()''',
         '''                " WHERE h.tenant_id=%s AND h.episode_id=%s", (t, ep)).fetchone()'''),
 # (iii) C-W29: drop pass 4's phase filter
 "w29": ('''    " AND h.phase IN ('queued','awaiting_human')"\n    " AND NOT h.recovery_pending AND h.next_due_at<=clock_timestamp()"''',
         '''    " AND NOT h.recovery_pending AND h.next_due_at<=clock_timestamp()"'''),
 # (iv) C-W8: D calls accept instead of lookup
 "w8": ('        seen = fake.lookup(tenant_id=t, attempt_id=attempt, request_sha256=digest)\n        _observe(cur, t, attempt, store, digest, seen)\n        if seen.status == "not_seen":',
        '        seen = fake.accept(bytes.fromhex(cur.execute("SELECT request_canonical_hex FROM spine.emergency_handoff_attempts WHERE tenant_id=%s AND attempt_id=%s", (t, attempt)).fetchone()[0]), entry=canonical({"entry_at_db": "2026-01-01T00:00:00Z", "first_due_at_db": "2026-01-01T00:01:00Z", "permit_id": "00000000-0000-4000-8000-000000000099", "lease_generation": 1, "entry_epoch": {"sigma": 1}}))\n        _observe(cur, t, attempt, store, digest, seen)\n        if seen.status == "not_seen":'),
 # (v) C-W13: drop the isolation_level check
 "w13": ('    if conn.isolation_level not in (None, psycopg.IsolationLevel.READ_COMMITTED):\n        _fail("connection_contract", "This act requires READ COMMITTED.")\n    _connection(conn)',
         '    _connection(conn)'),
}
old, new = SIGMAS[name]
text = f.read_text()
n = text.count(old)
assert n == 1, (name, n)
f.write_text(text.replace(old, new))
print("applied", name)
