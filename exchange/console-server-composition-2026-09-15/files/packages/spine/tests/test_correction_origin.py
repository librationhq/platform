"""Finite origin/anchor controls; fixture state transitions are not reopen proof."""
import ast
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import threading
import time
import unittest
from unittest.mock import patch
from uuid import UUID, uuid4

import psycopg
from packages.spine.tests import test_confession as fixture
from packages.spine.tests import db_util
from packages.spine import correction_origin as origins
from packages.spine.notify import confession
from packages.spine.notify.compose import artifact_hash, record_approval
from packages.spine.notify.lifecycle import resolve_notice, withdraw_from_approved_notice
from packages.spine.notify.token import commit_fields
from packages.spine.protect import discharge_audience
from packages.spine.store.fold import fold_staging

T = fixture.T
ACTOR = 'fictional-operator'
REASON = 'Correct the named guidance.'


class CorrectionOrigin(unittest.TestCase):
    setUpClass = classmethod(fixture.Confession.setUpClass.__func__)
    tearDownClass = classmethod(fixture.Confession.tearDownClass.__func__)
    _n = 0
    _seed_member = fixture.Confession._seed_member
    _a_signed_notice = fixture.Confession._a_signed_notice
    def _mint_counts(self, card):
        return fixture.Confession._mint_counts(self,card) + fixture.Confession._card_counts(self,card)
    _sealed_correction = fixture.Confession._sealed_correction

    def source(self, *, index=0):
        card, notice, old, person = self._a_signed_notice(bystanders=1)
        if index != 0:
            self.conn.execute('INSERT INTO spine.audiences(tenant_id,card_id,audience_idx) '
                              'VALUES(%s,%s,%s)', (T, card, index))
            self.conn.execute('UPDATE spine.notices SET audience_idx=%s WHERE notice_id=%s', (index, notice))
            self.conn.execute('DELETE FROM spine.audiences WHERE card_id=%s AND audience_idx=0', (card,))
        return card, notice, old, person

    def mint(self, card, notice, person, conn=None):
        return confession.mint_correction_audience(conn or self.conn, tenant_id=T, card_id=card,
            corrected_notice_id=notice, harmed_recipients=[person])

    def approve(self, card, snapshot, conn=None, event=None, actor=ACTOR, reason=REASON):
        return confession.compose_and_approve_confession(conn or self.conn, tenant_id=T,
            card_id=card, confession_snapshot_id=snapshot, approver_ref=actor, reason=reason,
            correction_event_id=event)

    def artifact(self, notice):
        return self.conn.execute('SELECT artifact,rendering_hash FROM spine.approvals a '
            'JOIN spine.notices n ON a.tenant_id=n.tenant_id AND a.approval_id=n.approval_id '
            'WHERE n.tenant_id=%s AND n.notice_id=%s', (T, notice)).fetchone()

    def end(self, notice):
        self.conn.execute("UPDATE spine.notices SET state='notice_active',expiry=now()+interval '1 day' "
                          'WHERE notice_id=%s', (notice,))
        resolve_notice(self.conn, tenant_id=T, notice_id=notice, actor_ref=ACTOR,
                       reason='The original notice has ended.')

    def reopen_fixture(self, card, *, terminal='resolved'):
        self.conn.execute("UPDATE spine.cards SET base=%s,resolve=%s,protect='protect_complete' "
                          'WHERE card_id=%s', (terminal, 'closed_unverified' if terminal=='closed_unverified' else 'verified_resolved', card))
        self.conn.execute("UPDATE spine.cards SET base='reopened_for_correction',prior_terminal=%s "
                          'WHERE card_id=%s', (terminal, card))

    def connection(self):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
        conn.execute("SET statement_timeout='8s'")
        self.addCleanup(conn.close)
        return conn

    def background(self, operation):
        output = []
        def run():
            try: output.append(operation())
            except BaseException as error: output.append(error)
        thread = threading.Thread(target=run)
        thread.start()
        self.addCleanup(lambda: thread.join(10))
        return thread, output

    def wait_blocked(self, connection):
        end = time.monotonic() + 4
        while time.monotonic() < end:
            row = self.conn.execute('SELECT wait_event_type FROM pg_stat_activity WHERE pid=%s',
                                    (connection.info.backend_pid,)).fetchone()
            if row == ('Lock',): return
            time.sleep(.01)
        self.fail('The expected PostgreSQL lock wait did not occur.')

    def clone(self, snapshot, *, changes=None, conn=None):
        conn = conn or self.conn
        names = ('tenant_id','card_id','criteria_version','graph_release_ref','memberships_digest',
            'threshold_versions','recipient_count','inclusion_traces','harm_correction',
            *('correction_' + key for key in origins.FIELDS))
        row = conn.execute(f'SELECT {",".join(names)} FROM spine.impact_snapshots '
                           'WHERE tenant_id=%s AND snapshot_id=%s', (T, snapshot)).fetchone()
        values = dict(zip(names, row)); values.update(changes or {})
        params = [json.dumps(values[key]) if key in ('threshold_versions','inclusion_traces')
                  else values[key] for key in names]
        return str(conn.execute(f'INSERT INTO spine.impact_snapshots({",".join(names)}) '
            f'VALUES({",".join(["%s"]*len(names))}) RETURNING snapshot_id', params).fetchone()[0])

    def test_reopened_sparse_anchor_preserves_all_axes_and_distinct_harmed_set(self):
        card, source, old, person = self.source(index=-2147483648)
        self.end(source); self.reopen_fixture(card)
        before = self.conn.execute('SELECT base,resolve,protect,overlay,prior_terminal,stale_pending '
                                   'FROM spine.cards WHERE card_id=%s', (card,)).fetchone()
        snapshot = self.mint(card, source, person)
        notice = self.approve(card, snapshot)
        after = self.conn.execute('SELECT base,resolve,protect,overlay,prior_terminal,stale_pending '
                                  'FROM spine.cards WHERE card_id=%s', (card,)).fetchone()
        self.assertEqual(before, after)
        self.assertEqual(self.conn.execute('SELECT audience_idx,status FROM spine.audiences '
                                          'WHERE card_id=%s', (card,)).fetchall(), [(-2147483648,'served')])
        artifact, digest = self.artifact(notice)
        self.assertNotEqual(snapshot, old)
        self.assertEqual(artifact['recipient_count'], 1)
        self.assertEqual(artifact['snapshot_id'], snapshot)
        self.assertEqual(artifact['correction_origin']['source_notice_id'], source)
        self.assertEqual(artifact['correction_origin']['anchor_audience_idx'], -2147483648)
        self.assertEqual(artifact_hash(artifact), bytes(digest))

    def test_captured_withdrawal_preserves_discharge_history_before_and_after_fold(self):
        for folded in (False, True):
            with self.subTest(folded=folded):
                card, source, _, person = self.source()
                snapshot = self.mint(card, source, person)
                withdraw_from_approved_notice(self.conn, tenant_id=T, notice_id=source,
                    actor_ref=ACTOR, reason='Withdraw this guidance.')
                discharge_audience(self.conn, tenant_id=T, card_id=card, audience_idx=0,
                    actor_ref=ACTOR, reason='The original obligation is discharged.')
                history = self.conn.execute('SELECT status,discharged_by,discharge_reason '
                    'FROM spine.audiences WHERE card_id=%s', (card,)).fetchall()
                if folded: fold_staging(self.conn, tenant_id=T)
                self.reopen_fixture(card, terminal='closed_unverified')
                self.approve(card, snapshot)
                self.assertEqual(self.conn.execute('SELECT status,discharged_by,discharge_reason '
                    'FROM spine.audiences WHERE card_id=%s', (card,)).fetchall(), history)

    def test_replaced_approval_or_unwitnessed_null_refuses_whole(self):
        for replace in (False, True):
            with self.subTest(replace=replace):
                card, source, _, person = self.source()
                snapshot = self.mint(card, source, person)
                self.conn.execute("UPDATE spine.notices SET state='pending_approval',approval_id=NULL "
                                  'WHERE notice_id=%s', (source,))
                if replace:
                    record_approval(self.conn, tenant_id=T, notice_id=source,
                        approver_ref=ACTOR, reason='A replacement approval.')
                before = self._mint_counts(card)
                with self.assertRaises(ValueError): self.approve(card, snapshot)
                self.assertEqual(self._mint_counts(card), before)

    def test_incomplete_protect_retains_distinct_fresh_anchor_and_null_event(self):
        card, source, _, person = self.source(index=-7)
        snapshot = self.mint(card, source, person)
        notice = self.approve(card, snapshot)
        artifact, _ = self.artifact(notice)
        self.assertEqual(artifact['correction_origin']['source_audience_idx'], -7)
        self.assertEqual(artifact['correction_origin']['anchor_audience_idx'], -6)
        self.assertEqual(self.conn.execute('SELECT correction_event_id FROM spine.notices '
            'WHERE notice_id=%s', (notice,)).fetchone(), (None,))

    def test_missing_legacy_origin_and_changed_source_mapping_refuse(self):
        card, source, _, person = self.source()
        snapshot = self.mint(card, source, person)
        legacy = self.clone(snapshot, changes={"correction_"+key:None for key in origins.FIELDS})
        before = self._mint_counts(card)
        with self.assertRaisesRegex(ValueError, 'no complete captured origin'): self.approve(card, legacy)
        self.assertEqual(self._mint_counts(card), before)
        self.conn.execute('INSERT INTO spine.audiences(tenant_id,card_id,audience_idx) VALUES(%s,%s,8)', (T,card))
        self.conn.execute('UPDATE spine.notices SET audience_idx=8 WHERE notice_id=%s', (source,))
        before = self._mint_counts(card)
        with self.assertRaisesRegex(ValueError, 'mapping changed'): self.approve(card, snapshot)
        self.assertEqual(self._mint_counts(card), before)

    def test_newest_derive_mismatch_rolls_back_every_constructor_row(self):
        card, source, _, person = self.source()
        first = self.mint(card, source, person)
        second = self.mint(card, source, person)
        before = self._mint_counts(card)
        with self.assertRaisesRegex(ValueError, second): self.approve(card, first)
        self.assertEqual(self._mint_counts(card), before)

    def test_actual_origin_is_staged_with_assessment_and_folded_unchanged(self):
        card, source, _, person = self.source()
        snapshot = self.mint(card, source, person)
        before = self.conn.execute("SELECT payload FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
            "AND literal='impact.assessed' AND payload->>'snapshot_id'=%s", (T,card,snapshot)).fetchone()[0]
        self.assertEqual(before['correction_origin']['source_notice_id'], source)
        self.assertEqual(before['correction_origin']['format'], 'correction-source/v1')
        fold_staging(self.conn, tenant_id=T)
        after = self.conn.execute("SELECT payload FROM spine.events WHERE tenant_id=%s AND card_id=%s "
            "AND literal='impact.assessed' AND payload->>'snapshot_id'=%s", (T,card,snapshot)).fetchone()[0]
        self.assertEqual(after['correction_origin'], before['correction_origin'])

    def test_version_mutation_downgrade_and_strict_types_refuse(self):
        card, source, _, person = self.source()
        notice = self.approve(card, self.mint(card,source,person))
        artifact, digest = self.artifact(notice); digest = bytes(digest)
        for key in origins.FIELDS + ('anchor_card_id','anchor_audience_idx'):
            modified = deepcopy(artifact)
            modified['correction_origin'][key] = 11 if key.endswith('_idx') else str(uuid4())
            self.assertNotEqual(artifact_hash(modified), digest)
        legacy = {k:v for k,v in artifact.items() if k not in ('artifact_format','correction_origin')}
        self.assertNotEqual(artifact_hash(legacy), digest)
        for mutate in (lambda a:a.pop('correction_origin'), lambda a:a.pop('artifact_format'),
            lambda a:a.update(artifact_format='unknown/v4'),
            lambda a:a['correction_origin'].update(source_audience_idx=True),
            lambda a:a['correction_origin'].update(source_audience_idx=1.0),
            lambda a:a['correction_origin'].update(anchor_card_id=[]),
            lambda a:a['correction_origin'].update(extra='unbound')):
            modified = deepcopy(artifact); mutate(modified)
            with self.assertRaises(ValueError): artifact_hash(modified)

    def test_legacy_hash_is_exact_predecessor_encoding(self):
        # Executed exact named predecessor function; no copied test oracle.
        root = Path(db_util.__file__).resolve().parents[3]
        source = root/'exchange/correction-audience-anchor-2026-09-15/predecessor/packages/spine/notify/compose.py'
        function = next(n for n in ast.parse(source.read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='artifact_hash')
        namespace = {'commit_fields':commit_fields,'json':json}
        exec(compile(ast.Module(body=[function],type_ignores=[]),str(source),'exec'),namespace)
        _, notice, _, _ = self.source()
        artifact, digest = self.artifact(notice)
        self.assertEqual(namespace['artifact_hash'](artifact), bytes(digest))
        self.assertEqual(artifact_hash(artifact), bytes(digest))
        self.assertNotIn('artifact_format',artifact)

    def test_direct_app_insert_enforces_relationship_without_new_privileges(self):
        card, source, _, person = self.source()
        snapshot = self.mint(card,source,person)
        other_card, other, _, other_person = self.source()
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            with self.assertRaises(psycopg.errors.CheckViolation):
                with self.conn.transaction(): self.clone(snapshot,changes={'correction_source_notice_id':other})
            direct = self.clone(snapshot)
            self.assertNotEqual(direct,snapshot)
            with self.assertRaises(psycopg.errors.RaiseException):
                with self.conn.transaction():
                    self.conn.execute('UPDATE spine.impact_snapshots SET correction_source_audience_idx=9 WHERE snapshot_id=%s',(direct,))
            changed_tenant = str(uuid4())
            self.conn.execute("SELECT set_config('app.tenant_id',%s,true)",(changed_tenant,))
            self.assertIsNone(self.conn.execute('SELECT snapshot_id FROM spine.impact_snapshots WHERE snapshot_id=%s',(snapshot,)).fetchone())
        self.assertEqual(self.conn.execute("SELECT prosecdef FROM pg_proc WHERE oid='spine.capture_correction_snapshot_origin()'::regprocedure").fetchone(),(False,))

    def test_replica_origin_relation_and_immutability_guards_and_fk_catalog(self):
        card, source, _, person = self.source()
        snapshot = self.mint(card,source,person)
        with self.conn.transaction():
            self.conn.execute("SET LOCAL session_replication_role='replica'")
            with self.assertRaises(psycopg.errors.CheckViolation):
                with self.conn.transaction(): self.clone(snapshot,changes={'correction_source_audience_idx':4})
            with self.assertRaises(psycopg.errors.RaiseException):
                with self.conn.transaction():
                    self.conn.execute('UPDATE spine.impact_snapshots SET correction_source_notice_id=NULL WHERE snapshot_id=%s',(snapshot,))
        rows = self.conn.execute("SELECT c.conname,t.tgenabled FROM pg_constraint c JOIN pg_trigger t ON t.tgconstraint=c.oid "
            "WHERE c.conrelid='spine.impact_snapshots'::regclass AND c.conname LIKE 'correction_source_%_fk'").fetchall()
        self.assertEqual({name for name,_ in rows},{'correction_source_notice_fk','correction_source_approval_fk','correction_source_snapshot_fk','correction_source_audience_fk'})
        self.assertTrue(all(enabled=='A' for _,enabled in rows))

    def test_event_source_actor_reason_and_harmed_set_are_exact(self):
        card, source, _, person = self.source()
        event = self._sealed_correction(card,source,[person],actor=ACTOR)
        reason = self.conn.execute('SELECT payload->>\'reason\' FROM spine.events WHERE event_id=%s',(event,)).fetchone()[0]
        snapshot = self.mint(card,source,person)
        for actor,proposed in ((ACTOR,'Another reason.'),('another-operator',reason)):
            before=self._mint_counts(card)
            with self.assertRaises(ValueError): self.approve(card,snapshot,event=event,actor=actor,reason=proposed)
            self.assertEqual(self._mint_counts(card),before)
        notice=self.approve(card,snapshot,event=event,reason=reason)
        self.assertEqual(self.conn.execute('SELECT correction_event_id FROM spine.notices WHERE notice_id=%s',(notice,)).fetchone(),(UUID(event),))

    def test_source_first_change_is_seen_after_real_notice_wait(self):
        card,source,_,person=self.source();snapshot=self.mint(card,source,person)
        blocker=self.connection();worker=self.connection()
        self.conn.execute('INSERT INTO spine.audiences(tenant_id,card_id,audience_idx) VALUES(%s,%s,8)',(T,card))
        with blocker.transaction():
            blocker.execute('UPDATE spine.notices SET audience_idx=8 WHERE notice_id=%s',(source,))
            thread,result=self.background(lambda:self.approve(card,snapshot,conn=worker))
            self.wait_blocked(worker)
        thread.join(10)
        self.assertIsInstance(result[0],ValueError)
        self.assertIn('mapping changed',str(result[0]))
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.notices WHERE card_id=%s',(card,)).fetchone(),(1,))

    def test_constructor_first_ending_waits_and_crosscard_constructor_proceeds(self):
        card,source,_,person=self.source();snapshot=self.mint(card,source,person)
        self.conn.execute("UPDATE spine.notices SET state='notice_active',expiry=now()+interval '1 day' WHERE notice_id=%s",(source,))
        other,other_source,_,other_person=self.source();other_snapshot=self.mint(other,other_source,other_person)
        constructor=self.connection();ender=self.connection();entered=threading.Event();release=threading.Event()
        self.addCleanup(release.set)
        original=confession.compose_notice
        def paused(conn,**kwargs):
            if kwargs['card_id']==card:
                entered.set()
                if not release.wait(5): raise RuntimeError('bounded test pause expired')
            return original(conn,**kwargs)
        with patch.object(confession,'compose_notice',paused):
            thread,result=self.background(lambda:self.approve(card,snapshot,conn=constructor))
            self.assertTrue(entered.wait(4))
            ending,ended=self.background(lambda:resolve_notice(ender,tenant_id=T,notice_id=source,actor_ref=ACTOR,reason='End the source.'))
            self.wait_blocked(ender)
            self.assertIsInstance(self.approve(other,other_snapshot),str)
            release.set();thread.join(10);ending.join(10)
        self.assertIsInstance(result[0],str);self.assertEqual(ended[0]['state'],'notice_resolved')

    def test_direct_insert_wait_then_withdrawal_refuses_without_snapshot(self):
        card,source,_,person=self.source();snapshot=self.mint(card,source,person)
        blocker=self.connection();worker=self.connection()
        before=self.conn.execute('SELECT count(*) FROM spine.impact_snapshots WHERE card_id=%s',(card,)).fetchone()
        with blocker.transaction():
            withdraw_from_approved_notice(blocker,tenant_id=T,notice_id=source,actor_ref=ACTOR,reason='Withdraw before capture.')
            thread,result=self.background(lambda:self.clone(snapshot,conn=worker))
            self.wait_blocked(worker)
        thread.join(10)
        self.assertIsInstance(result[0],psycopg.errors.CheckViolation)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.impact_snapshots WHERE card_id=%s',(card,)).fetchone(),before)

    def test_existing_fk_key_share_holders_do_not_deadlock_parent_protocol(self):
        card,source,_,person=self.source();snapshot=self.mint(card,source,person)
        first=self.connection();second=self.connection()
        first.execute('BEGIN');second.execute('BEGIN')
        first.execute('SELECT card_id FROM spine.cards WHERE card_id=%s FOR KEY SHARE',(card,))
        second.execute('SELECT card_id FROM spine.cards WHERE card_id=%s FOR KEY SHARE',(card,))
        def run(conn):
            try:
                value=self.approve(card,snapshot,conn=conn);conn.commit();return value
            except BaseException:
                conn.rollback();raise
        one,result_one=self.background(lambda:run(first));two,result_two=self.background(lambda:run(second))
        one.join(10);two.join(10)
        self.assertIsInstance(result_one[0],str);self.assertIsInstance(result_two[0],str)
        self.assertNotEqual(result_one[0],result_two[0])

    def test_nondefault_snapshot_isolation_refuses_before_capture(self):
        card,source,_,person=self.source()
        before=self._mint_counts(card)
        with self.conn.transaction():
            self.conn.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ')
            with self.assertRaisesRegex(ValueError,'READ COMMITTED'):
                self.mint(card,source,person)
        self.assertEqual(self._mint_counts(card),before)

    def test_direct_capture_first_blocks_supported_withdrawal_until_commit(self):
        card,source,_,person=self.source();snapshot=self.mint(card,source,person)
        capture=self.connection();ender=self.connection()
        with capture.transaction():
            captured=self.clone(snapshot,conn=capture)
            thread,result=self.background(lambda:withdraw_from_approved_notice(ender,
                tenant_id=T,notice_id=source,actor_ref=ACTOR,reason='Withdraw after capture.'))
            self.wait_blocked(ender)
        thread.join(10)
        self.assertEqual(result[0]['state'],'withdrawn')
        self.assertIsNotNone(self.conn.execute('SELECT snapshot_id FROM spine.impact_snapshots '
            'WHERE snapshot_id=%s',(captured,)).fetchone())

    def test_parent_terminal_change_after_wait_refuses_c1a_without_a_seal(self):
        card,source,_,person=self.source();self.end(source)
        blocker=self.connection();worker=self.connection();before=self._mint_counts(card)
        with blocker.transaction():
            blocker.execute("UPDATE spine.cards SET base='resolved',resolve='verified_resolved',protect='protect_complete' WHERE card_id=%s",(card,))
            thread,result=self.background(lambda:self.mint(card,source,person,conn=worker))
            self.wait_blocked(worker)
        thread.join(10)
        self.assertIsInstance(result[0],ValueError);self.assertIn('TERMINAL',str(result[0]))
        self.assertEqual(self._mint_counts(card),before)

    def test_inner_review_retains_new_origin_privately_without_claiming_it_was_displayed(self):
        from packages.spine.notify.compose import compose_notice,rendering_artifact
        from packages.spine.notify.approval_review import read_approval_review,review_for_artifact,safe_view
        from packages.spine.approval_lock import locked_notice
        card,source,_,person=self.source();snapshot=self.mint(card,source,person)
        notice=compose_notice(self.conn,tenant_id=T,card_id=card,audience_idx=0,
            owner_ref=ACTOR,entities=[],urgency='urgent',harm_correction=True,safety_adjacent=True)
        key=b'fictional bounded review key'
        review=read_approval_review(self.conn,tenant_id=T,notice_id=notice,approver_ref=ACTOR,review_key=key)
        artifact=rendering_artifact(self.conn,tenant_id=T,snapshot_id=snapshot,notice_id=notice)
        self.assertNotIn('correction_origin',safe_view(artifact));self.assertEqual(len(review['view']),9)
        with locked_notice(self.conn,tenant_id=T,notice_id=notice) as terms:
            changed=deepcopy(artifact);changed['correction_origin']['source_notice_id']=str(uuid4())
            mutated=review_for_artifact(self.conn,terms=terms,approver_ref=ACTOR,artifact=changed,review_key=key)
            self.assertNotEqual(mutated['commitment'],review['commitment'])
        record_approval(self.conn,tenant_id=T,notice_id=notice,approver_ref=ACTOR,reason=REASON,
            review_commitment=review['commitment'],review_key=key)
        stored,digest=self.artifact(notice)
        self.assertEqual(stored['correction_origin'],artifact['correction_origin'])
        self.assertEqual(artifact_hash(stored),bytes(digest))

    def test_send_refuses_an_actual_anchor_change_before_adapter_work(self):
        from packages.spine.notify.send import _drive_queued
        from unittest.mock import Mock
        card,source,_,person=self.source();notice=self.approve(card,self.mint(card,source,person))
        adapter=Mock()
        _drive_queued(self.conn,tenant_id=T,card_id=card,notice_id=notice,adapters={'sms':adapter})
        self.conn.execute('INSERT INTO spine.audiences(tenant_id,card_id,audience_idx) VALUES(%s,%s,42)',(T,card))
        self.conn.execute('UPDATE spine.notices SET audience_idx=42 WHERE notice_id=%s',(notice,))
        with self.assertRaisesRegex(ValueError,'approved obligation anchor'):
            _drive_queued(self.conn,tenant_id=T,card_id=card,notice_id=notice,adapters={'sms':adapter})
        adapter.assert_not_called();adapter.send.assert_not_called()

    def test_send_refuses_downgraded_or_unknown_version_before_adapter_work(self):
        from packages.spine.notify.send import _drive_queued
        from unittest.mock import Mock
        for unknown in (False,True):
            with self.subTest(unknown=unknown):
                card,source,_,person=self.source();notice=self.approve(card,self.mint(card,source,person))
                artifact,digest=self.artifact(notice)
                if unknown: artifact['artifact_format']='unknown/v9'
                else:
                    del artifact['artifact_format'];del artifact['correction_origin']
                approval=self.conn.execute('INSERT INTO spine.approvals(tenant_id,card_id,approver_ref,reason,artifact,rendering_hash) '
                    'VALUES(%s,%s,%s,%s,%s,%s) RETURNING approval_id',(T,card,ACTOR,REASON,json.dumps(artifact),digest)).fetchone()[0]
                self.conn.execute("UPDATE spine.notices SET state='pending_approval',approval_id=NULL WHERE notice_id=%s",(notice,))
                self.conn.execute("UPDATE spine.notices SET state='approved',approval_id=%s WHERE notice_id=%s",(approval,notice))
                adapter=Mock()
                with self.assertRaises(ValueError):
                    _drive_queued(self.conn,tenant_id=T,card_id=card,notice_id=notice,adapters={'sms':adapter})
                adapter.send.assert_not_called()

    def test_event_wrong_source_or_harmed_set_refuses_even_with_same_actor_and_reason(self):
        card,source,_,person=self.source()
        wrong_person=f'{person}-b0'
        event=self._sealed_correction(card,source,[wrong_person],actor=ACTOR,reason=REASON)
        snapshot=self.mint(card,source,person);before=self._mint_counts(card)
        with self.assertRaisesRegex(ValueError,'harmed set'):
            self.approve(card,snapshot,event=event)
        self.assertEqual(self._mint_counts(card),before)

    def test_cleared_pointer_requires_named_human_withdrawal_evidence(self):
        for folded,field,value in ((False,'_actor',{'type':'system_job','ref':'fictional-worker'}),
            (True,'_actor',{'type':'system_job','ref':'fictional-worker'}),
            (False,'actor_ref','another-operator'),(False,'reason','   ')):
            with self.subTest(folded=folded,field=field):
                card,source,_,person=self.source();snapshot=self.mint(card,source,person)
                withdraw_from_approved_notice(self.conn,tenant_id=T,notice_id=source,
                    actor_ref=ACTOR,reason='Withdraw the source guidance.')
                self.conn.execute("UPDATE spine.event_staging SET payload=payload || %s::jsonb "
                    "WHERE tenant_id=%s AND card_id=%s AND literal='notice.withdrawn'",
                    (json.dumps({field:value}),T,card))
                if folded:fold_staging(self.conn,tenant_id=T)
                before=self._mint_counts(card)
                with self.assertRaisesRegex(ValueError,'no matching approved-side withdrawal'):
                    self.approve(card,snapshot)
                self.assertEqual(self._mint_counts(card),before)

    def test_fresh_anchor_integer_exhaustion_is_a_typed_whole_refusal(self):
        card,source,_,person=self.source(index=2147483647)
        snapshot=self.mint(card,source,person);before=self._mint_counts(card)
        with self.assertRaisesRegex(ValueError,'No next signed SQL audience index'):
            self.approve(card,snapshot)
        self.assertEqual(self._mint_counts(card),before)

    def _closed_not_campus_fixture(self, *, discharged):
        card, source, _, person = self.source()
        snapshot = self.mint(card, source, person)
        event = self._sealed_correction(card, source, [person], actor=ACTOR)
        if discharged:
            withdraw_from_approved_notice(self.conn, tenant_id=T, notice_id=source,
                actor_ref=ACTOR, reason='Withdraw this guidance.')
            discharge_audience(self.conn, tenant_id=T, card_id=card, audience_idx=0,
                actor_ref=ACTOR, reason='The original obligation is discharged.')
        else:
            self.end(source)
        self.reopen_fixture(card, terminal='closed_not_campus')
        return card, source, person, snapshot, event

    def test_prior_not_campus_c1a_waits_for_governed_g4_selection(self):
        for discharged in (False, True):
            with self.subTest(discharged=discharged):
                card, source, person, _, _ = self._closed_not_campus_fixture(discharged=discharged)
                before = self._mint_counts(card)
                with self.assertRaisesRegex(ValueError, 'not available'):
                    self.mint(card, source, person)
                self.assertEqual(self._mint_counts(card), before)

    def test_prior_not_campus_c1b_waits_for_governed_g4_selection(self):
        for discharged in (False, True):
            with self.subTest(discharged=discharged):
                card, _, _, snapshot, _ = self._closed_not_campus_fixture(discharged=discharged)
                before = self._mint_counts(card)
                with self.assertRaisesRegex(ValueError, 'not available'):
                    self.approve(card, snapshot)
                self.assertEqual(self._mint_counts(card), before)

    def test_prior_not_campus_c1c_refuses_before_any_new_mint(self):
        for discharged in (False, True):
            with self.subTest(discharged=discharged):
                card, _, _, _, event = self._closed_not_campus_fixture(discharged=discharged)
                before = self._mint_counts(card)
                with self.assertRaisesRegex(ValueError, 'not available'):
                    confession.authorize_confession_send(self.conn, tenant_id=T, card_id=card,
                        correction_event_id=event, expiry=datetime.now(timezone.utc)+timedelta(hours=1))
                self.assertEqual(self._mint_counts(card), before)
