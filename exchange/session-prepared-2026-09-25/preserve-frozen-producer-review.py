*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix='exchange/session-prepared-2026-09-25/'
m=s/'doors/governed-cut-b-frozen-producer-ORDINARY-4651.manifest.json';v=json.loads(m.read_text())
for x in [v['output'],*v['inputs'],*v['package_identity_receipts']]:
 b=Path(x['path']).read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
for x in v['git_inputs']:
 b=subprocess.check_output(['git','-C',x['repository'],'show',x['object']]);assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
for p in [m,Path(v['output']['path']),s/'frozen-cut-b-checkpoint-result.json',Path(__file__)]:subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+str(p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write('- '+t+' — **Whole frozen producer review received: CONDITIONAL FP-1.** Root read complete14164-byte5b007fe1 account and bound manifest; report/13inputs/39package receipts/2Git blobs verified. FP-1 is P2 later-distinct occurrence misclassified ambiguous, both refusing dispatch; root independently checked contract39/41 and actual Python/SQL early counts. Witness maker notified; no product cure/integration yet. Two committed PR92 witnesses are bounded source SAFE only. Acquisition/body/session/read/approval/export hedges and reviewer preparation error retained whole; no fullSQL/runtime/bypass/admission claim.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write('\n| root /4651 · frozen producer conditional review read | '+t+' | GPT-6 Astra inherited | unavailable | child totals/dollars unavailable | Whole14164-byte report plus identities verified; FP-1 accepted for same-contract cure; proposed2 witnesses source-safe, full B unrun |20 distinct children unchanged; no runtime resources |\n')
subprocess.run(['python3',str(s/'copy-report.py'),str(s/'cost-ledger-2026-09-26.md'),prefix+'scripts/cost-ledger-2026-09-26.md',str(c)],check=True,capture_output=True)
print('Whole conditional review and exact identity verification preserved; runtime remains unreleased.')
