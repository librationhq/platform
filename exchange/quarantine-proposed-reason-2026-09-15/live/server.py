"""Owned fictional API/browser witness; fixture controls are not product routes."""
import asyncio
import hashlib
import importlib.abc
import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import uuid

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SERVER = ROOT / 'exchange/quarantine-review-binding-2026-09-15/server-v2'
CLIENT = HERE.parent
WORKER, PORT = 4309, 9810
NAME = 'spine-intake-test-pg-4309'
LABEL = 'quarantine-proposed-reason-browser-2026-09-15'
IMAGE = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
for name in list(os.environ):
    if name.startswith('SPINE_'):
        del os.environ[name]
os.environ['SPINE_TEST_WORKER'] = str(WORKER)
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(SERVER / 'source-manifest.json') == '8323a84b0a47c4fde47ffaa6052e601105b2b6570e2da8bbb3f1fe7634b01e7c'
assert sha(CLIENT / 'source-manifest.json') == '0eeef8b12599fd8f383dfe048c4afec841079122bffd1126f687809369e40ed6'
server_manifest = json.loads((SERVER / 'source-manifest.json').read_text())
client_manifest = json.loads((CLIENT / 'source-manifest.json').read_text())
sources, inputs = {}, {}
for name, item in server_manifest['files'].items():
    path = ROOT / item['candidate_path']
    assert sha(path) == item['candidate_sha256'], name
    original = ROOT / name
    assert (sha(original) if original.exists() else None) == item['source_sha256'], name
    sources[name] = path
    inputs[str(path)] = sha(path)
for name, item in server_manifest['named_inputs'].items():
    path = Path(name) if Path(name).is_absolute() else ROOT / name
    assert sha(path) == item['sha256'], name
    inputs[str(path)] = sha(path)
for name, digest in server_manifest['supporting_sources'].items():
    assert sha(ROOT / name) == digest, name
    inputs[str(ROOT / name)] = digest
for name, item in client_manifest['submitted_files'].items():
    path = CLIENT / 'candidate' / name
    assert sha(path) == item['candidate_sha256'], name
    original = ROOT / name
    assert (sha(original) if original.exists() else None) == item['actual_original_sha256'], name
    inputs[str(path)] = sha(path)
# The corrected reader is independent of the 36-source server preparation.
name = 'packages/spine/console/notice_read.py'
sources[name] = CLIENT / 'candidate' / name
assert sha(sources[name]) == '4251644fa8bb41a496373c90638e6ed145db4ee6d0f102959912f9ad26850cf2'


