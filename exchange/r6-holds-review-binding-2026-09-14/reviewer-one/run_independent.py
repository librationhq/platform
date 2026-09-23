"""Finite in-memory overlay and owned, loopback-only fictional PostgreSQL."""
import argparse
import importlib.util
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent.parent
REVIEW = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT/'exchange/r6-freeze-review-binding-2026-09-14/composition-v2'
CORE = BASE.parent/'v2'
POSTURE = BASE.parent/'posture-cure/v2'
parser = argparse.ArgumentParser()
parser.add_argument('--old', action='store_true')

parser.add_argument('--baseline', action='store_true')
parser.add_argument('--primitive-probe', action='store_true')
parser.add_argument('--primitive-regression', action='store_true')
parser.add_argument('--compatibility', action='store_true')
parser.add_argument('--method', action='append')

parser.add_argument('--worker', type=int, choices=(4289,), required=True)
args = parser.parse_args()
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
os.environ['SPINE_TEST_WORKER'] = str(args.worker)
container = f'spine-intake-test-pg-{args.worker}'
port = 5501 + args.worker
label = 'r6-holds-independent-one'
assert hashlib.sha256((CORE/'candidate.patch').read_bytes()).hexdigest() == '2da52926728fad3a1dcb3a4af71406d1c1cf77728c19a242ee2a84881ae7480e'
manifest=json.loads((CORE/'source-manifest.json').read_text())
for name,record in manifest['files'].items():
    assert hashlib.sha256((CORE/'files'/name).read_bytes()).hexdigest()==record['candidate_sha256'],name
for name,digest in manifest['frozen_approval_submitted_files'].items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
for name,digest in json.loads((POSTURE/'read-inputs.json').read_text()).items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
if (POSTURE/'source-manifest.json').exists():
    own=json.loads((POSTURE/'source-manifest.json').read_text())
    assert hashlib.sha256((POSTURE/'candidate.patch').read_bytes()).hexdigest()==own['candidate_patch_sha256']
    for name,record in own['files'].items():
        assert hashlib.sha256((POSTURE/'files'/name).read_bytes()).hexdigest()==record['candidate_sha256'],name


composition=json.loads((BASE/'source-manifest.json').read_text())
for name,digest in composition['dependencies'].items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
assert hashlib.sha256((BASE/'candidate.patch').read_bytes()).hexdigest()==composition['candidate_patch_sha256']
for name,item in composition['files'].items():
    assert hashlib.sha256((ROOT/item['candidate_path']).read_bytes()).hexdigest()==item['candidate_sha256'],name
    if item['source_sha256'] is None: assert not (ROOT/name).exists(),name
    else: assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==item['source_sha256'],name


if not args.baseline and (HERE/'source-manifest.json').exists():
    frozen=json.loads((HERE/'source-manifest.json').read_text())
    assert hashlib.sha256((HERE/'candidate.patch').read_bytes()).hexdigest()==frozen['candidate_patch_sha256']
    assert hashlib.sha256((HERE/'own-delta.patch').read_bytes()).hexdigest()==frozen['own_delta_patch_sha256']
    for name,item in frozen['files'].items():
        assert hashlib.sha256((ROOT/item['candidate_path']).read_bytes()).hexdigest()==item['candidate_sha256'],name
        assert (hashlib.sha256((ROOT/name).read_bytes()).hexdigest() if (ROOT/name).exists() else None)==item['source_sha256'],name
    print('All 31 composed source bindings and both patches verified before loading.',flush=True)


def owned_remove():
    probe = subprocess.run(['docker', 'inspect', '--format',
        '{{index .Config.Labels "libration.candidate"}}', container],
        text=True, capture_output=True)
    if probe.returncode:
        return
    if probe.stdout.strip() != label:
        raise RuntimeError('Refusing cleanup: worker label is not this candidate')
    subprocess.run(['docker', 'rm', '-f', '-v', container], check=True,
                   capture_output=True)


names = subprocess.run(['docker', 'ps', '-a', '--format', '{{.Names}}'],
    text=True, capture_output=True, check=True).stdout.splitlines()
if container in names:
    raise SystemExit('Assigned worker already occupied; refusing to touch it')
with socket.socket() as probe:
    probe.bind(('127.0.0.1', port))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


