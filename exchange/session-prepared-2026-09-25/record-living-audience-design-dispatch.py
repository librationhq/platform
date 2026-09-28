*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json,subprocess,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
d=c/'exchange/DOCKET-2026-09-26.md';label='Living-audience admitted-contract design actually dispatched to reused4651';assert label not in d.read_text()
for p in [s/'briefs/living-audience-design-4651.md',Path(__file__)]:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
with d.open('a') as f:f.write(f'- ({t}) **{label}**. Separate T0 source/report-only design from exactR10 for the demonstrated G-A14-a active-notice refusal and count-versus-set gap. Bound revisions, identity deltas, ratification and immutable evidence from public law; identify any genuinely separable computation/evidence portion without bypassing held send authority. No executable snippets, source mutation, runtime, status proposal or new policy. PR63 two-file authorization and all older holds unchanged.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'|4651 · living-audience bounded design dispatch|{t}|GPT-6 Astra high(requested)|unavailable|unavailable|One admitted-contract design for actual G-A14-a gap; no code or runtime|20distinct children unchanged; no held token workaround|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'recorded':t,'docket_lines':len(d.read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
