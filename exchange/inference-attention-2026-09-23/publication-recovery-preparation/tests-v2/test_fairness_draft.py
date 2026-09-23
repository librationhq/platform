"""Disabled standalone finite-cycle witnesses; no worker integration claim.

Use source08 worker/pipeline, unchanged Q5 candidate03 SQL and the real Q5 wire
fixture. Candidate01 publication worker/pipeline remain refused and unselected.
No clock, observation value, cursor, SQL result or product callable is replaced.
"""
from contextlib import contextmanager
import json
import sys
import threading
import time
from uuid import UUID

import psycopg
import inference_attention_evidence as evidence
import inference_dispatch_composition as composition
import inference_late_observations as late
import inference_observation_recovery as recovery
from inference_attention_contracts import EvidenceContracts

METHODS = ()
PROPOSED_METHODS = (
    'test_continuous_tail_cannot_extend_cycle_or_starve_old_refusal',
    'test_below_cursor_commit_reappears_before_later_tail_next_cycle',
)


class DeferredObservationFixture(RuntimeError):
    """Named pre-body persistence failure, not a fabricated SQL response."""


class PublicationFairnessContracts(EvidenceContracts):
    @contextmanager
    def observed_pass(self, hook=None, *, shutdown=False):
        # Preserve the real fixture's profile guard and ordinary hooks. Only
        # the expressly requested automatic late-write failure adds a trace.
        with super().observed_pass(hook, shutdown=shutdown) as observed:
            if not getattr(self, '_defer_observation', False):
                yield observed
                return
            previous, previous_thread = sys.gettrace(), threading.gettrace()
            def trace(frame, event, value):
                if event == 'call' and frame.f_code is late.record_fictional_observation.__code__:
                    self.assertEqual(self._deferred_calls, [])
                    self._deferred_calls.append((frame.f_locals['conn'], frame.f_locals['observation']))
                    raise DeferredObservationFixture('Fictional automatic late-record entry refusal')
                return None if previous is None else previous(frame, event, value)
            sys.settrace(trace)
            threading.settrace(trace)
            try:
                yield observed
            finally:
                sys.settrace(previous)
                threading.settrace(previous_thread)

    def peer(self, **options):
        peer = super().peer(**options)
        if getattr(self, '_defer_observation', False):
            self.assertIsNone(self._deferred_peer)
            self._deferred_peer = peer
        return peer

    def fixture_health_reset(self):
        # Explicit population construction between actual six-second calls.
        # Never claim natural breaker admission of an unlimited failing stream.
        self.admin.execute("UPDATE spine.provider_health SET outcomes='[]'::jsonb,opened_at=NULL,probing=false,"
            'probe_tenant_id=NULL,probe_attempt_id=NULL,probe_nonce=NULL,probe_acquired_at=NULL,'
            "updated_at=clock_timestamp() WHERE provider='anthropic'")

    def genuine_observation(self):
        self.fixture_health_reset()
        return self.observation_case()

    def deferred_observation(self):
        self.fixture_health_reset()
        self._deferred_calls = []
        self._deferred_peer = None
        self._defer_observation = True
        try:
            with self.assertRaises(composition.DispatchUncertain) as caught:
                # The inherited actual 6/30 watchdog and prefix/final fixture
                # runs intact. Its expected committed late-write assertions
                # are not claimed: the real coordinator raises before them.
                self.direct_case(observation_race=True)
        finally:
            self._defer_observation = False
        receipt = caught.exception.receipt
        observation = receipt.late_observation
        self.assertEqual((receipt.settlement_status, receipt.late_status), ('committed','unconfirmed'))
        self.assertEqual(receipt.facts.outcome, 'first_progress')
        self.assertIsNone(receipt.output); self.assertIsNone(receipt.completion)
        self.assertIsNotNone(observation)
        self.assertEqual(len(self._deferred_calls),1)
        connection, actual = self._deferred_calls[0]
        self.assertIs(actual,observation)
        self.assertTrue(connection.closed)
        self.assertEqual(receipt.observation.cursor.frame_count,2)
        self.assertGreater(observation.cursor.frame_count,receipt.observation.cursor.frame_count)
        self.assertEqual(observation.cursor.request_id,receipt.request_id)
        self.assertEqual((receipt.observation.facts.tokens_in,receipt.observation.facts.tokens_out),(17,None))
        self.assertEqual(observation.facts.tokens_out,5)
        self.assertEqual((self._deferred_peer.accepts,set(self._deferred_peer.requests)),(1,{'u1'}))
        self.assertFalse(self.peers, 'Original fixture must close its real peer even on uncertainty.')
        def read(c):
            self.assertEqual(c.execute('SELECT count(*) FROM spine.inference_attempt_observations '
                'WHERE tenant_id=%s AND observation_id=%s',(self.tenant,observation.observation_id)).fetchone(),(0,))
            for table in ('inference_attempt_settlements','inference_terminal_meters'):
                self.assertEqual(c.execute('SELECT count(*) FROM spine.'+table+' WHERE tenant_id=%s AND attempt_id=%s',
                    (self.tenant,receipt.attempt_id)).fetchone(),(1,))
            return str(c.execute('SELECT card_id FROM spine.inference_attempts WHERE tenant_id=%s AND attempt_id=%s',
                (self.tenant,receipt.attempt_id)).fetchone()[0])
        card=self.owned(self.store,read)
        return card,receipt,observation

    def page(self, *, after=None, upper=None, limit=32):
        return self.owned(self.store,lambda c:evidence.page_unpublished_fictional_observations(c,
            tenant_id=UUID(self.tenant),scope_id=self.scope,after=after,upper=upper,limit=limit))

    def upper(self):
        return self.owned(self.store,lambda c:evidence.upper_unpublished_fictional_observation(c,
            tenant_id=UUID(self.tenant),scope_id=self.scope))

    def sweep(self, state):
        return recovery.sweep_fictional_publications(state,persistence_dsn=self.runner_dsn,
            tenant_id=UUID(self.tenant),scope_id=self.scope)

    def write_observation(self, conn, observation):
        return late.record_fictional_observation(conn,observation=observation)

    def key(self, conn, observation):
        row=conn.execute('SELECT recorded_at,observation_id FROM spine.inference_attempt_observations '
            'WHERE tenant_id=%s AND observation_id=%s',(self.tenant,observation.observation_id)).fetchone()
        self.assertIsNotNone(row)
        return evidence.ObservationCursor(*row)

    def assert_published(self, observation):
        value=self.owned(self.store,lambda c:evidence.read_fictional_publication(c,
            tenant_id=UUID(self.tenant),observation_id=observation.observation_id))
        self.assertIsNotNone(value);self.assertEqual(value.staging_id,observation.observation_id)
        self.assertEqual(self.owned(self.store,lambda c:c.execute('SELECT count(*) FROM '
            'spine.inference_observation_publications WHERE tenant_id=%s AND observation_id=%s',
            (self.tenant,observation.observation_id)).fetchone()),(1,))
        self.assertEqual(self.receipt(observation),{'status':'pending'})

    def one_visit_budget(self, state):
        visited=[]
        def schedule(frame,event,value,observed):
            if event=='return' and frame.f_code is recovery._visit.__code__ and not visited:
                self.assertIs(frame.f_locals['state'],state)
                visited.append(frame.f_locals['key'])
                remaining=frame.f_locals['deadline']-time.monotonic()
                if remaining>0:
                    time.sleep(remaining+.02)
        with self.observed_pass(schedule):
            result=self.sweep(state)
        self.assertEqual(len(visited),1)
        self.assertEqual(result['visited'],1)
        self.assertIsNone(state._connection)
        self.assertEqual(result['cleanup'],'confirmed')
        return result,visited[0]

    def test_continuous_tail_cannot_extend_cycle_or_starve_old_refusal(self):
        rows=[self.genuine_observation(),self.genuine_observation()]
        original=self.page()
        self.assertEqual(len(original),2)
        self.assertEqual(self.upper(),original[-1])
        old=original[0]
        self.admin.execute('INSERT INTO spine.publication_recovery_faults VALUES(%s,%s)',
                           (self.tenant,old.observation_id))
        self.addCleanup(lambda:self.admin.execute('DELETE FROM spine.publication_recovery_faults WHERE tenant_id=%s',
                                                 (self.tenant,)))
        state=recovery.PublicationRecovery()
        before=[self.original_attempt_image(row[0]) for row in rows]
        first,key=self.one_visit_budget(state)
        self.assertEqual(key,old)
        self.assertEqual(first['items'],[dict(observation_id=str(old.observation_id),status='refused',
                                            phase='write',error_kind='RaiseException')])
        self.assertEqual(first['status'],'budget_exhausted')
        self.assertEqual((state._after,state._upper),(old,original[-1]))
        for image,row in zip(before,rows):self.assertEqual(self.original_attempt_image(row[0]),image)

        # Genuine higher arrivals between bounded calls; no row/clock/cursor
        # fabrication. The next page has unvisited debt ahead of the old cursor.
        rows.append(self.genuine_observation())
        new_tail=self.upper();self.assertGreater(new_tail,original[-1])
        self.assertEqual(self.page(after=old,upper=state._upper),original[1:])
        before=[self.original_attempt_image(row[0]) for row in rows]
        second,key=self.one_visit_budget(state)
        self.assertEqual(key,original[-1])
        self.assertEqual((second['status'],second['confirmed']),('page_end_observed',1))
        self.assertEqual((state._after,state._upper),(None,None))
        self.assertNotIn(str(new_tail.observation_id),[v['observation_id'] for v in second['items']])
        for image,row in zip(before,rows):self.assertEqual(self.original_attempt_image(row[0]),image)

        rows.append(self.genuine_observation())
        newest=self.upper();self.assertGreater(newest,new_tail)
        self.admin.execute('DELETE FROM spine.publication_recovery_faults WHERE tenant_id=%s AND observation_id=%s',
                           (self.tenant,old.observation_id))
        before=[self.original_attempt_image(row[0]) for row in rows]
        third,key=self.one_visit_budget(state)
        self.assertEqual(key,old,'Next finite cycle must revisit old refusal before chasing new higher debt.')
        self.assertEqual(third['confirmed'],1)
        self.assertEqual((state._after,state._upper),(old,newest))
        old_observation=next(row[3] for row in rows if row[3].observation_id==old.observation_id)
        self.assert_published(old_observation)
        self.assertEqual({k.observation_id for k in self.page()}, {new_tail.observation_id,newest.observation_id})
        for image,row in zip(before,rows):self.assertEqual(self.original_attempt_image(row[0]),image)
        print('PUBLICATION_FAIRNESS '+json.dumps(dict(case='continuous_tail_finite_prefix',
            real_observations=4,real_first_progress_seconds=6,shared_sweep_seconds=5,page_limit=32,
            fixed_first_upper=str(original[-1].observation_id),old_refusal_revisited=True,
            deliberate_budget_holds=3,worker_integration=False)),flush=True)

    def test_below_cursor_commit_reappears_before_later_tail_next_cycle(self):
        # All real provider work ends before holding a SQL owner. Each exact
        # producer observation survived a named, proved pre-body write failure.
        rows=[self.deferred_observation() for _ in range(3)]
        low,middle,tail=[row[2] for row in rows]
        self.assertEqual(self.page(),())
        state=recovery.PublicationRecovery()
        first=SystemExit('Fictional original publication read interruption')
        hits=[]
        def trace(frame,event,value):
            if event=='call' and frame.f_code is evidence.read_fictional_publication.__code__:
                self.assertEqual(frame.f_locals['observation_id'],middle.observation_id)
                hits.append(first)
                raise first
            return None
        with self.connect(self.runner_dsn) as owner:
            with self.held(owner,self.tenant):
                self.write_observation(owner,low)
                low_key=self.key(owner,low)
                self.owned(self.store,lambda c:self.write_observation(c,middle))
                middle_key=self.owned(self.store,lambda c:self.key(c,middle))
                self.assertLess(low_key,middle_key)
                self.assertEqual(self.page(),(middle_key,),'The uncommitted lower row must be invisible to scan.')
                with self.observed_pass():
                    previous,previous_thread=sys.gettrace(),threading.gettrace()
                    sys.settrace(trace);threading.settrace(trace)
                    try:
                        with self.assertRaises(SystemExit) as caught:self.sweep(state)
                    finally:
                        sys.settrace(previous);threading.settrace(previous_thread)
                self.assertIs(caught.exception,first);self.assertEqual(hits,[first])
                self.assertEqual((state._after,state._upper),(middle_key,middle_key))
                self.assertIsNone(state._connection)
            # Actual lower-row COMMIT occurs only here, after the cursor moved.
        self.owned(self.store,lambda c:self.write_observation(c,tail))
        tail_key=self.owned(self.store,lambda c:self.key(c,tail))
        self.assertGreater(tail_key,middle_key)
        self.assertEqual(self.page(),(low_key,middle_key,tail_key))
        before=[self.original_attempt_image(row[0]) for row in rows]
        result=self.sweep(state)
        self.assertTrue(result['wrapped'])
        self.assertTrue(result['items'])
        self.assertEqual(result['items'][0]['observation_id'],str(low.observation_id))
        self.assertEqual(result['items'][0]['status'],'published')
        confirmed={UUID(item['observation_id']) for item in result['items'] if item['status'] in
                   ('published','already_published','confirmed_after_uncertainty')}
        for _ in range(3):
            if len(confirmed)==3:break
            more=self.sweep(state)
            confirmed.update(UUID(item['observation_id']) for item in more['items'] if item['status'] in
                             ('published','already_published','confirmed_after_uncertainty'))
        self.assertEqual(confirmed,{low.observation_id,middle.observation_id,tail.observation_id})
        for image,row in zip(before,rows):
            self.assert_published(row[2])
            self.assertEqual(self.original_attempt_image(row[0]),image)
        self.assertEqual(self.page(),())
        print('PUBLICATION_FAIRNESS '+json.dumps(dict(case='below_cursor_commit',
            real_observations=3,original_control_once=True,actual_recorded_at_order=True,
            lower_commit_after_cursor=True,new_tail_did_not_delay_lower=True,
            original_observation_ids=True,provider_calls_during_sweep=0)),flush=True)


def load_tests(loader,tests,pattern):
    raise RuntimeError('Disabled standalone fairness witnesses; independent source/test/instrument selection remains required.')
