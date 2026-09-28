*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
p=s/'checkpoint-audience-root-candidate-r2-result.json';r=json.loads(p.read_text())
assert subprocess.check_output(['git','-C',str(c),'rev-parse','HEAD'],text=True).strip()==r['head']
for p in [p,Path(__file__)]:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],capture_output=True,check=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
d=c/'exchange/DOCKET-2026-09-26.md';label='Audience root candidate evidence checkpoint preserved locally'
assert label not in d.read_text()
with d.open('a') as f:
 f.write(f'- ({t}) **{label}**. Actual checkpoint{r["head"]} completed{r["completed"]}; git shortstat:{r["shortstat"]};{r["files"]}files, explicit Codex attribution, clean immediately afterward. First attempt stopped on original subtest stderr whitespace; r2 preserved these exact logs and patch artifacts, with failure capture retained. Independent source review reports partial-H completeness counterexamples and full account is pending; source52e3 remains frozen. Read-only narrower reassessment feasibility is in flight. No external sync, formal records admission, E* qualification or capability status change.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'|root · audience candidate evidence checkpoint|{t}|GPT-6 Astra xhigh(requested)|unavailable|unavailable|Local{r["head"][:12]};{r["files"]}files; exact original whitespace retained after first refusal|20 distinct children unchanged; source review and feasibility in flight|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'recorded':t,'docket_lines':len(d.read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
