*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime, timezone
import ast, hashlib, json, subprocess

s=Path(__file__).parent
c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
d=s/'makers/governed-handoff-cut-b-witnesses-4650-r2'
base='bbca550c1878246894873f4f7d4b409ec36fad63'
def digest(b):return hashlib.sha256(b).hexdigest()
def git(*args):return subprocess.check_output(['git','-C',str(w),*args],text=True).strip()
def copy(p):
    subprocess.run(['python3',str(s/'copy-report.py'),str(p),'exchange/session-prepared-2026-09-25/'+str(p.relative_to(s)),str(c)],check=True,capture_output=True)
assert git('rev-parse','HEAD')==base and not git('status','--porcelain')
manifest=d/'FINAL-FILES-MANIFEST.json'
identity=d/'FINAL-IDENTITY.json'
assert digest(manifest.read_bytes())=='07e81bdb572d5bce4eeaf85a5e1e21637c22cd99ff71a82174f31aa714c58f79'
assert digest(identity.read_bytes())=='39587f696fa49fc026531046778a8a3a289a4a8145eb649903498d59507cb062'
rows=json.loads(manifest.read_text())['entries']
assert len(rows)==40
for r in rows:
    p=Path(r['path']);p.relative_to(d)
    b=p.read_bytes();assert len(b)==r['bytes'] and digest(b)==r['sha256'],r['path']
inputs=json.loads((d/'final-inputs.json').read_text())
assert len(inputs)==28
for r in inputs:
    if 'git' in r:b=subprocess.check_output(['git','-C',str(w),'show',r['git']+':'+r['path']])
    else:b=Path(r['path']).read_bytes()
    if 'segment_offset' in r:
        b=b[r['segment_offset']:r['segment_offset']+r['segment_bytes']]
        assert len(b)==r['segment_bytes'] and digest(b)==r['segment_sha256']
    else:assert len(b)==r['bytes'] and digest(b)==r['sha256'],r['path']
for p in [*[Path(r['path']) for r in rows],manifest,identity,Path(__file__),s/'later-witness-root-source-observations.md',s/'later-witness-root-static-check.json',s/'first-witness-review-checkpoint-result.json']:
    copy(p)
t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/PRESUMED_RULINGS.md').open('a') as f:
    f.write('\n\n## PR-89 — '+t+' — finite handoff source interfaces and later witnesses\n\n')
    f.write('- **Question:** Which exact private store interfaces and public read fields instantiate PR87 without granting new authority or presenting preparation as delivery?\n')
    f.write('- **Assumed decision:** Adopt whole SOURCE-INTERFACES13870/6da52fda: typed source INSERT/UPDATE inputs with all derived identities, times, generations, mirrors and exact proofs enforced by SQL; closed native xid8/receipt/observation/settlement fields; SECURITY INVOKER spine.eh_validate_entry(uuid,uuid,uuid,text,jsonb) returning only entry_at_db, first_due_at_db, permit_id, lease_generation, entry_epoch under the current locked transaction. No extra grant, role, security-definer, transferable stored authority or operation/progress GUC. Public attempts retain status=prepared|observed and add outbox_state plus contact_ref only, never endpoint/body/raw receipt.\n')
    f.write('- **Reasoning and evidence:** T2 fictional proof-adjacent source/instrument work, no real-use cliff. Root whole-read frozen10886-byte handoff621d1a4b,10724-byte coverage152e26da and interfaces, cumulatively all later source and patches;40 package files and28 input identities verified. Candidate112128/def49e00 keeps exact bbca46397-byte prefix, adds32 methods to54 total, all unrun. Ordinary nonbuilder source review is in progress. Direct SQL observation/receipt models prove only structural consistency; SQL preflight is neither callback nor COMMIT acknowledgment nor external lookup evidence.\n')
    f.write('- **Reversal cost:** Integrate only the three reviewed source-patch paths plus a mechanically regenerated map if changed, within PR83\'s16-path ceiling. Exact two global-name additions, two ordered0127 DROP allowances and one pages widening tuple; old parsers, resource helpers, assertions and126 migrations remain unchanged. This is a local witness/instrument candidate, not formal register/admission. Corrected product is still absent; named tests cannot claim RED through missing prerequisites.\n')
    f.write('- **Undo path:** Preserve frozen originals, earlier conditions/failures and all commits; only a later reviewed additive revert. Complete all B1–B8 guards before integrating0127; remaining B paired edge/proof/read/census obligations remain B, and the listed C process/timing/concurrency schedules remain unrun. After source commitment root may separately release corrected source drafts; no runtime or performer/release/paging change follows this record. Every specific original-verifier, PR63/PR76, token/metadata/register, sealed/vault/founder/real-use/external hold survives.\n')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
    f.write('- '+t+' — **Frozen later witness handback preserved; PR89 interfaces adopted.** Whole maker handoff621d1a4b and coverage152e26da read;40 files/28 input identities verified and copied with disclosure. Source-only draft contains54 methods,32 later, no tests run. Root\'s cumulative source corrections and unproven NUL hypothesis are preserved separately. Initial metadata-inspection code treated a dict as a list and raised KeyError; corrected read uses entries; no product/test result. Ordinary4651 reviewed exact source while final maker record was pending and now reads frozen records; source verdict pending.\n')
