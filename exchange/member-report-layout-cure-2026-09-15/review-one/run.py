"""Reviewer-owned finite cached TypeScript/jsdom. No server, network or install."""
from pathlib import Path
import hashlib
import json
import os
import signal
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WEB = HERE / 'web'
NODE = Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
DEPS = ROOT / 'web/node_modules'
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    name, suite = sys.argv[1:]
    if not name.isascii() or not name.isalnum() or suite not in ('frozen', 'probes', 'inherited'):
        raise ValueError('Finite new run name and exact suite required')
    output = HERE / name
    output.mkdir(exist_ok=False)
    (output / 'tmp').mkdir()
    subject = json.loads((HERE / 'SUBJECT.json').read_text())
    before = {str(ROOT / v['path']): v['sha256'] for v in subject['inputs'].values()}
    before.update({str(HERE / k): v['sha256'] for k,v in subject['inputs'].items() if k.startswith('web/')})
    extras = [HERE / 'run.py', HERE / 'SUBJECT.json']
    if suite != 'frozen':
        extras += [WEB / 'reviewer.config.mts', WEB / 'src/ReviewerLayout.test.tsx']
    if suite == 'inherited':
        extras += [WEB / 'src/OriginalMemberReport.tsx']
    before.update({str(p):digest(p) for p in extras})
    deps = [NODE, DEPS / 'typescript/bin/tsc', DEPS / 'vitest/vitest.mjs', DEPS / 'vite/package.json',
            DEPS / '@vitejs/plugin-react/package.json', DEPS / 'react/package.json',
            DEPS / 'react-dom/package.json', DEPS / 'jsdom/package.json']
    dependency_hashes = {str(p):digest(p) for p in deps}
    if digest(NODE) != '18e387c90ab8a8400183e8bdd396376e1e875b91b4c874b894dcade7b35bf572':
        raise ValueError('Node pin changed')
    for path, sha in before.items():
        if digest(Path(path)) != sha:
            raise ValueError('Changed reviewed input: ' + path)
    config = WEB / ('vitest.config.mts' if suite == 'frozen' else 'reviewer.config.mts')
    commands = {'types': [str(NODE), str(DEPS / 'typescript/bin/tsc'), '--project', str(WEB / 'tsconfig.json')],
        'tests': [str(NODE), str(DEPS / 'vitest/vitest.mjs'), 'run', '--configLoader', 'runner',
        '--config', str(config), '--root', str(WEB), '--reporter=verbose', '--reporter=json',
        '--outputFile=' + str(output / 'vitest.json')]}
    if suite == 'inherited':
        commands['tests'] += ['--testNamePattern', 'original source']
    env = {'PATH': str(NODE.parent) + ':/usr/bin:/bin:/usr/sbin:/sbin', 'LANG': 'en_US.UTF-8',
           'NODE_ENV': 'test', 'NO_COLOR': '1', 'TMPDIR': str(output / 'tmp')}
    codes, children = {}, []
    error = None
    try:
        for key, command in commands.items():
            with (output / (key + '.log')).open('x') as log:
                child = subprocess.Popen(command, cwd=WEB, env=env, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
                try:
                    codes[key] = child.wait(timeout=55)
                finally:
                    if child.poll() is None:
                        os.killpg(child.pid, signal.SIGTERM)
                        try:
                            child.wait(timeout=3)
                        except subprocess.TimeoutExpired:
                            os.killpg(child.pid, signal.SIGKILL)
                            child.wait(timeout=3)
                    children.append({'check':key, 'pid':child.pid, 'reaped':child.poll() is not None})
    except BaseException as exc:
        error = type(exc).__name__ + ': ' + str(exc)
    changes = [p for p,s in before.items() if digest(Path(p)) != s]
    depchanges = [p for p,s in dependency_hashes.items() if digest(Path(p)) != s]
    result = {'suite':suite, 'commands':commands, 'exit_codes':codes, 'input_hashes':before,
              'input_changes':changes, 'dependency_hashes':dependency_hashes, 'dependency_changes':depchanges,
              'children':children, 'run_error':error, 'scope':'Finite cached TypeScript/jsdom with fictional stub fetch; no API/DB/browser/server/native/AT qualification'}
    (output / 'results.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'exit_codes':codes, 'input_changes':changes, 'dependency_changes':depchanges, 'run_error':error}))
    return int(bool(error or changes or depchanges or any(codes.values())))
if __name__ == '__main__':
    raise SystemExit(main())
