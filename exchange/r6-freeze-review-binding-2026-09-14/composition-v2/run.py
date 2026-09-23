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

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CORE = HERE.parent/'v2'
POSTURE = HERE.parent/'posture-cure/v2'
parser = argparse.ArgumentParser()
parser.add_argument('--old', action='store_true')

parser.add_argument('--integration', action='store_true')

parser.add_argument('--worker', type=int, choices=(4288,), required=True)
args = parser.parse_args()
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
os.environ['SPINE_TEST_WORKER'] = str(args.worker)
container = f'spine-intake-test-pg-{args.worker}'
port = 5501 + args.worker
label = 'r6-freeze-server-composition-v2'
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


composition=json.loads((HERE/'source-manifest.json').read_text())
for name,digest in composition['dependencies'].items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
assert hashlib.sha256((HERE/'candidate.patch').read_bytes()).hexdigest()==composition['candidate_patch_sha256']
for name,item in composition['files'].items():
    assert hashlib.sha256((ROOT/item['candidate_path']).read_bytes()).hexdigest()==item['candidate_sha256'],name
    if item['source_sha256'] is None: assert not (ROOT/name).exists(),name
    else: assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==item['source_sha256'],name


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
    import packages.spine.api as api
    api.console_api = load('packages.spine.api.console_api', source / 'files/packages/spine/api/console_api.py')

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
module=load('packages.spine.tests.test_posture_causality',POSTURE/'files/packages/spine/tests/test_posture_causality.py')
suite=unittest.defaultTestLoader.loadTestsFromTestCase(module.PostureCausality)
if not args.old:suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(module.LegacyPosture))
if args.old:
    suite=unittest.TestSuite(module.PostureCausality(name) for name in ('test_older_transaction_last_freeze_has_its_actual_attribution','test_reader_returns_one_snapshot_of_state_heartbeat_and_attribution'))
if args.integration:
    assert not args.old
    loaded=load('packages.spine.tests.test_freeze_review',CORE/'files/packages/spine/tests/test_freeze_review.py')
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(loaded.FreezeReview))
    loaded=load('packages.spine.tests.test_console_freeze',CORE/'files/packages/spine/tests/test_console_freeze.py')
    suite.addTests(unittest.TestSuite(loaded.FreezeRoute(name) for name in unittest.defaultTestLoader.getTestCaseNames(loaded.FreezeRoute) if name!='test_the_FREEZE_HOLD_the_surface_spends_is_the_DRAWN_3000ms'))
    loaded=load('packages.spine.tests.test_freeze',POSTURE/'files/packages/spine/tests/test_freeze.py')
    from packages.spine.tests import test_console_posture
    suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(loaded))
    suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(test_console_posture))
    loaded=load('packages.spine.tests.test_notice_action_review',CORE/'files/packages/spine/tests/test_notice_action_review.py')
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(loaded.NoticeActionReview))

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
