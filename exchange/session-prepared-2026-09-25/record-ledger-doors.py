*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
for n in (4651,4645):
 p=s/f'briefs/as-recorded-console-DOOR-{n}.md';subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write(f'- ({t}) **Two PR77 independent feature/copy truth reviews actually dispatched**. Reused4651 primary (sole finite frontend runtime, noDB) and4645 second(source/evidence-only,no runtime); exact173274fc/treecb007564 frozen. Full6,228-byte maker account17f51db0 and93-entrymanifestf69f96f2 supplied, originalRED/staticFAIL/portprobe retained. Each must independently judge final copy against backend truth and ruling100; oldLedgerguard exemption is not approval. No newchildren, no shared sourcewriter, no review outcome inferred. PR76 approvalhold untouched.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'|4651 +4645 · PR77 two independent truth doors|{t}|GPT-6 Astra high(requested)|unavailable|unavailable|Different reviewers; primary owns finite frontend lease, second source/evidence only|20distinctchildren unchanged; root retains records and next-frontier sequencing|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'at':t,'docket_lines':len((c/'exchange/DOCKET-2026-09-26.md').read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
