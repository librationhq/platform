*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import ast,hashlib,json,subprocess
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');r=s/'makers/governed-handoff-cut-b-final-cases-4650-r1';prefix='exchange/session-prepared-2026-09-25/'
def g(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
def cp(p):subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+str(p.relative_to(s)),str(c)],check=True,capture_output=True)
assert g('rev-parse','HEAD')=='21413ccc3ee451003f68c8e3d85f0841fed46300' and not g('status','--porcelain')
m=json.loads((r/'MANIFEST.json').read_text())
for x in m['files']:
 b=(r/x['path']).read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
for x in json.loads((r/'INPUTS.json').read_text()):
 if 'section_text' in x:b=x['section_text'].encode();assert x['section_text'] in Path(x['path']).read_text()
 elif 'git' in x:b=subprocess.check_output(['git','-C',str(w),'show',x['git']+':'+x['path']])
 else:b=Path(x['path']).read_bytes()
 assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
name='packages/spine/tests/test_governed_handoff.py';old=(w/name).read_bytes();addition=(r/'final-cases.append.py.txt').read_bytes()
assert len(old)==179826 and hashlib.sha256(old).hexdigest()=='641fbc7f29862efb98213ab1454b3cfcbb49a1aec69dc513777f33ad450a999b'
new=old+addition;assert hashlib.sha256(new).hexdigest()=='8a94ab183979478dd92c33d4e1c4e91be19d347ce90b6a7e2baaf48427cedff4'
prior=(r/'pre-PR97/final-cases.append.py.txt').read_bytes()
assert addition==prior.replace(b'def test_real_thirty_minute_page_deadline_seals_stale_exactly_once(',b'def acceptance_real_thirty_minute_page_deadline_seals_stale_exactly_once(')
def methods(b):return {(cl.name,n.name):ast.dump(n,include_attributes=False) for cl in ast.parse(b).body if isinstance(cl,ast.ClassDef) for n in cl.body if isinstance(n,ast.FunctionDef) and n.name.startswith('test_')}
a,b=methods(old),methods(new);assert len(a)==71 and len(b)==74 and all(b[k]==v for k,v in a.items());compile(ast.parse(new),name,'exec')
(w/name).write_bytes(new)
subprocess.run(['git','-C',str(w),'diff','--check'],check=True,capture_output=True)
subprocess.run(['git','-C',str(w),'add','--',name],check=True,capture_output=True)
short=g('diff','--cached','--shortstat');p=s/'final-cut-b-cases.commit'
p.write_text('test: cover final handoff source cases and explicit real page deadline\n\nAdd three automatic tests for quarantine and disabled-actor discovery/history. Preserve actual thirty-minute deadline as a separately selected mandatory acceptance method outside the sealed 1800s automatic gate. Keep all71 prior methods unchanged. Source only; no execution claim.\n\nWork manifest: '+short+' in '+name+'.\n\nLanding-Basis: founder '+datetime.now(timezone.utc).date().isoformat()+' · PR96/97 local source-first witness commitment\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(p)],check=True,capture_output=True)
assert not g('status','--porcelain')
result={'at':datetime.now(timezone.utc).isoformat(),'head':g('rev-parse','HEAD'),'tree':g('rev-parse','HEAD^{tree}'),'bytes':len(new),'sha256':hashlib.sha256(new).hexdigest(),'shortstat':short,'automatic_methods':74,'explicit_acceptance_methods':1,'unchanged_prior_method_ASTs':71,'clean':True,'tests_executed':0}
p=s/'final-cut-b-cases-result.json';p.write_text(json.dumps(result,indent=2)+'\n')
for artifact in [Path(__file__),p,r/'MANIFEST.json',r/'FINAL-IDENTITY.json',*[r/x['path'] for x in m['files']]]:cp(artifact)
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write('- '+result['at']+' — **Final source cases committed before product.** W2'+result['head']+'/tree'+result['tree']+'; '+short+'. Source201690/8a94ab18;71 original ASTs/full179826prefix exact,74 automatic methods plus1 explicit30-minute acceptance. Root whole-read8430-byte handback and full original21858-byte append, verified sole6-byte name extension and13 artifacts/22 inputs. Source-only; independent final signature pending. No runtime or product installed.\n')
print(json.dumps(result,indent=2))
