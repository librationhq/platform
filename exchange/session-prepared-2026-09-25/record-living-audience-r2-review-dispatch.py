*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json,hashlib,subprocess,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=s/'doors/living-audience-DESIGN-R2-4651-artifacts/manifest.json';assert sha(m)=='c8f317bacfa17f32d5a8c39afdf228aabc6f83b643f9458807e88f250bdd7eed'
rows=json.loads(m.read_text());assert len(rows)==2;files=[m,Path(__file__),s/'briefs/living-audience-design-r2-review-4645.md']
for e in rows:
 p=Path(e['path']);assert p.is_relative_to(s) and p.stat().st_size==e['bytes'] and sha(p)==e['sha256'];files.append(p)
d=c/'exchange/DOCKET-2026-09-26.md';label='Whole A-only living-audience diagnostic r2 preserved';assert label not in d.read_text()
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
with d.open('a') as f:
 f.write(f'- ({t}) **{label}**.36123-byte whole specification2entries read/hash-verified/copied. Five-condition response, exact field/result tables and40fictional nonexecuted cases; B2 directional diagnostics separate from always-unevaluated operational policy, B5 cumulative H history separate from P obligations, exact rational comparisons and known/unknown results, input-view/quality/calendar bases, defensive independence and confidentiality. Root read final pre-freeze precision. Source-ready status still requires independent re-review; no current caller cure or source authorization. W2 unchanged clean and no resources.\n')
 f.write(f'- ({t}) **Independent A-only living-audience r2 re-review actually dispatched to reused4645**. Same nonbuilder checks five conditions plus table/case consistency and practical ordinary implementation, with original source receipts reused. No executable authorship/runtime, floor ruling, source permission, held capability workaround or admission. All previous holds remain.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
 f.write(f'|4651 · complete A-only living-audience design r2|{t}|GPT-6 Astra high(requested)|unavailable|unavailable|36123bytes2entries;40unexecuted contract cases; prior accounts untouched|20distinct children unchanged; no source/runtime|\n')
 f.write(f'|4645 · A-only living-audience r2 re-review dispatch|{t}|GPT-6 Astra high(requested)|unavailable|unavailable|Five conditions plus exact field/result/case consistency; bounded design only|20distinct children unchanged; no source grant|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'recorded':t,'copies':len(files),'docket_lines':len(d.read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
