"""Compose finite, frozen client candidates without changing their sources."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ROW = ROOT / 'exchange/console-row-validation-2026-09-15'
OLD = ROOT / 'exchange/quarantine-row-composition-2026-09-15'
V1 = ROOT / 'exchange/quarantine-review-binding-2026-09-15/client-candidate'
V2 = ROOT / 'exchange/quarantine-review-binding-2026-09-15/client-v2'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

parents = {
    ROW: 'a28e6559b2592fc0897d4c6db79668a8aca0518c1f62cafade00b83e9fc9f882',
    OLD: '8c9503f4ad8c7fcc50fa57091b530d3e18ad3403159c2a1682323c83a4da1f02',
    V1: '434ff1e1b94033450bb2d2bff30d3acb86f4f99ec67fda901bdefe9e40a3ae46',
    V2: 'ce1732a6f8002d351c5474e98ab3a69b2b52a7bd6128826735ed7ef3a94a7ac1',
}
for directory, digest in parents.items():
    assert sha(directory / 'source-manifest.json') == digest
row = json.loads((ROW / 'source-manifest.json').read_text())
old = json.loads((OLD / 'source-manifest.json').read_text())
v1 = json.loads((V1 / 'source-manifest.json').read_text())
v2 = json.loads((V2 / 'source-manifest.json').read_text())
own = list(dict.fromkeys(v1['delta_files'] + v2['v2_changed_files']))
assert not set(own) & set(row['own_targets'])
selected = {n: ROW for n in row['submitted_files']}
selected.update({n: V2 for n in own})
assert len(selected) == 70


def preserve(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        assert path.read_bytes() == body, path
    else:
        path.write_bytes(body)


files = {}
for name, directory in selected.items():
    source = directory / 'candidate' / name
    item = row['submitted_files'][name] if directory == ROW else v2['files'][name]
    assert sha(source) == item['candidate_sha256'], name
    actual = ROOT / name
    assert (sha(actual) if actual.exists() else None) == item['actual_original_sha256'], name
    preserve(HERE / 'candidate' / name, source.read_bytes())
    files[name] = {'source_path': str(source.relative_to(ROOT)),
                   'source_sha256': sha(source),
                   'actual_original_sha256': item['actual_original_sha256']}
    previous = OLD / 'candidate' / name
    if name not in v2['v2_changed_files']:
        assert sha(previous) == sha(source), name
inputs = {'manifests': {str((p / 'source-manifest.json').relative_to(ROOT)): h
                         for p, h in parents.items()},
          'composition_targets': own, 'files': files}
preserve(HERE / 'inputs.json', (json.dumps(inputs, indent=2) + '\n').encode())
config = (OLD / 'candidate/web/vitest.config.mjs').read_text()
config = config.replace("include:[\n", "include:[\n  'src/console/QuarantineGeneration.test.tsx',\n")
preserve(HERE / 'candidate/web/vitest.config.mjs', config.encode())
preserve(HERE / 'candidate/web/tsconfig.json', (OLD / 'candidate/web/tsconfig.json').read_bytes())
modules = HERE / 'candidate/web/node_modules'
if not modules.exists():
    modules.symlink_to(ROOT / 'web/node_modules', target_is_directory=True)
assert modules.resolve() == (ROOT / 'web/node_modules').resolve()
print(json.dumps({'targets': len(files), 'client': sum(n.startswith('web/') for n in files),
                  'composition_targets': own}, indent=2))
