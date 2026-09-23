"""Bind preserved evidence without rerunning a fixture or changing its history."""
import ast
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda name:json.loads((HERE/name).read_text())
manifest=read('source-manifest.json')
selected={n:HERE/'files'/n for n in manifest['own_targets']}
for n,p in selected.items():assert sha(p)==manifest['files'][n]['candidate_sha256']
records={}
for name in ['tests-run01','tests-run02','tests-run03','entry-baseline',
             'entry-baseline-withdrawal02','post-entry-gap01','app-role01',
             'starvation-red01','starvation-green01','liveness-compat01']:
    r=read(name+'/results.json')
    records[name]={k:r[k] for k in ('run','success','seconds','input_count','post_run_inputs_unchanged','owned_worker_absent') if k in r}
    records[name]['failures']=len(r.get('failures',[]))
    records[name]['errors']=len(r.get('errors',[]))
    records[name]['result_sha256']=sha(HERE/name/'results.json')
    if (HERE/name/'inputs.json').exists():records[name]['inputs_sha256']=sha(HERE/name/'inputs.json')
for name in ('starvation-green01','liveness-compat01'):
    for n,p in selected.items():assert sha(HERE/name/'files'/n)==sha(p)

def function(p,name):
    node=next(n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef) and n.name==name)
    return ast.dump(node,include_attributes=False)
unchanged={}
for name in ('run_send','_drive_queued','_begin_delivery','_move'):
    old=HERE/'post-entry-gap01/files/packages/spine/notify/send.py'
    new=selected['packages/spine/notify/send.py']
    unchanged[name]=function(old,name)==function(new,name)
assert all(unchanged.values())
assert sha(HERE/'post-entry-gap01/files/packages/spine/notify/dispatch.py')==sha(selected['packages/spine/notify/dispatch.py'])
crash=read('candidate-run02/results.json')
crash_rows=[]
for c in crash['cases']:
    r=c['after_fold_and_worker']
    crash_rows.append({'scenario':c['scenario'],'process_returncode':c['process']['returncode'],
                      'outbox':r['outbox_state'],'notice':r['notice_state'],
                      'deliveries':r['delivery_states'],'fake_provider_calls':r['provider_calls']})
gap=read('post-entry-gap01/results.json')
assert len(gap['failures'])==3 and not gap['errors']
gap_rows=[{'kind':o['kind'],'calls':len(o['adapter_calls']),
           'notice_dispatched_staging_rows':o['post'][3],
           'invalidation_committed_before_call':o['intervening_invalidation_committed']}
          for o in gap['observations']]
assert all(o['calls']==1 and o['notice_dispatched_staging_rows']==1 for o in gap_rows)
starvation=read('starvation-green01/results.json')['observations'];counts=starvation['receipt']
assert counts['scanned']==102 and counts['incomplete']==101 and counts['acknowledged']==1
assert counts['scanned']==sum(counts[n] for n in ('not_acquired','pending','quarantined','unavailable','incomplete','acknowledged'))
assert len(counts['acknowledged_outbox_ids'])==counts['acknowledged']
record={
    'status':'Frozen bounded recovery preparation; full dispatch and strict AC2/AC10 remain RED/incomplete',
    'source_manifest_sha256':sha(HERE/'source-manifest.json'),'runs':records,
    'final_source_runs':['starvation-green01','liveness-compat01'],
    'pre_liveness_source_runs':['tests-run03','candidate-run02','app-role01','post-entry-gap01'],
    'strict_fence_observations':gap_rows,
    'final_vs_gap_function_AST_unchanged':unchanged,
    'final_vs_gap_dispatch_bytes_unchanged':True,
    'process_death_pre_liveness':crash_rows,
    'real_lease_expiry':crash['expiry_witness'],'real_fold':crash['fold_result'],
    'starvation_final_counts':counts,
    'starvation_final_seconds':{'activation':starvation['activation_seconds'],'receipt':starvation['receipt_seconds']},
    'no_production_SLO':True,
    'runtime_stop':'After final seven-method fixture and input verification. No additional runtime after founder migration allocation instruction.',
    'numbering':'Historical source composition uses 0125–0128; root 0124→0125 instruction collides with this stack and requires a separately versioned/requalified successor. No numbers rewritten here.',
    'authored_but_not_executed_after_stop':['candidate_probe.py --followthrough-only (liveness successor)', 'app_role_probe.py (aggregate receipt successor)'],
    'maker_evidence_only':True,'no_full_oracle_or_enactment':True}
assert not (HERE/'evidence-summary.json').exists()
(HERE/'evidence-summary.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({'source_manifest_sha256':record['source_manifest_sha256'],
                  'summary_sha256':sha(HERE/'evidence-summary.json'),
                  'strict_fence_red_cases':len(gap_rows),'final_count_conservation':True},indent=2))
