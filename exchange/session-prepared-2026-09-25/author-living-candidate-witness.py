*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,ast,hashlib
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
base='ee39139f7518002d002ef31a820c6a086024d850';old='a074ff4954224bd325c1e7c9dd2ed7b0bfefdb01'
out=s/'living-candidate-root';out.mkdir(exist_ok=False)
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True)
def mutate(*a):return subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]',*a],capture_output=True,text=True,check=True)
assert git('rev-parse','HEAD').strip()==old and not git('status','--porcelain')
assert '## PR-70 ' in Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/PRESUMED_RULINGS.md').read_text()
draft=s/'living-candidate-witness-draft.py';raw=draft.read_bytes();tree=ast.parse(raw)
tests=[n.name for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name.startswith('test_')]
assert len(tests)==20,tests
mutate('switch','-c','codex/living-candidate-acquisition-root',base)
target=w/'packages/spine/tests/test_living_candidate.py';assert not target.exists();target.write_bytes(raw)
assert not (w/'packages/spine/notify/living_candidate.py').exists()
msg=out/'witness-commit-message.txt'
msg.write_text('test: define isolated fictional living candidate acquisition\n\nDefine actual producer, read-view, read-only, ownership, warning, precision, confidentiality and conservation witnesses before the new product module. The predecessor sealing collision remains a separate external runtime witness; missing module imports are not a semantic RED. Runtime awaits the current full-suite resource release.\n\nLanding-Basis: unattended · ruling100, PR70 · witness first, fictional engineering scope only\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
mutate('add','--','packages/spine/tests/test_living_candidate.py');r=mutate('commit','-F',str(msg));(out/'witness-commit.stdout').write_text(r.stdout)
head=git('rev-parse','HEAD').strip();assert not git('status','--porcelain')
result={'base':base,'head':head,'tree':git('rev-parse','HEAD^{tree}').strip(),'at':datetime.now(timezone.utc).isoformat(),'test_methods':len(tests),'test_names':tests,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'numstat':git('diff','--numstat',base,head),'runtime':'not run; R12 fulloracle owns all resources','product':'absent; no implementation before actual predecessor collision'}
(out/'witness.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
