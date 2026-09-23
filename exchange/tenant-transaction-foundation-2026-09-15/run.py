"""One owned PG18 fixture; no source imports can start Docker implicitly."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import os
import socket
import subprocess
import sys
import time
import unittest

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
IMAGE = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
NAME = 'spine-intake-test-pg-4318'
PORT = 9819
LABEL = 'tenant-transaction-foundation-20260915-4318'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
parser = argparse.ArgumentParser()
parser.add_argument('--baseline', action='store_true')
parser.add_argument('--output', required=True)
args = parser.parse_args()
OUTPUT = Path(args.output).resolve()
assert OUTPUT.is_relative_to(HERE) and not OUTPUT.exists()
OUTPUT.mkdir()
subject = HERE/'original-tenancy.py' if args.baseline else HERE/'files/packages/spine/tenancy.py'
test_file = HERE/'files/packages/spine/tests/test_tenant_transaction.py'
migration = ROOT/'db/migrations/0001_tenants_and_rls.sql'
assert sha(HERE/'original-tenancy.py') == '8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24'
inputs = {str(p): sha(p) for p in (Path(__file__), subject, test_file, migration,
                                  HERE/'fixture.sql', ROOT/'packages/spine/tenancy.py')}
(OUTPUT/'inputs.json').write_text(json.dumps(inputs, indent=2)+'\n')
for name, source in [('runner-used.py', Path(__file__)), ('subject-used.py', subject),
                     ('tests-used.py', test_file), ('fixture-used.sql', HERE/'fixture.sql')]:
    (OUTPUT/name).write_bytes(source.read_bytes())


def docker(*parts, data=None, timeout=30):
    result = subprocess.run(['docker', *parts], input=data, capture_output=True, timeout=timeout)
    if result.returncode:
        raise RuntimeError(result.stderr.decode())
    return result.stdout.decode().strip()


def present():
    return NAME in docker('ps', '-a', '--format', '{{.Names}}').splitlines()


owned = False
history = []
result = None
error = None
started = time.monotonic()
try:
    assert not present(), 'Assigned fixture is occupied; refusing to touch it.'
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', PORT))
    assert docker('image', 'inspect', IMAGE, '--format', '{{.Id}}') == IMAGE
    docker('run', '-d', '--pull=never', '--name', NAME,
           '--label', 'libration.candidate='+LABEL, '--memory=1g', '--cpus=2',
           '--pids-limit=256', '-e', 'POSTGRES_PASSWORD=test',
           '-p', f'127.0.0.1:{PORT}:5432', IMAGE)
    owned = True
    history.append('created assigned absent worker with label, loopback, resource caps and no pull')
    for _ in range(50):
        # The entrypoint's temporary bootstrap server accepts a Unix socket
        # before shutting down. TCP is enabled by the final server only.
        probe = subprocess.run(['docker', 'exec', NAME, 'pg_isready', '-h', '127.0.0.1', '-U', 'postgres'],
                               capture_output=True, timeout=3)
        if probe.returncode == 0:
            break
        time.sleep(0.2)
    else:
        raise RuntimeError('Owned PostgreSQL did not become ready.')
    docker('exec', '-i', NAME, 'psql', '-U', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q',
           data=migration.read_bytes())
    docker('exec', '-i', NAME, 'psql', '-U', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q',
           data=(HERE/'fixture.sql').read_bytes())
    os.environ['SUBJECT_PATH'] = str(subject)
    os.environ['TEST_DSN'] = f'postgresql://tenant_tx_probe:test@127.0.0.1:{PORT}/postgres'
    spec = importlib.util.spec_from_file_location('foundation_tests', test_file)
    tests = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = tests
    spec.loader.exec_module(tests)
    names = unittest.defaultTestLoader.getTestCaseNames(tests.TenantTransactionTest)
    selected = (['test_legacy_session_guard_accepts_ambient_context_without_ownership',
                 'test_internal_guard_refuses_bare_ambient_matching_session']
                if args.baseline else names)
    suite = unittest.TestSuite(tests.TenantTransactionTest(n) for n in selected)
    with (OUTPUT/'test-output.txt').open('w') as log:
        result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    (OUTPUT/'observations.json').write_text(json.dumps(tests.OBSERVATIONS, indent=2)+'\n')
    print((OUTPUT/'test-output.txt').read_text(), flush=True)
except BaseException as exc:
    error = type(exc).__name__ + ': ' + str(exc)
    print(error, flush=True)
finally:
    if owned:
        assert docker('inspect', '--format', '{{index .Config.Labels "libration.candidate"}}', NAME) == LABEL
        docker('rm', '-f', '-v', NAME)
        owned = False
        history.append('removed owned label-matching worker and its volumes')
    unchanged = all(sha(Path(p)) == h for p, h in inputs.items())
    summary = {'baseline': args.baseline, 'run': result.testsRun if result else 0,
               'discovered_methods': names if 'names' in globals() else [],
               'selected_methods': selected if 'selected' in globals() else [],
               'success': bool(result and result.wasSuccessful() and error is None),
               'failures': [(t.id(), d) for t, d in result.failures] if result else [],
               'errors': [(t.id(), d) for t, d in result.errors] if result else [],
               'runner_error': error, 'seconds': time.monotonic()-started,
               'inputs_unchanged': unchanged, 'worker_absent': not present(),
               'history': history, 'python': sys.version,
               'scope': 'actual owned PG18 with real restricted role; direct and client-pool only; no server transaction proxy'}
    (OUTPUT/'results.json').write_text(json.dumps(summary, indent=2)+'\n')
    print(json.dumps({k:summary[k] for k in ('run','success','seconds','inputs_unchanged','worker_absent','runner_error')},indent=2), flush=True)
    assert unchanged
raise SystemExit(0 if summary['success'] else 1)
