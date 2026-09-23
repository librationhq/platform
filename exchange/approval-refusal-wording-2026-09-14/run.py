"""Run exact candidate tests with either old or candidate compose, in memory.

Only compose and its test module are overlaid; every dependency and migration
comes from the frozen worktree. No repository source is edited or copied.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
parser = argparse.ArgumentParser()
parser.add_argument('--old', action='store_true')
args = parser.parse_args()
worker = 4117
container = f'spine-intake-test-pg-{worker}'
port = 5501 + worker
os.environ['SPINE_TEST_WORKER'] = str(worker)
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
sys.dont_write_bytecode = True
manifest = json.loads((HERE / 'source-manifest.json').read_text())
for name, expected in manifest['files'].items():
    assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected['source_sha256']
    assert hashlib.sha256((HERE / 'candidate' / Path(name).name).read_bytes()).hexdigest() == expected['candidate_sha256']
inventory = subprocess.run(['docker', 'ps', '-a', '--format', '{{.Names}}'],
                           text=True, capture_output=True, check=True)
if container in inventory.stdout.splitlines():
    raise SystemExit('Refusing to touch an existing test container')
with socket.socket() as probe:
    probe.bind(('127.0.0.1', port))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


if not args.old:
    import packages.spine.notify as notify
    notify.compose = load('packages.spine.notify.compose', HERE/'candidate/compose.py')

from packages.spine.tests import db_util
original_run = db_util._run


def bounded_run(*command, **kwargs):
    if command[:3] == ('docker', 'run', '-d'):
        command = list(command)
        command[3:3] = ['--pull=never', '--memory=1g', '--cpus=2', '--pids-limit=256']
        port_index = command.index('-p') + 1
        command[port_index] = f'127.0.0.1:{port}:5432'
    return original_run(*command, **kwargs)


db_util._run = bounded_run
module = load('packages.spine.tests.approval_refusal_candidate',
              HERE/'candidate/test_approval_review.py')
if args.old:
    names = ['test_key_rotation_stales_review_without_changing_visible_content',
             'test_review_from_another_notice_is_not_transferable',
             'test_session_change_requires_the_new_operator_to_review']
    suite = unittest.TestSuite(module.ApprovalReview(name) for name in names)
else:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(module.ApprovalReview)
try:
    print(f'Fictional PostgreSQL worker={worker}, loopback port={port}; '
          f'compose={"old" if args.old else "candidate"}', flush=True)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
finally:
    # This exact identity was absent before this run and is owned by this run.
    cleanup = subprocess.run(['docker', 'rm', '-f', '-v', container],
                             capture_output=True, text=True)
    remaining = subprocess.run(['docker', 'ps', '-a', '--format', '{{.Names}}'],
                               capture_output=True, text=True, check=True)
    if container in remaining.stdout.splitlines():
        raise RuntimeError('Owned database cleanup failed')
    print('Owned test container absent after cleanup.', flush=True)
raise SystemExit(0 if result.wasSuccessful() else 1)
