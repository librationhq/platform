"""Independent finite overlay runner; only worker 4281, existing image, no pull."""
import ast
import difflib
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
PACKET = HERE.parent
ROOT = PACKET.parents[1]
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
os.environ['SPINE_TEST_WORKER'] = '4281'
NAME, PORT = 'spine-intake-test-pg-4281', 9782
LABEL = 'r6-notice-reviewer-one-20260914'
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
manifest = json.loads((PACKET/'source-manifest.json').read_text())
assert digest(PACKET/'source-manifest.json') == '465e0e06b41bf19e9f663952c13b2d0025dd9766285aa56eb561805bcc974350'
for name, d in manifest['runtime_dependency_files'].items(): assert digest(ROOT/name) == d, name
for name, d in manifest['frozen_approval_submitted_files'].items(): assert digest(ROOT/name) == d, name
assert digest(Path(manifest['frozen_approval_manifest'])) == manifest['frozen_approval_manifest_sha256']

# Recreate both patches from finite original/dependency/source lists, without
# running the maker's preparation writer or applying anything to product.
previous = {}
for folder, h in manifest['dependency_patch_sha256'].items():
    dep = ROOT/'exchange'/folder
    assert digest(dep/'candidate.patch') == h
    for name, rec in json.loads((dep/'source-manifest.json').read_text())['files'].items():
        p = dep/'files'/name if folder.startswith('r6-') else dep/'candidate'/Path(name).name
        assert digest(p) == rec['candidate_sha256']
        previous[name] = p.read_bytes()

def difference(name, before, after, exists):
    if before == after: return ''
    return f'diff --git a/{name} b/{name}\n' + ('' if exists else 'new file mode 100644\n') + ''.join(
        difflib.unified_diff(before.decode().splitlines(keepends=True), after.decode().splitlines(keepends=True),
                            fromfile=f'a/{name}' if exists else '/dev/null', tofile=f'b/{name}'))

whole, own = [], []
for name, rec in sorted(manifest['files'].items()):
    p = ROOT/name; before = p.read_bytes() if p.exists() else b''
    assert (digest(p) if p.exists() else None) == rec['source_sha256'], name
    after = (PACKET/'files'/name).read_bytes()
    assert hashlib.sha256(after).hexdigest() == rec['candidate_sha256'], name
    ast.parse(after)
    if name in previous: assert hashlib.sha256(previous[name]).hexdigest() == rec['dependency_sha256']
    whole.append(difference(name,before,after,p.exists()))
    own.append(difference(name,previous.get(name,before),after,name in previous or p.exists()))
assert ''.join(whole).encode() == (PACKET/'candidate.patch').read_bytes()
assert ''.join(own).encode() == (PACKET/'notice-only.patch').read_bytes()
assert digest(PACKET/'candidate.patch') == manifest['patch_sha256']
assert digest(PACKET/'notice-only.patch') == manifest['notice_only_patch_sha256']
print('Verified exact patch composition, 18 candidates, 12 runtime dependencies, 21 frozen originals.', flush=True)

names = subprocess.run(['docker','ps','-a','--format','{{.Names}}'],capture_output=True,text=True,check=True).stdout.splitlines()
assert NAME not in names, 'Assigned worker occupied; no mutation attempted'
with socket.socket() as s: s.bind(('127.0.0.1',PORT))
image = subprocess.run(['docker','image','inspect','pgvector/pgvector:pg18','--format','{{.Id}}'],capture_output=True,text=True,check=True).stdout.strip()
assert image.startswith('sha256:')
print(f'Initial worker absent; port {PORT} free; existing immutable image {image}',flush=True)

def remove_owned():
    allnames = subprocess.run(['docker','ps','-a','--format','{{.Names}}'],capture_output=True,text=True,check=True).stdout.splitlines()
    if NAME not in allnames: return
    label = subprocess.run(['docker','inspect','--format','{{index .Config.Labels "libration.candidate"}}',NAME],capture_output=True,text=True,check=True).stdout.strip()
    assert label == LABEL, 'Refuse removal of unowned worker'
    subprocess.run(['docker','rm','-f','-v',NAME],capture_output=True,check=True)

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec); sys.modules[name]=module
    spec.loader.exec_module(module); return module

import packages.spine.notify as notify
for name in ('freeze','compose','restore_reach_review','restore_reach','notice_action_review'):
    setattr(notify,name,load('packages.spine.notify.'+name,PACKET/'files/packages/spine/notify'/f'{name}.py'))
import packages.spine.console as console
console.dispatch_review=load('packages.spine.console.dispatch_review',PACKET/'files/packages/spine/console/dispatch_review.py')
import packages.spine.api as api
api.console_api=load('packages.spine.api.console_api',PACKET/'files/packages/spine/api/console_api.py')
from packages.spine.tests import db_util
old_run = db_util._run
db_util.IMAGE = image
def bounded(*command,**kwargs):
    if command[:4] == ('docker','rm','-f','-v'):
        assert command[4:] == (NAME,)
        remove_owned(); return subprocess.CompletedProcess(command,0,b'',b'')
    if command[:3] == ('docker','run','-d'):
        assert NAME in command and image in command
        command = list(command)
        command[3:3]=['--pull=never','--memory=1g','--cpus=2','--pids-limit=256','--label',f'libration.candidate={LABEL}']
        command[command.index('-p')+1] = f'127.0.0.1:{PORT}:5432'
    return old_run(*command,**kwargs)
db_util._run = bounded
load('packages.spine.tests.test_approval_review',PACKET/'files/packages/spine/tests/test_approval_review.py')
probes=load('independent_notice_probes',HERE/'probes.py')
try:
    print('Python '+sys.version,flush=True)
    suite = unittest.TestSuite([probes.IndependentNotice(sys.argv[1])]) if len(sys.argv) == 2 else unittest.defaultTestLoader.loadTestsFromTestCase(probes.IndependentNotice)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
finally:
    remove_owned()
    after=subprocess.run(['docker','ps','-a','--format','{{.Names}}'],capture_output=True,text=True,check=True).stdout.splitlines()
    assert NAME not in after
    print('Worker 4281 absent after label-checked cleanup; other workers untouched.',flush=True)
    for name,d in manifest['frozen_approval_submitted_files'].items(): assert digest(ROOT/name)==d,name
    print('21 frozen originals remain unchanged after probes.',flush=True)
raise SystemExit(0 if result.wasSuccessful() else 1)
