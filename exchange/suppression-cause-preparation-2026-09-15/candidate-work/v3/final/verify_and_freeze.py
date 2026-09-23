"""Freeze only this reviewed-ready maker packet after finite checks."""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
FIRST = HERE.parent
V1 = HERE.parents[1]
V2 = V1 / 'v2'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert not (HERE / 'source-manifest.json').exists(), 'Never replace a frozen manifest'
assert not (HERE / 'freeze.json').exists(), 'Never replace a frozen record'
assert sha(V2 / 'source-manifest.json') == '00e91882db78962e1ad21f17b83dbfd5a58dd2282eeb928e5afba3bdeb03bfcf'
prior = json.loads((V2 / 'source-manifest.json').read_text())
prep = json.loads((HERE / 'preparation-inputs.json').read_text())
for name, value in prep['first_attempt'].items():
    assert sha(FIRST / name) == value, name
for path, value in prior['read_only_originals_reverified'].items():
    assert sha(Path(path)) == value, path
for who, expected in [('one', 'b758a3f5e859aa09ac0e2cce85963719c50d6320290a9a3878027712307871cc'),
                      ('two', '26eee841ca3559372265f0008a04775af54377580f176b60ebf9e8ad70a5f7d1')]:
    assert sha(V2 / f'reviewer-{who}/independent-review.md') == expected
files = {}
changed = []
for rel, item in prior['candidate_files'].items():
    assert sha(V2 / 'files' / rel) == item['sha256'], rel
    final = sha(HERE / 'files' / rel)
    if final != item['sha256']:
        changed.append(rel)
    files[rel] = {'sha256': final, 'v2_sha256': item['sha256'],
                  'v1_sha256': item['v1_sha256'], 'baseline_sha256': item['baseline_sha256']}
    if item['baseline_sha256'] is not None:
        assert sha(HERE / 'baseline' / rel) == item['baseline_sha256']
assert changed == ['packages/spine/console/notice_read.py']
def outside_query(path):
    tree = ast.parse(path.read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == '_DELIVERIES' for t in node.targets):
            node.value = ast.Constant(value='SQL EXCLUDED FROM AST COMPARISON')
    return ast.dump(tree, include_attributes=False)
assert outside_query(HERE / 'files' / changed[0]) == outside_query(V2 / 'files' / changed[0])
verification = {'only_changed_target': changed[0], 'other6_targets_identical_v2': True,
    'python_AST_outside_DELIVERIES_identical': True, 'reconstruction': {}}
for mode, patch_name in [('cumulative', 'candidate.patch'), ('narrow', 'needed-grains-only.patch')]:
    dest = HERE / 'reconstruction' / mode
    assert not dest.exists(), 'Preserve prior reconstruction'
    dest.mkdir(parents=True)
    for rel, item in files.items():
        source = V2 / 'files' / rel if mode == 'narrow' else HERE / 'baseline' / rel
        if not source.exists():
            assert mode == 'cumulative' and item['baseline_sha256'] is None
            continue
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    proc = subprocess.run(['patch', '-p1', '--batch', '-i', str(HERE / patch_name)],
                          cwd=dest, text=True, capture_output=True)
    (HERE / f'patch-{mode}.txt').write_text(proc.stdout + proc.stderr)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert all(sha(dest / rel) == item['sha256'] for rel, item in files.items())
    verification['reconstruction'][mode] = {'all7_equal': True, 'patch_sha256': sha(HERE / patch_name)}

semantic = json.loads((HERE / 'semantic-01-bindings.json').read_text())
assert (semantic['methods'], semantic['errors'], semantic['failures']) == (12, 0, 0)
performance = json.loads((HERE / 'performance-results.json').read_text())
assert performance['completed'] is True and len(performance['profiles']) == 8
assert len(performance['functional']) == 5
for profile in performance['profiles']:
    assert profile['v1_v2_v3_equal_baseline_counts_conserved']
    assert all(len(times) == 4 for times in profile['samples'].values())
    for plan in profile['plan_summaries']:
        if plan['mode'] == 'v3':
            assert not plan['regression_failures'], plan
inputs = {}
for mapping in (semantic['imports_and_inputs'], performance['input_hashes']):
    for path, value in mapping.items():
        assert path not in inputs or inputs[path] == value
        assert sha(Path(path)) == value, path
        inputs[path] = value
