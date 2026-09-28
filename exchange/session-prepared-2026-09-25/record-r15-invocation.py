*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json,subprocess
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
r=json.loads((s/'reviewed-local-integration-r15-invocation.json').read_text());assert r['source']=='173274fc65f5319a55b01d853965445498bf4ca2'
assert 'all names absent/ports free; owned dependency link prepared.' in (s/'reviewed-local-integration-r15-oracle.log').read_text()
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
for f in (Path(__file__),s/'reviewed-local-integration-r15-invocation.json'):subprocess.run(['python3',str(s/'copy-report.py'),str(f),str(prefix/f.relative_to(s)),str(c)],check=True,capture_output=True)
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write(f'- ({t}) **R15 full oracle actually invoked**. Exact {r["source"]}, started {r["started"]}; controller confirmed exact names absent and ports free before preparing its owned dependency link. Root holds the sole oracle/database lease. Invocation is not a result; full log, observed-resource journal and later positive closure remain owed. The next capability investigation is source-only.\n')
print(json.dumps({'at':t,'source':r['source'],'started':r['started']}))
