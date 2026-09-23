"""Finite fictional report-text validation through actual HTTP and PostgreSQL."""
from contextlib import contextmanager
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import threading
import time
import traceback
from unittest.mock import patch
from uuid import uuid4
from urllib.request import Request, urlopen
from urllib.error import HTTPError

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
manifest = (ROOT / sys.argv[sys.argv.index('--inputs') + 1]).resolve()
expected = sys.argv[sys.argv.index('--sha256') + 1]
assert manifest.is_relative_to(ROOT / 'exchange/r3-intake-engagement-2026-09-15/iterations')
assert manifest == ROOT / 'exchange/r3-intake-engagement-2026-09-15/iterations/iteration-06/source-manifest.json'
assert expected == 'f0ea3464fa33b7935ab899a033a393de94ecb9de34f4d1e2931f05da493b3eec' and sha(manifest) == expected
output = (ROOT / sys.argv[sys.argv.index('--output') + 1]).resolve()
assert output.parent == HERE and not output.exists()

# Reuse the already bounded historical fixture. Its import performs absence,
# loopback-port and cached-image preflight; no container exists until start_db.
helper = ROOT / 'exchange/dispatch-session-integration-2026-09-15/run_env.py'
assert sha(helper) == 'd2c0d93a248fd9f56a06f858b2ad5615dd763c232bf1f3e6f8a6572cb6a3b933'
spec = importlib.util.spec_from_file_location('http_candidate_environment', helper)
env = importlib.util.module_from_spec(spec)
spec.loader.exec_module(env)
run_id = str(uuid4())
env.LABEL = 'r3-intake-http-' + run_id
selected = json.loads(manifest.read_text())
for name, entry in selected['files'].items():
    source = ROOT / entry['candidate_path']
    assert sha(source) == entry['candidate_sha256'], name
    env.sources[name] = source
    env.hashes[entry['candidate_path']] = entry['candidate_sha256']
env.hashes[str(manifest.relative_to(ROOT))] = expected
migrations = {p.name: p for p in env.db_util.MIGRATIONS}
for name, source in env.sources.items():
    if name.endswith('.sql'):
        migrations[source.name] = source
env.db_util.MIGRATIONS = [migrations[name] for name in sorted(migrations)]
assert len(env.db_util.MIGRATIONS) == 130

candidate_source = ROOT / 'exchange/report-text-boundary-2026-09-15/candidate/files/packages/spine/api/app.py'
assert sha(candidate_source) == '9f57029a040cdbacdac150387879c8d57b713e9d9e6e08dcd80a97bc3428764d'
env.sources['packages/spine/api/app.py'] = candidate_source
env.hashes[str(candidate_source.relative_to(ROOT))] = sha(candidate_source)

import psycopg
import uvicorn
from packages.spine.api import app as api


@contextmanager
def application_connection():
    conn = psycopg.connect(env.db_util.DSN, autocommit=True, application_name='r3-http-fixture')
    try:
        conn.execute('SET ROLE spine_app')
        conn.execute("SET statement_timeout='5s'")
        yield conn
    finally:
        conn.close()


class FixtureBoundary:
    """Expose only the actual intake route and this run's test identity."""

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http':
            raise RuntimeError('Only test HTTP is supported')
        marker = scope['method'] == 'GET' and scope['path'] == '/__r3_test_identity'
        intake = scope['method'] == 'POST' and scope['path'] == '/api/reports'
        if marker or not intake:
            body = json.dumps({'run_id': run_id} if marker else {'detail': 'Fixture route unavailable'}).encode()
            await send({'type': 'http.response.start', 'status': 200 if marker else 404,
                        'headers': [(b'content-type', b'application/json')]})
            await send({'type': 'http.response.body', 'body': body})
            return
        await api.app(scope, receive, send)


hashes = dict(env.hashes)
hashes[str(Path(__file__).relative_to(ROOT))] = sha(Path(__file__))
for module in tuple(sys.modules.values()):
    filename = getattr(module, '__file__', None)
    if filename:
        path = Path(filename).resolve()
        if path.is_relative_to(ROOT) and path.suffix == '.py':
            hashes[str(path.relative_to(ROOT))] = sha(path)
