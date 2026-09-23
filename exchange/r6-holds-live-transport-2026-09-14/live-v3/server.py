"""Root's fictional browser/API witness; never an application entry point.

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
WORKER = 4283
CONTAINER = f'spine-intake-test-pg-{WORKER}'
PORT = 5501 + WORKER
LABEL = 'r6-holds-live-browser-v3'
TENANT = '00000000-0000-4000-8000-0000000000FA'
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


def owned_remove():
    inspected = subprocess.run(['docker', 'inspect', '--format',
        '{{index .Config.Labels "libration.candidate"}}', CONTAINER],
        capture_output=True, text=True)
    if inspected.returncode:
        return
    assert inspected.stdout.strip() == LABEL, 'Different owner; refusing cleanup'
    subprocess.run(['docker', 'rm', '-f', '-v', CONTAINER], check=True, capture_output=True)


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
fixture_module = load('packages.spine.tests.test_console_holds',
    COMPOSITION / 'files/packages/spine/tests/test_console_holds.py')
from packages.spine.api.app import app
from packages.spine.api.session import require_operator
from packages.spine.console.holds import read_holds
from packages.spine.escalation import resolve_stale_task
from fastapi import Depends, FastAPI
from starlette.responses import JSONResponse
import uvicorn

fixture = None
fixture_app = FastAPI(title='Fictional Holds transport witness')
fail_read = False
drop_result = False
remove_on_read = False
next_preparation = None
preparation_gate = None
card = notice = task = other_task = None


@fixture_app.middleware('http')
async def controlled_transport(request, call_next):
    global fail_read, drop_result, remove_on_read, next_preparation, preparation_gate
    if request.method == 'GET' and request.url.path == f'/api/console/cards/{card}/holds' and fail_read:
        fail_read = False
        await asyncio.sleep(1)
        return JSONResponse({'detail': 'Fictional controlled Holds read failure.'}, status_code=500)
    if request.method == 'GET' and request.url.path == f'/api/console/cards/{card}/holds' and remove_on_read:
        remove_on_read = False
        await asyncio.sleep(2)
        # Test-only concurrent actor: actual performer; no browser final is sent.
        result = spine.protect.discharge_audience(fixture.conn, tenant_id=TENANT,
            card_id=card, audience_idx=-1, actor_ref='fictional-independent-operator',
            reason='Fictional concurrent discharge for focused-read removal.', with_record=True)
        (HERE/'concurrent-discharge.json').write_text(json.dumps(result,indent=2,default=str)+'\n')
    lose_this = (drop_result and request.method == 'POST'
        and request.url.path == f'/api/console/cards/{card}/audiences/1/discharge')
    if lose_this:
        drop_result = False
    delayed_mode = next_preparation if request.method == 'POST' and request.url.path.endswith('-review') else None
    delayed_gate = None
    if delayed_mode is not None:
        next_preparation = None
        delayed_gate = asyncio.Event()
        preparation_gate = delayed_gate
    response = await call_next(request)
    recorded_paths = {
        f'/api/console/cards/{card}/audiences/{idx}/discharge' + suffix
        for idx in (-1,1) for suffix in ('','-review')
    } | {f'/api/console/notices/{notice}/resolve' + suffix for suffix in ('','-review')} | {
        f'/api/console/stale/{target}/resolve' + suffix
        for target in (task,other_task) for suffix in ('','-review')
    }
    if request.method == 'POST' and request.url.path in recorded_paths:
        chunks = [part async for part in response.body_iterator]
        raw = b''.join(chunks)
        with (HERE/'actual-action-responses.jsonl').open('a') as wire:
            wire.write(json.dumps({'path':request.url.path,'status':response.status_code,
                'body':json.loads(raw)},default=str)+'\n')
        async def replay():
            for part in chunks:
                yield part
        response.body_iterator = replay()
    if delayed_gate is not None:
        # Preserve genuine preparation separately; delay/replace only its wire.
        raw = b''.join([part async for part in response.body_iterator])
        with (HERE/'delayed-preparations.jsonl').open('a') as capture:
            capture.write(json.dumps({'path': request.url.path, 'actual_status': response.status_code,
                'actual_body': json.loads(raw), 'replacement': delayed_mode})+'\n')
        await delayed_gate.wait()
        if preparation_gate is delayed_gate:
            preparation_gate = None
        with (HERE/'released-preparations.jsonl').open('a') as capture:
            capture.write(json.dumps({'path': request.url.path, 'replacement': delayed_mode})+'\n')
        if delayed_mode == '409':
            return JSONResponse({'detail': 'Fictional delayed preparation refusal.'}, status_code=409)
        return JSONResponse({}, status_code=200)
    if lose_this and response.status_code == 200:
        # The genuine server act has returned; consume its body before replacing
        # the transport answer. This is an explicit post-commit failure fixture.
        raw = b''.join([part async for part in response.body_iterator])
        (HERE / 'lost-response.json').write_text(json.dumps({
            'actual_status': response.status_code, 'actual_response': json.loads(raw),
            'database_after_response': snapshot()}, indent=2, default=str) + '\n')
        return JSONResponse({'detail': 'Fictional response lost after the server action.'}, status_code=502)
    return response


def snapshot():
    with fixture.conn.cursor() as cur:
        cur.execute('SELECT base,overlay,stale_pending FROM spine.cards WHERE tenant_id=%s AND card_id=%s', (TENANT,card))
        card_state = cur.fetchone()
        cur.execute('SELECT audience_idx,status,discharged_by,discharge_reason FROM spine.audiences '
            'WHERE tenant_id=%s AND card_id=%s ORDER BY audience_idx',(TENANT,card))
        audiences = cur.fetchall()
        cur.execute('SELECT notice_id,state FROM spine.notices WHERE tenant_id=%s AND card_id=%s ORDER BY notice_id',(TENANT,card))
        notices = cur.fetchall()
        cur.execute('SELECT delivery_id,state,detail FROM spine.delivery_projections WHERE tenant_id=%s AND notice_id=%s ORDER BY delivery_id',(TENANT,notice))
        deliveries = cur.fetchall()
        cur.execute('SELECT task_id,kind,resolved_by,resolution_note,resolved_at FROM spine.escalation_tasks '
            'WHERE tenant_id=%s AND card_id=%s ORDER BY task_id',(TENANT,card))
        tasks = cur.fetchall()
        cur.execute('SELECT staging_id,literal,payload,created_at FROM spine.event_staging '
            'WHERE tenant_id=%s AND card_id=%s ORDER BY created_at,staging_id',(TENANT,card))
        stages = cur.fetchall()
    return dict(tenant_id=TENANT,card_id=card,notice_id=notice,task_id=task,
        other_task_id=other_task,card_state=card_state,audiences=audiences,
        notices=notices,deliveries=deliveries,tasks=tasks,stages=stages,
        holds=read_holds(fixture.conn,tenant_id=TENANT,card_id=card).model_dump(mode='json'))


try:
    fixture_module.Holds.setUpClass()
    fixture = fixture_module.Holds()
    os.environ['SPINE_TENANT_ID'] = TENANT
    fixture.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(TENANT,))
    fixture._sign_in()
    card = fixture._card()
    for idx in (-1,0,1): fixture._audience(card,idx)
    notice = fixture._live_notice(card,idx=0)
    for recipient,state in [('fictional-queued','queued'),('fictional-started','sending')]:
        fixture.conn.execute('INSERT INTO spine.delivery_projections '
            '(tenant_id,notice_id,recipient_ref,channel,state,endpoint) '
            "VALUES(%s,%s,%s,'sms',%s,'555-0101')",(TENANT,notice,recipient,state))
    task = fixture._task(card)
    other_task = fixture._task(card,kind='approval_waiting')

    @fixture_app.get('/fixture/evidence')
    def evidence(operator=Depends(require_operator)):
        return snapshot()

    @fixture_app.post('/fixture/fail-read')
    def fail_next_read(operator=Depends(require_operator)):
        global fail_read
        fail_read = True
        return {'armed':True,'delay_ms':1000}

    @fixture_app.post('/fixture/drop-next-result')
    def drop_next_result(operator=Depends(require_operator)):
        global drop_result
        drop_result = True
        return {'armed':True,'target_audience_idx':1}

    @fixture_app.post('/fixture/remove-negative-on-read')
    def remove_negative_on_read(operator=Depends(require_operator)):
        global remove_on_read
        remove_on_read = True
        return {'armed': True, 'delay_ms': 2000, 'audience_idx': -1}

    @fixture_app.post('/fixture/defer-preparation/{mode}')
    def defer_preparation(mode: str, operator=Depends(require_operator)):
        global next_preparation
        if mode not in ('409', 'malformed200') or next_preparation is not None or preparation_gate is not None:
            return JSONResponse({'detail': 'Fixture preparation control occupied or invalid.'}, status_code=409)
        next_preparation = mode
        return {'armed': mode}

    @fixture_app.post('/fixture/release-preparation')
    async def release_preparation(operator=Depends(require_operator)):
        if preparation_gate is None:
            return JSONResponse({'detail': 'No fixture preparation is pending.'}, status_code=409)
        preparation_gate.set()
        return {'released': True}

    @fixture_app.post('/fixture/resolve-other-task')
    def resolve_other(operator=Depends(require_operator)):
        resolve_stale_task(fixture.conn,tenant_id=TENANT,task_id=other_task,
            actor_ref=operator.handle,reason='Fictional separately recorded review of the other clock.')
        return snapshot()

    @fixture_app.post('/fixture/change-queued-membership')
    def change_membership(operator=Depends(require_operator)):
        with fixture.conn.transaction():
            changed = fixture.conn.execute("UPDATE spine.delivery_projections SET state='sending' "
                "WHERE tenant_id=%s AND notice_id=%s AND state='queued' RETURNING delivery_id",
                (TENANT,notice)).fetchall()
            if changed:
                fixture.conn.execute('INSERT INTO spine.delivery_projections '
                    '(tenant_id,notice_id,recipient_ref,channel,state,endpoint) '
                    "VALUES(%s,%s,%s,'sms','queued','555-0101')",
                    (TENANT,notice,'fictional-replacement-'+str(uuid.uuid4())))
        return snapshot()

    initial = snapshot()
    (HERE / 'initial-database.json').write_text(json.dumps(initial,indent=2,default=str)+'\n')
    print(json.dumps({'ready':True,'worker':WORKER,'backend_patch':PATCH,
        'tenant_id':TENANT,'card_id':card,'notice_id':notice,'task_id':task,
        'other_task_id':other_task}),flush=True)
    fixture_app.mount('/',app)
    if sys.argv[1:] in (['--preflight'], ['--controls']):
        # Validate this fixture's real admission/preparation without consuming
        # its acts. This run ends; the eventual browser starts a fresh database.
        from fastapi.testclient import TestClient
        with TestClient(fixture_app, cookies=dict(fixture.client.cookies)) as probe:
            actor = probe.get('/api/console/session/whoami')
            assert actor.status_code == 200, actor.text
            preparations = {}
            for act, path in [
                ('audience_discharge',f'/api/console/cards/{card}/audiences/-1/discharge-review'),
                ('notice_resolve',f'/api/console/notices/{notice}/resolve-review'),
                ('stale_resolve',f'/api/console/stale/{task}/resolve-review')]:
                response = probe.post(path,json={'reason':'  Fictional exact reason for browser preparation.  '})
                assert response.status_code == 200, (act,response.status_code,response.text)
                reviewed = response.json()
                assert reviewed['act'] == act and reviewed['actor'] == actor.json()
                preparations[act] = reviewed
            assert snapshot() == initial, 'Preparation changed fixture state'
            (HERE/'preflight-preparations.json').write_text(json.dumps(
                {'actor':actor.json(),'reviews':preparations},indent=2)+'\n')
            if sys.argv[1:] == ['--controls']:
                observations = []
                def final(path, review):
                    return probe.post(path,json={'reason':review['proposal']['reason'],
                        'review_commitment':review['commitment']})
                def fresh(path):
                    response=probe.post(path+'-review',json={'reason':'  Fictional exact control verification.  '})
                    assert response.status_code==200,response.text
                    return response.json()
                holds_path=f'/api/console/cards/{card}/holds'
                before=snapshot()
                assert probe.post('/fixture/fail-read').status_code==200
                failed=probe.get(holds_path)
                assert failed.status_code==500 and snapshot()==before
                recovered=probe.get(holds_path)
                assert recovered.status_code==200 and recovered.json()==initial['holds']
                observations.append({'control':'read failure then recovery','statuses':[500,200],'state_unchanged':True})

                path=f'/api/console/notices/{notice}/resolve'
                assert probe.post('/fixture/change-queued-membership').status_code==200
                old=final(path,preparations['notice_resolve'])
                assert old.status_code==409,old.text
                reviewed=fresh(path)
                assert reviewed['target']['queued_rows_to_withdraw']==1
                assert reviewed['commitment']!=preparations['notice_resolve']['commitment']
                ended=final(path,reviewed)
                assert ended.status_code==200,ended.text
                ended_body=ended.json()
                assert ended_body['held_rows_withdrawn']==1
                assert ended_body['audience']['status']=='served'
                states=[row[1] for row in snapshot()['deliveries']]
                assert states.count('sending')==2 and states.count('endpoint_suppressed')==1,states
                observations.append({'control':'changed queued identities at equal count','stale_status':409,
                    'fresh_status':200,'receipt':ended_body,'started_deliveries_unchanged':2})

                path=f'/api/console/stale/{task}/resolve'
                assert probe.post('/fixture/resolve-other-task').status_code==200
                old=final(path,preparations['stale_resolve'])
                assert old.status_code==409,old.text
                resolved=final(path,fresh(path))
                assert resolved.status_code==200,resolved.text
                assert resolved.json()['stale_pending'] is False
                state=snapshot()
                assert state['card_state'][2] is False and all(row[4] is not None for row in state['tasks'])
                observations.append({'control':'other task resolved after review','stale_status':409,
                    'fresh_status':200,'receipt':resolved.json()})

                path=f'/api/console/cards/{card}/audiences/-1/discharge'
                discharged=final(path,preparations['audience_discharge'])
                assert discharged.status_code==200,discharged.text
                observations.append({'control':'ordinary negative-index discharge','status':200,'receipt':discharged.json()})

                path=f'/api/console/cards/{card}/audiences/1/discharge'
                reviewed=fresh(path)
                assert probe.post('/fixture/drop-next-result').status_code==200
                lost=final(path,reviewed)
                assert lost.status_code==502,lost.text
                actual=json.loads((HERE/'lost-response.json').read_text())
                assert actual['actual_status']==200
                recorded=actual['actual_response']
                assert recorded['audience_idx']==1 and recorded['status']=='discharged'
                current=snapshot()
                matching=[row for row in current['stages'] if str(row[0])==recorded['record']['staging_id']]
                assert len(matching)==1 and matching[0][2]['reason']==recorded['recorded_reason']
                assert sum(row[0]==1 and row[1]=='discharged' for row in current['audiences'])==1
                # No retry is submitted: a lost successful response is unknown to
                # a client even though this private instrument can inspect state.
                observations.append({'control':'committed act with replaced transport response',
                    'client_status':502,'actual_status':200,'exact_persisted_stage':str(matching[0][0]),
                    'client_retry_count':0})
                final_holds=probe.get(holds_path)
                assert final_holds.status_code==200
                assert final_holds.json()['unserved']==[] and final_holds.json()['in_flight']==[] and final_holds.json()['open_tasks']==[]
                assert current['card_state'][0]=='triaged'
                (HERE/'control-observations.json').write_text(json.dumps(observations,indent=2,default=str)+'\n')
                print('Five fixture control paths passed through actual API/PG; no retry or terminalization inferred.',flush=True)
        print('Three actual preparations passed; exact actor and unchanged initial fixture state verified.',flush=True)
    else:
        if sys.argv[1:]: raise ValueError('Only --preflight or --controls is accepted')
        uvicorn.run(fixture_app,host='127.0.0.1',port=4181,log_level='info')
finally:
    try:
        if fixture is not None:
            try:
                if card is not None:
                    (HERE / 'final-database.json').write_text(json.dumps(snapshot(),indent=2,default=str)+'\n')
            finally:
                fixture_module.Holds.tearDownClass()
    finally:
        owned_remove()
        remaining = subprocess.run(['docker','ps','-a','--format','{{.Names}}'],
            check=True,capture_output=True,text=True).stdout.splitlines()
        assert CONTAINER not in remaining
        print('Owned fixture database absent after cleanup.',flush=True)
