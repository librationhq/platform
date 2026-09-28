*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json,hashlib,socket,subprocess,collections,shutil
s=Path(__file__).parent;out=s/'reviewed-r8-stage1-replay';r=json.loads((out/'result.json').read_text());cl=json.loads((s/'reviewed-r8-stage1-replay-closure.json').read_text());assert cl['source']=='0ae8471493caf1601b450aa4cb9a6fc67549a374' and cl['replay_exit']==1 and not cl['errors'] and cl['source_clean'] and cl['observed_resource_closure'] and cl['descendant_closure']=='unmeasured' and not cl['ceremony_complete']
ids={x['id'] for x in cl['observed']};vols={v for x in cl['observed'] for v in x['volumes']};checks={(x['type'],x['id']) for x in cl['closures']};assert checks=={('container',x) for x in ids}|{('volume',x) for x in vols};assert all(x['absent'] for x in cl['closures'])
for port in [5501,12521]:
 with socket.socket() as sk:sk.bind(('127.0.0.1',port))
w=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform');assert not subprocess.check_output(['git','-C',str(w),'status','--porcelain']).strip()
actual={p.relative_to(out/'capture').as_posix() for p in (out/'capture').rglob('*') if p.is_file()};assert actual==set(r['partial_files'])
for name,sha in r['partial_files'].items():assert hashlib.sha256((out/'capture'/name).read_bytes()).hexdigest()==sha
es=[json.loads(p.read_bytes()) for p in sorted((out/'capture').glob('event-*.json'))];counts=dict(collections.Counter(e['kind'] for e in es));assert counts['original-response']==10 and counts['original-cli']==14 and counts['addSuccess']==6
bad=[]
for e in es:
 if e['kind']=='original-cli':
  d=e['data'];prefix='GREEN:' if d['expected_returncode']==0 else 'RED ['
  if d['returncode']!=d['expected_returncode'] or not d['stdout'].startswith(prefix):bad.append({'sequence':e['sequence'],'label':d['label'],'returncode':d['returncode'],'expected_returncode':d['expected_returncode'],'mode':d['mode'],'stdout':d['stdout'],'stderr':d['stderr']})
assert [x['label'] for x in bad]==['honest-ess.json','planted.json']
archive=Path('~/.codex/visualizations/2026/09/27/01a0e4cf-a8dd-7192-a269-3dc3f201f094/private-evidence/reviewed-r8-stage1-replay');assert not archive.exists();archive.parent.mkdir(parents=True,exist_ok=True);shutil.copytree(out,archive)
raw=[]
for p in sorted(out.rglob('*')):
 if p.is_file():
  rel=p.relative_to(out).as_posix();b=p.read_bytes();assert (archive/rel).read_bytes()==b;raw.append({'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
summary={'source':cl['source'],'run_id':r['run_id'],'replay_exit':1,'ordinary_tests_run':r['ordinary_tests_run'],'ordinary_was_successful':r['ordinary_was_successful'],'tests_complete':r['tests_complete'],'evidence_complete':r['evidence_complete'],'ceremony_complete':False,'elapsed_seconds':cl['elapsed_seconds'],'finished':cl['finished'],'event_counts':counts,'partial_file_digests_verified':len(actual),'mismatched_existing_control_checks':bad,'observed_containers':len(ids),'unique_volumes':len(vols),'absence_checks':len(checks),'all_observed_absent':True,'ports_free':True,'source_clean':True,'descendant_closure':'unmeasured','raw_archive':str(archive),'raw_files':raw,'limits':'Local private raw archive is byte-identical, outside public-cloud repo; future redacted repository derivatives are not raw Stage1 artifacts or an independently revalidated original.'}
(s/'reviewed-r8-stage1-parent-audit.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps({k:v for k,v in summary.items() if k not in ['raw_files','mismatched_existing_control_checks']}))
