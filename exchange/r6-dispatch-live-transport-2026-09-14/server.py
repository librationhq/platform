"""Fictional Dispatch browser/API witness on a bounded owned PostgreSQL worker."""
from datetime import datetime, timedelta, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SERVER = ROOT / 'exchange/r6-dispatch-server-2026-09-14'
PATCH = '72a82c9637c112f73472ef0afbbcf3250bd1cc239947db87386bc9a1effb0dfc'
WORKER = 4276
CONTAINER = f'spine-intake-test-pg-{WORKER}'
PORT = 5501 + WORKER
LABEL = 'r6-dispatch-live-transport'
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
for name in list(os.environ):
    if name.startswith('SPINE_'):
        del os.environ[name]
os.environ['SPINE_TEST_WORKER'] = str(WORKER)
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

manifest = json.loads((SERVER / 'source-manifest.json').read_text())
assert hashlib.sha256((SERVER / 'candidate.patch').read_bytes()).hexdigest() == PATCH
for name, binding in manifest['files'].items():
    actual = ROOT / name
    assert (hashlib.sha256(actual.read_bytes()).hexdigest() if actual.exists() else None) == binding['source_sha256'], name
    assert hashlib.sha256((SERVER / 'files' / name).read_bytes()).hexdigest() == binding['candidate_sha256'], name

names = subprocess.run(['docker', 'ps', '-a', '--format', '{{.Names}}'],
    check=True, capture_output=True, text=True).stdout.splitlines()
assert CONTAINER not in names, 'Assigned worker occupied; no replacement permitted'
for port in (PORT, 4181):
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', port))

import packages.spine.notify as notify
notify.restore_reach_review = load('packages.spine.notify.restore_reach_review',
    SERVER / 'files/packages/spine/notify/restore_reach_review.py')
notify.restore_reach = load('packages.spine.notify.restore_reach',
    SERVER / 'files/packages/spine/notify/restore_reach.py')
import packages.spine.console as console
console.dispatch_review = load('packages.spine.console.dispatch_review',
    SERVER / 'files/packages/spine/console/dispatch_review.py')
import packages.spine.api as api
api.console_api = load('packages.spine.api.console_api',
    SERVER / 'files/packages/spine/api/console_api.py')
from packages.spine.tests import db_util
original_run = db_util._run

def bounded_run(*command, **kwargs):
    if command[:3] == ('docker', 'run', '-d'):
        command = list(command)
        command[3:3] = ['--pull=never', '--memory=1g', '--cpus=2', '--pids-limit=256',
            '--label', f'libration.candidate={LABEL}']
        command[command.index('-p') + 1] = f'127.0.0.1:{PORT}:5432'
    return original_run(*command, **kwargs)

db_util._run = bounded_run
fixture_module = load('packages.spine.tests.test_console_dispatch',
    SERVER / 'files/packages/spine/tests/test_console_dispatch.py')
from packages.spine.api.app import app
from packages.spine.api.session import require_operator
from packages.spine.assign.store import assign_card
from fastapi import Depends, FastAPI
import uvicorn

fixture = None
subjects = {}
fixture_app = FastAPI(title='Fictional Dispatch transport witness')

def snapshot():
    with fixture.conn.cursor() as cur:
        cur.execute('SELECT page_id, acked_at, acked_by FROM spine.pages WHERE tenant_id=%s ORDER BY page_id',
            (fixture_module.TENANT,))
        pages = cur.fetchall()
        cur.execute('SELECT assignment_id, card_id, state, assignee_ref, assigned_by, acknowledged_by, '
            'assigned_at, ack_deadline FROM spine.assignment_states WHERE tenant_id=%s ORDER BY assigned_at, assignment_id',
            (fixture_module.TENANT,))
        assignments = cur.fetchall()
        cur.execute('SELECT literal, payload FROM spine.event_staging WHERE tenant_id=%s ORDER BY created_at, staging_seq',
            (fixture_module.TENANT,))
        events = cur.fetchall()
    return {'subjects':subjects, 'pages':pages, 'assignments':assignments, 'events':events}

try:
    fixture_module.Dispatch.setUpClass()
    fixture = fixture_module.Dispatch()
    subjects['page'] = fixture._page(card_id=fixture._card())
    subjects['changed_page'] = fixture._page(card_id=fixture._card())
    subjects['assign_card'] = fixture._card()
    for key, assignee in [('own', fixture_module.HANDLE), ('behalf', 'facilities-day'), ('reassign', 'grounds-night')]:
        card = fixture._card()
        now = datetime.now(timezone.utc)
        with fixture.conn.transaction():
            assignment = assign_card(fixture.conn, tenant_id=fixture_module.TENANT,
                card_id=card, assignee_ref=assignee, assigned_by=fixture_module.HANDLE,
                ack_deadline=now + timedelta(minutes=30), now=now)
        subjects[key] = {'card_id':card, 'assignment_id':assignment}

    @fixture_app.get('/fixture/evidence')
    def evidence(operator=Depends(require_operator)):
        return snapshot()

    @fixture_app.post('/fixture/change-page')
    def change_page(operator=Depends(require_operator)):
        with fixture.conn.cursor() as cur:
            cur.execute("UPDATE spine.pages SET contact_ref='example-changed-oncall' WHERE tenant_id=%s AND page_id=%s",
                (fixture_module.TENANT, subjects['changed_page']))
        return {'fixture':'changed_page', 'field':'contact_ref'}

    (HERE / 'initial-database.json').write_text(json.dumps(snapshot(), indent=2, default=str) + '\n')
    print(json.dumps({'ready':True, 'worker':WORKER, 'backend_patch':PATCH, 'subjects':subjects}), flush=True)
    fixture_app.mount('/', app)
    uvicorn.run(fixture_app, host='127.0.0.1', port=4181, log_level='info')
finally:
    try:
        if fixture is not None:
            try:
                (HERE / 'final-database.json').write_text(json.dumps(snapshot(), indent=2, default=str) + '\n')
            finally:
                fixture_module.Dispatch.tearDownClass()
    finally:
        inspection = subprocess.run(['docker', 'inspect', '--format',
            '{{index .Config.Labels "libration.candidate"}}', CONTAINER], capture_output=True, text=True)
        if inspection.returncode == 0:
            assert inspection.stdout.strip() == LABEL, 'Ownership changed; refusing cleanup'
            subprocess.run(['docker', 'rm', '-f', '-v', CONTAINER], check=True)
        remaining = subprocess.run(['docker', 'ps', '-a', '--format', '{{.Names}}'],
            check=True, capture_output=True, text=True).stdout.splitlines()
        assert CONTAINER not in remaining, 'Owned test database cleanup failed'
        print('Owned fixture database absent after cleanup.', flush=True)
