"""Independent exact-patch and ordinary worker lifecycle verification."""
from pathlib import Path
import ast
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PATCH = '04ce05136bf10db9f8ebf53f0cecfacc62da2afd8797cce180814d733bb968fc'
CODE = {
    'infra/migrate.sh': '01d00029c2839aeb7c1e87181fec0895511e0026730ff3a54b75f33f70e18f9c',
    'infra/migrate.py': 'c6d60cbd27f1cf0803e63234be7561b003f0279c1453e0520859fe65331946af',
    'packages/spine/tests/test_migration_release.py': 'b0fbacec4d7612ef0c14875c8e8be4e458c5c62dc0d532b9ecc7ca0319c10ff3',
}
WORKER = '4167'
CONTAINER = 'spine-intake-test-pg-' + WORKER
digest = lambda body: hashlib.sha256(body).hexdigest()
manifest = json.loads((HERE / 'source-manifest.json').read_text())
assert digest((HERE / 'candidate.patch').read_bytes()) == PATCH == manifest['patch_sha256']
summary = {'patch_sha256': PATCH, 'python': sys.version, 'worker': WORKER}

old = ast.parse((HERE.parent / 'candidate/packages/spine/tests/test_migration_release.py').read_text())
new = ast.parse((HERE / 'candidate/packages/spine/tests/test_migration_release.py').read_text())
test_bodies = lambda tree: {n.name: ast.dump(n, include_attributes=False) for n in ast.walk(tree)
                          if isinstance(n, ast.FunctionDef) and n.name.startswith('test_')}
assert test_bodies(old) == test_bodies(new)
summary['unchanged_test_methods'] = len(test_bodies(new))
root_result = json.loads((HERE / 'tests-verification.json').read_text())
assert digest((HERE / 'tests.txt').read_bytes()) == root_result['capture_sha256']
assert root_result['patch_sha256'] == PATCH and root_result['exit_code'] == 0
summary['root_capture_hash_verified'] = root_result['capture_sha256']

def names():
    result = subprocess.run(['docker', 'ps', '-a', '--format', '{{.Names}}'],
                            text=True, capture_output=True, check=True, timeout=30)
    return result.stdout.splitlines()

assert CONTAINER not in names(), 'Owned worker must be unused before this witness'
summary['worker_prechecked_absent'] = True
with tempfile.TemporaryDirectory(prefix='review-one-overlay-', dir=HERE) as temp:
    overlay = Path(temp)
    # Reconstruct the actual patch, not a separately rewritten candidate.
    (overlay / 'infra').mkdir()
    (overlay / 'infra/migrate.sh').write_bytes((ROOT / 'infra/migrate.sh').read_bytes())
    applied = subprocess.run(['patch', '-p1', '--batch', '-d', str(overlay),
                              '-i', str(HERE / 'candidate.patch')],
                             text=True, capture_output=True, timeout=30)
    assert applied.returncode == 0, applied.stdout + applied.stderr
    assert sorted(str(p.relative_to(overlay)) for p in overlay.rglob('*') if p.is_file()) == sorted(CODE)
    for relative, expected in CODE.items():
        assert digest((overlay / relative).read_bytes()) == expected
        assert manifest['files'][relative]['sha256'] == expected
    summary['patch_reconstructed_targets'] = sorted(CODE)
    for relative, item in manifest['files'].items():
        assert relative in CODE or relative == 'packages/spine/tests/db_util.py' or re.fullmatch(r'db/migrations/[0-9]{4}_[a-z0-9_]+\.sql', relative)
        body = Path(item['source']).read_bytes()
        assert digest(body) == item['sha256'], relative
        if relative in CODE:
            continue
        target = overlay / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(body)
    summary['finite_overlay_files'] = len(manifest['files'])
    os.environ['SPINE_TESTS_ROOT'] = str(overlay)
    spec = importlib.util.spec_from_file_location('review_existing_discovery', ROOT / 'evals/statespec_shards.py')
    discovery = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(discovery)
    assert discovery.discover() == ['test_migration_release']
    summary['existing_discovery'] = discovery.discover()
    command = [sys.executable, '-m', 'unittest', '-v',
               'packages.spine.tests.test_migration_release.MigrationReleaseTests.test_encoded_direct_parsing_control_cannot_escape_transaction']
    summary['command'] = command
    summary['runs'] = []
    with (HERE / 'review-one-tests.txt').open('w') as stream:
        for run in (1, 2):
            assert CONTAINER not in names()
            stream.write(f'Independent sequential invocation {run}; prechecked worker {WORKER} unused.\n')
            stream.flush()
            result = subprocess.run(command, cwd=overlay,
                                    env=dict(os.environ, SPINE_TEST_WORKER=WORKER, PYTHONDONTWRITEBYTECODE='1'),
                                    stdout=stream, stderr=subprocess.STDOUT, timeout=90)
            absent = CONTAINER not in names()
            summary['runs'].append({'run': run, 'exit_code': result.returncode,
                                    'worker_container_absent_after': absent})
            assert result.returncode == 0 and absent
summary['overlay_removed'] = not overlay.exists()
summary['capture_sha256'] = digest((HERE / 'review-one-tests.txt').read_bytes())
(HERE / 'review-one-verification.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps(summary, indent=2))
