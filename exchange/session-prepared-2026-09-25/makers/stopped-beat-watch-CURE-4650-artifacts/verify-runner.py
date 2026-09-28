*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,os,sys,json
repo='~/.codex/worktrees/percard-sort-door/Libration AI Platform'
env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','SPINE_TEST_WORKER':'4650','BEAT_WATCH_TEST_ARTIFACT_DIR':'/private/tmp/worker4650-cure-artifacts'}
records=[]
out=Path('/private/tmp/worker4650-cure-checks.json')
def run(name,cmd):
 p=subprocess.run(cmd,cwd=repo,env=env,capture_output=True,text=True)
 record=dict(name=name,command=cmd,exit=p.returncode,stdout=p.stdout,stderr=p.stderr)
 records.append(record)
 out.write_text(json.dumps(records,indent=2))
 Path('/private/tmp/worker4650-cure-'+name+'.txt').write_text(p.stdout+p.stderr)
 print(name, 'exit',p.returncode,flush=True)
 return p
query=['docker','ps','-a','--filter','name=^spine-intake-test-pg-4650$','--format','{{.Names}} {{.Status}}']
pre=run('resources-before',query)
assert pre.returncode==0 and not pre.stdout.strip(), 'owned identity must be absent before acquisition'
try:
 run('final',[sys.executable,'-m','unittest','packages.spine.tests.test_beat_watch','packages.spine.tests.test_suite_integrity','packages.spine.tests.test_archmap','-v'])
 run('boundaries',[sys.executable,'-m','unittest','packages.spine.tests.test_health_seam','packages.spine.tests.test_console_posture','-v'])
 run('resources-before-final-cleanup',query)
finally:
 run('owned-cleanup',[sys.executable,'-c','from packages.spine.tests import db_util; db_util.stop_db()'])
 run('resources-after',query)
run('map',[sys.executable,'tools/archmap.py','--check'])
assert all(r['exit']==0 for r in records), 'one or more recorded commands failed'
assert not records[-2]['stdout'].strip(), 'owned database remained after cleanup'
print('FINAL AND BOUNDARIES COMPLETE; OWNED DATABASE ABSENT',flush=True)
