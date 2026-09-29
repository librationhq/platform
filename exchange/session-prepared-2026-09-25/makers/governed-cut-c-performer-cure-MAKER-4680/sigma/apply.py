"""Maker 4680's σ apparatus: one exact replacement per sabotage, in the scratch worktree only."""
import sys
H = 'packages/spine/triage/handoff.py'
W = 'packages/spine/worker.py'
SIGMA = {
    # R1's hunk: sweep's entry check removed
    'R1': (H, "    with conn.cursor() as cur:  # R1: the enclosure, before any nomination or write\n"
              "        assert_session_tenant(cur, t)\n        _fictional(cur, t)\n", ""),
    # R2's hunk: the owed-page transaction without its PRE(t) prelude
    'R2': (H, "        _pre(cur, t)\n        _rows(cur, t, ep)\n        row = cur.execute(\"SELECT h.card_id,h.page_status",
              "        assert_session_tenant(cur, t)\n        _rows(cur, t, ep)\n        row = cur.execute(\"SELECT h.card_id,h.page_status"),
    # R3's hunk: pass 5's owed loop without _isolated
    'R3': (H, "        _isolated(conn, t, ep, out, lambda: _page_owed(conn, t, ep, contact, ack, pages), classify=False)\n",
              "        _page_owed(conn, t, ep, contact, ack, pages)\n"),
    # R4's hunk: the organ statement calls sweep directly again
    'R4': (W, "          lambda: _handoff(conn, tenant_id=tenant_id, fake=handoff_fake,\n                           claimant=claimant))",
              "          lambda: sweep(conn, tenant_id=tenant_id, fake=handoff_fake,\n                        claimant=claimant))"),
    # R5's hunk, reverted: the latest attempt whatever its index
    'R5': (H, '_CURRENT = "(a.attempt_id IS NULL OR a.contact_index=h.contact_index)"', '_CURRENT = "true"'),
    # the restoration arm restores nothing (E-W6b's σ)
    'R5x': (H, '_CURRENT = "(a.attempt_id IS NULL OR a.contact_index=h.contact_index)"', '_CURRENT = "false"'),
    # R6's _enter hunk
    'R6a': (H, "            raise  # rolled back; after a call, D reconciles by lookup once the lease expires\n        _unless_idle(conn)\n",
               "            raise  # rolled back; after a call, D reconciles by lookup once the lease expires\n"),
    # R6's _intent hunk
    'R6b': (H, "                    intent[0], intent[1])\n        _unless_idle(conn)\n",
               "                    intent[0], intent[1])\n"),
}
name = sys.argv[1]
path, old, new = SIGMA[name]
text = open(path).read()
assert text.count(old) == 1, (name, text.count(old))
open(path, 'w').write(text.replace(old, new))
print('applied', name, path)
