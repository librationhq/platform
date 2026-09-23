"""Freeze this review's finite evidence; never rewrite earlier captures."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert not (HERE / 'evidence-manifest.json').exists()
subject = json.loads((HERE / 'verification.json').read_text())
for name, digest in subject['subject'].items():
    assert sha(HERE.parent / name) == digest, name
for name, values in subject['sources'].items():
    assert sha(HERE.parent / 'files' / name) == values['sha256'], name
    assert sha(HERE / 'subject' / name) == values['sha256'], name
for run in ['independent-02', 'independent-03']:
    data = json.loads((HERE / (run + '-bindings.json')).read_text())
    assert data['cleanup'] == 'owned container absent'
    for name in ['run_pg.py', 'probes.py']:
        original_key = str(HERE / name)
        source = HERE / 'history/independent-02' / name if run == 'independent-02' else HERE / name
        assert sha(source) == data['imports_and_inputs'][original_key], (run, name)
assert (HERE / 'independent-02.txt').read_text().count(' ... ok') == 18
assert (HERE / 'independent-03.txt').read_text().count(' ... ok') == 2
def methods(path):
    tree = ast.parse(path.read_text())
    return {node.name: ast.dump(node) for node in ast.walk(tree)
            if isinstance(node, ast.FunctionDef) and node.name.startswith('test_')}
before, after = (methods(HERE / p) for p in ['history/independent-02/probes.py', 'probes.py'])
assert before == after and len(after) == 8
manifest = {
    'status': 'Frozen independent bounded query approval; no copy, enactment, door, or full-platform approval',
    'subject': subject['subject'],
    'methods': {'distinct_passing': 20, 'independent': 8, 'exact_maintained': 12,
                'initial_executed': 20, 'initial_passed': 18, 'initial_fixture_errors': 2,
                'corrected_fixture_rerun': 2, 'corrected_fixture_passed': 2,
                'single_clean_twenty_method_run': False},
    'initial_probe_and_runner_sources_preserved': True,
    'eight_test_method_ASTs_unchanged': True,
    'probe_correction': "Only _paused_ending activation adds the schema-required expiry; subject unchanged",
    'owned_files': {},
}
for p in sorted(HERE.rglob('*')):
    if p.is_file():
        manifest['owned_files'][str(p.relative_to(HERE))] = sha(p)
(HERE / 'evidence-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print('REPORT.md', sha(HERE / 'REPORT.md'))
print('evidence-manifest.json', sha(HERE / 'evidence-manifest.json'))
print('Subject unchanged; captures and initial source provenance verified; 20 distinct methods have passing executions across the two runs.')
