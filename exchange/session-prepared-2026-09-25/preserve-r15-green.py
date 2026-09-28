*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,hashlib,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');w=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform');prefix=Path('exchange/session-prepared-2026-09-25');head='173274fc65f5319a55b01d853965445498bf4ca2'
r=json.loads((s/'reviewed-local-integration-r15-invocation-result.json').read_text());a=json.loads((s/'reviewed-local-integration-r15-green-parent-closure-audit.json').read_text())
assert r['source']==a['source']==head and r['exit']==a['oracle_exit']==0
assert a['all_observed_absent'] and a['ports_free'] and a['source_clean'] and a['owned_dependency_link_removed_real_target_preserved']
def git(*args):return subprocess.check_output(['git','-C',str(w),*args],text=True).strip()
assert git('rev-parse','HEAD')==head and not git('status','--porcelain');tree=git('rev-parse','HEAD^{tree}')
log=(s/'reviewed-local-integration-r15-oracle.log').read_text();assert '== RESULT: GREEN' in log and log.count('  ✓ pass')==7 and log.count('⊘ WAIVED')==2
inv=json.loads((s/'local-integration-inventory-r15.json').read_text());counts={'units':len(inv['units']),'picks':len({p for u in inv['units'] for p in u['picks']}),'ancestors':int(git('rev-list','--count',inv['base']+'..'+head))}
files=[s/name for name in ('reviewed-local-integration-r15-invocation.json','reviewed-local-integration-r15-invocation-result.json','reviewed-local-integration-r15-oracle.log','reviewed-local-integration-r15-resources.jsonl','reviewed-local-integration-r15-closure.json','reviewed-local-integration-r15-green-parent-closure-audit.json','audit-r15-green-oracle-closure.py')]
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');report=s/'makers/reviewed-local-integration-r15-ROOT.md';assert not report.exists()
report.write_text(f'''# R15 exact reviewed Ledger integration — root evidence

Full oracle GREEN on exact {head}, tree {tree}. The bounded Ledger control has two independent implementation/copy SAFE accounts. This full-suite result adds fictional engineering integration evidence; it does not complete AC9, authenticate historical time, promote ledger/E* status, or authorize real use.

Actual invocation {r['started']} through {r['finished']}, exit {r['exit']}, {r['wall_seconds']} seconds. Root read the complete captured log. All seven executed rows passed: canon-pins, spine-statespec, db-apply, notice-invariants, action-plane-typed, policy-floors and pii-lint. Two standing judgment-invariants/exit-drill waivers remain printed and unchanged. The success formatter does not expose fresh per-shard/module/test counts or their full passing transcripts; none is borrowed from an older run.

W4 selected the exact independently reviewed descendant without a product merge, cherry-pick or conflict. Only three frontend paths differ from R14, with unchanged backend/instrument/sealed bytes. The controller derivation changed labels and exact source pin only. Inventory derives {counts['units']} units/{counts['picks']} source picks/{counts['ancestors']} ancestor commits over its recorded base. No origin fetch, external cut/push/PR/merge occurred. Original predecessor failures, first static refusal, independent checker-query error and report-count correction remain preserved alongside the later passing evidence.

The wrapper returned before cleanup was accepted. Its journal contains {a['observed_containers']} distinct observed container IDs and {a['unique_volumes']} unique volumes; all {a['absence_checks']} recorded absence checks succeed and there are zero observer errors. Root independently checked closure-set completeness, reserved ports5501–5507/12501 free, exact source clean, owned W4 dependency link removed and W1 real dependency directory retained. Root releases workers0/1–6/7000 and fixed scratch. These are350ms exact-name observations with finite normal-run checks, not a guarantee against missed short-lived resources, arbitrary descendants or host loss.

The prior frontend/browser evidence remains separately qualified: fictional canned fetch, no authentication/DB proof from the browser, incomplete axe checks not passes, immediate browser port-bind failure retained beside its later successful closure. The full oracle does not retrospectively rewrite those measurements or turn the old Ledger panel exemption into copy approval. D10 remains absent; exact copy was judged by two nonbuilders under ruling100.

PR76 source creation remains held after automatic approval review's delegated report-only interpretation; its pending answer is not supplied by this run. PR63, external sequencing, founder/sealed/vault, token/maintenance, admission and real-use holds remain. No completed-platform or examination-readiness claim. The separate next-capability investigation is not implementation authorization. This account records runtime; formal records review/external landing are separate.
''')
files.extend([report,Path(__file__)]);m=s/'reviewed-local-integration-r15-root.manifest.json';assert not m.exists();m.write_text(json.dumps({'source':head,'tree':tree,'artifacts':[{'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]},indent=2)+'\n');files.append(m)
for f in files:subprocess.run(['python3',str(s/'copy-report.py'),str(f),str(prefix/f.relative_to(s)),str(c)],check=True,capture_output=True)
d=c/'exchange/DOCKET-2026-09-26.md'
with d.open('a') as f:f.write(f'- ({t}) **R15 exact reviewed Ledger full oracle GREEN and positively closed**. Actual {head}/tree {tree}; {r["started"]} to {r["finished"]}, exit0, {r["wall_seconds"]}s. Seven executed rows passed; two standing waivers unchanged; no fresh shard counts inferred. {a["observed_containers"]} observed IDs, {a["unique_volumes"]} volumes, {a["absence_checks"]} positive absence checks, zero observer errors. Ports free, source clean, owned link removed, real dependency target retained. Whole log/account/manifest preserved; root releases all R15 leases. Finite observation limits and original failures remain. No admission, external act, full historical guarantee or real-use promotion.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'|root · R15 full oracle GREEN and closure|{t}|GPT-6 Astra xhigh|unavailable|unavailable|{r["wall_seconds"]}s; seven rows PASS, two standing waivers; {a["absence_checks"]} observed resource absence checks|20 distinct children unchanged; no repeated full suite or capability promotion|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'at':t,'report_bytes':report.stat().st_size,'report_sha256':hashlib.sha256(report.read_bytes()).hexdigest(),'docket_lines':len(d.read_text().splitlines()),'counts':counts}))
