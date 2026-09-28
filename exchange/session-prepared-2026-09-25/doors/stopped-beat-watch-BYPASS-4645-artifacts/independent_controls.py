*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import os, sys, json, tempfile
from pathlib import Path
from dataclasses import replace
from datetime import datetime,timezone
sys.path.insert(0,'~/.codex/worktrees/platform-landing/Libration AI Platform')
from packages.spine.operations import beat_watch as b
from packages.spine.operations.alert_port import Outcome
out=[]
def stamp(v): return datetime.fromtimestamp(1767225600+v,timezone.utc).isoformat()
p=b.Policy('fictional-bypass-4645',1,10,2,10,.1,1,1,.3,1,3,True)
def config(path): return b.Config('fictional-bypass-4645','00000000-0000-4000-8000-000000004645','epoch-one',True,stamp(0),'fictional_local',str(path),p,'fictional-receiver-4645',str(path/'r.sock'))
def sample(mono,db,mark=None,outcome='read'):
 return dict(outcome=outcome,observed_tenant_id='00000000-0000-4000-8000-000000004645' if outcome=='read' else None,mark=stamp(mark) if mark is not None else None,db_time=stamp(db),mono_start=mono,mono_end=mono+.01)
def pair(c,a,z,episode=None):
 _,t=b.evaluate(c,a,{},episode); return b.evaluate(c,z,t,episode)
def save(name,d,t=None): out.append(dict(case=name,decision=d,timing=t))
c=config(Path('/tmp/bypass4645-pure'))
for db,reason in [(9.999,None),(10,'no_completed_beat_recorded')]:
 d,t=pair(c,sample(0,db-2.02,0),sample(2.02,db,0)); assert d['reason']==reason;save('source_age_'+str(db),d,t)
d,t=pair(c,sample(0,1000,0),sample(1,1001,0));assert d['reason'] is None;save('old_source_requires_corroboration',d,t)
d,t=pair(c,sample(0,1000,2000),sample(10.02,1001,2000));assert d['reason']=='unchanged_completion_with_clock_uncertainty' and not d['recover'];save('observed_not_source_age',d,t)
future=replace(c,expected_since=stamp(500))
_,t=b.evaluate(future,sample(0,100),{});d,t=b.evaluate(future,sample(401,501),t);assert d['reason'] is None and t['null_observed_seconds']==0;save('straddle_one_second',d,t)
d,t=b.evaluate(future,sample(410,510),t);assert d['reason']=='no_first_completion_observed' and t['null_observed_seconds']<10;save('startup_exact_boundary',d,t)
_,t=b.evaluate(c,sample(0,100,0),{});_,t=b.evaluate(c,sample(20,120,None,'source_unreadable'),t);d,t=b.evaluate(c,sample(30,130,0),t);assert d['reason'] is None and d['unchanged_seconds']==0;save('gap_is_not_coverage',d,t)
d,t=b.evaluate(c,sample(900,1000,0),dict(null_observed_seconds=3));assert d['reason'] is None and d['unchanged_seconds']==0;save('new_run_not_coverage',d,t)
episode=dict(source_epoch=c.source_epoch,opening_mark=stamp(0))
for name,second,chosen,expected in [('old_progress',sample(2,102,1),c,False),('equal_baseline',sample(2,102,0),c,False),('future',sample(2,102,103),c,False),('fresh',sample(2,102,101),c,True),('generation_changed',sample(2,102,101),replace(c,configured_generation='epoch-two'),False),('policy_changed',sample(2,102,101),replace(c,policy=replace(p,policy_id='policy-two')),False)]:
 d,t=pair(chosen,sample(0,100,0),second,episode);assert d['recover']==expected;save('recovery_'+name,d,t)
class Port:
 def __init__(self,kind):self.kind=kind;self.seen=[]
 def submit(self,message):self.seen.append(message['message_id']);return Outcome(self.kind,'ordinary_fixture')
with tempfile.TemporaryDirectory(prefix='bw4645-',dir='/tmp') as directory:
 path=Path(directory); c=config(path);b.initialize(c);j=b.Journal(c)
 try:
  t=b.record_observation(j,c,'fixture',sample(0,100,0),{});b.record_observation(j,c,'fixture',sample(3,103,0),t)
  v=j.export(); e=v['episodes'][0]; opening=v['messages'][0]['message_id']
  recovery=b.message_event(c,e,'recovery',sample(4,104,104),'fresh_completion_resumed');j.append([recovery])
  spy=Port('refused')
  b.dispatch_pending(j,replace(c,enabled=False),'disabled',spy,{})
  b.dispatch_pending(j,replace(c,mode='observation_only',receiver_id=None,socket_path=None),'only',spy,{})
  assert spy.seen==[] and j.export()['attempts']==[]
  save('disabled_and_observation_only_pending_submit_none',j.export())
  b.dispatch_pending(j,c,'refused',spy,{})
  assert spy.seen==[opening] and j.export()['messages'][1]['attempt_count']==0
  unknown=Port('unknown');b.dispatch_pending(j,c,'unknown',unknown,{})
  assert unknown.seen==[opening] and j.export()['messages'][1]['attempt_count']==0
  j.close();j=b.Journal(c)
  assert j.export()['messages'][0]['status']=='unknown'
  b.dispatch_pending(j,c,'unknown',unknown,{})
  b.dispatch_pending(j,c,'over_cap',unknown,{})
  v=j.export(); assert v['messages'][0]['attempt_count']==3 and v['messages'][0]['status']=='exhausted'
  assert v['messages'][1]['status']=='blocked_on_unaccepted_opening' and v['messages'][1]['attempt_count']==0
  assert len({a['attempt_id'] for a in v['attempts']})==3 and {a['message_id'] for a in v['attempts']}=={opening}
  j.close();j=b.Journal(c);assert j.export()['messages'][0]['attempt_count']==3
  save('refused_unknown_exhaustion_persist_without_recovery_dispatch',j.export())
 finally:j.close()
 assert (path/'observer.lock').exists()
assert not path.exists()
print(json.dumps(dict(cases=out,checks=len(out),resource_removed=str(path)),indent=2))
