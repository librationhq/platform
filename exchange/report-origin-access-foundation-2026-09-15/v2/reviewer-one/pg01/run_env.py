"""Historical128 + isolated0131 COMPONENT fixture; not migration-gap qualification."""
import hashlib
import importlib.abc
import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CANDIDATE=HERE.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
for key in tuple(os.environ):
    if key.startswith('SPINE_'): del os.environ[key]
os.environ['SPINE_TEST_WORKER'] = '4319'
baseline = '--baseline' in sys.argv
portability = '--portability' in sys.argv
assert not (baseline and portability)
record_name = next(x.split('=', 1)[1] for x in sys.argv if x.startswith('--record='))
assert record_name.replace('-', '').isalnum()
record = HERE / record_name
assert not record.exists(), 'Earlier evidence is immutable'
record.mkdir()
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
hashes = {str(Path(__file__).relative_to(ROOT)): sha(Path(__file__))}
aliases_path = ROOT / 'exchange/migration-numbering-successor-2026-09-15/historical-inputs.json'
assert sha(aliases_path) == '3d62e914820005156ac4139f4bd39b0e67e31367e2348a8a41e3488c3e2dc72f'
aliases = json.loads(aliases_path.read_text())['inputs']
hashes[str(aliases_path.relative_to(ROOT))] = sha(aliases_path)

def resolve(name, digest):
    assert '..' not in Path(name).parts and not Path(name).is_absolute()
    p = ROOT / name
    if name in aliases:
        assert aliases[name]['sha256'] == digest
        p = ROOT / aliases[name]['path']
    assert sha(p) == digest, name
    hashes[str(p.relative_to(ROOT))] = digest
    return p

base_path = ROOT / 'exchange/correction-staging-receipt-2026-09-15/source-manifest.json'
assert sha(base_path) == '6c1522ef744daf1cb8b224074c6ada1438beec60353c8d24315455fdf7a233dd'
hashes[str(base_path.relative_to(ROOT))] = sha(base_path)
base = json.loads(base_path.read_text())
sources = {target: resolve(e['candidate_path'], e['candidate_sha256'])
           for target, e in base['files'].items()}
parent_path = ROOT / 'exchange/correction-audience-anchor-2026-09-15/source-manifest.json'
assert sha(parent_path) == 'e34dae782e1b070b3b4c80ed0dab7b03f9a9c2c7c2584725f8c041651c4b41d1'
hashes[str(parent_path.relative_to(ROOT))] = sha(parent_path)
parent = json.loads(parent_path.read_text())
for group in ('dependencies', 'migration_bootstrap'):
    for name, digest in parent[group].items(): resolve(name, digest)
test_target = 'packages/spine/tests/test_report_origin.py'
sources[test_target] = CANDIDATE / 'files' / test_target
hashes[str(sources[test_target].relative_to(ROOT))] = sha(sources[test_target])
for target in ('db/migrations/0131_report_origins_do_not_move.sql',
               'packages/spine/tests/test_console.py',
               'packages/spine/tests/test_report_visits.py'):
    p=CANDIDATE/'files'/target
    if baseline and target.endswith('.sql'): p=CANDIDATE.parent/'files'/target
    sources[target]=p
    hashes[str(p.relative_to(ROOT))]=sha(p)
sources['report_origin_review_replay.py']=CANDIDATE/'replayed/probes.py'
hashes[str((CANDIDATE/'replayed/probes.py').relative_to(ROOT))]=sha(CANDIDATE/'replayed/probes.py')
if portability:
    sources['origin_portability_probe.py']=CANDIDATE/'portability_probe.py'
    hashes[str((CANDIDATE/'portability_probe.py').relative_to(ROOT))]=sha(CANDIDATE/'portability_probe.py')

class Overlay(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        p = sources.get(fullname.replace('.', '/') + '.py')
        return importlib.util.spec_from_file_location(fullname, p) if p else None

sys.meta_path.insert(0, Overlay())
from packages.spine.tests import db_util
IMAGE = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
NAME = 'spine-intake-test-pg-4319'
PORT = 9820
LABEL = 'report-origin-v2-review-one-2026-09-15-4319'
assert db_util.CONTAINER == NAME and db_util.PORT == PORT
db_util.IMAGE = IMAGE
migrations = {Path(n).name: resolve(n, d) for n, d in parent['migration_bootstrap'].items()}
for target, p in sources.items():
    if target.endswith('.sql'): migrations[p.name] = p
db_util.MIGRATIONS = [migrations[n] for n in sorted(migrations)]
assert len(db_util.MIGRATIONS)==129
fixture=CANDIDATE/'fixtures/legacy-before-origin.sql'
hashes[str(fixture.relative_to(ROOT))]=sha(fixture)
db_util.MIGRATIONS.insert(-1,fixture)
second_fixture=CANDIDATE/'fixtures/second-tenant-before-origin.sql'
hashes[str(second_fixture.relative_to(ROOT))]=sha(second_fixture)
db_util.MIGRATIONS.insert(-1,second_fixture)
if portability:
    db_util.MIGRATIONS.remove(sources['db/migrations/0131_report_origins_do_not_move.sql'])
events = []
owned = False

def docker(*args):
    return subprocess.run(['docker', *args], capture_output=True, text=True, check=True)

def present():
    return NAME in docker('ps', '-a', '--format', '{{.Names}}').stdout.splitlines()

def remove():
    global owned
    if not owned: return
    assert docker('inspect', '--format', '{{index .Config.Labels "libration.candidate"}}', NAME).stdout.strip() == LABEL
    docker('rm', '-f', '-v', NAME)
    owned = False
    events.append('Label-checked removal of owned container and volumes')

raw_run = db_util._run
def bounded(*args, **kwargs):
    global owned
    if args[:4] == ('docker', 'rm', '-f', '-v'):
        assert args[4:] == (NAME,)
        remove()
        return subprocess.CompletedProcess(args, 0, b'', b'')
    if args[:3] == ('docker', 'run', '-d'):
        assert not present()
        args = list(args)
        args[3:3] = ['--pull=never', '--memory=1g', '--cpus=2', '--pids-limit=256',
                     '--label', 'libration.candidate=' + LABEL]
        args[args.index('-p') + 1] = f'127.0.0.1:{PORT}:5432'
        result = raw_run(*args, **kwargs)
        if result.returncode == 0:
            owned = True
            events.append('Created ' + NAME)
        return result
    return raw_run(*args, **kwargs)

db_util._run = bounded

assert not baseline and not portability
