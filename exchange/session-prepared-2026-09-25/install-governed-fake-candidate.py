*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,ast,json,hashlib
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');d=s/'makers/governed-fake-root'
def g(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
def commit(title,body,paths):
 subprocess.run(['git','-C',str(w),'diff','--check'],check=True,capture_output=True)
 subprocess.run(['git','-C',str(w),'add','--',*paths],check=True,capture_output=True)
 msg=s/'governed-fake-install.commit';msg.write_text(title+'\n\n'+body+'\n\nWork manifest (Git numstat):\n'+g('diff','--cached','--numstat')+'\n\nLanding-Basis: live founder continuation 2026-09-29, PR81/82 root fictional intermediate engineering; no admission\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
 subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg)],check=True,capture_output=True)
 return g('rev-parse','HEAD')
assert g('rev-parse','HEAD')=='c7e903158e71d553f7e60f78511e38252104a92d' and not g('status','--porcelain')
p=w/'packages/spine/tests/test_governed_handoff_races.py';old=ast.parse(p.read_text());new=(d/p.name).read_text().replace('import copy\n','');tree=ast.parse(new)
assertions=lambda tree:[ast.dump(n) for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr.startswith('assert')]
assert assertions(old)==assertions(tree),'Existing assertion ASTs must remain exact; only add negative inputs and close fixture handles'
p.write_text(new);witness=commit('test: close fake fixture handles and cover strict template bounds','Before any fake product: explicitly close two SQLite observer connections; add wrong punctuation with matching hash and oversized epoch input. All prior assertion ASTs remain exact; no runtime failure or missing-import RED claimed.',['packages/spine/tests/test_governed_handoff_races.py'])
p=w/'packages/spine/triage/handoff_fake.py';assert not p.exists();p.write_bytes((d/p.name).read_bytes());ast.parse(p.read_text())
(w/'ARCHITECTURE_MAP.md').write_bytes(subprocess.check_output(['python3',str(w/'tools/archmap.py')],cwd=w))
product=commit('feat: add independently durable fictional handoff receipts','PR82 intermediate fake only: preinitialized fixture-owned SQLite WAL/FULL, exact payload hashes, original DB-entry metadata, stable-ID reconciliation, append-only receipts, fixed fictional destinations/content and ordinary SMS refusal. No worker/database authority/provider/real-use wiring; process-exit model and opaque declared epoch limits explicit. Tests precede product and remain unrun at this commit.',['packages/spine/triage/handoff_fake.py','ARCHITECTURE_MAP.md'])
assert not g('status','--porcelain')
for f in ['packages/spine/worker.py','packages/spine/triage/release.py','packages/spine/paging.py']:
 assert subprocess.check_output(['git','-C',str(w),'show','76ba356a:'+f])==(w/f).read_bytes()
r={'witness_correction':witness,'source':product,'tree':g('rev-parse','HEAD^{tree}'),'fake_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'fake_bytes':len(p.read_bytes()),'new_test_sha256':hashlib.sha256((w/'packages/spine/tests/test_governed_handoff_races.py').read_bytes()).hexdigest(),'test_methods':sum(isinstance(n,ast.FunctionDef) and n.name.startswith('test_') for n in ast.walk(tree)),'existing_assertion_asts_conserved':True,'worker_confirmation_paging':'byte-identical76ba','runtime':'unrun'}
(s/'governed-fake-candidate-source.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
