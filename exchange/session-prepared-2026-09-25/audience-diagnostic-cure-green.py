*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,hashlib,json,time
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');out=s/'audience-diagnostic-cure-r1'
source='packages/spine/notify/audience_delta.py';test='packages/spine/tests/test_audience_delta.py'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(['git','-C',str(w),*args],text=True)
assert git('rev-parse','HEAD').strip()=='52e3e4b2e1e2c3e7d5cf1ffd87927e1b02299a1a'
r=json.loads((out/'red-result.json').read_text());assert r['expected_red']
assert sha(w/source)==r['source_sha256'] and sha(w/test)==r['test_sha256']
assert git('diff','--name-only').splitlines()==[test] and not git('diff','--cached','--name-only')
commits=[]
def commit(path,title,body):
 git('add','--',path);git('diff','--cached','--check')
 assert git('diff','--cached','--name-only').splitlines()==[path]
 manifest=git('diff','--cached','--numstat');p=out/('commit-'+str(len(commits)+1)+'.txt')
 p.write_text(title+'\n\n'+body+'\n\nWork manifest (git numstat):\n'+manifest+'\nLanding-Basis: unattended · PR65 and ruling100 · root correction of AD64-1/2; independent recheck owed\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
 git('-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(p))
 commits.append({'head':git('rev-parse','HEAD').strip(),'numstat':manifest,'time':datetime.now(timezone.utc).isoformat()})
 (out/'commit-progress.json').write_text(json.dumps(commits,indent=2)+'\n')
commit(test,'test: witness partial history and normal deletion failures','Add two methods from the independent source refusal. Against unchanged52e3 product they produced four actual assertion failures, zero errors: partial nonempty/empty accounting falsely known, and both returned types permit ordinary slot deletion. Preserve all prior assertions, complete-accounting controls, raw declarations, and post-refusal result usability. Product correction has not yet been written in this history.')
old=(w/source).read_text();(out/'source-before.py').write_text(old)
anchor='    def __getitem__(self, '
assert old.count(anchor)==2
new=old.replace(anchor,'    def __delattr__(self, name):\n        raise TypeError("immutable diagnostic")\n\n'+anchor)
anchor='    if h_generation is None:\n        return _ne("unknown-accounting-generation")\n'
assert new.count(anchor)==1
new=new.replace(anchor,anchor+'    if data["sets"]["H"]["completeness"] != "complete":\n        return _ne("incomplete-accounting-history")\n')
(w/source).write_text(new);(out/'source-after.py').write_text(new)
argv=['python3','-B','-m','unittest','-v','packages.spine.tests.test_audience_delta']
start=datetime.now(timezone.utc).isoformat();clock=time.monotonic();proc=subprocess.Popen(argv,cwd=w,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
timeout=False
try:stdout,stderr=proc.communicate(timeout=60)
except subprocess.TimeoutExpired:
 timeout=True;proc.kill();stdout,stderr=proc.communicate(timeout=5)
(out/'green.stdout').write_text(stdout);(out/'green.stderr').write_text(stderr)
runtime={'started':start,'finished':datetime.now(timezone.utc).isoformat(),'argv':argv,'pid':proc.pid,'exit':proc.returncode,'direct_child_reaped':proc.returncode is not None,'timed_out':timeout,'elapsed_seconds':time.monotonic()-clock,'expected_green':not timeout and proc.returncode==0 and 'Ran 14 tests' in stderr and stderr.rstrip().endswith('OK')}
(out/'green-runtime.json').write_text(json.dumps(runtime,indent=2)+'\n');assert runtime['expected_green'],stderr
commit(source,'fix: preserve complete-history and immutable diagnostic contracts','Require complete supplied H before returning Known complete-history binding, while retaining raw caller declarations and the existing unknown-generation reason. Reject ordinary attribute deletion on both opaque returned types. B5 already refused incomplete accounting; no arithmetic, policy, caller, authorization or send change is made. New failure witnesses were committed after actual red and before this source correction. All14 methods now pass; review of this additive cure remains owed.')
head=git('rev-parse','HEAD').strip();checks=[]
for label,argv in [('map',['python3','-B',str(w/'tools/archmap.py'),'--check']),('all-five',['python3','-B',str(w/'evals/check_landing.py'),'--base','52e3e4b2e1e2c3e7d5cf1ffd87927e1b02299a1a','--head',head]),('diff',['git','-C',str(w),'diff','--check','52e3e4b2e1e2c3e7d5cf1ffd87927e1b02299a1a',head])]:
 q=subprocess.run(argv,cwd=w,capture_output=True,text=True,timeout=60);(out/(label+'.log')).write_text(q.stdout+q.stderr)
 checks.append({'label':label,'argv':argv,'exit':q.returncode});assert q.returncode==0,(label,q.stdout,q.stderr)
assert not git('status','--porcelain')
result={'head':head,'tree':git('rev-parse','HEAD^{tree}').strip(),'commits':commits,'runtime':runtime,'checks':checks,'source_sha256':sha(w/source),'test_sha256':sha(w/test),'numstat':git('diff','--numstat','52e3e4b2e1e2c3e7d5cf1ffd87927e1b02299a1a',head),'shortstat':git('diff','--shortstat','52e3e4b2e1e2c3e7d5cf1ffd87927e1b02299a1a',head).strip(),'clean':True,'completed':datetime.now(timezone.utc).isoformat(),'limits':'Pure unused diagnostic only; refusal preserved, independent recheck owed. No E* or full SIGNAL, current caller, integration, external action or admission.'}
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
