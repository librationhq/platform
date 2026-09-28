*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Independent finite PR70 probes. No product edits; explicitly selected methods.
Malformed primitive cases deliberately corrupt the output of real unchanged
primitives, and are not claims that the stock primitive produces that fault.
"""
import sys, json, unittest, pickle
from pathlib import Path
from datetime import timedelta
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0, '~/.codex/worktrees/platform-landing/Libration AI Platform')
import psycopg
from psycopg.pq import TransactionStatus
from packages.spine.notify import living_candidate as api
from packages.spine.tests.test_living_candidate import LivingCandidateAcquisition, LivingCandidateInputs, ObservedConnection


class InputAndOpacity(unittest.TestCase):
    def test_inherited_active_and_unhealthy_entry_never_touches_sql_or_cleanup(self):
        for status,autocommit,closed,code in [
            (TransactionStatus.ACTIVE,True,False,'connection-precondition'),
            (TransactionStatus.INTRANS,True,False,'connection-precondition'),
            (TransactionStatus.INERROR,True,False,'connection-precondition'),
            (TransactionStatus.IDLE,False,False,'connection-precondition'),
            (TransactionStatus.UNKNOWN,True,False,'connection-unusable'),
            (TransactionStatus.IDLE,True,True,'connection-unusable')]:
            calls=[]
            class Connection:
                isolation_level=read_only=deferrable=None
                def execute(self,*a,**kw): calls.append('execute');raise AssertionError()
                def cursor(self,*a,**kw): calls.append('cursor');raise AssertionError()
                def close(self):calls.append('close')
            conn=Connection();conn.closed=closed;conn.autocommit=autocommit
            conn.info=SimpleNamespace(transaction_status=status)
            with self.subTest(status=status,autocommit=autocommit,closed=closed):
                with self.assertRaises(api.CandidateUnavailable) as caught:
                    api.acquire_candidate(conn,**LivingCandidateInputs()._args())
                self.assertEqual(caught.exception.code,code)
                self.assertEqual(calls,[])
                self.assertIsNone(caught.exception.__context__)

    def test_mapping_views_slices_and_default_failures_are_opaque(self):
        obj=api._freeze({'people':[{'member_ref':'fictional-sensitive-member','reasons':[{'entity_ref':'fictional-sensitive-place'}]}]})
        nested=[obj,obj['people'],obj['people'][:],obj['people'][0],obj['people'][0]['reasons'],obj['people'][0]['reasons'][0]]
        for value in nested:
            for surface in [value]+([value.keys(),value.items(),value.values()] if hasattr(value,'keys') else []):
                self.assertNotIn('fictional-sensitive',repr(surface))
                self.assertNotIn('fictional-sensitive',str(surface))
            for encoder in (json.dumps,pickle.dumps):
                with self.assertRaises(TypeError) as caught: encoder(value)
                self.assertNotIn('fictional-sensitive',str(caught.exception))
            with self.assertRaises(TypeError): del value._items
        with self.assertRaises(ValueError) as caught: obj['people'][::0]
        self.assertNotIn('fictional-sensitive',str(caught.exception))
        self.assertEqual(obj['people'][0]['member_ref'],'fictional-sensitive-member')


class IndependentDB(LivingCandidateAcquisition):
    def test_probe_nondefault_session_settings_survive_local_override(self):
        case=self._case(); conn=self._connection()
        conn.isolation_level=psycopg.IsolationLevel.READ_COMMITTED
        conn.read_only=False;conn.deferrable=False
        before=(conn.autocommit,conn.isolation_level,conn.read_only,conn.deferrable)
        seen=[]
        def observe(raw,sql):
            if 'spine.current_tenant()' in str(sql) and not seen:
                seen.append(raw.execute('SHOW transaction_isolation').fetchone()[0])
                seen.append(raw.execute('SHOW transaction_read_only').fetchone()[0])
        self._acquire(case,ObservedConnection(conn,observe))
        self.assertEqual(seen,['repeatable read','on'])
        self.assertEqual((conn.autocommit,conn.isolation_level,conn.read_only,conn.deferrable),before)
        self.assertEqual(conn.info.transaction_status,TransactionStatus.IDLE)

    def test_probe_tenant_mismatch_stops_before_people(self):
        case=self._case()
        with patch.object(api,'resolve_people',side_effect=AssertionError('people must not run')) as resolver:
            with self.assertRaises(api.CandidateUnavailable) as caught:
                self._acquire(case,tenant_id='00000000-0000-4000-8000-000000000002')
            self.assertEqual(caught.exception.code,'tenant-context-unavailable')
            resolver.assert_not_called()
            self.assertIsNone(caught.exception.__context__)
        self.assertEqual(self.conn.info.transaction_status,TransactionStatus.IDLE)

    def test_probe_simulated_rollback_failure_closes_only_owned_connection(self):
        case=self._case(); conn=self._connection(); facts=[]
        def fail_query(raw,sql):
            if 'spine.notices' in str(sql): raise RuntimeError('fictional-sensitive-query-fault')
        class RollbackFailure(ObservedConnection):
            def execute(self,sql,*a,**kw):
                if sql=='ROLLBACK':
                    facts.append('simulated-rollback-refusal')
                    raise psycopg.OperationalError('fictional-sensitive-cleanup-fault')
                return super().execute(sql,*a,**kw)
        with self.assertRaises(api.CandidateUnavailable) as caught:
            self._acquire(case,RollbackFailure(conn,fail_query))
        self.assertEqual(caught.exception.code,'connection-unusable')
        self.assertEqual(facts,['simulated-rollback-refusal'])
        self.assertTrue(conn.closed)
        self.assertFalse(self.conn.closed)
        self.assertIsNone(caught.exception.__context__)
        self.assertNotIn('fictional-sensitive',repr(caught.exception))

    def test_probe_extra_primitive_field_is_refused(self):
        case=self._case(); original=api.expand
        def changed(*a,**kw):
            value=original(*a,**kw);object.__setattr__(value,'extra_metadata','fictional');return value
        with patch.object(api,'expand',side_effect=changed):
            with self.assertRaises(api.CandidateUnavailable) as caught:self._acquire(case)
        self.assertEqual(caught.exception.code,'computation-unavailable')

    def test_probe_inconsistent_person_flag_is_refused(self):
        case=self._case(); original=api.dedupe
        def changed(audience):
            value=original(audience)
            self.assertTrue(value.people[0].stale)
            altered=replace(value.people[0],stale=False)
            return replace(value,people=(altered,)+value.people[1:])
        with patch.object(api,'dedupe',side_effect=changed):
            try:result=self._acquire(case,freshness_threshold=timedelta(seconds=1))
            except api.CandidateUnavailable as exc:
                self.assertEqual(exc.code,'computation-unavailable');return
        print(json.dumps({'probe':'inconsistent_person_flag','accepted':True,'person_stale':result['people'][0]['stale'],'reason_stale':[r['stale'] for r in result['people'][0]['reasons']],'fault':'deliberately corrupted output after real dedupe'}),flush=True)
        self.fail('inconsistent aggregate stale flag accepted despite all reasons stale')

    def test_probe_dropped_membership_reasons_are_refused(self):
        case=self._case();original=api.union_declared_dependencies
        def changed(*a,**kw):
            value=original(*a,**kw);self.assertEqual(len(value.recipients),2)
            return replace(value,recipients=())
        with patch.object(api,'union_declared_dependencies',side_effect=changed):
            try:result=self._acquire(case)
            except api.CandidateUnavailable as exc:
                self.assertEqual(exc.code,'computation-unavailable');return
        print(json.dumps({'probe':'dropped_membership_reasons','accepted':True,'observed_count':result['observed_count'],'actual_memberships':2,'fault':'deliberately corrupted output after real union'}),flush=True)
        self.fail('union dropped all previously read membership reasons without refusal')

    def test_probe_dropped_stale_warning_is_refused(self):
        case=self._case();original=api.union_declared_dependencies
        def changed(*a,**kw):
            value=original(*a,**kw);self.assertEqual(value.stale_sources,('sis.housing',))
            return replace(value,stale_sources=())
        with patch.object(api,'union_declared_dependencies',side_effect=changed):
            try:result=self._acquire(case,freshness_threshold=timedelta(seconds=1))
            except api.CandidateUnavailable as exc:
                self.assertEqual(exc.code,'computation-unavailable');return
        print(json.dumps({'probe':'dropped_stale_warning','accepted':True,'stale_sources':list(result['warnings']['stale_sources']),'people_stale':[p['stale'] for p in result['people']],'fault':'deliberately corrupted output after real union'}),flush=True)
        self.fail('previously observed stale-source warning lost without refusal')


if __name__=='__main__':
    suite=unittest.TestSuite()
    for cls in (InputAndOpacity,IndependentDB):
        for name in sorted(n for n in cls.__dict__ if n.startswith('test_')):suite.addTest(cls(name))
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(0 if result.wasSuccessful() else 1)
