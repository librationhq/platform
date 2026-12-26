"""Governed handoff Cut B & Cut C tests (part 2 of 3).

Split from `test_governed_handoff.py` to keep each DB test module balanced
under ~120s. Shared helpers live in `governed_handoff_common.py`.
"""
import importlib
import json
import unittest
from datetime import datetime, timezone
from uuid import uuid4

import psycopg

from packages.spine.tests import db_util
from packages.spine.tests.governed_handoff_common import (
    CUTC_DESK,
    CUTC_SECOND,
    CutBHelpers,
    cutc_after_entry,
    cutc_attempts,
    cutc_beat,
    cutc_card,
    cutc_counting,
    cutc_episode,
    cutc_episodes,
    cutc_facts,
    cutc_fake,
    cutc_governed,
    cutc_on,
    cutc_operations,
    cutc_organ,
    cutc_pages,
    cutc_patient,
    cutc_ratify,
    cutc_store,
    cutc_until,
    handoff_fold,
    handoff_isolated_store_fixture,
    handoff_login,
    handoff_named,
    handoff_ratify,
    handoff_web,
)


class GovernedHandoffCutBProofShapes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        handoff_isolated_store_fixture(self)

    # Share explicit source fixtures, never inherit another TestCase/test bodies.
    _row = CutBHelpers._row
    _facts = CutBHelpers._facts
    _new_episode = CutBHelpers._new_episode
    _prepare = CutBHelpers._prepare
    _claim = CutBHelpers._claim
    _permit = CutBHelpers._permit
    _prepared_claim = CutBHelpers._prepared_claim
    _execution_uncertain = CutBHelpers._execution_uncertain
    _observation = CutBHelpers._observation
    _append_observation = CutBHelpers._append_observation
    _wait_old_lease = CutBHelpers._wait_old_lease
    _settle = CutBHelpers._settle

    def test_settled_pending_backend_loss_does_not_reopen_uncertainty(self):
        episode,card,attempt,claim,permit=self._prepared_claim()
        self._execution_uncertain(attempt)
        settled=self._settle(episode,card,attempt)
        with self.conn.transaction():
            self._append_observation(attempt,self._observation(attempt,'unavailable'))
        after=self._row('emergency_handoff_outbox','attempt_id',attempt)
        for k in ['settled_generation','settled_lookup_index','settled_revision','lease_generation','attempt_id']:
            self.assertEqual(after[k],settled[k],k)
        e=self._row('emergency_handoffs','episode_id',episode)
        self.assertEqual((e['phase'],e['manual_reason'],e['recovery_pending']),('manual_required','backend_unavailable',False))
        facts=self._facts(episode)
        with self.conn.transaction():self._append_observation(attempt,self._observation(attempt,'unavailable'))
        self.assertEqual(self._facts(episode),facts)
        with self.conn.transaction():
            # Declared actual not_seen at the same pinned store. Source fixture,
            # not a claim that a future performer performed this external read.
            self._append_observation(attempt,self._observation(attempt,'not_seen'))
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='queued',manual_reason=NULL "
                              'WHERE tenant_id=%s AND episode_id=%s',(db_util.TENANT,episode))
        self.assertEqual(self._facts(episode)[-1]['operation'],'seam_restored')
        self.assertEqual(self._facts(episode)[-1]['data'],{
            'from_reason':'backend_unavailable','restored_phase':'queued','resolution':'not_seen'})
        self.assertEqual(sum(f['operation']=='recovery_completed' for f in self._facts(episode)),1)
        with self.conn.transaction():
            reclaimed=self._claim(attempt);fresh=self._permit(attempt)
        self.assertEqual(reclaimed['lease_generation'],2)
        self.assertEqual(self._facts(episode)[-2]['operation'],'lease_reclaimed')

    def test_actual_declared_conflict_is_absorbing_and_not_seen_cancels(self):
        episode,card,attempt,claim,permit=self._prepared_claim()
        self._execution_uncertain(attempt)
        with self.conn.transaction():self._append_observation(attempt,self._observation(attempt,'conflict'))
        e=self._row('emergency_handoffs','episode_id',episode)
        self.assertEqual((e['phase'],e['manual_reason'],e['recovery_pending']),('manual_required','outcome_unknown',True))
        self._wait_old_lease(attempt)
        with self.conn.transaction():
            self.conn.execute('SELECT card_id FROM spine.cards WHERE card_id=%s FOR UPDATE',(card,))
            self.conn.execute('SELECT attempt_id FROM spine.emergency_handoff_outbox WHERE attempt_id=%s FOR UPDATE',(attempt,))
            self._append_observation(attempt,self._observation(attempt,'not_seen'))
            self.conn.execute("UPDATE spine.emergency_handoff_outbox SET state='cancelled' WHERE attempt_id=%s",(attempt,))
        self.assertFalse(self._row('emergency_handoffs','episode_id',episode)['recovery_pending'])
        with handoff_named(self,'eh_episode_transition'):
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='queued',manual_reason=NULL WHERE episode_id=%s",(episode,))
        with handoff_named(self,'eh_outbox_transition'):self._claim(attempt)

    def test_owner_replica_keeps_new_immutable_and_relationship_guards(self):
        episode,card,attempt,claim,permit=self._prepared_claim()
        with self.conn.transaction():
            self.conn.execute('SET LOCAL session_replication_role=replica')
            with handoff_named(self,'eh_attempt_immutable'):
                self.conn.execute('UPDATE spine.emergency_handoff_attempts SET episode_id=%s WHERE attempt_id=%s',(str(uuid4()),attempt))
            with handoff_named(self,'eh_immutable'):
                self.conn.execute('UPDATE spine.emergency_handoff_permits SET reserved_at=clock_timestamp() WHERE permit_id=%s',(permit['permit_id'],))
        # Owner replica control is separate from app privileges; no general
        # malicious-superuser guarantee, no trigger disablement.
        flags=self.conn.execute("SELECT t.tgenabled FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid "
            "WHERE c.relnamespace='spine'::regnamespace AND c.relname LIKE 'emergency_handoff%' "
            'AND NOT t.tgisinternal').fetchall()
        self.assertTrue(flags);self.assertTrue(all(v[0]=='A' for v in flags))

    def test_settings_exact_types_and_closed_keys_with_real_seed_positive(self):
        row=self.conn.execute('SELECT settings FROM spine.emergency_handoff_settings WHERE version=1').fetchone()[0]
        self.assertTrue(row);self.assertTrue(all(type(v) is int and v>0 for v in row.values()))
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            for value in [True, '60', None, 0, -1]:
                bad={**row,'first_deadline_seconds':value}
                with self.subTest(value=value),handoff_named(self,'eh_settings_shape'):
                    self.conn.execute('INSERT INTO spine.emergency_handoff_settings(version,provisional,settings) VALUES(1,true,%s)',(json.dumps(bad),))
            for bad in [{**row,'extra':1},{k:v for k,v in row.items() if k!='max_starts'}]:
                with handoff_named(self,'eh_settings_shape'):
                    self.conn.execute('INSERT INTO spine.emergency_handoff_settings(version,provisional,settings) VALUES(1,true,%s)',(json.dumps(bad),))
            with handoff_named(self,'eh_json_scalar'):
                self.conn.execute('SELECT spine.eh_canonical(%s::jsonb)',(json.dumps({**row,'first_deadline_seconds':60.0}),))
        self.assertEqual(self.conn.execute('SELECT settings FROM spine.emergency_handoff_settings WHERE version=1').fetchone()[0],row)
        # Float canonical refusal is separated from the table-shape refusal;
        # real JSON parser NaN/Infinity/duplicate cases live at the HTTP boundary.

    def test_card_free_artifact_shape_constraints_use_full_real_proof(self):
        _,artifact=handoff_ratify(self)
        payload=self.conn.execute('SELECT ratification_proof FROM spine.emergency_handoff_artifacts WHERE artifact_id=%s',
                                  (artifact['artifact_id'],)).fetchone()[0]
        payload={k:v for k,v in payload.items() if k!='_actor'}
        card=str(self.conn.execute('INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id',(db_util.TENANT,)).fetchone()[0])
        def insert(cid,body):
            return self.conn.execute('INSERT INTO spine.events(tenant_id,seq,card_id,literal,actor_type,actor_ref,payload,canonical_bytes,row_hash) '
                "VALUES(%s,127999,NULLIF(%s,'')::uuid,'emergency_handoff.artifact_ratified','human','dean-rivera',%s,decode('00','hex'),decode('00','hex')) RETURNING event_id",
                (db_util.TENANT,cid or '',json.dumps(body))).fetchone()[0]
        class Rollback(Exception):pass
        try:
            with self.conn.transaction():
                self.conn.execute('SET LOCAL ROLE spine_app')
                eid=insert(None,payload)
                self.assertIsNotNone(eid)
                raise Rollback
        except Rollback:pass
        for cid,body,name in [(None,{k:v for k,v in payload.items() if k!='scope'},'card_scope'),
                              (None,{**payload,'scope':'system'},'eh_artifact_event_shape'),
                              (card,payload,'eh_artifact_event_shape')]:
            with handoff_named(self,name):insert(cid,body)
        # Direct predicate probes, explicitly no chain/export claim for dummy bytes.

    def test_page_link_and_ack_use_existing_real_page_writes_without_confirmation(self):
        from packages.spine.paging import _page, acknowledge_page
        episode,card,report,artifact=self._new_episode()
        with self.conn.transaction():
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason='adapter_missing' WHERE episode_id=%s",(episode,))
        contact='fictional-handoff-oncall'
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s) ON CONFLICT DO NOTHING',
                          (db_util.TENANT,contact))
        current=self.conn.execute('SELECT contact_ref FROM spine.oncall_contacts WHERE tenant_id=%s',(db_util.TENANT,)).fetchone()[0]
        minutes=self.conn.execute("SELECT (value->>'minutes')::integer FROM spine.send_policy WHERE policy_key='oncall_page_ack' ORDER BY version DESC LIMIT 1").fetchone()[0]
        count=_page(self.conn,tenant_id=db_util.TENANT,subject_kind='emergency_handoff',subject_id=episode,
                    card_id=card,contact_ref=current,channel='seam',ack_minutes=minutes,extra={})
        self.assertEqual(count,1)
        page=self.conn.execute("SELECT page_id FROM spine.pages WHERE tenant_id=%s AND subject_kind='emergency_handoff' AND subject_id=%s",
                               (db_util.TENANT,episode)).fetchone()[0]
        ep=self._row('emergency_handoffs','episode_id',episode)
        self.assertEqual(ep['page_id'],str(page));self.assertEqual(ep['page_status'],'recorded_seam')
        with handoff_named(self,'eh_page_binding'):
            self.conn.execute('UPDATE spine.emergency_handoffs SET page_id=%s WHERE episode_id=%s',(str(uuid4()),episode))
        acknowledge_page(self.conn,tenant_id=db_util.TENANT,page_id=str(page),actor_ref='dean-rivera')
        ep=self._row('emergency_handoffs','episode_id',episode)
        self.assertEqual(ep['page_status'],'acknowledged_seam')
        self.assertNotEqual(ep['phase'],'human_confirmed')
        self.assertEqual(self.conn.execute('SELECT overlay FROM spine.cards WHERE card_id=%s',(card,)).fetchone()[0],'contact_attempted')
        # Existing page helpers are explicit store/proof producers; no claim that
        # old sweep_pages discovers emergency work or is window-independent.

    def test_incumbent_manual_confirmation_without_episode_stays_named_and_atomic(self):
        report,card=handoff_web(self);handoff_login(self)
        r=self.client.post('/api/console/cards/'+card+'/handoff-confirmed',json={'reason':'Fictional named handoff verified.'})
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(r.json()['overlay'],'handoff_confirmed')
        rows=self.conn.execute("SELECT payload FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s AND literal='redirect.handoff_confirmed'",
                               (db_util.TENANT,card)).fetchall()
        self.assertEqual(len(rows),1);self.assertEqual(rows[0][0]['_actor'],{'type':'human','ref':'dean-rivera'})
        repeat=self.client.post('/api/console/cards/'+card+'/handoff-confirmed',json={'reason':'Same fictional confirmation.'})
        self.assertEqual(repeat.status_code,409,repeat.text)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.emergency_handoffs WHERE card_id=%s',(card,)).fetchone()[0],0)
        # Existing release.py remains frozen in B; episode-aware cancellation
        # and outer confirmation rollback schedules are specifically C-only.

    def test_all_seven_tenant_relations_hide_real_rows_in_other_tenant_context(self):
        episode,card,attempt,claim,permit=self._prepared_claim()
        artifact=self._row('emergency_handoffs','episode_id',episode)['artifact_id']
        r=self.client.post('/api/console/emergency-handoff/artifacts/'+artifact+'/revoke',
            json={'request_id':str(uuid4()),'reason':'Populate lawful immutable revocation history.'})
        self.assertEqual(r.status_code,200,r.text)
        tables=['emergency_handoff_artifacts','emergency_handoff_heads','emergency_handoff_revocations',
                'emergency_handoffs','emergency_handoff_attempts','emergency_handoff_outbox','emergency_handoff_permits']
        for current in [db_util.TENANT,str(uuid4())]:
            with self.conn.transaction():
                self.conn.execute('SET LOCAL ROLE spine_app')
                self.conn.execute("SELECT set_config('app.tenant_id',%s,true)",(current,))
                for table in tables:
                    n=self.conn.execute('SELECT count(*) FROM spine.'+table+' WHERE tenant_id=%s',(db_util.TENANT,)).fetchone()[0]
                    if current==db_util.TENANT:self.assertGreater(n,0,table)
                    else:self.assertEqual(n,0,table)
        # Derive actual FK shape, not a guessed live census total.
        edges=self.conn.execute("SELECT c.relname,p.relname,ARRAY(SELECT a.attname FROM unnest(k.conkey) WITH ORDINALITY u(n,o) "
            "JOIN pg_attribute a ON a.attrelid=k.conrelid AND a.attnum=u.n ORDER BY u.o),"
            "ARRAY(SELECT a.attname FROM unnest(k.confkey) WITH ORDINALITY u(n,o) JOIN pg_attribute a "
            "ON a.attrelid=k.confrelid AND a.attnum=u.n ORDER BY u.o),k.convalidated "
            "FROM pg_constraint k JOIN pg_class c ON c.oid=k.conrelid JOIN pg_class p ON p.oid=k.confrelid "
            "WHERE k.contype='f' AND c.relnamespace='spine'::regnamespace AND c.relname=ANY(%s)",(tables,)).fetchall()
        self.assertTrue(edges)
        tenant_parents=set(tables)|{'cards','operators','graph_releases','pages','tenants'}
        for child,parent,cols,refs,valid in edges:
            self.assertTrue(valid,(child,parent))
            if parent in tenant_parents:
                self.assertIn('tenant_id',cols,(child,parent,cols))
                self.assertIn('tenant_id',refs,(child,parent,refs))
        required={('emergency_handoff_heads','emergency_handoff_artifacts'),
                  ('emergency_handoff_attempts','emergency_handoffs'),
                  ('emergency_handoff_outbox','emergency_handoff_attempts'),
                  ('emergency_handoff_permits','emergency_handoff_attempts'),
                  ('emergency_handoffs','cards')}
        self.assertTrue(required <= {(r[0],r[1]) for r in edges})
        print('HANDOFF_ACTUAL_FK_SHAPES',json.dumps(edges,default=str),flush=True)


