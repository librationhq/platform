*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/PRESUMED_RULINGS.md').open('a') as f:f.write('''\n\n## PR-97 — '''+t+''' — preserve the actual page clock within the sealed gate limit

- **Question:** How can the new genuine30-minute deadline witness execute without making the unchanged1800-second automatic oracle time out by construction?
- **Assumed decision:** Preserve original uncommitted draft, rename only its new long method with acceptance_ prefix, retain every assertion and real clock, and provide exact explicit unittest selector. Ordinary discovery includes the three new finite cases; a separately owned finite runtime must execute the long acceptance method. Its actual receipt remains mandatory and is never inferred from the automatic gate.
- **Reasoning and evidence:** T2 fictional proof-adjacent source scope, no real-use cliff. Root read sealed run_evals.py267 timeout1800, statespec_shards.py76–77 and ai-code-gates.yml22–23 recording cap increase refused. Setup plus1800s wait cannot fit. Own inert stdlib loader model loads one explicit non-test_ method and zero by default; method itself was not run. This verifies selection semantics only, not any product behavior.
- **Reversal cost:** One NEW uncommitted method name/selection classification only; all71 incumbent test ASTs, long assertions, deadlines, policy, product and sealed gate unchanged. No skip decorator/environment bypass, no clock simulation or substitute pass. Report74 automatic test methods plus one explicit long acceptance method after this append, not75 automatic tests.
- **Undo path:** Additive reviewed source amendment/revert; preserve the pre-correction draft and exact source conflict. A future product clock change requires rerunning its real acceptance. Full oracle passage explicitly excludes this separately executed long method; no full coverage/admission claim derives from absence. All prior holds survive.\n''')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write('- '+t+' — **Long-clock discovery conflict found before integration.** Root read actual sealed1800s timeout and refused cap increase. Maker/reviewer informed; prior draft preserved and stopped before correction. PR97 now records explicit long acceptance selection without altering clock, assertions, existing tests or gate. Inert stdlib selector check loaded1 explicit/0 default, no method execution. Product/runtime remain absent.\n')
subprocess.run(['python3',str(s/'copy-report.py'),str(Path(__file__)),'exchange/session-prepared-2026-09-25/'+Path(__file__).name,str(c)],check=True,capture_output=True)
print('PR97 recorded before new uncommitted long-method selection correction.')
