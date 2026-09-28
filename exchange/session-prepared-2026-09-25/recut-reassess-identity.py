*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,hashlib,time
s=Path(__file__).parent;w=Path('~/.codex/worktrees/records-part14/Libration AI Platform');out=s/'reassess-identity-local-commit'
original=json.loads((out/'original-result.json').read_text());base=original['base']
def git(*args):return subprocess.check_output(['git','-C',str(w),*args],text=True)
assert git('rev-parse','HEAD').strip()==original['head'] and not git('status','--porcelain')
assert original['all_five_exit']==1
branch='codex/approved-reassess-identity-root-r2';git('switch','-c',branch,base)
commits=[]
for i,item in enumerate(original['commits']):
 source=item['head'];git('cherry-pick','--no-commit',source)
 ns=git('diff','--cached','--numstat');assert ns==git('show','--format=','--numstat',source)
 title=git('show','-s','--format=%s',source).strip();msg=out/f'recut-commit-{i+1}.txt'
 msg.write_text(title+'\n\nNew local cut with required declarations. The original branch and its metadata refusal are retained unchanged. This preserves the original patch; it does not repeat or move the historical test run.\n\n(cherry picked from commit '+source+')\n\nWork manifest (git numstat):\n'+ns+'\nLanding-Basis: unattended · ruling100 and PR66 · root ordinary identity correction; nonbuilder review owed\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
 git('-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg))
 head=git('rev-parse','HEAD').strip();assert git('rev-parse',head+'^{tree}')==git('rev-parse',source+'^{tree}')
 commits.append({'source':source,'head':head,'numstat':ns,'at':datetime.now(timezone.utc).isoformat()})
 (out/'recut-progress.json').write_text(json.dumps(commits,indent=2)+'\n')
head=git('rev-parse','HEAD').strip();assert git('rev-parse','HEAD^{tree}').strip()==original['tree']
checks=[]
for name,argv in [('map',['python3','-B',str(w/'tools/archmap.py'),'--check']),('all-five',['python3','-B',str(w/'evals/check_landing.py'),'--base',base,'--head',head]),('diff',['git','-C',str(w),'diff','--check',base,head])]:
 tick=time.monotonic();r=subprocess.run(argv,cwd=w,capture_output=True,text=True,timeout=60);(out/(name+'.log')).write_text(r.stdout+r.stderr)
 checks.append({'name':name,'exit':r.returncode,'elapsed_seconds':time.monotonic()-tick});assert r.returncode==0,(name,r.stdout,r.stderr)
def tree(ref):return {line.split('\t',1)[1]:line.split()[2] for line in git('ls-tree','-r',ref).splitlines()}
before,after=tree(base),tree(head);changed={p for p in before if before[p]!=after[p]};assert changed=={'packages/spine/notify/reassess.py','ARCHITECTURE_MAP.md'}
assert set(after)-set(before)=={'packages/spine/tests/test_reassess_identity.py'}
assert not git('status','--porcelain')
result={'base':base,'head':head,'tree':git('rev-parse','HEAD^{tree}').strip(),'branch':branch,'commits':commits,'checks':checks,'numstat':git('diff','--numstat',base,head),'shortstat':git('diff','--shortstat',base,head).strip(),'old_paths_unchanged':len(before)-len(changed),'old_test_paths_unchanged':sum(p.startswith('packages/spine/tests/') for p in before),'migrations_unchanged':sum(p.startswith('db/migrations/') for p in before),'clean':True,'completed':datetime.now(timezone.utc).isoformat()}
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
