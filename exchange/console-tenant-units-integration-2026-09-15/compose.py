"""Compose accepted function deltas without replacing unrelated API bodies."""
import ast
import difflib
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
parents = {
    'exchange/dispatch-session-integration-2026-09-15/source-manifest.json':
        'b72e9e4e9f1c799b73aeb2c76fd93095fae0c3f7329efb028563895b0207df11',
    'exchange/holds-freeze-integration-2026-09-15/source-manifest.json':
        'a67da42b052d708127f7b3b6846604b81248b11411f7042677561179e5a17ef8',
    'exchange/restore-reach-tenant-unit-2026-09-15/v2/source-manifest-corrected.json':
        '6a52f776bd121a79138b1b70d27000bd05e21a86fab535db7f8807532948aac7',
}
reviews = {
    'exchange/holds-freeze-integration-2026-09-15/reviewer-one/REPORT.md':
        '555772855339af25a0eb0b56fd537e742d887250bead6e107a4bb44b9c178e38',
    'exchange/restore-reach-tenant-unit-2026-09-15/v2/reviewer-one/REPORT.md':
        '704d9c255e48f80a13acc815cdae4c0ccf2a0e43470e5d0caf436665cef7c4f7',
    'exchange/restore-reach-tenant-unit-2026-09-15/v2/reviewer-two/REPORT.md':
        '06f0c7152d1efe64781034ce0f18aec932b000cbb5fd8d5dc158bed624b149be',
}
for n, h in {**parents, **reviews}.items():
    assert sha(ROOT / n) == h, n
base, prior, restore = [json.loads((ROOT / n).read_text()) for n in parents]
api = 'packages/spine/api/console_api.py'
source = lambda m: (ROOT / m['files'][api]['candidate_path']).read_text()
original, joined, candidate = source(base), source(prior), source(restore)


def span(text, name):
    nodes = [n for n in ast.parse(text).body
             if isinstance(n, ast.FunctionDef) and n.name == name]
    assert len(nodes) == 1
    node = nodes[0]
    return (''.join(text.splitlines(True)[node.lineno - 1:node.end_lineno]),
            [ast.dump(d) for d in node.decorator_list])


reconstructed = original
for name in ('console_review_escalation_resolution', 'console_resolve_escalation'):
    old, decorators = span(original, name)
    new, new_decorators = span(candidate, name)
    assert decorators == new_decorators
    assert reconstructed.count(old) == joined.count(old) == 1
    reconstructed = reconstructed.replace(old, new, 1)
    joined = joined.replace(old, new, 1)
assert reconstructed == candidate
chosen = dict(prior['files'])
delta = restore['cumulative_targets']
assert len(delta) == 4 and api in delta
for name, entry in restore['files'].items():
    assert sha(ROOT / entry['candidate_path']) == entry['candidate_sha256'], name
    if name not in delta:
        assert entry['candidate_sha256'] == base['files'][name]['candidate_sha256'], name
    elif name != api:
        assert name not in prior['own_targets'], name
        chosen[name] = entry
output = HERE / 'files' / api
assert not output.exists()
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(joined)
chosen[api] = {'candidate_path': str(output.relative_to(ROOT)),
               'candidate_sha256': sha(output),
               'original_path': base['files'][api]['candidate_path'],
               'original_sha256': base['files'][api]['candidate_sha256']}
targets = sorted(set(prior['own_targets']) | set(delta))
assert len(targets) == 10 and len(chosen) == 64
compiled = 0
patch = []
for name, entry in chosen.items():
    p = ROOT / entry['candidate_path']
    assert sha(p) == entry['candidate_sha256'], name
    if p.suffix == '.py':
        compile(p.read_bytes(), name, 'exec')
        compiled += 1
for name in targets:
    old = (ROOT / base['files'][name]['candidate_path']).read_text() if name in base['files'] else ''
    new = (ROOT / chosen[name]['candidate_path']).read_text()
    patch.extend(difflib.unified_diff(old.splitlines(True), new.splitlines(True),
        fromfile='a/' + name if old else '/dev/null', tofile='b/' + name))
patch_path = HERE / 'candidate.patch'
manifest_path = HERE / 'source-manifest.json'
assert not patch_path.exists() and not manifest_path.exists()
patch_path.write_text(''.join(patch))
manifest_path.write_text(json.dumps({
    'status': 'Exact accepted-component composition; integration verification pending',
    'parents': parents, 'review_bindings': reviews, 'own_targets': targets,
    'files': dict(sorted(chosen.items())), 'selection_count': len(chosen),
    'patches': {'candidate.patch': sha(patch_path)},
    'composition': 'Two restore route bodies added to accepted Holds/Freeze; nine disjoint test targets.',
    'scope': 'Historical127 only; no unaccepted Quarantine-owner or classifier candidate, oracle or landing.',
}, indent=2) + '\n')
print(json.dumps({'manifest': sha(manifest_path), 'api': sha(output),
                  'patch': sha(patch_path), 'sources': len(chosen), 'compiled': compiled}))
