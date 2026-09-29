"""Door 4655 scratch probes (never committed; fictional data only). They reuse the
module's own fixture and helpers against whichever tree run_in.py chdir'd into."""
import importlib, json, time, unittest
from uuid import uuid4
import psycopg
from packages.spine.tests import db_util
from packages.spine.tests import test_governed_handoff as T

S = T.GovernedHandoffCutBStore


class DoorProbe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        T.handoff_isolated_store_fixture(self)

    _row = S._row; _facts = S._facts; _new_episode = S._new_episode
    _prepare = S._prepare; _claim = S._claim; _permit = S._permit
    _app = T.GovernedHandoffCutBRemaining._app

    def _revoke(self, artifact_id):
        r = self.client.post('/api/console/emergency-handoff/artifacts/'+artifact_id+'/revoke',
                             json={'request_id': str(uuid4()), 'reason': 'Fictional door probe.'})
        self.assertEqual(r.status_code, 200, r.text)

    def _ops(self, episode):
        return [f['operation'] for f in self._facts(episode)]

    def test_p1_outbox_initiated_cancel_while_queued_one_manual_proof(self):
        episode, card, report, artifact = self._new_episode()
        with self.conn.transaction():
            self._app(); attempt = self._prepare(episode)
        self._revoke(artifact['artifact_id'])
        e1 = self._row('emergency_handoffs', 'episode_id', episode)
        self.assertEqual((e1['phase'], e1['manual_reason']), ('queued', None))
        before = self._ops(episode)
        with self.conn.transaction():
            self._app()
            self.conn.execute("UPDATE spine.emergency_handoff_outbox SET state='cancelled' "
                              'WHERE tenant_id=%s AND attempt_id=%s', (db_util.TENANT, attempt))
        o = self._row('emergency_handoff_outbox', 'attempt_id', attempt)
        e2 = self._row('emergency_handoffs', 'episode_id', episode)
        after = self._ops(episode)
        snap = o['transition_snapshot']
        print('DOOR4655_P1', json.dumps({'outbox_state': o['state'], 'episode': [e2['phase'], e2['manual_reason']],
              'rev_before': e1['revision'], 'rev_after': e2['revision'], 'delta_ops': after[len(before):],
              'manual_required_total': after.count('manual_required'),
              'snap_rev': [snap['episode_before']['revision'], snap['episode_after']['revision']],
              'snap_proof_ops': [p['operation'] for p in snap['proofs']]}), flush=True)
        self.assertEqual(o['state'], 'cancelled')
        self.assertEqual((e2['phase'], e2['manual_reason']), ('manual_required', 'artifact_revoked'))
        self.assertEqual(after[len(before):], ['manual_required'])
        self.assertEqual(after.count('manual_required'), 1)

    def test_p2_mirror_capture_carries_no_proof_under_app_role(self):
        episode, card, report, artifact = self._new_episode()
        with self.conn.transaction():
            self._app(); attempt = self._prepare(episode)
        self._revoke(artifact['artifact_id'])
        e1 = self._row('emergency_handoffs', 'episode_id', episode)
        before = self._ops(episode)
        with self.conn.transaction():
            self._app()
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason='artifact_revoked' "
                              'WHERE tenant_id=%s AND episode_id=%s', (db_util.TENANT, episode))
        o = self._row('emergency_handoff_outbox', 'attempt_id', attempt)
        e2 = self._row('emergency_handoffs', 'episode_id', episode)
        after = self._ops(episode)
        snap = o['transition_snapshot']
        print('DOOR4655_P2', json.dumps({'outbox_state': o['state'], 'rev_before': e1['revision'],
              'rev_after': e2['revision'], 'delta_ops': after[len(before):],
              'snap_rev': [snap['episode_before']['revision'], snap['episode_after']['revision']],
              'snap_proofs': snap['proofs'], 'lease_generation': o['lease_generation']}), flush=True)
        self.assertEqual(o['state'], 'cancelled')
        self.assertEqual(snap['episode_before']['revision'], snap['episode_after']['revision'])
        self.assertEqual(snap['episode_after']['revision'], e2['revision'])
        self.assertEqual(snap['proofs'], [])
        self.assertEqual(after[len(before):], ['manual_required'])
        self.assertEqual(e2['revision'], e1['revision'] + 1)

    def test_p3_recoverable_keeps_pending_then_absorbing_reason_change_cancels(self):
        episode, card, report, artifact = self._new_episode()
        with self.conn.transaction():
            self._app(); attempt = self._prepare(episode)
        before = self._ops(episode)
        with self.conn.transaction():
            self._app()
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason='adapter_missing' "
                              'WHERE tenant_id=%s AND episode_id=%s', (db_util.TENANT, episode))
        s1 = self._row('emergency_handoff_outbox', 'attempt_id', attempt)['state']
        mid = self._ops(episode)
        self._revoke(artifact['artifact_id'])
        with self.conn.transaction():
            self._app()
            self.conn.execute("UPDATE spine.emergency_handoffs SET manual_reason='artifact_revoked' "
                              'WHERE tenant_id=%s AND episode_id=%s', (db_util.TENANT, episode))
        s2 = self._row('emergency_handoff_outbox', 'attempt_id', attempt)['state']
        e = self._row('emergency_handoffs', 'episode_id', episode)
        after = self._ops(episode)
        print('DOOR4655_P3', json.dumps({'after_adapter_missing': s1, 'delta1': mid[len(before):],
              'after_artifact_revoked': s2, 'delta2': after[len(mid):],
              'episode': [e['phase'], e['manual_reason']]}), flush=True)
        self.assertEqual(s1, 'pending'); self.assertEqual(mid[len(before):], ['manual_required'])
        self.assertEqual(s2, 'cancelled'); self.assertEqual(after[len(mid):], ['manual_required'])

    def test_p4_named_limit_claimed_row_is_left_claimed(self):
        episode, card, report, artifact = self._new_episode()
        with self.conn.transaction():
            self._app(); attempt = self._prepare(episode); self._claim(attempt)
        self._revoke(artifact['artifact_id'])
        with self.conn.transaction():
            self._app()
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason='artifact_revoked' "
                              'WHERE tenant_id=%s AND episode_id=%s', (db_util.TENANT, episode))
        o = self._row('emergency_handoff_outbox', 'attempt_id', attempt)
        e = self._row('emergency_handoffs', 'episode_id', episode)
        print('DOOR4655_P4', json.dumps({'outbox_state': o['state'], 'episode': [e['phase'], e['manual_reason'],
              e['recovery_pending']]}), flush=True)

    def test_p5_permit_preread_takes_no_lock_before_authority(self):
        # B holds an uncommitted claim (row, card, episode, tenant locks); A asks for a permit.
        episode, card, report, artifact = self._new_episode()
        with self.conn.transaction():
            self._app(); attempt = self._prepare(episode)
        b = psycopg.connect(db_util.DSN)
        try:
            b.execute("SELECT set_config('app.tenant_id',%s,false)", (db_util.TENANT,)); b.commit()
            b.execute("UPDATE spine.emergency_handoff_outbox SET state='claimed',claimant='fictional-race-claimant' "
                      'WHERE tenant_id=%s AND attempt_id=%s', (db_util.TENANT, attempt))
            t0 = time.monotonic()
            try:
                with self.conn.transaction():
                    self.conn.execute("SET LOCAL lock_timeout='3s'")
                    self.conn.execute('INSERT INTO spine.emergency_handoff_permits(tenant_id,attempt_id) VALUES(%s,%s)',
                                      (db_util.TENANT, attempt))
                outcome = ['granted']
            except psycopg.Error as exc:
                outcome = [exc.sqlstate, exc.diag.constraint_name, exc.diag.message_primary]
            elapsed = round(time.monotonic() - t0, 3)
        finally:
            b.rollback(); b.close()
        print('DOOR4655_P5', json.dumps({'outcome': outcome, 'elapsed_s': elapsed}), flush=True)


class DoorCatalogue(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()

    def test_p0_catalogue_of_episode_row_triggers(self):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            rows = c.execute(
                "SELECT t.tgname, t.tgenabled, t.tgtype, (t.tgtype & 1)=1 AS row_level, (t.tgtype & 2)=2 AS before, "
                "(t.tgtype & 16)=16 AS on_update, t.tgconstraint<>0 AS constraint_trg, t.tgdeferrable, t.tginitdeferred, "
                "p.proname, p.prosecdef FROM pg_trigger t JOIN pg_proc p ON p.oid=t.tgfoid "
                "WHERE t.tgrelid='spine.emergency_handoffs'::regclass AND NOT t.tgisinternal ORDER BY t.tgname COLLATE \"C\"").fetchall()
            for r in rows:
                print('DOOR4655_P0', json.dumps([str(x) for x in r]), flush=True)
            secdef = c.execute("SELECT count(*) FROM pg_proc WHERE pronamespace='spine'::regnamespace "
                               "AND proname IN ('eh_episode_mirrors','eh_permit_guard') AND prosecdef").fetchone()[0]
            print('DOOR4655_P0_SECDEF', secdef, flush=True)
