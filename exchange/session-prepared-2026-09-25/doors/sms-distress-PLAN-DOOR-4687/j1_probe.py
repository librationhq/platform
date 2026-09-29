"""Scratch: run journey 1 unchanged, and before its DB is destroyed read what the SMS cards carry."""
import sys, unittest
import psycopg
from packages.spine.tests import db_util
import packages.spine.triage.handoff as h
print("handoff module:", h.__file__, "sms arm present:", hasattr(h, "_SMS_ONLY_ENGAGED"))
orig = db_util.stop_db
def probing_stop():
    with psycopg.connect(db_util.DSN, autocommit=True) as c:
        c.execute("SELECT set_config('app.tenant_id',%s,false)", (db_util.TENANT,))
        rows = c.execute(
            "SELECT r.source_channel, c.overlay, c.base, h.phase, h.manual_reason, h.origin_basis, h.page_status,"
            " (SELECT count(*) FROM spine.events e WHERE e.tenant_id=c.tenant_id AND e.card_id=c.card_id AND e.literal='redirect.handoff_progress')"
            " FROM spine.cards c JOIN spine.reports r ON (r.tenant_id,r.card_id)=(c.tenant_id,c.card_id)"
            " LEFT JOIN spine.emergency_handoffs h ON (h.tenant_id,h.card_id)=(c.tenant_id,c.card_id)"
            " WHERE c.tenant_id=%s ORDER BY c.created_at", (db_util.TENANT,)).fetchall()
        for r in rows:
            print("PROBE card:", r)
        print("PROBE oncall rows:", c.execute("SELECT count(*) FROM spine.oncall_contacts WHERE tenant_id=%s", (db_util.TENANT,)).fetchone()[0])
        print("PROBE emergency pages:", c.execute("SELECT count(*) FROM spine.pages WHERE tenant_id=%s AND subject_kind='emergency_handoff'", (db_util.TENANT,)).fetchone()[0])
    orig()
db_util.stop_db = probing_stop
from packages.spine.tests import test_journey_1_member_reports as j1
r = unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromModule(j1))
sys.exit(0 if r.wasSuccessful() else 1)
