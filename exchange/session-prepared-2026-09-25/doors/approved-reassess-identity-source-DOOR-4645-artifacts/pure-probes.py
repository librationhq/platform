*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Read-only AST extraction; literal returned rows, not real DB/approval acts."""
import ast
import copy
from datetime import datetime,timezone
import json
from pathlib import Path
from uuid import UUID
ROOT=Path('~/.codex/worktrees/records-part14/Libration AI Platform')
source=(ROOT/'packages/spine/notify/reassess.py').read_text()
tree=ast.parse(source)
names={'reassess_notice','_approved_people','_candidate_people'}
nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
class AssessmentReached(Exception):pass
assess_calls=[]
def reached(*a,**k):assess_calls.append(k);raise AssessmentReached()
g=dict(UUID=UUID,datetime=datetime,json=json,CRITERIA_VERSION='criteria/v1',assert_session_tenant=lambda *a:None,_assess=reached)
exec(compile(ast.Module(body=nodes,type_ignores=[]),'<exact-source-extracted-functions>','exec'),g)
T='00000000-0000-4000-8000-000000000001';C='00000000-0000-4000-8000-000000000002';N='00000000-0000-4000-8000-000000000003';A='00000000-0000-4000-8000-000000000004';S='00000000-0000-4000-8000-000000000005'
class Conn:
    def __init__(self,rows):self.rows=iter(rows);self.queries=[]
    def cursor(self):return self
    def __enter__(self):return self
    def __exit__(self,*a):pass
    def execute(self,q,p):self.queries.append((q,p))
    def fetchone(self):return next(self.rows)
def base():return [[C,False,0],['approved',A,C,{'snapshot_id':S}],['criteria/v1',1,[],C,False]]
cases=[]
def test(name,edit,expected):
    rows=base();edit(rows);conn=Conn(rows);assess_calls.clear()
    try:g['reassess_notice'](conn,tenant_id=T,card_id=C,notice_id=N,entities=[],now=datetime(2026,1,1,tzinfo=timezone.utc));out='unexpected-return'
    except AssessmentReached:out='valid-binding-reached-assessment'
    except ValueError as e:out=str(e)
    matched=expected in out
    cases.append(dict(case=name,result=out,matched=matched,assess_calls=len(assess_calls),query_count=len(conn.queries)))
test('valid-baseline',lambda r:None,'valid-binding-reached-assessment')
test('malformed-snapshot-UUID',lambda r:r[1][3].update(snapshot_id='fictional-sensitive-not-a-uuid'),'approved baseline binding is unavailable or inconsistent')
test('non-string-snapshot-UUID',lambda r:r[1][3].update(snapshot_id=True),'approved baseline binding is unavailable or inconsistent')
test('missing-snapshot-field',lambda r:r[1][3].clear(),'approved baseline binding is unavailable or inconsistent')
test('missing-approval-artifact',lambda r:r[1].__setitem__(3,None),'approved baseline binding is unavailable or inconsistent')
test('different-approval-card',lambda r:r[1].__setitem__(2,N),'approved baseline binding is unavailable or inconsistent')
test('different-snapshot-card',lambda r:r[2].__setitem__(3,N),'approved baseline binding is unavailable or inconsistent')
test('harm-correction-snapshot',lambda r:r[2].__setitem__(4,True),'approved baseline binding is unavailable or inconsistent')
test('missing-snapshot-row',lambda r:r.__setitem__(2,None),'approved baseline binding is unavailable or inconsistent')
test('missing-current-approval',lambda r:r[1].__setitem__(1,None),'no approved baseline')
test('active-notice',lambda r:r[1].__setitem__(0,'notice_active'),'the notice is ACTIVE')
test('pending-notice',lambda r:r[1].__setitem__(0,'pending_approval'),'only a standing APPROVED')
test('confession-notice',lambda r:r[0].__setitem__(1,True),'CONFESSION')
assert all(c['matched'] and c['assess_calls']==int(c['case']=='valid-baseline') for c in cases)
assert all('fictional-sensitive-not-a-uuid' not in c['result'] for c in cases)
print(json.dumps(dict(scope='pure literal row fixtures; tenancy inert; no live RLS or approval production demonstrated',cases=cases,total=len(cases)),indent=2))
