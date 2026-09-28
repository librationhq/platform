*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,hashlib,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
prefix=Path('exchange/session-prepared-2026-09-25')
files=[*sorted((s/'audience-diagnostic-root-local-commit').iterdir()),s/'commit-audience-diagnostic-root.py',s/'makers/audience-diagnostic-root-MAKER.md',s/'briefs/audience-diagnostic-source-door-4645.md',Path(__file__)]
for p in files:
 subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],capture_output=True,check=True)
r=json.loads((s/'audience-diagnostic-root-local-commit/result.json').read_text())
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
d=c/'exchange/DOCKET-2026-09-26.md';label='PR64 separate root candidate committed locally with static checks'
assert label not in d.read_text()
with d.open('a') as f:
 f.write(f'- ({t}) **{label}**. Actual completion{r["completed"]}; sourcehead{r["head"]},tree{r["tree"]}; tests commit{r["commits"][0]["head"]} followed by evaluator/map commit. Both files were already authored before commit ordering, disclosed in both account and history; intermediate test-only commit not runnable/admissible. Actual git shortstat:{r["shortstat"]}; all{r["old_paths_unchanged_except_generated_map"]} prior paths except map identical,including{r["old_test_paths_unchanged"]} recursive tracked test paths and{r["migrations_unchanged"]} migrations. Unchanged map generator, all-five againstR10 and whitespace pass; clean. No E* or fulloracle at this head. Complete maker account and receipts copied; all prior holds persist.\n')
 f.write(f'- ({t}) **Independent PR64 ordinary code and witness review dispatched to reused4645**. Actual followup delivered; exact52e3 candidate frozen, root authored code/tests and checker did not. Spec plus diff before maker evidence; narrow scratch-only pure Python independent checks bounded60seconds per direct child, no DB/Docker/ports/network/E*/ref/source mutations. Request actual literal failure discrimination, closed contract, history/unknown consistency, arithmetic, immutability/confidentiality and conservative qualification. Whole account/manifest owed. This is a review release only, no current caller, source-hold override, integration or admission.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
 f.write(f'|root · PR64 local commits/static checks|{t}|GPT-6 Astra xhigh(requested)|unavailable|unavailable|Two additive local commits; map/all-five/whitespace pass; source frozen52e3|20 distinct children unchanged; no external action or admission|\n')
 f.write(f'|door4645 · PR64 ordinary source/witness review dispatch|{t}|GPT-6 Astra high(inherited)|unavailable|unavailable|Reused nonbuilder; spec+diff and bounded pure checks, whole evidence audit|20 distinct children total unchanged; root maker; no E* or resources beyond owned Python|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'recorded':t,'docket_lines':len(d.read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
