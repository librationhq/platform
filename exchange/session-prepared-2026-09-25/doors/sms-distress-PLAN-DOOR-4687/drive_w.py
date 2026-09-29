"""DOOR 4687 scratch drive (measurement only, never a build): PLAN 4683's W1, W2, W3,
reusing the fixtures the plan names by import. Fictional data only."""
import importlib, json, sys, time, unittest
from uuid import uuid4

from packages.spine.tests import db_util
from packages.spine.tests import test_governed_handoff as gh
from packages.spine.tests import test_living_loop as living

FROM = "+15550147"
import subprocess as _sp
_real_run = _sp.run
def _run(*args, **kwargs):
    r = _real_run(*args, **kwargs)
    argv = args[0] if args else kwargs.get("args")
    if isinstance(argv, list) and any("verify_libration_export" in str(x) for x in argv):
        print("VERIFIER exit=%s stdout=%r" % (r.returncode, (r.stdout or "")[:400]))
    return r
_sp.run = _run


def label():
    return uuid4().hex.translate(str.maketrans('0123456789', 'ghijklmnop'))


class Drive(unittest.TestCase):
    _sign_in = living.LivingLoop._sign_in
    _authority = living.LivingLoop._authority
    _skeptic = living.LivingLoop._skeptic
    _second_tenant = gh.GovernedHandoffCutBRemaining._second_tenant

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
        self.assertEqual(len(rows), 1)
        return r.json(), rows[0][0]

    # ── W1 ────────────────────────────────────────────────────────────
    def test_W1(self):
        t0 = time.monotonic()
        gh.handoff_fixture(self)
        self.sign, ca, ca_path = self._authority()
        seed = db_util.TENANT
        # 1. on-call row, as C-W15's _oncall
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)',
                          (seed, 'fictional-handoff-oncall'))
        # 2. the person texts
        lab = label()
        words = 'There is smoke in the fictional stairwell ' + lab
        reply, sms = self._text(FROM, words)
        self.assertEqual(reply, {'reply': self.api.SMS_EMERGENCY_REDIRECT + ' Your report was received.',
                                 'disposition': 'admitted', 'emergency_redirect': True})
        # 3. a never-rendered web control
        web = self.client.post('/api/reports', json={'content_text': 'There is a fire near the fictional hall ' + label()})
        self.assertEqual(web.status_code, 200, web.text)
        web_card = web.json()['card_id']
        # 4. BEAT 1
        b1 = gh.cutc_beat(self, None, 'fictional-sms-w1', sign=self.sign)
        print('W1 BEAT1 organ:', json.dumps(gh.cutc_organ(b1), sort_keys=True))
        self.assertEqual(b1['errors'], {}, b1['errors'])
        # 5. the operator's list
        gh.handoff_login(self)
        listed = self.client.get('/api/console/emergency-handoffs')
        self.assertEqual(listed.status_code, 200, listed.text)
        items = listed.json()['items']
        self.assertEqual([i['card_id'] for i in items], [sms], 'LEG5 list names exactly the SMS card')
        it = items[0]
        self.assertEqual((it['phase'], it['manual_reason'], it['origin_basis'], it['first_due_at'], it['predecessor'],
                          it['artifact_id'], it['owner_status'], it['attempts'], it['page_status']),
                         ('manual_required', 'no_compatible_predecessor', 'discovery_only', None, None, None,
                          'unassigned', [], 'recorded_seam'))
        self.assertNotIn(web_card, [i['card_id'] for i in items])
        card_read = self.client.get('/api/console/cards/' + sms + '/emergency-handoff').json()
        self.assertEqual((card_read['episode']['episode_id'], card_read['eligibility']),
                         (it['episode_id'], 'no_compatible_predecessor'))
        ep = it['episode_id']
        # 6. the page, and the privacy boundary
        pages = gh.cutc_pages(self)
        self.assertEqual(len(pages), 1)
        self.assertEqual((pages[0]['subject_id'], pages[0]['card_id'], pages[0]['channel']), (ep, sms, 'seam'))
        sent = self.conn.execute("SELECT payload FROM spine.event_staging WHERE tenant_id=%s AND literal='page.sent' "
                                 "AND card_id=%s", (seed, sms)).fetchall()
        blobs = [json.dumps(pages[0])] + [json.dumps(p[0]) for p in sent] + [json.dumps(f) for f in gh.cutc_facts(self, sms)]
        for b in blobs:
            for secret in (FROM, lab, '5550147', 'smoke'):
                self.assertNotIn(secret, b, 'LEG6 privacy')
        print('W1 page row keys:', sorted(pages[0]), 'page.sent payload:', json.dumps(sent[0][0], sort_keys=True))
        # 7. the on-call answers
        ack = self.client.post('/api/console/pages/' + pages[0]['page_id'] + '/acknowledge', json={})
        self.assertEqual(ack.status_code, 200, ack.text)
        self.assertEqual(ack.json()['acknowledged_by'], 'dean-rivera')
        self.assertEqual(gh.cutc_episode(self, sms)['page_status'], 'acknowledged_seam')
        # 8. a human claims
        claim = self.client.post('/api/console/emergency-handoffs/' + ep + '/claim',
                                 json={'request_id': str(uuid4()), 'reason': 'Fictional on-call takes the texted report.'})
        self.assertEqual(claim.status_code, 200, claim.text)
        self.assertEqual((claim.json()['owner_handle'], claim.json()['owner_status']), ('dean-rivera', 'active'))
        # 9. a human tries to close it
        conf = self.client.post('/api/console/cards/' + sms + '/handoff-confirmed', json=gh.CUTC_CONFIRM)
        print('W1 confirm:', conf.status_code, conf.text)
        self.assertEqual(conf.status_code, 409, conf.text)
        self.assertIn("the overlay is 'engaged'", conf.json()['detail'])
        holds = self.client.get('/api/console/cards/' + sms + '/holds')
        self.assertEqual(holds.json()['overlay'], 'engaged', holds.text)
        e = gh.cutc_episode(self, sms)
        self.assertEqual((e['phase'], e['owner_operator_id'] is not None), ('manual_required', True))
        staged = [r[0] for r in self.conn.execute("SELECT literal FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
                                                  "ORDER BY staging_seq", (seed, sms)).fetchall()]
        for lit in ('redirect.handoff_confirmed', 'redirect.deflection_sealed', 'redirect.contact_attempted'):
            self.assertNotIn(lit, staged)
        # 10. honest time
        rec, org, sat = self.conn.execute(
            "SELECT r.received_at,h.origin_at,p.sent_at FROM spine.reports r JOIN spine.emergency_handoffs h "
            "ON (h.tenant_id,h.card_id)=(r.tenant_id,r.card_id) JOIN spine.pages p ON (p.tenant_id,p.page_id)=(h.tenant_id,h.page_id) "
            "WHERE r.tenant_id=%s AND r.card_id=%s", (seed, sms)).fetchone()
        print('W1 time:', rec.isoformat(), org.isoformat(), sat.isoformat())
        self.assertTrue(rec <= org <= sat)
        # 11. nothing was sent
        self.assertEqual(gh.cutc_attempts(self, sms), [])
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.emergency_handoff_permits WHERE tenant_id=%s', (seed,)).fetchone()[0], 0)
        # the plan names spine.deliveries; 0070 dropped it, the one delivery truth is delivery_projections
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.delivery_projections WHERE tenant_id=%s', (seed,)).fetchone()[0], 0)
        # 12. a second campus with authority and a live seam present, and still no send
        other = self._second_tenant()
        with gh.cutc_on(self, other):
            gh.cutc_ratify(self)
            path, fake = gh.cutc_fake(self)
            _, other_sms = self._text('+15550148', 'There is smoke in the fictional annex ' + label())
            ob = gh.cutc_beat(self, fake, 'fictional-sms-w1')
            print('W1 second-campus organ:', json.dumps(gh.cutc_organ(ob), sort_keys=True))
            oe = gh.cutc_episode(self, other_sms) or {}
            self.assertEqual((oe.get('phase'), oe.get('manual_reason'), oe.get('artifact_id'), oe.get('owner_operator_id')),
                             ('manual_required', 'no_compatible_predecessor', None, None))
            self.assertEqual(gh.cutc_attempts(self, other_sms), [])
            self.assertEqual(gh.cutc_store(path, other), ([], {}))
        # 13. BEAT 2 (signed)
        b2 = gh.cutc_beat(self, None, 'fictional-sms-w1', sign=self.sign)
        o2 = gh.cutc_organ(b2)
        print('W1 BEAT2 organ:', json.dumps(o2, sort_keys=True))
        self.assertEqual(b2['errors'], {}, b2['errors'])
        self.assertEqual((o2['discovered'], o2['pages']['sent']), (0, 0))
        self.assertEqual(gh.cutc_episodes(self), 1)
        self.assertEqual(gh.cutc_operations(self, sms).count('discovered'), 1)
        self.assertEqual(len(gh.cutc_pages(self)), 1)
        # 14. the stranger
        events = self._skeptic(sms, ca_path)
        chain = [(ev['literal'], ev['payload'].get('operation'), ev['actor_type'], ev['actor_ref'])
                 for ev in events if ev['card_id'] == sms]
        print('W1 chain on the SMS card:', json.dumps(chain))
        lits = [c[0] for c in chain]
        self.assertEqual(lits, ['report.received', 'redirect.handoff_progress', 'page.sent', 'page.acknowledged',
                                'redirect.handoff_progress'])
        d = [ev for ev in events if ev['card_id'] == sms and ev['literal'] == 'redirect.handoff_progress']
        self.assertEqual((d[0]['payload']['operation'], d[0]['payload']['to_phase'], d[0]['payload']['reason_code'],
                          d[0]['payload']['predecessor']), ('discovered', 'manual_required', 'no_compatible_predecessor', None))
        self.assertEqual((d[1]['payload']['operation'], d[1]['actor_type'], d[1]['actor_ref']), ('owner_claimed', 'human', 'dean-rivera'))
        q = self.conn.execute('SELECT count(*) FROM spine.staging_quarantine WHERE tenant_id=%s', (seed,)).fetchone()[0]
        unfolded = self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s AND NOT folded', (seed, sms)).fetchone()[0]
        print('W1 quarantined rows on seed:', q, 'unfolded SMS-card staging rows:', unfolded)
        self.assertEqual(q, 0)
        print('W1 wall seconds:', round(time.monotonic() - t0, 2))

    # ── W2 ────────────────────────────────────────────────────────────
    def test_W2(self):
        gh.handoff_isolated_store_fixture(self)
        t = db_util.TENANT
        _, a = self._text('+15550149', 'There is smoke in the fictional gym ' + label())
        b = str(self.conn.execute("INSERT INTO spine.cards (tenant_id,overlay) VALUES (%s,'engaged') RETURNING card_id", (t,)).fetchone()[0])
        for ch in ('member_sms', 'member_web'):
            self.conn.execute("INSERT INTO spine.reports (tenant_id,card_id,source_channel,verification_tier,content_text,"
                              "provenance,intake_priority) VALUES (%s,%s,%s,'unverified','Fictional channel fixture','{}',"
                              "'tripwire_lexicon')", (t, b, ch))
        c = str(self.conn.execute("INSERT INTO spine.cards (tenant_id,overlay) VALUES (%s,'engaged') RETURNING card_id", (t,)).fetchone()[0])
        out = gh.cutc_beat(self, None, 'fictional-sms-w2')
        got = {r[0] for r in self.conn.execute('SELECT card_id::text FROM spine.emergency_handoffs WHERE tenant_id=%s', (t,)).fetchall()}
        names = {a: 'a_sms', b: 'b_mixed', c: 'c_reportless'}
        print('W2 taken:', sorted(names[x] for x in got), 'organ:', json.dumps(gh.cutc_organ(out), sort_keys=True))
        self.assertEqual(got, {a})

    # ── W3 ────────────────────────────────────────────────────────────
    def test_W3(self):
        gh.handoff_isolated_store_fixture(self)
        t = db_util.TENANT
        cards = []
        for _ in range(21):
            card = str(self.conn.execute("INSERT INTO spine.cards (tenant_id,overlay) VALUES (%s,'engaged') RETURNING card_id", (t,)).fetchone()[0])
            self.conn.execute("INSERT INTO spine.reports (tenant_id,card_id,source_channel,verification_tier,content_text,"
                              "provenance,intake_priority) VALUES (%s,%s,'member_sms','unverified','Fictional channel fixture','{}',"
                              "'tripwire_lexicon')", (t, card))
            cards.append(card)
        count = 'SELECT count(*) FROM spine.emergency_handoffs WHERE tenant_id=%s'
        b1 = gh.cutc_beat(self, None, 'fictional-sms-w3')
        n1 = self.conn.execute(count, (t,)).fetchone()[0]
        b2 = gh.cutc_beat(self, None, 'fictional-sms-w3')
        n2 = self.conn.execute(count, (t,)).fetchone()[0]
        ops = [gh.cutc_operations(self, c).count('discovered') for c in cards]
        print('W3 after beat1:', n1, 'after beat2:', n2, 'discovered per card set:', sorted(set(ops)),
              'organ1 discovered:', gh.cutc_organ(b1).get('discovered'), 'organ2 discovered:', gh.cutc_organ(b2).get('discovered'))
        self.assertEqual(n1, 20)
        self.assertEqual(n2, 21)
        self.assertEqual(ops, [1] * 21)

    # ── the page-rate bound (plan §1.7), measured ─────────────────────
    def test_W4_burst(self):
        gh.handoff_isolated_store_fixture(self)
        t = db_util.TENANT
        for _ in range(25):
            card = str(self.conn.execute("INSERT INTO spine.cards (tenant_id,overlay) VALUES (%s,'engaged') RETURNING card_id", (t,)).fetchone()[0])
            self.conn.execute("INSERT INTO spine.reports (tenant_id,card_id,source_channel,verification_tier,content_text,"
                              "provenance,intake_priority) VALUES (%s,%s,'member_sms','unverified','Fictional channel fixture','{}',"
                              "'tripwire_lexicon')", (t, card))
        o1 = gh.cutc_organ(gh.cutc_beat(self, None, 'fictional-sms-w4'))
        o2 = gh.cutc_organ(gh.cutc_beat(self, None, 'fictional-sms-w4'))
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)', (t, 'fictional-later-oncall'))
        t0 = self.conn.execute('SELECT clock_timestamp()').fetchone()[0]
        o3 = gh.cutc_organ(gh.cutc_beat(self, None, 'fictional-sms-w4'))
        span = self.conn.execute("SELECT count(*), max(sent_at)-min(sent_at) FROM spine.pages WHERE tenant_id=%s AND subject_kind='emergency_handoff' AND sent_at>=%s", (t, t0)).fetchone()
        print('W4 beat1', o1['discovered'], o1['pages'], 'beat2', o2['discovered'], o2['pages'], 'beat3 (contact configured)', o3['discovered'], o3['pages'], 'pages in beat3 and their spread:', span[0], span[1])


if __name__ == '__main__':
    unittest.main(verbosity=2)
