"""Owned fictional PG4308; preserve evidence and clean only this owner."""
import hashlib
import json
import socket
import subprocess
import sys
import unittest
from candidate_overlay import HERE, ROOT, install

assert not (HERE / 'g4-green-pg-result.json').exists()
sources = install()
from packages.spine.tests import db_util
name = db_util.CONTAINER
assert (name, db_util.PORT) == ('spine-intake-test-pg-4308', 9809)
label = 'correction-anchor-g4-green-20260915-4308'
def names():
    return subprocess.check_output(['docker', 'ps', '-a', '--format', '{{.Names}}'], text=True).splitlines()
assert name not in names(), 'Assigned worker occupied; nothing removed'
with socket.socket() as sock: sock.bind(('127.0.0.1', 9809))
image = subprocess.check_output(['docker', 'image', 'inspect', db_util.IMAGE, '--format', '{{.Id}}'], text=True).strip()
assert image == 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
def remove():
    result = subprocess.run(['docker', 'inspect', '--format', '{{index .Config.Labels "libration.candidate"}}', name], capture_output=True, text=True)
    if result.returncode: return
    assert result.stdout.strip() == label, 'Cleanup refused: wrong owner'
    subprocess.run(['docker', 'rm', '-f', '-v', name], check=True, capture_output=True)
original = db_util._run
def bounded(*cmd, **kwargs):
    if cmd[:4] == ('docker', 'rm', '-f', '-v'):
        assert cmd[4] == name
        remove()
        return subprocess.CompletedProcess(cmd, 0, b'', b'')
    if cmd[:3] == ('docker', 'run', '-d'):
        cmd = list(cmd)
        cmd[3:3] = ['--pull=never', '--memory=1g', '--cpus=2', '--pids-limit=256', '--label', 'libration.candidate=' + label]
        cmd[cmd.index('-p') + 1] = '127.0.0.1:9809:5432'
    return original(*cmd, **kwargs)
db_util._run = bounded
from packages.spine.tests import test_correction_origin as own
from packages.spine.tests import test_confession as compatibility
suite = unittest.TestSuite(own.CorrectionOrigin(name) for name in (
 'test_prior_not_campus_c1a_waits_for_governed_g4_selection',
 'test_prior_not_campus_c1b_waits_for_governed_g4_selection',
 'test_prior_not_campus_c1c_refuses_before_any_new_mint',
))
assert suite.countTestCases() == 3
try:
    print('Candidate over exact 38-source base; Python', sys.version, 'image', image, 'owned localhost4308/9809', flush=True)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
finally:
    remove()
    assert name not in names()
    print('Owned worker4308 absent after label-checked container/volume cleanup.', flush=True)
bindings = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources.values()}
for module in list(sys.modules.values()):
    value = getattr(module, '__file__', None)
    if not value: continue
    path = __import__('pathlib').Path(value).resolve()
    if path.is_relative_to(ROOT / 'packages/spine') and path.suffix == '.py':
        bindings[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
for path in db_util.MIGRATIONS:
    bindings[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
for name in ['baseline_probes.py', 'run_g4_green.py', 'overlay.py', 'candidate_overlay.py']:
    bindings[str((HERE/name).relative_to(ROOT))] = hashlib.sha256((HERE/name).read_bytes()).hexdigest()
(HERE / 'g4-green-pg-result.json').write_text(json.dumps({'methods': result.testsRun, 'errors': len(result.errors),
    'failures': len(result.failures), 'image': image, 'python': sys.version, 'cleanup': 'owned worker4308 absent',
    'source_bindings': bindings}, indent=2) + '\n')
raise SystemExit(0 if result.wasSuccessful() else 1)
