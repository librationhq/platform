from pathlib import Path
import hashlib, json, os, shutil, signal, subprocess, time

ROOT = Path('/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform')
BASE = ROOT / 'exchange/member-own-record-foundation-2026-09-15/client'
HERE = BASE / 'review-two'
WEB = HERE / 'web'
NODE = '/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node'
TOOLS = ROOT / 'web/node_modules'
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
manifest = json.loads((BASE / 'sources.json').read_text())
bindings = {}
for rel, expected in manifest['source_inputs'].items():
    original, captured = BASE / 'web' / rel, BASE / 'candidate03/inputs' / rel
    assert digest(original) == digest(captured) == expected, rel
    target = WEB / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(captured, target)
    bindings[str(original.relative_to(ROOT))] = expected
references = {}
for rel, expected in manifest['references'].items():
    actual = digest(ROOT / rel)
    references[rel] = {'expected': expected, 'actual': actual, 'matches': actual == expected}
    if not rel.endswith('/backend/README.md'): assert actual == expected, rel
for path, expected in manifest['tools'].items(): assert digest(Path(path)) == expected, path
shutil.copyfile(HERE / 'probes.test.ts', WEB / 'src/probes.test.ts')
config = json.loads((WEB / 'tsconfig.json').read_text())
config['include'].append('src/probes.test.ts')
(WEB / 'tsconfig.json').write_text(json.dumps(config, indent=2) + '\n')
(WEB / 'vitest.config.mts').write_text("export default { cacheDir: './.vite-review-two', test: { environment: 'node', include: ['src/memberRecord.test.ts', 'src/probes.test.ts'], pool: 'threads', maxWorkers: 1, fileParallelism: false, testTimeout: 5000 } }\n")
link = WEB / 'node_modules'
if not link.exists(): link.symlink_to(TOOLS, target_is_directory=True)
commands = {
    'types': [NODE, str(TOOLS / 'typescript/bin/tsc'), '--project', str(WEB / 'tsconfig.json')],
    'tests': [NODE, str(TOOLS / 'vitest/vitest.mjs'), 'run', '--configLoader', 'runner', '--config', str(WEB / 'vitest.config.mts'), '--root', str(WEB), '--reporter=verbose', '--reporter=json', '--outputFile=' + str(HERE / 'vitest.json')],
}
results = {}
for label, command in commands.items():
    started = time.monotonic()
    with (HERE / (label + '.log')).open('wb') as out:
        child = subprocess.Popen(command, cwd=WEB, stdout=out, stderr=subprocess.STDOUT, start_new_session=True, env={'PATH': str(Path(NODE).parent) + ':/usr/bin:/bin', 'LANG': 'en_US.UTF-8', 'CI': '1'})
        timed_out = False
        try: code = child.wait(timeout=60)
        except subprocess.TimeoutExpired:
            timed_out = True; os.killpg(child.pid, signal.SIGTERM)
            try: code = child.wait(timeout=3)
            except subprocess.TimeoutExpired: os.killpg(child.pid, signal.SIGKILL); code = child.wait()
    results[label] = {'command': command, 'exit_code': code, 'seconds': time.monotonic() - started, 'timeout': timed_out}
changes = [rel for rel, expected in bindings.items() if digest(ROOT / rel) != expected]
results.update({'input_bindings': bindings, 'input_changes': changes, 'reference_bindings': references,
                'probe_sha256': digest(HERE / 'probes.test.ts'), 'runner_sha256': digest(HERE / 'run.py'),
                'scope': 'Cached Node TypeScript and Vitest, fictional stub fetch only; no HTTP/API/DB/browser/server.'})
if (HERE / 'vitest.json').exists():
    raw = json.loads((HERE / 'vitest.json').read_text())
    results['vitest'] = {key: raw[key] for key in ['numTotalTests', 'numPassedTests', 'numFailedTests', 'numPendingTests', 'success']}
(HERE / 'RESULTS.json').write_text(json.dumps(results, indent=2) + '\n')
print(json.dumps({key: results[key] for key in ['types', 'tests', 'input_changes', 'vitest']}, indent=2))
