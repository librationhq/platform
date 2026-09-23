"""Bind completed finite runs and final sources; no new runtime or service."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
rel = lambda path: str(path.relative_to(ROOT))
manifest = json.loads((HERE/'source-manifest.json').read_text())
for target, entry in manifest['files'].items():
    assert sha(ROOT/entry['candidate_path']) == entry['candidate_sha256'], target
    if target.endswith('.py'):
        compile((ROOT/entry['candidate_path']).read_text(), target, 'exec')
    original=ROOT/target
    assert (sha(original) if original.exists() else None) == entry['source_sha256'], target

test_target='packages/spine/tests/test_quarantine_review.py'
legacy_target='packages/spine/tests/test_console_quarantine.py'
snapshots=[HERE/'history/first-candidate', HERE/'history/expanded-candidate', HERE/'files']
snapshot_by_hash={sha(path/test_target):path for path in snapshots}
runs={}
for name, log in [('baseline','baseline-owned.txt'),('first','first-owned.txt'),
                  ('final-own','final-own.txt'),('final-targeted','final-targeted.txt')]:
    inputs=json.loads((HERE/(name+'-inputs.json')).read_text())
    result=json.loads((HERE/(name+'-result.json')).read_text())
    assert result['absent_after'] is True
    assert result['events'].count('created spine-intake-test-pg-4310') == result['events'].count('label-checked removal with volumes')
    if name=='baseline':
        assert result['tests']==2 and not result['ok'] and len(result['failures'])==2 and not result['errors']
    else:
        assert result['ok'] and not result['failures'] and not result['errors']
    test_hash=inputs[rel(HERE/'files'/test_target)]
    snapshot=snapshot_by_hash[test_hash]
    for target in ['packages/spine/api/console_api.py','packages/spine/intake/damper.py',
                   'packages/spine/console/quarantine_review.py']:
        assert inputs[rel(HERE/'files'/target)]==sha(HERE/'files'/target), (name,target)
    runs[name]=dict(result_path=rel(HERE/(name+'-result.json')), result_sha256=sha(HERE/(name+'-result.json')),
        log_path=rel(HERE/log), log_sha256=sha(HERE/log), inputs_sha256=sha(HERE/(name+'-inputs.json')),
        tests=result['tests'], ok=result['ok'], errors=len(result['errors']), failures=len(result['failures']),
        test_source_path=rel(snapshot/test_target), test_source_sha256=test_hash,
        runtime_mode='unchanged 31-source predecessor' if name=='baseline' else '35-source candidate',
        absent_after=result['absent_after'], lifecycle_events=result['events'],
        migration_count=sum(target.endswith('.sql') for target in inputs))


def methods(path, cls):
    tree=ast.parse(path.read_text())
    body=next(n.body for n in tree.body if isinstance(n,ast.ClassDef) and n.name==cls)
    return {n.name:ast.dump(n,include_attributes=False) for n in body if isinstance(n,ast.FunctionDef) and n.name.startswith('test_')}


final=methods(HERE/'files'/test_target,'QuarantineReview')
expanded=methods(HERE/'history/expanded-candidate'/test_target,'QuarantineReview')
targeted={
    'test_two_quarantines_share_channel_without_a_lock_cycle',
    'test_commitment_cannot_move_between_quarantine_targets',
    'test_current_operator_handle_constraint_excludes_python_strip_characters'}
coverage={name:'final-targeted' if name in targeted else 'final-own' for name in final}
for name, run in coverage.items():
    if run=='final-own':assert final[name]==expanded[name], name
    assert name+' (' in (HERE/(run+'.txt')).read_text(), name
assert len(final)==23 and len(methods(HERE/'files'/legacy_target,'Quarantine'))==25
assert sha(HERE/'files'/legacy_target)==sha(HERE/'history/first-candidate'/legacy_target)
report={
    'verdict':'MAKER EVIDENCE ONLY — awaiting two independent reviews; not enactment or landing',
    'scope':'five own targets over exact 31-source dependency; 35 composed targets',
    'source_manifest_sha256':sha(HERE/'source-manifest.json'),
    'candidate_patch_sha256':sha(HERE/'candidate.patch'),
    'own_delta_sha256':sha(HERE/'own-delta.patch'),
    'reconstruction_sha256':sha(HERE/'reconstruction.json'),
    'runs':runs, 'final_own_method_coverage':coverage,
    'distinct_qualified_methods':{'own':23,'existing':25,'total':48,
        'note':'Across three successful runs on unchanged runtime; not one 48-test invocation.'},
    'baseline_launch_failure':{'path':rel(HERE/'baseline-sandbox.txt'),'sha256':sha(HERE/'baseline-sandbox.txt'),
        'meaning':'Docker inventory failed under sandbox before any fixture creation; not a test or candidate failure.'},
    'python':'/private/tmp/libration-r6-py312-olh27u7l/bin/python — 3.12.14, existing direct-pin environment',
    'postgres':{'image':'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a',
        'worker':4310,'container':'spine-intake-test-pg-4310','port':'127.0.0.1:9811:5432',
        'label':'libration.candidate=quarantine-review-server-2026-09-15-4310',
        'limits':'1 GiB, 2 CPUs, 256 PIDs, --pull=never',
        'all_created_containers_removed_with_volumes':True},
    'tools':{name:sha(HERE/name) for name in ('run.py','freeze.py','verify_evidence.py','history/run-before-final-selection.py')},
    'limits':['No full oracle, protected scanner, browser, provider or deployment.',
        'No claim all 31 inherited server targets were requalified by this finite Quarantine selection.',
        'No durable operation lookup; lost HTTP outcomes remain unresolved.',
        'Admitted reversal is staged, not proven folded/sealed; overflow has no reversal event.',
        'No new HTTP guard enactment or D10 wording authority enactment.']}
(HERE/'verification.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(json.dumps({'verification_sha256':sha(HERE/'verification.json'),'methods':report['distinct_qualified_methods'],
    'runtime':{target:manifest['files'][target]['candidate_sha256'] for target in manifest['delta_files']}},indent=2))
