*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Root-only local integration after exact source-first witness commitment."""
from pathlib import Path
from datetime import datetime,timezone
import ast,hashlib,json,subprocess,sys
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
r=s/'makers/governed-handoff-cut-b-4650-r4';r3=s/'makers/governed-handoff-cut-b-4650-r3';prefix='exchange/session-prepared-2026-09-25/'
expected=sys.argv[1]
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
def cp(p):subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+str(p.relative_to(s)),str(c)],check=True,capture_output=True)
assert git('rev-parse','HEAD')==expected and not git('status','--porcelain')
testname='packages/spine/tests/test_governed_handoff.py';tests=(w/testname).read_bytes();tree=ast.parse(tests)
methods=[n.name for cls in tree.body if isinstance(cls,ast.ClassDef) for n in cls.body if isinstance(n,ast.FunctionDef)]
assert sum(n.startswith('test_') for n in methods)==74
assert methods.count('acceptance_real_thirty_minute_page_deadline_seals_stale_exactly_once')==1
for name,digest in [('governed-cut-b-r4-producer-cure-ORDINARY-4651.md','3f584fd6925a0d893b04d4061610ccdd538fb4e2280cb447d2ae2500f218d2a5'),('governed-cut-b-r4-sql-cure-ORDINARY-4645.md','910146f8d14300bd39640ff168dc92cf2c1e1fad1b2a29088b26ecb1e45c2e73')]:
 assert hashlib.sha256((s/'doors'/name).read_bytes()).hexdigest()==digest
assert (s/'doors/governed-cut-b-final-cases-ORDINARY-4651.md').exists()
for x in json.loads((r/'MANIFEST-FINAL.json').read_text())['files']:
 b=Path(x['path']).read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
targets={'db/migrations/0127_governed_emergency_handoff.sql':r/'0127_governed_emergency_handoff.sql',
 'packages/spine/triage/handoff.py':r/'handoff.py','packages/spine/api/console_api.py':r3/'console_api.candidate.py.txt',
 'packages/spine/statespec/model.py':r3/'statespec-model.candidate.py.txt','packages/spine/store/fold.py':r3/'fold.candidate.py.txt',
 'verifier/EXPORT_FORMAT.md':r3/'EXPORT_FORMAT.candidate.md'}
subprocess.run(['git','-C',str(w),'apply','--check',str(r/'product.patch')],check=True,capture_output=True)
t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/PRESUMED_RULINGS.md').open('a') as f:f.write('''\n\n## PR-98 — '''+t+''' — integrate the complete independently reviewed B source

- **Question:** What source may be installed for the first actual governed handoff database execution?
- **Assumed decision:** Apply exact frozen r4 six-path product patch after source-first final cases committed at'''+expected+''', then regenerate only the mechanical architecture map and make a local commit. Existing worker/release/paging/fake/races/126 migrations/guards and all tests remain exact.
- **Reasoning and evidence:** T2 fictional schema/authority/proof-adjacent source; no production or real-use cliff. Whole SQL and producer original/cure accounts are preserved; independent bounded source signatures close FP1/SQ1/2/3. Root reviewed final cases and independent account before invoking this script. Source-only signatures do not assert actual SQL/roles/triggers/entry correctness.74 automatic methods plus1 explicit real-clock acceptance method remain separately counted.
- **Reversal cost:** Exact six product paths and generated map within16-path ceiling. No runtime, permission/policy change beyond reviewed product, performer/C expansion, formal admission or external act. Baseline source remains committed and reversible additively.
- **Undo path:** Reviewed additive cure/revert only; no history rewrite. First finite owned runtime must establish migration and authenticated app-role approval prerequisites before further behavioral verdicts. Live catalogue will be measured before source census anchors move. Full B/C/oracle/examination/real-use and all specific holds persist.\n''')
subprocess.run(['git','-C',str(w),'apply',str(r/'product.patch')],check=True,capture_output=True)
for name,p in targets.items():
 assert (w/name).read_bytes()==p.read_bytes(),name
 if name.endswith('.py'):compile(ast.parse((w/name).read_bytes()),name,'exec')
assert (w/testname).read_bytes()==tests
z=subprocess.run(['python3',str(w/'tools/archmap.py')],cwd=w,capture_output=True,check=True)
for ext,data in [('stdout',z.stdout),('stderr',z.stderr)]:p=s/('cut-b-integration-archmap.'+ext);p.write_bytes(data);cp(p)
changed=git('diff','--name-only').splitlines()+git('ls-files','--others','--exclude-standard').splitlines()
assert set(changed)==set(targets)|{'ARCHITECTURE_MAP.md'},changed
subprocess.run(['git','-C',str(w),'diff','--check'],check=True,capture_output=True)
subprocess.run(['git','-C',str(w),'add','--',*changed],check=True,capture_output=True)
num=git('diff','--cached','--numstat');short=git('diff','--cached','--shortstat');p=s/'cut-b-product.commit'
p.write_text('feat: add governed emergency handoff authority and durable state\n\nInstall reviewed artifact approval, source-bound episodes, guarded attempts and permits, proof mirrors and private reads. Preserve existing performer; actual runtime validation remains pending.\n\nWork manifest:\n'+num+'\n\nLanding-Basis: founder '+datetime.now(timezone.utc).date().isoformat()+' · PR98 local reviewed source integration\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(p)],check=True,capture_output=True)
assert not git('status','--porcelain')
result={'at':datetime.now(timezone.utc).isoformat(),'head':git('rev-parse','HEAD'),'tree':git('rev-parse','HEAD^{tree}'),'test_sha256':hashlib.sha256(tests).hexdigest(),'shortstat':short,'clean':True,'runtime_executed':False}
p=s/'cut-b-product-integration-result.json';p.write_text(json.dumps(result,indent=2)+'\n');cp(p);cp(Path(__file__))
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write('- '+result['at']+' — **Complete reviewed B product source locally integrated.** W2'+result['head']+'/tree'+result['tree']+'; '+short+'. Exact six candidates plus generated map; all tests unchanged. No runtime or full B verdict; first owned prerequisite execution next.\n')
print(json.dumps(result,indent=2))
