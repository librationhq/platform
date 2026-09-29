"""DOOR 4687 re-judgment scratch (measurement only): Amendment 1's W2, four cards, by import of the named fixtures."""
import importlib, json, unittest
from uuid import uuid4

from packages.spine.tests import db_util
from packages.spine.tests import test_governed_handoff as gh


def label():
    return uuid4().hex.translate(str.maketrans('0123456789', 'ghijklmnop'))


class AmendedW2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def _text(self, number, words):
        r = self.client.post('/webhooks/sms/inbound', json={'from_number': number, 'body': words})
        self.assertEqual(r.status_code, 200, r.text)
        rows = self.conn.execute("SELECT card_id::text FROM spine.reports WHERE tenant_id=%s "
                                 "AND source_channel='member_sms' AND content_text=%s",
                                 (db_util.TENANT, words)).fetchall()
        self.assertEqual(len(rows), 1, 'FIXTURE: text not uniquely admitted')
        return r.json(), rows[0][0]

    def test_W2_amended(self):
        gh.handoff_isolated_store_fixture(self)
        t = db_util.TENANT
        ra, a = self._text('+15550149', 'There is smoke in the fictional gym ' + label())
        self.assertIs(ra['emergency_redirect'], True, 'FIXTURE (a)')
        b = str(self.conn.execute("INSERT INTO spine.cards (tenant_id,overlay) VALUES (%s,'engaged') RETURNING card_id", (t,)).fetchone()[0])
        for ch in ('member_sms', 'member_web'):
            self.conn.execute("INSERT INTO spine.reports (tenant_id,card_id,source_channel,verification_tier,content_text,"
                              "provenance,intake_priority) VALUES (%s,%s,%s,'unverified','Fictional channel fixture','{}',"
                              "'tripwire_lexicon')", (t, b, ch))
        c = str(self.conn.execute("INSERT INTO spine.cards (tenant_id,overlay) VALUES (%s,'engaged') RETURNING card_id", (t,)).fetchone()[0])
        rd, d = self._text('+15550150', 'The fictional study lamp needs a new shade ' + label())
        overlay_d = self.conn.execute('SELECT overlay FROM spine.cards WHERE tenant_id=%s AND card_id=%s', (t, d)).fetchone()[0]
        print('W2a (d) reply disposition/redirect:', rd['disposition'], rd['emergency_redirect'], 'overlay before beat:', overlay_d)
        self.assertEqual(overlay_d, 'none', 'FIXTURE (d): the ordinary text tripped the wire')
        out = gh.cutc_beat(self, None, 'fictional-sms-w2a')
        got = {r[0] for r in self.conn.execute('SELECT card_id::text FROM spine.emergency_handoffs WHERE tenant_id=%s', (t,)).fetchall()}
        names = {a: 'a_danger_sms', b: 'b_mixed', c: 'c_reportless', d: 'd_ordinary_sms'}
        print('W2a taken:', sorted(names[x] for x in got), 'discovered:', gh.cutc_organ(out).get('discovered'))
        self.assertEqual(got, {a}, 'WITNESS: the taken set')


if __name__ == '__main__':
    unittest.main(verbosity=2)
