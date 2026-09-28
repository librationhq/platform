*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import os,sys,pathlib,subprocess,json,traceback
W=pathlib.Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
S=pathlib.Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
E=S/'doors/store-terminal-holds-REVIEW-4651-artifacts';E.mkdir(exist_ok=True)
os.environ['SPINE_TEST_WORKER']='4651';os.environ['PYTHONDONTWRITEBYTECODE']='1';sys.path.insert(0,str(W))
from packages.spine.tests import db_util
import psycopg
owned=False;volumes=[];events=[]
def dock(*args):
 p=subprocess.run(['docker',*args],capture_output=True,text=True)
 events.append(dict(argv=['docker',*args],exit=p.returncode,stdout=p.stdout,stderr=p.stderr));return p
assert db_util.CONTAINER=='spine-intake-test-pg-4651'
p=dock('container','inspect',db_util.CONTAINER)
assert p.returncode!=0 and 'No such container' in p.stderr
# Cleanup is registered before acquisition; only this absent worker identity is ours.
try:
 owned=True
 try:db_util.start_db()
 finally:
  p=dock('container','inspect',db_util.CONTAINER)
  if p.returncode==0:
   volumes=[m['Name'] for m in json.loads(p.stdout)[0]['Mounts'] if m['Type']=='volume']
 with psycopg.connect(db_util.DSN,autocommit=True) as admin:
  print('SERVER',admin.execute('SELECT version(), current_user').fetchone(),flush=True)
  admin.execute('CREATE TABLE public.review4651_parent (id integer PRIMARY KEY, admitted boolean NOT NULL DEFAULT false, revision bigint NOT NULL DEFAULT 0)')
  admin.execute('CREATE TABLE public.review4651_child (id integer PRIMARY KEY, parent integer NOT NULL REFERENCES public.review4651_parent(id))')
  for n,(isolation,method) in enumerate([('REPEATABLE READ','lock_only'),('REPEATABLE READ','noop'),('REPEATABLE READ','increment'),('READ COMMITTED','noop')],1):
   admin.execute('INSERT INTO public.review4651_parent (id) VALUES (%s)',(n,))
   before=admin.execute('SELECT ctid::text,xmin::text,revision FROM public.review4651_parent WHERE id=%s',(n,)).fetchone()
   record=dict(isolation=isolation,method=method,before=before)
   with psycopg.connect(db_util.DSN,autocommit=True) as first, psycopg.connect(db_util.DSN,autocommit=True) as second:
    first.execute('BEGIN ISOLATION LEVEL '+isolation)
    record['first_snapshot_children']=first.execute('SELECT count(*) FROM public.review4651_child WHERE parent=%s',(n,)).fetchone()[0]
    with second.transaction():
     if method=='lock_only':second.execute('SELECT id FROM public.review4651_parent WHERE id=%s FOR NO KEY UPDATE',(n,)).fetchone()
     elif method=='noop':second.execute('UPDATE public.review4651_parent SET revision=revision WHERE id=%s',(n,))
     else:second.execute('UPDATE public.review4651_parent SET revision=revision+1 WHERE id=%s',(n,))
     second.execute('INSERT INTO public.review4651_child (id,parent) VALUES (%s,%s)',(n,n))
    record['after_second']=admin.execute('SELECT ctid::text,xmin::text,revision FROM public.review4651_parent WHERE id=%s',(n,)).fetchone()
    try:
     first.execute('SELECT id FROM public.review4651_parent WHERE id=%s FOR NO KEY UPDATE',(n,)).fetchone()
     record['first_after_lock_children']=first.execute('SELECT count(*) FROM public.review4651_child WHERE parent=%s',(n,)).fetchone()[0]
     if record['first_after_lock_children']==0:
      first.execute('UPDATE public.review4651_parent SET admitted=true WHERE id=%s',(n,));first.execute('COMMIT');record['outcome']='stale_admission_committed'
     else:first.execute('ROLLBACK');record['outcome']='current_hold_seen_refused'
    except psycopg.Error as exc:
     record.update(outcome=type(exc).__name__,sqlstate=exc.sqlstate,message=str(exc));first.execute('ROLLBACK')
    record['final']=admin.execute('SELECT admitted,(SELECT count(*) FROM public.review4651_child WHERE parent=%s) FROM public.review4651_parent WHERE id=%s',(n,n)).fetchone()
    expected=('stale_admission_committed' if method=='lock_only' else 'SerializationFailure' if isolation=='REPEATABLE READ' else 'current_hold_seen_refused')
    assert record['outcome']==expected,record
    print(json.dumps(record),flush=True)
 print('MECHANISM_WITNESS_PASS; toy tables, no production triggers tested',flush=True)
finally:
 if owned:db_util.stop_db()
 closure=[]
 p=dock('container','inspect',db_util.CONTAINER);closure.append(p.returncode!=0 and 'No such container' in p.stderr)
 for v in volumes:
  p=dock('volume','inspect',v);closure.append(p.returncode!=0 and 'no such volume' in p.stderr.lower())
 (E/'mechanism-resources.json').write_text(json.dumps(dict(container=db_util.CONTAINER,volumes=volumes,closure=closure,events=events),indent=2))
 print('RESOURCE_CLOSURE',json.dumps(dict(container=db_util.CONTAINER,volumes=volumes,all_absent=all(closure))),flush=True)
 assert all(closure)
