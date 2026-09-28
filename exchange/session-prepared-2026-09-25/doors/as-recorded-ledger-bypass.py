*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Root independent in-memory semantic probe; no database or maker-test imports."""
from pathlib import Path
from datetime import datetime,timedelta,timezone
from types import SimpleNamespace,ModuleType
import sys,subprocess,hashlib,json,uuid,copy,ast
sys.dont_write_bytecode=True
s=Path(__file__).parent.parent;w=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform');head='7ef5c855734d926c152624986eb66adfa2ca677c';base='0ae8471493caf1601b450aa4cb9a6fc67549a374'
def blob(rev,p):return subprocess.check_output(['git','-C',str(w),'show',rev+':'+p])
path='packages/spine/console/ledger.py';source=blob(head,path)
sys.path.insert(0,str(w));m=ModuleType('independent_as_recorded_probe');m.__file__=head+':'+path;sys.modules[m.__name__]=m;exec(compile(source,m.__file__,'exec'),m.__dict__)
T=uuid.UUID('00000000-0000-4000-8000-000000005291');T2=uuid.UUID('00000000-0000-4000-8000-000000005292');A=uuid.UUID('a0000000-0000-4000-8000-000000005291');B=uuid.UUID('b0000000-0000-4000-8000-000000005292');stamp=datetime(2026,8,1,tzinfo=timezone.utc);observed=stamp+timedelta(days=1)
cols=['observed_at','event_id','tenant_id','seq','card_id','literal','actor_type','actor_ref','payload','canonical_bytes','prev_hash','row_hash','recorded_at']
def fixture():
 rows=[];prev=b''
 for seq,card,when in [(1,A,stamp-timedelta(seconds=1)),(2,A,stamp+timedelta(seconds=1)),(3,A,stamp),(4,B,stamp+timedelta(seconds=2))]:
  payload={'private_note':'fictional-secret-value','supersedes_seq':1 if seq>1 else None};literal='claim.reratified' if seq==2 else 'notice.drafted'
  envelope={'tenant_id':str(T),'seq':seq,'card_id':str(card),'literal':literal,'actor':{'type':'system_job','ref':'fixture-reader'},'payload':payload};raw=json.dumps(envelope,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode();rh=hashlib.sha256(prev+raw).digest()
  rows.append(dict(zip(cols,[observed,uuid.uuid5(A,str(seq)),T,seq,card,literal,'system_job','fixture-reader',payload,raw,prev or None,rh,when])));prev=rh
 return rows
class Connection:
 def __init__(self,rows,tenant=T,append_after_fetch=False):self.rows=copy.deepcopy(rows);self.tenant=tenant;self.queries=[];self.reads=0;self.append_after_fetch=append_after_fetch
 def cursor(self):return Cursor(self)
class Cursor:
 def __init__(self,c):self.c=c;self.description=[]
 def __enter__(self):return self
 def __exit__(self,*args):pass
 def execute(self,sql,params=None):
  self.c.queries.append((sql,params));self.sql=sql
  if sql=='SELECT spine.current_tenant()':return
  assert 'FROM spine.events' in sql and 'WHERE tenant_id = %(t)s' in sql and 'ORDER BY seq' in sql,(sql,params)
  assert params=={'t':str(T)},params
  self.c.reads+=1;assert self.c.reads==1,'second event read would mix snapshots';self.description=[SimpleNamespace(name=k) for k in cols]
 def fetchone(self):assert self.sql=='SELECT spine.current_tenant()';return (self.c.tenant,)
 def fetchall(self):
  materialized=[tuple(r[k] for k in cols) for r in self.c.rows]
  if self.c.append_after_fetch:self.c.rows.append(copy.deepcopy(self.c.rows[-1]))
  return materialized
observations=[]
def get(rows=None,cut=stamp,card=A,tenant=T,append=False):
 c=Connection(fixture() if rows is None else rows,tenant,append);r=m.read_ledger_as_recorded(c,tenant_id=str(T),card_id=str(card),recorded_before=cut);assert c.reads==1;assert r.chain_at_read.at==r.observed_at==observed;return r,c
def record(name,value):observations.append({'case':name,'passed':True,'observation':value})
r,c=get();assert [e.seq for e in r.entries]==[1,3];assert r.chain_at_read.entries==4 and r.chain_at_read.breaks==0;record('inclusive_nonmonotone_time_and_other_card',[e.seq for e in r.entries])
r,_=get(cut=stamp+timedelta(seconds=1));assert [e.seq for e in r.entries]==[1,2,3];assert r.entries[1].literal=='claim.reratified';record('later_cutoff_keeps_literal_without_last_verdict_projection',[e.seq for e in r.entries])
r,_=get(cut=stamp.astimezone(timezone(timedelta(hours=-7))));assert r.recorded_before==stamp and [e.seq for e in r.entries]==[1,3];record('offset_equivalence',r.recorded_before.isoformat())
r,_=get(card=str(A).upper());assert r.card_id==str(A);record('upper_case_uuid_normalized',r.card_id)
r,_=get(cut=stamp-timedelta(days=2));assert r.entries==[] and r.selection=='no matching sealed entries' and r.chain_at_read.entries==4;record('empty_selection_still_checks_current_full_chain',r.model_dump(mode='json'))
for index,name in [(1,'post_cutoff_same_card_break'),(3,'post_cutoff_other_card_break')]:
 rows=fixture();rows[index]['canonical_bytes']+=b' ';r,_=get(rows);assert [e.seq for e in r.entries]==[1,3] and r.chain_at_read.breaks>0;record(name,{'breaks':r.chain_at_read.breaks,'first':r.chain_at_read.first_break})
r,c=get(append=True);assert len(c.rows)==5 and r.chain_at_read.entries==4 and [e.seq for e in r.entries]==[1,3];record('one_materialized_snapshot_despite_later_cursor_storage_change',{'event_selects':c.reads,'walked':r.chain_at_read.entries})
for context,name in [(None,'absent_context'),(T2,'wrong_context')]:
 c=Connection(fixture(),context)
 try:m.read_ledger_as_recorded(c,tenant_id=str(T),card_id=str(A),recorded_before=stamp)
 except ValueError as e:assert c.reads==0;record(name,{'exception':type(e).__name__,'event_selects':c.reads})
 else:raise AssertionError(name+' accepted')
for card,name,rows in [('not-a-card','malformed_card',fixture()),(str(uuid.uuid5(B,'unavailable')),'unavailable_card',fixture()),(str(A),'no_sealed_rows',[])]:
 c=Connection(rows)
 try:m.read_ledger_as_recorded(c,tenant_id=str(T),card_id=card,recorded_before=stamp)
 except LookupError:record(name,{'exception':'LookupError','event_selects':c.reads})
 else:raise AssertionError(name+' accepted')
c=Connection(fixture())
try:m.read_ledger_as_recorded(c,tenant_id=str(T),card_id=str(A),recorded_before=stamp.replace(tzinfo=None))
except ValueError:assert not c.queries;record('naive_cutoff_before_query',{'queries':0})
else:raise AssertionError('naive accepted')
r,_=get();j=r.model_dump(mode='json');assert 'fictional-secret-value' not in json.dumps(j);assert r.entries[0].payload_keys==['private_note','supersedes_seq'];assert r.basis=='stored sealed-event recorded_at' and r.chain_scope=='tenant chain at read time; not a historical prefix proof';assert set(r.not_established)=={'commit-time visibility','pending or unsealed facts','graph or membership history','past or current card state','externally authenticated event time'};assert r.chain_at_read.checked==['canonical','chain'] and r.chain_at_read.unchecked==['merkle','timestamp','coverage'];record('payload_values_absent_and_scope_explicit',j)
# Separate byte conservation, not a substitute for runtime assertions.
assert source.startswith(blob(base,path));ap='packages/spine/api/console_api.py';old=blob(base,ap).decode();new=blob(head,ap).decode()
def defs(text):
 lines=text.splitlines(keepends=True);return {n.name:''.join(lines[min([n.lineno]+[d.lineno for d in n.decorator_list])-1:n.end_lineno]) for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
o,n=defs(old),defs(new);assert all(n[k]==v for k,v in o.items()) and set(n)-set(o)=={'console_card_ledger_as_recorded'}
changed=subprocess.check_output(['git','-C',str(w),'diff','--name-only',base,head],text=True).splitlines();assert set(changed)=={'ARCHITECTURE_MAP.md',ap,path,'packages/spine/tests/test_ledger_as_recorded.py'}
result={'source':head,'base':base,'observations':observations,'all_passed':True,'source_conservation':{'whole_old_ledger_exact_prefix':True,'old_api_definitions_equal':len(o),'four_paths':changed},'scope':'Independent in-memory SQL cursor model exercises exact Git-object helper and unchanged real tenant guard/chain walker. No maker test imports, DB, real route authorization execution, concurrency measurement or full AC9 claim.'}
(s/'doors/as-recorded-ledger-bypass-observations.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'source':head,'passed':len(observations),'old_api_definitions_equal':len(o),'all_passed':True}))
