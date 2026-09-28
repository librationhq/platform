*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
r=json.loads((s/'checkpoint-pr74-76-finish-result.json').read_text());assert r['head']=='2958e3e0b24e9c2713d2ad4d4bf588153b8b1b2d' and r['clean']
assert subprocess.check_output(['git','-C',str(c),'rev-parse','HEAD'],text=True).strip()==r['head']
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
for f in (s/'checkpoint-pr74-76-finish-result.json',s/'briefs/records-pr74-76-DOOR-4645.md',Path(__file__)):
 subprocess.run(['python3',str(s/'copy-report.py'),str(f),str(prefix/f.relative_to(s)),str(c)],check=True,capture_output=True)
d=c/'exchange/DOCKET-2026-09-26.md'
with d.open('a') as f:
 f.write(f'- ({t}) **Candidate evidence and PR76 source hold checkpoint saved**. Actual{r["head"]};git-derived {r["shortstat"]};cleanat{r["at"]}. Initialcheckpoint attempt stopped on two unlisted rawchecker captures; hashes verified and only literalblankdiffcontext/numberedemptysource whitespace admitted, originalstreams retained. Whole blockedhandback andpendingapproval included. No R14GREEN/source/status/external claim.\n')
 f.write(f'- ({t}) **Bounded local records review actually dispatched to reused4645**. Exactimmutable3a865a41..2958e3e0 only;T0report-only,noDB/source/ref/index/externals. Review newrecordsprefixes, wholecopy/redactions, source/runtime claimbindings andqualifications including PR76hold/R14invocationonly. Notformaloriginrecordslanding or older/futureappends signature.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'|door4645/root · bounded local checkpoint review dispatched|{t}|GPT-6 Astra high/xhigh(requested/inherited)|unavailable|unavailable|Exact153-file10914-insertion continuitydelta; no repeated implementation/runtime review|20children unchanged; root owns R14, PR76sourceapprovalpending|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'at':t,'docket':len(d.read_text().splitlines()),'cost':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
