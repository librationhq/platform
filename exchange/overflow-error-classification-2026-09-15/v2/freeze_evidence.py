"""Freeze this successor's exact artifacts, preserving the red and green runs."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
bindings = {
    'source-manifest.json':'f120e061f59df308751fce696b51697b28d7891c142fc43f671c3c919efeacec',
    'candidate.patch':'b9bad042dfe2a7066ab48a4cca2388b21d7ce7fb8b2da7ef6b13a080fcbf228c',
    'cumulative.patch':'4b0d6b9baa623df462cb4097b7f1571a751bf3a35e850b8d0ffbc6d5d52f9713'}
for name,digest in bindings.items(): assert sha(HERE/name) == digest
ancestors = {
    'source-manifest.json':'e72ed9d49a3f1be1806f9f7df5412f7ec028b76358022cf92595a0b0fcb2562d',
    'candidate.patch':'176940266940317b10b97424c21800fbe405071a705afe38024efb5a6d747a3d',
    'reviewer-one/REPORT.md':'e9579efa5ea541338e4f43ab8421b8082f39f4c1f4fa4e369ea59f774804f2a8',
    'reviewer-one/evidence-manifest.json':'a68f2b5aea1cee9bce6d0b350581c2a6cfb623a71db2e24c945b8d4e83e0dd7f'}
for name,digest in ancestors.items(): assert sha(HERE.parent/name) == digest
manifest = json.loads((HERE/'source-manifest.json').read_text())
for entry in manifest['files'].values():
    assert sha(ROOT/entry['candidate_path']) == entry['candidate_sha256']
for name,count,failures in (('baseline01',3,9), ('candidate01',24,0)):
    result = json.loads((HERE/name/'results.json').read_text())
    assert result['run'] == count and len(result['failures']) == failures
    assert not result['errors'] and not result['skips']
    assert not result['input_changes'] and not result['unbound_runtime_repo_imports']
    assert result['owned_worker_absent']
    for path,digest in json.loads((HERE/name/'inputs.json').read_text()).items():
        assert sha(ROOT/path) == digest, path
names = ['README.md', 'source-manifest.json', 'candidate.patch', 'cumulative.patch',
    'source-verification.json', 'prepare_tests.py', 'prepare_runner.py', 'freeze_candidate.py',
    'freeze_evidence.py', 'test-addition.py.txt', 'run_env.py', 'run.py',
    'reconstruction-own.txt', 'reconstruction-cumulative.txt',
    'baseline-transcript.txt', 'candidate-transcript.txt']
for logical in manifest['own_targets']:
    names.extend(folder+'/'+logical for folder in ('files','originals','reconstruction-own'))
for logical in manifest['cumulative_targets']: names.append('reconstruction-cumulative/'+logical)
for run in ('baseline01','candidate01'):
    names.extend(run+'/'+name for name in ('inputs.json','runtime-sources.json','results.json','tests.txt','discovery.json'))
evidence = {'status':'Frozen maker successor; independent reviews required; no landing',
    'maker':'/root/holds_independent_review_two', 'tier':'T0', 'cliff':'off-cliff',
    'bindings':bindings, 'preserved_predecessor_bindings':ancestors,
    'files':{name:sha(HERE/name) for name in sorted(names)},
    'results':{'baseline':'3 methods;9 expected failure records;0 errors/skips',
               'candidate':'24 methods pass;0 failures/errors/skips',
               'discovery':'10 ordinary module tests;unique, no foreign TestCase duplication'},
    'scope':'Selected62 historical127; own two-target caller cure and cumulative three-target classification delta only.'}
dest = HERE/'evidence-manifest.json'
assert not dest.exists()
dest.write_text(json.dumps(evidence, indent=2)+'\n')
print(json.dumps({'source_manifest_sha256':sha(HERE/'source-manifest.json'),
    'own_patch_sha256':sha(HERE/'candidate.patch'), 'cumulative_patch_sha256':sha(HERE/'cumulative.patch'),
    'report_sha256':sha(HERE/'README.md'), 'evidence_manifest_sha256':sha(dest),
    'evidence_files':len(evidence['files'])}, indent=2))
