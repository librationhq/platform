from pathlib import Path
import hashlib, json, os, shutil, signal, subprocess, time

ROOT = Path('/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform')
BASE = ROOT / 'exchange/member-report-layout-cure-2026-09-15'
HERE = BASE / 'review-two/predecessor'
WEB = HERE / 'web'
NODE = '/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node'
TOOLS = ROOT / 'web/node_modules'
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
manifest = json.loads((BASE / 'ORIGINAL-INPUTS.json').read_text())
bindings = {}
for rel, info in manifest.items():
    captured = ROOT / info['path']
    assert digest(captured) == info['sha256'], rel
    bindings[info['path']] = info['sha256']
    if rel.startswith('web/'):
        target = HERE / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(captured, target)
dependencies = json.loads((BASE / 'candidate05/results.json').read_text())['dependency_hashes']
for path, expected in dependencies.items(): assert digest(Path(path)) == expected, path
shutil.copyfile(HERE.parent / 'ReviewerPasswordsPredecessor.test.tsx', WEB / 'src/ReviewerLayout.test.tsx')
(WEB / 'src/reviewerCapturedCss.ts').write_text('export default ' + json.dumps((WEB / 'src/tokens.css').read_text()) + '\n')
config = (WEB / 'vitest.config.mts').read_text()
config = config.replace("cacheDir: './.vite-focus-cure'", "cacheDir: './.vite-review-two-predecessor'")
config = config.replace("include: ['src/*.test.ts', 'src/*.test.tsx']", "include: ['src/ReviewerLayout.test.tsx']")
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
changes = [rel for rel, expected in bindings.items() if digest(ROOT / rel) != expected]
results.update({'input_bindings': bindings, 'input_changes': changes, 'dependency_bindings': dependencies,
                'dependency_changes': [p for p, sha in dependencies.items() if digest(Path(p)) != sha],
                'probe_sha256': digest(HERE.parent / 'ReviewerPasswordsPredecessor.test.tsx'), 'runner_sha256': digest(HERE.parent / 'run-predecessor.py'),
                'scope': 'Cached Node TypeScript and Vitest/jsdom, fictional stub fetch only; no HTTP/API/DB/browser/server.'})
if (HERE / 'vitest.json').exists():
    raw = json.loads((HERE / 'vitest.json').read_text())
    results['vitest'] = {key: raw[key] for key in ['numTotalTests', 'numPassedTests', 'numFailedTests', 'numPendingTests', 'success']}
(HERE / 'RESULTS.json').write_text(json.dumps(results, indent=2) + '\n')
print(json.dumps({key: results[key] for key in ['types', 'tests', 'input_changes', 'dependency_changes', 'vitest']}, indent=2))
