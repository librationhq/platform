"""Real loopback HTTP/client/PG witness. Only an explicit frozen backend is used."""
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

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NODE = Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
WEB = HERE / 'web-v4'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
manifest = (ROOT / sys.argv[sys.argv.index('--inputs') + 1]).resolve()
expected = sys.argv[sys.argv.index('--sha256') + 1]
assert manifest.is_relative_to(ROOT / 'exchange/r3-intake-engagement-2026-09-15/iterations')
assert manifest.name == 'source-manifest.json' and sha(manifest) == expected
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


client_hashes = {
    'src/ReportPage.tsx': 'c29c0c18ebcf5d5ac4b75b0c9e379d897328615e4b77f56cbe4f5a9cc6368e16',
    'src/reportSubmission.ts': 'bf208f1540623e951ae0a5bbfe039da7b6ce640ec596be42e5bd5a3140e948d0',
}
for name, digest in client_hashes.items():
    assert sha(WEB / name) == digest, name
assert (HERE / 'ReportHttp-v4.test.tsx').read_bytes() == (WEB / 'src/ReportHttp.test.tsx').read_bytes()
hashes = dict(env.hashes)
for path in (Path(__file__), HERE / 'ReportHttp-v4.test.tsx', WEB / 'src/ReportHttp.test.tsx',
             WEB / 'src/ReportPage.tsx', WEB / 'src/reportSubmission.ts',
             WEB / 'package.json', WEB / 'tsconfig.json', WEB / 'vitest.config.mts'):
    hashes[str(path.relative_to(ROOT))] = sha(path)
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
        child_environment = os.environ.copy()
        for name in tuple(child_environment):
            if name.startswith('SPINE_'):
                del child_environment[name]
        child_environment.update(LIBRATION_R3_HTTP_ORIGIN=f'http://127.0.0.1:{http_port}/',
                                 LIBRATION_R3_HTTP_RUN_ID=run_id, NO_COLOR='1')
        child_environment.pop('FORCE_COLOR', None)
        for label, arguments in (
                ('types', [str(NODE), str(WEB / 'node_modules/typescript/bin/tsc'), '--noEmit']),
                ('tests', [str(NODE), str(WEB / 'node_modules/vitest/vitest.mjs'), 'run', '--configLoader', 'runner', '--reporter=verbose'])):
            before = time.monotonic()
            with (output / (label + '.log')).open('w') as stream:
                result = subprocess.run(arguments, cwd=WEB, env=child_environment,
                                        stdout=stream, stderr=subprocess.STDOUT, timeout=120)
            processes[label] = {'exit_code': result.returncode, 'seconds': time.monotonic() - before}
            assert result.returncode == 0, label + ' failed; inspect preserved log'
        # Capture only synthetic identity metadata, not raw intake narratives.
        for line in (output / 'tests.log').read_text().splitlines():
            if 'R3_HTTP_OBSERVATION ' in line:
                observations.append(json.loads(line.split('R3_HTTP_OBSERVATION ', 1)[1]))
            if 'R3_HTTP_VALIDATION ' in line:
                validations.append(json.loads(line.split('R3_HTTP_VALIDATION ', 1)[1]))
        assert len(observations) == 8 and all(o['run_id'] == run_id for o in observations)
        assert len(validations) == 1 and validations[0]['run_id'] == run_id and validations[0]['status'] == 422
        assert all(o['admission_state'] == 'admitted' for o in observations), observations
        receipts = owner.execute('SELECT receipt_id,request_id,report_id,original_card_id,source_kind '
                                 'FROM spine.intake_receipts WHERE tenant_id=%s', (tenant,)).fetchall()
        actual = {str(row[0]): tuple(str(x) if x is not None else None for x in row[1:]) for row in receipts}
        assert len(actual) == 7, actual
        assert validations[0]['request_id'] not in {row[0] for row in actual.values()}
        assert set(actual) == {o['receipt_id'] for o in observations}
        for o in observations:
            assert actual[o['receipt_id']] == (o['request_id'], o['report_id'], o['card_id'], 'report')
        expected_counts = {'reports': 7, 'intake_overflow': 0, 'intake_ground_revisions': 5,
                           'emergency_engagements': 5, 'outbox': 0}
        for table, count in expected_counts.items():
            # Table names are the fixed constants above, never client input.
            actual_count = owner.execute('SELECT count(*) FROM spine.' + table + ' WHERE tenant_id=%s',
                                          (tenant,)).fetchone()[0]
            database[table] = actual_count
            assert actual_count == count, (table, actual_count, count)
        kinds = dict(owner.execute('SELECT kind,count(*) FROM spine.intake_ground_revisions '
                                   'WHERE tenant_id=%s GROUP BY kind', (tenant,)).fetchall())
        assert kinds == {'affirmative_request': 2, 'unresolved_lexical_cues': 3}, kinds
        database['ground_kinds'] = kinds
        database['receipt_count'] = len(actual)
        long_report = next(o for o in observations if o['label'] == 'code-point-limit')
        length_row = owner.execute('SELECT char_length(content_text),octet_length(content_text),content_text=%s '
                                   'FROM spine.reports WHERE tenant_id=%s AND report_id=%s',
                                   ('🙂' * 20000, tenant, long_report['report_id'])).fetchone()
        assert length_row == (20000, 80000, True), length_row
        database['code_point_boundary'] = dict(code_points=length_row[0], utf8_bytes=length_row[1], exact_text=length_row[2])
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
              'scope': 'Actual loopback HTTP and PostgreSQL; jsdom client. Historical130 SQL fixture. '
                       'No native browser/AT, real data, protected operator access, provider send or landing.'}
    (output / 'results.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({k: record[k] for k in ('success', 'seconds', 'inputs', 'input_changes',
                     'unbound_imports', 'http_stopped', 'owned_worker_absent', 'database')}), flush=True)
raise SystemExit(0 if record['success'] else 1)
