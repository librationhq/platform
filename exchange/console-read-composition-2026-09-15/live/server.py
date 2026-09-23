"""Root's fictional session/browser witness; never an application entry point.

Serves the frozen composed server candidate. Fixture-only membership/transport
controls are test instruments, not product capabilities or new human authority.
Start only for the reviewed consumer's finite browser run; stop removes the
owned local database after preserving actual target/event/task evidence.
"""
import asyncio
import uuid
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PACKET = ROOT / 'exchange/r6-freeze-review-binding-2026-09-14'
COMPOSITION = ROOT / 'exchange/r6-holds-review-binding-2026-09-14'
CORE = PACKET / 'v2'
POSTURE = PACKET / 'posture-cure/v2'
WORKER = 4309
CONTAINER = f'spine-intake-test-pg-{WORKER}'
PORT = 5501 + WORKER
LABEL = 'console-read-composition-browser-2026-09-15'
TENANT = '00000000-0000-4000-8000-0000000000e2'
PATCH = '88a5499af1e7a40be362a5c919051c22b7da0f2fe715ebdb2373fa9338a0a6d8'
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
for name in list(os.environ):
    if name.startswith('SPINE_'):
        del os.environ[name]
os.environ['SPINE_TEST_WORKER'] = str(WORKER)
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


assert digest(COMPOSITION / 'candidate.patch') == PATCH
assert digest(COMPOSITION / 'source-manifest.json') == 'e13772753b8bdf15d76f1b46e3addb15adbdca1a835a1c4e92c5ca8c726288a2'
manifest = json.loads((COMPOSITION / 'source-manifest.json').read_text())
for name, binding in manifest['files'].items():
    actual = ROOT / name
    assert (digest(actual) if actual.exists() else None) == binding['source_sha256'], name
    assert digest(ROOT / binding['candidate_path']) == binding['candidate_sha256'], name
for name, expected in manifest['dependencies'].items():
    assert digest(ROOT / name) == expected, name
for name, expected in manifest['frozen_originals'].items():
    assert digest(ROOT / name) == expected, name
for inputs in (json.loads((CORE / 'source-manifest.json').read_text())['runtime_dependency_files'],
               json.loads((POSTURE / 'read-inputs.json').read_text())):
    for name, expected in inputs.items():
        assert digest(ROOT / name) == expected, name


FAILURE = ROOT / 'exchange/delivery-failure-honesty-2026-09-15/candidate-work'
assert digest(FAILURE/'source-manifest.json') == '6e0fd6df0c60e27c4ef85924f763e0adac647de2462724bc82c4372bec120569'
failure_manifest = json.loads((FAILURE/'source-manifest.json').read_text())
for name,item in failure_manifest['submitted_files'].items():
    assert digest(FAILURE/'candidate'/name) == item['candidate_sha256'], name
    actual=ROOT/name
    assert (digest(actual) if actual.exists() else None) == item['actual_original_sha256'], name

CLIENT = HERE.parent
assert digest(CLIENT/'source-manifest.json') == '6567b65caa7440f5b24d6fb44714b1eec94c05d1b54756d3d873b4420d3f2891'
client_manifest = json.loads((CLIENT/'source-manifest.json').read_text())
for name,item in client_manifest['submitted_files'].items():
    assert digest(CLIENT/'candidate'/name) == item['candidate_sha256'], name
    actual=ROOT/name
    assert (digest(actual) if actual.exists() else None) == item['actual_original_sha256'], name


def owned_remove():
    inspected = subprocess.run(['docker', 'inspect', '--format',
        '{{index .Config.Labels "libration.candidate"}}', CONTAINER],
        capture_output=True, text=True)
    if inspected.returncode:
        return
    assert inspected.stdout.strip() == LABEL, 'Different owner; refusing cleanup'
    subprocess.run(['docker', 'rm', '-f', '-v', CONTAINER], check=True, capture_output=True)


image = subprocess.check_output(['docker','image','inspect','pgvector/pgvector:pg18','--format','{{.Id}}'],text=True).strip()
assert image == 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
names = subprocess.run(['docker', 'ps', '-a', '--format', '{{.Names}}'],
    check=True, capture_output=True, text=True).stdout.splitlines()
assert CONTAINER not in names, 'Assigned worker occupied; refusing replacement'
for port in (PORT, 4181):
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', port))

import packages.spine.notify as notify
for name in ('freeze', 'compose', 'restore_reach_review', 'restore_reach', 'notice_action_review'):
    setattr(notify, name, load('packages.spine.notify.' + name,
        CORE / 'files/packages/spine/notify' / (name + '.py')))
import packages.spine.console as console
for name in ('dispatch_review', 'freeze_review'):
    setattr(console, name, load('packages.spine.console.' + name,
        CORE / 'files/packages/spine/console' / (name + '.py')))
console.posture = load('packages.spine.console.posture',
    POSTURE / 'files/packages/spine/console/posture.py')
