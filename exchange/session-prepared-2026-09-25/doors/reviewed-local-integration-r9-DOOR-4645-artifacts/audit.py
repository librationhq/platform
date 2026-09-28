*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,hashlib,ast,re,os,time,sys
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad');A=Path(__file__).parent;W=Path('~/.codex/worktrees/records-part14/Libration AI Platform');AC='ac26388c7d8173a6d0942dbbfb351a58ace913b3';R8='0ae8471493caf1601b450aa4cb9a6fc67549a374';P51='77475881def7f3594806c7e94623d0ab50b100c8';P52='7ef5c855734d926c152624986eb66adfa2ca677c';H='66325fbbc8fe63315f4b5d1f0b1a435d8de3d5c1'
def git(*a):return subprocess.check_output(['git','-C',str(W),*a])
def blob(h,p):return git('show',h+':'+p)
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(n,v):(A/n).write_text(json.dumps(v,indent=2)+'\n')
assert git('rev-parse','HEAD').decode().strip()==H and not git('status','--porcelain=v1')
assert git('rev-parse',H+'^').decode().strip()==P51 and git('rev-parse',P51+'^').decode().strip()==R8 and git('rev-parse',P52+'^').decode().strip()==R8
inv=json.loads((S/'local-integration-inventory-r9.json').read_bytes());prior=json.loads((S/'local-integration-inventory-r8.json').read_bytes());assert inv['units'][:-2]==prior['units'];picks=[p for u in inv['units'] for p in u['picks']];assert len(picks)==len(set(picks))==54 and len(inv['units'])==22
assert int(git('rev-list','--count',AC+'..'+H))==55
assert git('rev-list','--reverse',R8+'..'+H).decode().splitlines()==[P51,H]
message=git('show','-s','--format=%B',H).decode();trailers=re.findall(r'^\(cherry picked from commit ([0-9a-f]{40})\)$',message,re.M);assert trailers==[P52]
for h in [P51,P52,H]:assert git('show','-s','--format=%an%n%ae%n%cn%n%ce',h).decode().strip()=='Codex\[an address-shaped token the person-data guard refuses, redacted]\nCodex\[an address-shaped token the person-data guard refuses, redacted]'
p51paths=git('diff','--name-only',R8,P51).decode().splitlines();p52paths=git('diff','--name-only',R8,P52).decode().splitlines();assert not set(p51paths)&set(p52paths)
checks=[]
for src,paths in [(P51,p51paths),(P52,p52paths)]:
 for p in paths:
  b=blob(src,p);assert b==blob(H,p)
  left=git('diff',R8,src,'--',p);right=git('diff',R8,H,'--',p);assert left==right
  checks.append({'path':p,'source':src,'blob':git('rev-parse',H+':'+p).decode().strip(),'sha256':sha(b),'whole_per_file_diff_equal':True})
assert git('diff','--name-only',R8,H).decode().splitlines()==sorted(p51paths+p52paths)
(A/'delta.diff').write_bytes(git('diff',R8,H));(A/'delta-numstat.txt').write_bytes(git('diff','--numstat',R8,H));(A/'new-commits.txt').write_bytes(git('log','--format=fuller',R8+'..'+H))
claims=['exchange/CAPABILITY_LEDGER.md','exchange/TESTING_DOCTRINE.md','exchange/CHECKER_CHANGES.md'];claimrows=[]
for p in claims:assert blob(H,p)==blob(AC,p);claimrows.append({'path':p,'sha256':sha(blob(H,p))})
contract=json.loads(blob(H,'tools/stranger_sources.json'));old=json.loads(blob(R8,'tools/stranger_sources.json'));assert contract==json.loads(blob(P51,'tools/stranger_sources.json'));bindings=[]
for p,h in contract['files'].items():
 assert sha(blob(H,p))==h
 bindings.append({'path':p,'sha256':h,'unchanged_from_R8':blob(H,p)==blob(R8,p)})
