*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,hashlib,re,os,time,difflib
A=Path(__file__).parent;S=A.parent.parent;W='~/.codex/worktrees/tripwire-anchor/Libration AI Platform';W3='~/.codex/worktrees/records-part14/Libration AI Platform'
head='25b48aef2bdf9ff39e5f97ef9dab211c354ff136';base='66325fbbc8fe63315f4b5d1f0b1a435d8de3d5c1';remote='ac26388c7d8173a6d0942dbbfb351a58ace913b3'
def git(*args):return subprocess.check_output(['git','-C',W,*args])
def txt(*args):return git(*args).decode().strip()
def blob(ref,p):return git('show',ref+':'+p)
def sha(b):return hashlib.sha256(b).hexdigest()
def census(ref):
 d={}
 for line in git('ls-tree','-r',ref).decode().splitlines():
  meta,p=line.split('\t',1);mode,typ,oid=meta.split();d[p]=(mode,typ,oid)
 return d
assert txt('rev-parse','HEAD')==head and not txt('status','--porcelain');assert txt('rev-parse',head+'^{tree}')=='15bb061cb1a7ac63765df02cffec658fdf252f5b'
assert not subprocess.check_output(['git','-C',W3,'status','--porcelain']);assert subprocess.check_output(['git','-C',W3,'rev-parse','HEAD']).decode().strip()=='2e140b58cd1e5432bf1260c780740799262f2356'
proof=json.loads((S/'local-integration-r10-ancestry-proof.json').read_text());inventory=json.loads((S/'local-integration-inventory-r10.json').read_text());prior=json.loads((S/'local-integration-inventory-r9.json').read_text())
assert inventory['units'][:-3]==prior['units'];picks=[p for u in inventory['units'] for p in u['picks']];assert len(picks)==len(set(picks))==63 and len(inventory['units'])==25
assert txt('rev-list','--count',remote+'..'+head)=='64' and txt('rev-list','--count',base+'..'+head)=='9'
subprocess.run(['git','-C',W,'merge-base','--is-ancestor',base,head],check=True)
chain=txt('rev-list','--reverse',base+'..'+head).splitlines();assert chain==[p['integrated'] for p in proof['new_picks']]
bc,hc=census(base),census(head);changed=sorted(p for p in set(bc)|set(hc) if bc.get(p)!=hc.get(p));assert changed==sorted(proof['new_paths']) and len(changed)==10
assert not set(bc)-set(hc);new=sorted(set(hc)-set(bc));assert len(new)==8
checks=[];identities=[]
for pair in proof['new_picks']:
 s,i=pair['source'],pair['integrated'];sp=txt('rev-parse',s+'^');ip=txt('rev-parse',i+'^')
 sn=txt('diff','--name-only',sp,s).splitlines();inn=txt('diff','--name-only',ip,i).splitlines();assert set(sn)==set(inn)
 sm=txt('show','-s','--format=%B',s);im=txt('show','-s','--format=%B',i);assert im.endswith('(cherry picked from commit '+s+')');assert im[:im.rfind('(cherry picked')].strip()==sm
 for r in [s,i]:
  ident=txt('show','-s','--format=%an <%ae>%n%cn <%ce>',r).splitlines();assert ident==['Codex <[an address-shaped token the person-data guard refuses, redacted]>']*2
  trailers=subprocess.run(['git','interpret-trailers','--parse'],input=git('show','-s','--format=%B',r),capture_output=True,check=True).stdout.decode();assert 'Landing-Basis:' in trailers and 'Codex-Session:' in trailers
  identities.append({'commit':r,'identity':ident,'trailers':trailers})
 assert txt('for-each-ref','--format=%(refname)','--contains',s)
 for p in sn:
  if p=='ARCHITECTURE_MAP.md':continue
  sd=git('diff',sp,s,'--',p);ind=git('diff',ip,i,'--',p);assert sd==ind,(s,p)
  sb=txt('rev-parse',s+':'+p);ib=txt('rev-parse',i+':'+p);assert sb==ib
  checks.append({'source':s,'integrated':i,'path':p,'blob':sb,'whole_diff_sha256':sha(sd),'whole_diff_equal':True})
assert len(checks)==20
final=[]
for u in proof['units']:
 actual=txt('rev-list','--reverse',u['base']+'..'+u['source_tip']).splitlines();assert actual==u['picks']
 for p in txt('diff','--name-only',u['base'],u['source_tip']).splitlines():
  if p=='ARCHITECTURE_MAP.md':continue
  assert blob(u['source_tip'],p)==blob(head,p)
  final.append({'unit':u['unit'],'path':p,'source_tip':u['source_tip'],'blob':txt('rev-parse',head+':'+p),'sha256':sha(blob(head,p))})
assert len(final)==9 and {r['path'] for r in final}|{'ARCHITECTURE_MAP.md'}==set(changed)
oldtests=[p for p in bc if p.startswith('packages/spine/tests/')];migrations=[p for p in bc if p.startswith('db/migrations/')];assert all(bc[p]==hc[p] for p in oldtests+migrations)
assert len(migrations)==126
contract=json.loads(blob(head,'tools/stranger_sources.json'));assert blob(base,'tools/stranger_sources.json')==blob(head,'tools/stranger_sources.json')
bindings=[]
for p,expected in contract['files'].items():
 assert blob(head,p)==blob(base,p) and sha(blob(head,p))==expected;bindings.append({'path':p,'sha256':expected})
