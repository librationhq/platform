*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform')
OUT = Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
phase = sys.argv.pop(1)
assert phase in ('red', 'final')
assert os.environ['SPINE_TEST_WORKER'] == '4649'
assert os.environ['PYTHONDONTWRITEBYTECODE'] == '1'
sys.path.insert(0, str(ROOT))
from packages.spine.tests import test_migration_release as module
C = module.MigrationReleaseTests
assert module.CONTAINER == 'spine-intake-test-pg-4649'
marker = 'all server processes terminated; reinitializing'
observations = []
original_command = C.command.__func__
original_cleanup = C.stop_container.__func__

def observed_command(cls, *args, **kwargs):
    result = original_command(cls, *args, **kwargs)
    if len(args) > 1 and args[1] == 'logs':
        observations.append({'time': datetime.datetime.now(datetime.timezone.utc).isoformat(),
                             'returncode': result.returncode,
                             'restart_count': (result.stdout + result.stderr).count(marker)})
    return result

def snapshot_cleanup(cls):
    try:
        inspected = original_command(cls, cls.docker, 'inspect', cls.container)
        shape = json.loads(inspected.stdout)[0]
        assert shape['Config']['Labels']['libration.release-test-owner'] == cls.owner
        snapshot = {'captured_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
                    'inspect': shape, 'test_log_observations': observations, 'commands': []}
        for args in [(cls.docker, 'logs', cls.container),
                     (cls.docker, 'top', cls.container, '-eo', 'pid,ppid,user,comm,args')]:
            result = original_command(cls, *args)
            snapshot['commands'].append({'args': args, 'returncode': result.returncode,
                                         'stdout': result.stdout, 'stderr': result.stderr})
        logs = snapshot['commands'][0]
        text = logs['stdout'] + logs['stderr']
        snapshot['restart_count'] = text.count(marker)
        snapshot['untracked_child_count'] = text.count('untracked child process')
        (OUT / f'migration-fixture-door-{phase}-snapshot-4649.json').write_text(json.dumps(snapshot, indent=2))
        print('OWNED_SNAPSHOT', json.dumps({'Init': shape['HostConfig'].get('Init'),
              'restart_count': snapshot['restart_count'], 'untracked_child_count': snapshot['untracked_child_count'],
              'test_log_observations': observations, 'id': shape['Id']}), flush=True)
    finally:
        original_cleanup(cls)

C.command = classmethod(observed_command)
C.stop_container = classmethod(snapshot_cleanup)
print('SOURCE', subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip(), flush=True)
print('RUNTIME', sys.version, 'START', datetime.datetime.now(datetime.timezone.utc).isoformat(), flush=True)
program = unittest.main(module=module, argv=[sys.argv[0]], verbosity=2, exit=False)
r = program.result
print('RESULT', json.dumps({'tests': r.testsRun, 'failures': len(r.failures), 'errors': len(r.errors), 'skipped': len(r.skipped)}), flush=True)
print('END', datetime.datetime.now(datetime.timezone.utc).isoformat(), flush=True)
raise SystemExit(not r.wasSuccessful())
