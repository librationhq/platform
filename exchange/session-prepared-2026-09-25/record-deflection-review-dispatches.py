*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json,subprocess,hashlib,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25');m=s/'deflection-channel-root-initial.manifest.json';files=[m,Path(__file__),s/'briefs/deflection-channel-ordinary-review-4645.md',s/'briefs/deflection-channel-bypass-review-4651.md']
for e in json.loads(m.read_text())['artifacts']:
 p=Path(e['path']);assert p.stat().st_size==e['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==e['sha256'];files.append(p)
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');d=c/'exchange/DOCKET-2026-09-26.md'
with d.open('a') as f:f.write(f'- ({t}) **PR79 ordinary and distinct bypass source reviews actually dispatched**. Reused4645 ordinary feature/copy/adequacy and4651 independent instrument/product bypass. Whole6125-byte root account8b13e317 and21-artifact manifestf240b424 supplied. ExactW2 product76ba356a frozen; root selected clean freeW4 witness4523d409 on newcodex/deflection-channel-predecessor-door, preserving R15 ref. Source/evidence only until explicit runtime lease; root still owns worker82 regressions. No new agent, delegated checkout/source/ref edit or signature inferred. All holds survive.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
 f.write(f'|4645 · PR79 ordinary source-review dispatch|{t}|GPT-6 Astra high|unavailable|unavailable|Exact76ba356a feature/copy/adequacy, root runtime pending; witness4523 prepared|20 distinct children unchanged; no runtime yet|\n')
 f.write(f'|4651 · PR79 bypass source-review dispatch|{t}|GPT-6 Astra high|unavailable|unavailable|Independent targeted instrument bypass and limits; no executable probes yet|20 distinct children unchanged; no runtime yet|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md');print(json.dumps({'at':t,'copies':len(files),'docket_lines':len(d.read_text().splitlines())}))
