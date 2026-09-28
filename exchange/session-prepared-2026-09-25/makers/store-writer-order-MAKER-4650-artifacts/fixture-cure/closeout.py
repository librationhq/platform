*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,hashlib,os
w=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform');a=Path(__file__).parent
base='dc2c34fe22d807a50fc1367cbfa1d1ba46203f83';head='4189f0503a713be01b0b48aacf3edc07e03606cc'
def git(*args):return subprocess.check_output(['git','-C',str(w),*args])
assert git('rev-parse','HEAD').decode().strip()==head
assert not git('status','--porcelain=v1')
assert git('rev-parse','HEAD^').decode().strip()==base
(a/'source.diff').write_bytes(git('diff',base,head));(a/'source.numstat').write_bytes(git('diff','--numstat',base,head));(a/'cumulative.diff').write_bytes(git('diff','ac26388c7d8173a6d0942dbbfb351a58ace913b3',head));(a/'source.commit').write_bytes(git('show','-s','--format=fuller',head))
volumes=set();ids=set();acquisitions=0
for l in (a/'runtime.log').read_text().splitlines():
 if l.startswith('RESOURCE_ACQUIRED '):
  obj=json.loads(l.split(' ',1)[1]); assert obj['container']=='spine-intake-test-pg-4650';volumes.update(obj['volumes']);ids.add(obj['id']);acquisitions+=1
assert acquisitions==2 and len(ids)==2 and len(volumes)==2,(acquisitions,ids,volumes)
checks=[]
for kind,target in [('container','spine-intake-test-pg-4650')]+[('volume',v) for v in sorted(volumes)]:
 cmd=['docker','inspect',target] if kind=='container' else ['docker','volume','inspect',target]
 r=subprocess.run(cmd,text=True,capture_output=True,timeout=30);assert r.returncode and ('no such object' in r.stderr.lower() or 'no such volume' in r.stderr.lower()),r.stderr
 checks.append({'kind':kind,'target':target,'exit':r.returncode,'stderr':r.stderr})
(a/'resource-closure.json').write_text(json.dumps({'acquisitions':acquisitions,'unique_container_ids':sorted(ids),'checks':checks},indent=2)+'\n')
env=os.environ.copy();env['PYTHONDONTWRITEBYTECODE']='1'
r=subprocess.run(['python3',str(a/'verify_extraction.py')],env=env,text=True,capture_output=True);assert r.returncode==0,r.stderr
(a/'extraction-equality-final.json').write_text(r.stdout)
r=subprocess.run(['python3','tools/archmap.py','--check'],cwd=w,env=env,text=True,capture_output=True);assert r.returncode==0;rout=r.stdout+r.stderr;(a/'map-check.log').write_text(rout)
print('head',head,'clean',not git('status','--porcelain=v1'))
print('exactly two real acquisitions; exact worker and both volumes absent')
print('production unchanged; original tests/helpers and initialization equality verified')
print(rout.strip())
