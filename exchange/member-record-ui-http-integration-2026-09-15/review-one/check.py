"""Independent finite source/TypeScript review. Never starts the HTTP harness."""
import ast
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import time

HERE = Path(__file__).resolve().parent
PACKET = HERE.parent
ROOT = PACKET.parents[1]
RUN = HERE / 'source01'
WEB = RUN / 'web'
NODE = Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
DEPS = ROOT / 'web/node_modules'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

if RUN.exists():
    raise SystemExit('Refusing to overwrite this source review')
bindings = {}

def bind(path, expected=None):
    value = digest(path)
    if expected is not None and expected != value:
        raise SystemExit(f'Changed source: {path}')
    bindings[str(path)] = value

manifest = json.loads((PACKET / 'runtime-sources.json').read_text())
bind(PACKET / 'runtime-sources.json')
bind(PACKET / 'run.py', 'e8c40093ac83ba8a246a6cc39d76a9d8ec7ba46aa5105145fbbc0cfdd04ac08c')
bind(PACKET / 'fixture.py', '44423546af0239105037d9acca0436be8be31ccbb6a50613ccaa4701a5da73f8')
bind(PACKET / 'harness.diff', 'a57ddf91fa6b55a45384fe2bc78f17a0b84e0e4adbf633a1a05b4f51700b6823')
bind(PACKET / 'web/src/MemberRecordUiHttp.test.tsx', 'e6f05771a15dcfb61eca008fe47ca9e9c49831e25c304b78603bcbcb7351ee2a')
for name in ['run.py', 'fixture.py']:
    ast.parse((PACKET / name).read_text())
prior_entry = manifest['inputs']['predecessor-manifest']
prior_path = ROOT / prior_entry['path']
bind(prior_path, prior_entry['sha256'])
prior = json.loads(prior_path.read_text())
old_changes = [key for key, value in prior['inputs'].items() if manifest['inputs'].get(key) != value]
import_changes = [key for key, value in prior['imports'].items() if manifest['imports'].get(key) != value]
assert not old_changes and not import_changes
assert manifest['sql_order'] == prior['sql_order']
assert set(manifest['imports']) - set(prior['imports']) == {'member_record_ui_http_fixture'}
assert manifest['harness_sha256'] == digest(PACKET / 'run.py')
for entry in manifest['inputs'].values():
    assert (ROOT / entry['path']).resolve().is_relative_to(ROOT)
for name in ['module:member_record_http_fixture', 'module:member_record_ui_http_fixture']:
    entry = manifest['inputs'][name]
    bind(ROOT / entry['path'], entry['sha256'])
    ast.parse((ROOT / entry['path']).read_text())
assert len(manifest['web']) == 15
for rel, key in manifest['web'].items():
    assert rel.startswith('src/') or rel in ['package.json', 'tsconfig.json', 'vitest.config.mts']
    assert '..' not in Path(rel).parts
    entry = manifest['inputs'][key]
    bind(ROOT / entry['path'], entry['sha256'])
for name in ['node', 'python']:
    entry = manifest['external_inputs'][name]
    bind(Path(entry['path']), entry['sha256'])
for name in ['cache:typescript/bin/tsc', 'cache:typescript/lib/tsc.js', 'cache:typescript/lib/_tsc.js']:
    entry = manifest['inputs'][name]
    bind(ROOT / entry['path'], entry['sha256'])
bind(HERE / 'check.py')
for rel, key in manifest['web'].items():
    destination = WEB / rel
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes((ROOT / manifest['inputs'][key]['path']).read_bytes())
(RUN / 'runtime-sources.json').write_bytes((PACKET / 'runtime-sources.json').read_bytes())
for rel in ['run.py', 'fixture.py', 'harness.diff']:
    (RUN / rel).write_bytes((PACKET / rel).read_bytes())
(WEB / 'node_modules').symlink_to(DEPS, target_is_directory=True)
(RUN / 'tmp').mkdir()
copied = {str((WEB / rel).relative_to(RUN)): digest(WEB / rel) for rel in manifest['web']}
command = [str(NODE), str(DEPS / 'typescript/bin/tsc'), '--project', str(WEB / 'tsconfig.json')]
env = {'PATH': f'{NODE.parent}:/usr/bin:/bin', 'LANG': 'en_US.UTF-8', 'NODE_ENV': 'test',
       'NO_COLOR': '1', 'TMPDIR': str(RUN / 'tmp')}
started = time.monotonic()
with (RUN / 'types.log').open('x') as log:
    child = subprocess.Popen(command, cwd=WEB, env=env, stdout=log, stderr=subprocess.STDOUT,
                             start_new_session=True)
    timed_out = False
    try:
        code = child.wait(timeout=25)
    except subprocess.TimeoutExpired:
        timed_out = True
        os.killpg(child.pid, signal.SIGTERM)
        try:
            code = child.wait(timeout=3)
        except subprocess.TimeoutExpired:
            os.killpg(child.pid, signal.SIGKILL)
            code = child.wait(timeout=3)
changes = [path for path, expected in bindings.items() if digest(Path(path)) != expected]
changes += [path for path, expected in copied.items() if digest(RUN / path) != expected]
result = {'scope': 'Source and types only; no harness, test, API, DB, Docker, server or browser execution',
          'command': command, 'environment': env, 'exit': code, 'timed_out': timed_out,
          'reaped': child.poll() is not None, 'seconds': time.monotonic() - started,
          'source_bindings': bindings, 'copied_inputs': copied, 'changes': changes,
          'manifest_comparison': {'inputs': len(manifest['inputs']), 'inherited_inputs': len(prior['inputs']),
              'inherited_changes': old_changes, 'inherited_import_changes': import_changes,
              'imports': len(manifest['imports']), 'sql_unchanged': True, 'sql_count': len(manifest['sql_order']),
              'web_count': len(manifest['web'])},
          'not_approved': ['Pending-successor MemberReport', 'Full composition or runtime', 'Native/AT/browser cookie policy',
                           'Notice production, current schema or complete own-record capability']}
(RUN / 'RESULTS.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({k:result[k] for k in ['exit','timed_out','reaped','seconds','changes','manifest_comparison']},indent=2))
raise SystemExit(0 if code == 0 and not changes else 1)
