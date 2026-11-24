"""Real authenticated stored-time selection, not historical knowledge proof."""
import hashlib
import json
import os
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import psycopg
from fastapi.testclient import TestClient

from packages.spine.console import ledger
from packages.spine.tests import db_util
from packages.spine.tests.app_role_fixture import install_app_login

T1 = '00000000-0000-4000-8000-000000005201'
T2 = '00000000-0000-4000-8000-000000005202'
CUT = datetime(2026, 8, 1, tzinfo=timezone.utc)


class AsRecordedLedger(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.app_dsn = install_app_login(cls)
        env = patch.dict(os.environ, SPINE_DATABASE_URL=cls.app_dsn,
                         SPINE_TENANT_ID=T1, SPINE_SESSION_SECRET='test-session-secret')
        env.start()
        cls.addClassCleanup(env.stop)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        for tenant, slug in ((T1, 'recorded-one'), (T2, 'recorded-two')):
            cls.conn.execute("INSERT INTO spine.tenants (tenant_id,slug,display_name,synthetic) "
                             "VALUES (%s,%s,'Recorded Fixture College',true)", (tenant, slug))
        cls.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        cls.conn.execute("INSERT INTO spine.operators (tenant_id,handle,display_name,password_hash) "
                         "VALUES (%s,'record-reader','Record Reader',crypt('fixture-pass',gen_salt('bf')))", (T1,))
        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)

    def setUp(self):
        self.client.cookies.clear()
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        response = self.client.post('/api/console/session/login',
                                    json={'handle': 'record-reader', 'password': 'fixture-pass'})
        self.assertEqual(response.status_code, 200, response.text)

    def _card(self, tenant=T1):
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
        try:
            return str(self.conn.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                                         "RETURNING card_id", (tenant,)).fetchone()[0])
        finally:
            self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

    def _append(self, card, stamp, *, tenant=T1, literal='notice.drafted', conn=None, supersedes_seq=None):
        # New lawful fixture rows only. Independent canonical fixture builder;
        # expected time selections below never call production query helpers.
        conn = conn or self.conn
        row = conn.execute("SELECT seq,row_hash FROM spine.events WHERE tenant_id=%s "
                           "ORDER BY seq DESC LIMIT 1", (tenant,)).fetchone()
        seq, prev = (row[0] + 1, bytes(row[1])) if row else (1, b'')
        payload = {'private_note': 'private-fixture-value', 'supersedes_seq': supersedes_seq}
        envelope = {'tenant_id': tenant, 'seq': seq, 'card_id': card, 'literal': literal,
                    'actor': {'type': 'system_job', 'ref': 'record-fixture'}, 'payload': payload}
        canonical = json.dumps(envelope, sort_keys=True, separators=(',', ':'),
                               ensure_ascii=False).encode()
        fields = (tenant, seq, card, literal, json.dumps(payload), canonical,
                  prev or None, hashlib.sha256(prev + canonical).digest())
        sql = ("INSERT INTO spine.events (tenant_id,seq,card_id,literal,actor_type,actor_ref,"
               "payload,canonical_bytes,prev_hash,row_hash")
        if stamp is None:
            sql += ") VALUES (%s,%s,%s,%s,'system_job','record-fixture',%s,%s,%s,%s) RETURNING recorded_at"
        else:
            sql += ",recorded_at) VALUES (%s,%s,%s,%s,'system_job','record-fixture',%s,%s,%s,%s,%s) RETURNING recorded_at"
            fields += (stamp,)
        recorded = conn.execute(sql, fields).fetchone()[0]
        return seq, recorded

    def _get(self, card, cutoff=CUT):
        value = cutoff.isoformat() if isinstance(cutoff, datetime) else cutoff
        response = self.client.get(f'/api/console/cards/{card}/ledger/as-recorded',
                                   params={'recorded_before': value})
        print('AS_RECORDED', json.dumps({'card': card, 'cutoff': value,
                                         'status': response.status_code, 'body': response.json()}), flush=True)
        return response

    def test_real_route_selects_independent_time_model_without_a_sequence_shortcut(self):
        card, other = self._card(), self._card()
        # Deliberately not timestamp order. The later timestamp at seq2 must
        # not leak just because seq3 and seq4 are inside the cutoff.
        facts = [(CUT - timedelta(seconds=1), 'notice.drafted'),
                 (CUT + timedelta(seconds=1), 'claim.reratified'),
                 (CUT, 'claim.ratified'), (CUT, 'notice.approved')]
        expected, all_seq = [], []
        for stamp, literal in facts:
            seq, _ = self._append(card, stamp, literal=literal,
                                  supersedes_seq=all_seq[0] if all_seq else None)
            all_seq.append(seq)
            if stamp <= CUT:
                expected.append(seq)
        self._append(other, CUT)
        foreign = self._card(T2)
        self._append(foreign, CUT, tenant=T2)
        self.conn.execute("INSERT INTO spine.event_staging (tenant_id,card_id,literal,payload) "
                          "VALUES (%s,%s,'notice.withdrawn','{}')", (T1, card))
        old = self.client.get(f'/api/console/cards/{card}/ledger').json()
        response = self._get(card)
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        self.assertEqual([r['seq'] for r in body['entries']], expected)
        self.assertEqual([r['literal'] for r in body['entries']],
                         ['notice.drafted', 'claim.ratified', 'notice.approved'])
        self.assertEqual(body['basis'], 'stored sealed-event recorded_at')
        self.assertEqual(body['chain_at_read']['breaks'], 0)
        self.assertEqual(body['chain_at_read']['entries'], old['chain']['entries'])
        self.assertEqual(body['chain_at_read']['at'], body['observed_at'])
        self.assertEqual(body['chain_at_read']['checked'], ['canonical', 'chain'])
        self.assertEqual(body['chain_at_read']['unchecked'], ['merkle', 'timestamp', 'coverage'])
        self.assertEqual(set(body['not_established']), {
            'commit-time visibility', 'pending or unsealed facts',
            'graph or membership history', 'past or current card state',
            'externally authenticated event time'})
        self.assertIn('read time', body['chain_scope'])
        self.assertNotIn('private-fixture-value', response.text)
        self.assertNotIn('notice.withdrawn', response.text)
        self.assertEqual(body['entries'][0]['payload_keys'], ['private_note', 'supersedes_seq'])
        equiv = self._get(card, CUT.astimezone(timezone(timedelta(hours=5, minutes=30)))).json()
        self.assertEqual(equiv['recorded_before'], body['recorded_before'])
        self.assertEqual(equiv['entries'], body['entries'])
        empty = self._get(card, CUT - timedelta(days=1)).json()
        self.assertEqual(empty['entries'], [])
        self.assertEqual(empty['selection'], 'no matching sealed entries')
        late = self._get(card, CUT + timedelta(seconds=1)).json()
        self.assertEqual([r['seq'] for r in late['entries']], all_seq)
        after = self.client.get(f'/api/console/cards/{card}/ledger').json()
        old['chain'].pop('at')
        after['chain'].pop('at')
        self.assertEqual(old, after)
        self.assertEqual([r['seq'] for r in old['entries']], all_seq)

    def test_auth_flat_misses_and_value_free_bad_cutoffs(self):
        card = self._card()
        self._append(card, CUT)
        self.client.cookies.clear()
        no_session = self._get(card)
        self.assertEqual(no_session.status_code, 401)
        self.assertNotIn('record-fixture', no_session.text)
        self.client.cookies.set('spine_operator_session', 'forged-fixture-token')
        forged = self._get(card)
        self.assertEqual(forged.status_code, 401)
        self.assertEqual(forged.json(), no_session.json())
        self.setUp()
        foreign = self._card(T2)
        self._append(foreign, CUT, tenant=T2)
        misses = [self._get(x) for x in (str(uuid.uuid4()), foreign, self._card(), 'not-a-card')]
        self.assertTrue(all(r.status_code == 404 for r in misses))
        self.assertTrue(all(r.json() == misses[0].json() for r in misses))
        incumbent = self.client.get(f'/api/console/cards/{foreign}/ledger')
        self.assertEqual(misses[0].json(), incumbent.json())
        for value in ('secret-invalid-cutoff', '2026-08-01T00:00:00', '2026-08-01', ''):
            with self.subTest(value=value):
                bad = self._get(card, value)
                self.assertEqual(bad.status_code, 422)
                if value:
                    self.assertNotIn(value, bad.text)
        absent = self.client.get(f'/api/console/cards/{card}/ledger/as-recorded')
        self.assertEqual(absent.status_code, 422)

    def test_direct_tenant_boundary_for_owner_and_app_role(self):
        card = self._card()
        self._append(card, CUT)
        for role in ('postgres', 'spine_app'):
            with self.subTest(role=role), psycopg.connect(db_util.DSN, autocommit=True) as c:
                if role == 'spine_app':
                    c.execute('SET ROLE spine_app')
                for context in ('', T2):
                    c.execute("SELECT set_config('app.tenant_id',%s,false)", (context,))
                    with self.assertRaisesRegex(ValueError, 'app.tenant_id|session.*tenant'):
                        ledger.read_ledger_as_recorded(c, tenant_id=T1, card_id=card, recorded_before=CUT)
                c.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
                result = ledger.read_ledger_as_recorded(c, tenant_id=T1, card_id=card, recorded_before=CUT)
                self.assertEqual(len(result.entries), 1)
                with self.assertRaisesRegex(ValueError, 'timezone'):
                    ledger.read_ledger_as_recorded(c, tenant_id=T1, card_id=card,
                                                  recorded_before=CUT.replace(tzinfo=None))

    def test_transaction_start_timestamp_is_not_commit_visibility(self):
        card = self._card()
        self._append(card, CUT)
        with psycopg.connect(db_util.DSN, autocommit=True) as writer:
            with writer.transaction():
                writer.execute('SELECT now()')
                seq, stamp = self._append(card, None, conn=writer)
                cutoff = self.conn.execute('SELECT clock_timestamp()').fetchone()[0]
                self.assertLess(stamp, cutoff)
                before = self._get(card, cutoff)
                self.assertEqual(before.status_code, 200, before.text)
                self.assertNotIn(seq, [r['seq'] for r in before.json()['entries']])
            after = self._get(card, cutoff)
            self.assertEqual(after.status_code, 200, after.text)
            self.assertIn(seq, [r['seq'] for r in after.json()['entries']])
            self.assertIn('commit-time visibility', after.json()['not_established'])
            print('COMMIT_STRADDLE', json.dumps({'recorded_at': stamp.isoformat(),
                  'cutoff': cutoff.isoformat(), 'seq': seq,
                  'before': [r['seq'] for r in before.json()['entries']],
                  'after': [r['seq'] for r in after.json()['entries']]}), flush=True)