class GovernedHandoffCutBSourceEdges(unittest.TestCase):
    """PR91 source-model boundaries, before corrected product integration.

    Declared observations/receipts test SQL consistency, not an external lookup,
    provider result, client acknowledgment or performer. These methods are not
    meaningful RED until their actual producer/schema prerequisites succeed.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        handoff_isolated_store_fixture(self)

    _row = CutBHelpers._row
    _facts = CutBHelpers._facts
    _new_episode = CutBHelpers._new_episode
    _prepare = CutBHelpers._prepare
    _claim = CutBHelpers._claim
    _permit = CutBHelpers._permit
    _prepared_claim = CutBHelpers._prepared_claim
    _execution_uncertain = CutBHelpers._execution_uncertain
    _observation = CutBHelpers._observation
    _append_observation = CutBHelpers._append_observation
    _entry = CutBHelpers._entry
    _receipt_model = CutBHelpers._receipt_model
    _known = CutBHelpers._known

    def _source_state(self, episode, card, attempt):
        """Observe source rows and ordered proof without manufacturing a state."""
        return {
            'episode': self._row('emergency_handoffs', 'episode_id', episode),
            'attempt': self._row('emergency_handoff_attempts', 'attempt_id', attempt),
            'outbox': self._row('emergency_handoff_outbox', 'attempt_id', attempt),
            'permits': self.conn.execute('SELECT to_jsonb(p) FROM spine.emergency_handoff_permits p '
                'WHERE tenant_id=%s AND attempt_id=%s ORDER BY permit_id',
                (db_util.TENANT, attempt)).fetchall(),
            'progress': self.conn.execute("SELECT card_id,payload FROM spine.event_staging "
                "WHERE tenant_id=%s AND literal='redirect.handoff_progress' "
                "AND payload->>'episode_id'=%s ORDER BY staging_seq",
                (db_util.TENANT, episode)).fetchall(),
            'contacts': self.conn.execute("SELECT card_id,payload FROM spine.event_staging "
                "WHERE tenant_id=%s AND literal='redirect.contact_attempted' "
                "AND payload->>'attempt_id'=%s ORDER BY staging_seq",
                (db_util.TENANT, attempt)).fetchall(),
            'card': self.conn.execute('SELECT overlay FROM spine.cards '
                'WHERE tenant_id=%s AND card_id=%s', (db_util.TENANT, card)).fetchone(),
        }

    def test_standalone_progress_copy_refuses_without_a_source_update(self):
        episode, card, attempt, claim, permit = self._prepared_claim()
        _, other_card = handoff_web(self)
        handoff_fold(self)
        original = self._facts(episode)[-1]
        self.assertEqual(original['operation'], 'permit_reserved')
        before = self._source_state(episode, card, attempt)
        self.assertEqual(sum(row[1] == original for row in before['progress']), 1)
        self.assertEqual(str(next(row[0] for row in before['progress'] if row[1] == original)), card)
        other_before = self.conn.execute('SELECT overlay FROM spine.cards WHERE tenant_id=%s AND card_id=%s',
            (db_util.TENANT, other_card)).fetchone()
        # Both are unsolicited duplicates. The wrong-card subcase observes
        # combined binding/uniqueness refusal; it does not isolate each guard.
        for target in [card, other_card]:
            with self.subTest(target=target), self.conn.transaction():
                self.conn.execute('SET LOCAL ROLE spine_app')
                self.assertEqual(self.conn.execute('SELECT current_user').fetchone()[0], 'spine_app')
                with handoff_named(self, 'eh_progress_binding'):
                    self.conn.execute('INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) '
                        "VALUES(%s,%s,'redirect.handoff_progress',%s::jsonb)",
                        (db_util.TENANT, target, json.dumps(original)))
            self.assertEqual(self._source_state(episode, card, attempt), before)
            self.assertEqual(self.conn.execute('SELECT overlay FROM spine.cards WHERE tenant_id=%s AND card_id=%s',
                (db_util.TENANT, other_card)).fetchone(), other_before)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.emergency_handoffs '
            'WHERE tenant_id=%s AND card_id=%s', (db_util.TENANT, other_card)).fetchone()[0], 0)

    def test_unavailable_preserves_absorbing_reason_and_identical_repeat_is_noop(self):
        for absorbing in ['outcome_unknown', 'artifact_revoked']:
            with self.subTest(absorbing=absorbing):
                episode, card, attempt, claim, permit = self._prepared_claim()
                self._execution_uncertain(attempt)
                if absorbing == 'outcome_unknown':
                    with self.conn.transaction():
                        self.conn.execute('SET LOCAL ROLE spine_app')
                        self._append_observation(attempt, self._observation(attempt, 'conflict'))
                    known = [f for f in self._facts(episode) if f['operation'] == 'outcome_observed'][-1]
                    self.assertEqual(known['data'], {'outcome': 'unknown', 'receipt_sha256': None,
                        'provenance': 'lookup_result', 'result_kind': 'conflict'})
                else:
                    artifact = self._row('emergency_handoffs', 'episode_id', episode)['artifact_id']
                    result = self.client.post('/api/console/emergency-handoff/artifacts/'+artifact+'/revoke',
                        json={'request_id': str(uuid4()), 'reason': 'Fictional authority withdrawn.'})
                    self.assertEqual(result.status_code, 200, result.text)
                    with self.conn.transaction():
                        self.conn.execute('SET LOCAL ROLE spine_app')
                        self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',"
                            "manual_reason='artifact_revoked' WHERE tenant_id=%s AND episode_id=%s",
                            (db_util.TENANT, episode))
                before = self._source_state(episode, card, attempt)
                self.assertEqual((before['episode']['phase'], before['episode']['manual_reason'],
                    before['episode']['recovery_pending']), ('manual_required', absorbing, True))
                with self.conn.transaction():
                    self.conn.execute('SET LOCAL ROLE spine_app')
                    self.assertEqual(self.conn.execute('SELECT current_user').fetchone()[0], 'spine_app')
                    self._append_observation(attempt, self._observation(attempt, 'unavailable'))
                after = self._source_state(episode, card, attempt)
                self.assertEqual((after['episode']['phase'], after['episode']['manual_reason'],
                    after['episode']['recovery_pending']), ('manual_required', absorbing, True))
                for key in ['episode_id', 'card_id', 'artifact_id', 'artifact_sha256', 'attempt_ids',
                            'origin_at', 'first_due_at', 'contact_index', 'next_due_at']:
                    self.assertEqual(after['episode'][key], before['episode'][key], key)
                for key in ['attempt_id', 'request_snapshot', 'request_sha256', 'expected_store_uuid', 'status']:
                    self.assertEqual(after['attempt'][key], before['attempt'][key], key)
                self.assertEqual(after['outbox'], before['outbox'])
                self.assertEqual(after['permits'], before['permits'])
                self.assertEqual(after['contacts'], before['contacts'])
                self.assertEqual(after['card'], before['card'])
                self.assertEqual(after['progress'][:-1], before['progress'])
                last = after['progress'][-1][1]
                self.assertEqual(last['operation'], 'outcome_observed')
                self.assertEqual(last['data'], {'outcome': 'unknown', 'receipt_sha256': None,
                    'provenance': 'lookup_result', 'result_kind': 'unavailable'})
                self.assertEqual(after['episode']['revision'], before['episode']['revision']+1)
                self.assertEqual(after['attempt']['lookup_observations'][:-1], before['attempt']['lookup_observations'])
                self.assertEqual(after['attempt']['lookup_observations'][-1]['kind'], 'unavailable')
                with self.conn.transaction():
                    self.conn.execute('SET LOCAL ROLE spine_app')
                    self._append_observation(attempt, self._observation(attempt, 'unavailable'))
                self.assertEqual(self._source_state(episode, card, attempt), after)
                with self.conn.transaction():
                    self.conn.execute('SET LOCAL ROLE spine_app')
                    with handoff_named(self, 'eh_episode_transition'):
                        self.conn.execute("UPDATE spine.emergency_handoffs SET phase='queued',manual_reason=NULL "
                            'WHERE tenant_id=%s AND episode_id=%s', (db_util.TENANT, episode))
                    with handoff_named(self, 'eh_outbox_transition'):
                        self._claim(attempt)
                self.assertEqual(self._source_state(episode, card, attempt), after)

    def test_execution_uncertainty_uses_closed_nonnull_contract_causes(self):
        for cause in ['callback_error', 'outcome_commit_ack_uncertain', 'unresolved_claim_recovered']:
            with self.subTest(cause=cause):
                episode, card, attempt, claim, permit = self._prepared_claim()
                with self.conn.transaction():
                    self.conn.execute('SET LOCAL ROLE spine_app')
                    self.assertEqual(self.conn.execute('SELECT current_user').fetchone()[0], 'spine_app')
                    self.conn.execute('UPDATE spine.emergency_handoff_attempts SET uncertainty_cause=%s '
                        'WHERE tenant_id=%s AND attempt_id=%s', (cause, db_util.TENANT, attempt))
                before = self._source_state(episode, card, attempt)
                self.assertTrue(before['episode']['recovery_pending'])
                self.assertEqual(before['outbox']['state'], 'reconcile')
                self.assertEqual(before['attempt']['lookup_observations'], [])
                self.assertEqual(before['progress'][-1][1]['data'], {'outcome': 'unknown',
                    'receipt_sha256': None, 'provenance': 'execution_uncertainty', 'cause': cause})
                for bad in [None, 'commit_ack_uncertain', 'worker_lost']:
                    with self.subTest(bad=bad), self.conn.transaction():
                        self.conn.execute('SET LOCAL ROLE spine_app')
                        with handoff_named(self, 'eh_observation_binding'):
                            self.conn.execute('UPDATE spine.emergency_handoff_attempts SET uncertainty_cause=%s '
                                'WHERE tenant_id=%s AND attempt_id=%s', (bad, db_util.TENANT, attempt))
                    self.assertEqual(self._source_state(episode, card, attempt), before)

    def test_known_receipt_requires_nonnull_provenance_with_lawful_model_positive(self):
        episode, card, attempt, claim, permit = self._prepared_claim()
        # Explicit structural model: no SQLite accept or lookup occurred.
        receipt = self._receipt_model(attempt, permit, 'refused')
        before = self._source_state(episode, card, attempt)
        for bad in [None, 'provider_result']:
            with self.subTest(provenance=bad), self.conn.transaction():
                self.conn.execute('SET LOCAL ROLE spine_app')
                self.assertEqual(self.conn.execute('SELECT current_user').fetchone()[0], 'spine_app')
                with handoff_named(self, 'eh_observation_binding'):
                    self.conn.execute('UPDATE spine.emergency_handoff_attempts SET receipt_snapshot=%s::jsonb,'
                        'result_provenance=%s WHERE tenant_id=%s AND attempt_id=%s',
                        (json.dumps(receipt), bad, db_util.TENANT, attempt))
            self.assertEqual(self._source_state(episode, card, attempt), before)
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self._known(attempt, receipt)
        after = self._source_state(episode, card, attempt)
        self.assertEqual(after['attempt']['status'], 'observed')
        self.assertEqual(after['attempt']['outcome'], 'refused')
        self.assertEqual(after['attempt']['receipt_snapshot'], receipt)
        self.assertEqual(after['outbox']['state'], 'observed')
        self.assertFalse(after['episode']['recovery_pending'])
        self.assertEqual(after['contacts'], [])
        self.assertEqual(after['progress'][-1][1]['data'], {'outcome': 'refused',
            'receipt_sha256': receipt['receipt_sha256'], 'provenance': 'lookup_result'})
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self._known(attempt, receipt)
        self.assertEqual(self._source_state(episode, card, attempt), after)


class GovernedHandoffCutBAcceptResultEdges(unittest.TestCase):
    """Proposed source-model witnesses, before product integration; never run.

    actual_result_kind is a finite declared accept result on the attempt row.
    No SQLite operation, callback or authenticated external observation occurs.
    Each method uses its own tenant and this class directly owns its database.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        handoff_isolated_store_fixture(self)

    _row = CutBHelpers._row
    _facts = CutBHelpers._facts
    _new_episode = CutBHelpers._new_episode
    _prepare = CutBHelpers._prepare
    _claim = CutBHelpers._claim
    _permit = CutBHelpers._permit
    _prepared_claim = CutBHelpers._prepared_claim
    _source_state = CutBHelpers._source_state

    def test_declared_accept_unknown_is_not_a_lookup_and_repeat_is_noop(self):
        for kind, reason in [('unavailable', 'backend_unavailable'), ('conflict', 'outcome_unknown')]:
            with self.subTest(kind=kind):
                episode, card, attempt, claim, permit = self._prepared_claim()
                before = self._source_state(episode, card, attempt)
                with self.conn.transaction():
                    self.conn.execute('SET LOCAL ROLE spine_app')
                    self.conn.execute('UPDATE spine.emergency_handoff_attempts '
                        "SET actual_result_kind=%s,result_provenance='accept_result' "
                        'WHERE tenant_id=%s AND attempt_id=%s', (kind, db_util.TENANT, attempt))
                after = self._source_state(episode, card, attempt)
                self.assertEqual(after['attempt']['lookup_observations'], [])
                self.assertIsNone(after['attempt']['receipt_snapshot'])
                self.assertEqual(after['attempt']['actual_result_kind'], kind)
                self.assertEqual(after['outbox']['state'], 'reconcile')
                self.assertEqual((after['episode']['phase'], after['episode']['manual_reason'],
                                  after['episode']['recovery_pending']), ('manual_required', reason, True))
                new_facts = [row[1] for row in after['progress'][len(before['progress']):]]
                self.assertEqual([f['operation'] for f in new_facts], ['outcome_observed', 'manual_required'])
                self.assertEqual(new_facts[0]['data'], {'outcome': 'unknown', 'receipt_sha256': None,
                    'provenance': 'accept_result', 'result_kind': kind})
                self.assertEqual(after['contacts'], before['contacts'])
                self.assertEqual(after['permits'], before['permits'])
                with self.conn.transaction():
                    self.conn.execute('SET LOCAL ROLE spine_app')
                    self.conn.execute('UPDATE spine.emergency_handoff_attempts '
                        "SET actual_result_kind=%s,result_provenance='accept_result' "
                        'WHERE tenant_id=%s AND attempt_id=%s', (kind, db_util.TENANT, attempt))
                self.assertEqual(self._source_state(episode, card, attempt), after)
                for value, provenance in [(None, 'accept_result'), ('not_seen', 'accept_result'),
                                          ('unknown', 'accept_result'), (kind, None), (kind, 'lookup_result')]:
                    with self.subTest(value=value, provenance=provenance), self.conn.transaction():
                        self.conn.execute('SET LOCAL ROLE spine_app')
                        with handoff_named(self, 'eh_observation_binding'):
                            self.conn.execute('UPDATE spine.emergency_handoff_attempts '
                                'SET actual_result_kind=%s,result_provenance=%s WHERE tenant_id=%s AND attempt_id=%s',
                                (value, provenance, db_util.TENANT, attempt))
                    self.assertEqual(self._source_state(episode, card, attempt), after)

    def test_unconfigured_page_projection_requires_actual_absent_contact(self):
        episode, card, report, artifact = self._new_episode()
        self.assertIsNone(self.conn.execute('SELECT contact_ref FROM spine.oncall_contacts WHERE tenant_id=%s',
            (db_util.TENANT,)).fetchone())
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason='adapter_missing' "
                'WHERE tenant_id=%s AND episode_id=%s', (db_util.TENANT, episode))
            self.conn.execute("UPDATE spine.emergency_handoffs SET page_status='unconfigured_contact' "
                'WHERE tenant_id=%s AND episode_id=%s', (db_util.TENANT, episode))
        self.assertEqual(self._row('emergency_handoffs', 'episode_id', episode)['page_status'], 'unconfigured_contact')
        self.assertIsNone(self._row('emergency_handoffs', 'episode_id', episode)['page_id'])
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s "
            "AND card_id=%s AND literal LIKE 'page.%%'", (db_util.TENANT, card)).fetchone()[0], 0)
        # Separate episode, actual configured contact; no artificial time reset.
        other, other_card, report, artifact = self._new_episode()
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)',
            (db_util.TENANT, 'fictional-handoff-oncall'))
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self.conn.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason='adapter_missing' "
                'WHERE tenant_id=%s AND episode_id=%s', (db_util.TENANT, other))
            with handoff_named(self, 'eh_page_binding'):
                self.conn.execute("UPDATE spine.emergency_handoffs SET page_status='unconfigured_contact' "
                    'WHERE tenant_id=%s AND episode_id=%s', (db_util.TENANT, other))
        self.assertEqual(self._row('emergency_handoffs', 'episode_id', other)['page_status'], 'not_due')


