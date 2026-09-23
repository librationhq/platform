"""Finite recheck of the existing worker lifecycle; no gate or product edits."""
import ast
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import uuid

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PATCH = HERE / 'candidate.patch'
PATCH_PIN = '04ce05136bf10db9f8ebf53f0cecfacc62da2afd8797cce180814d733bb968fc'
TEST_PIN = 'b0fbacec4d7612ef0c14875c8e8be4e458c5c62dc0d532b9ecc7ca0319c10ff3'
WORKER = 23479
CONTAINER = f'spine-intake-test-pg-{WORKER}'
DOCKER = shutil.which('docker')
assert DOCKER and WORKER > 10000
sha = lambda body: hashlib.sha256(body).hexdigest()
assert sha(PATCH.read_bytes()) == PATCH_PIN

def command(*args, **kwargs):
    result = subprocess.run(args, capture_output=True, text=True, timeout=120, **kwargs)
    if result.returncode:
        raise RuntimeError(repr(args) + '\n' + result.stdout + result.stderr)
    return result

def names():
    return command(DOCKER, 'ps', '-a', '--format', '{{.Names}}').stdout.splitlines()

def inspect():
    return json.loads(command(DOCKER, 'inspect', CONTAINER).stdout)[0]

record = {'patch_sha256': PATCH_PIN, 'python': sys.version, 'worker': WORKER,
          'container': CONTAINER, 'worker_unused_at_start': CONTAINER not in names()}
assert record['worker_unused_at_start'], 'Refuse an occupied worker identity'
current_owner = None
current_label = None
child = None
interrupted_scratch = None

def assert_owned():
    obj = inspect()
    assert obj['Config']['Labels'].get(current_label) == current_owner
    assert obj['HostConfig']['NetworkMode'] == 'none'
    assert not obj['HostConfig']['PortBindings'] and not obj['HostConfig']['Binds']
    return obj

def owned_fixture(image, stage):
    global current_owner, current_label
    assert CONTAINER not in names()
    current_owner = uuid.uuid4().hex
    current_label = 'libration.review-two-owner'
    command(DOCKER, 'run', '-d', '--pull=never', '--name', CONTAINER,
            '--label', current_label + '=' + current_owner,
            '--network', 'none', '--memory', '1g', '--cpus', '2',
            '--pids-limit', '128', '--read-only',
            '--tmpfs', '/var/lib/postgresql:rw,nosuid,nodev,size=512m',
            '--tmpfs', '/var/run/postgresql:rw,nosuid,nodev',
            '--tmpfs', '/tmp:rw,nosuid,nodev',
            '-e', 'POSTGRES_HOST_AUTH_METHOD=trust', image)
    for _ in range(100):
        r = subprocess.run([DOCKER, 'exec', CONTAINER, 'pg_isready', '-h', '127.0.0.1', '-U', 'postgres'],
                           capture_output=True, text=True, timeout=10)
        if r.returncode == 0:
            break
        time.sleep(.1)
    else:
        raise RuntimeError('Owned predecessor/successor failed readiness')
    obj = assert_owned()
    marker = 'review_two_' + stage
    command(DOCKER, 'exec', CONTAINER, 'psql', '-X', '-w', '-U', 'postgres', '-d', 'postgres',
            '-v', 'ON_ERROR_STOP=1', '-qtA', '-c', f'CREATE TABLE {marker}(id int); INSERT INTO {marker} VALUES (1);')
    record[stage] = {'id': obj['Id'], 'owner': current_owner, 'marker': marker,
                     'image': obj['Image'], 'network': obj['HostConfig']['NetworkMode']}
    return obj

