*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json,subprocess,os,tempfile,hashlib
w=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform')
a=Path(tempfile.mkdtemp(prefix='console-door4650-',dir='/private/tmp'))
Path('/private/tmp/console-door4650-artifact-path.txt').write_text(str(a))
env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'};records=[]
def run(name,c):
 r=subprocess.run(c,cwd=w,env=env,text=True,capture_output=True)
 v={'name':name,'command':c,'exit':r.returncode,'stdout':r.stdout,'stderr':r.stderr};records.append(v)
 (a/(name+'.txt')).write_text(r.stdout+r.stderr);(a/'commands.json').write_text(json.dumps(records,indent=2)+'\n');print(name,r.returncode,flush=True);return r
def git(*x):return subprocess.check_output(['git','-C',str(w),*x],text=True)
branch='codex/console-session-reads-door-4650';head='b2abf8b44cc3519be143d2609ed4fc9ba56fb5ca';base='ac26388c7d8173a6d0942dbbfb351a58ace913b3'
assert git('status','--porcelain')=='' and git('rev-parse','HEAD').strip()==head
red=git('rev-parse','d4b43a09').strip()
assert git('show',red+':web/src/console/ConsoleShell.tsx')==git('show',base+':web/src/console/ConsoleShell.tsx')
(a/'initial.json').write_text(json.dumps({'base':base,'head':head,'red':red,'branch':branch,'watcher_original':git('rev-parse','codex/stopped-beat-watch').strip(),'watcher_cure':git('rev-parse','codex/stopped-beat-watch-cure-4650').strip(),'manifest_hashes':{str(p):hashlib.sha256((w/p).read_bytes()).hexdigest() for p in ['web/package.json','web/package-lock.json']}},indent=2)+'\n')
try:
 assert run('select-red',['git','-C',str(w),'switch','--detach',red]).returncode==0
 r=run('red',['npm','--prefix',str(w/'web'),'test','--','src/console/ConsoleShell.test.tsx','-t','PR-34'])
 assert r.returncode==1 and '5 failed | 33 skipped (38)' in r.stdout+r.stderr
finally:
 assert run('restore-final',['git','-C',str(w),'switch',branch]).returncode==0
 assert git('rev-parse','HEAD').strip()==head and git('status','--porcelain')==''
for n,c in [
 ('web',['npm','--prefix',str(w/'web'),'test']),
 ('build',['npm','--prefix',str(w/'web'),'run','build']),
 ('static',['python3','-m','unittest','packages.spine.tests.test_console_lexicon','packages.spine.tests.test_console_design','packages.spine.tests.test_readability_floor','packages.spine.tests.test_console_panel_sentences','-v']),
 ('map',['python3','tools/archmap.py','--check']),
 ('all-five',['python3','evals/check_landing.py','--base',base,'--head','HEAD']),
 ('diff-check',['git','-C',str(w),'diff','--check',base+'..HEAD'])]:
 assert run(n,c).returncode==0,n
assert git('status','--porcelain')==''
print('COMPLETE',a,flush=True)
