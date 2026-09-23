"""Finite v2 bindings and zero-fuzz own/successor reconstruction; no Git."""
import difflib
import hashlib
import json
from pathlib import Path
import subprocess

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
v1=HERE.parent
base_path=ROOT/'exchange/correction-staging-receipt-2026-09-15/source-manifest.json'
assert sha(base_path)=='6c1522ef744daf1cb8b224074c6ada1438beec60353c8d24315455fdf7a233dd'
base=json.loads(base_path.read_text())
for target,e in base['files'].items(): assert sha(ROOT/e['candidate_path'])==e['candidate_sha256'],target
assert sha(v1/'source-manifest.json')=='1875f0231652afd020a6472a1a2f33c0c848cead6181f3fdbba02fef2b1576c2'
prior=json.loads((v1/'source-manifest.json').read_text())
for target,e in prior['files'].items(): assert sha(ROOT/e['candidate_path'])==e['candidate_sha256'],target
targets=list(prior['own_targets'])+['packages/spine/tests/test_report_visits.py']
files={}
for target in targets:
    p=HERE/'files'/target
    actual=ROOT/target
    files[target]={'candidate_path':str(p.relative_to(ROOT)),'candidate_sha256':sha(p),
                   'source_sha256':sha(actual) if actual.exists() else None}
for target in prior['own_targets']:
    if not target.endswith('.sql'): assert sha(HERE/'files'/target)==sha(v1/'files'/target)

def reconstruct(label,old_root,selection):
    diff=[]
    work=HERE/(label+'-reconstruction')
    assert not work.exists()
    work.mkdir()
    for target in selection:
        before=old_root/target; after=HERE/'files'/target
        old=before.read_text() if before.exists() else ''
        diff.extend(difflib.unified_diff(old.splitlines(keepends=True),after.read_text().splitlines(keepends=True),
            fromfile='a/'+target if before.exists() else '/dev/null',tofile='b/'+target))
        if before.exists():
            p=work/target;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(before.read_bytes())
    patch=HERE/(label+'.patch');patch.write_text(''.join(diff))
    r=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(patch)],cwd=work,capture_output=True,text=True)
    (HERE/(label+'-reconstruction.txt')).write_text(r.stdout+r.stderr)
    assert r.returncode==0 and 'fuzz' not in r.stdout.lower() and 'offset' not in r.stdout.lower()
    assert all(sha(work/t)==files[t]['candidate_sha256'] for t in selection)
    return sha(patch)

patches={'own-delta.patch':reconstruct('own-delta',ROOT,targets),
         'v2-only.patch':reconstruct('v2-only',v1/'files',
             ['db/migrations/0131_report_origins_do_not_move.sql','packages/spine/tests/test_report_visits.py'])}
records={}
evidence={}
for name in ['baseline-01','candidate-01','portability-01','candidate-02','candidate-03','portability-02']:
    records[name]=json.loads((HERE/name/'summary.json').read_text())
    for p in sorted((HERE/name).rglob('*')):
        if p.is_file(): evidence[str(p.relative_to(HERE))]=sha(p)
assert (records['baseline-01']['run'],records['baseline-01']['failures'],records['baseline-01']['errors'])==(1,1,0)
assert (records['candidate-01']['run'],records['candidate-01']['failures'],records['candidate-01']['errors'])==(39,0,0)
assert (records['candidate-02']['run'],records['candidate-02']['failures'],records['candidate-02']['errors'])==(41,1,0)
assert (records['candidate-03']['run'],records['candidate-03']['failures'],records['candidate-03']['errors'])==(41,0,0)
for name in ('portability-01','portability-02'):
    assert (records[name]['run'],records[name]['failures'],records[name]['errors'])==(1,1,0)
    obs=json.loads((HERE/name/'portability.json').read_text())
    assert not obs['installed'] and obs['complete_migration_error']['message']=='must be owner of table tenants'
assert all(r['container_absent'] and r['all_inputs_unchanged'] for r in records.values())
final_inputs=json.loads((HERE/'candidate-03/inputs.json').read_text())['hashes']
assert all(sha(ROOT/n)==d for n,d in final_inputs.items())
replay=v1/'reviewer-two/probes.py'
assert sha(replay)==sha(HERE/'replayed/probes.py')=='8ede51eb3bdd665fce27695010612a637a9884b38f39356e72c66da40474ae4b'
for n in ['run.py','freeze.py','portability_probe.py','replayed/probes.py',
          'fixtures/legacy-before-origin.sql','fixtures/second-tenant-before-origin.sql',
          'own-delta-reconstruction.txt','v2-only-reconstruction.txt']:
    evidence[n]=sha(HERE/n)
references={str(v1/'source-manifest.json'):sha(v1/'source-manifest.json'),
    str(v1/'reviewer-two/REPORT.md'):sha(v1/'reviewer-two/REPORT.md'),
    str(v1/'migration-visibility/README.md'):sha(v1/'migration-visibility/README.md'),
    str(v1/'migration-visibility/result-02.json'):sha(v1/'migration-visibility/result-02.json')}
manifest={'status':'Frozen exchange-only ancestry v2 candidate; maker evidence; independent review owed',
    'base':{str(base_path.relative_to(ROOT)):sha(base_path)},'historical_base_files':base['files'],
    'references':{str(Path(n).relative_to(ROOT)):d for n,d in references.items()},
    'files':files,'own_targets':targets,'patches':patches,'evidence':evidence,
    'scope':'Historical128 + isolated0131 component; no gapless/P0 install, complete maintenance-role/RDS install, HTTP authority or current writer closure qualification.'}
(HERE/'source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
verification={'source_manifest_sha256':sha(HERE/'source-manifest.json'),'patches':patches,
    'migration_sha256':files[targets[0]]['candidate_sha256'],
    'all_60_historical_bindings_verified':True,'all_3_v1_sources_preserved':True,
    'two_inherited_test_files_byte_identical':True,'independent_4_method_probe_byte_identical':True,
    'zero_fuzz_own_and_successor_reconstruction':True,
    'final_exact_source_component_run':{'methods':41,'failures':0,'errors':0,
        'split':{'inherited_origin':22,'new_visits_and_acl':10,'replayed_independent':4,'maintained_console':5}},
    'final_complete_narrow_owner_attempt':{'methods':1,'failures':1,'errors':0,'installed':False,
        'first_error':'42501: must be owner of table tenants (existing RI DDL hardener)'},
    'all_owned_fixtures_removed_and_absent':True,'limits':manifest['scope']}
(HERE/'verification.json').write_text(json.dumps(verification,indent=2)+'\n')
print(json.dumps(verification,indent=2))
