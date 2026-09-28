*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import sys,json
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,'~/.codex/worktrees/records-part14/Libration AI Platform')
from packages.spine.notify.reassess import _approved_people,_candidate_people
ref='00000000-0000-4000-8000-000000004645'
class Rows:
 def __init__(self,s):self.s=s
 def execute(self,*args):pass
 def fetchall(self):return [(ref,self.s)]
observed=[]
for label,s,accepted in [('control-only','\x00',False),('combining-mark','\u0301',True),('visible-with-control','A\x00',True)]:
 for kind in ['approved','candidate']:
  try:
   if kind=='approved':got=_approved_people(Rows(s),tenant_id=ref,traces=[{'reason_refs':[ref],'reason_count':1}],count=1)
   else:got=_candidate_people({'recipient_count':1,'audience':SimpleNamespace(people=(SimpleNamespace(member_ref=s),))})
  except ValueError as e:assert not accepted;assert str(e)==kind+' audience identity evidence is unavailable or inconsistent';result='refused-fixed-text'
  else:assert accepted and got=={s};result='accepted-exact'
  observed.append({'case':label,'boundary':kind,'result':result})
print(json.dumps({'scope':'pure supplied boundary values, not DB-ingestion or all-Unicode rendering guarantee','cases':observed},indent=2))
