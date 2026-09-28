*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,hashlib,json,time
s=Path(__file__).parent;w=Path('~/.codex/worktrees/records-part14/Libration AI Platform');base='25b48aef2bdf9ff39e5f97ef9dab211c354ff136';out=s/'reassess-identity-local-commit';out.mkdir(exist_ok=False)
def git(*args):return subprocess.check_output(['git','-C',str(w),*args],text=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
source='packages/spine/notify/reassess.py';test='packages/spine/tests/test_reassess_identity.py';receipt=json.loads((s/'reassess-identity-green-r2/result.json').read_text())
assert receipt['returncode']==0 and not receipt['timeout'] and receipt['reaped'] and receipt['port_free_after']
assert sha(w/source)==receipt['product_sha256'] and sha(w/test)==receipt['test_sha256']
commits=[{'head':git('rev-parse','HEAD').strip(),'kind':'original tests-only commit missing required trailers; retained, not admissible'}]
def commit(paths,title,body):
 git('add','--',*paths);assert set(git('diff','--cached','--name-only').splitlines())==set(paths)
 git('diff','--cached','--check');ns=git('diff','--cached','--numstat');msg=out/f'commit-{len(commits)+1}.txt'
 msg.write_text(title+'\n\n'+body+'\n\nWork manifest (git numstat):\n'+ns+'\nLanding-Basis: unattended · ruling100 and PR66 · root ordinary identity correction; independent review owed\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
 git('-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg));commits.append({'head':git('rev-parse','HEAD').strip(),'paths':paths,'numstat':ns,'time':datetime.now(timezone.utc).isoformat()})
 (out/'progress.json').write_text(json.dumps(commits,indent=2)+'\n')
commit([test],'test: retain signed-notice guard in malformed-binding witness','The first full new-module run had 13 passing methods and one fixture error: the existing guard forbids repointing a signed notice. Preserve that protection as an assertion, and separately construct the malformed association on a mutable draft using another real producer approval. No immutable row or guard is changed. This setup correction follows product authoring; only the original two swap methods claim actual red-before-cure.')
(w/'ARCHITECTURE_MAP.md').write_bytes(subprocess.check_output(['python3','-B',str(w/'tools/archmap.py')],cwd=w))
commit([source,'ARCHITECTURE_MAP.md'],'fix: require new approval for any reassessed audience removal','Recover complete approved identities from the current approval artifact and its bound ordinary snapshot. Tenant-scoped historical reason resolution retains duplicate source cardinality and refuses incomplete or ambiguous evidence. Compare against the actual fresh assessment; any removal re-touches even with net growth. Criteria invalidation remains first after valid binding, and genuine additions retain the existing band and send fence. New and unchanged reassessment/writer-order modules: 30 methods pass. Separate rides concurrency and full living-audience law remain outside this correction. No source admission or real use is claimed.')
head=git('rev-parse','HEAD').strip();r=subprocess.run(['python3','-B',str(w/'evals/check_landing.py'),'--base',base,'--head',head],cwd=w,capture_output=True,text=True,timeout=60)
(out/'original-all-five.log').write_text(r.stdout+r.stderr)
result={'base':base,'head':head,'tree':git('rev-parse','HEAD^{tree}').strip(),'commits':commits,'all_five_exit':r.returncode,'numstat':git('diff','--numstat',base,head),'shortstat':git('diff','--shortstat',base,head).strip(),'clean':not git('status','--porcelain'),'source_sha256':sha(w/source),'test_sha256':sha(w/test),'map_sha256':sha(w/'ARCHITECTURE_MAP.md'),'completed':datetime.now(timezone.utc).isoformat()}
(out/'original-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));print(r.stdout+r.stderr)
assert r.returncode==1 and 'trailer' in (r.stdout+r.stderr).lower(),'Expected missing-trailer refusal must be inspected before a new additive cut'