import packages.spine as spine
spine.escalation = load('packages.spine.escalation', COMPOSITION / 'files/packages/spine/escalation.py')
spine.protect = load('packages.spine.protect', COMPOSITION / 'files/packages/spine/protect.py')
notify.lifecycle = load('packages.spine.notify.lifecycle', COMPOSITION / 'files/packages/spine/notify/lifecycle.py')
console.holds_review = load('packages.spine.console.holds_review', COMPOSITION / 'files/packages/spine/console/holds_review.py')
console.notice_read = load('packages.spine.console.notice_read', FAILURE / 'candidate/packages/spine/console/notice_read.py')
assert digest(Path(console.notice_read.__file__)) == '4251644fa8bb41a496373c90638e6ed145db4ee6d0f102959912f9ad26850cf2'
import packages.spine.api as api
api.console_api = load('packages.spine.api.console_api', COMPOSITION / 'files/packages/spine/api/console_api.py')
from packages.spine.tests import db_util
original_run = db_util._run


def bounded_run(*command, **kwargs):
    if command[:4] == ('docker', 'rm', '-f', '-v'):
        owned_remove()
        return subprocess.CompletedProcess(command, 0, b'', b'')
    if command[:3] == ('docker', 'run', '-d'):
        command = list(command)
        command[3:3] = ['--pull=never', '--memory=1g', '--cpus=2', '--pids-limit=256',
            '--label', f'libration.candidate={LABEL}']
        command[command.index('-p') + 1] = f'127.0.0.1:{PORT}:5432'
    return original_run(*command, **kwargs)


db_util._run = bounded_run
db_util.MIGRATIONS = [*db_util.MIGRATIONS,
    POSTURE / 'files/db/migrations/0125_the_switch_names_its_actual_episode.sql']
notices_module = load('packages.spine.tests.test_console_notices',
    FAILURE/'candidate/packages/spine/tests/test_console_notices.py')
cause_module = load('packages.spine.tests.test_suppression_causes',
    FAILURE/'candidate/packages/spine/tests/test_suppression_causes.py')
from packages.spine.api.app import app
from packages.spine.notify.send import record_dlr
from fastapi import FastAPI, Request
from starlette.responses import JSONResponse, Response
import uvicorn

fixture = None
fixture_app = FastAPI(title='Fictional console read and focus witness')
case_mode = 'actual'
aux_mode = 'actual'
armed = False
pending = None
serial = 0
card = notice = receipt = None
AUX = {'/api/console/dispatch', '/api/console/quarantine', '/api/console/escalations'}


def record(name, value):
    with (HERE/name).open('a') as out:
        out.write(json.dumps(value, default=str)+'\n')


@fixture_app.middleware('http')
async def observed_transport(request, call_next):
    global armed, pending, serial
    path = request.url.path
    is_case = request.method == 'GET' and path == f'/api/console/cards/{card}/notices'
    is_aux = request.method == 'GET' and path in AUX
    chosen = case_mode if is_case else aux_mode
    held = None
    if is_case and armed:
        armed = False
        serial += 1
        held = {'serial':serial, 'event':asyncio.Event(), 'mode':chosen, 'body_ready':False}
        pending = held
    response = await call_next(request)
    record('requests.jsonl', {'method':request.method,'path':path,'status':response.status_code})
    if not (is_case or is_aux):
        return response
    raw = b''.join([part async for part in response.body_iterator])
    body = json.loads(raw)
    record('actual-reads.jsonl', {'path':path,'mode':chosen,'held_serial':held['serial'] if held else None,'status':response.status_code,'body':body})
    if held:
        held['body_ready'] = True
        try:
            await asyncio.wait_for(held['event'].wait(), timeout=180)
        except TimeoutError:
            record('hold-errors.jsonl', {'serial':held['serial'],'error':'fixture hold expired'})
            return JSONResponse({'detail':'Fictional held read expired.'},status_code=504)
        finally:
            if pending is held: pending = None
    if response.status_code != 200:
        return JSONResponse(body,status_code=response.status_code)
    if chosen == 'outage':
        delivered = {'detail':'Fictional notice read outage.'}
        status = 503
    elif chosen == 'malformed':
        delivered = {'data':'PRIVATE-RESPONSE-BODY'}
        status = 200
    elif chosen == 'undecodable':
        record('browser-reads.jsonl', {'path':path,'mode':chosen,'status':200,'raw':'PRIVATE-RESPONSE-BODY { not json'})
        return Response('PRIVATE-RESPONSE-BODY { not json',media_type='application/json')
    elif chosen == 'invalid' and is_case:
        for n in body['notices']:
            for d in n['deliveries']:
                if d['state'] == 'failed': d['claims_read'] = True
        delivered,status = body,200
    else:
        delivered,status = body,200
    record('browser-reads.jsonl', {'path':path,'mode':chosen,'status':status,'body':delivered})
    return JSONResponse(delivered,status_code=status)


