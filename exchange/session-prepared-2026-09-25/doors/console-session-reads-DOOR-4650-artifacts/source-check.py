*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,hashlib
w=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform');a=Path(Path('/private/tmp/console-door4650-artifact-path.txt').read_text())
def git(*x):return subprocess.check_output(['git','-C',str(w),*x],text=True)
base='ac26388c7d8173a6d0942dbbfb351a58ace913b3';head='b2abf8b44cc3519be143d2609ed4fc9ba56fb5ca';reviewed='10c831b2fe4dadd0937f688d24eb10c58ea532d5';ancestor='ae19132e9342c684167a677b56b9b5387204d11e'
assert git('rev-parse','HEAD').strip()==head and git('status','--porcelain')==''
paths=['web/src/console/ConsoleShell.test.tsx','web/src/console/ConsoleShell.tsx'];assert git('diff','--name-only',base,head).splitlines()==paths
proof={}
for path in paths:
 current=git('show',head+':'+path);old=git('show',reviewed+':'+path)
 if path.endswith('ConsoleShell.tsx'):
  for line in ["import { LateDisposition } from './LateDisposition'\n",'          {card && <LateDisposition cardId={card} session={seat} />}\n']:
   assert old.count(line)==1;old=old.replace(line,'')
 assert old==current
 diffs=[git('diff','--unified=0',left,right,'--',path) for left,right in [(base,head),(ancestor,reviewed)]]
 proof[path]={'sha256':hashlib.sha256(current.encode()).hexdigest(),'exact_result_equivalence':True}
 for sign in '+-':
  sides=[[l for l in d.splitlines() if l.startswith(sign) and not l.startswith(sign*3)] for d in diffs]
  assert sides[0]==sides[1];proof[path][sign+'ordered_lines_equal']=True;proof[path][sign+'count']=len(sides[0])
 original=git('show',base+':'+path)
 if path.endswith('.test.tsx'):
  prefix=current.split('// PR-34 · 2026-09-28. Actual router and ordinary sign-in, no action controls.')[0].rstrip()+'\n'
  prefix=prefix.replace('import { act, fireEvent, render, screen, waitFor }','import { fireEvent, render, screen, waitFor }').replace('import { FREEZE_HOLD_MS, SessionRead }','import { FREEZE_HOLD_MS }')
  for l in ["import type { ComponentProps } from 'react'",*[f"import {{ {n} }} from './{n}'" for n in ['Dispatch','Escalations','Holds','Ledger','Quarantine']]]:prefix=prefix.replace(l+'\n','')
  assert prefix==original;proof[path]['every_preexisting_test_byte_preserved_except_imports']=True
 else:
  (a/'base-ConsoleShell.tsx').write_text(original);(a/'final-ConsoleShell.tsx').write_text(current)
proof['metadata']={'base':base,'head':head,'red':git('rev-parse','d4b43a09').strip(),'branch':git('branch','--show-current').strip(),'numstat':git('diff','--numstat',base,head),'diffcheck':git('diff','--check',base,head),'status':git('status','--porcelain'),'blobs':{p:git('rev-parse',head+':'+p).strip() for p in paths}}
(a/'source-equivalence.json').write_text(json.dumps(proof,indent=2)+'\n');(a/'reviewed.diff').write_text(git('diff',base,head))
print(json.dumps(proof,indent=2))
