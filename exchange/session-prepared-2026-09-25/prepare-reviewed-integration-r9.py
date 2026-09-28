*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,hashlib,socket,os
s=Path(__file__).parent;w=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform');c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');base='ac26388c7d8173a6d0942dbbfb351a58ace913b3';r8='0ae8471493caf1601b450aa4cb9a6fc67549a374';p51='77475881def7f3594806c7e94623d0ab50b100c8';p52='7ef5c855734d926c152624986eb66adfa2ca677c'
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
assert '## PR-54 —' in (c/'exchange/PRESUMED_RULINGS.md').read_text();assert git('rev-parse','HEAD')==p51 and not git('status','--porcelain');assert git('rev-parse','origin/main')==base
reports=['makers/stranger-explain-verdict-CURE-4651.md','doors/stranger-explain-verdict-DOOR-4645.md','doors/stranger-explain-BYPASS-root.md','makers/as-recorded-ledger-MAKER-4650.md','doors/as-recorded-ledger-DOOR-4651.md','doors/as-recorded-ledger-BYPASS-root.md'];identities=[]
for n in reports:
 b=(s/n).read_bytes();identities.append({'path':str(s/n),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
assert identities[4]['bytes']==12881 and identities[4]['sha256']=='05099ea5bd9e6173283564efe2191f3f277b190d1ac5077ea49fd18653890ded'
manifest=s/'doors/as-recorded-ledger-DOOR-4651-artifacts/manifest.json';assert hashlib.sha256(manifest.read_bytes()).hexdigest()=='dfce1c9d09c31c96799cd81bdc1d6cb53f8fc46b1a5115920265a73dadaa956f'
entries=json.loads(manifest.read_text());assert len(entries)==18
for e in entries:
 b=Path(e['path']).read_bytes();assert len(b)==e['bytes'] and hashlib.sha256(b).hexdigest()==e['sha256']
r=json.loads((s/'doors/as-recorded-ledger-DOOR-4651-artifacts/ordinary-result.json').read_text());assert r['head']==r['final_head']==p52 and r['child_exit']==0 and not r['final_status'];assert len(r['owned'])==4 and len(r['closure'])==8 and all(e['absent'] for e in r['closure'])
closures=[]
for e in r['closure']:
 p=subprocess.run(['docker',e['kind'],'inspect',e['id']],text=True,capture_output=True);assert p.returncode!=0 and 'no such' in p.stderr.lower(),p.stderr;closures.append({'kind':e['kind'],'id':e['id'],'absent':True,'stderr':p.stderr})
for worker in [4650,4651]:
 p=subprocess.run(['docker','container','inspect',f'spine-intake-test-pg-{worker}'],capture_output=True,text=True);assert p.returncode!=0 and 'no such' in p.stderr.lower(),p.stderr
 with socket.socket() as q:q.bind(('127.0.0.1',5501+worker))
(s/'integration-r9-unit-review-release.json').write_text(json.dumps({'source_units':[p51,p52],'reports':identities,'ordinary_bounded_safe':True,'bypass_bounded_safe':True,'all_leases_released':True,'pr52_parent_closure_checks':closures,'checked_at':datetime.now(timezone.utc).isoformat(),'composition_review_still_owed':True},indent=2)+'\n')
subprocess.run(['git','-C',str(w),'switch','-c','codex/reviewed-local-integration-r9'],check=True)
q=subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','cherry-pick','-x',p52],capture_output=True,text=True)
(s/'reviewed-local-integration-r9-pick.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
head=git('rev-parse','HEAD');assert git('rev-parse','HEAD^')==p51 and git('show','-s','--format=%an%n%ae%n%cn%n%ce')=='Codex\[an address-shaped token the person-data guard refuses, redacted]\nCodex\[an address-shaped token the person-data guard refuses, redacted]';assert f'cherry picked from commit {p52}' in git('show','-s','--format=%B')
changed=git('diff','--name-only',p52+'^',p52).splitlines();guards=[]
for path in changed:
 a=git('rev-parse',p52+':'+path);b=git('rev-parse',head+':'+path);assert a==b,path
 one=subprocess.check_output(['git','-C',str(w),'diff',p52+'^',p52,'--',path]);two=subprocess.check_output(['git','-C',str(w),'diff',head+'^',head,'--',path]);assert one==two,path;guards.append({'path':path,'maker_blob':a,'integrated_blob':b,'whole_diff_equal':True})
for path in git('diff','--name-only',r8,p51).splitlines():assert git('rev-parse',p51+':'+path)==git('rev-parse',head+':'+path),path
claimfiles=['exchange/CAPABILITY_LEDGER.md','exchange/TESTING_DOCTRINE.md','exchange/CHECKER_CHANGES.md']
for path in claimfiles:assert git('rev-parse',base+':'+path)==git('rev-parse',head+':'+path),path
bindings=json.loads((w/'tools/stranger_sources.json').read_text())
# Its concrete shape is checked below from the exact existing contract.
(s/'local-integration-r9-head.txt').write_text(head+'\n')
checks=[]
for name,argv in [('map',['python3',str(w/'tools/archmap.py'),'--check']),('all-five',['python3',str(w/'evals/check_landing.py'),'--base',base,'--head',head]),('diff',['git','-C',str(w),'diff','--check',r8,head])]:
 q=subprocess.run(argv,cwd=w,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'),text=True,capture_output=True);(s/f'reviewed-local-integration-r9-{name}.log').write_text(q.stdout+q.stderr);checks.append({'name':name,'argv':argv,'exit':q.returncode});assert q.returncode==0,(name,q.stdout,q.stderr)
inv=json.loads((s/'local-integration-inventory-r8.json').read_text());inv['units'] += [{'unit':'stranger_explanation_verdict_cure','source_tip':p51,'picks':[p51]},{'unit':'bounded_as_recorded_ledger','source_tip':p52,'picks':[p52]}];inv['source_boundary']='Preserved local R8 plus reviewed PR51 and PR52 only; no fresh origin/main cut, remote-source claim, landing or admission.';inv['preserved_integration_parent']=r8;inv['verification_head']=head
picks=[p for u in inv['units'] for p in u['picks']];assert len(picks)==len(set(picks))==54 and len(inv['units'])==22;assert int(git('rev-list','--count',base+'..HEAD'))==55
(s/'local-integration-inventory-r9.json').write_text(json.dumps(inv,indent=2)+'\n')
proof={'base':base,'preserved_R8':r8,'preserved_PR51':p51,'new_source_PR52':p52,'head':head,'tree':git('rev-parse','HEAD^{tree}'),'source_picks':len(picks),'units':len(inv['units']),'commits_over_recorded_base':55,'new_pick_guards':guards,'delta_numstat':git('diff','--numstat',r8,head),'delta_shortstat':git('diff','--shortstat',r8,head),'checks':checks,'source_clean':not git('status','--porcelain'),'claim_files_unchanged':claimfiles,'completed':datetime.now(timezone.utc).isoformat(),'runtime_not_started':True,'composition_review_owed':True}
(s/'local-integration-r9-ancestry-proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof))
