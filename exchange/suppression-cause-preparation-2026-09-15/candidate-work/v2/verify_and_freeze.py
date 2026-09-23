"""Reconstruct only finite disposable copies, then freeze v2 evidence."""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
V1 = HERE.parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
prior = json.loads((V1 / 'source-manifest.json').read_text())
if (HERE / 'source-manifest.json').exists() or (HERE / 'freeze.json').exists():
    raise RuntimeError('Manifest already frozen; preserve it')
# Explicit expected value; never derive the expected identity from the file.
assert sha(V1 / 'source-manifest.json') == 'bf48a0c324f941c625232e9f951e20b1d6e56d77d6e103e31cfc3cee59f8871a'
assert sha(V1 / 'candidate.patch') == '51e51368f8f1fe7b2d3be78e4aba0d8ce5e41f8dec745be949580bb46a18c768'
assert sha(V1 / 'freeze.json') == 'b43ac86f498ec85373f170cd9bdf55f6d7586a26feb11c2e42f19d2f93338a46'
assert sha(V1 / 'web-final.txt') == prior['proof']['web-final.txt']
assert sha(V1 / 'COPY-CLASSIFICATION.md') == 'd14695c6818170a70bc698f68b786d26eebae3e765837cc3521c2720891f3d03'
files = {}
changed = []
for rel, item in prior['candidate_files'].items():
    assert sha(V1 / 'files' / rel) == item['sha256'], rel
    if item['baseline_sha256'] is not None:
        assert sha(HERE / 'baseline' / rel) == item['baseline_sha256'], rel
    actual = sha(HERE / 'files' / rel)
    if actual != item['sha256']:
        changed.append(rel)
    files[rel] = {'sha256': actual, 'v1_sha256': item['sha256'],
                  'baseline_sha256': item['baseline_sha256']}
assert changed == ['packages/spine/console/notice_read.py']

def non_query_ast(path):
    tree = ast.parse(path.read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == '_DELIVERIES' for t in node.targets):
            node.value = ast.Constant(value='QUERY REMOVED FOR COMPARISON')
    return ast.dump(tree, include_attributes=False)

reader_rel = 'packages/spine/console/notice_read.py'
assert non_query_ast(V1 / 'files' / reader_rel) == non_query_ast(HERE / 'files' / reader_rel)
verification = {'only_product_change': reader_rel,
                'python_AST_identical_except_DELIVERIES_literal': True,
                'unchanged_six_targets': [p for p in files if p not in changed],
                'reconstructions': {}}
for mode, patch_name in [('cumulative', 'candidate.patch'), ('narrow', 'performance-only.patch')]:
    target = HERE / 'reconstruction' / mode
    if target.exists():
        raise RuntimeError('Reconstruction evidence already exists')
    target.mkdir(parents=True)
    for rel, item in prior['candidate_files'].items():
        source = V1 / 'files' / rel if mode == 'narrow' else HERE / 'baseline' / rel
        if not source.exists():
            assert item['baseline_sha256'] is None and mode == 'cumulative'
            continue
        out = target / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, out)
    patch = subprocess.run(['patch', '-p1', '--batch', '-i', str(HERE / patch_name)],
                           cwd=target, capture_output=True, text=True)
    (HERE / ('patch-' + mode + '.txt')).write_text(patch.stdout + patch.stderr)
    assert patch.returncode == 0, patch.stdout + patch.stderr
    assert all(sha(target / rel) == item['sha256'] for rel, item in files.items())
    verification['reconstructions'][mode] = {'patch_sha256': sha(HERE / patch_name),
        'exit': patch.returncode, 'all7_equal_candidate': True, 'scope': 'finite disposable exchange copies only'}

pg = json.loads((HERE / 'pg-candidate-01-bindings.json').read_text())
assert (pg['methods'], pg['errors'], pg['failures']) == (28, 0, 0)
performance = json.loads((HERE / 'performance-results.json').read_text())
assert performance['completed'] is True
assert [p['rows'] for p in performance['profiles']] == [250, 500, 1000, 2000, 4000]
assert all(p['identical_v1_v2_results_and_baseline_counts'] for p in performance['profiles'])
all_input_hashes = {**pg['imports_and_inputs'], **performance['input_hashes']}
for path, expected in all_input_hashes.items():
    assert sha(Path(path)) == expected, path
