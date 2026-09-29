*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import ast,hashlib,json,subprocess
s=Path(__file__).parent
c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
base='7568bc4f9d3380fd916adac6c18bdc92ff5892c3'
target='packages/spine/tests/test_governed_handoff.py'
def g(*args):return subprocess.check_output(['git','-C',str(w),*args],text=True).strip()
def sha(b):return hashlib.sha256(b).hexdigest()
def copy(p):
    subprocess.run(['python3',str(s/'copy-report.py'),str(p),'exchange/session-prepared-2026-09-25/'+str(p.relative_to(s)),str(c)],check=True,capture_output=True)
assert g('rev-parse','HEAD')==base and not g('status','--porcelain')
p=s/'doors/governed-cut-b-instrument-SOURCE-BYPASS-4645.manifest.json'
assert sha(p.read_bytes())=='b2b752bf0568c1ad0429a10d90485e2ba7187199948b968e5cafdb3264c4523a'
m=json.loads(p.read_text())
for r in [m['report'],*m['artifacts']]:
    b=Path(r['path']).read_bytes();assert len(b)==r['bytes'] and sha(b)==r['sha256']
for f in [p,Path(m['report']['path']),*[Path(r['path']) for r in m['artifacts']],Path(__file__),s/'later-witness-release-checkpoint-result.json']:copy(f)
t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/PRESUMED_RULINGS.md').open('a') as f:
    f.write('\n\n## PR-90 — '+t+' — distinguish recovery write refusal from outer commit refusal\n\n')
    f.write('- **Question:** How must the incomplete-recovery witness show that its named refusal occurs after the transaction body, rather than accepting an early same-named write error?\n')
    f.write('- **Assumed decision:** Add one local body-end marker, initially false, set only after successful known-outcome write and the in-transaction outcome assertion; require it after catching the existing named error. Preserve the outer transaction boundary, absence of SET CONSTRAINTS in this negative, SQLSTATE/name/rollback assertions and all other tests/product.\n')
    f.write('- **Reasoning and evidence:** T2 fictional proof-adjacent witness correction, no real-use cliff. Whole18334-byte distinct source bypass d2c2b98f read and report/10 companions verified. CB-BF1 is P2 static control flow: immediate same-named23514 can skip the body assertion yet satisfy current rollback checks. It is not an observed product defect;0127 is absent.\n')
    f.write('- **Reversal cost:** One new-witness method, additive marker/assertion only. No schema, API, guard, old-test, map, permission or runtime dependency changes. Original7568 and all accounts remain.\n')
    f.write('- **Undo path:** Later additive revert only. After source commitment, one finite30-second stdlib-only discriminator may execute the exact extracted method against explicit synthetic early/deferred transaction models, comparing original and corrected bytes; no project imports, PostgreSQL, SQLite, network or fixture acquisition. This can establish only witness control flow, never real deferred SQL behavior. Independent ordinary/distinct source cure checks and eventual actual SQL witness remain owed; all specific holds persist.\n')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
    f.write('- '+t+' — **Whole distinct source bypass conditional CB-BF1 preserved.**18334-byte accountd2c2b98f read and11 report/companion identities verified. Narrow instruments preserve incumbent mechanisms;0127 absent and full B NOT READY. One static timing false-positive requires body-end marker. PR90 records the correction and separately bounded pure control-flow measurement, not SQL runtime. Prior ordinary SAFE remains its own judgment with all qualifications.\n')
old=(w/target).read_bytes();assert sha(old)=='def49e00990703b9e3ddee2f21b9409140243aa2e5055eab530de3c2eb294d7d'
before=b"        facts=self._facts(episode)\n        with self.assertRaises(psycopg.Error) as got:\n            with self.conn.transaction():\n                self._known(attempt,receipt)\n                self.assertEqual(self._facts(episode)[-1]['operation'],'outcome_observed')\n                # No SET CONSTRAINTS: refusal must really fire at outer COMMIT.\n        self.assertEqual(got.exception.sqlstate,'23514')\n"
after=b"        facts=self._facts(episode)\n        reached_body_end=False\n        with self.assertRaises(psycopg.Error) as got:\n            with self.conn.transaction():\n                self._known(attempt,receipt)\n                self.assertEqual(self._facts(episode)[-1]['operation'],'outcome_observed')\n                # No SET CONSTRAINTS: refusal must really fire at outer COMMIT.\n                reached_body_end=True\n        self.assertTrue(reached_body_end,'Expected refusal at outer COMMIT, not an earlier source statement')\n        self.assertEqual(got.exception.sqlstate,'23514')\n"
assert old.count(before)==1
new=old.replace(before,after)
def methods(b):return {n.name+'.'+f.name:ast.dump(f) for n in ast.parse(b).body if isinstance(n,ast.ClassDef) for f in n.body if isinstance(f,ast.FunctionDef) and f.name.startswith('test_')}
om,nm=methods(old),methods(new)
name='GovernedHandoffCutBHistory.test_incomplete_recovery_closure_refuses_outer_commit_and_rolls_back_outcome'
assert [k for k in om if om[k]!=nm[k]]==[name] and len(nm)==54
assert new[:46397]==old[:46397]
(w/target).write_bytes(new)
assert g('diff','--name-only')==target
subprocess.run(['git','-C',str(w),'diff','--check'],check=True,capture_output=True)
patch=s/'handoff-commit-timing-correction.patch'
patch.write_text(subprocess.check_output(['git','-C',str(w),'diff','--',target],text=True))
subprocess.run(['git','-C',str(w),'add','--',target],check=True,capture_output=True)
num,short=g('diff','--cached','--numstat'),g('diff','--cached','--shortstat')
msg=s/'handoff-commit-timing-correction.commit'
msg.write_text('test: require recovery witness to reach outer commit\n\nRequire successful completion of the transaction body before accepting its named deferred error. Preserve existing error identity and rollback assertions; an early same-named source refusal must fail this witness. Source-only correction for distinct bypass CB-BF1; no actual SQL behavior has been measured.\n\nWork manifest (Git numstat):\n'+num+'\n\nLanding-Basis: founder 2026-09-29 · PR90 source timing discriminator\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg)],check=True,capture_output=True)
assert not g('status','--porcelain')
r={'at':datetime.now(timezone.utc).isoformat(),'base':base,'head':g('rev-parse','HEAD'),'tree':g('rev-parse','HEAD^{tree}'),'shortstat':short,'numstat':num,'candidate_bytes':len(new),'candidate_sha256':sha(new),'unchanged_other_methods':53,'old_prefix_bytes':46397,'old_prefix_exact':True,'runtime':False,'clean':True}
out=s/'handoff-commit-timing-correction-result.json';out.write_text(json.dumps(r,indent=2)+'\n');copy(out);copy(patch)
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
    f.write('- '+r['at']+' — **PR90 timing witness correction actually committed.** W2 '+r['head']+'/tree'+r['tree']+'; Git '+short+'. Exact46397-byte earlier prefix and53 other method ASTs conserved. No other tracked path/product/map changed; clean after commit. Pure discriminator and independent source cure reviews still pending, no actual SQL outcome claimed.\n')
print(json.dumps(r,indent=2))
