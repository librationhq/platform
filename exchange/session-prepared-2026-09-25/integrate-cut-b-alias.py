*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime, timezone
import ast, hashlib, json, subprocess
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');prefix='exchange/session-prepared-2026-09-25/'
def g(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
def cp(p):subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+str(p.relative_to(s)),str(c)],check=True,capture_output=True)
def checked(p,row):
    b=p.read_bytes();assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'];return b
assert g('rev-parse','HEAD')=='ccd25e88178378d6798e1eaaeea8b18924870f19' and not g('status','--porcelain')
run=s/'cut-b-producer-runtime-20260929';r=json.loads((run/'result.json').read_text())
assert r['child_returncode']==0 and r['group_gone'] and r['source_unchanged'] and r['port_free_after'] and not r['timeout'] and not r['observer_errors'] and all(x['absent'] for x in r['cleanup'])
for p in sorted(run.iterdir()):cp(p)
base=s/'makers/governed-handoff-sql-alias-4650-r1';m=base/'MANIFEST.json'
for row in json.loads(m.read_text())['files']:p=base/row['path'];checked(p,row);cp(p)
cp(m)
for row in json.loads((base/'INPUTS.json').read_text()):
    b=subprocess.check_output(['git','-C',str(w),'show',row['git']+':'+row['path']]) if 'git' in row else Path(row['path']).read_bytes()
    assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
for stem in ['governed-cut-b-record-field-ORDINARY-4645','governed-cut-b-alias-ORDINARY-4645']:
    m=s/'doors'/f'{stem}.manifest.json';doc=json.loads(m.read_text())
    for row in doc['artifacts']:p=Path(row['path']);checked(p,row);cp(p)
    cp(m)
t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/PRESUMED_RULINGS.md').open('a') as f:f.write('''\n\n## PR-106 — '''+t+''' — measured recovery alias cure and remaining B controls

- **Question:** What corrects the observed recovery-completion alias error while retaining every proof obligation?
- **Assumed decision:** Integrate independently reviewed maker4650 two-line0127 alias rename a to recovery_attempt in eh_episode_guard, retaining the declared artifact variable and all query predicates. After clean commit, run49 unchanged selectors: the remaining48 store/proof/fence/history/origin/source/remaining cases plus the one errored final history case. Existing worker85/5586 owns a finite600s lease; omit passed producers/final cases, long acceptance, export and intended walking RED.
- **Reasoning and evidence:** T2 isolated fictional proof correction/verification, no real-use cliff. Actual3-case run reached2PASS and one AmbiguousColumn. Complete candidate reverses exactly toccd25 except this alias and its two qualifiers; maker census and independent review bounded to source. PR10519producer cases passed33.184s with both observed containers/volumes and process positively closed. Source test anchors remain separately pending measured census.
- **Reversal cost:** Two source lines only; all guards, values, tests, prior126 migrations, worker/release/paging/fake and other files preserved. Broader runtime can expose further defects and is not assumed green.
- **Undo path:** Additive reviewed correction/revert; preserve whole failed and positive evidence and cleanup exact owned resources. No new provider/TSA or external authority; clock/export/C/full oracle and admission obligations remain. All specific holds survive.\n''')
name='db/migrations/0127_governed_emergency_handoff.sql';old=(w/name).read_bytes();candidate=(base/'0127_governed_emergency_handoff.sql').read_bytes()
before=b'JOIN spine.emergency_handoff_attempts a USING(tenant_id,attempt_id)\n    WHERE a.tenant_id=NEW.tenant_id AND a.episode_id=NEW.episode_id'
after=b'JOIN spine.emergency_handoff_attempts recovery_attempt USING(tenant_id,attempt_id)\n    WHERE recovery_attempt.tenant_id=NEW.tenant_id AND recovery_attempt.episode_id=NEW.episode_id'
assert old.count(before)==1 and old.replace(before,after)==candidate
(w/name).write_bytes(candidate)
subprocess.run(['git','-C',str(w),'diff','--check'],check=True,capture_output=True)
subprocess.run(['git','-C',str(w),'add','--',name],check=True,capture_output=True)
p=s/'cut-b-alias.commit';p.write_text('fix: disambiguate handoff recovery attempt query\n\nRename the query alias that collided with the artifact record in the recovery-completion guard. All predicates and variables retain their meaning.\n\nWork manifest: two alias lines in db/migrations/0127_governed_emergency_handoff.sql.\n\nLanding-Basis: founder 2026-09-29 · PR106 reviewed local runtime cure\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(p)],check=True,capture_output=True);assert not g('status','--porcelain')
out={'at':datetime.now(timezone.utc).isoformat(),'head':g('rev-parse','HEAD'),'tree':g('rev-parse','HEAD^{tree}'),'clean':True,'bytes':len(candidate),'sha256':hashlib.sha256(candidate).hexdigest(),'runtime_cure_unverified':True}
p=s/'cut-b-alias-result.json';p.write_text(json.dumps(out,indent=2)+'\n');cp(p);cp(Path(__file__))
tree=ast.parse((w/'packages/spine/tests/test_governed_handoff.py').read_text())
excluded={'GovernedHandoffProducer','GovernedHandoffCutBProducer','GovernedHandoffCutBWalking','GovernedHandoffCutBExportTransport','GovernedHandoffCutBFinalCases'}
selectors=['packages.spine.tests.test_governed_handoff.'+cl.name+'.'+fn.name for cl in tree.body if isinstance(cl,ast.ClassDef) and cl.name not in excluded for fn in cl.body if isinstance(fn,ast.FunctionDef) and fn.name.startswith('test_')]
assert len(selectors)==48
selectors.insert(0,'packages.spine.tests.test_governed_handoff.GovernedHandoffCutBFinalCases.test_claimed_task_owner_does_not_restore_artifact_authority_or_erase_known_history')
release={'source':out['head'],'worker':85,'r16_lease_closed':True,'selectors':selectors,'timeout_seconds':600,'scope':'PR10649unchangedBcontrols,noTSAorwalkingorlongacceptance'}
p=s/'cut-b-store-runtime-release.json';assert not p.exists();p.write_text(json.dumps(release,indent=2)+'\n');cp(p)
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write('- '+out['at']+' — **19producer controls PASS; reviewed alias cure integrated.** Two observed class databases/volumes fully closed,33.184s unittest/33.74546275s outer. Whole PR104 and alias source reviews preserved,7 maker artifacts/4 inputs verified. W2 '+out['head']+'/tree '+out['tree']+' clean.49 remaining unchanged B controls released with600s bound; fullB unestablished.\n')
print(json.dumps(out,indent=2))
