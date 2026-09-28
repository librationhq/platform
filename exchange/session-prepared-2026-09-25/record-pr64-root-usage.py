*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json,subprocess,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
p=s/'root-usage-20260928-134405.json';r=json.loads(p.read_text());u=r['info']['total_token_usage']
for p in [p,s/'checkpoint-audience-root-candidate.py',Path(__file__)]:
 subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
d=c/'exchange/DOCKET-2026-09-26.md';label='Root cost measured after PR64 source review release'
assert label not in d.read_text()
with d.open('a') as f:
 f.write(f'- ({t}) **{label}**. Actual root token_count event{r["event_time"]}: input{u["input_tokens"]},cached subset{u["cached_input_tokens"]},output{u["output_tokens"]},reasoning subset{u["reasoning_output_tokens"]},total{u["total_tokens"]}; no subset double-count.20 distinct children retained/reused; combined child totals and dollar cost unavailable. Source code authored by root; independent review and next feasibility delegated separately, no duplicate runtime or additional agents.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
 f.write(f'|root · measured PR64 review-release usage|{t}|GPT-6 Astra xhigh(requested)|input{u["input_tokens"]},cached-subset{u["cached_input_tokens"]}|output{u["output_tokens"]},reasoning-subset{u["reasoning_output_tokens"]}|actual event{r["event_time"]};total{u["total_tokens"]}; cumulative root only|20 distinct children; child aggregate/dollars unavailable; no subset double-count|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'recorded':t,'docket_lines':len(d.read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