output.mkdir()
(output / 'inputs.json').write_text(json.dumps(hashes, indent=2) + '\n')
started = time.monotonic()
server = thread = listener = owner = None
observations = []
validations = []
database = {}
processes = {}
error = None
http_port = None
tenant = str(uuid4())
try:
    env.db_util.start_db()
    owner = psycopg.connect(env.db_util.DSN, autocommit=True)
    owner.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
    owner.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
                  'VALUES(%s,%s,%s,true)', (tenant, 'fictional-http-' + tenant, 'Fictional HTTP campus'))
    listener = socket.socket()
    listener.bind(('127.0.0.1', 0))
    listener.listen(32)
    http_port = listener.getsockname()[1]
    config = uvicorn.Config(FixtureBoundary(), host='127.0.0.1', port=http_port,
                            loop='asyncio', http='h11', lifespan='off',
                            access_log=False, log_level='warning', timeout_graceful_shutdown=5)
    server = uvicorn.Server(config)
    with patch.object(api, '_conn', application_connection), patch.dict(os.environ, {
            'SPINE_TENANT_ID': tenant, 'SPINE_DATABASE_URL': env.db_util.DSN}):
        thread = threading.Thread(target=server.run, kwargs={'sockets': [listener]}, daemon=True)
        thread.start()
        deadline = time.monotonic() + 10
        while not server.started:
            assert thread.is_alive() and time.monotonic() < deadline, 'Owned HTTP server did not start'
            time.sleep(.01)
        origin = f'http://127.0.0.1:{http_port}'
        with urlopen(origin + '/__r3_test_identity', timeout=5) as response:
            assert json.load(response) == {'run_id': run_id}
        # Only authored fictional strings; never read caller or production data.
        cases = [
            ('embedded-nul', 'Fictional hinge\u0000 needs repair.', False, 'fixture@example.edu', 422),
            ('affirmative-nul', 'Fictional hinge\u0000 needs repair.', True, 'fixture@example.edu', 422),
            ('lone-surrogate', 'Fictional hinge\ud800 needs repair.', False, 'fixture@example.edu', 422),
            ('contact-nul', 'Fictional hinge needs repair.', False, 'fixture\u0000@example.edu', 422),
            ('valid-control', 'Fictional hinge needs repair.', False, 'fixture@example.edu', 200),
            ('empty-affirmative', '', True, None, 200),
            ('contact-surrogate', 'Fictional hinge needs repair.', False, 'fixture\ud800@example.edu', 422),
            ('visible-unicode', 'Fictional e\u0301 hinge 🙂 needs repair.', False, None, 200),
        ]
        for label, text, affirmative, contact, expected_status in cases:
            request_id = str(uuid4())
            payload = dict(request_id=request_id, content_text=text,
                           affirmative_emergency_request=affirmative, reporter_ref=contact)
            body = json.dumps(payload, ensure_ascii=True).encode('ascii')
            request = Request(origin + '/api/reports', data=body,
                              headers={'Content-Type': 'application/json'}, method='POST')
            try:
                with urlopen(request, timeout=10) as response:
                    status = response.status
                    response_body = response.read()
            except HTTPError as response:
                status = response.code
                response_body = response.read()
            receipt_rows = owner.execute(
                'SELECT receipt_id,report_id FROM spine.intake_receipts '
                'WHERE tenant_id=%s AND request_id=%s', (tenant,request_id)).fetchall()
            observation = dict(label=label,request_id=request_id,status=status,
                               expected_status=expected_status,status_matches=status==expected_status,
                               receipt_rows=len(receipt_rows),response_bytes=len(response_body),
                               validation_response_safe=(status != 422 or json.loads(response_body) ==
                                                         {"detail": "Invalid report input."}))
            if status==200:
                receipt=json.loads(response_body)
                observation['response_receipt_id']=receipt['receipt_id']
                assert len(receipt_rows)==1 and str(receipt_rows[0][0])==receipt['receipt_id']
                stored=owner.execute('SELECT content_text FROM spine.reports WHERE tenant_id=%s AND report_id=%s',
                                     (tenant,receipt_rows[0][1])).fetchone()[0]
                observation['exact_stored_text']=stored==text
                assert stored==text
            observations.append(observation)
        for table in ('reports','intake_receipts','intake_ground_revisions',
                      'emergency_engagements','intake_overflow','outbox'):
            database[table]=owner.execute('SELECT count(*) FROM spine.'+table+
                ' WHERE tenant_id=%s',(tenant,)).fetchone()[0]
        assert len(observations)==8
        assert all(o['validation_response_safe'] for o in observations)
        assert all(o['receipt_rows']==0 for o in observations if o['expected_status']==422)
        assert all(o['status_matches'] for o in observations), 'Expected input validation did not hold; see observations'
        assert database == dict(reports=3,intake_receipts=3,intake_ground_revisions=1,
                                emergency_engagements=1,intake_overflow=0,outbox=0), database

except BaseException:
    error = traceback.format_exc()
finally:
    if server:
        server.should_exit = True
    if thread:
        thread.join(timeout=10)
    if listener:
        listener.close()
    if owner:
        owner.close()
    env.remove()
    absent = not env.present()
    changes = [name for name, digest in hashes.items() if sha(ROOT / name) != digest]
    unbound = []
    for module in tuple(sys.modules.values()):
        filename = getattr(module, '__file__', None)
        if filename:
            path = Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix == '.py' and str(path.relative_to(ROOT)) not in hashes:
                unbound.append(str(path.relative_to(ROOT)))
    listener_stopped = thread is None or not thread.is_alive()
    record = {'success': error is None and absent and listener_stopped and not changes and not unbound,
              'run_id': run_id, 'tenant_id': tenant, 'seconds': time.monotonic() - started,
              'source_manifest': str(manifest.relative_to(ROOT)), 'source_sha256': expected,
              'inputs': len(hashes), 'input_changes': changes, 'unbound_imports': sorted(set(unbound)),
              'processes': processes, 'http_port': http_port, 'http_stopped': listener_stopped,
              'owned_worker_absent': absent, 'cleanup': env.events, 'image': env.IMAGE,
              'observations': observations, 'validations': validations, 'database': database, 'error': error,
              'scope': 'Actual loopback HTTP and PostgreSQL; eight direct fictional requests. Historical130 SQL fixture. '
                       'No native browser/AT, real data, protected operator access, provider send or landing.'}
    (output / 'results.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({k: record[k] for k in ('success', 'seconds', 'inputs', 'input_changes',
                     'unbound_imports', 'http_stopped', 'owned_worker_absent', 'database')}), flush=True)
raise SystemExit(0 if record['success'] else 1)
