"""Supplemental independent old-source native observations. SOURCE ONLY / UNRUN.
7 methods; 10 explicit baseline scenarios. No successor API is imported/called.
Only B05/B06 assert missing input protection and are possible behavioral reds.
Every import/install/owner/fixture failure is setup, never an intended red.
"""
import unittest
from uuid import uuid4
from baseline_bindings import (open_sources,cleanup_case,NativeObservations,SetupBindingDebt)

class CompletionOldSource(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base,cls.adapter_module,cls.modules=open_sources(cls)
    def setUp(self):
        self.db=self.base(methodName='runTest')
        self.addCleanup(cleanup_case,self.db)
        self.db.setUp()
        self.db.assert_runtime_principal(self.db.app)
        self.fx=self.adapter_module.make_fixture(case=self.db)
        self.native=NativeObservations(self.db,self.fx,self.modules)
    def live(self,*,scope='authorized',policy='exercise'):
        subject=self.fx.birth(policy=policy,scope=scope,path='immediate')
        foundation=self.native.foundation(subject)
        self.assertEqual(str(foundation['tenant_id']),str(self.db.tenant))
        self.assertEqual(str(foundation['report_id']),subject.report_id)
        self.assertTrue(subject.source_marker)
        return subject
    def test_late_keeps_native_owner_no_clock_reset(self):
        # B01: no ReportFixture.control readiness refusal and no due producer.
        for cause in ('hold','discovery','restore','exit'):
            with self.subTest(cause=cause):
                subject=self.live();foundation=self.native.foundation(subject)
                self.fx.wait(subject,boundary='expired')
                prior=self.native.evaluation(subject)
                self.assertEqual(prior['clock_state'],'EXPIRED')
                result,interval=self.native.keep(subject,cause)
                self.assertEqual(result['status'],'APPLIED')
                self.assertFalse(interval['tolling']);self.assertIsNone(interval['ended_at'])
                self.assertEqual(interval['cause'],cause)
                self.assertEqual(self.native.foundation(subject),foundation)
                after=self.native.evaluation(subject)
                self.assertEqual(after['deadline'],prior['deadline'])
                self.assertEqual(after['clock_state'],'EXPIRED')
                closed,ended=self.native.keep(subject,cause,closing=interval)
                self.assertEqual(closed['status'],'APPLIED');self.assertIsNotNone(ended['ended_at'])
                self.assertEqual(self.native.foundation(subject),foundation)
                self.assertEqual(self.native.evaluation(subject)['deadline'],prior['deadline'])
                # Stable due identity/state is a future native observation debt,
                # not asserted absent by querying a nonexistent successor table.
    def test_initial_repeat_scope_and_same_act_identity(self):
        # B02: initial SCOPE, idempotent SAME act, genuine repeat SCOPE -> v2.
        subject=self.live(scope='missing');foundation=self.native.foundation(subject)
        act,first=self.native.scope(subject)
        first_row=self.native.exact_attempt(subject,first)
        self.assertEqual(first_row['declared_operation'],'SCOPE')
        self.assertEqual(first_row['operation'],'SCOPE')
        self.assertEqual(first['source_version'],1)
        same_act,same=self.native.scope(subject,act=act)
        self.assertEqual(same_act,act);self.assertEqual(same['status'],'UNCHANGED')
        for key in ('attempt_id','resolution_id','source_version','revision','staging_id'):self.assertEqual(same[key],first[key])
        _,second=self.native.scope(subject)
        second_row=self.native.exact_attempt(subject,second)
        self.assertEqual(second_row['declared_operation'],'SCOPE')
        self.assertEqual(second_row['operation'],'SOURCE_CORRECTION')
        self.assertEqual(second['source_version'],2)
        self.assertEqual(self.native.foundation(subject),foundation)
        self.assertEqual(self.native.exact_attempt(subject,first),first_row)
    def test_applied_control_history_and_erase_reader_refusal(self):
        # B03: normally ACKed APPLIED control, NOT a fabricated lost ACK.
        subject=self.live();result,_=self.native.keep(subject,'discovery')
        retained=self.native.exact_attempt(subject,result)
        self.assertEqual(retained['status'],'APPLIED')
        self.fx.correction(subject,expected_version=1)
        self.assertEqual(self.native.exact_attempt(subject,result),retained)
        fresh=self.native.same_operator_connection()
        native=self.native.public_attempt(result['attempt_id'],conn=fresh)
        self.assertEqual(native['status'],'APPLIED')
        self.assertEqual(str(native['attempt_id']),result['attempt_id'])
        opened=[]
        def open_read():
            conn=self.native.same_operator_connection();opened.append(conn);return conn
        before=self.fx.retained(subject)
        with self.assertRaises(self.modules['authority'].RetentionDatabaseError) as caught:
            self.modules['lifecycle'].retained_attempt(open_read,tenant_id=self.db.tenant,attempt_id=result['attempt_id'])
        self.assertEqual(caught.exception.code,'RET_RECOVERY_FAILED')
        self.assertIsNone(caught.exception.__cause__);self.assertIsNone(caught.exception.__context__)
        self.assertIsNone(getattr(caught.exception,'diag',None))
        self.assertEqual(len(opened),1);self.assertTrue(opened[0].closed)
        self.assertEqual(self.fx.retained(subject),before)
        # Passing here PRESERVES erase-only recovery. Future retained_control
        # must separately prove committed APPLIED recovery; this is not its red.
    def test_absent_exact_attempt_is_unknown_and_read_only(self):
        # B04: existing reader's native missing row, no history guess or replay.
        subject=self.live();missing=str(uuid4());before=self.fx.retained(subject)
        opened=[]
        def open_read():
            conn=self.native.same_operator_connection();opened.append(conn);return conn
        result=self.modules['lifecycle'].retained_attempt(open_read,tenant_id=self.db.tenant,attempt_id=missing)
        self.assertEqual(result,{'status':'UNKNOWN_COMMIT','attempt_id':missing,'result':None})
        self.assertEqual(len(opened),1);self.assertTrue(opened[0].closed)
        self.assertEqual(self.fx.retained(subject),before)
    def test_expired_words_do_not_reach_actual_u1_prompt(self):
        # B05: only a reachable assertion failure after all native setup facts
        # qualify can be an intended red. R2 view/decryption may already refuse.
        subject=self.live();initial=self.native.prompt(subject)
        if subject.source_marker not in initial.user:raise SetupBindingDebt('COMPLETION_INITIAL_PROMPT_NOT_REACHED')
        self.fx.wait(subject,boundary='expired')
        if self.native.evaluation(subject)['clock_state']!='EXPIRED':raise SetupBindingDebt('COMPLETION_EXPIRY_NOT_OBSERVED')
        raw=self.native.one('SELECT content_text FROM spine.reports WHERE tenant_id=%s AND report_id=%s',(self.db.tenant,subject.report_id))
        if type(raw['content_text']) is not str or subject.source_marker not in raw['content_text']:raise SetupBindingDebt('COMPLETION_SOURCE_WORD_NOT_OBSERVED')
        prompt=self.native.prompt(subject)
        self.assertNotIn(subject.source_marker,prompt.system)
        self.assertNotIn(subject.source_marker,prompt.user)
    def test_missing_policy_words_do_not_reach_actual_u1_prompt(self):
        # B06: missing authority is a genuine native birth, not a fake clock.
        subject=self.live(scope='missing',policy='missing')
        if self.fx._head(subject)['policy_id'] is not None:raise SetupBindingDebt('COMPLETION_MISSING_POLICY_NOT_OBSERVED')
        raw=self.native.one('SELECT content_text FROM spine.reports WHERE tenant_id=%s AND report_id=%s',(self.db.tenant,subject.report_id))
        if type(raw['content_text']) is not str or subject.source_marker not in raw['content_text']:raise SetupBindingDebt('COMPLETION_SOURCE_WORD_NOT_OBSERVED')
        prompt=self.native.prompt(subject)
        self.assertNotIn(subject.source_marker,prompt.system)
        self.assertNotIn(subject.source_marker,prompt.user)
    def test_pending_scope_keeps_input_and_withholds_prose(self):
        # B07: preserve lawful initial words, without granting prose authority.
        subject=self.live(scope='missing')
        self.assertIsNone(self.fx._head(subject)['scope_act_id'])
        self.assertIsNotNone(self.fx._head(subject)['policy_id'])
        prompt=self.native.prompt(subject)
        self.assertIn(subject.source_marker,prompt.user)
        before=self.fx.enumerate_members(subject)
        self.fx.store(subject,marker='Fictional initial segmentation explanation.')
        after=self.fx.enumerate_members(subject)
        for family in ('prose','keys'):self.assertEqual(after[family],before[family])
        # Native APPLICABLE application with genuine capture remains a future
        # interface control; the old returned tuple is not proof of currentness.
