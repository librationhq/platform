"""Actual inherited C1c UUID refusal and two-process duplicate-arming witnesses."""
from datetime import datetime,timedelta,timezone
import json
from pathlib import Path
import select
import subprocess
import sys
import time
import unittest
# Normal unittest needs only the repository. The bounded exchange runner may
# provide its explicit finite source bootstrap to the isolated child process.
if __name__ == '__main__' and len(sys.argv)>2 and sys.argv[1]=='--worker' and sys.argv[2]:
    import importlib.util
    bootstrap=Path(sys.argv[2])
    sys.path.insert(0,str(bootstrap.parent))
    spec=importlib.util.spec_from_file_location('candidate_overlay',bootstrap)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);module.install()
else:
    sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from packages.spine.tests import test_confession as fixture
from packages.spine.notify import confession

T=fixture.T
HERE=Path(__file__).resolve().parent


class C1cUuidIdentity(unittest.TestCase):
    setUpClass=classmethod(fixture.Confession.setUpClass.__func__)
    tearDownClass=classmethod(fixture.Confession.tearDownClass.__func__)
    _n=0
    _seed_member=fixture.Confession._seed_member
    _a_signed_notice=fixture.Confession._a_signed_notice
    _sealed_correction=fixture.Confession._sealed_correction

    def test_equivalent_card_uuid_is_a_lawful_c1c_target(self):
        card,source,_,person=self._a_signed_notice()
        self.assertNotEqual(card,card.upper())
        event=self._sealed_correction(card,source,[person],actor='fictional-operator')
        notice=confession.authorize_confession_send(self.conn,tenant_id=T,card_id=card.upper(),
            correction_event_id=event,expiry=datetime.now(timezone.utc)+timedelta(hours=1))
        self.assertIsInstance(notice,str)

    def test_equivalent_event_spellings_cannot_arm_twice_across_processes(self):
        card,source,_,person=self._a_signed_notice()
        event=self._sealed_correction(card,source,[person],actor='fictional-operator')
        self.assertNotEqual(event,event.upper())
        children=[]
        def spawn(value):
            bootstrap=getattr(sys.modules.get('candidate_overlay'),'__file__','')
            process=subprocess.Popen([sys.executable,str(Path(__file__).resolve()),'--worker',bootstrap,card,value],
                stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
            children.append(process)
            return process,json.loads(process.stdout.readline())['pid']
        def resume(process):
            process.stdin.write('continue\n');process.stdin.flush()
        try:
            first,_=spawn(event)
            self.assertEqual(json.loads(first.stdout.readline()),{'past_double_arm_guard':True})
            second,pid=spawn(event.upper())
            bypassed=None
            deadline=time.monotonic()+5
            while time.monotonic()<deadline:
                if select.select([second.stdout],[],[],.02)[0]:
                    self.assertEqual(json.loads(second.stdout.readline()),{'past_double_arm_guard':True})
                    bypassed=True;break
                row=self.conn.execute('SELECT wait_event_type FROM pg_stat_activity WHERE pid=%s',(pid,)).fetchone()
                if row==('Lock',):bypassed=False;break
            self.assertIsNotNone(bypassed,'Second process neither entered nor waited on its lease.')
            resume(first)
            first_result=json.loads(first.stdout.readline());first.wait(10)
            if bypassed:resume(second)
            second_result=json.loads(second.stdout.readline());second.wait(10)
            effects=self.conn.execute("SELECT (SELECT count(*) FROM spine.notices WHERE tenant_id=%s AND card_id=%s AND correction_event_id=%s), "
                "(SELECT count(*) FROM spine.impact_snapshots WHERE tenant_id=%s AND card_id=%s AND harm_correction), "
                "(SELECT count(*) FROM spine.outbox o JOIN spine.notices n ON n.tenant_id=o.tenant_id "
                "AND o.payload_ref->>'notice_id'=n.notice_id::text WHERE n.tenant_id=%s AND n.card_id=%s AND n.correction_event_id=%s) ",
                (T,card,event,T,card,T,card,event)).fetchone()
            print('C1C_UUID_WITNESS '+json.dumps({'lease_bypassed':bypassed,'first':first_result,
                'second':second_result,'notice_snapshot_outbox_counts':effects}),flush=True)
            self.assertIn('notice_id',first_result)
            self.assertEqual(effects,(1,1,1),'Equivalent UUID spellings created duplicate irreversible corrections.')
            self.assertFalse(bypassed)
            self.assertEqual(second_result.get('error'),'ValueError')
        finally:
            for child in children:
                if child.poll() is None:
                    try:resume(child)
                    except (BrokenPipeError,ValueError):pass
                    try:child.wait(12)
                    except subprocess.TimeoutExpired:child.terminate();child.wait(3)
                child.stdin.close();child.stdout.close();child.stderr.close()


if __name__ == '__main__' and len(sys.argv)>1 and sys.argv[1]=='--worker':
    import psycopg
    from unittest.mock import patch
    from packages.spine.tests import db_util
    card,event=sys.argv[3:]
    with psycopg.connect(db_util.DSN,autocommit=True) as conn:
        conn.execute("SELECT set_config('app.tenant_id',%s,false)",(db_util.TENANT,))
        conn.execute("SET statement_timeout='10s'")
        print(json.dumps({'pid':conn.info.backend_pid}),flush=True)
        original=confession.mint_correction_audience
        def paused(*args,**kwargs):
            print(json.dumps({'past_double_arm_guard':True}),flush=True)
            if sys.stdin.readline().strip()!='continue':
                raise RuntimeError('bounded fixture continuation missing')
            return original(*args,**kwargs)
        try:
            with patch.object(confession,'mint_correction_audience',paused):
                notice=confession.authorize_confession_send(conn,tenant_id=db_util.TENANT,
                    card_id=card,correction_event_id=event,
                    expiry=datetime.now(timezone.utc)+timedelta(hours=1))
            print(json.dumps({'notice_id':notice}),flush=True)
        except Exception as error:
            print(json.dumps({'error':type(error).__name__,'message':str(error)}),flush=True)