assert [r['path'] for r in bindings if not r['unchanged_from_R8']]==['packages/spine/tests/stranger_capture.py'];assert contract['required_ids']==old['required_ids']
api='packages/spine/api/console_api.py';before=blob(R8,api).decode();after=blob(H,api).decode()
def defs(text):
 ls=text.splitlines(keepends=True);return {n.name:(''.join(ls[min([n.lineno]+[d.lineno for d in getattr(n,'decorator_list',[])])-1:n.end_lineno]),ast.dump(n,include_attributes=False)) for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
a,b=defs(before),defs(after)
for name,v in a.items():assert b[name]==v
assert blob(H,'packages/spine/console/ledger.py').startswith(blob(R8,'packages/spine/console/ledger.py'))
tracked=git('ls-tree','-r','--name-only',R8).decode().splitlines();oldtests=[p for p in tracked if p.startswith('packages/spine/tests/')];changedtests=[]
for p in oldtests:
 if blob(R8,p)!=blob(H,p):changedtests.append(p)
assert set(changedtests)=={'packages/spine/tests/stranger_capture.py','packages/spine/tests/test_stranger.py'}
p='packages/spine/tests/test_stranger.py';o=blob(R8,p).decode();n=blob(H,p).decode();lo=n.index('    @staticmethod\n    def explained_stdout');hi=n.index("if __name__ == '__main__':",lo);assert n[:lo]+n[hi:]==o
migrations=[p for p in tracked if p.startswith('db/migrations/')]
for p in migrations:assert blob(H,p)==blob(R8,p)
manifestpaths=['makers/stranger-explain-verdict-artifacts/artifact-manifest.json','doors/stranger-explain-verdict-DOOR-4645-artifacts/manifest.json','doors/stranger-explain-BYPASS-root-manifest.json','makers/as-recorded-ledger-MAKER-4650-artifacts/manifest.json','doors/as-recorded-ledger-DOOR-4651-artifacts/manifest.json','doors/as-recorded-ledger-BYPASS-root-manifest.json'];manifestresults=[]
for mp in manifestpaths:
 mpath=S/mp;m=json.loads(mpath.read_bytes());entries=m if isinstance(m,list) else m['files'];rows=[]
 if isinstance(entries,dict):entries=[dict(path=p,**r) for p,r in entries.items()]
 for r in entries:
  p=Path(r['path'])
  if not p.is_absolute():p=(S/p) if str(p).startswith(('doors/','makers/')) or 'BYPASS-root' in mp else mpath.parent/p
  data=p.read_bytes();assert len(data)==r['bytes'] and sha(data)==r['sha256'],str(p);rows.append({'path':str(p),'bytes':len(data),'sha256':sha(data)})
 manifestresults.append({'manifest':mp,'bytes':mpath.stat().st_size,'sha256':sha(mpath.read_bytes()),'entries':rows})
release=json.loads((S/'integration-r9-unit-review-release.json').read_bytes())
for r in release['reports']:
 b=Path(r['path']).read_bytes();assert len(b)==r['bytes'] and sha(b)==r['sha256']
summary={'source':H,'tree':git('rev-parse',H+'^{tree}').decode().strip(),'base':AC,'preserved_R8':R8,'new_commits':[P51,H],'picked_source':P52,'source_trailers':trailers,'units':len(inv['units']),'source_picks':len(picks),'commits_over_ac':55,'inherited_units_exact_inventory_prefix':True,'new_blobs_and_whole_diffs':checks,'claim_files_equal_ac':claimrows,'bindings':bindings,'old_api_definitions_unchanged':len(a),'ledger_old_file_exact_prefix':True,'old_tracked_test_paths':len(oldtests),'changed_old_test_paths':changedtests,'old_test_stranger_exactly_restored_without_addition':True,'unchanged_migration_paths':len(migrations),'unit_manifests':manifestresults,'report_receipts':release['reports'],'runtime':'none; source-composition plus unchanged static tools only'}
dump('source-composition.json',summary)
print(json.dumps({k:v for k,v in summary.items() if k not in ('unit_manifests','report_receipts','bindings','new_blobs_and_whole_diffs')},indent=2),flush=True)
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');results=[]
for name,argv in [('map',[sys.executable,'tools/archmap.py','--check']),('all-five',[sys.executable,'evals/check_landing.py','--base',AC,'--head',H]),('diff',['git','-C',str(W),'diff','--check',R8,H])]:
 t=time.monotonic()
 with (A/(name+'.log')).open('x') as f:
  f.write(json.dumps({'argv':argv,'cwd':str(W),'source':H})+'\n');f.flush();p=subprocess.run(argv,cwd=W,env=env,stdout=f,stderr=subprocess.STDOUT)
 results.append({'name':name,'exit':p.returncode,'elapsed_seconds':time.monotonic()-t});assert p.returncode==0
print(json.dumps(results),flush=True);dump('static-results.json',results)