if True:
    import packages.spine.notify as notify
    source = CORE
    reach = source / 'files/packages/spine/notify'
    notify.freeze = load('packages.spine.notify.freeze', reach / 'freeze.py')
    notify.compose = load('packages.spine.notify.compose', reach / 'compose.py')
    notify.restore_reach_review = load('packages.spine.notify.restore_reach_review', reach / 'restore_reach_review.py')
    notify.restore_reach = load('packages.spine.notify.restore_reach', reach / 'restore_reach.py')
    notify.notice_action_review = load('packages.spine.notify.notice_action_review', reach / 'notice_action_review.py')
    import packages.spine.console as console
    console.dispatch_review = load('packages.spine.console.dispatch_review', source / 'files/packages/spine/console/dispatch_review.py')
    console.freeze_review = load('packages.spine.console.freeze_review', CORE / 'files/packages/spine/console/freeze_review.py')
    if not args.old:
        console.posture=load('packages.spine.console.posture',POSTURE/'files/packages/spine/console/posture.py')
    if not args.baseline:
        import packages.spine.escalation as escalation
        load('packages.spine.escalation', HERE/'files/packages/spine/escalation.py')
        import packages.spine.protect as protect
        load('packages.spine.protect', HERE/'files/packages/spine/protect.py')
        notify.lifecycle=load('packages.spine.notify.lifecycle', HERE/'files/packages/spine/notify/lifecycle.py')
        console.holds_review=load('packages.spine.console.holds_review', HERE/'files/packages/spine/console/holds_review.py')
    import packages.spine.api as api
    api.console_api = load('packages.spine.api.console_api', (source if args.baseline else HERE) / 'files/packages/spine/api/console_api.py')

from packages.spine.tests import db_util
original_run = db_util._run


def bounded_run(*command, **kwargs):
    if command[:4] == ('docker', 'rm', '-f', '-v'):
        owned_remove()
        return subprocess.CompletedProcess(command, 0, b'', b'')
    if command[:3] == ('docker', 'run', '-d'):
        command = list(command)
        command[3:3] = ['--pull=never', '--memory=1g', '--cpus=2', '--pids-limit=256',
                       '--label', f'libration.candidate={label}']
        command[command.index('-p') + 1] = f'127.0.0.1:{port}:5432'
    return original_run(*command, **kwargs)


db_util._run = bounded_run
if not args.old:
    db_util.MIGRATIONS=[*db_util.MIGRATIONS,POSTURE/'files/db/migrations/0125_the_switch_names_its_actual_episode.sql']
module=load('packages.spine.tests.test_holds_review',HERE/'files/packages/spine/tests/test_holds_review.py')
independent=load('independent_holds_probes',REVIEW/'independent_probes.py')
probe_names=[name for name in independent.IndependentHolds.__dict__ if name.startswith('test_')]
suite=unittest.TestSuite(independent.IndependentHolds(name) for name in probe_names)
selected=('test_committed_insert_during_parent_wait_invalidates_review',
          'test_parent_update_lock_fences_later_insert_until_our_commit',
          'test_direct_two_task_resolvers_clear_after_the_last_closure',
          'test_supported_open_started_first_finishes_then_direct_resolution_refuses_changed_set',
          'test_changed_target_after_wait_does_not_mask_expired_session',
          'test_unsupported_repeatable_read_refuses_without_mutation')
suite.addTests(unittest.TestSuite(module.HoldsReview(name) for name in selected))
held=load('packages.spine.tests.test_console_holds',HERE/'files/packages/spine/tests/test_console_holds.py')
suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(held.Holds))
from packages.spine.tests import test_lifecycle,test_stale_clock
suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(test_lifecycle.Lifecycle))
suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(test_stale_clock.StaleClock))
print('Selection:',len(probe_names),'reviewer-authored methods;',len(selected),'unchanged maker methods; 19 Holds + 17 lifecycle + 18 stale-clock compatibility methods.',flush=True)

try:
    print(f'Python {sys.version}; worker={args.worker}; candidate={not args.old}', flush=True)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
finally:
    owned_remove()
    remaining = subprocess.run(['docker', 'ps', '-a', '--format', '{{.Names}}'],
        text=True, capture_output=True, check=True).stdout.splitlines()
    if container in remaining:
        raise RuntimeError('Owned worker remains after cleanup')
    print('Owned PostgreSQL container absent after label-checked cleanup.', flush=True)
raise SystemExit(0 if result.wasSuccessful() else 1)
