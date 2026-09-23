"""Read-only final source/evidence check; writes only this packet's verification."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
manifest=json.loads((HERE/'source-manifest.json').read_text())
basepath=ROOT/manifest['base_manifest']
assert sha(basepath)==manifest['base_manifest_sha256']
base=json.loads(basepath.read_text())
assert sha(HERE/'candidate.patch')==manifest['candidate_patch_sha256']
assert sha(HERE/'own-delta.patch')==manifest['own_delta_sha256']
for target,entry in manifest['files'].items():
    path=ROOT/entry['candidate_path']
    assert sha(path)==entry['candidate_sha256'],target
    actual=ROOT/target
    assert (sha(actual) if actual.exists() else None)==entry['source_sha256'],target
    if target.endswith('.py'):compile(path.read_text(),target,'exec')
for target,entry in base['files'].items():
    assert sha(ROOT/entry['candidate_path'])==entry['candidate_sha256'],target
    if target!='packages/spine/console/quarantine_review.py':
        assert manifest['files'][target]['candidate_sha256']==entry['candidate_sha256'],target
for path,digest in manifest['prior_refusal'].items():assert sha(ROOT/path)==digest,path
inputs=json.loads((HERE/'qualified-inputs.json').read_text())
for name,digest in inputs.items():
    path=Path(name) if Path(name).is_absolute() else ROOT/name
    assert sha(path)==digest,name
result=json.loads((HERE/'qualified-result.json').read_text())
assert result['tests']==59 and result['ok'] and not result['errors'] and not result['failures']
assert result['absent_after'] and result['events']==[
    'created spine-intake-test-pg-4310','label-checked removal with volumes']*4
probe=HERE/'replay/reviewer-two-probes.py'
assert sha(probe)==sha(HERE.parent/'server-candidate/reviewer-two/probes.py')=='90bb954fd0a32c00ecb36ce88ae63d02eb319e4a0b585c5c19a0e0f99ee50c98'
reconstruction=json.loads((HERE/'reconstruction.json').read_text())
for kind,entry in reconstruction.items():
    assert entry['exit_code']==0 and entry['zero_fuzz'] and entry['zero_offset']
    for target,digest in entry['candidate_files'].items():
        assert digest==manifest['files'][target]['candidate_sha256']
        assert sha(HERE/('reconstruction-'+kind)/target)==digest
report={
    'status':'Maker evidence only; awaiting two independent successor reviews',
    'scope':'One runtime type guard plus one new test module; no API/performer/shared change',
    'source_targets':len(manifest['files']),
    'compiled_python_targets':sum(t.endswith('.py') for t in manifest['files']),
    'artifacts':{name:sha(HERE/name) for name in ('source-manifest.json','candidate.patch','own-delta.patch',
        'reconstruction.json','qualified.txt','qualified-result.json','qualified-inputs.json',
        'replay/reviewer-two-probes.py','replay/source.json','run.py','freeze.py','verify.py')},
    'runtime_sha256':manifest['files']['packages/spine/console/quarantine_review.py']['candidate_sha256'],
    'unchanged_v1_targets':len(base['files'])-1,
    'independent_refusal_preserved':manifest['prior_refusal'],
    'tests':{'run':'qualified.txt','methods':59,'passed':59,'errors':0,'failures':0,
        'seconds_reported_by_unittest':77.238,
        'parts':{'v1_own_unchanged':23,'maintained_quarantine_unchanged':25,'new_privacy':5,'unchanged_independent_replay':6},
        'replay_is_new_independent_approval':False},
    'input_count':len(inputs),'migration_count':sum(name.endswith('.sql') for name in inputs),
    'python':result['python'],'image':result['image'],
    'worker':4310,'loopback_port':9811,'container':'spine-intake-test-pg-4310',
    'label':'libration.candidate=quarantine-review-server-v2-2026-09-15-4310',
    'limits':'--pull=never; 1 GiB; 2 CPUs; 256 PIDs; loopback publish only',
    'lifecycle_events':result['events'],'absent_after':True,
    'limits_not_qualified':['No new independent review or native browser/API composition.',
        'No full oracle, protected scanner, real data, provider, install or deployment.',
        'No change to the direct intake validator/performance contract or generic private-payload viewer.',
        'No durable reconciliation, overflow reversal event, folded/sealed proof or person-facing restoration.',
        'No reserved safeguard/D10 enactment, Q11/Q12/Q13 disposition or landing.']}
(HERE/'verification.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(json.dumps({'verification_sha256':sha(HERE/'verification.json'),'tests':59,'compiled_python_targets':report['compiled_python_targets']},indent=2))
