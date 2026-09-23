"""Finite report-only independent presentation review. No install or service."""
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import time

HERE = Path(__file__).resolve().parent
PACKET = HERE.parent
UI = PACKET.parent
ROOT = UI.parents[2]
CAPTURE = PACKET / 'candidate01'
RUN = HERE / 'run01'
WEB = RUN / 'inputs'
NODE = Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
DEPS = ROOT / 'web/node_modules'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

if RUN.exists():
    raise SystemExit('Refusing to replace a captured review run')
if digest(CAPTURE / 'RESULTS.json') != '71fd7a01fdfde7d0466448cc2016512c26e5dc91225fba52227268aa169feca4':
    raise SystemExit('Candidate results binding changed')
capture = json.loads((CAPTURE / 'RESULTS.json').read_text())
evidence = json.loads((PACKET / 'EVIDENCE.json').read_text())
source_manifest = json.loads((UI / 'sources.json').read_text())
relative_inputs = [
    'src/MemberRecordBody.test.tsx', 'src/MemberRecordBody.tsx', 'src/memberRecord.ts',
    'src/reportSession.ts', 'src/reportSubmission.ts', 'package.json', 'tsconfig.json',
    'vitest.config.mts', 'src/Presentation.test.tsx',
]
if set(capture['inputs']) != {f'inputs/{rel}' for rel in relative_inputs}:
    raise SystemExit('Unexpected finite input set')
originals = {}

def bind(path, expected=None):
    actual = digest(path)
    if expected is not None and actual != expected:
        raise SystemExit(f'Hash drift: {path}')
    originals[str(path)] = actual
    return actual

bind(PACKET / 'EVIDENCE.json')
bind(UI / 'sources.json', '2f7b8103cc4983d4681c802a9d04715a80d99b83f92201ddf74eb97d4a6437e4')
for rel in ['README.md', 'run.py', 'Presentation.test.tsx', 'web/src/MemberRecordBody.tsx', 'implementation.diff']:
    bind(PACKET / rel, evidence['artifacts'][rel])
for rel in relative_inputs:
    source = CAPTURE / 'inputs' / rel
    bind(source, capture['inputs'][f'inputs/{rel}'])
for rel, spec in source_manifest['inputs'].items():
    if rel not in relative_inputs:
        raise SystemExit('Unexpected original input')
    bind(ROOT / spec['path'], spec['sha256'])
    bind(UI / 'web' / rel, spec['sha256'])
for path, expected in source_manifest['tools'].items():
    if Path(path) not in [NODE, DEPS / 'typescript/bin/tsc', DEPS / 'vitest/vitest.mjs', DEPS / '@vitejs/plugin-react/dist/index.js']:
        raise SystemExit('Unexpected tool')
    bind(Path(path), expected)
history = {}
for run_name in ['baseline01', 'baseline02', 'candidate01']:
    for rel in ['RESULTS.json', 'vitest.json', 'types.log', 'tests.log', 'inputs/src/MemberRecordBody.tsx',
                'inputs/src/MemberRecordBody.test.tsx', 'inputs/src/Presentation.test.tsx']:
        bind(PACKET / run_name / rel, evidence['runs'][run_name]['hashes'][rel])
    report = json.loads((PACKET / run_name / 'vitest.json').read_text())
    history[run_name] = {'passed': report['numPassedTests'], 'failed': report['numFailedTests'],
                         'pending': report['numPendingTests'],
                         'failures': [{'title': assertion['fullName'], 'messages': assertion['failureMessages']}
                           for suite in report['testResults'] for assertion in suite['assertionResults']
                           if assertion['status'] == 'failed']}
old_body = (UI / 'candidate01/inputs/src/MemberRecordBody.tsx').read_text()
new_body = (CAPTURE / 'inputs/src/MemberRecordBody.tsx').read_text()
unchanged = {
    'reader_query_scope_focus_prefix': old_body.split('      <div aria-busy={loading}>')[0] == new_body.split('      <div aria-busy={loading}>')[0],
    'fixed_error_messages': old_body.split('function errorMessage(')[1] == new_body.split('function errorMessage(')[1],
    'original_18_tests': digest(UI / 'candidate01/inputs/src/MemberRecordBody.test.tsx') == digest(CAPTURE / 'inputs/src/MemberRecordBody.test.tsx'),
}
if not all(unchanged.values()):
    raise SystemExit('Claimed unchanged logic differs')
