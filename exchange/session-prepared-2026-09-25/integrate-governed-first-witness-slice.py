*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import ast,hashlib,json,subprocess
s=Path(__file__).parent
w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
d=s/'makers/governed-handoff-cut-b-witnesses-4650-r2/producer-walking-corrected-FROZEN'
base='de98eb615064cf4889e316d202c273685d45f16a'
target='packages/spine/tests/test_governed_handoff.py'
def git(*args):return subprocess.check_output(['git','-C',str(w),*args],text=True).strip()
assert git('rev-parse','HEAD')==base and not git('status','--porcelain')
manifest=d/'files-manifest.json'
assert hashlib.sha256(manifest.read_bytes()).hexdigest()=='8f54a9154b4b2c94034802740609d14c85c41df82b60e2236f84d6d59fad8405'
for r in json.loads(manifest.read_text()):
    b=Path(r['path']).read_bytes();assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256']
old=(w/target).read_bytes()
candidate=(d/'test_governed_handoff.candidate.py.txt').read_bytes()
assert len(old)==5256 and hashlib.sha256(old).hexdigest()=='f5c2b829792ba7d70ddb3368fe718faea433bb17a2ad0aa76f3aca477cb16aee'
assert candidate==old+(d/'append.py.txt').read_bytes()
tree=ast.parse(candidate)
methods=[f'{n.name}.{f.name}' for n in tree.body if isinstance(n,ast.ClassDef) for f in n.body if isinstance(f,ast.FunctionDef) and f.name.startswith('test_')]
assert len(methods)==22
(w/target).write_bytes(candidate)
mapped=subprocess.run(['python3',str(w/'tools/archmap.py')],cwd=str(w),capture_output=True,check=True)
(w/'ARCHITECTURE_MAP.md').write_bytes(mapped.stdout)
changed=git('diff','--name-only').splitlines()
assert target in changed and set(changed)<={target,'ARCHITECTURE_MAP.md'},changed
subprocess.run(['git','-C',str(w),'diff','--check'],check=True,capture_output=True)
subprocess.run(['git','-C',str(w),'add','--',*changed],check=True,capture_output=True)
num=git('diff','--cached','--numstat');short=git('diff','--cached','--shortstat')
msg=s/'governed-first-witness-source.commit'
msg.write_text('test: define governed handoff producer and worker-boundary witnesses\n\nPreserve the original110-line Cut-A witness and append21 source-only methods for authenticated approval, strict requests, proof readiness, role/refusal boundaries and the first durable fake contact. The independent source review is in progress; no test execution or product implementation is claimed. The walking assertion is the later Cut-B zero-attempt target only after real producer/fold/authority prerequisites succeed.\n\nWork manifest (Git numstat):\n'+num+'\n\nLanding-Basis: founder 2026-09-29 · PR87 witness-first local candidate, unrun\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg)],check=True,capture_output=True)
assert not git('status','--porcelain')
for path in ['packages/spine/worker.py','packages/spine/triage/release.py','packages/spine/paging.py','packages/spine/triage/handoff_fake.py','packages/spine/tests/test_governed_handoff_races.py']:
    assert subprocess.check_output(['git','-C',str(w),'show',base+':'+path])==(w/path).read_bytes(),path
r={'at':datetime.now(timezone.utc).isoformat(),'base':base,'head':git('rev-parse','HEAD'),'tree':git('rev-parse','HEAD^{tree}'),'shortstat':short,'numstat':num,'changed':changed,'candidate_sha256':hashlib.sha256(candidate).hexdigest(),'methods_total':len(methods),'old_methods_preserved':1,'new_methods':21,'clean':True,'runtime':False,'product_unchanged':True}
(s/'governed-first-witness-source-result.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
