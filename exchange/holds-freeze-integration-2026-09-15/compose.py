"""Join two independently reviewed function deltas over one exact parent."""
import ast
import difflib
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
parents = {
    'exchange/dispatch-session-integration-2026-09-15/source-manifest.json':
        'b72e9e4e9f1c799b73aeb2c76fd93095fae0c3f7329efb028563895b0207df11',
    'exchange/holds-tenant-unit-2026-09-15/v2/source-manifest.json':
        '0a9708b80be1fcf9f667dc9e24d3c17dbe4dcb99d9cc2fa3279a56a0e50dc054',
    'exchange/freeze-tenant-unit-2026-09-15/source-manifest.json':
        '44ee832286bb24b0c4c7243f926ecc4ca571da04d48001ebe85d59a50334361b',
}
loaded = []
for path, digest in parents.items():
    assert sha(ROOT / path) == digest, path
    loaded.append(json.loads((ROOT / path).read_text()))
base, holds, freeze = loaded
api = 'packages/spine/api/console_api.py'
original = (ROOT / base['files'][api]['candidate_path']).read_text()
joined = original
chosen = dict(base['files'])
targets = set()


def function_text(text, name):
    matches = [node for node in ast.parse(text).body
               if isinstance(node, ast.FunctionDef) and node.name == name]
    assert len(matches) == 1 and not matches[0].decorator_list
    node = matches[0]
    return ''.join(text.splitlines(True)[node.lineno - 1:node.end_lineno])


for packet, name, key in ((holds, '_holds_review_or_act', 'cumulative_targets'),
                          (freeze, '_move_switch', 'own_targets')):
    delta = packet[key]
    assert len(delta) == 4 and api in delta
    for target, entry in packet['files'].items():
        assert sha(ROOT / entry['candidate_path']) == entry['candidate_sha256'], target
        if target not in delta:
            assert entry['candidate_sha256'] == base['files'][target]['candidate_sha256'], target
    candidate = (ROOT / packet['files'][api]['candidate_path']).read_text()
    old = function_text(original, name)
    new = function_text(candidate, name)
    assert original.count(old) == joined.count(old) == 1
    assert original.replace(old, new, 1) == candidate, name
    joined = joined.replace(old, new, 1)
    for target in delta:
        if target != api:
            assert target not in targets, target
            chosen[target] = packet['files'][target]
        targets.add(target)

assert len(targets) == 7
output = HERE / 'files' / api
assert not output.exists()
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(joined)
chosen[api] = {'candidate_path': str(output.relative_to(ROOT)),
               'candidate_sha256': sha(output),
               'original_path': base['files'][api]['candidate_path'],
               'original_sha256': base['files'][api]['candidate_sha256']}
assert len(chosen) == 63
for target, entry in chosen.items():
    source = ROOT / entry['candidate_path']
    assert sha(source) == entry['candidate_sha256'], target
    if target.endswith('.py'):
        compile(source.read_bytes(), target, 'exec')
patch = []
for target in sorted(targets):
    old = (ROOT / base['files'][target]['candidate_path']).read_text() if target in base['files'] else ''
    new = (ROOT / chosen[target]['candidate_path']).read_text()
    patch.extend(difflib.unified_diff(old.splitlines(True), new.splitlines(True),
        fromfile='a/' + target if target in base['files'] else '/dev/null', tofile='b/' + target))
patch_path = HERE / 'candidate.patch'
manifest_path = HERE / 'source-manifest.json'
assert not patch_path.exists() and not manifest_path.exists()
patch_path.write_text(''.join(patch))
manifest_path.write_text(json.dumps({
    'status': 'Frozen exact composition of independently approved component deltas; integration verification pending',
    'parents': parents, 'own_targets': sorted(targets), 'files': dict(sorted(chosen.items())),
    'selection_count': len(chosen), 'patches': {'candidate.patch': sha(patch_path)},
    'composition': 'Only _holds_review_or_act and _move_switch substituted; six disjoint ordinary test targets selected.',
    'scope': 'Historical127 fictional schema only; no current migrations, full oracle or landing.',
}, indent=2) + '\n')
print(json.dumps({'manifest': sha(manifest_path), 'patch': sha(patch_path),
                  'api': sha(output), 'sources': len(chosen), 'python_compiled': 60,
                  'targets': len(targets)}))
