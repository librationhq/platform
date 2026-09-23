"""Finite fictional PG evidence: actual read, selected actual writers and fold.

No provider calls: adapter seams are existing in-process test fakes. Bare-row
fixtures intentionally qualify legacy/malformed evidence, not a real send.
"""
import json
import threading
import uuid
import unittest
from datetime import datetime, timedelta, timezone

import psycopg

from packages.spine.console.notice_read import read_notices
from packages.spine.notify.lifecycle import resolve_notice, expire_notice
from packages.spine.notify.send import record_dlr, record_endpoint_suppression, run_send, release_deferred
from packages.spine.store.fold import fold_staging
from packages.spine.tests import db_util
from packages.spine.tests import test_console_notices as console_cases
from packages.spine.tests import test_send_worker as send_cases
from packages.spine.tests import test_cascade_wire as cascade_cases

TENANT, CROSS = console_cases.TENANT, console_cases.CROSS
T1, FakeAdapter = send_cases.T1, send_cases.FakeAdapter
SmsAdapter, EmailAdapter = cascade_cases.SmsAdapter, cascade_cases.EmailAdapter


class CauseProjection(unittest.TestCase):
    # Reuse finite fixture helpers, not TestCase inheritance: ordinary module
    # discovery must not duplicate the maintained suites or their seed keys.
    setUpClass = classmethod(console_cases.ConsoleNoticesTest.setUpClass.__func__)
    tearDownClass = classmethod(console_cases.ConsoleNoticesTest.tearDownClass.__func__)
    _card = console_cases.ConsoleNoticesTest._card
    _drafted = console_cases.ConsoleNoticesTest._drafted
    _approved = console_cases.ConsoleNoticesTest._approved
    def _row(self, notice, *, state='endpoint_suppressed', channel='sms', detail=None, receipt=None, member=None):
        member = member or 'PRIVATE-MEMBER-' + uuid.uuid4().hex
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.delivery_projections (tenant_id,notice_id,recipient_ref,channel,state,endpoint,detail,receipt_ref) VALUES (%s,%s,%s,%s,%s,%s,%s,%s) RETURNING delivery_id",
                        (TENANT,notice,member,channel,state,'private@example.edu' if channel=='email' else '+15550149',detail,receipt))
            did=str(cur.fetchone()[0])
        return did,member

    def _stage(self,card,notice,member,why='opted_out',*,channel='sms',tenant=TENANT,patch=None,payload=None):
        if payload is None:
            payload={'notice_id':notice,'member_ref':member,'channel':channel,'why':why,
                     '_actor':{'type':'system_job','ref':'fictional-cause-test'}}
            payload.update(patch or {})
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.event_staging (tenant_id,card_id,literal,payload) VALUES (%s,%s,'delivery.endpoint_suppressed',%s) RETURNING staging_id",
                        (tenant,card,json.dumps(payload)))
            return str(cur.fetchone()[0])

    def _read(self,card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",(TENANT,))
        out=read_notices(self.conn,tenant_id=TENANT,card_id=card)
        for notice in out.notices:
            for row in notice.deliveries:
                data=row.model_dump()
                self.assertIn('suppression_causes',data,'No causal projection was returned')
                self.assertEqual(sum(c['count'] for c in data['suppression_causes']),
                                 row.count if row.state=='endpoint_suppressed' else 0)
        return out

    def _causes(self,card,channel='sms'):
        return {c.cause:c.count for n in self._read(card).notices for d in n.deliveries
                if d.channel==channel and d.state=='endpoint_suppressed' for c in d.suppression_causes}

    def test_legacy_detail_and_preference_do_not_invent_a_cause(self):
        card,notice=self._approved()
        _,member=self._row(notice,detail='opted_out — notice resolved: never sent')
        with self.conn.cursor() as cur:
            record_endpoint_suppression(cur,tenant_id=TENANT,channel='sms',endpoint='+15550149',suppressed=True,source='sms_stop')
        self.assertEqual(self._causes(card),{'unavailable':1})

    def test_mixed_bounded_causes_keep_totals_and_private_fields_out(self):
        card,notice=self._approved()
        expected={'no_endpoint':1,'opted_out':2,'audience_withdrawal':1,'notice_resolved':1,'notice_expired':1,'sibling_delivered':1,'unavailable':2}
        for why in ['no_endpoint','opted_out','opted_out','declaration_revoked','notice_resolved','notice_expired','sibling_delivered','future-cause',None]:
            _,member=self._row(notice,detail='PRIVATE-DETAIL')
            self._stage(card,notice,member,why,patch={'private_note':'PRIVATE-EVENT'})
        self.assertEqual(self._causes(card),expected)
        blob=self._read(card).model_dump_json()
        for marker in ['PRIVATE-','private@example.edu','+15550149','declaration_revoked','future-cause','recipient_ref','member_ref','payload']:
            self.assertNotIn(marker,blob)

    def test_malformed_why_values_and_payloads_preserve_unavailable_rows(self):
        card,notice=self._approved()
        for why in [None,True,7,['opted_out'],{'why':'opted_out'},'']:
            _,member=self._row(notice)
            self._stage(card,notice,member,why)
        for malformed in [[],42,None,'opted_out']:
            self._row(notice)
            # JSON null is supplied directly so _stage's default is not used.
            with self.conn.cursor() as cur:
                cur.execute("INSERT INTO spine.event_staging (tenant_id,card_id,literal,payload) VALUES (%s,%s,'delivery.endpoint_suppressed',%s)",(TENANT,card,json.dumps(malformed)))
        self.assertEqual(self._causes(card),{'unavailable':10})

    def test_duplicate_or_conflicting_matching_events_do_not_get_ranked(self):
        card,notice=self._approved()
        for meanings in [('opted_out','opted_out'),('notice_resolved','opted_out')]:
            _,member=self._row(notice)
            for why in meanings:self._stage(card,notice,member,why)
        self.assertEqual(self._causes(card),{'unavailable':2})
        fold_staging(self.conn,tenant_id=TENANT)
        self.assertEqual(self._causes(card),{'unavailable':2})

    def test_exact_grain_tenant_card_channel_member_and_uuid_type(self):
        card,notice=self._approved();other_card,other_notice=self._approved()
        _,member=self._row(notice)
        self._stage(card,notice,member,tenant=CROSS)
        self._stage(other_card,notice,member)
        self._stage(card,other_notice,member)
        self._stage(card,notice,member,channel='email')
        self._stage(card,notice,'unrelated-member')
        self._stage(card,notice,member,patch={'notice_id':[notice]})
        self._stage(card,notice,member,patch={'notice_id':'not a uuid'})
        self.assertEqual(self._causes(card),{'unavailable':1})
        self._stage(card,notice.upper(),member,'no_endpoint')
        self.assertEqual(self._causes(card),{'no_endpoint':1})

    def test_fold_moves_one_cause_without_double_count_or_false_quarantine_evidence(self):
        card,notice=self._approved();_,member=self._row(notice)
        self._stage(card,notice,member,'no_endpoint')
        self.assertEqual(self._causes(card),{'no_endpoint':1})
        folded=fold_staging(self.conn,tenant_id=TENANT)
        self.assertGreater(folded['sealed'],0)
        self.assertEqual(self._causes(card),{'no_endpoint':1})
        bad_card,bad_notice=self._approved();_,bad_member=self._row(bad_notice)
        self._stage(bad_card,bad_notice,bad_member,'opted_out',patch={'_actor':{'type':'not-a-ratified-type','ref':'fictional'}})
        self.assertGreater(fold_staging(self.conn,tenant_id=TENANT)['quarantined'],0)
        self.assertEqual(self._causes(bad_card),{'unavailable':1})

    def test_actual_fold_paused_between_insert_and_fold_flag_keeps_one_visible_cause(self):
        card,notice=self._approved();_,member=self._row(notice)
        sid=self._stage(card,notice,member,'notice_expired')
        entered=threading.Event();release=threading.Event();errors=[]
        class Cursor:
            def __init__(self,cursor):self.cursor=cursor
            def __enter__(self):self.cursor.__enter__();return self
            def __exit__(self,*args):return self.cursor.__exit__(*args)
            def __getattr__(self,name):return getattr(self.cursor,name)
            def execute(self,query,params=None):
                if str(query).startswith('UPDATE spine.event_staging SET folded') and str(params[1])==sid:
                    entered.set()
                    if not release.wait(10):raise RuntimeError('bounded fold pause timed out')
                return self.cursor.execute(query,params)
        class Connection:
            def __init__(self,conn):self.conn=conn
            def __getattr__(self,name):return getattr(self.conn,name)
            def cursor(self,*args,**kwargs):return Cursor(self.conn.cursor(*args,**kwargs))
        def run():
            try:
                with psycopg.connect(db_util.DSN,autocommit=True) as conn:
                    conn.execute("SELECT set_config('app.tenant_id',%s,false)",(TENANT,))
                    fold_staging(Connection(conn),tenant_id=TENANT)
            except BaseException as exc:errors.append(exc)
        thread=threading.Thread(target=run)
        thread.start()
        try:
            self.assertTrue(entered.wait(10),'the actual target fold did not reach the paused boundary')
            self.assertEqual(self._causes(card),{'notice_expired':1})
        finally:release.set();thread.join(10)
        self.assertFalse(thread.is_alive());self.assertEqual(errors,[])
        self.assertEqual(self._causes(card),{'notice_expired':1})

    def test_real_resolve_expire_and_sibling_cancel_are_not_stop(self):
        for act,cause in [(resolve_notice,'notice_resolved'),(expire_notice,'notice_expired')]:
            card,notice=self._approved()
            self.conn.execute("UPDATE spine.notices SET state='notice_active',expiry=now()+interval '1 day' WHERE notice_id=%s",(notice,))
            self._row(notice,state='queued',detail='held for quiet hours')
            self._row(notice,state='sending')
            act(self.conn,tenant_id=TENANT,notice_id=notice,actor_ref='fictional-operator',reason='cancelled: sms delivered first — notice expired: never sent — opted_out')
            self.assertEqual(self._causes(card),{cause:1})
            self.assertEqual([d.count for n in self._read(card).notices for d in n.deliveries if d.state=='sending'],[1])
        card,notice=self._approved();receipt='fictional-sms-'+uuid.uuid4().hex
        _,member=self._row(notice,state='gateway_accepted',receipt=receipt)
        self._row(notice,state='queued',channel='email',member=member)
        record_dlr(self.conn,tenant_id=TENANT,provider_ref=receipt,status='delivered')
        self.assertEqual(self._causes(card,'email'),{'sibling_delivered':1})

    def test_real_complaint_remains_failed_and_gets_no_suppression_cause(self):
        card,notice=self._approved();receipt='fictional-email-'+uuid.uuid4().hex
        self._row(notice,state='gateway_accepted',channel='email',receipt=receipt)
        record_dlr(self.conn,tenant_id=TENANT,provider_ref=receipt,status='complaint')
        row=self._read(card).notices[0].deliveries[0]
        self.assertEqual((row.state,row.honesty,row.claims_read),('failed','did_not_go',False))
        self.assertEqual(row.suppression_causes,[])


class MintCauses(unittest.TestCase):
    setUpClass = classmethod(send_cases.SendWorker.setUpClass.__func__)
    tearDownClass = classmethod(send_cases.SendWorker.tearDownClass.__func__)
    setUp = send_cases.SendWorker.setUp
    _authorized = send_cases.SendWorker._authorized
    _deliveries = send_cases.SendWorker._deliveries
    def _assert_causes(self,card,expected):
        out=read_notices(self.conn,tenant_id=T1,card_id=card)
        rows=[r for n in out.notices for r in n.deliveries if r.state=='endpoint_suppressed']
        self.assertEqual({c.cause:c.count for r in rows for c in r.suppression_causes},expected)

    def test_actual_mint_no_endpoint_and_opt_out(self):
        card,notice,outbox=self._authorized('gap',people=2,contacts=False)
        run_send(self.conn,tenant_id=T1,outbox_id=outbox,claimant='fictional-mint-gap',adapter=FakeAdapter())
        self._assert_causes(card,{'no_endpoint':2})
        card,notice,outbox=self._authorized('ref',people=1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT endpoint FROM spine.member_contacts WHERE tenant_id=%s AND member_ref='d1-ref-00' AND superseded_at IS NULL",(T1,))
            endpoint=cur.fetchone()[0]
            record_endpoint_suppression(cur,tenant_id=T1,channel='sms',endpoint=endpoint,suppressed=True,source='sms_stop')
        run_send(self.conn,tenant_id=T1,outbox_id=outbox,claimant='fictional-mint-optout',adapter=FakeAdapter())
        self._assert_causes(card,{'opted_out':1})
        with self.conn.cursor() as cur:
            record_endpoint_suppression(cur,tenant_id=T1,channel='sms',endpoint=endpoint,suppressed=False,source='sms_start')
        self._assert_causes(card,{'opted_out':1})

    def test_actual_revocation_mint_uses_coarse_audience_withdrawal(self):
        # Execute the maintained full declaration/approval/revocation writer
        # scenario, then independently inspect this new read projection.
        send_cases.SendWorker.test_a_REVOKED_declaration_is_WITHHELD_and_recorded(self)
        with self.conn.cursor() as cur:
            cur.execute("SELECT DISTINCT n.card_id FROM spine.notices n JOIN spine.delivery_projections d ON d.tenant_id=n.tenant_id AND d.notice_id=n.notice_id WHERE d.tenant_id=%s AND d.detail='declaration_revoked'",(T1,))
            cards=[str(row[0]) for row in cur.fetchall()]
        self.assertEqual(len(cards),1)
        self._assert_causes(cards[0],{'audience_withdrawal':1})


class DriveCauses(unittest.TestCase):
    setUpClass = classmethod(cascade_cases.CascadeWire.setUpClass.__func__)
    tearDownClass = classmethod(cascade_cases.CascadeWire.tearDownClass.__func__)
    _set_quiet = cascade_cases.CascadeWire._set_quiet
    _notice = cascade_cases.CascadeWire._notice
    def test_actual_held_drive_rechecks_optout_and_persists_its_cause(self):
        self._set_quiet(covers_now=True)
        notice,outbox=self._notice('night','routine',[('a','+15550161','fictional-night@example.edu')])
        sms,email=SmsAdapter(),EmailAdapter()
        run_send(self.conn,tenant_id=T1,outbox_id=outbox,claimant='fictional-drive',adapter=sms,email_adapter=email)
        self.assertEqual((sms.sent,email.sent),([],[]))
        with self.conn.cursor() as cur:
            record_endpoint_suppression(cur,tenant_id=T1,channel='sms',endpoint='+15550161',suppressed=True,source='sms_stop')
            cur.execute("UPDATE spine.delivery_projections SET deferred_until=now()-interval '1 second' WHERE notice_id=%s",(notice,))
            cur.execute("SELECT card_id FROM spine.notices WHERE notice_id=%s",(notice,));card=str(cur.fetchone()[0])
        release_deferred(self.conn,tenant_id=T1,adapter=sms,email_adapter=email)
        self.assertEqual(sms.sent,[])
        out=read_notices(self.conn,tenant_id=T1,card_id=card)
        row=next(d for n in out.notices for d in n.deliveries if d.channel=='sms')
        self.assertEqual(row.state,'endpoint_suppressed')
        self.assertEqual([(c.cause,c.count) for c in row.suppression_causes],[('opted_out',1)])
