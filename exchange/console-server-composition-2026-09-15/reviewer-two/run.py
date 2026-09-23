"""Finite composition witnesses on one owned, disposable fictional PostgreSQL."""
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
ROOT = HERE.parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
for name in tuple(os.environ):
    if name.startswith('SPINE_'):
        del os.environ[name]
os.environ['SPINE_TEST_WORKER'] = '4319'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
manifest = HERE.parent / 'v3/source-manifest.json'
assert sha(manifest) == 'de40bef4ba3ff5520ef27b154617ee5acdce98fd48d36dd01508e06b9352a8de'
m = json.loads(manifest.read_text())
hashes = {str(manifest.relative_to(ROOT)): sha(manifest), str(Path(__file__).relative_to(ROOT)): sha(Path(__file__))}
sources = {}
for target, entry in m['files'].items():
    path = HERE / 'runtime' / target
    assert sha(path) == entry['candidate_sha256'], target
    hashes[str(path.relative_to(ROOT))] = sha(path)
    sources[target] = path
parents = {}
for name, digest in m['parents'].items():
    assert sha(ROOT / name) == digest, name
    hashes[name] = digest
    parents[name] = json.loads((ROOT / name).read_text())
correction = parents['exchange/correction-audience-anchor-2026-09-15/source-manifest.json']
quarantine = parents['exchange/quarantine-review-binding-2026-09-15/server-v2/source-manifest.json']
for entries in (correction['dependencies'], correction['migration_bootstrap'],
                quarantine['named_inputs'], quarantine['supporting_sources']):
    for name, value in entries.items():
        digest = value['sha256'] if isinstance(value, dict) else value
        path = Path(name) if Path(name).is_absolute() else ROOT / name
        assert sha(path) == digest, name
        if name in hashes:
            assert hashes[name] == digest, name
        hashes[name] = digest


class Overlay(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        source = sources.get(fullname.replace('.', '/') + '.py')
        return importlib.util.spec_from_file_location(fullname, source) if source else None


sys.meta_path.insert(0, Overlay())
from packages.spine.tests import db_util

IMAGE = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
NAME = 'spine-intake-test-pg-4319'
PORT = 9820
LABEL = 'console-server-composition-review-two-2026-09-15-4319'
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
from packages.spine.tests import (
    test_quarantine_review, test_quarantine_review_privacy, test_console_quarantine,
    test_correction_origin, test_terminal_holds, test_holds_review,
    test_delivery_failure_honesty,
)

selected = []


def add(cls, names=None):
    # Deliberately avoid running inherited fixtures as additional test credit.
    if names is None:
        names = sorted(n for n in cls.__dict__ if n.startswith('test_'))
    for name in names:
        assert name in cls.__dict__, (cls.__name__, name)
        selected.append(cls(name))


from probes import Combined, NonemptyRollback
add(Combined, ['test_fixture_reset_preserves_real_card_and_folded_evidence_then_readmits',
              'test_quarantine_and_hold_commitments_cannot_cross_then_both_remain_usable'])
add(NonemptyRollback, ['test_existing_card_ids_survive_the_unchanged_actual_failed_seal_witness'])
add(test_terminal_holds.NoticeLocks, ['test_terminal_refusal_still_available_without_new_approval_prerequisite'])
add(test_terminal_holds.CorrectionDependency, ['test_direct_correction_preserves_current_and_unimplemented_g4_boundaries'])
add(test_delivery_failure_honesty.FailureRead, ['test_bare_legacy_failed_row_has_no_invented_fate'])
assert len(selected) == 6
primary_ids = [test.id() for test in selected]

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
inputs = HERE / 'integration-inputs.json'
assert not inputs.exists(), 'Preserve prior evidence; choose a successor runner'
inputs.write_text(json.dumps(hashes, indent=2) + '\n')
started = time.monotonic()
result = None
try:
    print(f'Python {sys.version}; image={IMAGE}; 127 migrations; six bounded reviewer witnesses: three own and three selected controls; runtime and schema unchanged', flush=True)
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
        'failures_and_errors': failures, 'skips': result.skipped if result else [],
        'lifecycle': events, 'owned_worker_absent': True, 'post_run_hashes_unchanged': True,
    }
    (HERE / 'integration-result.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({k: record[k] for k in ('tests_run', 'all_selected_successful', 'current_witness_failures', 'owned_worker_absent')}, indent=2), flush=True)
raise SystemExit(0 if result and result.wasSuccessful() else 1)
