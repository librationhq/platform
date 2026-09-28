*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json,hashlib,copy,subprocess,sys,shutil
sys.dont_write_bytecode=True
s=Path(__file__).parent.parent;w=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform');head='b9a4a9ef339b8dca8b0e3811060ab90e276b5d8d'
assert subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip()==head
sys.path.insert(0,str(w));from tools import stranger_ceremony as m
prior=s/'doors/stranger-stage2-cure-bypass-root-artifacts';lawful=prior/'lawful';seed=json.loads((lawful/'input-report.json').read_text());source=seed['source'];assert m.source_identity()==source
out=s/'doors/stranger-stage2-cure-adjacent-root-artifacts';out.mkdir(exist_ok=False)
def seal(x):return {'data':x,'sha256':hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()}
names=['plan_metadata_numeric','plan_shards_float','ledger_line_float','claim_line_float','original_reference_float','stage1_false_float','stage_exit_bool'];obs=[]
for name in names:
 root=out/name;root.mkdir();shutil.copytree(lawful/'raw',root/'raw');shutil.copytree(lawful/'derivative',root/'derivative');r=copy.deepcopy(seed)
 if name=='plan_metadata_numeric':r['stages'][0]['data']['plan']['original_metadata']=1
 elif name=='plan_shards_float':r['stages'][5]['data']['plan']['shards']=6.0
 elif name=='ledger_line_float':row=r['ledger']['data']['rows'][0];row['line']=float(row['line'])
 elif name=='claim_line_float':row=r['claims']['data'][0]['row'];row['line']=float(row['line'])
 elif name=='original_reference_float':row=r['copy']['derivatives'][0]['original'];row['bytes']=float(row['bytes'])
 elif name=='stage1_false_float':r['stage1']['ceremony_complete']=0.0
 elif name=='stage_exit_bool':r['stages'][0]['data']['exit']=False
 prev=seal(source)['sha256']
 for row in r['stages']:
  row['data']['input']=prev;row['sha256']=seal(row['data'])['sha256'];prev=row['sha256']
 for key in ['ledger','claims','resources']:r[key]=seal(r[key]['data'])
 value=m.verify_report(r,expected_source=source,ledger_text=seed['ledger']['data']['source_text'],payload_root=root)
 assert value['model_valid'] is False and value['operational_redactions_verified'] is False,name
 assert all(value[k] is False for k in ['required_measurements_complete','observed_resource_absence','normal_run_closure','ceremony_complete','readiness_claimed'])
 (root/'input-report.json').write_text(json.dumps(r,indent=2)+'\n');(root/'result.json').write_text(json.dumps(value,indent=2)+'\n');obs.append({'case':name,'refused':True,'refusals':value['refusals']})
for name in ['lawful','arbitrary_redaction_label']:
 result=json.loads((prior/name/'result.json').read_text());assert result['model_valid'] is True and result['operational_redactions_verified'] is False
 assert result['unverified_operational_transforms']==[{'path':'trace.txt','transform':'redact-paths-v1'}]
anchor=json.loads((prior/'symlink_anchor/result.json').read_text());assert anchor['model_valid'] is False and any('symlink payload anchor' in x for x in anchor['refusals'])
before='b0208d8bd7ca400d7a0b82512598effb931a0d4f';paths=['packages/spine/tests/test_stranger_ceremony.py','tools/STRANGER_STAGE2.md']
for path in paths:assert (w/path).read_bytes().startswith(subprocess.check_output(['git','-C',str(w),'show',before+':'+path]))
changed=subprocess.check_output(['git','-C',str(w),'diff','--name-only',before,head],text=True).splitlines();assert set(changed)==set(paths+['tools/stranger_ceremony.py'])
result={'source':head,'cases':obs,'original19case_rerun_mismatches':json.loads((s/'doors/stranger-stage2-cure-bypass-root-observations.json').read_text())['unambiguous_mismatches'],'lawful_and_arbitrary_operational_declarations_explicitly_unverified':True,'declared_anchor_now_refused':True,'old_tests_and_docs_exact_prefixes':True,'exact_changed_paths':changed,'scope':'Seven new public-function adjacent controls using the original independent literal-model inputs; no maker factory or backend/runtime. Plus checks of retained original19 outputs under PR56 declared scope.'}
assert result['original19case_rerun_mismatches']==[]
(s/'doors/stranger-stage2-cure-adjacent-root-observations.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