with tempfile.TemporaryDirectory(prefix='libration-review-two-integration-v2-') as tmp:
    overlay = Path(tmp)
    try:
        for name in ('infra/migrate.sh', 'packages/spine/tests/db_util.py'):
            dst = overlay / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes((ROOT / name).read_bytes())
        command('git', 'apply', str(PATCH), cwd=overlay)
        expected = {
            'infra/migrate.sh': HERE.parents[1] / 'v4/candidate/infra/migrate.sh',
            'infra/migrate.py': HERE.parents[1] / 'v4/candidate/infra/migrate.py',
            'packages/spine/tests/test_migration_release.py': HERE / 'candidate/packages/spine/tests/test_migration_release.py',
        }
        record['reconstructed'] = {}
        for name, source in expected.items():
            body = (overlay / name).read_bytes()
            assert body == source.read_bytes(), name
            record['reconstructed'][name] = sha(body)
        assert record['reconstructed']['packages/spine/tests/test_migration_release.py'] == TEST_PIN
        # Prove no regression body was removed or changed in the lifecycle cure.
        def methods(path):
            source = path.read_text()
            tree = ast.parse(source)
            return {n.name: ast.get_source_segment(source, n) for n in ast.walk(tree)
                    if isinstance(n, ast.FunctionDef) and n.name.startswith('test_')}
        old = methods(HERE.parent / 'candidate/packages/spine/tests/test_migration_release.py')
        new = methods(expected['packages/spine/tests/test_migration_release.py'])
        assert old == new and len(new) == 18
        record['unchanged_test_bodies'] = sorted(new)

        env = dict(os.environ, SPINE_TEST_WORKER=str(WORKER), PYTHONDONTWRITEBYTECODE='1')
        image_tree = ast.parse((ROOT / 'packages/spine/tests/db_util.py').read_text())
        image = next(ast.literal_eval(n.value) for n in image_tree.body if isinstance(n, ast.Assign)
                     and any(isinstance(t, ast.Name) and t.id == 'IMAGE' for t in n.targets))
        command(DOCKER, 'image', 'inspect', image)
        predecessor = owned_fixture(image, 'predecessor')
        ready = overlay / 'owned-ready.json'
        child_code = (
            'import json, signal, unittest\nfrom pathlib import Path\n'
            'from packages.spine.tests.test_migration_release import MigrationReleaseTests as T\n'
            'T.setUpClass()\n'
            'assert T.sql("postgres", "SELECT to_regclass(\'public.review_two_predecessor\') IS NULL") == "t"\n'
            'r=unittest.TextTestRunner(verbosity=2).run(T("test_pending_suffix_runs_once"))\n'
            'assert r.wasSuccessful()\n'
            'Path(' + repr(str(ready)) + ').write_text(json.dumps({"container":T.container,"owner":T.owner,"scratch":str(T.scratch),"predecessor_marker_absent":True}))\n'
            'signal.pause()\n'
        )
        child = subprocess.Popen([sys.executable, '-c', child_code], cwd=overlay, env=env,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                 start_new_session=True)
        deadline = time.monotonic() + 30
        while not ready.exists() and child.poll() is None and time.monotonic() < deadline:
            time.sleep(.1)
        if not ready.exists():
            out, err = child.communicate(timeout=10)
            raise RuntimeError('Candidate did not reach its owned checkpoint\n' + out + err)
        identity = json.loads(ready.read_text())
        assert identity['container'] == CONTAINER
        current_owner, current_label = identity['owner'], 'libration.release-test-owner'
        interrupted_scratch = Path(identity['scratch'])
        assert interrupted_scratch.name.startswith('spine-release-test-')
        proxy = interrupted_scratch / 'bin/psql'
        assert str(overlay / 'packages/spine/tests/test_migration_release.py') in proxy.read_text()
        owned = assert_owned()
        assert owned['Id'] != predecessor['Id']
        record['predecessor_to_candidate'] = {
            'new_container_id': owned['Id'], 'predecessor_removed': owned['Id'] != predecessor['Id'],
            'predecessor_marker_absent': identity['predecessor_marker_absent'],
            'candidate_owner_label': current_owner,
        }

        # This time dispatch the *unchanged* real sweep, but its _STARTED set
        # contains only our checked-unused worker. No legacy/shared worker is
        # admitted and no gate/oracle main is run.
        source_path = ROOT / 'evals/statespec_shards.py'
        source = source_path.read_text()
        tree = ast.parse(source)
        nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in {'sweep', '_die'}]
        scope = {'REAL_SUITE': True, '_STARTED': {WORKER}, '_CHILD_PIDS': {child.pid},
                 'subprocess': subprocess, 'os': os, 'signal': signal}
        assert scope['_STARTED'] == {WORKER} and CONTAINER == f'spine-intake-test-pg-{WORKER}'
        exec(compile(ast.Module(body=nodes, type_ignores=[]), str(source_path), 'exec'), scope)
        try:
            scope['_die'](signal.SIGTERM, None)
        except SystemExit as exc:
            record['cancellation_message'] = str(exc)
        out, err = child.communicate(timeout=10)
        record['cancellation'] = {
            'child_exit_code': child.returncode,
            'actual_unmodified_sweep_target': CONTAINER,
            'container_absent_after_sweep': CONTAINER not in names(),
            'sharder_source_sha256': sha(source.encode()),
            'child_capture': out + err,
        }
        assert child.returncode == -signal.SIGKILL
        assert record['cancellation']['container_absent_after_sweep']
        assert str(overlay / 'packages/spine/tests/test_migration_release.py') in proxy.read_text()
        shutil.rmtree(interrupted_scratch)
        record['interrupted_scratch_removed'] = not interrupted_scratch.exists()
        interrupted_scratch = None
        current_owner = current_label = None

        # Normal unittest lifecycle on the same worker remains usable after
        # sweep. Two unchanged methods also exercise the proxy's exact identity.
        selections = ['test_encoded_direct_parsing_control_cannot_escape_transaction',
                      'test_session_lock_excludes_contenders_before_and_between_commits']
        result = command(sys.executable, '-m', 'unittest', '-v',
                         *['packages.spine.tests.test_migration_release.MigrationReleaseTests.' + n for n in selections],
                         cwd=overlay, env=env)
        capture = result.stdout + result.stderr
        (HERE / 'review-two-tests.txt').write_text(capture)
        assert CONTAINER not in names()
        record['normal_reuse'] = {'tests': selections, 'exit_code': result.returncode,
                                 'capture_sha256': sha(capture.encode()),
                                 'container_absent_after_class_cleanup': True}

        # Model the next module's bounded fixture on the exact same identity;
        # use the unchanged public stop_db() for its final teardown. We do not
        # run start_db(), whose ordinary fixture publishes a host port.
        successor = owned_fixture(image, 'successor')
        assert_owned()
        marker = command(DOCKER, 'exec', CONTAINER, 'psql', '-X', '-w', '-U', 'postgres', '-d', 'postgres',
                         '-qtA', '-c', 'SELECT count(*) FROM review_two_successor').stdout.strip()
        assert marker == '1'
        command(sys.executable, '-c', 'from packages.spine.tests.db_util import stop_db; stop_db()', cwd=overlay, env=env)
        assert CONTAINER not in names()
        record['successor']['ordinary_stop_db_removed'] = True
        current_owner = current_label = None
    finally:
        if child is not None and child.poll() is None:
            os.killpg(child.pid, signal.SIGKILL)
            child.communicate(timeout=10)
        if CONTAINER in names():
            assert current_owner and current_label, 'Cannot clean a fixture with unknown ownership'
            assert_owned()
            command(DOCKER, 'rm', '-f', '-v', CONTAINER)
        if interrupted_scratch is not None and interrupted_scratch.exists():
            assert str(overlay / 'packages/spine/tests/test_migration_release.py') in (interrupted_scratch / 'bin/psql').read_text()
            shutil.rmtree(interrupted_scratch)

record['overlay_removed'] = not overlay.exists()
record['worker_absent_at_end'] = CONTAINER not in names()
(HERE / 'review-two-verification.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps(record, indent=2))
