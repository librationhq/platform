*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,shutil,json
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
for p in [Path(__file__),s/'record-r14-r15-records-review-dispatch.py',s/'briefs/records-r14-r15-review-4651.md']:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');d=c/'exchange/DOCKET-2026-09-26.md'
with d.open('a') as f:f.write(f'- ({t}) **Independent R14/R15 records fidelity review actually dispatched to reused4651**. Frozen2958e3e0..b2b4b162, three continuity commits, Git-derived337 files changed/68268 insertions. Judge root checkpoint transport, exact-prefix conservation, whole-copy/redaction provenance, original failures/count correction/raw artifacts and bounded oracle/closure claims. One transported Ledger account is authored by this reviewer; transport audit is not a second feature signature. No runtime/import/resource/source change or external records landing; later live appends outside cut. All holds remain. Original helper failed compilation on a quoted apostrophe before any record mutation; corrected suffixed helper preserves that original.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'|4651 · R14/R15 records fidelity review dispatch|{t}|GPT-6 Astra high|unavailable|unavailable|Frozen2958..b2b4,337files/68268insertions; transport audit, not repeat feature review|20 distinct children unchanged; no runtime|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md');print(json.dumps({'at':t,'docket_lines':len(d.read_text().splitlines())}))
