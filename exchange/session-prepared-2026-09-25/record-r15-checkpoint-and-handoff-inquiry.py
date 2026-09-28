*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json,subprocess,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
x=json.loads((s/'checkpoint-r15-green-handoff-result.json').read_text());assert x['clean'] and x['head']=='b2b4b162223345bd0676a5ea6bb5ec2c0860dff9';assert subprocess.check_output(['git','-C',str(c),'rev-parse','HEAD'],text=True).strip()==x['head']
for p in [Path(__file__),s/'checkpoint-r15-green-handoff-result.json',s/'briefs/governed-handoff-frontier-4650.md']:
 subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');d=c/'exchange/DOCKET-2026-09-26.md'
with d.open('a') as f:
 f.write(f'- ({t}) **R15 reviews and full GREEN evidence checkpoint saved**. Actual{x["head"]}; Git-derived {x["shortstat"]}; clean at{x["at"]}. Whole two Ledger reviews, original matcher error/count correction, seven-pass/two-waiver oracle and positively closed resource journal retained. Eight exact raw transcript/diff artifacts preserve measured whitespace. Next-frontier proposal and pending source-only design review recorded; no source/status/external release from checkpoint.\n')
 f.write(f'- ({t}) **Next positive governed-handoff inquiry actually dispatched to reused4650**. Source-only on173274fc and recordsb2b4b16; exactly one G-A4-b useful fictional performer supported by existing standing-artifact/governance/dispatch contract, or precise consequential fork. Ruling72 permits provisional engineering cadence/limits; no governance or receipt fabrication. No code draft/runtime/resource acquisition, duplicate deflection implementation, PR76 retry or new agent. Root preserves every hold.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'|4650 · governed-handoff source inquiry dispatch|{t}|GPT-6 Astra high|unavailable|unavailable|One positive G-A4-b performer or precise source-bound fork; no code/runtime|20 distinct children unchanged; root owns current implementation decisions|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md');print(json.dumps({'at':t,'docket_lines':len(d.read_text().splitlines())}))
