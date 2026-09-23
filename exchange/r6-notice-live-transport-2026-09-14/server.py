"""Actual fictional notice routes over an owned temporary PostgreSQL worker."""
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
SERVER = ROOT / 'exchange/r6-notice-review-binding-2026-09-14'
PATCH = '5275a42863a2b676c16e1c26a9c5126cf2e631067d0bae23f4a095dabbb27827'
WORKER = 4283
CONTAINER = f'spine-intake-test-pg-{WORKER}'
PORT = 5501 + WORKER
LABEL = 'r6-notice-live-transport'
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
for name, digest in manifest['runtime_dependency_files'].items():
    assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
for name, digest in manifest['frozen_approval_submitted_files'].items():
    assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name


def owned_remove():
    inspected = subprocess.run(['docker', 'inspect', '--format',
        '{{index .Config.Labels "libration.candidate"}}', CONTAINER],
        capture_output=True, text=True)
    if inspected.returncode:
        return
    assert inspected.stdout.strip() == LABEL, 'Ownership differs; refusing cleanup'
    subprocess.run(['docker', 'rm', '-f', '-v', CONTAINER], check=True, capture_output=True)


names = subprocess.run(['docker', 'ps', '-a', '--format', '{{.Names}}'],
    check=True, capture_output=True, text=True).stdout.splitlines()
assert CONTAINER not in names, 'Assigned worker occupied; no replacement'
for port in (PORT, 4181):
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', port))

import packages.spine.notify as notify
for name in ('freeze', 'compose', 'restore_reach_review', 'restore_reach', 'notice_action_review'):
    setattr(notify, name, load('packages.spine.notify.' + name,
        SERVER / 'files/packages/spine/notify' / (name + '.py')))
import packages.spine.console as console
console.dispatch_review = load('packages.spine.console.dispatch_review',
    SERVER / 'files/packages/spine/console/dispatch_review.py')
import packages.spine.api as api
api.console_api = load('packages.spine.api.console_api',
    SERVER / 'files/packages/spine/api/console_api.py')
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
fixture_module = load('packages.spine.tests.test_approval_review',
    SERVER / 'files/packages/spine/tests/test_approval_review.py')
from packages.spine.tests.test_console_instruction import T1
from packages.spine.api.app import app
from packages.spine.api.session import require_operator
from packages.spine.notify.approval_review import safe_view
from fastapi import Depends, FastAPI
import uvicorn

fixture = None
subjects = {}
fixture_app = FastAPI(title='Fictional notice transport witness')


def snapshot():
    cards = [entry['card_id'] for entry in subjects.values()]
    with fixture.conn.cursor() as cur:
        cur.execute('SELECT notice_id,card_id,state,approval_id,instruction FROM spine.notices '
            'WHERE tenant_id=%s AND card_id=ANY(%s::uuid[]) ORDER BY notice_id', (T1, cards))
        notices = cur.fetchall()
        cur.execute('SELECT approval_id,card_id,approver_ref,reason,artifact FROM spine.approvals '
            'WHERE tenant_id=%s AND card_id=ANY(%s::uuid[]) ORDER BY approval_id', (T1, cards))
        approvals = [dict(approval_id=str(a), card_id=str(c), approver_ref=who,
            reason=why, safe_artifact=safe_view(artifact)) for a,c,who,why,artifact in cur.fetchall()]
        cur.execute('SELECT card_id,literal,payload FROM spine.event_staging '
            'WHERE tenant_id=%s AND card_id=ANY(%s::uuid[]) ORDER BY created_at,staging_seq', (T1, cards))
        events = cur.fetchall()
    return dict(subjects=subjects, notices=notices, approvals=approvals, events=events)


try:
    fixture_module.ApprovalReview.setUpClass()
    fixture = fixture_module.ApprovalReview()
    fixture.setUp()
    for name in ('approval', 'unavailable_refusal', 'changed_approval', 'expired_refusal'):
        card, notice = fixture._drafted()
        subjects[name] = dict(card_id=card, notice_id=notice)
    fixture.conn.execute('UPDATE spine.notices SET harm_correction=true,template_release=NULL,'
        'template_id=NULL,template_slots=NULL WHERE notice_id=%s',
        (subjects['unavailable_refusal']['notice_id'],))

    @fixture_app.get('/fixture/subjects')
    def known_fictional_subjects():
        return subjects

    @fixture_app.get('/fixture/evidence')
    def evidence(operator=Depends(require_operator)):
        return snapshot()

    @fixture_app.post('/fixture/change-notice')
    def change_notice(operator=Depends(require_operator)):
        fixture.conn.execute("UPDATE spine.notices SET owner_ref='grounds-night' WHERE tenant_id=%s AND notice_id=%s",
            (T1, subjects['changed_approval']['notice_id']))
        return {'fixture':'changed_approval', 'field':'owner_ref'}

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
                fixture_module.ApprovalReview.tearDownClass()
    finally:
        owned_remove()
        remaining = subprocess.run(['docker', 'ps', '-a', '--format', '{{.Names}}'],
            check=True, capture_output=True, text=True).stdout.splitlines()
        assert CONTAINER not in remaining
        print('Owned fixture database absent after cleanup.', flush=True)
