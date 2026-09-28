*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,hashlib,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25');r=json.loads((s/'local-integration-r11-diagnostic/result.json').read_text());cp=json.loads((s/'checkpoint-identity-candidate-result.json').read_text());t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
files=[s/'checkpoint-identity-candidate-result.json',s/'checkpoint-identity-candidate-raw-whitespace.txt',s/'integrate-audience-diagnostic-r11.py',Path(__file__),*sorted((s/'local-integration-r11-diagnostic').iterdir())]
for p in files:
 if p.exists():subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
d=c/'exchange/DOCKET-2026-09-26.md';label='Diagnostic cure and PR66 candidate evidence checkpoint preserved'
assert label not in d.read_text()
with d.open('a') as f:
 f.write(f'- ({t}) **{label}**. Actualcheckpoint{cp["head"]} completed{cp["completed"]};gitshortstat:{cp["shortstat"]};{cp["files"]}files,explicitCodexattribution,clean immediatelyafter. Append-prefix checks covered five modified evidence paths; complete original rawstderr/report whitespace preserved by named exceptions. Formalrecordsdoor/currentmaincut/landing stillowed; older evidencebranchVision drift remains named, never repaired through sealededit.\n')
 f.write(f'- ({t}) **Independent SAFE PR64/65 composed locally into R11**. Reused cleanW4 fromR10; four original source commits cherry-picked with -x, each resultingtree exactlyequal to its reviewed original. Final{r["head"]},tree{r["tree"]},clean at{r["completed"]}. Actualgitshortstat:{r["shortstat"]};map/allfive/diffPASS. PR66 remains isolated under4645review; no new fulloracle/E*/admission/caller or externalact. OriginalR10 branch and prior evidence retained.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'|root · checkpoint/R11|{t}|GPT-6 Astra xhigh(requested)|unavailable|unavailable|Local151-file evidence checkpoint and exact-tree4-pick diagnostic composition; no newruntime|20 distinct children unchanged; PR66 independentreview and nextread-onlyfeasibility in flight|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md');print(json.dumps({'at':t,'docket_lines':len(d.read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
