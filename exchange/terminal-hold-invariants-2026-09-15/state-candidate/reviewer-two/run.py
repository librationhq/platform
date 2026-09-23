"""Independent finite actual-state review; writes only beside this file.

No maker runner is invoked. All candidate imports follow the hash-bound manifest.
Docker is restricted to one absent, labeled, loopback-only fictional fixture.
"""
import ast
import hashlib
import importlib.abc
import importlib.util
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
import unittest

HERE = Path(__file__).resolve().parent
PACKET = HERE.parent
ROOT = PACKET.parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
os.environ['SPINE_TEST_WORKER'] = '4303'
IMAGE = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
NAME = 'spine-intake-test-pg-4303'
LABEL = 'actual-state-review-two-2026-09-15-4303'
PORT = 9804
sha = lambda b: hashlib.sha256(b).hexdigest()


def source_checks():
    raw = (PACKET / 'source-manifest.json').read_bytes()
    assert sha(raw) == 'c7cfbd5115b9b2b1df9042c5fda0e3bdf32c8698800ce8b8645b243df53a79a8'
    m = json.loads(raw)
    sources, hashes = {}, {}
    for target, entry in m['files'].items():
        p = Path(entry['candidate_path'])
        assert not p.is_absolute() and '..' not in p.parts
        assert p.parts[0] == 'exchange' and '/files/' in str(p)
        p = ROOT / p
        assert sha(p.read_bytes()) == entry['candidate_sha256'], target
        sources[target] = p
        hashes[str(p.relative_to(ROOT))] = entry['candidate_sha256']
    for group in ('dependencies', 'migration_bootstrap', 'frozen_originals'):
        for target, digest in m[group].items():
            p = Path(target)
            assert not p.is_absolute() and '..' not in p.parts
            assert p.parts[0] in ('packages', 'db', 'web', 'evidence')
            assert sha((ROOT / p).read_bytes()) == digest, target
            hashes[target] = digest
    recon = {}
    for patchname, selected, basekey in (
        ('candidate.patch', list(m['files']), 'source_sha256'),
        ('own-delta.patch', m['own_targets'], 'delta_base_sha256'),
    ):
        raw = (PACKET / patchname).read_bytes()
        assert sha(raw) == m['patches'][patchname]['sha256']
        area = HERE / ('reconstruction-' + patchname)
        if area.exists():
            previous = json.loads((HERE / 'source-checks.json').read_text())
            assert previous['manifest_sha256'] == sha((PACKET / 'source-manifest.json').read_bytes())
            for target in selected:
                assert sha((area / target).read_bytes()) == m['files'][target]['candidate_sha256']
            recon[patchname] = previous['reconstruction'][patchname]
            continue
        area.mkdir()
        for target in selected:
            digest = m['files'][target][basekey]
            if digest is None:
                continue
            original = ROOT / target
            assert sha(original.read_bytes()) == digest, (patchname, target)
            out = area / target
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(original, out)
        r = subprocess.run(['patch', '--batch', '--fuzz=0', '-p1', '-i', str(PACKET / patchname)],
                           cwd=area, capture_output=True, text=True)
        assert r.returncode == 0 and 'offset' not in r.stdout.lower() and 'fuzz' not in r.stdout.lower(), r
        for target in selected:
            assert sha((area / target).read_bytes()) == m['files'][target]['candidate_sha256'], target
        recon[patchname] = {'sha256': sha(raw), 'targets': len(selected), 'output': r.stdout}
    def no_docs(p):
        tree = ast.parse(p.read_text())
        for node in ast.walk(tree):
            body = getattr(node, 'body', None)
            if isinstance(body, list) and body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
                body.pop(0)
        return ast.dump(tree, include_attributes=False)
    target = 'packages/spine/triage/ratify.py'
    assert no_docs(ROOT / target) == no_docs(sources[target])
    report = {'manifest_sha256': sha((PACKET / 'source-manifest.json').read_bytes()),
              'sources': hashes, 'candidate_files': len(sources), 'reconstruction': recon,
              'ratify_behavior_ast_unchanged': True}
    (HERE / 'source-checks.json').write_text(json.dumps(report, indent=2) + '\n')
    return m, sources


