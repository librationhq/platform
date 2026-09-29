*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime, timezone
import ast, copy, hashlib, json, re, subprocess
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');prefix='exchange/session-prepared-2026-09-25/'
def g(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
def cp(p):subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+str(p.relative_to(s)),str(c)],check=True,capture_output=True)
assert g('rev-parse','HEAD')=='bb20744b51ae01f80de62a710c33adaab7257f00' and not g('status','--porcelain')
run=s/'cut-b-store-runtime-20260929';result=json.loads((run/'result.json').read_text())
assert result['child_returncode']==1 and result['group_gone'] and result['source_unchanged'] and result['port_free_after'] and not result['timeout'] and not result['observer_errors'] and all(x['absent'] for x in result['cleanup'])
for p in run.iterdir():cp(p)
base=s/'makers/governed-handoff-census-4651-r1';manifest=json.loads((base/'MANIFEST.json').read_text())
for row in manifest['artifacts']+manifest['original_runtime_inputs']:
    p=Path(row['path']);b=p.read_bytes();assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
    if p.parent==base:cp(p)
for row in manifest['git_source_inputs']:
    b=subprocess.check_output(['git','-C',str(w),'show',row['revision']+':'+row['path']]);assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
cp(base/'MANIFEST.json')
# Independent root review of the non-root-authored proposal, no project imports.
helper=ast.parse((w/'packages/spine/tests/sqltext.py').read_text())
selected=[n for n in helper.body if isinstance(n,ast.FunctionDef) and n.name=='strip_comments' or isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='_DOLLAR' for x in n.targets)]
assert len(selected)==2
ns={'re':re};exec(compile(ast.Module(body=selected,type_ignores=[]),'<unchanged-pure-sql-helper>','exec'),ns)
paths=sorted((w/'db/migrations').glob('*.sql'));assert len(paths)==127
for p in paths[:126]:assert p.read_bytes()==subprocess.check_output(['git','-C',str(w),'show','76ba356a48290a665aaa9a988f574b219e00e9ba:db/migrations/'+p.name])
raw=[p.read_text() for p in paths];stripped=[ns['strip_comments'](text) for text in raw]
patterns={'always':r'ENABLE\s+ALWAYS\s+TRIGGER','enable_rls':r'ENABLE\s+ROW\s+LEVEL\s+SECURITY','force_rls':r'FORCE\s+ROW\s+LEVEL\s+SECURITY'}
counts={key:{'stripped':sum(len(re.findall(pat,text,re.I)) for text in stripped),'raw':sum(len(re.findall(pat,text,re.I)) for text in raw)} for key,pat in patterns.items()}
assert counts=={'always':{'stripped':103,'raw':110},'enable_rls':{'stripped':63,'raw':63},'force_rls':{'stripped':63,'raw':65}}
name='packages/spine/tests/test_migrations.py';old=(w/name).read_text();new=(base/'test_migrations.candidate.py.txt').read_text()
assert hashlib.sha256(old.encode()).hexdigest()=='bd0bb6f7b25889ccd1ba4c6437e62499d2b768a6993fbe31ee16cdd32e7eb85a'
before=ast.parse(old);after=ast.parse(new)
target='test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING'
bf=next(n for n in ast.walk(before) if isinstance(n,ast.FunctionDef) and n.name==target)
af=next(n for n in ast.walk(after) if isinstance(n,ast.FunctionDef) and n.name==target)
af.body[0]=copy.deepcopy(bf.body[0]);changes=0
for node in ast.walk(af):
    if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr=='assertEqual' and len(node.args)>=2 and isinstance(node.args[1],ast.Constant) and node.args[1].value in (103,63):
        node.args[1].value={103:67,63:56}[node.args[1].value];changes+=1