@fixture_app.post('/fixture/arm-case/{mode}')
async def arm_case(mode: str):
    global case_mode, armed
    if mode not in ('actual','invalid','outage'):
        return JSONResponse({'detail':'Unknown fixture mode'},status_code=400)
    if armed or pending is not None:
        return JSONResponse({'detail':'A fixture read is already held or armed'},status_code=409)
    case_mode,armed = mode,True
    record('controls.jsonl', {'arm_case':mode})
    return {'armed':True,'mode':mode}


@fixture_app.get('/fixture/state')
async def fixture_state():
    return {'armed':armed,'pending':None if pending is None else {k:v for k,v in pending.items() if k != 'event'},'case_mode':case_mode,'aux_mode':aux_mode}


@fixture_app.post('/fixture/release-case')
async def release_case():
    if pending is None or not pending['body_ready']:
        return JSONResponse({'detail':'No response is ready to release'},status_code=409)
    record('controls.jsonl', {'release':pending['serial'],'mode':pending['mode']})
    pending['event'].set()
    return {'released':pending['serial']}


@fixture_app.post('/fixture/aux-mode/{mode}')
async def set_aux_mode(mode: str):
    global aux_mode
    if mode not in ('actual','malformed','undecodable'):
        return JSONResponse({'detail':'Unknown fixture mode'},status_code=400)
    aux_mode = mode
    record('controls.jsonl', {'aux_mode':mode})
    return {'aux_mode':mode}


def counts():
    return {table: fixture.conn.execute(f'SELECT count(*) FROM spine.{table} WHERE tenant_id=%s',
            (TENANT,)).fetchone()[0] for table in
            ('cards','audiences','notices','delivery_projections','event_staging','events','outbox','escalation_tasks')}


try:
    cause_module.CauseProjection.setUpClass()
    fixture = cause_module.CauseProjection()
    os.environ['SPINE_SESSION_SECRET'] = 'fictional-console-read-browser-session'
    os.environ['SPINE_PAGE_BASE_URL'] = 'https://notice.example.edu'
    fixture.conn.execute("INSERT INTO spine.operators (tenant_id,handle,display_name,password_hash) VALUES (%s,'dean-rivera','Dean Rivera',crypt('meridian-sandbox',gen_salt('bf')))",(TENANT,))
    card,notice = fixture._approved()
    # Approved notice uses actual assessment, frozen artifact and approval.
    # Delivery and cause seeds below are deliberately bare read fixtures.
    for why in ('no_endpoint','opted_out','opted_out','declaration_revoked','notice_resolved','notice_expired','sibling_delivered','unknown',None):
        _,member = fixture._row(notice,detail='PRIVATE-FIXTURE-DETAIL')
        fixture._stage(card,notice,member,why)
    fixture._row(notice,state='failed',channel='email')
    receipt = 'fictional-browser-complaint-'+uuid.uuid4().hex
    fixture._row(notice,state='gateway_accepted',channel='email',receipt=receipt)
    fixture._row(notice,state='gateway_accepted',channel='sms')
    fixture._row(notice,state='confirmed_read',channel='in_app')
    (HERE/'seed.json').write_text(json.dumps({'tenant':TENANT,'card':card,'notice':notice,'counts':counts(),'delivery_rows':13,'cause_rows':9},indent=2)+'\n')
    fixture_app.mount('/',app)
    print(json.dumps({'ready':True,'worker':WORKER,'backend_patch':PATCH,'reader':digest(Path(console.notice_read.__file__)),'card':card}),flush=True)
    uvicorn.run(fixture_app,host='127.0.0.1',port=4181,log_level='info')
finally:
    try:
        if fixture is not None:
            (HERE/'final-database-counts.json').write_text(json.dumps(counts(),indent=2)+'\n')
            cause_module.CauseProjection.tearDownClass()
    finally:
        owned_remove()
        remaining = subprocess.check_output(['docker','ps','-a','--format','{{.Names}}'],text=True).splitlines()
        assert CONTAINER not in remaining
        bindings = {}
        for module in list(sys.modules.values()):
            file = getattr(module,'__file__',None)
            if file:
                p = Path(file).resolve()
                if p.is_relative_to(ROOT/'packages/spine') and p.suffix == '.py':
                    bindings[str(p)] = digest(p)
        for p in db_util.MIGRATIONS: bindings[str(p)] = digest(p)
        for name,item in failure_manifest['submitted_files'].items():
            p=FAILURE/'candidate'/name
            assert digest(p) == item['candidate_sha256'],name
            bindings[str(p)] = digest(p)
        for name,item in client_manifest['submitted_files'].items():
            p=CLIENT/'candidate'/name
            assert digest(p) == item['candidate_sha256'],name
            bindings[str(p)] = digest(p)
        (HERE/'runtime-bindings.json').write_text(json.dumps({'inputs':bindings,'image':image,'worker':WORKER,'cleanup':'owned database absent','migration_count':len(db_util.MIGRATIONS)},indent=2)+'\n')
        print('Owned fixture database absent after cleanup.',flush=True)
