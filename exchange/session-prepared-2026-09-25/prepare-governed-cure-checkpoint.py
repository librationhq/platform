*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,hashlib
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix='exchange/session-prepared-2026-09-25/'
p=s/'doors/governed-fake-BYPASS-CURE-4645.manifest.json';m=json.loads(p.read_text())
files=[p,Path(__file__),s/'governed-transaction-boundary-primary-docs.md']
for r in [m['report'],*m['artifacts']]:
 p=Path(r['path']);b=p.read_bytes();assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256'];files.append(p)
for name in ['GUARD-DESIGN.md','design-inputs.json','design-final-native-identity.json','design-native-source-receipt.json']:
 files.append(s/'makers/governed-handoff-cut-b-4650-r2'/name)
for p in files:
 subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+str(p.relative_to(s)),str(c)],check=True,capture_output=True)
roll=Path('~/.codex/sessions/2026/09/28/rollout-2026-09-28T03-10-09-01a0e4cf-a8dd-7192-a269-3dc3f201f094.jsonl')
with roll.open('rb') as f:f.seek(max(0,roll.stat().st_size-12000000));tail=f.read()
for line in reversed(tail.splitlines()):
 try:
  row=json.loads(line);info=row.get('payload',{}).get('info') or {}
  if info.get('total_token_usage'):usage={'timestamp':row.get('timestamp'),'total_token_usage':info['total_token_usage']};break
 except (ValueError,TypeError):pass
else:raise AssertionError('No usage measurement')
t=datetime.now(timezone.utc).isoformat()
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
 f.write('\n| root / 4645 / 4650 / 4651 · receipt cure and guard design | '+t+' | GPT-6 Astra requested | '+json.dumps(usage,separators=(',',':'))+' | child totals/dollars unavailable | Root witness11PASS and exact mutant two assertions; separate4645 independently closes BF-1;4650 blocked schema plus frozen28429-byte design;4651 reviewing deterministic recovery/proof mapping | 20 distinct children unchanged; original failures retained, no active runtime |\n')
subprocess.run(['python3',str(s/'copy-report.py'),str(s/'cost-ledger-2026-09-26.md'),prefix+'scripts/cost-ledger-2026-09-26.md',str(c)],check=True,capture_output=True)
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
 f.write('- '+t+' — **BF-1 independently closed at exact receipt witness.** Whole10,274-byte supplemental report401ade17 read and report plus20 companions verified. Original7acd test prefix11,191 bytes exact; actualde98 one-path31 insertions and unchanged product/map independently verified. New method alone1PASS0.032s; same private mutant2 assertion failures0.025s, no errors/skips; groups81921/81922 and exact fixture paths absent. Signature closes BF-1 only; original CONDITIONAL and all limits remain. Full28429-byte Cut-B guard design ae8a38bf is frozen with both earlier prefixes preserved, native xid8 and client-ack distinction. Root read all final bytes; review still owes deterministic uncertainty/proof mapping. No corrected executable or database runtime released.\n')
print(json.dumps({'copied':len(files)+1,'at':t,'usage':usage},indent=2))
