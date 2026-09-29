*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import ast,hashlib,json,subprocess
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');r=s/'makers/governed-handoff-cut-b-remaining-witnesses-4650-r1';prefix='exchange/session-prepared-2026-09-25/'
def g(repo,*args):return subprocess.check_output(['git','-C',str(repo),*args],text=True).strip()
def cp(p):subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+str(p.relative_to(s)),str(c)],check=True,capture_output=True)
assert g(w,'rev-parse','HEAD')=='9bbb60f10958f592fdcb782f652534f9047ddc28' and not g(w,'status','--porcelain')
assert g(c,'rev-parse','HEAD')=='28f93f7cb36d0ba6a788ec02603600e89b068ac9' and not g(c,'diff','--cached','--name-only')
m=json.loads((r/'MANIFEST-FINAL-r2.json').read_text())
for x in m['files']:
 b=Path(x['path']).read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
name='packages/spine/tests/test_governed_handoff.py';old=(w/name).read_bytes();addition=(r/'remaining.append.py.txt').read_bytes();new=old+addition
assert len(old)==132036 and hashlib.sha256(old).hexdigest()=='86761eabb543b61a61cae8c95129511c602c3e53095c9e04ecc72eae4fdd76d3'
assert new==(r/'test_governed_handoff.candidate.py.txt').read_bytes()
def methods(b):return {(x.name,y.name):ast.dump(y,include_attributes=False) for x in ast.parse(b).body if isinstance(x,ast.ClassDef) for y in x.body if isinstance(y,ast.FunctionDef) and y.name.startswith('test_')}
a,b=methods(old),methods(new);assert len(a)==60 and len(b)==71 and all(b[k]==v for k,v in a.items());compile(ast.parse(new),name,'exec')
t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/PRESUMED_RULINGS.md').open('a') as f:f.write('''\n\n## PR-93 — '''+t+''' — finite remaining handoff source witnesses

- **Question:** Which remaining B branches and independently found regressions should be committed before corrected product source?
- **Assumed decision:** Adopt exact46928-byte appendac2891bc on9bbb, preserving132036 baseline bytes and60 method ASTs. Eleven new methods cover public cancelled/reclaimed reads, pending conflict cancellation, late known history, immediate/savepoint proof captures, pages, source classification, seven tenant relations, actual app-role entry and actor predicates, and separately selectable local-TSA/file transport. FP-1/SQ-1 requires precise same-episode unsupported-occurrence manualization; SQ-2 pairs healthy distinct owner with disabled ratifier and lawful manual cancellation. Preserve all source-model/provenance limits.
- **Reasoning and evidence:** T2 fictional proof-adjacent source commitment, no real-use cliff. Root read whole15914-byte handback2e5dbcd5 and entire append/reused helpers, verified10 final artifacts and exact candidate178964/1ab99253. Independent nonbuilder4651 source review actually dispatched before integration. Missing prerequisites/incorrect helper/role/error priority never earn behavioral RED; full runtime remains unrun.
- **Reversal cost:** New test append and mechanically derived map only inside16-path ceiling; no old assertions, guards, fixtures, schema, privileges, providers or runtime change.71 methods are source commitments, not passing behavior. Quarantine attainability, overdue page-stale positive, SQ-2 discovery/later claimed-owner/historical-result dimensions and other prior B/C obligations remain explicit.
- **Undo path:** Later reviewed additive revert only. Preserve original frozen proposal and both conditional product reviews. Whole report/patch/manifests are saved; exact full candidate is committed in W2 rather than redundantly copied into evidence. Product correction and finite runtime remain separate, with all specific holds and formal admission requirements unchanged.
''')
(w/name).write_bytes(new)
z=subprocess.run(['python3',str(w/'tools/archmap.py')],cwd=str(w),capture_output=True,check=True)
for ext,data in [('stdout',z.stdout),('stderr',z.stderr)]:p=s/('remaining-cut-b-archmap.'+ext);p.write_bytes(data);cp(p)
changed=g(w,'diff','--name-only').splitlines();assert set(changed)<={name,'ARCHITECTURE_MAP.md'} and name in changed
subprocess.run(['git','-C',str(w),'diff','--check'],check=True,capture_output=True)
subprocess.run(['git','-C',str(w),'add','--',*changed],check=True,capture_output=True)
num,short=g(w,'diff','--cached','--numstat'),g(w,'diff','--cached','--shortstat');msg=s/'remaining-cut-b-witnesses.commit'
msg.write_text('test: cover remaining handoff source transitions and review regressions\n\nAppend eleven source-first methods covering public recovery reads, precise historical occurrence classification, tenant isolation, invalid actor disposition, proof capture and file transport. Keep all60 prior methods and entire source prefix. No runtime, full acceptance or external provenance claim.\n\nWork manifest (Git numstat):\n'+num+'\n\nLanding-Basis: founder '+datetime.now(timezone.utc).date().isoformat()+' · PR93 local source witness commitment\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg)],check=True,capture_output=True);assert not g(w,'status','--porcelain')
result={'at':datetime.now(timezone.utc).isoformat(),'head':g(w,'rev-parse','HEAD'),'tree':g(w,'rev-parse','HEAD^{tree}'),'shortstat':short,'numstat':num,'bytes':len(new),'sha256':hashlib.sha256(new).hexdigest(),'test_methods':71,'unchanged_prefix_bytes':len(old),'unchanged_prior_method_ASTs':60,'tests_executed':0,'clean':True}
p=s/'remaining-cut-b-witnesses-result.json';p.write_text(json.dumps(result,indent=2)+'\n')
for p in [Path(__file__),p,s/'briefs/governed-cut-b-remaining-witness-review-4651.md',*[r/n for n in ['HANDOFF.md','INPUTS.json','MANIFEST-FINAL-r2.json','MANIFEST-FINAL.json','FINAL-IDENTITY.json','FINAL-IDENTITY-r2.json','remaining.patch','SELECTORS.json','STATIC-CHECKS.json','finalize_static.py']]]:cp(p)
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
 f.write('- '+result['at']+' — **PR93 remaining source witnesses actually committed.** W2'+result['head']+'/tree'+result['tree']+'; Git '+short+'. Candidate178964/1ab99253 preserves full132036-byte prefix and60 ASTs;71 methods total, new11 unrun. Root read whole frozen15914-byte maker handback and46928-byte append;10 final artifacts verified. Nonbuilder4651 reviews exact append independently. Quarantine/overdue stale/SQ-2 discovery-and-claimed-owner gaps remain; no product or runtime. Full candidate is preserved in this commit, with patch/whole account/manifests in evidence; no redundant full source copy.\n')
print(json.dumps(result,indent=2))
