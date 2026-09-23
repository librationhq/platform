"""Finite frozen-input verification and disposable reconstruction; no product writes."""
import ast
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACKET = HERE.parent
ROOT = HERE.parents[3]
EXPECTED = {
    'README.md': '23bbfc7ceb910a1158a73f4940e9ec1b36406944be8d4516307de4d0519b0561',
    'source-manifest.json': '6e0fd6df0c60e27c4ef85924f763e0adac647de2462724bc82c4372bec120569',
    'own-delta.patch': '4a5b29576b8dda8ef2d3fcde963243f79efb731568d64c49b300e1f2dbc63ee2',
    'candidate.patch': 'b810bce609cbe957ca774bff945123ed67579ae2f80ba20605f282e88452b70c',
}
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def allowed(name):
    p = Path(name)
    assert not p.is_absolute() and '..' not in p.parts
    assert not any(x in name.lower() for x in ('vault', 'dossier', 'founder-lane', 'sealed-lane', 'answers', '.env', 'sheets/'))
    return p
for name, sha in EXPECTED.items():
    assert digest(PACKET/name) == sha, name
manifest = json.loads((PACKET/'source-manifest.json').read_text())
entries = manifest['submitted_files']
assert len(entries) == 58
for directory in ('own-reconstruction', 'cumulative-reconstruction', 'runtime'):
    assert not (HERE/directory).exists(), directory
    (HERE/directory).mkdir()
bindings = {}
for name, item in entries.items():
    rel = allowed(name)
    assert name.startswith(('packages/spine/', 'web/'))
    candidate = PACKET/'candidate'/rel
    assert digest(candidate) == item['candidate_sha256'], name
    original = ROOT/rel
    if item['actual_original_sha256'] is None:
        assert not original.exists(), name
    else:
        assert digest(original) == item['actual_original_sha256'], name
    predecessor = ROOT/allowed(item['predecessor_path']) if item['predecessor_path'] else None
    if predecessor:
        assert digest(predecessor) == item['predecessor_sha256'], name
    for directory, source in (('own-reconstruction', predecessor), ('cumulative-reconstruction', original if item['actual_original_sha256'] else None), ('runtime', candidate)):
        destination = HERE/directory/rel
        destination.parent.mkdir(parents=True, exist_ok=True)
        if source:
            shutil.copyfile(source, destination)
    bindings[name] = {'candidate': digest(candidate), 'original': item['actual_original_sha256'], 'predecessor': item['predecessor_sha256']}

patch_counts = {}
for directory, patch in (('own-reconstruction', 'own-delta.patch'), ('cumulative-reconstruction', 'candidate.patch')):
    result = subprocess.run(['patch', '-p1', '--batch', '--forward', '--fuzz=0', '-i', str(PACKET/patch)], cwd=HERE/directory, capture_output=True, text=True)
    (HERE/(directory+'.log')).write_text(result.stdout+result.stderr)
    assert result.returncode == 0, result.stdout+result.stderr
    assert 'offset' not in result.stdout.lower() and 'fuzz' not in result.stdout.lower()
    paths = [line[6:] for line in (PACKET/patch).read_text().splitlines() if line.startswith('+++ b/')]
    assert len(set(paths)) == len(paths)
    assert all(path in entries for path in paths)
    for name, item in entries.items():
        assert digest(HERE/directory/name) == item['candidate_sha256'], (directory, name)
    patch_counts[patch] = len(paths)
assert patch_counts == {'own-delta.patch': 10, 'candidate.patch': 54}

reader_name = 'packages/spine/console/notice_read.py'
before = ast.parse((ROOT/entries[reader_name]['predecessor_path']).read_text())
after = ast.parse((PACKET/'candidate'/reader_name).read_text())
def assignment(tree, name):
    return next(node for node in tree.body if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets))
query_equal = ast.dump(assignment(before, '_DELIVERIES'), include_attributes=False) == ast.dump(assignment(after, '_DELIVERIES'), include_attributes=False)
assert query_equal
def classifier(tree):
    selected = [assignment(tree, '_A_READ'), assignment(tree, '_DID_NOT_GO'), next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == '_classify')]
    ns = {}
    exec(compile(ast.Module(body=selected, type_ignores=[]), '<selected-frozen-classifier>', 'exec'), ns)
    return ns['_classify']
states = ['queued', 'sending', 'dispatched', 'gateway_accepted', 'carrier_delivered', 'confirmed_read', 'outcome_ambiguous', 'endpoint_suppressed', 'failed', 'FAILED', '', 'future_fate'] + [f'fictional-future-{i}' for i in range(256)]
old, new = classifier(before), classifier(after)
changed = {state: {'before': old(state), 'after': new(state)} for state in states if old(state) != new(state)}
assert changed == {'failed': {'before': ('did_not_go', False), 'after': ('presumed', False)}}
before.body[0] = after.body[0]
old_membership = assignment(before, '_DID_NOT_GO')
before.body[before.body.index(old_membership)] = assignment(after, '_DID_NOT_GO')
assert ast.dump(before, include_attributes=False) == ast.dump(after, include_attributes=False)

web = HERE/'runtime/web'
shutil.copyfile(PACKET/'candidate/web/tsconfig.json', web/'tsconfig.json')
(web/'node_modules').symlink_to(ROOT/'web/node_modules', target_is_directory=True)
(web/'vitest.reviewer.config.mjs').write_text("import {defineConfig} from 'vitest/config'\nexport default defineConfig({test:{environment:'jsdom',globals:true,include:['src/console/FailureReviewerOne.test.tsx']}})\n")
result = {'status': 'all finite source/hash/reconstruction checks passed', 'subject': EXPECTED, 'source_count': len(entries), 'patch_target_counts': patch_counts, 'query_ast_equal_to_authored_dependency': query_equal, 'runtime_ast_difference_only_module_docstring_and_DID_NOT_GO': True, 'classifier_states': len(states), 'classifier_differences': changed, 'bindings': bindings}
(HERE/'preparation-results.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps({key: value for key, value in result.items() if key != 'bindings'}, indent=2))