for path, expected in prior['read_only_originals_reverified'].items():
    assert sha(Path(path)) == expected, path
assert sha(Path(prior['context_lifecycle']['path'])) == prior['context_lifecycle']['sha256']
verification['actual_import_and_schema_inputs_unchanged'] = len(all_input_hashes)
(HERE / 'verification.json').write_text(json.dumps(verification, indent=2) + '\n')

evidence_names = ['preparation-inputs.json', 'prepare.py', 'run_pg.py', 'performance_probe.py',
    'verify_and_freeze.py', 'pg-candidate-01.txt', 'pg-candidate-01-bindings.json',
    'performance-probe.txt', 'performance-results.json', 'verification.json',
    'patch-cumulative.txt', 'patch-narrow.txt', 'README.md']
evidence_names += [f'plan-{mode}-{n}.json' for mode in ('baseline', 'v1', 'v2') for n in (250, 500, 1000, 2000, 4000)]
manifest = {
    'status': 'T0 off-cliff exchange-only v2 performance successor; maker evidence; independent rechecks required; no enactment',
    'predecessor': {'status': 'v1 refused by independent reviewer-two for quadratic query growth; preserved unchanged',
        'candidate_patch_sha256': sha(V1 / 'candidate.patch'),
        'source_manifest_sha256': sha(V1 / 'source-manifest.json'),
        'freeze_sha256': sha(V1 / 'freeze.json'),
        'reviewer_two_results_sha256': sha(V1 / 'reviewer-two/pg-results.json')},
    'patch_sha256': sha(HERE / 'candidate.patch'),
    'performance_delta_sha256': sha(HERE / 'performance-only.patch'),
    'candidate_files': files,
    'read_only_originals_reverified': prior['read_only_originals_reverified'],
    'context_lifecycle': prior['context_lifecycle'],
    'pg': {k: pg[k] for k in ('python', 'image', 'worker', 'port', 'applied_migration_count', 'methods', 'errors', 'failures', 'cleanup')},
    'pg_scope': '12 unchanged cause methods plus16 maintained notice-read; only reader and frozen31 lifecycle overlay, not full31 runtime',
    'performance': {'profiles': performance['profiles'], 'functional': performance['functional'],
        'measurement': performance['measurement'], 'settings': performance['settings'], 'cleanup': performance['cleanup']},
    'web': {**prior['web'], 'evidence_status': 'v1 maker evidence carried forward on six byte-identical targets and verified dependencies; not rerun for v2',
        'capture': '../web-final.txt', 'capture_sha256': sha(V1 / 'web-final.txt')},
    'copy': {'changed_in_v2': False, 'classification_path': '../COPY-CLASSIFICATION.md',
             'classification_sha256': sha(V1 / 'COPY-CLASSIFICATION.md'),
             'limit': 'No new copy or change to initial D10 enactment/dependent authority.'},
    'verification': verification,
    'actual_runtime_input_hashes': all_input_hashes,
    'proof': {name: sha(HERE / name) for name in evidence_names},
    'limits': ['No production SLO or worst-case upper bound inferred from finite fictional curve.',
               'No full oracle, browser, provider, clinical, role-grant, or whole-platform acceptance.',
               'Existing failed/did_not_go semantic debt remains; suppression copy/parser contracts unchanged.',
               'No product/canon/Git/parked/protected source edits or actions.'],
}
(HERE / 'source-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
freeze = {'status': manifest['status'], 'source-manifest.json': sha(HERE / 'source-manifest.json'),
          'candidate.patch': sha(HERE / 'candidate.patch'),
          'performance-only.patch': sha(HERE / 'performance-only.patch'),
          'README.md': sha(HERE / 'README.md'),
          'verification.json': sha(HERE / 'verification.json'),
          'candidate_files': {name: item['sha256'] for name, item in files.items()}}
(HERE / 'freeze.json').write_text(json.dumps(freeze, indent=2) + '\n')
print(json.dumps({'manifest': sha(HERE / 'source-manifest.json'), 'freeze': sha(HERE / 'freeze.json'),
                  'candidate_patch': sha(HERE / 'candidate.patch'),
                  'performance_delta': sha(HERE / 'performance-only.patch')}, indent=2))
