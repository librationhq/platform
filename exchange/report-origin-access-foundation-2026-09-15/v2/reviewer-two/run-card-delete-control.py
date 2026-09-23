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
SUBJECT = HERE.parent
ROOT = SUBJECT.parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
for key in tuple(os.environ):
    if key.startswith('SPINE_'): del os.environ[key]
os.environ['SPINE_TEST_WORKER'] = '4317'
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
sources[test_target] = SUBJECT / 'files' / test_target
hashes[str(sources[test_target].relative_to(ROOT))] = sha(sources[test_target])
for target in ('db/migrations/0131_report_origins_do_not_move.sql',
               'packages/spine/tests/test_console.py',
               'packages/spine/tests/test_report_visits.py'):
    p=SUBJECT/'files'/target
    if baseline and target.endswith('.sql'): p=SUBJECT.parent/'files'/target
    sources[target]=p
    hashes[str(p.relative_to(ROOT))]=sha(p)
sources['report_origin_review_replay.py']=SUBJECT/'replayed/probes.py'
hashes[str((SUBJECT/'replayed/probes.py').relative_to(ROOT))]=sha(SUBJECT/'replayed/probes.py')
if portability:
    sources['origin_portability_probe.py']=SUBJECT/'portability_probe.py'
    hashes[str((SUBJECT/'portability_probe.py').relative_to(ROOT))]=sha(SUBJECT/'portability_probe.py')

class Overlay(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        p = sources.get(fullname.replace('.', '/') + '.py')
        return importlib.util.spec_from_file_location(fullname, p) if p else None

sys.meta_path.insert(0, Overlay())
from packages.spine.tests import db_util
IMAGE = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
NAME = 'spine-intake-test-pg-4317'
PORT = 9818
LABEL = 'origin-ancestry-review-two-20260915-4317'
assert db_util.CONTAINER == NAME and db_util.PORT == PORT
db_util.IMAGE = IMAGE
migrations = {Path(n).name: resolve(n, d) for n, d in parent['migration_bootstrap'].items()}
for target, p in sources.items():
    if target.endswith('.sql'): migrations[p.name] = p
db_util.MIGRATIONS = [migrations[n] for n in sorted(migrations)]
assert len(db_util.MIGRATIONS)==129
fixture=SUBJECT/'fixtures/legacy-before-origin.sql'
hashes[str(fixture.relative_to(ROOT))]=sha(fixture)
db_util.MIGRATIONS.insert(-1,fixture)
second_fixture=SUBJECT/'fixtures/second-tenant-before-origin.sql'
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
from packages.spine.tests.test_report_origin import ReportOrigin
from report_origin_review_replay import IndependentOrigin
from packages.spine.tests.test_report_visits import ReportVisits
import importlib.util
spec=importlib.util.spec_from_file_location('independent_ancestry',HERE/'probes-card-delete-control.py')
probes=importlib.util.module_from_spec(spec);sys.modules[spec.name]=probes;spec.loader.exec_module(probes)
selected=list(unittest.defaultTestLoader.loadTestsFromTestCase(probes.AncestryReview))
only=next((x.split('=',1)[1].split(',') for x in sys.argv if x.startswith('--only=')),None)
if only:
    selected=[x for x in selected if x._testMethodName in only]
    assert {x._testMethodName for x in selected}==set(only)
for module in tuple(sys.modules.values()):
    filename = getattr(module, '__file__', None)
    if filename:
        p = Path(filename).resolve()
        if p.is_relative_to(ROOT) and p.suffix == '.py': hashes[str(p.relative_to(ROOT))] = sha(p)
(record / 'inputs.json').write_text(json.dumps({'hashes': hashes,
    'migrations': [str(p.relative_to(ROOT)) for p in db_util.MIGRATIONS]}, indent=2) + '\n')
(record/'runtime-sources.json').write_text(json.dumps({n:{'path':str(p.relative_to(ROOT)),'sha256':sha(p)} for n,p in sources.items()},indent=2)+'\n')
assert sha(sources['packages/spine/tests/test_approval_review.py'])=='01aacba4799f4b04c85dfcf3830e8724b93fd16d235947d7b2b559ebba3c871d'
start = time.monotonic()
result = None
preflight = False
try:
    assert not present(), 'Assigned worker occupied'
    with socket.socket() as sock: sock.bind(('127.0.0.1', PORT))
    assert docker('image', 'inspect', IMAGE, '--format', '{{.Id}}').stdout.strip() == IMAGE
    preflight = True
    events.append('Absence, loopback port and immutable local image verified')
    with (record / 'pg.txt').open('w') as stream:
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(unittest.TestSuite(selected))
finally:
    remove()
    absent = not present() if preflight else None
    unchanged = all(sha(ROOT / n) == d for n, d in hashes.items())
    summary = {'baseline': baseline, 'portability': portability, 'selected': [x.id() for x in selected],
        'run': result.testsRun if result else None,
        'failures': len(result.failures) if result else None,
        'errors': len(result.errors) if result else None,
        'seconds': time.monotonic() - start, 'python': sys.version,
        'container': NAME, 'label': LABEL, 'preflight': preflight, 'events': events,
        'container_absent': absent, 'all_inputs_unchanged': unchanged,
        'observations':probes.observations, 'original_observations':__import__('report_origin_review_replay').observations,
        'scope': 'Historical128 plus isolated0131 v1/v2 component behavior only. No gapless install, P0, RDS, HTTP authority or writer-currentness qualification.'}
    (record / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, indent=2))
    assert unchanged
sys.exit(0 if result and result.wasSuccessful() else 1)
