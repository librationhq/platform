*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Historical real FK visibility; no trigger/schema/source changes."""
import json,pathlib,sys,uuid
W=pathlib.Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform');A=pathlib.Path(__file__).parent
sys.path.insert(0,str(W))
import psycopg
from packages.spine.tests import db_util
assert db_util.WORKER==4650 and db_util.PORT==10151 and len(db_util.MIGRATIONS)==125
rows=[]
try:
 db_util.start_db()
 with psycopg.connect(db_util.DSN,autocommit=True) as installer:
  catalogue=installer.execute("SELECT conname,condeferrable,condeferred FROM pg_constraint WHERE conname='audiences_tenant_card_fkey'").fetchall()
  assert catalogue==[('audiences_tenant_card_fkey',False,False)],catalogue
  assert installer.execute("SELECT to_regprocedure('spine.child_card_holds()')").fetchone()[0] is None
 for isolation in ('READ COMMITTED','REPEATABLE READ'):
  card=str(uuid.uuid4());r={'isolation':isolation,'card':card,'fixture':'fictional newly committed terminal parent; owed child'}
  with psycopg.connect(db_util.DSN,autocommit=True) as old,psycopg.connect(db_util.DSN,autocommit=True) as creator:
   for c in (old,creator):c.execute("SELECT set_config('app.tenant_id',%s,false)",(db_util.TENANT,))
   old.execute('BEGIN ISOLATION LEVEL '+isolation)
   r['before_parent']=old.execute('SELECT count(*) FROM spine.cards WHERE tenant_id=%s AND card_id=%s',(db_util.TENANT,card)).fetchone()[0]
   creator.execute("INSERT INTO spine.cards(tenant_id,card_id,base) VALUES (%s,%s,'closed_not_campus')",(db_util.TENANT,card))
   r['creator_committed_parent']=creator.execute('SELECT base FROM spine.cards WHERE card_id=%s',(card,)).fetchone()[0]
   r['old_snapshot_parent_count']=old.execute('SELECT count(*) FROM spine.cards WHERE tenant_id=%s AND card_id=%s',(db_util.TENANT,card)).fetchone()[0]
   try:
    old.execute('INSERT INTO spine.audiences(tenant_id,card_id,audience_idx) VALUES (%s,%s,0)',(db_util.TENANT,card))
    old.execute('COMMIT');r.update(committed=True,sqlstate=None,constraint=None,error=None)
   except psycopg.Error as e:
    r.update(committed=False,sqlstate=e.sqlstate,constraint=e.diag.constraint_name,error=str(e));old.execute('ROLLBACK')
   r['durable_parent']=creator.execute('SELECT base,protect FROM spine.cards WHERE card_id=%s',(card,)).fetchall()
   r['durable_children']=creator.execute('SELECT status FROM spine.audiences WHERE card_id=%s',(card,)).fetchall()
   rows.append(r);print(json.dumps(r),flush=True)
 result={'source':'4189f0503a713be01b0b48aacf3edc07e03606cc','migration_count':125,'catalogue':catalogue,'new_trigger_absent':True,'observations':rows,'scope':'historical FK visibility only, not a candidate safety verdict'}
 (A/'historical-fk-observations.json').write_text(json.dumps(result,indent=2)+'\n')
finally:
 db_util.stop_db()
