*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
r=json.loads((s/'reviewed-local-integration-r11-invocation.json').read_text())
assert 'all names absent/ports free; owned dependency link prepared.' in (s/'reviewed-local-integration-r11-oracle.log').read_text()
for p in [s/'reviewed-local-integration-r11-invocation.json',Path(__file__)]:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');d=c/'exchange/DOCKET-2026-09-26.md';label='R11 full oracle actually invoked and in progress'
assert label not in d.read_text()
with d.open('a') as f:f.write(f'- ({t}) **{label}**. Exact source {r["source"]}; invocation started {r["started"]}. Wrapper confirmed reserved names absent/ports free and created only its owned dependency link before running the unchanged full oracle. Original complete log and owned-resource journal retained in scratch while live. No result or resource release claimed; separate candidate design review remains source-only.\n')
print(json.dumps({'at':t,'docket_lines':len(d.read_text().splitlines()),'started':r['started']}))
