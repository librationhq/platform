*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json,hashlib,subprocess,ast
s=Path(__file__).parent;p='~/Work/Libration AI Platform'
def git(*a):return subprocess.check_output(['git','-C',p,*a])
outputs=[]
for root in [Path('/private/tmp/door4651-recheck-v1akuswz/artifacts'),s/'doors/stopped-beat-watch-BYPASS-4645-artifacts/runtime']:
 for f in sorted(root.glob('*.json')):
  x=json.loads(f.read_text());o=x['observer'];rec={r['message_id']:r for r in x.get('receiver',{}).get('messages',[])};accepted=0
  assert len({a['attempt_id'] for a in o['attempts']})==len(o['attempts'])
  for m in o['messages']:
   attempts=[a for a in o['attempts'] if a['message_id']==m['message_id']]
   assert len(attempts)==m['attempt_count']<=m['max_attempts']
   if m['status']=='accepted':
    r=rec[m['message_id']];assert m['receipt']==r['receipt'] and m['payload']==r['payload']
    assert hashlib.sha256(json.dumps(m['payload'],sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()==m['receipt']['payload_sha256'];accepted+=1
   if m['kind']=='recovery' and attempts:
    opening=m['payload']['opening_message_id'];prior=[a for a in o['attempts'] if a['message_id']==opening and a['outcome']=='accepted'];assert prior
    terminal=[e['sequence'] for e in o['events'] if e['kind']=='attempt_result' and e['data'].get('attempt_id') in {a['attempt_id'] for a in prior}]
    starts=[e['sequence'] for e in o['events'] if e['kind']=='attempt_start' and e['data'].get('message_id')==m['message_id']]
    assert terminal and starts and min(terminal)<min(starts)
  assert not Path(x['policy']['state_dir']).exists() and not Path(x['policy']['socket_path']).exists()
  exits=[c['exit'] for c in x['children']];assert all(e==0 for e in exits) if f.name!='unreadable-singleton.json' else exits.count(4)==1 and all(e in [0,4] for e in exits)
  extra={}
  if f.name=='primary.json':
   assert x['fresh']['mark']>x['first']['mark'];assert len(o['runs'])==2 and len(o['episodes'])==2 and accepted==3
   assert len(x['before_restart']['episodes'])==1 and x['before_restart']['episodes'][0]['state']=='completion_resumed';extra={'actual_worker_marks_advance':True}
  if f.name=='continued.json':
   marks=[sample['mark'] for sample in x['samples']];assert len(marks)==8 and all(a<b for a,b in zip(marks,marks[1:]));assert not o['episodes'];extra={'advancing_marks':len(marks)}
  if f.name=='unknown-order-exhaustion.json':assert [m['status'] for m in o['messages']]==['accepted','accepted','exhausted','blocked_on_unaccepted_opening'] and [m['attempt_count'] for m in o['messages']]==[3,1,4,0]
  outputs.append({'source':str(f),'observations':len(o['observations']),'episodes':len(o['episodes']),'accepted_payload_receipt_digest_equal':accepted,'children':len(exits),'exit_counts':{str(n):exits.count(n) for n in set(exits)},'recovery_order_verified':True,'owned_state_socket_absent':True,**extra})
ordinary=Path('/private/tmp/door4651-recheck-v1akuswz');commands=json.loads((ordinary/'commands.json').read_text());assert {c['name']:c['exit'] for c in commands}=={'resources-before':0,'red':1,'final':0,'map':0,'all-five':0,'owned-cleanup':0,'resources-after':0,'volume-after-0':1,'closure':0}
assert (ordinary/'resources-after.txt').read_text().strip()=='' and 'no such volume' in (ordinary/'volume-after-0.txt').read_text().lower()
assert 'Ran 36 tests in 86.940s' in (ordinary/'final.txt').read_text()
mods=json.loads((s/'doors/stopped-beat-watch-BYPASS-4645-artifacts/existing-checks-before-after.json').read_text());print('existing module inventory shape',type(mods).__name__)
oldtree={line.split(b'\t',1)[1]:line.split(b'\t',1)[0] for line in git('ls-tree','-r','ac26388c7d8173a6d0942dbbfb351a58ace913b3').splitlines()};newtree={line.split(b'\t',1)[1]:line.split(b'\t',1)[0] for line in git('ls-tree','-r','1296b7a713ce12330c27061ddc690c1bc7cdef22').splitlines()};changed=[k.decode() for k,v in oldtree.items() if newtree.get(k)!=v];assert changed==['ARCHITECTURE_MAP.md'];assert len(newtree)-len(oldtree)==6
outputs.append({'base_entries':len(oldtree),'existing_identical':len(oldtree)-len(changed),'existing_changed':changed,'added':len(newtree)-len(oldtree),'owned_container_volume_absence_output_checked':True})
(s/'watcher-parent-final-door-artifact-audit.json').write_text(json.dumps(outputs,indent=2)+'\n');print(json.dumps(outputs,indent=2))
base='ac26388c7d8173a6d0942dbbfb351a58ace913b3';ae='ae19132e9342c684167a677b56b9b5387204d11e';old='10c831b2fe4dadd0937f688d24eb10c58ea532d5';head='b2abf8b44cc3519be143d2609ed4fc9ba56fb5ca'
results={}
for path in ['web/src/console/ConsoleShell.tsx','web/src/console/ConsoleShell.test.tsx']:
 a=git('show',old+':'+path);b=git('show',head+':'+path)
 if path.endswith('ConsoleShell.tsx'):
  for line in [b"import { LateDisposition } from './LateDisposition'\n",b'          {card && <LateDisposition cardId={card} session={seat} />}\n']:assert a.count(line)==1;a=a.replace(line,b'')
 assert a==b
 def signs(before,after):
  d=git('diff','--unified=0',before,after,'--',path).splitlines();return [[l for l in d if l.startswith(sign) and not l.startswith(sign*3)] for sign in [b'+',b'-']]
 assert signs(ae,old)==signs(base,head)
 results[path]={'expected_complete_bytes_equal':True,'ordered_added_removed_equal':True,'sha256':hashlib.sha256(b).hexdigest()}
raw=(s/'makers/console-session-reads-MAKER-4644.md').read_bytes();assert hashlib.sha256(raw[:165052]).hexdigest()=='f6fa7826879fc05154a15b8ff369f12f879dca96b5ff64402c4a1f1fcdef1036'
oldtests=git('show',base+':web/src/console/ConsoleShell.test.tsx').decode();newtests=git('show',head+':web/src/console/ConsoleShell.test.tsx').decode();prefix=newtests.split('// PR-34 ·')[0].rstrip()+'\n'
prefix=prefix.replace('act, fireEvent','fireEvent').replace('FREEZE_HOLD_MS, SessionRead','FREEZE_HOLD_MS')
for line in ["import type { ComponentProps } from 'react'",*["import { "+n+" } from './"+n+"'" for n in ['Dispatch','Escalations','Holds','Ledger','Quarantine']]]:prefix=prefix.replace(line+'\n','')
assert prefix==oldtests
results['original_test_bytes_preserved_except_extended_imports']=True;results['original_report_prefix_preserved']=True
(s/'console-session-parent-source-audit.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results,indent=2))
