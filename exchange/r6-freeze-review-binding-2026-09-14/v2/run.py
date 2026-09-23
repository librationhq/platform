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
parser = argparse.ArgumentParser()
parser.add_argument('--old', action='store_true')
parser.add_argument('--posture-probe', action='store_true')
parser.add_argument('--integration', action='store_true')
parser.add_argument('--broader', action='store_true')
parser.add_argument('--worker', type=int, choices=(4288,), required=True)
parser.add_argument('--baseline-core', action='store_true')
parser.add_argument('--regression-only', action='store_true')
args = parser.parse_args()
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
os.environ['SPINE_TEST_WORKER'] = str(args.worker)
container = f'spine-intake-test-pg-{args.worker}'
port = 5501 + args.worker
label = 'r6-freeze-review-v2'
manifest = json.loads((HERE / 'source-manifest.json').read_text())
assert hashlib.sha256((HERE.parent/'source-manifest.json').read_bytes()).hexdigest() == manifest['frozen_core_manifest_sha256']
assert hashlib.sha256((HERE.parent/'candidate.patch').read_bytes()).hexdigest() == manifest['frozen_core_patch_sha256']
for name,item in manifest['files'].items():
    assert hashlib.sha256((HERE.parent/'files'/name).read_bytes()).hexdigest() == item['previous_core_sha256'], name
base=ROOT/'exchange/r6-notice-review-binding-2026-09-14'
assert hashlib.sha256((base/'candidate.patch').read_bytes()).hexdigest() == manifest['dependency_patch_sha256']['r6-notice-review-binding-2026-09-14']
assert hashlib.sha256((base/'source-manifest.json').read_bytes()).hexdigest() == '465e0e06b41bf19e9f663952c13b2d0025dd9766285aa56eb561805bcc974350'
for name,expected in manifest['files'].items():
    if expected['dependency_sha256'] is not None:
        assert hashlib.sha256((base/'files'/name).read_bytes()).hexdigest() == expected['dependency_sha256'], name
for name, expected in manifest['files'].items():
    source = ROOT / name
    if expected['source_sha256'] is None:
        assert not source.exists(), name
    else:
        assert hashlib.sha256(source.read_bytes()).hexdigest() == expected['source_sha256'], name
    assert hashlib.sha256((HERE / 'files' / name).read_bytes()).hexdigest() == expected['candidate_sha256'], name
assert hashlib.sha256((HERE / 'candidate.patch').read_bytes()).hexdigest() == manifest['patch_sha256']
for name, digest in manifest['runtime_dependency_files'].items():
    assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
for name, digest in manifest['frozen_approval_submitted_files'].items():
    assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name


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
    source = ROOT / 'exchange/r6-notice-review-binding-2026-09-14' if args.old else (HERE.parent if args.baseline_core else HERE)
    reach = source / 'files/packages/spine/notify'
    notify.freeze = load('packages.spine.notify.freeze', reach / 'freeze.py')
    notify.compose = load('packages.spine.notify.compose', reach / 'compose.py')
    notify.restore_reach_review = load('packages.spine.notify.restore_reach_review', reach / 'restore_reach_review.py')
    notify.restore_reach = load('packages.spine.notify.restore_reach', reach / 'restore_reach.py')
    notify.notice_action_review = load('packages.spine.notify.notice_action_review', reach / 'notice_action_review.py')
    import packages.spine.console as console
    console.dispatch_review = load('packages.spine.console.dispatch_review', source / 'files/packages/spine/console/dispatch_review.py')
    if not args.old:
        console.freeze_review = load('packages.spine.console.freeze_review', source / 'files/packages/spine/console/freeze_review.py')
    import packages.spine.api as api
    api_source = HERE.parent if args.baseline_core else source
    api.console_api = load('packages.spine.api.console_api', api_source / 'files/packages/spine/api/console_api.py')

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
module = load('packages.spine.tests.test_freeze_review', HERE / 'files/packages/spine/tests/test_freeze_review.py')
suite = unittest.defaultTestLoader.loadTestsFromTestCase(module.FreezeReview)
if args.old:
    suite = unittest.TestSuite([module.FreezeReview('test_reason_only_cannot_stop_campus_without_review')])
if args.integration:
    assert not args.old
    loaded = load('packages.spine.tests.test_console_freeze', HERE / 'files/packages/spine/tests/test_console_freeze.py')
    suite.addTests(unittest.TestSuite(loaded.FreezeRoute(name) for name in unittest.defaultTestLoader.getTestCaseNames(loaded.FreezeRoute)
        if name != 'test_the_FREEZE_HOLD_the_surface_spends_is_the_DRAWN_3000ms'))
    from packages.spine.tests import test_freeze, test_console_posture
    suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(test_freeze))
    suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(test_console_posture))
if args.broader:
    assert not args.old
    loaded = load('packages.spine.tests.test_notice_action_review', HERE / 'files/packages/spine/tests/test_notice_action_review.py')
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(loaded.NoticeActionReview))
    loaded = load('packages.spine.tests.test_reason_visible', HERE / 'files/packages/spine/tests/test_reason_visible.py')
    for cls in (loaded.Routes,loaded.TheEdgeRefusesControlCharactersWithWords):
        suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(cls))
if args.posture_probe:
    assert args.old
    loaded=load('posture_order_probe',HERE/'probes/posture_order.py')
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(loaded.PostureOrder)
if args.regression_only:
    suite = unittest.TestSuite([module.FreezeReview('test_equivalent_uuid_configuration_preserves_review_and_both_actual_acts')])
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
