"""Reviewed quarantine re-entry: actual PG/API, fictional data only."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import os
import time
import unittest
from unittest import mock
import uuid

import psycopg
from fastapi.testclient import TestClient
from packages.spine.tests import db_util
from packages.spine.api import console_api, session
from packages.spine.intake import damper

T = db_util.TENANT
REASON = '\u00a0 The fictional intake defect was corrected. \u3000'


class QuarantineReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ['SPINE_DATABASE_URL'] = db_util.DSN
        os.environ['SPINE_TENANT_ID'] = T
        os.environ['SPINE_SESSION_SECRET'] = 'quarantine-review-fictional-secret'
        from packages.spine.api.app import app
        cls.client = TestClient(app, raise_server_exceptions=False)
        cls.conn = cls.connection()

    @classmethod
    def connection(cls):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
        conn.execute("SET statement_timeout='10s'")
        return conn

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        cls.client.close()
        db_util.stop_db()

    def setUp(self):
        self.client.cookies.clear()
        for table in ('intake_meta.content_keys','spine.intake_overflow','spine.staging_quarantine',
                      'spine.event_staging','spine.reports','spine.dek_registry','spine.cards'):
            self.conn.execute('DELETE FROM ' + table)
        self.signin()

    def signin(self, handle='dean-rivera'):
        r = self.client.post('/api/console/session/login', json={'handle':handle,'password':'meridian-sandbox'})
        self.assertEqual(r.status_code,200,r.text)
        return self.client.get('/api/console/session/whoami').json()

    def quarantine(self, *, source=damper.INTAKE_SOURCE, payload=None, tenant=T):
        p = dict(source_channel='member_sms',reporter_ref='reporter@example.edu',verification_tier='unverified',
                 content_text='A fictional uneven step '+str(uuid.uuid4()),
                 provenance={'source':'member_sms','chain':'direct'}, occurred_at=None)
        if payload is not None: p.update(payload)
        stored = dict(source=source,payload=p,overflow_id=str(uuid.uuid4()))
        qid = str(self.conn.execute('INSERT INTO spine.staging_quarantine(tenant_id,staging_row,reason) VALUES(%s,%s,%s) RETURNING quarantine_id',
                    (tenant,json.dumps(stored),'Fictional machine reason.')).fetchone()[0])
        return qid

    def prepare(self, qid, reason=REASON):
        return self.client.post(f'/api/console/quarantine/{qid}/readmit-review',json={'reason':reason})

    def final(self, qid, review, reason=REASON):
        return self.client.post(f'/api/console/quarantine/{qid}/readmit',json={'reason':reason,'review_commitment':review['commitment']})

    def prepared(self, qid, reason=REASON):
        r=self.prepare(qid,reason);self.assertEqual(r.status_code,200,r.text);return r.json()

    def snapshot(self):
        out={}
        for table in ('intake_meta.content_keys','spine.intake_overflow','spine.staging_quarantine',
                      'spine.event_staging','spine.reports','spine.dek_registry','spine.cards'):
            rows=self.conn.execute('SELECT to_jsonb(t) FROM '+table+' t').fetchall()
            out[table]=sorted(json.dumps(row[0],sort_keys=True) for row in rows)
        return out

    def test_prepare_is_side_effect_free_and_exact_private_binding(self):
        qid=self.quarantine();before=self.snapshot();r=self.prepared(qid)
        self.assertEqual(self.snapshot(),before)
        self.assertEqual(set(r),{'format','target','actor','proposal','commitment'})
        self.assertEqual(r['format'],'quarantine-readmit-review/v1')
        self.assertEqual(set(r['target']),{'quarantine_id','reason','quarantined_at','source','readmittable','claimed_channel','claimed_tier','claimed_lane'})
        self.assertEqual(r['target'],self.client.get('/api/console/quarantine').json()['quarantined'][0])
        self.assertEqual(r['actor'],self.client.get('/api/console/session/whoami').json())
        self.assertEqual(r['proposal'],{'reason':REASON,'recorded_reason':REASON.strip()})
        self.assertRegex(r['commitment'],r'^[0-9a-f]{64}$')
        self.assertNotIn('reporter@example.edu',json.dumps(r))
        self.assertNotIn('content_text',json.dumps(r))
        self.conn.execute("UPDATE spine.staging_quarantine SET staging_row=jsonb_set(staging_row,'{payload,reporter_ref}','\"other@example.edu\"') WHERE quarantine_id=%s",(qid,))
        changed=self.prepared(qid);self.assertEqual(changed['target'],r['target'])
        self.assertNotEqual(changed['commitment'],r['commitment'])

    def test_reason_only_final_has_no_http_bypass(self):
        qid=self.quarantine();before=self.snapshot()
        r=self.client.post(f'/api/console/quarantine/{qid}/readmit',json={'reason':REASON})
        self.assertEqual(r.status_code,422,r.text);self.assertEqual(self.snapshot(),before)

    def test_admitted_result_is_exact_and_private_receipt_is_not_returned(self):
        qid=self.quarantine(payload={'reporter_ref':'  reporter@example.edu  ','occurred_at':'2026-09-01T01:02:03.123456Z'})
        review=self.prepared(qid);r=self.final(qid,review);self.assertEqual(r.status_code,200,r.text)
        out=r.json();self.assertEqual(set(out),{'format','quarantine_id','actor','reason','recorded_reason','readmitted_by','readmitted_at','disposition','card_id','report_id'})
        self.assertEqual((out['format'],out['disposition']),('quarantine-readmit-result/v1','admitted'))
        self.assertEqual(out['actor'],review['actor']);self.assertEqual(out['reason'],REASON);self.assertEqual(out['recorded_reason'],REASON.strip())
        actual=self.conn.execute('SELECT card_id,reporter_ref,occurred_at,provenance FROM spine.reports WHERE report_id=%s',(out['report_id'],)).fetchone()
        self.assertEqual(str(actual[0]),out['card_id']);self.assertEqual(actual[1],'reporter@example.edu')
        self.assertEqual(actual[2],datetime(2026,9,1,1,2,3,123456,tzinfo=timezone.utc))
        original=self.conn.execute('SELECT created_at FROM spine.staging_quarantine WHERE quarantine_id=%s',(qid,)).fetchone()[0]
        self.assertEqual(actual[3]['time'],original.isoformat())
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE literal='quarantine.readmitted'").fetchone()[0],1)
        self.assertNotIn('staging_id',r.text);self.assertNotIn('reporter@example.edu',r.text)

    def test_hidden_public_policy_and_raw_reason_changes_refuse_without_writes(self):
        mutations=[("reason=reason||' changed'",()),("created_at=created_at+interval '1 microsecond'",()),
            ("staging_row=jsonb_set(staging_row,'{payload,content_text}','\"Different private text.\"')",()),
            ("staging_row=jsonb_set(staging_row,'{payload,provenance,chain}','\"revised\"')",()),
            ("staging_row=jsonb_set(staging_row,'{overflow_id}',%s::jsonb)",(json.dumps(str(uuid.uuid4())),))]
        for sql,args in mutations:
            with self.subTest(sql=sql):
                qid=self.quarantine();review=self.prepared(qid)
                self.conn.execute('UPDATE spine.staging_quarantine SET '+sql+' WHERE quarantine_id=%s',(*args,qid))
                before=self.snapshot();r=self.final(qid,review)
                self.assertEqual(r.status_code,409,r.text);self.assertEqual(self.snapshot(),before)
        for policy,name in ((damper.ADMISSION,'window_seconds'),(damper.BURST,'identical_tolerance')):
            qid=self.quarantine();review=self.prepared(qid);before=self.snapshot()
            with mock.patch.dict(policy,{name:policy[name]+1}):
                self.assertEqual(self.final(qid,review).status_code,409)
            self.assertEqual(self.snapshot(),before)
        qid=self.quarantine();review=self.prepared(qid);before=self.snapshot()
        self.assertEqual(self.final(qid,review,REASON.strip()).status_code,409)
        self.assertEqual(self.snapshot(),before)

    def test_paged_and_unrelated_row_changes_do_not_invalidate(self):
        qid=self.quarantine();review=self.prepared(qid);self.quarantine()
        self.conn.execute('UPDATE spine.staging_quarantine SET paged_at=now() WHERE quarantine_id=%s',(qid,))
        self.assertEqual(self.final(qid,review).status_code,200)

    def test_overflow_is_verified_without_inventing_reversal_event(self):
        qid=self.quarantine();review=self.prepared(qid)
        # Queue pressure is deliberately not a review commitment input.
        for i in range(damper.ADMISSION['unverified_per_window']):
            damper.submit_report(self.conn,tenant_id=T,source_channel='member_sms',reporter_ref=None,
                verification_tier='unverified',content_text=f'Fictional queue pressure at step {i}.',provenance={'source':'member_sms','chain':'direct'})
        r=self.final(qid,review);self.assertEqual(r.status_code,200,r.text);out=r.json()
        self.assertEqual(set(out),{'format','quarantine_id','actor','reason','recorded_reason','readmitted_by','readmitted_at','disposition','overflow_id'})
        self.assertEqual(out['disposition'],'overflowed')
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.intake_overflow WHERE overflow_id=%s',(out['overflow_id'],)).fetchone()[0],1)
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE literal='quarantine.readmitted'").fetchone()[0],0)

    def test_malformed_producer_and_receipt_outputs_roll_back(self):
        original=console_api.readmit_quarantined
        for defect in ('missing','wrong-card','wrong-receipt','extra'):
            with self.subTest(defect=defect):
                qid=self.quarantine();review=self.prepared(qid);before=self.snapshot()
                def broken(*a,**kw):
                    result,receipt=original(*a,**kw)
                    if defect=='missing':return result
                    if defect=='wrong-card':result['card_id']=str(uuid.uuid4())
                    if defect=='wrong-receipt':receipt=(uuid.uuid4(),*receipt[1:])
                    if defect=='extra':result['overflow_id']=str(uuid.uuid4())
                    return result,receipt
                with mock.patch.object(console_api,'readmit_quarantined',side_effect=broken):
                    r=self.final(qid,review)
                self.assertEqual(r.status_code,500,r.text);self.assertEqual(self.snapshot(),before)

    def test_direct_default_result_and_non_autocommit_contract_survive(self):
        qid=self.quarantine()
        out=damper.readmit_quarantined(self.conn,tenant_id=T,quarantine_id=qid,operator_ref='dean-rivera',reason=REASON)
        self.assertEqual(set(out),{'quarantine_id','readmitted_by','readmitted_at','disposition','card_id','report_id'})
        qid=self.quarantine();before=self.snapshot()
        with psycopg.connect(db_util.DSN,autocommit=False) as c:
            with self.assertRaisesRegex(ValueError,'AUTOCOMMIT'):
                damper.readmit_quarantined(c,tenant_id=T,quarantine_id=qid,operator_ref='dean-rivera',reason=REASON,with_record=True)
        self.assertEqual(self.snapshot(),before)

    def wait_for_lock(self, owner):
        deadline=time.monotonic()+5
        while time.monotonic()<deadline:
            row=self.conn.execute("SELECT pid FROM pg_stat_activity WHERE datname=current_database() AND %s=ANY(pg_blocking_pids(pid)) AND pid<>pg_backend_pid()",(owner.info.backend_pid,)).fetchone()
            if row:return row[0]
            time.sleep(.01)
        self.fail('Expected lock wait was not observed')

    def test_actual_cookie_expiry_after_each_wait_rolls_back_all_work(self):
        for wait in ('quarantine','operator','campus','channel','literal'):
            with self.subTest(wait=wait):
                qid=self.quarantine();review=self.prepared(qid)
                before=self.snapshot()
                with self.connection() as owner, ThreadPoolExecutor(max_workers=1) as pool:
                    owner.execute('BEGIN')
                    if wait=='quarantine':owner.execute('SELECT quarantine_id FROM spine.staging_quarantine WHERE quarantine_id=%s FOR UPDATE',(qid,))
                    elif wait=='operator':owner.execute("SELECT operator_id FROM spine.operators WHERE tenant_id=%s AND handle='dean-rivera' FOR UPDATE",(T,))
                    elif wait=='campus':owner.execute('SELECT tenant_id FROM spine.tenants WHERE tenant_id=%s FOR UPDATE',(T,))
                    elif wait=='channel':owner.execute('SELECT pg_advisory_xact_lock(hashtext(%s))',(f'{T}:member_sms',))
                    else:owner.execute("SELECT literal FROM spine.event_literals WHERE literal='quarantine.readmitted' FOR UPDATE")
                    future=pool.submit(self.final,qid,review)
                    self.wait_for_lock(owner)
                    # The real signed-token expiry predicate is exercised after
                    # initial authentication, not a mocked require_operator.
                    with mock.patch.object(session.time,'time',return_value=time.time()+100000):
                        owner.commit();r=future.result(6)
                self.assertEqual(r.status_code,401,r.text);self.assertEqual(self.snapshot(),before)

    def test_post_channel_expiry_restores_opportunistically_drained_queue(self):
        qid=self.quarantine();review=self.prepared(qid)
        payload=dict(source_channel='member_sms',reporter_ref='older@example.edu',verification_tier='unverified',
            content_text='An older fictional report.',provenance={'source':'member_sms','chain':'direct'},occurred_at=None)
        self.conn.execute("INSERT INTO spine.intake_overflow(tenant_id,payload,priority) VALUES(%s,%s,'normal')",(T,json.dumps(payload)))
        before=self.snapshot()
        with self.connection() as owner,ThreadPoolExecutor(max_workers=1) as pool:
            owner.execute('BEGIN');owner.execute('SELECT pg_advisory_xact_lock(hashtext(%s))',(f'{T}:member_sms',))
            future=pool.submit(self.final,qid,review);self.wait_for_lock(owner)
            with mock.patch.object(session.time,'time',return_value=time.time()+100000):
                owner.commit();r=future.result(6)
        self.assertEqual(r.status_code,401,r.text);self.assertEqual(self.snapshot(),before)

    def test_two_quarantines_share_channel_without_a_lock_cycle(self):
        a,b=self.quarantine(),self.quarantine();ra,rb=self.prepared(a),self.prepared(b)
        with self.connection() as owner,ThreadPoolExecutor(max_workers=2) as pool:
            owner.execute('BEGIN');owner.execute('SELECT pg_advisory_xact_lock(hashtext(%s))',(f'{T}:member_sms',))
            first=pool.submit(self.final,a,ra);second=pool.submit(self.final,b,rb)
            self.wait_for_lock(owner);owner.commit()
            results=[first.result(6),second.result(6)]
        self.assertEqual([r.status_code for r in results],[200,200])
        self.assertEqual(len({r.json()['report_id'] for r in results}),2)
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE literal='quarantine.readmitted'").fetchone()[0],2)

    def test_two_finals_for_one_row_have_one_result_and_one_refusal(self):
        qid=self.quarantine();review=self.prepared(qid)
        with self.connection() as owner,ThreadPoolExecutor(max_workers=2) as pool:
            owner.execute('BEGIN');owner.execute('SELECT quarantine_id FROM spine.staging_quarantine WHERE quarantine_id=%s FOR UPDATE',(qid,))
            first=pool.submit(self.final,qid,review);second=pool.submit(self.final,qid,review)
            self.wait_for_lock(owner);owner.commit();results=[first.result(6),second.result(6)]
        self.assertEqual(sorted(r.status_code for r in results),[200,409])
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.reports').fetchone()[0],1)
