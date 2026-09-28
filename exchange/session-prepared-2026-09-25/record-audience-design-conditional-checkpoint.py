*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
r=json.loads((s/'checkpoint-audience-design-conditional-result.json').read_text());assert r['clean']
assert subprocess.check_output(['git','-C',str(c),'rev-parse','HEAD'],text=True).strip()==r['head']
d=c/'exchange/DOCKET-2026-09-26.md';label='Living-audience conditional-design checkpoint completed';assert label not in d.read_text()
for p in [s/'checkpoint-audience-design-conditional-result.json',Path(__file__)]:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],capture_output=True,check=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
with d.open('a') as f:f.write(f"- ({t}) **{label}**. Exact{r['head']}; Git shortstat {r['shortstat']}; clean at{r['completed']}, explicitCodex identity. Append/privacy/scope guards retained without a new exception. Complete original design, independent conditions and actual design-r2 dispatch preserved; clarification remains in progress. No source, runtime, admission or external act.\n")
print(json.dumps({'recorded':t,'docket_lines':len(d.read_text().splitlines())}))
