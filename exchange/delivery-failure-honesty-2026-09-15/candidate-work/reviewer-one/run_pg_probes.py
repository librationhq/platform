"""Two independent actual-PG callback/attribution controls, owned worker4305 only."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import unittest
import uuid

HERE=Path(__file__).resolve().parent
PACKET=HERE.parent
ROOT=HERE.parents[3]
WORKER=4305
PORT=9806
CONTAINER='spine-intake-test-pg-4305'
LABEL='delivery-failure-honesty-reviewer-one-2026-09-15'
IMAGE='sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
capture_path=HERE/'pg-results.json'
assert not capture_path.exists()
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
for key in list(os.environ):
    if key.startswith('SPINE_'): del os.environ[key]
os.environ.update(PYTHONDONTWRITEBYTECODE='1',SPINE_TEST_WORKER=str(WORKER),SPINE_DATABASE_URL=f'postgresql://postgres:test@127.0.0.1:{PORT}/postgres',SPINE_SESSION_SECRET='fictional-failure-review-secret',SPINE_PAGE_BASE_URL='https://notice.example.edu')
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
for name,item in json.loads((PACKET/'input-bindings.json').read_text())['files'].items():
    rel=Path(item['source_path'])
    assert not rel.is_absolute() and '..' not in rel.parts
    assert not any(x in str(rel).lower() for x in ('vault','dossier','founder-lane','sealed-lane','answers','.env','sheets/'))
    assert sha(ROOT/rel)==item['source_sha256'],name
life=ROOT/'exchange/r6-holds-review-binding-2026-09-14/files/packages/spine/notify/lifecycle.py'
reader=PACKET/'candidate/packages/spine/console/notice_read.py'
assert sha(life)=='d40c8676ae042dd3f0e73e0b51c71e4d3dc6dad56c7784ceb80ea01bf2c5d950'
assert sha(reader)=='4251644fa8bb41a496373c90638e6ed145db4ee6d0f102959912f9ad26850cf2'
names=subprocess.check_output(['docker','ps','-a','--format','{{.Names}}'],text=True).splitlines()
assert CONTAINER not in names,'Assigned worker occupied; nothing removed'
with socket.socket() as sock: sock.bind(('127.0.0.1',PORT))
assert subprocess.check_output(['docker','image','inspect','pgvector/pgvector:pg18','--format','{{.Id}}'],text=True).strip()==IMAGE
print('Preflight: owned worker absent, port available, existing PG18 image matched.',flush=True)
print('Runtime:',sys.version,'worker4305 localhost9806; 1GiB/2CPU/256PIDs; --pull=never',flush=True)

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module
    spec.loader.exec_module(module)
    return module
import packages.spine.notify as notify
notify.lifecycle=load('packages.spine.notify.lifecycle',life)
import packages.spine.console as console
console.notice_read=load('packages.spine.console.notice_read',reader)
from packages.spine.tests import db_util
original_run=db_util._run
def remove_owned():
    result=subprocess.run(['docker','inspect','--format','{{index .Config.Labels "libration.candidate"}}',CONTAINER],capture_output=True,text=True)
    if result.returncode: return
    assert result.stdout.strip()==LABEL,'Refuse cleanup: ownership label differs'
    subprocess.run(['docker','rm','-f','-v',CONTAINER],check=True,capture_output=True)
def bounded_run(*command,**kwargs):
    if command[:4]==('docker','rm','-f','-v'):
        assert command[4]==CONTAINER
        remove_owned()
        return subprocess.CompletedProcess(command,0,b'',b'')
    if command[:3]==('docker','run','-d'):
        command=list(command)
        command[3:3]=['--pull=never','--memory=1g','--cpus=2','--pids-limit=256','--label',f'libration.candidate={LABEL}']
        command[command.index('-p')+1]=f'127.0.0.1:{PORT}:5432'
    return original_run(*command,**kwargs)
db_util._run=bounded_run
maintained=load('packages.spine.tests.test_console_notices',PACKET/'candidate/packages/spine/tests/test_console_notices.py')
from packages.spine.notify.send import record_dlr
TENANT=maintained.TENANT

class FailureCallbackControls(unittest.TestCase):
    # Only the explicit fixture helpers are reused; no inherited test methods.
    setUpClass=classmethod(maintained.ConsoleNoticesTest.setUpClass.__func__)
    tearDownClass=classmethod(maintained.ConsoleNoticesTest.tearDownClass.__func__)
    _card=maintained.ConsoleNoticesTest._card
    _drafted=maintained.ConsoleNoticesTest._drafted
    _approved=maintained.ConsoleNoticesTest._approved
    def _row(self,notice,member,channel,state,receipt=None):
        endpoint='private-failure@example.edu' if channel=='email' else '+155501005'
        with self.conn.cursor() as cur:
            cur.execute('INSERT INTO spine.delivery_projections (tenant_id,notice_id,recipient_ref,channel,state,endpoint,detail,receipt_ref) VALUES (%s,%s,%s,%s,%s,%s,%s,%s) RETURNING delivery_id',
                        (TENANT,notice,member,channel,state,endpoint,'PRIVATE-FICTIONAL-DETAIL',receipt))
            return str(cur.fetchone()[0])
    def _public(self,card):
        os.environ['SPINE_TENANT_ID']=TENANT
        response=self.client.get(f'/api/console/cards/{card}/notices')
        self.assertEqual(response.status_code,200,response.text)
        body=response.json()
        self.assertEqual(body['card_id'],card)
        for private in ('PRIVATE-FICTIONAL','private-failure@example.edu','+155501005','receipt_ref','recipient_ref','endpoint','dlr:complaint'):
            self.assertNotIn(private,json.dumps(body))
        return [r for n in body['notices'] for r in n['deliveries']]
    def test_complaint_retry_and_late_delivery_cannot_invent_a_receipt_fate(self):
        card,notice=self._approved()
        receipt='fictional-complaint-'+uuid.uuid4().hex
        delivery=self._row(notice,'PRIVATE-FICTIONAL-RECIPIENT-A','email','gateway_accepted',receipt)
        record_dlr(self.conn,tenant_id=TENANT,provider_ref=receipt,status='complaint')
        initial=self._public(card)
        self.assertEqual([(r['state'],r['honesty'],r['claims_read'],r['count'],r['suppression_causes']) for r in initial],[('failed','presumed',False,1,[])])
        for _ in range(2): record_dlr(self.conn,tenant_id=TENANT,provider_ref=receipt,status='complaint')
        with self.assertRaisesRegex(ValueError,'no lawful move'):
            record_dlr(self.conn,tenant_id=TENANT,provider_ref=receipt,status='delivered')
        self.assertEqual(self._public(card),initial)
        with self.conn.cursor() as cur:
            cur.execute('SELECT state,detail,receipt_ref FROM spine.delivery_projections WHERE tenant_id=%s AND delivery_id=%s',(TENANT,delivery))
            self.assertEqual(cur.fetchone(),('failed','dlr:complaint',receipt))
            cur.execute('SELECT suppressed,source FROM spine.channel_suppressions WHERE tenant_id=%s AND channel=%s AND endpoint=%s AND superseded_at IS NULL',(TENANT,'email','private-failure@example.edu'))
            self.assertEqual(cur.fetchall(),[(True,'complaint')])
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s AND literal='delivery.state_changed' AND payload->>'delivery_id'=%s",(TENANT,card,delivery))
            self.assertEqual(cur.fetchone()[0],1)
    def test_same_person_other_channel_and_other_notice_keep_independent_status(self):
        card,notice=self._approved()
        other_card,other_notice=self._approved()
        member='PRIVATE-FICTIONAL-SAME-RECIPIENT'
        receipt='fictional-failed-sms-'+uuid.uuid4().hex
        self._row(notice,member,'sms','gateway_accepted',receipt)
        self._row(notice,member,'in_app','confirmed_read')
        self._row(other_notice,member,'sms','gateway_accepted','fictional-unaffected-'+uuid.uuid4().hex)
        record_dlr(self.conn,tenant_id=TENANT,provider_ref=receipt,status='failed')
        rows={(r['channel'],r['state']):r for r in self._public(card)}
        self.assertEqual(set(rows),{('sms','failed'),('in_app','confirmed_read')})
        self.assertEqual((rows['sms','failed']['honesty'],rows['sms','failed']['claims_read'],rows['sms','failed']['suppression_causes']),('presumed',False,[]))
        self.assertEqual((rows['in_app','confirmed_read']['honesty'],rows['in_app','confirmed_read']['claims_read']),('confirmed',True))
        self.assertEqual(sum(r['count'] for r in rows.values()),2)
        self.assertEqual([(r['state'],r['honesty'],r['claims_read'],r['count']) for r in self._public(other_card)],[('gateway_accepted','presumed',False,1)])

suite=unittest.defaultTestLoader.loadTestsFromTestCase(FailureCallbackControls)
assert suite.countTestCases()==2
result=None
try:
    result=unittest.TextTestRunner(verbosity=2).run(suite)
finally:
    remove_owned()
    assert CONTAINER not in subprocess.check_output(['docker','ps','-a','--format','{{.Names}}'],text=True).splitlines()
    print('Cleanup: owned container/volume removed; assigned worker absent.',flush=True)
    bindings={}
    for module in list(sys.modules.values()):
        name=getattr(module,'__file__',None)
        if name:
            path=Path(name).resolve()
            if path.is_relative_to(ROOT/'packages/spine') and path.suffix=='.py': bindings[str(path)]=sha(path)
    for path in [*db_util.MIGRATIONS,life,reader,PACKET/'candidate/packages/spine/tests/test_console_notices.py']:
        bindings[str(path)]=sha(path)
    capture={'runtime':sys.version,'image':IMAGE,'worker':WORKER,'port':PORT,'limits':{'memory':'1GiB','cpus':2,'pids':256,'pull':'never','bind':'127.0.0.1'},'methods':None if result is None else result.testsRun,'failures':None if result is None else len(result.failures),'errors':None if result is None else len(result.errors),'migration_count':len(db_util.MIGRATIONS),'cleanup':'label-checked removal; worker absent','finite_actual_imports_and_schema':bindings}
    capture_path.write_text(json.dumps(capture,indent=2)+'\n')
raise SystemExit(0 if result is not None and result.wasSuccessful() else 1)