class Overlay(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        selected = sources.get(fullname.replace('.', '/') + '.py')
        return importlib.util.spec_from_file_location(fullname, selected) if selected else None


sys.meta_path.insert(0, Overlay())
from packages.spine.tests import db_util
assert db_util.CONTAINER == NAME and db_util.PORT == PORT
db_util.IMAGE = IMAGE
migrations = {p.name: p for p in db_util.MIGRATIONS}
for name, path in sources.items():
    if name.endswith('.sql'):
        migrations[path.name] = path
db_util.MIGRATIONS = [migrations[n] for n in sorted(migrations)]
for path in db_util.MIGRATIONS:
    inputs[str(path)] = sha(path)


def docker(*args):
    return subprocess.run(['docker', *args], check=True, capture_output=True, text=True)


def names():
    return docker('ps', '-a', '--format', '{{.Names}}').stdout.splitlines()


assert NAME not in names(), 'Owned worker occupied; refusing replacement'
assert docker('image', 'inspect', IMAGE, '--format', '{{.Id}}').stdout.strip() == IMAGE
for port in (PORT, 4181):
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', port))
owned = False


def remove():
    global owned
    if not owned:
        return
    assert docker('inspect', '--format', '{{index .Config.Labels "libration.candidate"}}', NAME).stdout.strip() == LABEL
    docker('rm', '-f', '-v', NAME)
    owned = False


raw_run = db_util._run


def bounded(*cmd, **kwargs):
    global owned
    if cmd[:4] == ('docker', 'rm', '-f', '-v'):
        assert cmd[4:] == (NAME,)
        remove()
        return subprocess.CompletedProcess(cmd, 0, b'', b'')
    if cmd[:3] == ('docker', 'run', '-d'):
        assert NAME not in names()
        cmd = list(cmd)
        cmd[3:3] = ['--pull=never', '--memory=1g', '--cpus=2', '--pids-limit=256',
                    '--label', 'libration.candidate=' + LABEL]
        cmd[cmd.index('-p') + 1] = f'127.0.0.1:{PORT}:5432'
        result = raw_run(*cmd, **kwargs)
        if result.returncode == 0:
            owned = True
        return result
    return raw_run(*cmd, **kwargs)


db_util._run = bounded
from fastapi import FastAPI, Request
from starlette.responses import JSONResponse
import psycopg
import uvicorn
from packages.spine.intake import damper

fixture = FastAPI(title='Fictional reviewed re-admission witness')
conn = None
targets = {}
armed = pending = None
read_armed = False
read_pending = None
serial = 0
aux_bad = False


def record(name, value):
    with (HERE / name).open('a') as f:
        f.write(json.dumps(value, default=str) + '\n')


def snapshot():
    tables = ('cards', 'reports', 'staging_quarantine', 'intake_overflow', 'event_staging', 'events', 'outbox')
    counts = {t: conn.execute(f'SELECT count(*) FROM spine.{t} WHERE tenant_id=%s',
                             (db_util.TENANT,)).fetchone()[0] for t in tables}
    rows = conn.execute('SELECT quarantine_id,reconciled_at,reconciled_by,reconciled_reason '
                        'FROM spine.staging_quarantine WHERE tenant_id=%s ORDER BY quarantine_id',
                        (db_util.TENANT,)).fetchall()
    staged = conn.execute('SELECT staging_id,card_id,literal,payload FROM spine.event_staging '
                          "WHERE tenant_id=%s AND literal='quarantine.readmitted' ORDER BY staging_id",
                          (db_util.TENANT,)).fetchall()
    return {'counts': counts, 'quarantines': rows, 'readmission_staging': staged}


@fixture.middleware('http')
async def observe(request, call_next):
    global armed, pending, serial, read_armed, read_pending
    path = request.url.path
    final = request.method == 'POST' and path.startswith('/api/console/quarantine/') and path.endswith('/readmit')
    observed = path.startswith('/api/console/quarantine') or path in ('/api/console/dispatch', '/api/console/escalations')
    hold = None
    if final and armed and path == f"/api/console/quarantine/{armed['target']}/readmit":
        serial += 1
        hold = {**armed, 'serial': serial, 'event': asyncio.Event(), 'ready': False}
        pending, armed = hold, None
    read_hold = None
    if request.method == 'GET' and path == '/api/console/quarantine' and read_armed:
        read_armed = False
        read_hold = {'event': asyncio.Event(), 'ready': False}
        read_pending = read_hold
    response = await call_next(request)
    record('requests.jsonl', {'method': request.method, 'path': path, 'status': response.status_code})
    if not observed:
        return response
    raw = b''.join([part async for part in response.body_iterator])
    body = json.loads(raw)
    entry = {'method': request.method, 'path': path, 'status': response.status_code,
             'body': body, 'held_serial': hold['serial'] if hold else None}
    record('actual-responses.jsonl', entry)
    if final:
        record('database-after-final.jsonl', {'path': path, 'status': response.status_code, **snapshot()})
    if hold:
        hold['ready'] = True
        try:
            await asyncio.wait_for(hold['event'].wait(), timeout=180)
        except TimeoutError:
            record('hold-errors.jsonl', {'serial': hold['serial'], 'error': 'fixture hold expired'})
            return JSONResponse({'detail': 'Fictional fixture hold expired.'}, status_code=504)
        finally:
            if pending is hold:
                pending = None
        if hold['mode'] == 'malformed' and response.status_code == 200:
            body = {'format': 'unverifiable-fictional-result', 'private': 'PRIVATE-FICTIONAL-MARKER'}
    if read_hold:
        read_hold['ready'] = True
        try:
            await asyncio.wait_for(read_hold['event'].wait(), timeout=180)
        except TimeoutError:
            record('hold-errors.jsonl', {'error': 'fixture read hold expired'})
            return JSONResponse({'detail': 'Fictional read hold expired.'}, status_code=504)
        finally:
            if read_pending is read_hold:
                read_pending = None
    if aux_bad and response.status_code == 200:
        if path == '/api/console/dispatch':
            body = {'pages': [None], 'assignments': []}
        elif path == '/api/console/escalations':
            body = {'escalations': [None]}
    record('delivered-responses.jsonl', {**entry, 'body': body})
    return JSONResponse(body, status_code=response.status_code)


@fixture.post('/fixture/arm/{label}/{mode}')
async def arm(label: str, mode: str):
    global armed
    if label not in targets or mode not in ('actual', 'malformed') or armed or pending:
        return JSONResponse({'detail': 'Invalid or occupied fixture arm'}, status_code=409)
    armed = {'target': targets[label], 'mode': mode}
    record('controls.jsonl', {'arm': label, 'mode': mode})
    return armed


@fixture.post('/fixture/release')
async def release():
    if not pending or not pending['ready']:
        return JSONResponse({'detail': 'No ready response'}, status_code=409)
    record('controls.jsonl', {'release': pending['serial']})
    pending['event'].set()
    return {'released': pending['serial']}


@fixture.post('/fixture/arm-read')
async def arm_read():
    global read_armed
    if read_armed or read_pending:
        return JSONResponse({'detail': 'Read already armed'}, status_code=409)
    read_armed = True
    record('controls.jsonl', {'arm_read': True})
    return {'armed_read': True}


@fixture.post('/fixture/release-read')
async def release_read():
    if not read_pending or not read_pending['ready']:
        return JSONResponse({'detail': 'No ready read'}, status_code=409)
    record('controls.jsonl', {'release_read': True})
    read_pending['event'].set()
    return {'released_read': True}


@fixture.post('/fixture/aux/{mode}')
async def aux(mode: str):
    global aux_bad
    if mode not in ('actual', 'malformed'):
        return JSONResponse({'detail': 'Invalid fixture mode'}, status_code=400)
    aux_bad = mode == 'malformed'
    record('controls.jsonl', {'aux': mode})
    return {'aux': mode}


@fixture.post('/fixture/change-private/{label}')
async def change_private(label: str):
    if label not in targets:
        return JSONResponse({'detail': 'Unknown fixture target'}, status_code=404)
    conn.execute("UPDATE spine.staging_quarantine SET staging_row=jsonb_set(staging_row,"
                 "'{payload,content_text}',%s::jsonb) WHERE tenant_id=%s AND quarantine_id=%s",
                 (json.dumps('A changed fictional uneven step, still privately held.'), db_util.TENANT, targets[label]))
    record('controls.jsonl', {'change_private': label})
    return {'changed': label}


@fixture.post('/fixture/capacity')
async def capacity():
    before = snapshot()
    outcomes = []
    for i in range(damper.ADMISSION['unverified_per_window']):
        outcomes.append(damper.submit_report(conn, tenant_id=db_util.TENANT,
            source_channel='member_sms', reporter_ref=None, verification_tier='unverified',
            content_text=f'Fictional capacity control {uuid.uuid4()} at step {i}.',
            provenance={'source': 'member_sms', 'chain': 'direct'}))
    record('controls.jsonl', {'capacity': len(outcomes), 'before': before, 'after': snapshot()})
    return {'submitted_fixture_reports': len(outcomes)}


@fixture.get('/fixture/state')
async def state():
    return JSONResponse(json.loads(json.dumps({'targets': targets, 'armed': armed,
        'pending': {k: v for k, v in pending.items() if k != 'event'} if pending else None,
        'aux_bad': aux_bad, 'read_armed': read_armed, 'read_pending': bool(read_pending), **snapshot()}, default=str)))


try:
    db_util.start_db()
    os.environ['SPINE_DATABASE_URL'] = db_util.DSN
    os.environ['SPINE_TENANT_ID'] = db_util.TENANT
    os.environ['SPINE_SESSION_SECRET'] = 'fictional-quarantine-browser-session'
    conn = psycopg.connect(db_util.DSN, autocommit=True)
    conn.execute("SELECT set_config('app.tenant_id',%s,false)", (db_util.TENANT,))
    conn.execute("SET statement_timeout='15s'")
    for label in ('admitted', 'unknown', 'stale', 'queued', 'hidden'):
        payload = {'source_channel': 'member_sms', 'reporter_ref': 'reporter@example.edu',
                   'verification_tier': 'unverified', 'content_text': f'A fictional uneven step for {label}.',
                   'provenance': {'source': 'member_sms', 'chain': 'direct'}, 'occurred_at': None}
        if label == 'hidden':
            payload['verification_tier'] = 5550199
        stored = {'source': damper.INTAKE_SOURCE, 'payload': payload, 'overflow_id': str(uuid.uuid4())}
        targets[label] = str(conn.execute('INSERT INTO spine.staging_quarantine(tenant_id,staging_row,reason) '
            'VALUES(%s,%s,%s) RETURNING quarantine_id',
            (db_util.TENANT, json.dumps(stored), f'Fictional {label} review target.')).fetchone()[0])
    (HERE / 'initial-state.json').write_text(json.dumps({'targets': targets, **snapshot()}, indent=2, default=str) + '\n')
    from packages.spine.api.app import app
    fixture.mount('/', app)
    print(json.dumps({'ready': True, 'worker': WORKER, 'targets': targets}), flush=True)
    uvicorn.run(fixture, host='127.0.0.1', port=4181, log_level='info')
finally:
    if conn is not None:
        (HERE / 'final-state.json').write_text(json.dumps(snapshot(), indent=2, default=str) + '\n')
        conn.close()
    remove()
    assert NAME not in names()
    for module in list(sys.modules.values()):
        filename = getattr(module, '__file__', None)
        if filename:
            path = Path(filename).resolve()
            if path.is_relative_to(ROOT / 'packages/spine') and path.suffix == '.py':
                inputs[str(path)] = sha(path)
    for name, digest in inputs.items():
        assert sha(Path(name)) == digest, name
    (HERE / 'runtime-bindings.json').write_text(json.dumps({'inputs': inputs, 'image': IMAGE,
        'worker': WORKER, 'migration_count': len(db_util.MIGRATIONS), 'cleanup': 'owned database absent'}, indent=2) + '\n')
    print('Owned fixture database absent after cleanup.', flush=True)
