"""Independent finite-overlay candidate review; no product or gate writes."""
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

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PATCH = HERE / 'candidate.patch'
PIN = 'e339425e7b555bebf832712a09673f3a14f335f30e09ad08555785843eda25cf'
TEST_PIN = 'f4df02c407d20eab9b08bb768e160a943af7c5b9397c17c6d20ae05f54aeba14'
sha = lambda value: hashlib.sha256(value).hexdigest()
assert sha(PATCH.read_bytes()) == PIN

def command(*args, **kwargs):
    result = subprocess.run(args, capture_output=True, text=True, timeout=120, **kwargs)
    if result.returncode:
        raise RuntimeError(repr(args) + '\n' + result.stdout + result.stderr)
    return result

record = {'patch_sha256': PIN, 'python': sys.version, 'selection': [], 'checks': {}}
with tempfile.TemporaryDirectory(prefix='libration-review-two-integration-') as tmp:
    overlay = Path(tmp)
    for name in ('infra/migrate.sh', 'packages/spine/tests/db_util.py'):
        target = overlay / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / name).read_bytes())
    applied = command('git', 'apply', str(PATCH), cwd=overlay)
    expected = {
        'infra/migrate.sh': HERE.parent / 'v4/candidate/infra/migrate.sh',
        'infra/migrate.py': HERE.parent / 'v4/candidate/infra/migrate.py',
        'packages/spine/tests/test_migration_release.py': HERE / 'candidate/packages/spine/tests/test_migration_release.py',
    }
    record['reconstructed'] = {}
    for name, source in expected.items():
        body = (overlay / name).read_bytes()
        assert body == source.read_bytes(), name
        record['reconstructed'][name] = sha(body)
    assert record['reconstructed']['packages/spine/tests/test_migration_release.py'] == TEST_PIN
    record['checks']['exact_patch_apply_and_reconstruction'] = True

    # Execute just the existing discovery functions against this finite overlay.
    # No runner main, shard process, oracle row, or sweep is started here.
    runner_path = ROOT / 'evals/statespec_shards.py'
    source = runner_path.read_text()
    tree = ast.parse(source)
    names = {'_init_runnables', 'discover', 'partition', 'check_complete'}
    nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    scope = {'ast': ast, 'TESTS': overlay / 'packages/spine/tests', 'GLOB': 'test*.py', 'HEAVY': ()}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(runner_path), 'exec'), scope)
    discovered = scope['discover']()
    assert discovered == ['test_migration_release'], discovered
    partition = scope['partition'](discovered, 6)
    assert scope['check_complete'](discovered, partition) == []
    record['checks']['existing_discovery_once_in_partition'] = partition

    methods = [
        'test_encoded_direct_parsing_control_cannot_escape_transaction',
        'test_quoted_unicode_comments_crlf_and_escape_strings_preserve_values_and_hash',
        'test_parser_defaults_are_bound_with_utf8_and_real_escape_strings',
        'test_session_lock_excludes_contenders_before_and_between_commits',
        'test_client_death_before_and_after_commit_preserves_recoverable_prefix',
    ]
    selected = ['packages.spine.tests.test_migration_release.MigrationReleaseTests.' + m for m in methods]
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    result = command(sys.executable, '-m', 'unittest', '-v', *selected, cwd=overlay, env=env)
    capture = result.stdout + result.stderr
    (HERE / 'review-two-tests.txt').write_text(capture)
    record['selection'] = methods
    record['selection_exit_code'] = result.returncode
    record['selection_capture_sha256'] = sha(capture.encode())

    # A concrete integration interruption witness. The existing runner's _die
    # SIGKILLs its unittest worker groups. Its sweep only knows legacy worker
    # names. Confine this reproduction to one new, owner-labelled container;
    # never execute a real legacy sweep that could touch someone else's DB.
    ready = overlay / 'owned-ready.json'
    child_code = (
        'import json, signal\n'
        'from pathlib import Path\n'
        'from packages.spine.tests.test_migration_release import MigrationReleaseTests as T\n'
        'T.setUpClass()\n'
        'Path(' + repr(str(ready)) + ').write_text(json.dumps({"container": T.container, "owner": T.owner}))\n'
        'signal.pause()\n'
    )
    child = subprocess.Popen([sys.executable, '-c', child_code], cwd=overlay, env=env,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                             start_new_session=True)
    docker = shutil.which('docker')
    identity = None
    try:
        deadline = time.monotonic() + 20
        while not ready.exists() and child.poll() is None and time.monotonic() < deadline:
            time.sleep(.1)
        if not ready.exists():
            raise RuntimeError('Owned interruption witness did not become ready')
        identity = json.loads(ready.read_text())
        name = identity['container']
        assert name.startswith('spine-release-test-') and identity['owner'] == name.removeprefix('spine-release-test-')
        before = json.loads(command(docker, 'inspect', name).stdout)[0]
        assert before['Config']['Labels']['libration.release-test-owner'] == identity['owner']
        assert before['HostConfig']['NetworkMode'] == 'none'
        assert not before['HostConfig']['PortBindings'] and not before['HostConfig']['Binds']
        os.killpg(child.pid, signal.SIGKILL)
        out, err = child.communicate(timeout=10)
        after = json.loads(command(docker, 'inspect', name).stdout)[0]
        assert after['State']['Running'] is True
        # Run unchanged sweep AST against a capture-only subprocess dependency.
        class Capture:
            calls = []
            @classmethod
            def run(cls, args, **kwargs):
                cls.calls.append(args)
        sweep = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'sweep')
        sweep_scope = {'REAL_SUITE': True, '_STARTED': {1}, 'subprocess': Capture}
        exec(compile(ast.Module(body=[sweep], type_ignores=[]), str(runner_path), 'exec'), sweep_scope)
        sweep_scope['sweep']()
        assert name not in Capture.calls[0]
        record['cancellation'] = {
            'owned_container': name, 'owner_label': identity['owner'],
            'child_exit_code': child.returncode, 'survivor_running': after['State']['Running'],
            'current_sweep_command_captured_not_dispatched': Capture.calls,
            'owned_container_addressed_by_current_sweep': False,
            'runtime': {'image': after['Image'], 'network': after['HostConfig']['NetworkMode'],
                        'ports': after['HostConfig']['PortBindings'], 'binds': after['HostConfig']['Binds'],
                        'memory': after['HostConfig']['Memory']},
            'child_output': out + err,
        }
    finally:
        if child.poll() is None:
            os.killpg(child.pid, signal.SIGKILL)
            child.communicate(timeout=10)
        if identity:
            current = json.loads(command(docker, 'inspect', identity['container']).stdout)[0]
            assert current['Config']['Labels']['libration.release-test-owner'] == identity['owner']
            removed = command(docker, 'rm', '-f', '-v', identity['container'])
            record['cancellation']['reviewer_exact_cleanup_exit_code'] = removed.returncode
            assert identity['container'] not in command(docker, 'ps', '-a', '--format', '{{.Names}}').stdout.splitlines()

record['overlay_removed'] = not overlay.exists()
(HERE / 'review-two-verification.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps(record, indent=2))
