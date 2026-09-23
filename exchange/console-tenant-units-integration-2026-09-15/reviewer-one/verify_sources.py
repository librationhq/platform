"""Read only named inputs; reconstruct the final composition in reviewer output."""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
PACKET = HERE.parent
ROOT = HERE.parents[2]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
EXPECTED = {
    'README.md':'3293eebe1ed3710f7458e16293de2a1b5fb329fad8193a31d197a3e75a0c02a2',
    'source-manifest-with-intake.json':'ca21085de354d154725cf163a1d5ee686186cb477e07b406578fc26cf838a028',
    'candidate-with-intake.patch':'b15ad3d2ced5b849835c477eee7704823c959cdebc15250be1c6565ac2af62b5',
    'evidence-manifest.json':'a62528372017fbd92c169b8ad5eef50c230184ab6c1b859f5f0519b9878ce5d0'}
for name,digest in EXPECTED.items(): assert sha(PACKET/name)==digest,name
load=lambda p:json.loads((ROOT/p).read_text())
final=load(str((PACKET/'source-manifest-with-intake.json').relative_to(ROOT)))
old=load('exchange/console-tenant-units-integration-2026-09-15/source-manifest.json')
base=load('exchange/dispatch-session-integration-2026-09-15/source-manifest.json')
hf=load('exchange/holds-freeze-integration-2026-09-15/source-manifest.json')
restore=load('exchange/restore-reach-tenant-unit-2026-09-15/v2/source-manifest-corrected.json')
intake=load('exchange/overflow-error-classification-2026-09-15/v2/source-manifest.json')
holds=load('exchange/holds-tenant-unit-2026-09-15/v2/source-manifest.json')
freeze=load('exchange/freeze-tenant-unit-2026-09-15/source-manifest.json')
bindings={}
for m in (final,old,hf,restore):
    for section in ('parents','review_bindings'):
        for name,digest in m.get(section,{}).items():
            assert sha(ROOT/name)==digest,name
            bindings[name]=digest
for name,digest in load(str((PACKET/'evidence-manifest.json').relative_to(ROOT)))['files'].items():
    assert sha(PACKET/name)==digest,name
compiled=0
for name,entry in final['files'].items():
    p=ROOT/entry['candidate_path']; assert sha(p)==entry['candidate_sha256'],name
    if p.suffix=='.py': compile(p.read_bytes(),str(p),'exec'); compiled+=1
assert len(final['files'])==65 and compiled==62
different=lambda a,b:{name for name,entry in a['files'].items()
    if name not in b['files'] or entry['candidate_sha256']!=b['files'][name]['candidate_sha256']}
assert set(base['files'])<=set(final['files'])
assert different(final,base)==set(final['own_targets']) and len(final['own_targets'])==13
assert different(final,old)==set(intake['cumulative_targets'])
for name in intake['cumulative_targets']:
    assert final['files'][name]['candidate_sha256']==intake['files'][name]['candidate_sha256']
api='packages/spine/api/console_api.py'
source=lambda m:(ROOT/m['files'][api]['candidate_path']).read_text()
def body(text,name):
    node=next(n for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name)
    return ''.join(text.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
def replace(text,name,new):
    node=next(n for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name)
    lines=text.splitlines(keepends=True)
    return ''.join(lines[:node.lineno-1])+body(new,name)+''.join(lines[node.end_lineno:])
restores=('console_review_escalation_resolution','console_resolve_escalation')
assert replace(source(base),'_holds_review_or_act',source(holds))==source(holds)
assert replace(source(base),'_move_switch',source(freeze))==source(freeze)
joined=replace(replace(source(base),'_holds_review_or_act',source(holds)),'_move_switch',source(freeze))
assert joined==source(hf)
restore_only=source(base)
for name in restores: restore_only=replace(restore_only,name,source(restore))
assert restore_only==source(restore)
for name in restores: joined=replace(joined,name,source(restore))
assert joined==source(old)==source(final)
assert final['files'][api]['candidate_sha256']=='001af6a296ab19021011b083487a1b7211342219814702810e743126f698e830'
# The byte substitutions above exclude decorators, proving them unchanged too.
tests={}
for label,m,names in [('holds',holds,holds['cumulative_targets']),('freeze',freeze,freeze['own_targets']),
                      ('restore',restore,restore['cumulative_targets'])]:
    chosen={name for name in names if name.startswith('packages/spine/tests/')}
    assert len(chosen)==3
    assert not any(chosen & prior for prior in tests.values())
    tests[label]=chosen
    for name in chosen: assert final['files'][name]['candidate_sha256']==m['files'][name]['candidate_sha256']
dest=HERE/'reconstructed-final'
assert not dest.exists();dest.mkdir()
for name in final['own_targets']:
    target=dest/name;target.parent.mkdir(parents=True,exist_ok=True)
    if name in base['files']:
        p=ROOT/base['files'][name]['candidate_path']
        assert sha(p)==base['files'][name]['candidate_sha256']
        shutil.copyfile(p,target)
patch=subprocess.run(['patch','-p1','--fuzz=0','-i',str(PACKET/'candidate-with-intake.patch')],cwd=dest,capture_output=True,text=True)
assert patch.returncode==0,(patch.stdout,patch.stderr)
assert not any(s in patch.stdout.lower() for s in ('offset','fuzz','failed')) and not patch.stderr
for name in final['own_targets']: assert sha(dest/name)==final['files'][name]['candidate_sha256']
runs={}
for folder,m in [('run01',old),('intake01',final)]:
    result=json.loads((PACKET/folder/'results.json').read_text())
    actual=json.loads((PACKET/folder/'sources.json').read_text())
    for name,entry in m['files'].items(): assert actual[name]['sha256']==entry['candidate_sha256'],(folder,name)
    assert result['success'] and not result['failures'] and not result['errors'] and not result['skips']
    assert not result['input_changes'] and result['owned_worker_absent']
    runs[folder]={k:result[k] for k in ('run','selected','seconds','input_count','input_changes','owned_worker_absent')}
record=dict(bindings=bindings,selected=65,compiled=62,targets=final['own_targets'],
    function_sources={'_holds_review_or_act':'accepted Holds v2','_move_switch':'accepted Freeze',
        **{n:'accepted restore v2 corrected' for n in restores}},
    function_only_composition_exact=True,decorators_unchanged=True,
    disjoint_console_test_targets={k:sorted(v) for k,v in tests.items()},
    final_added_intake_targets=sorted(different(final,old)),
    patch_stdout=patch.stdout,patch_stderr=patch.stderr,root_runs_separate=runs)
(HERE/'source-verification.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({'selected':65,'compiled':62,'patch_targets':13,'function_only_composition_exact':True,
    'console_test_targets_disjoint':9,'root_run01_count':runs['run01']['run'],
    'root_intake01_count':runs['intake01']['run']},indent=2))
