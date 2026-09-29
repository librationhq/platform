"""Scratch: after apply_hunk.py, remove one clause of the SMS arm (a sabotage), by exact text."""
import pathlib, sys
p = pathlib.Path(sys.argv[1]) / "packages/spine/triage/handoff.py"
s = p.read_text()
cut = {
 "s1": ('  " AND NOT EXISTS(SELECT 1 FROM spine.reports r WHERE r.tenant_id=c.tenant_id"\n'
        '  " AND r.card_id=c.card_id AND r.source_channel<>\'member_sms\')"\n'),
 "s2": ('  " AND EXISTS(SELECT 1 FROM spine.reports r WHERE r.tenant_id=c.tenant_id"\n'
        '  " AND r.card_id=c.card_id AND r.source_channel=\'member_sms\')"\n'),
 "s4": ('  "SELECT c.card_id FROM spine.cards c WHERE c.tenant_id=%s AND c.overlay=\'engaged\'"\n'),
 "s3": ('  " AND NOT EXISTS(SELECT 1 FROM spine.emergency_handoffs h"\n'
        '  " WHERE h.tenant_id=c.tenant_id AND h.card_id=c.card_id)"\n'),
}[sys.argv[2]]
i = s.index("_SMS_ONLY_ENGAGED = (")
assert s.count(cut, i, i + 800) == 1, sys.argv[2]
rep = '  "SELECT c.card_id FROM spine.cards c WHERE c.tenant_id=%s"\n' if sys.argv[2] == "s4" else ""
s = s[:i] + s[i:].replace(cut, rep, 1)
p.write_text(s); print("sigma", sys.argv[2], "applied")
