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

METHODS = ('test_continuous_tail_cannot_extend_cycle_or_starve_old_refusal', 'test_cycle_capture_waits_for_genuine_uncommitted_original_owner')
PROPOSED_METHODS = (
    'test_continuous_tail_cannot_extend_cycle_or_starve_old_refusal',
    'test_cycle_capture_waits_for_genuine_uncommitted_original_owner',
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
        failures=[]
        def trace(frame,event,value):
            if frame.f_code is evidence.publish_fictional_observation.__code__:
                if event=='exception' and isinstance(value[1],psycopg.Error):
                    failures.append((value[1].sqlstate,value[1].diag.message_primary))
                return trace
            return None
        with self.observed_pass(schedule):
            previous,previous_thread=sys.gettrace(),threading.gettrace()
            sys.settrace(trace);threading.settrace(trace)
            try:
                result=self.sweep(state)
            finally:
                sys.settrace(previous);threading.settrace(previous_thread)
        self.assertEqual(len(visited),1)
        self.assertEqual(result['visited'],1)
        self.assertIsNone(state._connection)
        self.assertEqual(result['cleanup'],'confirmed')
        return result,visited[0],failures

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
        first,key,failures=self.one_visit_budget(state)
        self.assertEqual(key,old)
        self.assertEqual(len(first['items']),1)
        self.assertEqual({k:v for k,v in first['items'][0].items() if k!='error_kind'},
            dict(observation_id=str(old.observation_id),status='refused',phase='write'))
        self.assertTrue(first['items'][0]['error_kind'])
        self.assertEqual(failures,[('PIQ01','Fictional selected publication assembly refusal')])
        self.assertEqual(first['status'],'budget_exhausted')
        self.assertEqual((state._after,state._upper),(old,original[-1]))
        for image,row in zip(before,rows):self.assertEqual(self.original_attempt_image(row[0]),image)

        # Genuine higher arrivals between bounded calls; no row/clock/cursor
        # fabrication. The next page has unvisited debt ahead of the old cursor.
        rows.append(self.genuine_observation())
        new_tail=self.upper();self.assertGreater(new_tail,original[-1])
        self.assertEqual(self.page(after=old,upper=state._upper),original[1:])
        before=[self.original_attempt_image(row[0]) for row in rows]
        second,key,failures=self.one_visit_budget(state)
        self.assertEqual(failures,[])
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
        third,key,failures=self.one_visit_budget(state)
        self.assertEqual(failures,[])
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

    def test_cycle_capture_waits_for_genuine_uncommitted_original_owner(self):
        # The current tenant admission lock makes the contemplated lower-key
        # late-commit interleaving unreachable. Qualify that actual serialization
        # instead of weakening the lock to manufacture a scheduler witness.
        card,receipt,observation=self.deferred_observation()
        self.assertEqual(self.page(),())
        before=self.original_attempt_image(card)
        state=recovery.PublicationRecovery()
        entered=threading.Event()
        result={}
        def observe(frame,event,value,record):
            if event=='call' and frame.f_code is evidence.upper_unpublished_fictional_observation.__code__:
                self.assertEqual(frame.f_locals['tenant_id'],UUID(self.tenant))
                self.assertEqual(frame.f_locals['scope_id'],self.scope)
                self.assertNotIn('pid',result)
                # Native connection metadata only; no SQL/product call from a
                # suppressed callback. The main ordinary thread queries locks.
                result['pid']=frame.f_locals['conn'].info.backend_pid
                entered.set()
        def sweep():
            try:result['value']=self.sweep(state)
            except BaseException as exc:result['error']=exc
        thread=threading.Thread(target=sweep,daemon=False)
        def clean_thread():
            if thread.ident is not None:thread.join(8)
            self.assertFalse(thread.is_alive(),'Original-owner witness left its actual sweep thread alive.')
        self.addCleanup(clean_thread)
        with self.observed_pass(observe):
            with self.connect(self.runner_dsn) as owner:
                with self.held(owner,self.tenant):
                    self.write_observation(owner,observation)
                    original_key=self.key(owner,observation)
                    thread.start()
                    self.assertTrue(entered.wait(1))
                    end=time.monotonic()+2
                    blockers=None
                    while time.monotonic()<end:
                        row=self.observer.execute('SELECT pg_blocking_pids(pid),wait_event_type FROM '
                            'pg_stat_activity WHERE pid=%s',(result['pid'],)).fetchone()
                        if row and owner.info.backend_pid in row[0]:
                            self.assertEqual(row[1],'Lock')
                            blockers=row[0]
                            break
                        self.assertTrue(thread.is_alive(),repr(result.get('error')))
                        time.sleep(.01)
                    self.assertIsNotNone(blockers,'Actual scope reader did not wait for the original writer.')
                    self.assertNotIn('value',result)
                    self.assertIsNone(state._after)
                    self.assertIsNone(state._upper,'High-water acquisition must wait for real admission, not bypass it.')
                # Actual original owner COMMIT precedes the reader's upper key.
            clean_thread()
            if 'error' in result:raise result['error']
        value=result['value']
        self.assertEqual((value['visited'],value['confirmed'],value['cleanup']),(1,1,'confirmed'))
        self.assertEqual(value['items'],[dict(observation_id=str(original_key.observation_id),status='published')])
        self.assertEqual((state._after,state._upper),(None,None))
        self.assert_published(observation)
        self.assertEqual(self.original_attempt_image(card),before)
        self.assertEqual(self.page(),())
        self.assertEqual((receipt.settlement_status,receipt.late_status),('committed','unconfirmed'),
                         'The historical dispatch receipt is not rewritten by later publication.')
        print('PUBLICATION_FAIRNESS '+json.dumps(dict(case='original_owner_serialization',
            real_observations=1,actual_blockers=True,original_commit_before_scope_capture=True,
            below_cursor_interleaving_claim=False,original_observation_id=str(observation.observation_id),
            provider_calls_during_sweep=0)),flush=True)


def load_tests(loader,tests,pattern):
    return loader.suiteClass(PublicationFairnessContracts(name) for name in METHODS)
