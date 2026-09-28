*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Own only worker 4650; preserve raw status and all captured volume closure."""
import atexit
import json
import os
from pathlib import Path
import subprocess
import socket
import sys
import unittest

os.environ['SPINE_TEST_WORKER'] = '4650'
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
repo = Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform')
sys.path.insert(0, str(repo))
os.chdir(repo)
from packages.spine.tests import db_util

name = db_util.CONTAINER
assert name == 'spine-intake-test-pg-4650'
volumes = set()
owned_ids = set()
attempting = False


def docker(*args):
    return subprocess.run(['docker', *args], text=True, capture_output=True,
                          timeout=60)


def inspect():
    r = docker('inspect', name)
    if r.returncode:
        assert 'no such object' in r.stderr.lower() or 'no such container' in r.stderr.lower(), r.stderr
        return None
    return json.loads(r.stdout)[0]


assert inspect() is None, 'reserved worker is occupied; nothing was removed'
with socket.socket() as reservation:
    reservation.bind(('127.0.0.1', db_util.PORT))
print('RESOURCE_RESERVED', name, 'port', db_util.PORT, 'bind preflight free', flush=True)


def capture():
    obj = inspect()
    if obj:
        assert attempting or obj['Id'] in owned_ids, 'unknown owner'
        owned_ids.add(obj['Id'])
        volumes.update(m['Name'] for m in obj['Mounts'] if m['Type'] == 'volume')
        print('RESOURCE_ACQUIRED', json.dumps(dict(container=name, id=obj['Id'],
              volumes=sorted(volumes))), flush=True)
    return obj


def cleanup():
    obj = inspect()
    if obj:
        assert obj['Id'] in owned_ids, 'refusing cleanup of unknown container'
        r = docker('rm', '-f', '-v', obj['Id'])
        assert r.returncode == 0, r.stderr
    assert inspect() is None
    for v in sorted(volumes):
        r = docker('volume', 'inspect', v)
        assert r.returncode != 0 and 'no such volume' in r.stderr.lower(), r.stdout + r.stderr
    print('RESOURCE_CLOSURE', json.dumps(dict(container=name, volumes=sorted(volumes),
                                             all_absent=True)), flush=True)


atexit.register(cleanup)
original_start = db_util.start_db


def start():
    global attempting
    cleanup()
    attempting = True
    try:
        original_start()
    finally:
        capture()
        attempting = False


db_util.start_db = start  # resource accounting only, never product/lock substitution
suite = unittest.defaultTestLoader.loadTestsFromNames(sys.argv[1:])
result = unittest.TextTestRunner(verbosity=2).run(suite)
cleanup()
atexit.unregister(cleanup)
sys.exit(0 if result.wasSuccessful() else 1)
