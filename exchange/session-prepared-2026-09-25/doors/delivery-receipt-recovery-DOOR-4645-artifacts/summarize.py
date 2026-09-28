*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json,collections,hashlib,subprocess,datetime
A=Path(__file__).parent
S=A.parent.parent
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform')
obs=json.loads((A/'final-observations.json').read_text())
audit=json.loads((A/'source-audit.json').read_text())
cells={(x['channel'],x['origin'],x['word']):x for x in audit['independent_model_cells']}
matrix=[x for x in obs if x['case']=='matrix']; assert len(matrix)==64
for x in matrix:
 e=cells[(x['channel'],x['origin'],x['word'])]
 assert bool(x['error']) != e['admitted'],x
 assert x['after']['state']==e['state'],x
 assert x['suppression_delta']==int(e['suppression']),x
 assert x['event_delta']==int(e['state']!=x['origin'])+int(e['suppression']),x
 if e['state']==x['origin']: assert x['before']==x['after'],x
summary={'observations':len(obs),'case_counts':dict(collections.Counter(x['case'] for x in obs)),'matrix_cells':len(matrix),'admitted':sum(not bool(x['error']) for x in matrix),'refused':sum(bool(x['error']) for x in matrix),'state_moves':sum(x['before']['state']!=x['after']['state'] for x in matrix),'primary_identities':sum(not x['error'] and x['before']==x['after'] for x in matrix),'email_suppression_cells':sum(x['suppression_delta'] for x in matrix),'refused_but_suppressed':sum(bool(x['error']) and x['suppression_delta']==1 for x in matrix),'all_matrix_observations_match_separate_literal_oracle':True}
small=[]
for x in obs:
 if x['case']=='matrix': continue
 y={k:v for k,v in x.items() if k not in ['row','before','after','primary','sibling','delivery','other_rows','events']}
 for k in ['row','primary','sibling','delivery']:
  if k in x:y[k+'_state']=x[k]['state']
 if 'other_rows' in x:y['other_rows_states']=[z['state'] for z in x['other_rows']]
 small.append(y)
summary['non_matrix']=small
(A/'observation-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
resources=[]
for phase in ['red','final','boundary']:
 d=json.loads((A/f'{phase}-ownership.json').read_text()); assert d['current'] is None
 r=json.loads((A/f'{phase}-result.json').read_text()); assert r['closed_count']==r['owned_count'] and r['final_name_absent'] and r['final_port_free']==10146
 for o in d['owned']:
  assert len(o['closure'])==1+len(o['volumes']) and all(c['absent'] for c in o['closure'])
  for c in o['closure']:
   calls=[q for q in d['commands'] if q['argv'][-1]==c['id'] and 'inspect' in q['argv']]
   last=calls[-1]; assert last['exit']==1 and ('no such object' if c['kind']=='container' else 'no such volume') in last['stderr'].lower()
  resources.append({'phase':phase,**o})
assert len(resources)==7 and len({o['id'] for o in resources})==7
release={'resources':resources,'container_count':7,'volume_count':7,'all_positive_absence_in_owned_raw_logs':True,'final_name_absent':True,'final_port_free':10146,'lease_released_at':json.loads((A/'boundary-result.json').read_text())['completed'],'new_probe_after_release':False}
(A/'resource-release.json').write_text(json.dumps(release,indent=2)+'\n')
inputs=[]
for p in [S/'briefs/delivery-receipt-recovery-DOOR-4645.md',S/'makers/delivery-receipt-recovery-MAKER-4650.md',S/'makers/delivery-receipt-recovery-MAKER-4650-artifacts/manifest-final.json']:
 b=p.read_bytes();inputs.append({'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
(A/'input-receipts.json').write_text(json.dumps(inputs,indent=2)+'\n')
status=subprocess.check_output(['git','-C',str(W),'status','--porcelain'],text=True); assert not status
head=subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD'],text=True).strip();assert head=='2e140b58cd1e5432bf1260c780740799262f2356'
(A/'final-source-release.json').write_text(json.dumps({'head':head,'status':status,'branch':subprocess.check_output(['git','-C',str(W),'branch','--show-current'],text=True).strip(),'at':datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2)+'\n')
print(json.dumps(summary,indent=2));print(json.dumps(inputs,indent=2));print('Resource closure: 7 exact IDs / 7 actual volumes; clean source release')
