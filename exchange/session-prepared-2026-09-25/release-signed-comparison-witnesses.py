*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,hashlib,shutil
s=Path(__file__).parent
c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
w=Path('~/.codex/worktrees/records-part14/Libration AI Platform')
prefix=Path('exchange/session-prepared-2026-09-25')
base='fe19e2b53ccbb58cced41d2210ed5adbc4c1ce56'
def git(*args):return subprocess.check_output(['git','-C',str(w),*args],text=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert git('rev-parse','HEAD').strip()=='88f9603a54e100d2bef1a866c34fa8f033d4a50b' and not git('status','--porcelain')
assert sha(s/'doors/living-candidate-consistency-RECHECK-4651.md')=='e4c8afad0f263338d40a8c527e2d52aff0d550a05a7ce5150936487b21b38fdf'
assert sha(s/'doors/living-signed-comparison-DESIGN-REVIEW-4645.md')=='c1b7aa27ad2d98cac66fd8ad8c91583651fdf6c39fcc3ad4b1b0e9b850b4cfbc'
source=git('show',base+':packages/spine/notify/living_candidate.py')
for seam in ('_union_conserves(membership_audience, audience)','_dedupe_conserves(reason_audience, audience)','phase = "context"','context, signed = _context(cur, args)','candidate = _result(args, context, signed, expansion, audience)'):
    assert seam in source
invocation=json.loads((s/'reviewed-local-integration-r14-invocation.json').read_text());assert invocation['source']==base
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
p=c/'exchange/PRESUMED_RULINGS.md';assert '## PR-76 ' not in p.read_text()
with p.open('a') as f:f.write(f'''\n## PR-76 — {t} — bounded fictional stored-signed comparison, witnesses first\n\n- **Question:** How can fictional engineering observe the identities referenced by the stored current approval alongside the isolated partial candidate, without a policy decision or another sealed assessment?\n- **Assumed decision:** Adopt the independently SAFE design and literal closed contract. Reuse W3 on a fresh branch from exact independently SAFE fe19e2b5/tree3ba028e1. Overall source ceiling is packages/spine/notify/living_candidate.py, packages/spine/notify/reassess.py, new packages/spine/notify/approved_identity.py, new packages/spine/tests/test_living_signed_comparison.py and derived ARCHITECTURE_MAP.md. First release is new witnesses and derived map only, committed before any product edits. No DB while R14 owns the lease. Actual incumbent behavioral boundary evidence and positive closure must precede a later product release.\n- **Reasoning and evidence:** T2 fictional sensitive identity observation, no real-use cliff. Proposal19,003bytes/db897236 and designreview14,964bytes/c1b7aa27 read whole; acquisition prerequisite independently SAFE9,465bytes/e4c8afad. Root reconciled final fe19e2b5 runner and unchanged helper: preserve both stage-conservation checks, original23tests, candidate-only output and every existing lifecycle/error/cleanup behavior. New baseline queries follow context binding in the same owned RR/RO view; exact historical helper body/signature/refusal/predicates conserved under extraction. Actual query placement and two-connection C race, full partitions, fixed errors, no-write state and confidential surfaces are required. No missing-import red credit, no fake known-empty active notice, no repeated old sealer-collision claim.\n- **Reversal cost:** Additive local five-path engineering unit; no schema/data rollback, external caller, provider, event, approval mutation, history or policy choice. B is resolved stored references only; P/H unsupported, E/W unprovided, source/criteria/window/currentness unknown and production-purpose/audit unresolved. No acceptance/ledger/status/full-living-audience/B2/B5 promotion.\n- **Undo path:** Preserve original branches/witnesses/failures/reports. Revert by a later ordinary reviewed commit if needed; never reset/amend/rewrite. Root records each later runtime/product grant and an independent nonmaker signs exact implementation. All sealed/vault/founder/PR63/token/external/real-use holds remain.\n''')
subprocess.run(['git','-C',str(w),'switch','-c','codex/living-signed-comparison-4650',base],check=True,capture_output=True)
assert not git('status','--porcelain')
contract=s/'living-signed-comparison-contract.md';assert not contract.exists()
contract.write_text((s/'living-signed-comparison-contract-draft.md').read_text()+f'''\n## PR-76 final seam reconciliation — {t}\n\nThe preparatory status above is preserved as history. PR74 prerequisite is now independently SAFE on {base}, tree3ba028e1e47e7ee9a82049ae30d3f0d9cbe86cee. Root read the final runner and validators; both _union_conserves and _dedupe_conserves and all23 existing tests remain mandatory, unchanged in meaning. _approved_people remains the unchanged56-line historical resolver in reassess. The closed field/error contract above is adopted exactly. PR76 authorizes only the staged five-path unit and presently only witness source; runtime and product require later explicit release. R14 fulloracle has actually started and owns all DB resources.\n''')
for src in (contract,Path(__file__),s/'briefs/living-signed-comparison-WITNESSES-4650.md',s/'reviewed-local-integration-r14-invocation.json'):
    subprocess.run(['python3',str(s/'copy-report.py'),str(src),str(prefix/src.relative_to(s)),str(c)],check=True,capture_output=True)
d=c/'exchange/DOCKET-2026-09-26.md'
with d.open('a') as f:
    f.write(f'- ({t}) **R14 fulloracle actually invoked**. Exact{base}; invocationstarted{invocation["started"]}; wrapper and child in progress, no result inferred. Root alone owns workers0/1–6/7000/fixedscratch; no concurrentDB.\n')
    f.write(f'- ({t}) **PR76 signed-comparison witness source released**. W3newbranch exactfe19e2b5 after complete designSAFE and PR74SAFE; final stage-conservation/runner seam reconciled, literalclosedcontract preserved. Overall5paths, firstrelease newtest/map only, witnesses committed before product; no DB until later explicitlease. Candidate-only schema and23tests conserved, historicalresolver exactextraction later. Brief prepared for reusedmaker4650; dispatch notyetclaimed.\n')
print(json.dumps({'at':t,'head':git('rev-parse','HEAD').strip(),'docket':len(d.read_text().splitlines()),'presumed':len(p.read_text().splitlines())}))
