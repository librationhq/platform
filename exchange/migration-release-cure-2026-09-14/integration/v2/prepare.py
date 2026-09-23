"""Construct only the enumerated source overlay and integrated candidate patch."""
from __future__ import annotations

import ast
import difflib
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
VERSION = sys.argv[2] if len(sys.argv) > 2 else 'v4'
PINS = {
    'v3': ('37bb165b68e0f2e7bdaee1208932b2872b585e875243cdd44fa255c23755fb75',
           'daded664f5474edbd285b13c406d642f372768bc06b98e85156fe07fd70ab27c'),
    'v4': ('7debc12a2f8bb19a4ea430fbfc84b4a750ee78b1c66e0b2902986caed4a9ff65',
           'c6d60cbd27f1cf0803e63234be7561b003f0279c1453e0520859fe65331946af'),
}
V3 = HERE.parents[1] / VERSION
TEST = 'packages/spine/tests/test_migration_release.py'
FILES = {
    'infra/migrate.sh': V3 / 'candidate/infra/migrate.sh',
    'infra/migrate.py': V3 / 'candidate/infra/migrate.py',
    TEST: HERE / 'candidate' / TEST,
    'packages/spine/tests/db_util.py': ROOT / 'packages/spine/tests/db_util.py',
}


def digest(body):
    return hashlib.sha256(body).hexdigest()


def prepare(destination):
    patch = (V3 / 'candidate.patch').read_bytes()
    assert digest(patch) == PINS[VERSION][0]
    assert digest(FILES['infra/migrate.py'].read_bytes()) == PINS[VERSION][1]
    assert digest(FILES['infra/migrate.sh'].read_bytes()) == '01d00029c2839aeb7c1e87181fec0895511e0026730ff3a54b75f33f70e18f9c'
    source = FILES[TEST].read_text()
    ast.parse(source)
    patch += ''.join(difflib.unified_diff([], source.splitlines(keepends=True),
                                         fromfile='/dev/null', tofile='b/' + TEST)).encode()
    (HERE / 'candidate.patch').write_bytes(patch)
    source_files = dict(FILES)
    migrations = sorted((ROOT / 'db/migrations').glob('*.sql'))
    for file in migrations:
        source_files[str(file.relative_to(ROOT))] = file
    manifest = {}
    for path, source_path in source_files.items():
        body = source_path.read_bytes()
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(body)
        target.chmod(0o755 if path == 'infra/migrate.sh' else 0o644)
        manifest[path] = {'source': str(source_path), 'sha256': digest(body), 'bytes': len(body)}
    result = {'patch_sha256': digest(patch), 'overlay': str(destination),
              'files': manifest, 'migration_count': len(migrations),
              'test_methods': [node.name for node in ast.walk(ast.parse(source))
                               if isinstance(node, ast.FunctionDef) and node.name.startswith('test_')]}
    (HERE / 'source-manifest.json').write_text(json.dumps(result, indent=2) + '\n')
    return result


if __name__ == '__main__':
    if not os.environ.get('SPINE_TEST_WORKER', '').isdigit():
        raise RuntimeError('Assign an explicitly owned SPINE_TEST_WORKER before this standalone probe')
    capture = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'tests.txt'
    with tempfile.TemporaryDirectory(prefix='libration-release-integration-') as temp:
        overlay = Path(temp)
        manifest = prepare(overlay)
        (HERE / (capture.stem + '-candidate.patch')).write_bytes((HERE / 'candidate.patch').read_bytes())
        (HERE / (capture.stem + '-source-manifest.json')).write_bytes((HERE / 'source-manifest.json').read_bytes())
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
        command = [sys.executable, '-m', 'unittest', 'discover', '-v',
                   '-s', 'packages/spine/tests', '-p', 'test_migration_release.py']
        with capture.open('w') as stream:
            stream.write('Finite overlay, ordinary unittest discovery, real owned PostgreSQL.\n')
            stream.write('Command: ' + repr(command) + '\n')
            stream.flush()
            done = subprocess.run(command, cwd=overlay, env=env, stdout=stream,
                                  stderr=subprocess.STDOUT, timeout=240)
        verification = {'command': command, 'python': sys.version, 'candidate_version': VERSION,
                        'patch_sha256': manifest['patch_sha256'],
                        'migration_count': manifest['migration_count'],
                        'exit_code': done.returncode, 'capture': str(capture),
                        'capture_sha256': digest(capture.read_bytes()),
                        'overlay_removed_on_exit': True}
        (HERE / (capture.stem + '-verification.json')).write_text(json.dumps(verification, indent=2) + '\n')
        print(json.dumps(verification, indent=2))
        raise SystemExit(done.returncode)
