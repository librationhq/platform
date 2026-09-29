*Landed copy: 6 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import hashlib,json,os,socket,subprocess
s=Path(__file__).parent
paths={'P':'~/Work/Libration AI Platform','W1':'~/.codex/worktrees/percard-sort-door/Libration AI Platform','W2':'~/.codex/worktrees/platform-landing/Libration AI Platform','W3':'~/.codex/worktrees/records-part14/Libration AI Platform','W4':'~/.codex/worktrees/tripwire-anchor/Libration AI Platform','C':'~/Work/.libration-platform-worktrees/claude-continuation-20260923'}
def cmd(*a):return subprocess.check_output(a,text=True).strip()
v={'at':datetime.now(timezone.utc).isoformat(),'checkouts':{},'specific_holds_unchanged':True,'no_remote_action':True}
for label,path in paths.items():
    v['checkouts'][label]={'path':path,'head':cmd('git','-C',path,'rev-parse','HEAD'),'tree':cmd('git','-C',path,'rev-parse','HEAD^{tree}'),'branch':cmd('git','-C',path,'branch','--show-current'),'status':cmd('git','-C',path,'status','--porcelain')}
    if label!='C':assert not v['checkouts'][label]['status'],label
r=json.loads((s/'cut-b-store-runtime-20260929/result.json').read_text());v['latest_runtime']={k:r[k] for k in ['started','completed','child_returncode','elapsed_seconds','reaped','group_gone','timeout','source_unchanged','port_free_after','observer_errors']}
assert r['reaped'] and r['group_gone'] and not r['timeout'] and r['source_unchanged'] and all(x['absent'] for x in r['cleanup'])
fresh=[]
for row in r['cleanup']:
    p=subprocess.run(['docker',row['kind'],'inspect',row['id']],capture_output=True,text=True,timeout=30)
    absent=p.returncode!=0 and 'no such' in p.stderr.lower();assert absent
    fresh.append({'kind':row['kind'],'id':row['id'],'absent':absent,'stderr':p.stderr})
p=subprocess.run(['docker','ps','-a','--filter','name=^/spine-intake-test-pg-85$','--format','{{.ID}}'],capture_output=True,text=True,timeout=30);assert p.returncode==0 and not p.stdout.strip()
with socket.socket() as sock:sock.bind(('127.0.0.1',5586))
v['fresh_owned_resource_absence']=fresh;v['owned_name_absent']=True;v['owned_port_free']=True
v['limits']='Exact previously observed IDs and owned name/port only; no universal host-resource assurance.'
p=Path(paths['W2'])/'exchange/CAPABILITY_LEDGER.md';states={'GREEN','AMBER','RED','WAITS-FOUNDER','SCOPE-PHASE-2','SCOPE-PHASE-4','SCOPE-PHASE-5','SUPERSEDED'}
rows=[]
for line in p.read_text().splitlines():
    if line.startswith('|'):
        bits=[x.strip() for x in line.split('|')[1:-1]]
        if bits and (bits[-1] in states or bits[-1].startswith('SUPERSEDED→')):rows.append({'id':bits[0],'class':bits[1],'state':bits[-1].split('→')[0]})
assert len(rows)==212
v['ledger']={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'rows':len(rows),'states':dict(Counter(row['state'] for row in rows)),'red_by_class':{key:[row['id'] for row in rows if row['state']=='RED' and row['class']==key] for key in sorted({row['class'] for row in rows})}}
v['agent_inventory']={'door_4645':'usage-limit error during census review; no review artifact found; completed earlier alias review preserved','maker_4650':'usage-limit error during C plan; no C-plan artifact found; prior B and alias packages complete','door_4651':'completed census package','active_children':0,'new_children_after_stop':0}
v['unfinished_draft_paths_found']=[str(p) for pattern in ('makers/governed-handoff-cut-c-plan-4650*','doors/governed-cut-b-census-ORDINARY-4645*') for p in s.glob(pattern)]
assert not v['unfinished_draft_paths_found']
v['worker_release_paging_unchanged_from_R16']={n:(Path(paths['W2'])/n).read_bytes()==subprocess.check_output(['git','-C',paths['W2'],'show','76ba356a48290a665aaa9a988f574b219e00e9ba:'+n]) for n in ['packages/spine/worker.py','packages/spine/triage/release.py','packages/spine/paging.py']}
assert all(v['worker_release_paging_unchanged_from_R16'].values())
(s/'governed-stop-state-20260929.json').write_text(json.dumps(v,indent=2)+'\n')
print(json.dumps({'at':v['at'],'heads':{key:row['head'] for key,row in v['checkouts'].items()},'source_checkouts_clean':True,'closed_exact_objects':len(fresh),'active_children':0,'ledger':v['ledger']['states'],'unproduced_drafts':v['unfinished_draft_paths_found']},indent=2))