assert len(bindings)==14
assert blob(base,'tools/archmap.py')==blob(head,'tools/archmap.py')
# Reconstruct only the generated test-name/count block from immutable Git trees;
# every other map byte is required to equal R9. Final generator checked below.
base_map=blob(base,'ARCHITECTURE_MAP.md').decode();start=base_map.index('### The tests —');end=base_map.index('## 2 ·',start)
def expected_map(ref):
 names=sorted(p.rsplit('/',1)[1] for p in census(ref) if p.startswith('packages/spine/tests/') and p.count('/')==3 and p.endswith('.py'))
 n=sum(x.startswith('test') for x in names)
 block='### The tests — `packages/spine/tests/`, by name only\n\n'+f'**{len(names)} files** (`*.py` directly under the directory; {n} match `test*.py`, the glob `evals/statespec_shards.py` sweeps into the `spine-statespec` shards)\n\n'+'\n'.join('- `'+x+'`' for x in names)+'\n\n'
 return (base_map[:start]+block+base_map[end:]).encode()
maps=[]
for pair in proof['new_picks']:
 i=pair['integrated'];actual_map=blob(i,'ARCHITECTURE_MAP.md');want_map=expected_map(i);equal=actual_map==want_map
 if i not in chain[:3]:assert equal
 maps.append({'integrated':i,'map_sha256':sha(actual_map),'tree_derived_test_names_and_count_equal':equal,'difference':''.join(difflib.unified_diff(want_map.decode().splitlines(True),actual_map.decode().splitlines(True),fromfile='tree-derived',tofile='historical-map'))})
conflicts=[]
D=S/'local-integration-r10-composition'
for obj in proof['generated_map_resolutions']:
 source=obj['source'];pair=next(x for x in proof['new_picks'] if x['source']==source);integrated=pair['integrated'];assert sha(blob(integrated,'ARCHITECTURE_MAP.md'))==obj['sha256']
 conflict=(D/(source+'-map-conflict.txt')).read_text();resolved=blob(integrated,'ARCHITECTURE_MAP.md').decode();parts=re.split(r'(?m)^<<<<<<< .*\n.*?^=======\n.*?^>>>>>>> .*\n',conflict,flags=re.S)
 # Nonconflict spans appear unchanged in order in resolution. The corrected
 # count may also change outside a filename conflict because it describes both additions.
 blocks=re.findall(r'(?ms)^<<<<<<< .*?^>>>>>>> .*$',conflict);assert len(blocks)==1
 patch=(D/(source+'-resolved-index.patch')).read_bytes();assert patch==git('diff',integrated+'^',integrated)
 conflicts.append({'source':source,'integrated':integrated,'conflict_sha256':sha(conflict.encode()),'conflict_block':blocks[0],'resolved_patch_equal_commit':True,'map_sha256':obj['sha256']})
# Existing R9 paths except send/map are exactly preserved, including later PR52 query additions.
unchanged=[p for p in bc if bc[p]==hc[p]];assert len(unchanged)==len(bc)-2
protected=[p for p in bc if any(x in p.lower() for x in ['ledger','register','claim']) or p in ['AGENTS.md','CLAUDE.md','1_Vision.md','3_Engineering.md','GROUNDWORK.md','GROUNDWORK_VERIFICATION.md','ARCHITECTURE.md','CAMPAIGN_CONTRACT.md','fix_plan.md','DECISIONS.md','FORKS.md','RESEARCH.md']]
assert all(bc[p]==hc[p] for p in protected)
metadata=[]
for s in picks:
 ident=txt('show','-s','--format=%an <%ae>%n%cn <%ce>',s).splitlines()
 if ident!=['Codex <[an address-shaped token the person-data guard refuses, redacted]>']*2:metadata.append({'source':s,'identity':ident})
numstat=txt('diff','--numstat',base,head);adds=sum(int(x.split('\t')[0]) for x in numstat.splitlines());dels=sum(int(x.split('\t')[1]) for x in numstat.splitlines());assert (adds,dels)==(2359,3)
result={'head':head,'tree':txt('rev-parse',head+'^{tree}'),'base':base,'recorded_remote_base':remote,'source_picks':len(picks),'units':len(inventory['units']),'commits_over_recorded_base':64,'new_commits':len(chain),'changed_paths':changed,'new_paths':new,'old_path_count':len(bc),'final_path_count':len(hc),'old_unchanged_count':len(unchanged),'old_test_paths':len(oldtests),'migrations':len(migrations),'numstat':numstat,'adds':adds,'deletes':dels,'non_map_checks':checks,'final_unit_blobs':final,'bindings':bindings,'maps':maps,'conflicts':conflicts,'protected_unchanged':protected,'new_commit_identities':identities,'legacy_non_codex_source_metadata':metadata,'preserved_source_refs':{s:txt('for-each-ref','--format=%(refname)','--contains',s).splitlines() for s in picks}}
(A/'source-audit.json').write_text(json.dumps(result,indent=2)+'\n')
(A/'combined.diff').write_bytes(git('diff',base,head))
commands=[('map',['python3','tools/archmap.py','--check']),('all-five-new',['python3','evals/check_landing.py','--base',base,'--head',head]),('all-five-recorded-base',['python3','evals/check_landing.py','--base',remote,'--head',head]),('diff',['git','-C',W,'diff','--check',base,head])]
static=[]
for name,argv in commands:
 began=time.monotonic();r=subprocess.run(argv,cwd=W,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'),capture_output=True,timeout=60);(A/(name+'.log')).write_bytes(r.stdout+r.stderr);static.append({'name':name,'argv':argv,'exit':r.returncode,'seconds':time.monotonic()-began});assert r.returncode==0
(A/'static-checks.json').write_text(json.dumps(static,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ['head','tree','source_picks','units','commits_over_recorded_base','new_commits','old_path_count','final_path_count','old_unchanged_count','old_test_paths','migrations','adds','deletes']},indent=2));print('nonmap',len(checks),'finalblobs',len(final),'legacy metadata',len(metadata));print(json.dumps(static,indent=2))
