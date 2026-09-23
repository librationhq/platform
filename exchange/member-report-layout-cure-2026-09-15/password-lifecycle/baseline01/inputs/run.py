"""Finite cached TypeScript/jsdom only. No build, server, API/DB or install."""
import hashlib
import json
from pathlib import Path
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
    name = sys.argv[1]
    if not name.isascii() or not name.isalnum():
        raise ValueError('A new simple run name is required')
    output = HERE / name
    output.mkdir(exist_ok=False)
    (output / 'tmp').mkdir()
    names = json.loads((HERE / 'SOURCE-FILES.json').read_text())
    paths = [HERE / name for name in names] + [HERE / 'run.py', HERE / 'SOURCE-FILES.json']
    if any(not path.resolve().is_relative_to(HERE) for path in paths):
        raise ValueError('Inputs must remain in the owned packet')
    before = {str(path.relative_to(HERE)): digest(path) for path in paths}
    dependency_paths = [NODE, DEPS / 'typescript/bin/tsc', DEPS / 'vitest/vitest.mjs',
                        DEPS / 'vite/package.json', DEPS / '@vitejs/plugin-react/package.json',
                        DEPS / 'react/package.json', DEPS / 'react-dom/package.json',
                        DEPS / 'jsdom/package.json', DEPS / '@tanstack/react-router/package.json']
    dependencies = {str(path): digest(path) for path in dependency_paths}
    for path in paths:
        target = output / 'inputs' / path.relative_to(HERE)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(path.read_bytes())
    env = {'PATH': str(NODE.parent) + ':/usr/bin:/bin:/usr/sbin:/sbin', 'LANG': 'en_US.UTF-8',
           'NODE_ENV': 'test', 'NO_COLOR': '1', 'TMPDIR': str(output / 'tmp')}
    commands = {
        'types': [str(NODE), str(DEPS / 'typescript/bin/tsc'), '--project', str(WEB / 'tsconfig.json')],
        'tests': [str(NODE), str(DEPS / 'vitest/vitest.mjs'), 'run', '--configLoader', 'runner',
                  '--config', str(WEB / 'vitest.config.mts'), '--root', str(WEB), '--reporter=verbose',
                  '--reporter=json', '--outputFile=' + str(output / 'vitest.json')],
    }
    codes, children = {}, []
    error = None
    try:
        for key, command in commands.items():
            with (output / (key + '.log')).open('x') as log:
                child = subprocess.Popen(command, cwd=WEB, env=env, stdout=log,
                                         stderr=subprocess.STDOUT, start_new_session=True)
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
                    children.append({'check': key, 'pid': child.pid, 'reaped': child.poll() is not None})
    except BaseException as exc:
        error = type(exc).__name__ + ': ' + str(exc)
    changes = [name for name, value in before.items() if digest(HERE / name) != value]
    dependency_changes = [name for name, value in dependencies.items() if digest(Path(name)) != value]
    result = {'commands': commands, 'exit_codes': codes, 'input_hashes': before, 'input_changes': changes,
              'dependency_hashes': dependencies, 'dependency_changes': dependency_changes,
              'children': children, 'run_error': error,
              'scope': 'Finite TypeScript/jsdom; synthetic fetch, no native/AT, API/DB or visual qualification'}
    (output / 'results.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'exit_codes': codes, 'input_changes': changes,
                      'dependency_changes': dependency_changes, 'run_error': error}))
    return int(bool(error or changes or dependency_changes or any(codes.values())))


if __name__ == '__main__':
    raise SystemExit(main())
