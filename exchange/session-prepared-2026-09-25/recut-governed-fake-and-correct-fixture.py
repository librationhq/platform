*Landed copy: 5 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,hashlib,ast
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');base='76ba356a48290a665aaa9a988f574b219e00e9ba';oldhead='5812028b06d3aaf058dcfaba2546aff80d535894'
def g(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
assert g('rev-parse','HEAD')==oldhead and g('branch','--show-current')=='codex/governed-handoff-root' and not g('status','--porcelain')
oldcommits=g('rev-list','--reverse',base+'..'+oldhead).splitlines();assert len(oldcommits)==4
subprocess.run(['git','-C',str(w),'switch','-c','codex/governed-handoff-root-r2',base],check=True,capture_output=True)
rows=[]
for old in oldcommits:
 msg=g('show','-s','--format=%B',old)
 assert msg.count('Landing-Basis: live founder continuation 2026-09-29')==1
 msg=msg.replace('Landing-Basis: live founder continuation 2026-09-29','Landing-Basis: founder 2026-09-29; live continuation')
 body,trailers=msg.rsplit('\n\n',1)
 msg=body+'\n\nPR84 metadata correction: exact original content and original branch retained.\n(cherry picked from commit '+old+')\n\n'+trailers+'\n'
 parsed=subprocess.check_output(['git','-C',str(w),'interpret-trailers','--parse'],input=msg,text=True);assert 'Landing-Basis: founder 2026-09-29' in parsed
 subprocess.run(['git','-C',str(w),'cherry-pick','--no-commit',old],check=True,capture_output=True)
 p=s/'governed-fake-recut.commit';p.write_text(msg)
 subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(p)],check=True,capture_output=True)
 new=g('rev-parse','HEAD');assert g('rev-parse',new+'^{tree}')==g('rev-parse',old+'^{tree}')
 rows.append({'original':old,'recut':new,'tree':g('rev-parse','HEAD^{tree}'),'tree_equal':True})
 assert not g('status','--porcelain')
assert g('rev-parse','codex/governed-handoff-root')==oldhead
p=w/'packages/spine/tests/test_governed_handoff_races.py';old=p.read_text();assert old.count('sqlite3.connect(self.path)')==2
new=old.replace('sqlite3.connect(self.path)','sqlite3.Connection(self.path)');assert new.replace('sqlite3.Connection(self.path)','sqlite3.connect(self.path)')==old
asserts=lambda text:[ast.dump(n) for n in ast.walk(ast.parse(text)) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr.startswith('assert')]
assert asserts(old)==asserts(new);p.write_text(new)
subprocess.run(['git','-C',str(w),'diff','--check'],check=True,capture_output=True)
assert subprocess.check_output(['python3',str(w/'tools/archmap.py')],cwd=w)==(w/'ARCHITECTURE_MAP.md').read_bytes()
subprocess.run(['git','-C',str(w),'add','--','packages/spine/tests/test_governed_handoff_races.py'],check=True,capture_output=True)
num=g('diff','--cached','--numstat');pmsg=s/'governed-fake-constructor.commit';pmsg.write_text('test: name the owned SQLite connection explicitly\n\nPR84 changes exactly two private-file observer sites to the public SQLite Connection constructor. Closing, paths, SQL and every assertion remain exact; product and the shared PostgreSQL ownership guard are unchanged. The original classification failure and invalid-declaration branch remain preserved. A fresh affected-test and gate result is still owed.\n\nWork manifest (Git numstat):\n'+num+'\n\nLanding-Basis: founder 2026-09-29; live continuation, PR84 local fictional fixture correction\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(pmsg)],check=True,capture_output=True)
assert not g('status','--porcelain')
r={'source':g('rev-parse','HEAD'),'tree':g('rev-parse','HEAD^{tree}'),'branch':g('branch','--show-current'),'original_branch_retained':g('rev-parse','codex/governed-handoff-root'),'recut_commits':rows,'correction_numstat':num,'test_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'assertion_asts_conserved':True,'constructor_sites':2,'map_byte_equal_to_regeneration':True,'runtime':'unrun on corrected source'}
(s/'governed-fake-recut-and-constructor-result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
