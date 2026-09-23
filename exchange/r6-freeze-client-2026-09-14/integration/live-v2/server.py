"""Root's fictional browser/API witness; never an application entry point.

Serves the frozen composed server candidate. The fixture-only global switch
route is test control, not a new product capability or delegated human act.
Start only for the reviewed consumer's finite browser run; stop removes the
owned local database after preserving actual state/episode evidence.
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
ROOT = HERE.parents[3]
PACKET = ROOT / 'exchange/r6-freeze-review-binding-2026-09-14'
COMPOSITION = PACKET / 'composition-v2'
CORE = PACKET / 'v2'
POSTURE = PACKET / 'posture-cure/v2'
WORKER = 4283
CONTAINER = f'spine-intake-test-pg-{WORKER}'
PORT = 5501 + WORKER
LABEL = 'r6-freeze-client-live-v2'
TENANT = 'ABCDEFAB-0000-4000-8000-000000000001'
PATCH = '311ff185c750d2a26f6f90155d6f3f15b843398242b12547c59beaae44b342fe'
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
assert digest(COMPOSITION / 'source-manifest.json') == '2cd0f4a05434b9a9e8162ec507d540ace99589d44f4a063e2a26fecc82fbc32b'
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
import packages.spine.api as api
api.console_api = load('packages.spine.api.console_api',
    CORE / 'files/packages/spine/api/console_api.py')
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
fixture_module = load('packages.spine.tests.test_console_freeze',
    CORE / 'files/packages/spine/tests/test_console_freeze.py')
from packages.spine.api.app import app
from packages.spine.api.session import require_operator
from packages.spine.notify.freeze import set_freeze
from packages.spine.console.posture import read_send_posture
from fastapi import Depends, FastAPI
from starlette.responses import JSONResponse
from pydantic import BaseModel, ConfigDict
import uvicorn

fixture = None
fixture_app = FastAPI(title='Fictional campus-switch transport witness')
fail_next = False

@fixture_app.middleware('http')
async def controlled_read_failure(request, call_next):
    global fail_next
    if request.method == 'GET' and request.url.path == '/api/console/send-posture' and fail_next:
        fail_next = False
        await asyncio.sleep(1)
        return JSONResponse({'detail': 'Fictional controlled posture transport failure.'}, status_code=500)
    return await call_next(request)


def snapshot():
    with fixture.conn.cursor() as cur:
        cur.execute("SELECT value,version,updated_at,current_episode_id FROM spine.send_policy "
            "WHERE policy_key='global_send_freeze'")
        global_row = cur.fetchone()
        cur.execute('SELECT tenant_id,frozen,version,thrown_by,reason,updated_at,current_episode_id '
            'FROM spine.tenant_send_freeze WHERE tenant_id=%s', (TENANT,))
        campus_row = cur.fetchone()
        cur.execute('SELECT episode_id,scope,tenant_id,action,actor_ref,reason,at,episode_seq '
            'FROM spine.send_freeze_episodes WHERE scope=\'global\' OR tenant_id=%s '
            'ORDER BY episode_seq', (TENANT,))
        episodes = cur.fetchall()
        cur.execute('SELECT quarantine_id,reason,reconciled_at FROM spine.staging_quarantine WHERE tenant_id=%s ORDER BY quarantine_id', (TENANT,))
        quarantined = cur.fetchall()
    return {'tenant_id': TENANT, 'global_row': global_row, 'campus_row': campus_row,
            'episodes': episodes, 'quarantined': quarantined, 'posture': read_send_posture(fixture.conn,
                tenant_id=TENANT).model_dump(mode='json')}


try:
    # Apply the actual pre-cure schema first. The legacy global episode is
    # real setup history; no trigger or pointer guard is disabled afterward.
    fixture_module.FreezeRoute.setUpClass()
    fixture = fixture_module.FreezeRoute()
    fixture.setUp()
    fixture.conn.execute('INSERT INTO spine.tenants '
        '(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,%s,true)',
        (TENANT, 'fictional-canonical-campus', 'Fictional Canonical Campus'))
    fixture.conn.execute('INSERT INTO spine.operators '
        '(tenant_id,handle,display_name,password_hash) '
        'SELECT %s,handle,display_name,password_hash FROM spine.operators '
        "WHERE tenant_id=%s AND handle IN ('dean-rivera','ops-lead')",
        (TENANT, fixture_module.T1))
    fixture.conn.execute('INSERT INTO spine.staging_quarantine (tenant_id,staging_row,reason) VALUES(%s,%s,%s)',
        (TENANT, json.dumps({'staging_id': str(uuid.uuid4()), 'card_id': None,
          'literal': 'report.received', 'payload': {'channel': 'x'}}),
         'unfoldable staging row: FictionalBrowserFixture'))
    os.environ['SPINE_TENANT_ID'] = TENANT
    fixture.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (TENANT,))
    if fixture.conn.execute("SELECT (value->>'frozen')::boolean FROM spine.send_policy "
            "WHERE policy_key='global_send_freeze'").fetchone()[0]:
        set_freeze(fixture.conn, tenant_id=None, frozen=False,
            actor_ref='fictional-fixture-keeper', reason='Fictional initial state for the upgrade witness.')
    set_freeze(fixture.conn, tenant_id=None, frozen=True,
        actor_ref='fictional-legacy-keeper', reason='Fictional stop before the attribution upgrade.')
    migration = POSTURE / 'files/db/migrations/0125_the_switch_names_its_actual_episode.sql'
    applied = bounded_run('docker', 'exec', '-i', CONTAINER, 'psql', '-U', 'postgres',
        '-v', 'ON_ERROR_STOP=1', '-q', stdin=migration.read_bytes())
    if applied.returncode:
        raise RuntimeError(f'Candidate migration failed: {applied.stderr.decode()}')

    class GlobalFixture(BaseModel):
        model_config = ConfigDict(extra='forbid')
        frozen: bool

    @fixture_app.post('/fixture/fail-posture')
    def fail_posture(operator=Depends(require_operator)):
        global fail_next
        fail_next = True
        return {'armed': True, 'delay_ms': 1000}

    @fixture_app.get('/fixture/evidence')
    def evidence(operator=Depends(require_operator)):
        return snapshot()

    @fixture_app.post('/fixture/global-state')
    def global_state(body: GlobalFixture, operator=Depends(require_operator)):
        current = fixture.conn.execute("SELECT (value->>'frozen')::boolean FROM spine.send_policy "
            "WHERE policy_key='global_send_freeze'").fetchone()[0]
        if current != body.frozen:
            set_freeze(fixture.conn, tenant_id=None, frozen=body.frozen,
                actor_ref='fictional-fixture-keeper', reason='Fictional global-state integration fixture.')
        return snapshot()

    (HERE / 'initial-database.json').write_text(json.dumps(snapshot(), indent=2, default=str) + '\n')
    print(json.dumps({'ready': True, 'worker': WORKER, 'backend_patch': PATCH,
        'tenant_id': TENANT, 'legacy_global_attribution': 'unavailable'}), flush=True)
    fixture_app.mount('/', app)
    uvicorn.run(fixture_app, host='127.0.0.1', port=4181, log_level='info')
finally:
    try:
        if fixture is not None:
            try:
                (HERE / 'final-database.json').write_text(json.dumps(snapshot(), indent=2, default=str) + '\n')
            finally:
                fixture_module.FreezeRoute.tearDownClass()
    finally:
        owned_remove()
        remaining = subprocess.run(['docker', 'ps', '-a', '--format', '{{.Names}}'],
            check=True, capture_output=True, text=True).stdout.splitlines()
        assert CONTAINER not in remaining
        print('Owned fixture database absent after cleanup.', flush=True)
