*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,hashlib,json,os,time
s=Path(__file__).parent
w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
base='25b48aef2bdf9ff39e5f97ef9dab211c354ff136'
source='packages/spine/notify/audience_delta.py'
test='packages/spine/tests/test_audience_delta.py'
def git(*args):return subprocess.check_output(['git','-C',str(w),*args],text=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert git('rev-parse','HEAD').strip()==base
assert git('branch','--show-current').strip()=='codex/living-audience-diagnostic-root'
assert git('diff','--cached','--name-only')==''
assert git('diff','--name-only')==''
assert set(git('ls-files','--others','--exclude-standard').splitlines())=={source,test}
frozen=json.loads((s/'audience-diagnostic-witnesses-r1/result.json').read_text())
assert frozen['all_expected'] and sha(w/source)==frozen['source_sha256'] and sha(w/test)==frozen['test_sha256']
out=s/'audience-diagnostic-root-local-commit';out.mkdir(exist_ok=False)
commits=[]
def commit(paths,title,body):
 git('add','--',*paths)
 assert set(git('diff','--cached','--name-only').splitlines())==set(paths)
 git('diff','--cached','--check')
 manifest=git('diff','--cached','--numstat')
 message=out/('commit-'+str(len(commits)+1)+'.txt')
 message.write_text(title+'\n\n'+body+'\n\nWork manifest (git numstat):\n'+manifest+'\nLanding-Basis: unattended · PR64 and ruling100 · separate root-authored pure diagnostic; independent review and integration owed\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
 git('-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(message))
 commits.append({'head':git('rev-parse','HEAD').strip(),'numstat':manifest,'paths':paths,'time':datetime.now(timezone.utc).isoformat()})
 (out/'commit-progress.json').write_text(json.dumps(commits,indent=2)+'\n')
commit([test],'test: add literal audience diagnostic failure witnesses','Twelve finite witness methods cover identity swaps, independent directional thresholds, cumulative history, unknown inputs, binding contradictions, immutable results and safe normal representations. The two files were prepared together before these commits; this tests-first commit order is not a claim that source was first authored after the test commit. Actual one-hunk mutant assertion reds precede the unchanged candidate green in the preserved run. This intermediate test-only commit is not independently runnable or an admission candidate. No old test is altered.')
generated=subprocess.check_output(['python3','-B',str(w/'tools/archmap.py')],cwd=w)
(w/'ARCHITECTURE_MAP.md').write_bytes(generated)
commit([source,'ARCHITECTURE_MAP.md'],'feat: add pure audience identity and envelope diagnostics','Add a strictly validated, immutable diagnostic over caller-declared audience sets, view bindings, provenance and history. Exact rational B2 directional comparisons and B5 cumulative arithmetic preserve unknowns and expose their scope. Full B2 remains unevaluated. No caller, send, stored candidate, permission, migration or approval path is connected. The architecture map is regenerated with the unchanged tool. All 12 named one-hunk mutants failed assertions and the unchanged 12-method suite passed; this is bounded pure witness evidence, not E* SIGNAL or a complete platform capability.')
head=git('rev-parse','HEAD').strip()
assert set(git('diff','--name-only',base,head).splitlines())=={source,test,'ARCHITECTURE_MAP.md'}
assert sha(w/source)==frozen['source_sha256'] and sha(w/test)==frozen['test_sha256']
def tree(ref):
 return {line.split('\t',1)[1]:line.split()[2] for line in git('ls-tree','-r',ref).splitlines()}
before,after=tree(base),tree(head)
assert all(after[p]==blob for p,blob in before.items() if p!='ARCHITECTURE_MAP.md')
oldtests=[p for p in before if p.startswith('packages/spine/tests/')]
migrations=[p for p in before if p.startswith('db/migrations/')]
checks=[]
for label,argv in [('map',['python3','-B',str(w/'tools/archmap.py'),'--check']),('all-five',['python3','-B',str(w/'evals/check_landing.py'),'--base',base,'--head',head]),('diff',['git','-C',str(w),'diff','--check',base,head])]:
 start=time.monotonic();r=subprocess.run(argv,cwd=w,capture_output=True,text=True,timeout=60)
 (out/(label+'.log')).write_text(r.stdout+r.stderr)
 checks.append({'label':label,'argv':argv,'exit':r.returncode,'elapsed_seconds':time.monotonic()-start})
 assert r.returncode==0,(label,r.stdout,r.stderr)
assert not git('status','--porcelain')
result={'base':base,'head':head,'tree':git('rev-parse','HEAD^{tree}').strip(),'commits':commits,'checks':checks,'source_sha256':sha(w/source),'test_sha256':sha(w/test),'map_sha256':sha(w/'ARCHITECTURE_MAP.md'),'old_paths_unchanged_except_generated_map':len(before)-1,'old_test_paths_unchanged':len(oldtests),'migrations_unchanged':len(migrations),'numstat':git('diff','--numstat',base,head),'shortstat':git('diff','--shortstat',base,head).strip(),'clean':True,'completed':datetime.now(timezone.utc).isoformat(),'scope':'Local frozen candidate only; independent source review, integration, E* qualification and full oracle remain owed. No external action or held PR63 retry.'}
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
