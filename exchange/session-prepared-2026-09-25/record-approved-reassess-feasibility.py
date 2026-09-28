*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
for p in [s/'briefs/approved-reassess-identity-feasibility-4651.md',Path(__file__)]:
 subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
d=c/'exchange/DOCKET-2026-09-26.md';label='Read-only existing approved-reassessment identity cure feasibility dispatched to reused4651'
assert label not in d.read_text()
with d.open('a') as f:
 f.write(f'- ({t}) **{label}**. Actual followup delivered. Root reread reassess.py count-based classification and test_reassess.py real-producer contract; equal-count identities can be labelled addition although contract requires any removal retouch. Narrow investigation only: public Q19 ruling, sealed identity bytes, exact baseline/current binding, legacy/unknown consistency, positive-witness compatibility and finite real-producer reds before code. No source/snippets/runtime/DB/resources/refs; separate from frozen PR64 review, full living-audience rollout and held token/PR63 paths. A precise no-go is acceptable; no new floor or authority inferred.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
 f.write(f'|door4651 · existing approved reassess identity feasibility|{t}|GPT-6 Astra high(inherited)|unavailable|unavailable|Reused focused public-source investigation; no implementation or runtime|20 distinct children unchanged; parallel with different-hand PR64 source review|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'recorded':t,'docket_lines':len(d.read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
