*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,hashlib,os
w=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform')
a=Path(__file__).parent
base='ac26388c7d8173a6d0942dbbfb351a58ace913b3'
def git(*args): return subprocess.check_output(['git','-C',str(w),*args])
head=git('rev-parse','HEAD').decode().strip()
assert head=='dc2c34fe22d807a50fc1367cbfa1d1ba46203f83'
assert not git('status','--porcelain=v1')
(a/'source.diff').write_bytes(git('diff',base,head))
(a/'source.numstat').write_bytes(git('diff','--numstat',base,head))
(a/'source.commit').write_bytes(git('show','-s','--format=fuller',head))
paths=git('diff','--name-only',base,head).decode().splitlines()
manifest={p:{'sha256':hashlib.sha256((w/p).read_bytes()).hexdigest(),'bytes':(w/p).stat().st_size} for p in paths}
(a/'source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
volumes=set()
for name in ('red-first-2.log','cure-first.log','targeted-first.log','final-affected.log'):
 for line in (a/name).read_text().splitlines():
  if line.startswith('RESOURCE_ACQUIRED '):
   entry=json.loads(line.split(' ',1)[1]); assert entry['container']=='spine-intake-test-pg-4650';volumes.update(entry['volumes'])
checks=[]
for kind,target in [('container','spine-intake-test-pg-4650')]+[('volume',v) for v in sorted(volumes)]:
 cmd=['docker','inspect',target] if kind=='container' else ['docker','volume','inspect',target]
 r=subprocess.run(cmd,text=True,capture_output=True,timeout=30)
 assert r.returncode !=0 and ('no such object' in r.stderr.lower() or 'no such volume' in r.stderr.lower()),r.stdout+r.stderr
 checks.append({'kind':kind,'target':target,'exit':r.returncode,'stderr':r.stderr.strip()})
(a/'final-resource-closure.json').write_text(json.dumps(checks,indent=2)+'\n')
print('FINAL_RESOURCE_CLOSURE',len(volumes),'captured volumes and exact container absent')
env=os.environ.copy();env['PYTHONDONTWRITEBYTECODE']='1'
r=subprocess.run(['python3','evals/check_landing.py','--base',base,'--head',head],cwd=w,env=env,text=True,capture_output=True)
(a/'all-five-final.log').write_text(r.stdout+r.stderr)
(a/'all-five-exit.json').write_text(json.dumps({'exit':r.returncode,'base':base,'head':head})+'\n');assert r.returncode==0;assert 'all five checks clean' in r.stdout
print('ALL_FIVE',r.returncode)
mods=['test_lifecycle','test_reassess','test_notify_compose','test_walk_join','test_console_approve','test_console_reject','test_console_holds','test_confession','test_correction','test_route','test_triage_exits']
for m in mods:
 p=f'packages/spine/tests/{m}.py';assert git('show',f'{base}:{p}')==(w/p).read_bytes()
(a/'old-tests-equality.txt').write_text('All eleven existing relevant test files are byte-identical to pinned base '+base+'.\n'+'\n'.join(mods)+'\n')
print('OLD_TEST_BYTES',len(mods),'unchanged')
print('HEAD',head,'CLEAN',not git('status','--porcelain=v1'))