verification['actual_input_hashes_reverified'] = len(inputs)
(HERE / 'verification.json').write_text(json.dumps(verification, indent=2) + '\n')
plans = [plan['file'] for profile in performance['profiles'] for plan in profile['plan_summaries']]
first = json.loads((FIRST / 'performance-results.json').read_text())
first_plans = [plan['file'] for profile in first['profiles'] for plan in profile['plan_summaries']]
proofs = ['README.md', 'prepare.py', 'preparation-inputs.json', 'run_pg.py', 'performance_probe.py',
    'verify_and_freeze.py', 'semantic-01.txt', 'semantic-01-bindings.json', 'performance-probe.txt',
    'performance-results.json', 'verification.json', 'patch-cumulative.txt', 'patch-narrow.txt', *plans]
manifest = {
    'status': 'T0 off-cliff exchange-only v3 final formulation; maker evidence, independent reviews pending; no enactment',
    'candidate_patch_sha256': sha(HERE / 'candidate.patch'),
    'needed_grains_delta_sha256': sha(HERE / 'needed-grains-only.patch'),
    'candidate_files': files, 'read_only_originals_reverified': prior['read_only_originals_reverified'],
    'context_lifecycle': prior['context_lifecycle'],
    'predecessors': {'v1_patch': sha(V1 / 'candidate.patch'), 'v2_patch': sha(V2 / 'candidate.patch'),
        'v2_manifest': sha(V2 / 'source-manifest.json'),
        'v2_reviews': {f'reviewer-{who}': sha(V2 / f'reviewer-{who}/independent-review.md') for who in ('one', 'two')},
        'first_v3_failed_attempt': prep['first_attempt'],
        'first_v3_attempt_note_sha256': sha(FIRST / 'ATTEMPT-NOTE.md'),
        'first_v3_plans': {name: sha(FIRST / name) for name in first_plans}},
    'pg': {k: semantic[k] for k in ('methods', 'errors', 'failures', 'python', 'image', 'worker', 'port', 'applied_migration_count', 'cleanup')},
    'performance': {'measurement': performance['measurement'], 'settings': performance['settings'],
        'profiles': [{k: profile[k] for k in ('name', 'deliveries', 'suppressed', 'history_records', 'medians', 'v1_v2_v3_equal_baseline_counts_conserved')} for profile in performance['profiles']],
        'functional_controls': performance['functional'], 'plan_count': len(plans), 'cleanup': performance['cleanup']},
    'ui_copy': {'six_nonreader_targets_identical': True, 'new_copy': False,
        'evidence': 'No UI/TS rerun for this query-only change; v1 maker209 and root separate251 composition are not new v3 executions.',
        'v1_copy_classification': sha(V1 / 'COPY-CLASSIFICATION.md'),
        'v1_web_capture': sha(V1 / 'web-final.txt')},
    'actual_runtime_input_hashes': inputs, 'verification': verification,
    'proof': {name: sha(HERE / name) for name in proofs},
    'limits': ['Sparse profiles still scan history to match needed grains; no new index or history-independent bound.',
        'Synthetic local rotated timings are not a production SLO or concurrency/deployment qualification.',
        'The first v3 dense regression and v2 refusal are preserved, not recast as acceptances.',
        'No schema/index/policy/privilege, public wire/copy, failed-did_not_go semantics, product/canon/Git or reserved action changed.',
        'No full oracle, provider call, protected/parked resource or independent review was performed.'],
}
(HERE / 'source-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
freeze = {'status': manifest['status'], 'source-manifest.json': sha(HERE / 'source-manifest.json'),
    'candidate.patch': sha(HERE / 'candidate.patch'), 'needed-grains-only.patch': sha(HERE / 'needed-grains-only.patch'),
    'README.md': sha(HERE / 'README.md'), 'candidate_files': {name: item['sha256'] for name, item in files.items()}}
(HERE / 'freeze.json').write_text(json.dumps(freeze, indent=2) + '\n')
print(json.dumps({'manifest': sha(HERE / 'source-manifest.json'), 'freeze': sha(HERE / 'freeze.json'),
                  'patch': sha(HERE / 'candidate.patch'), 'delta': sha(HERE / 'needed-grains-only.patch')}, indent=2))
