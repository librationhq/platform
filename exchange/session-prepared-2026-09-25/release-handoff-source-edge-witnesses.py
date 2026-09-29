*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');prefix='exchange/session-prepared-2026-09-25/'
m=s/'doors/governed-cut-b-remaining-witness-PLAN-4651.manifest.json';v=json.loads(m.read_text())
items=[v['report'],*v['file_inputs'],*v['clarification']['preserved_originals']]
for x in items:
 p=Path(x['path']);b=p.read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'],str(p)
for x in v['git_inputs']:
 b=subprocess.check_output(['git','-C',x['repo'],'show',x['commit']+':'+x['path']]);assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
p=Path(v['report']['path']);b=p.read_bytes();n=v['clarification']['original_prefix']['bytes'];assert hashlib.sha256(b[:n]).hexdigest()==v['clarification']['original_prefix']['sha256'];assert hashlib.sha256(b[n:]).hexdigest()==v['clarification']['append']['sha256']
for p in [Path(v['report']['path']),m,*[Path(x['path']) for x in v['clarification']['preserved_originals']],Path(__file__)]:
 subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+str(p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/PRESUMED_RULINGS.md').open('a') as f:
 f.write('\n\n## PR-91 — '+t+' — preserve source truth on unsolicited proofs and recovery observations\n\n')
 f.write('- **Question:** Which concrete remaining B source witnesses should precede corrected schema integration after root finds draft paths that can invent or mislabel progress?\n')
 f.write('- **Assumed decision:** Append four focused source-only methods in test_governed_handoff.py, preserving the entire112307-byte d60 prefix and all54 existing methods. Cover unsolicited duplicate/wrong-card progress, absorbing conflict/revocation reason priority and repeated unavailable no-op, closed execution-uncertainty causes including NULL refusal, and NULL receipt provenance refusal paired with lawful structurally modeled known history. Use actual adopted SQL interfaces and real fixture/producers; no mocked database or new writable constructor. Other remaining-B packages stay explicit future work.\n')
 f.write('- **Reasoning and evidence:** T2 fictional proof-adjacent test work, no actual real-use cliff. Root whole-read corrected23222-byte plan a45538eb and verified report/6file inputs/3Git inputs/two preserved originals plus original21364-byte prefix and1858-byte correction. Statement-level immutable refusal is not isolated RLS proof; retain it. Current draft source checks identified absorbing-reason overwrite, unsolicited progress insertion and nullable cause/provenance paths; adopted transition union requires exact result_kind/cause values. These are source findings, not observed product RED.\n')
 f.write('- **Reversal cost:** One additive test-source path and mechanically regenerated map only if changed, inside PR83 ceiling. Earlier source/product/instrument bytes and all incumbent assertions remain exact. No runtime, SQL execution, guard disabling, relation/grant, new policy, provider or C performer. Wrong-card duplicate refusal is a combined binding/uniqueness observation, not an isolated kill of each guard.\n')
 f.write('- **Undo path:** Later reviewed additive revert only. New methods remain unrun until complete corrected product is independently reviewed and a finite owned runtime separately released. Do not credit missing setup/import/schema as RED. Preserve original source drafts/reports and both explicit limitations and holds; formal register/admission, original-verifier/PR63/PR76/token/sealed-vault/real-use/external lanes stay held.\n')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
 f.write('- '+t+' — **Remaining-B plan preserved with its statement-guard correction.** Whole23222-byte a45538eb plan read; original21364-byte21bc742b remains prefix. Root verified report/6file inputs/3Git inputs andtwo preserved originals. Six proposed coverage packages are preparation, not tests or implementation signature; current source release is four narrow PR91 methods only. Actual duplicate/wrong-card guard mechanisms remain independently reviewable.\n')
 f.write('- '+t+' — **Additional draft source findings sent; no runtime.** Root identified SQL NULL slipping raw NOT IN for uncertainty cause and receipt provenance, missing adopted result_kind for unknown backend evidence and incorrect finite cause spellings; requested exact adopted union and no-op semantics. Maker remains responsible for completed source. A guessed0126 filename and codec filename were absent during read-only inspection; actual paths were resolved with file search. Neither read miss is behavioral evidence.\n')
print('PR91 recorded before new witness edits; complete plan preserved. No runtime released.')
