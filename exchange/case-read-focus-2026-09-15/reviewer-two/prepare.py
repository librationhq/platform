"""Finite independent reconstruction; no maker scripts, Git, or product writes."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
PACKET = HERE.parent
ROOT = PACKET.parents[1]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
m = json.loads((PACKET / 'source-manifest.json').read_text())
assert sha(PACKET / 'source-manifest.json') == '6dfc13885d2c01e6457a41f26afe3b6bbcf74687715214b90e9165d9ed6c7328'
sources = {}
for target, e in m['submitted_files'].items():
    assert not Path(target).is_absolute() and '..' not in Path(target).parts
    for key, hashkey in [('candidate_path', 'candidate_sha256'), ('predecessor_path', 'predecessor_sha256')]:
        if e[key] is None:
            continue
        path = Path(e[key])
        assert not path.is_absolute() and '..' not in path.parts and path.parts[0] == 'exchange'
        assert sha(ROOT / path) == e[hashkey], path
        sources[str(path)] = e[hashkey]
    if e['actual_original_sha256'] is not None:
        assert sha(ROOT / target) == e['actual_original_sha256'], target
        sources[target] = e['actual_original_sha256']
results = {}
for patchname, mode in [('own-delta.patch', 'delta'), ('candidate.patch', 'cumulative')]:
    area = HERE / ('reconstruct-' + mode)
    assert not area.exists(), 'Preserve any earlier reconstruction'
    area.mkdir()
    for target, e in m['submitted_files'].items():
        base = (ROOT / e['predecessor_path'] if e['predecessor_path'] else None) if mode == 'delta' else (ROOT / target if e['actual_original_sha256'] else None)
        if base:
            out = area / target
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(base, out)
    assert sha(PACKET / patchname) == m['patches'][patchname]
    proc = subprocess.run(['patch', '--batch', '--fuzz=0', '-p1', '-i', str(PACKET / patchname)], cwd=area, capture_output=True, text=True)
    assert proc.returncode == 0 and 'offset' not in proc.stdout.lower() and 'fuzz' not in proc.stdout.lower(), proc
    for target, e in m['submitted_files'].items():
        assert sha(area / target) == e['candidate_sha256'], target
    results[patchname] = {'sha256': sha(PACKET / patchname), 'matched_targets': len(m['submitted_files']), 'output': proc.stdout}

runtime = HERE / 'runtime'
assert not runtime.exists()
for target, e in m['submitted_files'].items():
    if target.startswith('web/'):
        out = runtime / target
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / e['candidate_path'], out)
(runtime / 'web' / 'node_modules').symlink_to(ROOT / 'web' / 'node_modules', target_is_directory=True)
tsconfig = PACKET / 'candidate/web/tsconfig.json'
shutil.copyfile(tsconfig, runtime / 'web/tsconfig.json')
sources[str(tsconfig.relative_to(ROOT))] = sha(tsconfig)
shutil.copyfile(HERE / 'IndependentCaseReadFocus.test.tsx', runtime / 'web/src/console/IndependentCaseReadFocus.test.tsx')
config = '\n'.join([
    'import {defineConfig} from ' + json.dumps(str(ROOT / 'web/node_modules/vitest/dist/config.js')),
    'import react from ' + json.dumps(str(ROOT / 'web/node_modules/@vitejs/plugin-react/dist/index.js')),
    'export default defineConfig({root:' + json.dumps(str(runtime / 'web')) + ',cacheDir:' + json.dumps(str(HERE / 'cache')) + ',plugins:[react()],test:{environment:"jsdom",globals:true,css:true,include:["src/console/IndependentCaseReadFocus.test.tsx","src/console/CaseReadFocus.test.tsx"],reporters:["verbose"]}})',
])
(HERE / 'vitest.config.mjs').write_text(config + '\n')
(HERE / 'source-checks.json').write_text(json.dumps({'manifest_sha256':sha(PACKET / 'source-manifest.json'), 'candidate_count':len(m['submitted_files']), 'sources':sources, 'reconstructions':results, 'strict_config_sha256':sha(tsconfig)}, indent=2) + '\n')
print('All60 exact candidate targets, inherited originals and both zero-fuzz reconstructions matched. Owned56-source UI runtime ready.')
