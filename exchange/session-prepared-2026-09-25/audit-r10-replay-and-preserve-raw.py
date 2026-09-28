*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json,hashlib,socket,subprocess,collections,shutil,sys,importlib.util,re
sys.dont_write_bytecode=True
s=Path(__file__).parent;out=s/'reviewed-r10-stage1-replay';w=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform')
head='25b48aef2bdf9ff39e5f97ef9dab211c354ff136';r=json.loads((out/'result.json').read_bytes());cl=json.loads((s/'reviewed-r10-stage1-replay-closure.json').read_bytes())
assert cl['source']==head and cl['replay_exit']==0 and not cl['errors'] and cl['source_clean'] and cl['observed_resource_closure'] and cl['descendant_closure']=='unmeasured' and cl['ceremony_complete'] is False
ids={x['id'] for x in cl['observed']};vols={v for x in cl['observed'] for v in x['volumes']};checks={(x['type'],x['id']) for x in cl['closures']}
assert checks=={('container',x) for x in ids}|{('volume',x) for x in vols};assert all(x['absent'] for x in cl['closures'])
for port in [5501,12521]:
 with socket.socket() as sk:sk.bind(('127.0.0.1',port))
assert subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip()==head
assert not subprocess.check_output(['git','-C',str(w),'status','--porcelain']).strip()
before={p.relative_to(out).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in out.rglob('*') if p.is_file()}
spec=importlib.util.spec_from_file_location('r10_original_validator',w/'tools/stranger.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
validated=m.validate_child(out,r['run_id']);assert validated==r
actual={p.relative_to(out/'capture').as_posix() for p in (out/'capture').rglob('*') if p.is_file()};assert actual==set(r['files'])
for name,sha in r['files'].items():assert hashlib.sha256((out/'capture'/name).read_bytes()).hexdigest()==sha
es=[json.loads(p.read_bytes()) for p in sorted((out/'capture').glob('event-*.json'))];counts=dict(collections.Counter(e['kind'] for e in es));assert counts['original-response']==10 and counts['original-cli']==14 and counts['addSuccess']==6
controls=[]
for e in es:
 if e['kind']=='original-cli':
  d=e['data'];assert d['returncode']==d['expected_returncode'];lines=[x for x in d['stdout'].splitlines() if x.startswith(('GREEN:','RED ['))];assert len(lines)==1;verdict=lines[0];assert verdict.startswith('GREEN:') if d['returncode']==0 else verdict.startswith('RED [')
  controls.append({'sequence':e['sequence'],'label':d['label'],'returncode':d['returncode'],'expected_returncode':d['expected_returncode'],'mode':d['mode'],'verdict':verdict})
assert r['ordinary_tests_run']==6 and r['ordinary_was_successful'] is True and r['tests_complete'] is True and r['evidence_complete'] is True and r['ceremony_complete'] is False
assert r['exports']=={'additional_cli':0,'original_cli':14,'original_responses':10,'originals_verified':10}
archive=Path('~/.codex/visualizations/2026/09/27/01a0e4cf-a8dd-7192-a269-3dc3f201f094/private-evidence/reviewed-r10-stage1-replay');assert not archive.exists();archive.parent.mkdir(parents=True,exist_ok=True);shutil.copytree(out,archive)
raw=[]
for p in sorted(out.rglob('*')):
 if p.is_file():
  assert not p.is_symlink();rel=p.relative_to(out).as_posix();b=p.read_bytes();assert (archive/rel).read_bytes()==b;raw.append({'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
assert before=={x['path']:x['sha256'] for x in raw}
summary={'source':head,'run_id':r['run_id'],'replay_exit':0,'ordinary_tests_run':r['ordinary_tests_run'],'ordinary_test_output':r['text_output'],'ordinary_was_successful':r['ordinary_was_successful'],'tests_complete':r['tests_complete'],'evidence_complete':r['evidence_complete'],'ceremony_complete':False,'elapsed_seconds':cl['elapsed_seconds'],'finished':cl['finished'],'event_counts':counts,'complete_file_digests_verified':len(actual),'controls':controls,'exports':r['exports'],'unchanged_stage1_raw_validator_passed':True,'raw_unchanged_by_validation':True,'observed_containers':len(ids),'unique_volumes':len(vols),'absence_checks':len(checks),'all_observed_absent':True,'ports_free':True,'source_clean':True,'descendant_closure':'unmeasured','raw_archive':str(archive),'raw_files':raw,'limits':'Local development replay, borrowed dependencies; 350ms exact-name observation, no universal descendant/missed-resource/host-loss guarantee. Private original archive is byte-identical outside public-cloud repository. Future repository derivatives are not raw originals and do not revalidate original provenance. No full M5 ceremony or capability promotion.'}
(s/'reviewed-r10-stage1-parent-audit.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps({k:v for k,v in summary.items() if k not in ['raw_files','ordinary_test_output','controls']}))
