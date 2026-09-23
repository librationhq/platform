from pathlib import Path
import hashlib, json, os, shutil, signal, subprocess, time
ROOT = Path('/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform')
BASE = ROOT / 'exchange/member-record-host-preparation-2026-09-15'
HERE = BASE / 'review-one'
WEB = HERE / 'web'
NODE = '/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node'
TOOLS = ROOT / 'web/node_modules'
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
assert digest(BASE / 'REVIEW-INPUTS.json') == '0b17c0aa653e831075d33b2b474c9622e7d5134b335077300850a05e4a6cb5e2'
manifest = json.loads((BASE / 'REVIEW-INPUTS.json').read_text())
bindings = {}
for rel, info in manifest.items():
    captured = ROOT / info['path']
    assert digest(captured) == info['sha256'], rel
    bindings[info['path']] = info['sha256']
    if rel.startswith('web/'):
        original = BASE / rel
        assert digest(original) == info['sha256'], rel
        bindings[str(original.relative_to(ROOT))] = info['sha256']
        target = HERE / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(captured, target)
dependencies = json.loads((BASE / 'candidate05/results.json').read_text())['dependency_hashes']
for path, expected in dependencies.items(): assert digest(Path(path)) == expected, path
shutil.copyfile(HERE / 'HostReviewOne.test.tsx', WEB / 'src/HostReviewOne.test.tsx')
config = (WEB / 'vitest.config.mts').read_text().replace("cacheDir: './.vite-record-host'", "cacheDir: './.vite-host-review-one'")
config = config.replace('include: [', 'include: ["src/HostReviewOne.test.tsx", ')
(WEB / 'vitest.config.mts').write_text(config)
link = WEB / 'node_modules'
if not link.exists(): link.symlink_to(TOOLS, target_is_directory=True)
commands = {
    'types': [NODE, str(TOOLS / 'typescript/bin/tsc'), '--project', str(WEB / 'tsconfig.json')],
    'tests': [NODE, str(TOOLS / 'vitest/vitest.mjs'), 'run', '--configLoader', 'runner', '--config', str(WEB / 'vitest.config.mts'), '--root', str(WEB), '--reporter=verbose', '--reporter=json', '--outputFile=' + str(HERE / 'vitest.json')],
}
results = {}
for label, command in commands.items():
    started = time.monotonic()
    with (HERE / (label + '.log')).open('xb') as out:
        child = subprocess.Popen(command, cwd=WEB, stdout=out, stderr=subprocess.STDOUT, start_new_session=True, env={'PATH': str(Path(NODE).parent) + ':/usr/bin:/bin', 'LANG': 'en_US.UTF-8', 'CI': '1'})
        timed_out = False
        try: code = child.wait(timeout=60)
        except subprocess.TimeoutExpired:
            timed_out = True; os.killpg(child.pid, signal.SIGTERM)
            try: code = child.wait(timeout=3)
            except subprocess.TimeoutExpired: os.killpg(child.pid, signal.SIGKILL); code = child.wait()
    results[label] = {'command': command, 'exit_code': code, 'seconds': time.monotonic() - started, 'timeout': timed_out, 'reaped': child.poll() is not None}
results.update({'input_bindings': bindings, 'input_changes': [p for p, sha in bindings.items() if digest(ROOT / p) != sha],
                'dependency_bindings': dependencies, 'dependency_changes': [p for p, sha in dependencies.items() if digest(Path(p)) != sha],
                'probe_sha256': digest(HERE / 'HostReviewOne.test.tsx'), 'runner_sha256': digest(HERE / 'run.py'),
                'scope': 'Cached Node TypeScript and Vitest/jsdom, fictional stub fetch only; no HTTP/API/DB/browser/server.'})
if (HERE / 'vitest.json').exists():
    raw = json.loads((HERE / 'vitest.json').read_text())
    results['vitest'] = {key: raw[key] for key in ['numTotalTests', 'numPassedTests', 'numFailedTests', 'numPendingTests', 'success']}
(HERE / 'RESULTS.json').write_text(json.dumps(results, indent=2) + '\n')
print(json.dumps({key: results[key] for key in ['types', 'tests', 'input_changes', 'dependency_changes', 'vitest']}, indent=2))
