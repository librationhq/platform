"""Finite composition witnesses on one owned, disposable fictional PostgreSQL."""
import ast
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
ROOT = Path('/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform')
PACKET = HERE.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
sys.path.insert(0,str(HERE))
for name in tuple(os.environ):
    if name.startswith('SPINE_'):
        del os.environ[name]
os.environ['SPINE_TEST_WORKER'] = '4317'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
manifest = PACKET / 'v3/source-manifest.json'
assert sha(manifest) == 'de40bef4ba3ff5520ef27b154617ee5acdce98fd48d36dd01508e06b9352a8de'
m = json.loads(manifest.read_text())
hashes = {str(manifest.relative_to(ROOT)): sha(manifest), str(Path(__file__).relative_to(ROOT)): sha(Path(__file__))}
sources = {}
for target, entry in m['files'].items():
    path = ROOT / entry['candidate_path']
    assert sha(path) == entry['candidate_sha256'], target
    hashes[entry['candidate_path']] = sha(path)
    sources[target] = path
parents = {}
for name, digest in m['parents'].items():
    assert sha(ROOT / name) == digest, name
    hashes[name] = digest
    parents[name] = json.loads((ROOT / name).read_text())
correction = parents['exchange/correction-audience-anchor-2026-09-15/source-manifest.json']
quarantine = parents['exchange/quarantine-review-binding-2026-09-15/server-v2/source-manifest.json']
for name,digest in correction['migration_bootstrap'].items():
    assert name.startswith('db/migrations/') and '..' not in Path(name).parts
    assert sha(ROOT/name)==digest,name
    hashes[name]=digest



class Overlay(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        source = sources.get(fullname.replace('.', '/') + '.py')
        return importlib.util.spec_from_file_location(fullname, source) if source else None


sys.meta_path.insert(0, Overlay())
from packages.spine.tests import db_util

IMAGE = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
NAME = 'spine-intake-test-pg-4317'
PORT = 9818
LABEL = 'console-server-v3-review-one-2026-09-15-4317'
assert db_util.CONTAINER == NAME and db_util.PORT == PORT
db_util.IMAGE = IMAGE
migrations = {Path(n).name: ROOT / n for n in correction['migration_bootstrap']}
for target, path in sources.items():
    if target.endswith('.sql'):
        migrations[path.name] = path
db_util.MIGRATIONS = [migrations[n] for n in sorted(migrations)]
assert len(db_util.MIGRATIONS) == 127
for path in db_util.MIGRATIONS:
    assert str(path.relative_to(ROOT)) in hashes


def docker(*args):
    return subprocess.run(['docker', *args], check=True, capture_output=True, text=True)


def present():
    return NAME in docker('ps', '-a', '--format', '{{.Names}}').stdout.splitlines()


assert not present(), 'Assigned worker occupied; refusing to touch it'
with socket.socket() as sock:
    sock.bind(('127.0.0.1', PORT))
assert docker('image', 'inspect', IMAGE, '--format', '{{.Id}}').stdout.strip() == IMAGE
owned = False
events = []


def remove():
    global owned
    if not owned:
        return
    assert docker('inspect', '--format', '{{index .Config.Labels "libration.candidate"}}', NAME).stdout.strip() == LABEL
    docker('rm', '-f', '-v', NAME)
    owned = False
    events.append('label-checked removal with volumes')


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
            events.append('created ' + NAME)
        return result
    return raw_run(*args, **kwargs)


db_util._run = bounded
from packages.spine.tests import test_quarantine_review, test_console_quarantine, test_terminal_holds
selected=[]
def add(cls,names):
    for name in names:
        assert name in cls.__dict__,(cls.__name__,name)
        selected.append(cls(name))
add(test_quarantine_review.QuarantineReview,[
 'test_admitted_result_is_exact_and_private_receipt_is_not_returned',
 'test_prepare_is_side_effect_free_and_exact_private_binding'])
add(test_console_quarantine.Quarantine,[
 'test_the_REVERSAL_SEALS_and_the_chain_shows_the_HUMAN_beside_the_REPORTER',
 'test_a_FAILING_SEAL_ROLLS_THE_WHOLE_REVERSAL_BACK'])
add(test_terminal_holds.CorrectionDependency,[
 'test_direct_correction_preserves_current_and_unimplemented_g4_boundaries'])
primary_ids=[t.id() for t in selected]
assert len(selected)==5
historical_id=[]

# These are previously named dependencies plus the finite newly selected tests.
# Record exact inputs, including imported local fixture helpers, without walking
# or copying the repository. No protected-file scanner or oracle is invoked.
for module in tuple(sys.modules.values()):
    filename = getattr(module, '__file__', None)
    if not filename:
        continue
    path = Path(filename).resolve()
    if path.is_relative_to(ROOT) and path.suffix == '.py':
        name = str(path.relative_to(ROOT))
        hashes[name] = sha(path)
inputs = HERE / 'v3-pg-inputs.json'
assert not inputs.exists(), 'Preserve prior evidence; choose a successor runner'
inputs.write_text(json.dumps(hashes, indent=2) + '\n')
started = time.monotonic()
result = None
try:
    print(f'Python {sys.version}; image={IMAGE}; 127 migrations; 5 selected v3 reset/window/card-ID rollback and current correction-boundary methods', flush=True)
    result = unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(selected))
finally:
    remove()
    assert not present()
    changed = [name for name, digest in hashes.items()
               if sha(Path(name) if Path(name).is_absolute() else ROOT / name) != digest]
    assert not changed, changed
    failures = [(test.id(), detail) for test, detail in (result.failures + result.errors)] if result else []
    failed_ids = {name for name, detail in failures}
    record = {
        'source_manifest_sha256': sha(manifest), 'runner_sha256': sha(Path(__file__)),
        'inputs_sha256': sha(inputs), 'input_count': len(hashes), 'python': sys.version,
        'image': IMAGE, 'migrations': 127, 'seconds': time.monotonic() - started,
        'tests_run': result.testsRun if result else 0,
        'all_selected_successful': result.wasSuccessful() if result else False,
        'current_witnesses': primary_ids,
        'current_witness_failures': sorted(failed_ids.intersection(primary_ids)),
        'historical_characterization': historical_id,
        'failures_and_errors': failures, 'skips': result.skipped if result else [],
        'lifecycle': events, 'owned_worker_absent': True, 'post_run_hashes_unchanged': True,
    }
    (HERE / 'v3-pg-result.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({k: record[k] for k in ('tests_run', 'all_selected_successful', 'current_witness_failures', 'owned_worker_absent')}, indent=2), flush=True)
raise SystemExit(0 if result and result.wasSuccessful() else 1)
