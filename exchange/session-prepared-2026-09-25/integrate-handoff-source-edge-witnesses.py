*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import ast,hashlib,json,subprocess
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
base='d60e87e88f2f414c485edeb9d541c4aba7f7c896';name='packages/spine/tests/test_governed_handoff.py'
def g(*args):return subprocess.check_output(['git','-C',str(w),*args],text=True).strip()
assert g('rev-parse','HEAD')==base and not g('status','--porcelain')
assert '## PR-91' in (c/'exchange/PRESUMED_RULINGS.md').read_text()
old=(w/name).read_bytes();assert len(old)==112307 and hashlib.sha256(old).hexdigest()=='a10051a6a48aa7510c5eb20d48b591170397113de171853b56b24eddbfb7a8e2'
addition=(s/'handoff-source-edge-witnesses.append.py').read_bytes();new=old+addition
before=ast.parse(old);after=ast.parse(new);compile(after,name,'exec')
def methods(tree):return {(x.name,y.name):ast.dump(y,include_attributes=False) for x in tree.body if isinstance(x,ast.ClassDef) for y in x.body if isinstance(y,ast.FunctionDef) and y.name.startswith('test_')}
a,b=methods(before),methods(after);assert len(a)==54 and len(b)==58 and all(b[k]==v for k,v in a.items())
(w/name).write_bytes(new)
r=subprocess.run(['python3',str(w/'tools/archmap.py')],cwd=str(w),check=True,capture_output=True)
(s/'handoff-source-edge-archmap.stdout').write_bytes(r.stdout);(s/'handoff-source-edge-archmap.stderr').write_bytes(r.stderr)
changed=g('diff','--name-only').splitlines();assert set(changed)<={name,'ARCHITECTURE_MAP.md'} and name in changed
subprocess.run(['git','-C',str(w),'diff','--check'],check=True,capture_output=True)
patch=subprocess.check_output(['git','-C',str(w),'diff','--binary']);(s/'handoff-source-edge-witnesses.patch').write_bytes(patch)
subprocess.run(['git','-C',str(w),'add','--',*changed],check=True,capture_output=True)
num,short=g('diff','--cached','--numstat'),g('diff','--cached','--shortstat')
msg=s/'handoff-source-edge-witnesses.commit';msg.write_text('test: pin handoff source proof and recovery observation boundaries\n\nAppend four source-first SQL witness methods for unsolicited progress copies, absorbing-state priority and repeated observations, closed uncertainty causes, and non-null known-receipt provenance. Preserve the complete d60 test prefix and all54 prior method ASTs. New methods remain unrun; structural receipt declarations do not prove real external observations or worker behavior.\n\nWork manifest (Git numstat):\n'+num+'\n\nLanding-Basis: founder '+datetime.now(timezone.utc).date().isoformat()+' · PR91 local source-witness candidate, unrun\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg)],check=True,capture_output=True)
assert not g('status','--porcelain')
result={'at':datetime.now(timezone.utc).isoformat(),'head':g('rev-parse','HEAD'),'tree':g('rev-parse','HEAD^{tree}'),'parent':base,'shortstat':short,'numstat':num,'bytes':len(new),'sha256':hashlib.sha256(new).hexdigest(),'prefix_bytes':len(old),'prefix_exact':new.startswith(old),'test_methods':len(b),'unchanged_prior_method_ASTs':len(a),'tests_executed':0,'clean':True}
(s/'handoff-source-edge-witnesses-result.json').write_text(json.dumps(result,indent=2)+'\n')
for p in [Path(__file__),s/'handoff-source-edge-witnesses.append.py',s/'handoff-source-edge-witnesses.patch',s/'handoff-source-edge-witnesses-result.json',s/'handoff-source-edge-archmap.stdout',s/'handoff-source-edge-archmap.stderr']:
 subprocess.run(['python3',str(s/'copy-report.py'),str(p),'exchange/session-prepared-2026-09-25/'+p.name,str(c)],check=True,capture_output=True)
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write('- '+result['at']+' — **PR91 source witnesses actually committed.** W2'+result['head']+'/tree'+result['tree']+'; Git '+short+'. Whole112307-byte d60 prefix and54 existing test ASTs exact;58 methods total, four new methods unrun. AST parse/compile and generated map completed; actual SQL/product absent and not claimed. Source snapshot helpers distinguish structural declared observations from external results; wrong-card copy is a combined binding/uniqueness negative. No product/instrument/guard change or runtime lease.\n')
print(json.dumps(result,indent=2))
