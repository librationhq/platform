*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import json,subprocess
s=Path(__file__).parent
c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
p=Path('~/.codex/sessions/2026/09/28/rollout-2026-09-28T03-10-09-01a0e4cf-a8dd-7192-a269-3dc3f201f094.jsonl')
with p.open('rb') as f:
    f.seek(max(0,p.stat().st_size-12000000));lines=f.read().splitlines()
for line in reversed(lines):
    try:r=json.loads(line)
    except (ValueError,UnicodeDecodeError):continue
    q=r.get('payload',{})
    if q.get('type')=='token_count' and q.get('info',{}):
        usage={'timestamp':r['timestamp'],'total_token_usage':q['info']['total_token_usage']};break
else:raise RuntimeError('no usage measurement in bounded tail')
t=datetime.now(timezone.utc).isoformat()
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
    f.write('\n| root / 4650 / 4651 · deterministic recovery design closure | '+t+' | GPT-6 Astra requested | '+json.dumps(usage,separators=(',',':'))+' | child totals/dollars unavailable | Root reviews whole reports, preserves receipt ordinary SAFE and exact correction prefixes; existing maker and reviewer resolve C1/C2/R1 source-only | 20 distinct children unchanged; no repeated runtime or new resources; cached/reasoning counts are subsets, not additions |\n')
for f,dest in [(s/'cost-ledger-2026-09-26.md','scripts/cost-ledger-2026-09-26.md'),(Path(__file__),Path(__file__).name)]:
    subprocess.run(['python3',str(s/'copy-report.py'),str(f),'exchange/session-prepared-2026-09-25/'+dest,str(c)],check=True,capture_output=True)
print(json.dumps({'at':t,'usage':usage}))
