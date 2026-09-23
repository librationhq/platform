"""Freeze the finite failure correction without touching its measured originals."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sha = lambda value: hashlib.sha256(value).hexdigest()
bindings = json.loads((HERE / 'input-bindings.json').read_text())
own = [
    'packages/spine/console/notice_read.py',
    'packages/spine/tests/test_console_notices.py',
    'packages/spine/tests/test_suppression_causes.py',
    'packages/spine/tests/test_delivery_failure_honesty.py',
    'web/src/console/CaseRoom.tsx', 'web/src/console/noticeReview.ts',
    'web/src/console/lexicon.ts', 'web/src/console/CaseRoom.test.tsx',
    'web/src/console/SuppressionCauses.test.tsx', 'web/src/console/DeliveryFailure.test.tsx',
]
names = list(bindings['files']) + [n for n in own if n not in bindings['files']]
records, original, before, after = {}, {}, {}, {}
for name in names:
    item = bindings['files'].get(name)
    actual = ROOT / name
    original[name] = actual.read_bytes() if actual.exists() else None
    expected = item['actual_original_sha256'] if item else None
    assert (sha(original[name]) if original[name] is not None else None) == expected, name
    before[name] = (ROOT / item['source_path']).read_bytes() if item else None
    if item:
        assert sha(before[name]) == item['source_sha256'], name
    after[name] = (HERE / 'candidate' / name).read_bytes()
    if name not in own:
        assert after[name] == before[name], name
    records[name] = {'actual_original_sha256': expected,
                     'predecessor_path': item['source_path'] if item else None,
                     'predecessor_sha256': sha(before[name]) if before[name] is not None else None,
                     'candidate_sha256': sha(after[name]),
                     'role': 'own failure correction' if name in own else 'unchanged dependency'}

query_manifest = ROOT / bindings['query_manifest_path']
assert sha(query_manifest.read_bytes()) == bindings['query_manifest_sha256']
client_manifest = ROOT / 'exchange/suppression-cause-preparation-2026-09-15/composed-client/source-manifest.json'
assert sha(client_manifest.read_bytes()) == bindings['client_manifest_sha256']

def reader_without_classification(data):
    tree = ast.parse(data)
    if isinstance(tree.body[0], ast.Expr) and isinstance(tree.body[0].value, ast.Constant):
        tree.body.pop(0)
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == '_DID_NOT_GO' for t in node.targets):
            node.value = ast.Constant(value='classification sentinel')
    return ast.dump(tree, include_attributes=False)

reader = 'packages/spine/console/notice_read.py'
assert reader_without_classification(before[reader]) == reader_without_classification(after[reader])
pg = json.loads((HERE / 'pg-candidate-bindings.json').read_text())
assert (pg['methods'], pg['errors'], pg['failures'], pg['cleanup']) == (33, 0, 0, 'owned container absent')
for name, digest in pg['imports_and_inputs'].items():
    assert sha(Path(name).read_bytes()) == digest, name
assert 'Tests  263 passed (263)' in (HERE / 'client-regression.txt').read_text()
assert (HERE / 'types-final.txt').read_bytes() == b''

def preserve(name, data):
    target = HERE / name
    if target.exists():
        assert target.read_bytes() == data, name
    else:
        target.write_bytes(data)

patches = {}
for filename, targets, base in [('own-delta.patch', own, before),
                                 ('candidate.patch', names, original)]:
    patch = ''.join(''.join(difflib.unified_diff(
        (base[n] or b'').decode().splitlines(True), after[n].decode().splitlines(True),
        fromfile='a/' + n if base[n] is not None else '/dev/null', tofile='b/' + n))
        for n in targets).encode()
    with tempfile.TemporaryDirectory(prefix='libration-failure-freeze-') as temporary:
        directory = Path(temporary)
        for name in targets:
            if base[name] is not None:
                path = directory / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(base[name])
        result = subprocess.run(['/usr/bin/patch', '-p1', '--batch', '--fuzz=0'],
                                cwd=directory, input=patch, capture_output=True)
        output = result.stdout.decode() + result.stderr.decode()
        assert result.returncode == 0 and 'offset' not in output and 'fuzz' not in output, output
        for name in targets:
            assert (directory / name).read_bytes() == after[name], name
    preserve(filename, patch)
    patches[filename] = {'sha256': sha(patch), 'changed_targets': sum(after[n] != base[n] for n in targets)}

evidence = ['README.md', 'freeze.py', 'run_pg.py', 'input-bindings.json',
            'classification-only.patch', 'query-composition.json',
            'client-baseline.txt', 'client-candidate.txt', 'client-regression.txt',
            'initial-types.txt', 'types-final.txt', 'pg-baseline.txt',
            'pg-baseline-bindings.json', 'pg-candidate.txt', 'pg-candidate-bindings.json',
            'probe-history/DeliveryFailure.initial.test.tsx',
            'baseline/packages/spine/console/notice_read.py',
            'baseline/packages/spine/tests/test_console_notices.py',
            'baseline/packages/spine/tests/test_suppression_causes.py',
            'history/pre-query-composition-notice_read.py', 'history/input-bindings-v2.json',
            'candidate/web/tsconfig.json', 'candidate/web/vitest.config.mjs',
            'candidate/web/vitest.failure.config.mjs']
manifest = {'status': 'frozen exchange candidate; two independent reviews and native composition owed',
            'submitted_files': records, 'own_targets': own, 'patches': patches,
            'dependencies': {'query_manifest_path': bindings['query_manifest_path'],
                             'query_manifest_sha256': bindings['query_manifest_sha256'],
                             'client_manifest_sha256': bindings['client_manifest_sha256']},
            'verification': {'pg_methods': 33, 'pg_errors': 0, 'pg_failures': 0,
                             'client_cases': 263, 'client_files': 9, 'strict_types_exit': 0,
                             'reader_AST_only_classification_and_docs': True,
                             'actual_pg_inputs_reverified': len(pg['imports_and_inputs']),
                             'native_composition': 'not run'},
            'evidence': {n: sha((HERE / n).read_bytes()) for n in evidence}}
data = (json.dumps(manifest, indent=2) + '\n').encode()
preserve('source-manifest.json', data)
print(json.dumps({'sources': len(names), 'own_targets': len(own), 'manifest_sha256': sha(data),
                  'reader_sha256': sha(after[reader]), 'patches': patches}, indent=2))
