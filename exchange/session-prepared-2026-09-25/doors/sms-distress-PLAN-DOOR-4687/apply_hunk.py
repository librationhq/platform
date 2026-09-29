"""Scratch measurement only: apply PLAN 4683 §1.2's constant and two-line loop, verbatim."""
import pathlib, sys
p = pathlib.Path(sys.argv[1]) / "packages/spine/triage/handoff.py"
s = p.read_text()
anchor_c = ('    " ORDER BY c.created_at,c.card_id LIMIT %s")\n'
            '#: Pass 2a: a state the guard can move now')
const = ('_SMS_ONLY_ENGAGED = (\n'
         '  "SELECT c.card_id FROM spine.cards c WHERE c.tenant_id=%s AND c.overlay=\'engaged\'"\n'
         '  " AND EXISTS(SELECT 1 FROM spine.reports r WHERE r.tenant_id=c.tenant_id"\n'
         '  " AND r.card_id=c.card_id AND r.source_channel=\'member_sms\')"\n'
         '  " AND NOT EXISTS(SELECT 1 FROM spine.reports r WHERE r.tenant_id=c.tenant_id"\n'
         '  " AND r.card_id=c.card_id AND r.source_channel<>\'member_sms\')"\n'
         '  " AND NOT EXISTS(SELECT 1 FROM spine.emergency_handoffs h"\n'
         '  " WHERE h.tenant_id=c.tenant_id AND h.card_id=c.card_id)"\n'
         '  " ORDER BY c.created_at,c.card_id LIMIT %s")\n')
assert s.count(anchor_c) == 1
s = s.replace(anchor_c, anchor_c.split('\n')[0] + '\n' + const + anchor_c.split('\n')[1])
anchor_l = ('        _isolated(conn, t, card, out, lambda: _discover(conn, t, card, out), label="card_id", classify=False)\n'
            '    for (ep,) in _nominate(conn, t, _MOVABLE, (t, n)):\n')
loop = ('  for (card,) in _nominate(conn, t, _SMS_ONLY_ENGAGED, (t, n)):\n'
        '      _isolated(conn, t, card, out, lambda: _discover(conn, t, card, out), label="card_id", classify=False)\n')
assert s.count(anchor_l) == 1
first, second = anchor_l.split('\n')[0] + '\n', anchor_l.split('\n')[1] + '\n'
# the plan's sketch is indented two spaces; inside sweep the body is four, so re-indent to four
loop4 = loop.replace('  for (card,)', '    for (card,)').replace('      _isolated', '        _isolated')
s = s.replace(anchor_l, first + loop4 + second)
p.write_text(s)
print("applied")