target='packages/spine/tests/test_governed_handoff.py'
old=(w/target).read_bytes();candidate=(d/'test_governed_handoff.final-candidate.py.txt').read_bytes()
assert candidate==old+(d/'later-witnesses.append.py.txt').read_bytes()
assert digest(old)=='7196e3a98af468dc2ac0f1dfb8356d0c38bd063e882c2f094a1c5ec07bd3d429'
assert digest(candidate)=='def49e00990703b9e3ddee2f21b9409140243aa2e5055eab530de3c2eb294d7d'
for p in ['later-witnesses.patch','migration-instrument-declarations.patch','apply-harness-witness.patch']:
    subprocess.run(['git','-C',str(w),'apply','--check',str(d/p)],check=True,capture_output=True)
    subprocess.run(['git','-C',str(w),'apply',str(d/p)],check=True,capture_output=True)
assert (w/target).read_bytes()==candidate
static=json.loads((d/'final-static-verification.json').read_text())
for name,r in static['instrument_candidates'].items():
    b=(w/name).read_bytes();assert len(b)==r['bytes'] and digest(b)==r['sha256']
mapped=subprocess.run(['python3',str(w/'tools/archmap.py')],cwd=str(w),check=True,capture_output=True)
(w/'ARCHITECTURE_MAP.md').write_bytes(mapped.stdout)
changed=git('diff','--name-only').splitlines()
expected={target,'packages/spine/tests/test_migrations.py','db/apply_harness.py'}
assert expected<=set(changed)<=expected|{'ARCHITECTURE_MAP.md'},changed
subprocess.run(['git','-C',str(w),'diff','--check'],check=True,capture_output=True)
subprocess.run(['git','-C',str(w),'add','--',*changed],check=True,capture_output=True)
num,short=git('diff','--cached','--numstat'),git('diff','--cached','--shortstat')
msg=s/'later-handoff-witnesses.commit'
msg.write_text('test: define governed handoff store transitions and entry fences\n\nAppend32 source-first methods while preserving the committed first slice. Define paired0127 predicate probes and exact PR83 instrument declarations without changing incumbent parsers or resource helpers. All new methods/probes remain unrun; corrected product and the later worker are not installed. Structural SQL fixtures do not prove external backend observations, client acknowledgments or callback behavior.\n\nWork manifest (Git numstat):\n'+num+'\n\nLanding-Basis: founder 2026-09-29 · PR89 local source-witness candidate, unrun\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg)],check=True,capture_output=True)
assert not git('status','--porcelain')
for name in ['packages/spine/worker.py','packages/spine/triage/release.py','packages/spine/paging.py','packages/spine/triage/handoff_fake.py','packages/spine/tests/test_governed_handoff_races.py']:
    assert (w/name).read_bytes()==subprocess.check_output(['git','-C',str(w),'show',base+':'+name])
result={'at':datetime.now(timezone.utc).isoformat(),'base':base,'head':git('rev-parse','HEAD'),'tree':git('rev-parse','HEAD^{tree}'),'numstat':num,'shortstat':short,'changed':changed,'candidate_sha256':digest(candidate),'methods_total':54,'methods_added':32,'runtime':False,'clean':True,'product_unchanged':True,'source_or_live_census':'unmeasured'}
out=s/'later-handoff-witnesses-result.json';out.write_text(json.dumps(result,indent=2)+'\n');copy(out)
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
    f.write('- '+result['at']+' — **Later source witnesses actually committed.** W2 '+result['head']+'/tree'+result['tree']+'; Git '+short+'. Exact bbca prefix retained;54 methods/32 later all unrun. Instrument candidate bytes match maker reconstruction; unchanged product/fake/races/worker/release/paging and clean checkout verified. No0127/producer or runtime integrated, no source/live census guessed, no formal instrument/admission/external act.\n')
print(json.dumps(result,indent=2))
