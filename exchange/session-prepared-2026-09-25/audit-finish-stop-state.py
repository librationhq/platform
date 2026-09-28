*Landed copy: 7 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,subprocess,socket,os,collections
s=Path(__file__).parent
repos={'P':'~/Work/Libration AI Platform','C':'~/Work/.libration-platform-worktrees/claude-continuation-20260923','W1':'~/.codex/worktrees/percard-sort-door/Libration AI Platform','W2':'~/.codex/worktrees/platform-landing/Libration AI Platform','W3':'~/.codex/worktrees/records-part14/Libration AI Platform','W4':'~/.codex/worktrees/tripwire-anchor/Libration AI Platform'}
def git(p,*a):return subprocess.check_output(['git','-C',p,*a],text=True).strip()
states={k:{'path':p,'head':git(p,'rev-parse','HEAD'),'tree':git(p,'rev-parse','HEAD^{tree}'),'branch':git(p,'branch','--show-current'),'status':git(p,'status','--porcelain')} for k,p in repos.items()}
assert all(not v['status'] for k,v in states.items() if k!='C')
w=repos['W2'];base='173274fc65f5319a55b01d853965445498bf4ca2';head='76ba356a48290a665aaa9a988f574b219e00e9ba';assert states['W2']['head']==head
assert git(w,'rev-parse','codex/reviewed-local-integration-r15')==base
assert git(w,'diff','--name-only',base,head).splitlines()==['ARCHITECTURE_MAP.md','packages/spine/api/app.py','packages/spine/tests/test_deflection_channel.py']
ledger=Path(w,'exchange/CAPABILITY_LEDGER.md').read_text();rows=[]
for l in ledger.splitlines():
 if not l.startswith('| '):continue
 cells=[x.strip() for x in l.split('|')[1:-1]]
 if len(cells)==8 and cells[-1] in ['GREEN','AMBER','RED','WAITS-FOUNDER','SCOPE-PHASE-2','SCOPE-PHASE-4','SCOPE-PHASE-5','SUPERSEDED→G-J1-b2']:rows.append(cells)
assert len(rows)==212,len(rows)
counts=dict(collections.Counter(r[-1] for r in rows));assert counts['RED']==64
red={}
for r in rows:
 if r[-1]=='RED':red.setdefault(r[1],[]).append(r[0])
names=['spine-intake-test-pg',*[f'spine-intake-test-pg-{i}' for i in [1,2,3,4,5,6,7000,82,83,84]],'spine-scratch-pg']
q=subprocess.run(['docker','container','inspect','--format','{{.Id}} {{.Name}} {{.Created}}',*names],capture_output=True,text=True,timeout=30)
assert not q.stdout.strip() and q.returncode!=0 and len(q.stderr.splitlines())==len(names) and all('no such' in l.lower() for l in q.stderr.splitlines()),(q.returncode,q.stdout,q.stderr)
ports=[5501,5502,5503,5504,5505,5506,5507,12501,5583,5584,5585]
for port in ports:
 with socket.socket() as so:so.bind(('127.0.0.1',port))
for k in ['W2','W3','W4']:
 p=Path(repos[k],'web/node_modules');assert not p.exists() and not p.is_symlink(),str(p)
p=Path(repos['W1'],'web/node_modules');assert p.is_dir() and not p.is_symlink()
ordinary=json.loads((s/'doors/deflection-channel-ORDINARY-DOOR-4645-runtime-audit.json').read_text())
bypass=json.loads((s/'doors/deflection-channel-BYPASS-4651-artifacts/runtime-r1/result.json').read_text())
assert bypass['reaped'] and bypass['group_gone'] and not bypass['timeout'] and not bypass['observer_errors'] and bypass['source_unchanged'] and bypass['name_absent_after'] and bypass['port_free_after'] and all(x['absent'] for x in bypass['cleanup'])
for row in ordinary['runs']:
 r=row['receipt'];assert r['reaped'] and r['group_gone'] and all(x['absent'] for x in r['closure'])
roll=Path('~/.codex/sessions/2026/09/28/rollout-2026-09-28T03-10-09-01a0e4cf-a8dd-7192-a269-3dc3f201f094.jsonl')
with roll.open('rb') as f:f.seek(max(0,roll.stat().st_size-12000000));lines=f.read().splitlines()
for l in reversed(lines):
 try:r=json.loads(l)
 except (ValueError,UnicodeDecodeError):continue
 p=r.get('payload',{})
 if p.get('type')=='token_count' and p.get('info',{}).get('total_token_usage'):
  usage={'timestamp':r['timestamp'],'usage':p['info']['total_token_usage'],'scope':'Cumulative root only. Cached input and reasoning output are subsets; no child aggregate or dollar claim.'};break
else:raise AssertionError('no usage event')
(s/'root-usage-final-stop.json').write_text(json.dumps(usage,indent=2)+'\n')
out={'at':datetime.now(timezone.utc).isoformat(),'worktrees':states,'latest_fully_green_integration':base,'pending_candidate':head,'candidate_numstat':git(w,'diff','--numstat',base,head),'recorded_origin_main':git(w,'rev-parse','origin/main'),'origin_not_refetched_at_stop':True,'ledger_counts':counts,'red_by_class':red,'resource_preflight':{'names':names,'exit':q.returncode,'stdout':q.stdout,'stderr':q.stderr,'ports_bind_free':ports,'no_acquisition_or_removal':True},'reviewer_results_closed':True,'dependency_links_absent_real_target_retained':True,'usage':usage,'limits':'Known exact names/ports and recorded child groups only, not an assertion about unrelated host processes or unobserved historical resources.'}
(s/'final-stop-state-audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ['worktrees','resource_preflight','red_by_class']},indent=2))