class GovernedHandoffCutCDiscoveryAndRefusal(unittest.TestCase):
    """PR-117 Cut C, family 1: C-W2, C-W3, C-W4, C-W24; C-W23(e) folded into C-W2.

    Discovery by the worker's own beat, the fold boundary, and the finite
    ladder. Owner DSN throughout, as C-W1. Each method gets a fresh fictional
    campus (handoff_isolated_store_fixture); a second campus, where a method
    needs one, is B's own `_second_tenant` copy of the same real seed graph
    and operator. Written before the performer: on B each method is RED at
    the assertion its docstring names, and nothing else.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        handoff_isolated_store_fixture(self)
        cutc_patient(self.conn)  # uncontended: a stalled statement is not contention

    _second_tenant = CutBHelpers._second_tenant


    def test_C_W3_discovery_needs_no_adapter_window_or_configuration(self):
        """C-W3 — discovery is unconditional (plan v2 §1, §3.1 pass 1).

        Failure modes: F1 (a card lost, or discovered twice after a restart);
        Contract §8 family 11 — discovery gated on the SMS seam, a window or
        on-call configuration; a shadow (human_relay) artifact dispatched; an
        `engaged`-only WEB card discovered — its deflection may still render
        (an SMS-only `engaged` card is pass 1b's manual obligation, PR-126 (4),
        witnessed in test_overlay_release). With adapter=None and window_at=None:
        (a) a campus with no artifact → artifact_missing, owner unassigned,
        unconfigured_contact; (b) an artifact → queued → adapter_missing and
        page state; (c) a human_relay artifact → shadow_relay, zero attempts;
        (d) an engaged-only WEB card, never rendered → no episode; (e) a second
        beat → no second episode and no second `discovered` fact.
        σ: give the organ a seam gate on the fake (so adapter=None skips it)
        → asserts on STATE. Role: owner DSN.
        First RED on B: "one episode" for (a) (B discovers none).
        """
        _, card = cutc_card(self)  # (a): this campus has no artifact at all
        label = uuid4().hex.translate(str.maketrans('0123456789', 'ghijklmnop'))
        engaged = self.client.post('/api/reports', json={
            'content_text': 'There is a fire near the fictional hall ' + label})
        self.assertEqual(engaged.status_code, 200, engaged.text)  # (d): admitted, never rendered
        first = cutc_beat(self, None, 'fictional-cutc-w3')
        rows = self.conn.execute('SELECT card_id::text FROM spine.emergency_handoffs WHERE tenant_id=%s',
                                 (db_util.TENANT,)).fetchall()
        self.assertEqual(rows, [(card,)], first)
        episode = cutc_episode(self, card)
        self.assertEqual((episode['phase'], episode['manual_reason'], episode['owner_operator_id'],
                          episode['page_status']), ('manual_required', 'artifact_missing', None, 'unconfigured_contact'))
        cutc_beat(self, None, 'fictional-cutc-w3')  # (e): a restart discovers nothing twice
        self.assertEqual(cutc_episodes(self), 1)
        self.assertEqual(cutc_operations(self, card).count('discovered'), 1)
        for mode, reason in (('fake_auto', 'adapter_missing'), ('human_relay', 'shadow_relay')):
            campus = self._second_tenant()
            with cutc_on(self, campus), self.subTest(mode=mode):
                cutc_ratify(self, mode=mode)
                _, other = cutc_card(self)
                out = cutc_beat(self, None, 'fictional-cutc-w3')
                other_episode = cutc_episode(self, other) or {}
                self.assertEqual((other_episode.get('phase'), other_episode.get('manual_reason'),
                                  other_episode.get('page_status')),
                                 ('manual_required', reason, 'unconfigured_contact'), out)
                self.assertEqual(cutc_attempts(self, other), [])

    def test_C_W4_a_callback_before_the_fold_is_bound_on_the_next_beat(self):
        """C-W4 — the two-beat fold boundary (Contract "Actual worker order").

        Failure modes: the performer folds, or waits for the fold inside its
        own organ; a waiting_proof episode never binds; the governed contact
        fact is later mistaken for a second predecessor (Contract §8 family
        4's "worker's governed contact event"). Rendered, NOT folded, then
        beat N → waiting_proof, zero calls, origin_at = the stage's
        created_at (the chain organ folds later in N); beat N+1 → bound and
        dispatched, one receipt; beat N+2 → still one episode, no
        unsupported_occurrence — an assertion with NO C σ of its own
        (`eh_predecessor` reads surface='member_web' only), disclosed.
        σ: call `fold_staging` from the performer → asserts on STATE (zero
        calls in N). v1's second σ is dropped (A10: origin_at is guard-derived).
        Role: owner DSN. First RED on B: "episode waiting_proof after N" (no episode).
        """
        cutc_ratify(self)
        _, card = handoff_web(self)  # rendered, deliberately NOT folded
        stage = self.conn.execute("SELECT created_at FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
            "AND literal='redirect.contact_attempted'", (db_util.TENANT, card)).fetchone()[0]
        path, fake = cutc_fake(self)
        first = cutc_beat(self, fake, 'fictional-cutc-w4')
        episode = cutc_episode(self, card) or {}
        self.assertEqual(episode.get('phase'), 'waiting_proof', first)
        self.assertEqual(cutc_store(path, db_util.TENANT), ([], {}))
        self.assertEqual(datetime.fromisoformat(episode['origin_at']), stage)
        second = cutc_beat(self, fake, 'fictional-cutc-w4')
        self.assertEqual(len(cutc_store(path, db_util.TENANT)[0]), 1, second)
        self.assertIn('authority_bound', cutc_operations(self, card))
        third = cutc_beat(self, fake, 'fictional-cutc-w4')
        self.assertEqual(cutc_episodes(self), 1)
        episode = cutc_episode(self, card)
        self.assertEqual((episode['phase'], episode['manual_reason']), ('awaiting_human', None), third)
        self.assertEqual(len(cutc_store(path, db_util.TENANT)[0]), 1)

    def test_C_W24_a_clean_refusal_keeps_the_cadence(self):
        """C-W24 — R15, a clean refusal (plan v2 §5).

        Failure modes: a refused receipt treated as unknown, as a governed
        contact, or as ending the ladder; the next contact scheduled from
        anything but the refused attempt's DB entry. A two-contact artifact
        and a store that refuses contact 0: observed/refused, no governed
        contact fact, awaiting_human; at entry + 60 s → contact_advanced to
        index 1, which the store accepts.
        σ: skip the advance after a refused outcome (door 4659's replacement
        σ) → asserts on STATE. Role: owner DSN. Stepped over: one 60-s cadence.
        First RED on B: "attempt observed/refused" (no attempt).
        """
        cutc_ratify(self, contacts=(CUTC_DESK, CUTC_SECOND))
        _, card = cutc_card(self)
        path, fake = cutc_fake(self, refused=(CUTC_DESK['contact_ref'],))
        first = cutc_beat(self, fake, 'fictional-cutc-w24')
        attempts = cutc_attempts(self, card)
        self.assertEqual([(a['status'], a['outcome']) for a in attempts], [('observed', 'refused')], first)
        self.assertEqual(cutc_governed(self, card), [])
        self.assertEqual(cutc_episode(self, card)['phase'], 'awaiting_human')
        cutc_after_entry(self, attempts[0]['attempt_id'])
        second = cutc_beat(self, fake, 'fictional-cutc-w24')
        advanced = [f['data']['new_index'] for f in cutc_facts(self, card) if f['operation'] == 'contact_advanced']
        self.assertEqual(advanced, [1], second)
        self.assertEqual([(a['contact_index'], a['outcome']) for a in cutc_attempts(self, card)],
                         [(0, 'refused'), (1, 'accepted')])
        self.assertEqual(cutc_store(path, db_util.TENANT)[1], {'refused': 1, 'accepted': 1})


class GovernedHandoffCutCOrganBoundaries(unittest.TestCase):
    """PR-117 Cut C, family 4: C-W13, C-W28, C-W30 — what the organ accepts.

    The connection it is handed, the adapter it recognises, and the `now` it
    is given. Owner DSN, as C-W1, except where a witness builds the very
    connection it tests. Fresh fictional campus per method.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        handoff_isolated_store_fixture(self)

    _second_tenant = CutBHelpers._second_tenant

    def test_C_W13_the_performer_refuses_a_connection_outside_its_contract(self):
        """C-W13 — R18 (plan v2 §2), with door 4659's v1 A5 and A6.

        Failure modes: the performer runs on a connection whose transactions
        are not its own top-level READ COMMITTED ones — (i) the caller's
        transaction open (INTRANS), (ii) autocommit off, (iii) a session
        default isolation of REPEATABLE READ or SERIALIZABLE, (iv) psycopg's
        per-connection `isolation_level` REPEATABLE READ or SERIALIZABLE on
        an autocommit connection (`SHOW` reports only the session default,
        A5). A card is ready and the artifact sealed, so a performer that
        ran would write. Each case: `errors['emergency_handoff']` is exactly
        `organ()`'s "HandoffRefused: <message>" (A6: the class name and
        message, not the code), no episode visible to an independent
        connection, zero `lookup` and zero `accept` (counted on the real
        fake instance), and in (i) the caller's transaction still INTRANS.
        σ: remove the performer's `_connection` call (i–iii), or its
        `isolation_level` check (iv) → asserts on ERRORS.
        First RED on B: `errors.get('emergency_handoff')` is None (case i).
        """
        from packages.spine.worker import beat
        cutc_ratify(self)
        cutc_card(self)
        path, fake = cutc_fake(self)
        counts = cutc_counting(fake)
        idle = 'HandoffRefused: This act requires an idle autocommit connection.'
        committed = 'HandoffRefused: This act requires READ COMMITTED.'
        cases = [('intrans', idle), ('autocommit_off', idle),
                 ('session_repeatable_read', committed), ('session_serializable', committed),
                 ('psycopg_repeatable_read', committed), ('psycopg_serializable', committed)]
        for name, expected in cases:
            with self.subTest(case=name), psycopg.connect(db_util.DSN, autocommit=name != 'autocommit_off') as conn:
                conn.execute("SELECT set_config('app.tenant_id',%s,false)", (db_util.TENANT,))
                if name == 'autocommit_off':
                    conn.commit()
                level = 'repeatable read' if 'repeatable' in name else 'serializable'
                if name.startswith('session_'):
                    conn.execute("SET default_transaction_isolation TO '" + level + "'")
                if name.startswith('psycopg_'):
                    conn.isolation_level = (psycopg.IsolationLevel.REPEATABLE_READ if 'repeatable' in name
                                            else psycopg.IsolationLevel.SERIALIZABLE)
                status = None
                if name == 'intrans':
                    with conn.transaction():
                        out = beat(conn, tenant_id=db_util.TENANT, adapter=fake, claimant='fictional-cutc-w13')
                        status = conn.info.transaction_status
                else:
                    out = beat(conn, tenant_id=db_util.TENANT, adapter=fake, claimant='fictional-cutc-w13')
                self.assertEqual(out['errors'].get('emergency_handoff'), expected, out)
                if name == 'intrans':
                    self.assertEqual(status, psycopg.pq.TransactionStatus.INTRANS)
                self.assertEqual((cutc_episodes(self), counts), (0, {'lookup': 0, 'accept': 0}))

    def test_C_W28_only_the_concrete_fake_is_recognised_in_the_seam(self):
        """C-W28 — seam recognition (plan v2 §1; Contract §5 "recognized by
        concrete type, not a caller-controlled wire string").

        Failure modes: the fake reaches the ordinary SMS organ (B's own
        behaviour: `_dispatch` runs with it); a subclass of the fake, or any
        object carrying wire='governed_handoff_fake', is taken for the
        governed fake. The concrete fake: `dispatch` reports its incumbent
        `unconfigured` sentence and the governed path makes one receipt. A
        subclass (fresh campus) and a look-alike (fresh campus): the
        ordinary organ runs (its report has `armed`), no attempt and no
        governed receipt. The plan's "an approved ordinary notice is not
        sent" is carried by `dispatch` never running with the fake; no
        notice is composed here (disclosed).
        σ: `isinstance` for `type is`, or recognition by `.wire` → asserts on
        STATE. Role: owner DSN.
        First RED on B: "`dispatch` = unconfigured" (B passes the fake to `_dispatch`).
        """
        from packages.spine.triage.handoff_fake import GovernedHandoffFake

        class FictionalSubclass(GovernedHandoffFake):
            pass

        class FictionalLookAlike:
            wire = 'governed_handoff_fake'

            def send(self, *, endpoint, body, client_ref):
                raise AssertionError('no ordinary notice exists on this fictional campus')
        cutc_ratify(self)
        cutc_card(self)
        path, fake = cutc_fake(self)
        out = cutc_beat(self, fake, 'fictional-cutc-w28')
        self.assertEqual(out.get('dispatch'), {'unconfigured': 'adapter (the SMS seam — no provider exists at T0)'}, out)
        self.assertEqual(len(cutc_store(path, db_util.TENANT)[0]), 1)
        for label, seam in (('subclass', lambda p, f: FictionalSubclass(p, store_uuid=f.store_uuid, enrollment=f.enrollment)),
                            ('look-alike', lambda p, f: FictionalLookAlike())):
            campus = self._second_tenant()
            with cutc_on(self, campus), self.subTest(seam=label):
                cutc_ratify(self)
                _, card = cutc_card(self)
                other_path, other = cutc_fake(self)
                out = cutc_beat(self, seam(other_path, other), 'fictional-cutc-w28')
                self.assertIn('armed', out.get('dispatch', {}), out)
                self.assertEqual((cutc_attempts(self, card), cutc_store(other_path, campus)), ([], ([], {})))

    def test_C_W30_an_injected_now_has_no_authority_over_due_times(self):
        """C-W30 — Contract §8 family 6, "worker injected now has no authority".

        Failure modes: the performer compares due times with the beat's
        injected `now` instead of `clock_timestamp()` (Contract §6), so a
        past `now` holds due work and a future one fires deadlines, advances
        or exhausts early. A beat with `now` in 2000 over a due queued
        episode dispatches it by the database clock; a later beat with `now`
        in 2100 dispatches a second card and leaves the first (awaiting_human,
        its next contact 60 s away by the DB clock) untouched: no
        deadline_missed, no ladder_exhausted, failures == [].
        σ: use `now` for the due comparison → asserts on STATE (and FAILURES:
        the guards refuse a now-driven transition). Role: owner DSN.
        First RED on B: "one receipt" (0).
        """
        cutc_ratify(self)
        _, card = cutc_card(self)
        path, fake = cutc_fake(self)
        past = cutc_beat(self, fake, 'fictional-cutc-w30', now=datetime(2000, 1, 1, tzinfo=timezone.utc))
        self.assertEqual(len(cutc_store(path, db_util.TENANT)[0]), 1, past)
        self.assertEqual(cutc_organ(past).get('failures'), [])
        _, later = cutc_card(self)
        future = cutc_beat(self, fake, 'fictional-cutc-w30', now=datetime(2100, 1, 1, tzinfo=timezone.utc))
        self.assertEqual((len(cutc_store(path, db_util.TENANT)[0]), cutc_organ(future).get('failures')), (2, []), future)
        for each in (card, later):
            episode = cutc_episode(self, each)
            self.assertEqual((episode['phase'], episode['manual_reason'], episode['first_deadline_missed_at']),
                             ('awaiting_human', None, None))


class GovernedHandoffCutCPagingAndStarvation(unittest.TestCase):
    """PR-117 Cut C, family 5: C-W15 (and its explicit acceptance half) and C-W29.

    Pages owed by emergency episodes (plan v2 §6, pass 5) need no calendar
    window, and work nobody can move never occupies the batch that a new
    episode needs (§3.1, B3). Owner DSN. The on-call contact is an
    owner-labelled fixture row, as B's own page tests write it. The 30-minute
    stale half is `acceptance_…`, outside default discovery (PR-97, PR-110):
    the sealed 1800-s shard cannot carry it.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        handoff_isolated_store_fixture(self)

    _second_tenant = CutBHelpers._second_tenant

    def _oncall(self, ref):
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)',
                          (db_util.TENANT, ref))

    def _paged_manual_episode(self):
        """A campus with no artifact and an on-call contact: discovery makes
        the card artifact_missing (absorbing), which is owed a page at once."""
        self._oncall('fictional-handoff-oncall')
        _, card = cutc_card(self)
        path, fake = cutc_fake(self)
        return card, fake, cutc_beat(self, fake, 'fictional-cutc-w15')

    def test_C_W15_emergency_pages_need_no_calendar_window(self):
        """C-W15 — F9 and Contract §4's page rule ("without calendar_window/
        business-hour predicates"); plan v2 §6.

        Failure modes: an owed emergency page waits for a window seam (B's
        page organ is window-gated and never pages this subject); a campus
        with no on-call contact fabricates a page; a later configuration
        never pages. window_at=None throughout: (a) a manual episode with
        on-call configured → exactly one `emergency_handoff` page bound to
        the episode (`recorded_seam`), while the incumbent page organ reports
        `unconfigured`; (b) no on-call → `unconfigured_contact` and no page,
        then configured → one page. Death after C's ACK before paging (F9)
        is this same property: the page is owed on the next beat.
        σ: move the page pass behind `window_at` → asserts on STATE (a).
        Role: owner DSN. First RED on B: "one emergency page" (0).
        """
        card, fake, out = self._paged_manual_episode()
        pages, episode = cutc_pages(self), cutc_episode(self, card) or {}
        self.assertEqual(len(pages), 1, out)
        self.assertEqual((pages[0]['subject_id'], pages[0]['card_id']), (episode['episode_id'], card))
        self.assertEqual((episode['page_id'], episode['page_status']), (pages[0]['page_id'], 'recorded_seam'))
        self.assertIn('unconfigured', out['page'])
        campus = self._second_tenant()
        with cutc_on(self, campus):
            _, other = cutc_card(self)
            other_path, other_fake = cutc_fake(self)
            first = cutc_beat(self, other_fake, 'fictional-cutc-w15')
            self.assertEqual(((cutc_episode(self, other) or {}).get('page_status'), cutc_pages(self)),
                             ('unconfigured_contact', []), first)
            self._oncall('fictional-later-oncall')
            later = cutc_beat(self, other_fake, 'fictional-cutc-w15')
            pages, episode = cutc_pages(self), cutc_episode(self, other)
            self.assertEqual(len(pages), 1, later)
            self.assertEqual((episode['page_id'], episode['page_status']), (pages[0]['page_id'], 'recorded_seam'))

    def acceptance_C_W15c_an_unacknowledged_emergency_page_seals_stale_without_a_window(self):
        """C-W15(c) — explicit acceptance (PR-97): the real 30-minute ack clock.

        Failure modes: stale sealing of an emergency page waits for a window,
        never fires, or fires twice. A manual episode is paged (window_at
        None); after the unchanged `oncall_page_ack` deadline passes on the
        database clock, one beat seals it stale — one `page.stale_escalated`
        fact — and a further beat adds nothing.
        σ: omit the performer's emergency stale step → asserts on STATE.
        Role: owner DSN. Real wait: ~1800 s (bound 1850 s).
        First RED on B: "one emergency page" (0), before any wait.
        """
        card, fake, out = self._paged_manual_episode()
        pages = cutc_pages(self)
        self.assertEqual(len(pages), 1, out)
        cutc_until(self, 'SELECT clock_timestamp()>ack_deadline FROM spine.pages WHERE tenant_id=%s AND page_id=%s',
                   (db_util.TENANT, pages[0]['page_id']), 1850, 'the unchanged thirty-minute page deadline')
        stale = ("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND literal='page.stale_escalated' "
                 "AND payload->>'page_id'=%s")
        late = cutc_beat(self, fake, 'fictional-cutc-w15c')
        self.assertEqual(self.conn.execute(stale, (db_util.TENANT, pages[0]['page_id'])).fetchone()[0], 1, late)
        self.assertIsNotNone(cutc_pages(self)[0]['stale_sealed_at'])
        again = cutc_beat(self, fake, 'fictional-cutc-w15c')
        self.assertEqual(self.conn.execute(stale, (db_util.TENANT, pages[0]['page_id'])).fetchone()[0], 1, again)

    def _twenty_absorbing(self, fake):
        """Twenty real web reports, rendered and folded, on a campus with no
        artifact; one beat discovers all twenty (one batch of 20) as
        artifact_missing, an absorbing reason."""
        for _ in range(20):
            handoff_web(self)
        handoff_fold(self)
        cutc_beat(self, fake, 'fictional-cutc-w29')

    def _roll_admission_windows(self, tenants):
        """Age the earlier receipts across one admission window per campus."""
        from packages.spine.intake.damper import ADMISSION, headroom

        window = ADMISSION['window_seconds']
        for tenant in tenants:
            with cutc_on(self, tenant):
                self.conn.execute(
                    "UPDATE spine.reports SET received_at = "
                    "received_at - make_interval(secs => %s) "
                    "WHERE tenant_id = %s AND source_channel = 'member_web' "
                    "AND verification_tier = 'unverified' "
                    "AND received_at > now() - make_interval(secs => %s)",
                    (window, tenant, window))
                self.assertGreater(headroom(self.conn, tenant_id=tenant,
                                            source_channel='member_web'), 0,
                                   'the intake damper has no room for the 21st report')

    def test_C_W29_twenty_absorbing_episodes_do_not_starve_a_new_one(self):
        """C-W29 — R20, starvation (plan v2 §3.1, B3), both variants.

        Failure modes: a single bounded selection over all open episodes,
        ordered by age, is filled by twenty episodes nobody can move, so a
        new eligible emergency is neither dispatched nor paged. Campus A:
        twenty absorbing artifact_missing episodes (real producers, one
        beat), then a ratified artifact and a 21st report: one beat
        dispatches the 21st — one receipt — while the twenty stay manual.
        Campus B, the adapter=None variant with an on-call contact: the 21st
        becomes adapter_missing and is paged, and the twenty are paged too —
        21 pages, one per episode. Before the 21st report, age earlier
        receipts beyond the damper's window in both campus fixtures.
        σ (door 4659 A9, one hunk of v2): drop pass 4's
        `h.phase IN ('queued','awaiting_human')`, so the twenty older manual
        episodes take the batch → asserts on STATE.
        Role: owner DSN. First RED on B: "one receipt for the 21st" (0).
        """
        path, fake = cutc_fake(self)
        self._twenty_absorbing(fake)
        other = self._second_tenant()
        with cutc_on(self, other):
            self._oncall('fictional-handoff-oncall')
            self._twenty_absorbing(None)
        self._roll_admission_windows([db_util.TENANT, other])
        cutc_ratify(self)
        _, card = cutc_card(self)
        out = cutc_beat(self, fake, 'fictional-cutc-w29')
        receipts, _ = cutc_store(path, db_util.TENANT)
        self.assertEqual([r['request']['episode_id'] for r in receipts],
                         [(cutc_episode(self, card) or {}).get('episode_id')], out)
        census = ('SELECT phase,manual_reason,count(*) FROM spine.emergency_handoffs WHERE tenant_id=%s '
                  'AND card_id<>%s GROUP BY 1,2')
        self.assertEqual(self.conn.execute(census, (db_util.TENANT, card)).fetchall(),
                         [('manual_required', 'artifact_missing', 20)])
        with cutc_on(self, other):
            cutc_ratify(self)
            _, other_card = cutc_card(self)
            late = cutc_beat(self, None, 'fictional-cutc-w29')
            episode = cutc_episode(self, other_card) or {}
            self.assertEqual((episode.get('phase'), episode.get('manual_reason')),
                             ('manual_required', 'adapter_missing'), late)
            pages = cutc_pages(self)
            self.assertIn(episode['episode_id'], [p['subject_id'] for p in pages])
            self.assertEqual((len(pages), len({p['subject_id'] for p in pages})), (21, 21))
            self.assertEqual(self.conn.execute(census, (other, other_card)).fetchall(),
                             [('manual_required', 'artifact_missing', 20)])
