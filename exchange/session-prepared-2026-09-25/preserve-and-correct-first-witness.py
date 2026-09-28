*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime, timezone
import ast, hashlib, json, subprocess

s = Path(__file__).parent
c = Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
w = Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
d = s / 'makers/governed-handoff-cut-b-witnesses-4650-r2/producer-walking-corrected-FROZEN'
base = '858d47be9688206fbdc06d2403537ca7b5b2f975'
target = 'packages/spine/tests/test_governed_handoff.py'
def git(*args):
    return subprocess.check_output(['git', '-C', str(w), *args], text=True).strip()
def digest(b):
    return hashlib.sha256(b).hexdigest()
def copy(p):
    subprocess.run(['python3', str(s/'copy-report.py'), str(p), 'exchange/session-prepared-2026-09-25/'+str(p.relative_to(s)), str(c)], check=True, capture_output=True)
assert git('rev-parse','HEAD') == base and not git('status','--porcelain')
manifest = s/'doors/governed-cut-b-first-witness-ORDINARY-4651.manifest.json'
assert digest(manifest.read_bytes()) == 'd43971b780fc88412b48130b463d57b9ab4d6e25da998cb661cfc723a7608820'
m = json.loads(manifest.read_text())
identities = [m['report'], *m['inputs_by_path'].values()]
for r in identities:
    b = Path(r['path']).read_bytes()
    assert len(b) == r['bytes'] and digest(b) == r['sha256'], r['path']
for r in m['git_sources']:
    b = subprocess.check_output(['git','-C',r['repository'],'show',r['ref']+':'+r['path']])
    assert len(b) == r['bytes'] and digest(b) == r['sha256'], r['path']
r = m['pr87_segment']
b = Path(r['path']).read_bytes()[r['segment_offset']:r['segment_offset']+r['segment_bytes']]
assert len(b) == r['segment_bytes'] and digest(b) == r['segment_sha256']
frozen = json.loads((d/'files-manifest.json').read_text())
for r in frozen:
    b = Path(r['path']).read_bytes()
    assert len(b) == r['bytes'] and digest(b) == r['sha256'], r['path']
inputs = json.loads((d/'inputs.json').read_text())
assert len(inputs) == 22
docket = c/'exchange/DOCKET-2026-09-26.md'
line = docket.read_text().splitlines()[779]
assert '**First producer/walking witness slice preserved, not integrated.**' in line and '23 inputs' in line
first = json.loads((s/'governed-first-witness-source-result.json').read_text())
assert first['head'] == base
for p in [manifest,Path(m['report']['path']),d/'files-manifest.json',*[Path(r['path']) for r in frozen],s/'integrate-governed-first-witness-slice.py',s/'governed-first-witness-source-result.json',Path(__file__)]:
    copy(p)
t = datetime.now(timezone.utc).isoformat()
with docket.open('a') as f:
    f.write('- '+t+' — **First witness inventory correction, append-only.** Docket line780, “First producer/walking witness slice preserved, not integrated.”, says23 input identities; the preserved script output and inputs.json contain22. Actual count rederived here is22. The original line/script remain unchanged; this corrects only that count.\n')
    f.write('- '+t+' — **First source witness checkpoint actually committed; ordinary W1 preserved.** W2 '+first['head']+'/tree'+first['tree']+'; Git '+first['shortstat']+'; exact candidate SHA'+first['candidate_sha256']+'. Only the new test module changed, map and product unchanged;22 methods comprise one preserved and21 new, runtime false. Whole11353-byte ordinary account025fd690 read and '+str(len(identities))+' report/file identities, '+str(len(m['git_sources']))+' immutable Git identities and exact PR87 segment verified. CONDITIONAL W1 P2: expected settings constants were type-checked instead of fetched values. No runtime failure/product defect inferred. Corrected frozen maker package copied whole; source-before-product preserved.\n')