m, sources = source_checks()
if '--sources-only' in sys.argv:
    print('38 candidate files, both zero-fuzz reconstructions and finite dependencies verified.')
    raise SystemExit(0)


class Overlay(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        source = sources.get(fullname.replace('.', '/') + '.py')
        return importlib.util.spec_from_file_location(fullname, source) if source else None


sys.meta_path.insert(0, Overlay())
from packages.spine.tests import db_util
db_util.IMAGE = IMAGE
assert db_util.CONTAINER == NAME and db_util.PORT == PORT
migrations = {Path(p).name: ROOT / p for p in m['migration_bootstrap']}
migrations.update({Path(p).name: source for p, source in sources.items() if p.endswith('.sql')})
db_util.MIGRATIONS = [migrations[k] for k in sorted(migrations)]


def docker(*args):
    return subprocess.run(['docker', *args], capture_output=True, text=True, check=True)


def names():
    return docker('ps', '-a', '--format', '{{.Names}}').stdout.splitlines()


assert NAME not in names(), 'Assigned worker already exists; do not touch it'
with socket.socket() as sock:
    sock.bind(('127.0.0.1', PORT))
assert docker('image', 'inspect', IMAGE, '--format', '{{.Id}}').stdout.strip() == IMAGE
events = []
owned = False


def remove():
    global owned
    if not owned:
        return
    r = docker('inspect', '--format', '{{index .Config.Labels "libration.review"}}', NAME)
    assert r.stdout.strip() == LABEL
    docker('rm', '-f', '-v', NAME)
    events.append('label-checked removal with volumes')
    owned = False


original = db_util._run


def bounded(*cmd, **kw):
    global owned
    if cmd[:4] == ('docker', 'rm', '-f', '-v'):
        assert cmd[4:] == (NAME,)
        remove()
        return subprocess.CompletedProcess(cmd, 0, b'', b'')
    if cmd[:3] == ('docker', 'run', '-d'):
        assert NAME not in names()
        cmd = list(cmd)
        cmd[3:3] = ['--pull=never', '--memory=1g', '--cpus=2', '--pids-limit=256',
                    '--label', 'libration.review=' + LABEL]
        cmd[cmd.index('-p') + 1] = f'127.0.0.1:{PORT}:5432'
        r = original(*cmd, **kw)
        if r.returncode == 0:
            owned = True
            events.append('created ' + NAME)
        return r
    return original(*cmd, **kw)


db_util._run = bounded
from probes import ActualStateIndependent
result = None
try:
    print(f'Python={sys.version}; image={IMAGE}; owned worker={NAME}; port={PORT}', flush=True)
    db_util.start_db()
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ActualStateIndependent))
finally:
    remove()
    absent = NAME not in names()
    assert absent
    print('Owned worker4303 absent after label-checked cleanup with volumes.', flush=True)
    imported = {}
    for module in list(sys.modules.values()):
        file = getattr(module, '__file__', None)
        if file:
            p = Path(file).resolve()
            if p.is_relative_to(ROOT / 'packages') and p.suffix == '.py':
                imported[str(p.relative_to(ROOT))] = sha(p.read_bytes())
    report = {'python': sys.version, 'image': IMAGE, 'events': events, 'absent_after': absent,
              'tests': result.testsRun if result else 0, 'ok': result.wasSuccessful() if result else False,
              'errors': [(str(t), e) for t, e in result.errors] if result else [],
              'failures': [(str(t), e) for t, e in result.failures] if result else [],
              'actual_imported_source_hashes': imported,
              'probe_observations': ActualStateIndependent.observations}
    (HERE / 'pg-results.json').write_text(json.dumps(report, indent=2) + '\n')
raise SystemExit(0 if result and result.wasSuccessful() else 1)