for rel in relative_inputs:
    target = WEB / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes((CAPTURE / 'inputs' / rel).read_bytes())
probe = HERE / 'PresentationReviewOne.test.tsx'
bind(probe)
(WEB / 'src/PresentationReviewOne.test.tsx').write_bytes(probe.read_bytes())
(WEB / 'vitest.config.mts').write_text("""import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], envDir: false, cacheDir: './.review-cache', test: {
  environment: 'jsdom', include: ['src/MemberRecordBody.test.tsx', 'src/Presentation.test.tsx', 'src/PresentationReviewOne.test.tsx'],
  pool: 'threads', maxWorkers: 1, fileParallelism: false, testTimeout: 5000,
} })
""")
(WEB / 'node_modules').symlink_to(DEPS, target_is_directory=True)
(RUN / 'tmp').mkdir()
inputs = {str((WEB / rel).relative_to(RUN)): digest(WEB / rel) for rel in relative_inputs + ['src/PresentationReviewOne.test.tsx']}
bind(HERE / 'run.py')
env = {'PATH': f'{NODE.parent}:/usr/bin:/bin', 'CI': '1', 'NO_COLOR': '1',
       'TZ': 'America/Los_Angeles', 'TMPDIR': str(RUN / 'tmp')}
commands = {
    'types': [str(NODE), str(DEPS / 'typescript/bin/tsc'), '--project', str(WEB / 'tsconfig.json')],
    'tests': [str(NODE), str(DEPS / 'vitest/vitest.mjs'), 'run', '--configLoader', 'runner',
              '--config', str(WEB / 'vitest.config.mts'), '--root', str(WEB), '--reporter=verbose',
              '--reporter=json', f'--outputFile={RUN / "vitest.json"}'],
}
outcomes = {}
for label, command in commands.items():
    started = time.monotonic()
    with (RUN / f'{label}.log').open('w') as log:
        child = subprocess.Popen(command, cwd=WEB, env=env, stdout=log, stderr=subprocess.STDOUT,
                                 start_new_session=True)
        timed_out = False
        try:
            code = child.wait(timeout=60)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(child.pid, signal.SIGTERM)
            try:
                code = child.wait(timeout=3)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid, signal.SIGKILL)
                code = child.wait(timeout=3)
        outcomes[label] = {'exit': code, 'timed_out': timed_out,
                           'seconds': time.monotonic() - started, 'reaped': child.poll() is not None}
changes = [path for path, expected in originals.items() if digest(Path(path)) != expected]
changes += [path for path, expected in inputs.items() if digest(RUN / path) != expected]
test_result = json.loads((RUN / 'vitest.json').read_text()) if (RUN / 'vitest.json').exists() else {}
summary = {key: test_result.get(key) for key in ['numTotalTests', 'numPassedTests', 'numFailedTests', 'numPendingTests']}
result = {'scope': 'T0/off-cliff independent presentation review; fictional stub fetch/jsdom only',
          'source': '9e4e3b0af7f80ad58e8af28575935771a7702e52794d3ed910c8c6dc76d05ad5',
          'environment': env, 'commands': commands, 'outcomes': outcomes, 'tests': summary,
          'originals': originals, 'inputs': inputs, 'changes': changes, 'unchanged_regions': unchanged,
          'history_verified': history,
          'limits': ['No native browser or cross-engine date parsing qualification',
                     'No API/DB/server/Git/canon/install/provider/parked package actions',
                     'No native keyboard/visual/AT/full own-record or wording acceptance']}
(RUN / 'RESULTS.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({'outcomes': outcomes, 'tests': summary, 'changes': changes, 'unchanged_regions': unchanged}, indent=2))
raise SystemExit(0 if not changes and all(value['exit'] == 0 for value in outcomes.values()) else 1)
