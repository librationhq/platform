from datetime import datetime, timezone
import json,time
from pathlib import Path
from unittest import mock
from packages.spine.tests.test_quarantine_review import QuarantineReview, REASON, T
from packages.spine.api import console_api, session
from packages.spine.intake import damper

OUT=Path(__file__).resolve().parent
class IndependentQuarantine(QuarantineReview):
    def test_actual_prepared_and_recorded_result_export(self):
        qid=self.quarantine(payload={'occurred_at':'2026-09-14T02:03:04.123456+05:30'})
        prepared=self.prepared(qid)
        result=self.final(qid,prepared);self.assertEqual(result.status_code,200,result.text)
        got=result.json();self.assertEqual(got['recorded_reason'],REASON.strip())
        self.assertNotIn('receipt',got);self.assertNotIn('staging_id',got)
        actual=self.conn.execute('SELECT occurred_at FROM spine.reports WHERE report_id=%s',(got['report_id'],)).fetchone()[0]
        self.assertEqual(actual,datetime.fromisoformat('2026-09-14T02:03:04.123456+05:30'))
        wire={'review':prepared,'result':got}
        (OUT/'actual-server-wire.json').write_text(json.dumps(wire,indent=2)+'\n')
        (OUT/'web/src/console/actualServerWire.ts').write_text('export const actualWire = '+json.dumps(wire)+' as const\n')

    def test_expiry_after_successful_result_verification_restores_measured_drain(self):
        self.backlog();qid=self.quarantine();review=self.prepared(qid);before=self.snapshot();observed=[]
        original=console_api.verified_quarantine_result
        real_now=time.time();clock={'now':real_now}
        def verified_then_expire(cur,**kw):
            result=original(cur,**kw)
            cur.execute('SELECT count(*) FROM spine.reports');reports=cur.fetchone()[0]
            cur.execute('SELECT count(*) FROM spine.intake_overflow');overflow=cur.fetchone()[0]
            observed.append((result['disposition'],reports,overflow,kw['produced'][1][3]))
            clock['now']=real_now+100000
            return result
        with mock.patch.object(session.time,'time',side_effect=lambda:clock['now']),mock.patch.object(console_api,'verified_quarantine_result',side_effect=verified_then_expire):
            result=self.final(qid,review)
        self.assertEqual(observed,[('admitted',2,0,'quarantine.readmitted')])
        self.assertEqual(result.status_code,401,result.text);self.assertEqual(self.snapshot(),before)
        print('Independent post-verification expiry observed:',observed,'HTTP',result.status_code,flush=True)

    def test_actual_insert_receipt_payload_tamper_refuses_and_restores_drain(self):
        self.backlog();qid=self.quarantine();review=self.prepared(qid);before=self.snapshot();observed=[]
        original=console_api.readmit_quarantined
        def inserted_then_corrupt(conn,**kw):
            output,receipt=original(conn,**kw)
            self.assertIsNotNone(receipt);observed.append(receipt[3])
            conn.execute("UPDATE spine.event_staging SET payload=jsonb_set(payload,'{readmitted_reason}',%s::jsonb) WHERE staging_id=%s",(json.dumps('Fictional private corruption marker'),receipt[0]))
            return output,receipt
        with mock.patch.object(console_api,'readmit_quarantined',side_effect=inserted_then_corrupt):result=self.final(qid,review)
        self.assertEqual(observed,['quarantine.readmitted']);self.assertEqual(result.status_code,500,result.text)
        self.assertNotIn('corruption marker',result.text);self.assertEqual(self.snapshot(),before)

    def test_failure_after_verified_overflow_has_no_false_reversal_or_partial_queue(self):
        qid=self.quarantine();review=self.prepared(qid)
        for i in range(damper.ADMISSION['unverified_per_window']):
            damper.submit_report(self.conn,tenant_id=T,source_channel='member_sms',reporter_ref=None,
                verification_tier='unverified',content_text=f'Independent fictional queue pressure {i}.',
                provenance={'source':'member_sms','chain':'direct'})
        before=self.snapshot();original=console_api.verified_quarantine_result;seen=[]
        def verified_then_fail(cur,**kw):
            result=original(cur,**kw);seen.append((result['disposition'],kw['produced'][1]))
            raise RuntimeError('Fictional post-verification overflow failure')
        with mock.patch.object(console_api,'verified_quarantine_result',side_effect=verified_then_fail):result=self.final(qid,review)
        self.assertEqual(seen,[('overflowed',None)]);self.assertEqual(result.status_code,500,result.text);self.assertEqual(self.snapshot(),before)
        print('Independent actual capacity overflow verified and rolled back:',seen,flush=True)

PROBES=['test_failure_after_verified_overflow_has_no_false_reversal_or_partial_queue']
