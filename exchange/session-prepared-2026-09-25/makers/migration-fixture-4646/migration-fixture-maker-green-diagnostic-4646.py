*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Worker 4646: unchanged unittest cases; record commands and pre-cleanup evidence."""
import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform')
OUT = Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
assert os.environ.get('SPINE_TEST_WORKER') == '4646'
assert os.environ.get('PYTHONDONTWRITEBYTECODE') == '1'
sys.path.insert(0, str(ROOT))
from packages.spine.tests import test_migration_release as module
cls = module.MigrationReleaseTests
assert module.CONTAINER == 'spine-intake-test-pg-4646'
original_command = cls.command.__func__
original_stop = cls.stop_container.__func__
journal = (OUT / 'migration-fixture-maker-green-commands-4646.jsonl').open('x')

def stamp():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def record(data):
    journal.write(json.dumps({'time': stamp(), **data}) + '\n')
    journal.flush()

@classmethod
def command(klass, *args, **kwargs):
    record({'phase': 'command', 'args': args, 'kwargs': kwargs})
    try:
        result = original_command(klass, *args, **kwargs)
    except BaseException as error:
        record({'phase': 'raised', 'args': args, 'error': repr(error)})
        raise
    record({'phase': 'returned', 'args': args, 'returncode': result.returncode,
            'stdout': result.stdout, 'stderr': result.stderr})
    return result

@classmethod
def stop_container(klass):
    try:
        inspected = subprocess.run([klass.docker, 'inspect', klass.container],
                                   text=True, capture_output=True, timeout=30)
        record({'phase': 'pre-cleanup-inspect', 'returncode': inspected.returncode,
                'stdout': inspected.stdout, 'stderr': inspected.stderr})
        if inspected.returncode == 0:
            shape = json.loads(inspected.stdout)[0]
            assert shape['Config']['Labels'].get('libration.release-test-owner') == klass.owner
            probes = [
                ['logs', '--timestamps', klass.container],
                ['stats', '--no-stream', '--format', '{{json .}}', klass.container],
                ['top', klass.container, '-eo', 'pid,ppid,user,comm,args'],
                ['exec', klass.container, 'sh', '-c',
                 'for f in memory.events memory.current memory.peak memory.max pids.events pids.current pids.peak pids.max; do echo "$f"; cat "/sys/fs/cgroup/$f"; done; df -h /var/lib/postgresql /dev/shm /tmp'],
            ]
            for index, args in enumerate(probes):
                result = subprocess.run([klass.docker, *args], text=True,
                                        capture_output=True, timeout=30)
                payload = {'time': stamp(), 'args': [klass.docker, *args],
                           'returncode': result.returncode,
                           'stdout': result.stdout, 'stderr': result.stderr}
                (OUT / f'migration-fixture-maker-green-snapshot-4646-{index}.json').write_text(json.dumps(payload, indent=2))
                print('DIAGNOSTIC', json.dumps(payload), flush=True)
    finally:
        original_stop(klass)

class DiagnosticResult(unittest.TextTestResult):
    def startTest(self, test):
        record({'phase': 'start-test', 'test': test.id()})
        super().startTest(test)
    def stopTest(self, test):
        record({'phase': 'stop-test', 'test': test.id()})
        super().stopTest(test)

cls.command = command
cls.stop_container = stop_container
print('SOURCE', subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip(), flush=True)
print('RUNTIME', sys.version, 'START', stamp(), flush=True)
try:
    result = unittest.TextTestRunner(verbosity=2, resultclass=DiagnosticResult).run(
        unittest.defaultTestLoader.loadTestsFromModule(module))
    print('END', stamp(), 'tests', result.testsRun, 'failures', len(result.failures),
          'errors', len(result.errors), flush=True)
    raise SystemExit(0 if result.wasSuccessful() else 1)
finally:
    journal.close()
