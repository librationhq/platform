*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import json,subprocess
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');w='~/.codex/worktrees/platform-landing/Libration AI Platform';prefix='exchange/session-prepared-2026-09-25/'
def cp(p):subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+str(p.relative_to(s)),str(c)],check=True,capture_output=True)
run=s/'cut-b-second-case-runtime-20260929';r=json.loads((run/'result.json').read_text())
assert r['child_returncode']==0 and not r['timeout'] and not r['observer_errors'] and r['group_gone'] and r['source_unchanged'] and all(x['absent'] for x in r['cleanup'])
head=subprocess.check_output(['git','-C',w,'rev-parse','HEAD'],text=True).strip();assert head==r['head'] and not subprocess.check_output(['git','-C',w,'status','--porcelain']).strip()
for p in run.iterdir():assert p.is_file();cp(p)
selectors=['packages.spine.tests.test_governed_handoff.GovernedHandoffCutBProducer.test_z_saved_artifact_waits_for_actual_fold_and_independent_chain_binding',
'packages.spine.tests.test_governed_handoff.GovernedHandoffCutBFinalCases.test_exact_retained_predecessor_quarantine_marker_refuses_without_rewriting_source',
'packages.spine.tests.test_governed_handoff.GovernedHandoffCutBFinalCases.test_initial_discovery_retains_active_owner_when_only_ratifier_is_disabled',
'packages.spine.tests.test_governed_handoff.GovernedHandoffCutBFinalCases.test_claimed_task_owner_does_not_restore_artifact_authority_or_erase_known_history']
release={'source':head,'worker':85,'r16_lease_closed':True,'selectors':selectors,'timeout_seconds':600,'scope':'PR102 four core source/actor/proof cases and measured catalogue; explicit longclock/TSA/fake/performance excluded.'}
p=s/'cut-b-core-runtime-release.json';assert not p.exists();p.write_text(json.dumps(release,indent=2)+'\n');cp(p);cp(Path(__file__))
t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/PRESUMED_RULINGS.md').open('a') as f:f.write('''\n\n## PR-102 — '''+t+''' — four core Cut-B behavior and catalogue cases

- **Question:** Which next finite execution establishes useful behavior after actual migration and restricted-role approval now pass?
- **Assumed decision:** Run exactly four selectors saved in cut-b-core-runtime-release.json on clean838586: artifact fold/load proof; real retained-source quarantine classification; disabled-ratifier typed discovery; legitimately claimed owner with historical known-result recovery. Same worker85/port5586 wrapper and identity cleanup,600-second bound. No longclock, local TSA or concrete fake resources.
- **Reasoning and evidence:** T2 fictional isolated authority/proof testing; no real-use cliff. Actual previous1test passed in15.599s, wrapper16.146073s,127 migrations applied. Whole streams/result preserved. Four source cases independently reviewed before execution; catalogue prints measured engine/ALWAYS/RLS under exact query definitions rather than inferred counts. Independent second syntax source review continues; no landing or full verdict depends on it yet.
- **Reversal cost:** Only disposable owned fixture and evidence; two class fixture lifecycles may create sequential containers/volumes under one owned process. Require every observed identity closed. Source remains unchanged for the lease. No scopes/guards/assertions or permissions are relaxed on failure.
- **Undo path:** Preserve exact outputs and cleanup before additive source cure. Failures at an earlier prerequisite are not intended negative-case credit. Existing full B/C, longclock, oracle/admission/real-use and all specific holds remain.\n''')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write('- '+t+' — **Actual restricted-role prerequisite passed; four core cases released.**838586 run02:20:31.584982Z to02:20:47.862392Z, exit0/16.146073125011753s; unittest1PASS/15.599s. One observed container/volume positive absences, group/port/source clean. PR102 exact four selectors/600s worker85; no broad B verdict.\n')
print(json.dumps(release,indent=2))