assert changes==2 and ast.dump(before)==ast.dump(after)
audit={'at':datetime.now(timezone.utc).isoformat(),'reviewer':'root; did not author candidate','source':g('rev-parse','HEAD'),'candidate_sha256':hashlib.sha256(new.encode()).hexdigest(),'counts':counts,'old126_exact':True,'all_executable_AST_except_two_expected_integers_exact':True,'maker_artifacts_verified':len(manifest['artifacts']),'runtime_inputs_verified':3,'git_inputs_verified':4,'reviewer4645':'usage-limit error; no report produced','full_b_runtime':'49tests/212.830s;44passed,5failed;notGREEN'}
p=s/'census-root-review.json';p.write_text(json.dumps(audit,indent=2)+'\n');cp(p)
p=s/'census-root-review.md';p.write_text('''# Root review of existing census proposal at stop

Bounded source SAFE for maker4651 proposal. Root did not author the candidate. The assigned reviewer4645 hit the usage limit before producing a report; this root review is explicit replacement ownership, not an attributed child signature.

Read the complete handback and patch, original live catalogue and failed-run evidence, unchanged scanner and target method. Independently extracted only the pure scanner and counted all127 migration sources:103/110 ALWAYS stripped/raw,63/63 ENABLE RLS,63/65 FORCE RLS. All126 predecessor migration bytes match76ba. Candidate full-module AST becomes exactly original by restoring its single extended docstring and two expected integers; no helper, regex, guard, message or other assertion changed. The annotations preserve historical observations and distinguish source spelling counts from live aggregates. The98/74/59/59 engine census is historical root evidence, not a fresh identity-set or internal-trigger proof.

Maker's six artifacts, three raw runtime inputs and four Git receipts verified. Prior alias failure remains in its dated run; the later unchanged history selector now passed onbb20744. New49case run has44passes/fivefailures, so this review grants no fullB/oracle/admission status. Normal source test validation follows integration. All specific holds and founder stop remain.
''');cp(p)
t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/PRESUMED_RULINGS.md').open('a') as f:f.write('''\n\n## PR-107 — '''+t+''' — complete pending census maintenance at founder stop

- **Question:** How can the completed census proposal be closed when its assigned checker hit the usage limit?
- **Assumed decision:** Root, who did not author the candidate, independently reviews its exact source and scanner counts, integrates only the two measured anchors plus additive annotations, and runs the existing migration-lint module. No new agent or feature work. Save the finished49case run and five unresolved failures for continuation.
- **Reasoning and evidence:** T2 verification-instrument maintenance for the already integrated fictional schema; no real-use cliff or new instrument authority. Counts and whole AST conservation independently measured; root source review preserved.49tests212.830s yielded44PASS/fiveFAIL, not fullGREEN; all nine observed containers/nine volumes and group positively closed.
- **Reversal cost:** Two expected integers and dated prose in the existing permitted file; every other executable AST exact. No test is skipped/deleted and no matching regex or threshold weakened.
- **Undo path:** Additive correction/revert if measurement is disproved. No more runtime/resource or repair cycle after this bounded source validation. Preserve unfinished C plan and review as usage-limit failures without a fabricated handback; write STOP/handoff and commit.\n''')
(w/name).write_text(new);subprocess.run(['git','-C',str(w),'diff','--check'],check=True,capture_output=True)
subprocess.run(['git','-C',str(w),'add','--',name],check=True,capture_output=True)
p=s/'cut-b-census.commit';p.write_text('test: reconcile migration anchors with governed handoff schema\n\nRefresh measured source spelling counts and append the dated source/live census while preserving every guard and historical account. Independent root review of maker4651 proposal.\n\nWork manifest: packages/spine/tests/test_migrations.py, two expected integers and additive comments/docstring.\n\nLanding-Basis: founder 2026-09-29 · PR107 finish pending census before stop\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(p)],check=True,capture_output=True)
assert not g('status','--porcelain')
out={'at':datetime.now(timezone.utc).isoformat(),'head':g('rev-parse','HEAD'),'tree':g('rev-parse','HEAD^{tree}'),'clean':True,'counts':counts}
p=s/'cut-b-census-result.json';p.write_text(json.dumps(out,indent=2)+'\n');cp(p);cp(Path(__file__));print(json.dumps(out,indent=2))