with (c/'exchange/PRESUMED_RULINGS.md').open('a') as f:
    f.write('\n\n## PR-88 — '+t+' — actual-value settings witness correction\n\n')
    f.write('- **Question:** How should the first source witness satisfy independent W1 without weakening or expanding the configuration contract?\n')
    f.write('- **Assumed decision:** Retain fetched settings rows, keep exact expected row/value comparison, then apply strict Python int checks to the actual returned settings mapping. Change only the new test module; original Cut-A prefix and all other methods/product remain exact.\n')
    f.write('- **Reasoning and evidence:** T2 fictional proof-adjacent instrument correction, no real-use cliff; source-only local checkpoint. Whole ordinary account025fd690 identifies that dict equality admits60.0==60 while checking wanted.values() is tautological. This is source evidence, not an executed mutant or product bug.\n')
    f.write('- **Reversal cost:** One local witness correction within PR83 paths; no SQL, route, runtime, authority, assertion removal, old-test edit, schema or grant. Current W2 source858d47be remains preserved in Git.\n')
    f.write('- **Undo path:** Later reviewed additive revert only; preserve original conditional report and frozen candidates. Existing nonbuilder rechecks exact diff independently. Corrected product/schema/runtime remain unreleased until remaining witness inspection. All specific holds and formal ordinary/distinct bypass/register obligations persist.\n')
old = (w/target).read_bytes()
assert digest(old) == '5cbb790f7df81e4a70d9abf867c85bbb3ce632910e28a82ff5bd0b0134b03d95'
before = b'            self.assertEqual(cur.fetchall(),[(1,True,wanted)])\n            self.assertTrue(all(type(value) is int for value in wanted.values()))\n'
after = b'            settings_rows=cur.fetchall()\n            self.assertEqual(settings_rows,[(1,True,wanted)])\n            self.assertTrue(all(type(value) is int for value in settings_rows[0][2].values()))\n'
assert old.count(before) == 1
new = old.replace(before,after)
assert new[:5256] == old[:5256]
ot, nt = ast.parse(old), ast.parse(new)
def methods(tree):
    return {n.name+'.'+f.name:ast.dump(f) for n in tree.body if isinstance(n,ast.ClassDef) for f in n.body if isinstance(f,ast.FunctionDef) and f.name.startswith('test_')}
om,nm = methods(ot),methods(nt)
changed = [n for n in om if om[n] != nm[n]]
assert changed == ['GovernedHandoffCutBProducer.test_z_settings_are_exact_immutable_global_data_and_tenant_relations_force_rls']
assert len(om) == len(nm) == 22
(w/target).write_bytes(new)
subprocess.run(['git','-C',str(w),'diff','--check'],check=True,capture_output=True)
assert git('diff','--name-only') == target
patch = s/'governed-first-witness-W1.patch'
patch.write_text(subprocess.check_output(['git','-C',str(w),'diff','--',target],text=True))
subprocess.run(['git','-C',str(w),'add','--',target],check=True,capture_output=True)
num,short = git('diff','--cached','--numstat'),git('diff','--cached','--shortstat')
msg = s/'governed-first-witness-W1.commit'
msg.write_text('test: inspect returned handoff settings scalar types\n\nPreserve the exact settings comparison and inspect actual database-returned scalar values. The prior check inspected expected constants. Source-only correction for ordinary review W1; runtime remains unrun.\n\nWork manifest (Git numstat):\n'+num+'\n\nLanding-Basis: founder 2026-09-29 · PR88 local witness correction\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg)],check=True,capture_output=True)
assert not git('status','--porcelain')
result={'at':datetime.now(timezone.utc).isoformat(),'base':base,'head':git('rev-parse','HEAD'),'tree':git('rev-parse','HEAD^{tree}'),'numstat':num,'shortstat':short,'candidate_bytes':len(new),'candidate_sha256':digest(new),'old_prefix_exact':True,'unchanged_other_test_method_asts':21,'runtime':False,'clean':True}
out=s/'governed-first-witness-W1-result.json'
out.write_text(json.dumps(result,indent=2)+'\n')
copy(patch);copy(out)
with docket.open('a') as f:
    f.write('- '+result['at']+' — **PR88 witness correction actually committed.** W2 '+result['head']+'/tree'+result['tree']+'; Git '+short+'. Exact old5256-byte prefix and21 other method ASTs conserved; actual settings mapping now receives strict scalar checks. Source-only; zero new runtime and no product/map edit. Ordinary correction recheck is next; no whole-B/admission/external claim.\n')
print(json.dumps(result,indent=2))
