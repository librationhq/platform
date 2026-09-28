*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,hashlib,shutil
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25');head='f50ff788f53d5e7f6a6b4d3822edc3cf342ac4f1'
result=json.loads((s/'ledger-cutoff-predecessor-red-r1/result.json').read_text())
assert result['source']==head and result['child_returncode']==1 and not result['timed_out'] and all(result[k] for k in ('reaped','owned_process_group_gone','owned_link_removed','real_dependency_target_retained','source_clean'))
stdout=(s/'ledger-cutoff-predecessor-red-r1/stdout.txt').read_text();stderr=(s/'ledger-cutoff-predecessor-red-r1/stderr.txt').read_text()
assert '3 failed | 39 skipped (42)' in stdout and 'Duration  4.23s' in stdout and stderr.count('TestingLibraryElementError: Unable to find a label with the text of: Recorded on or before')==3
assert subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip()==head and not subprocess.check_output(['git','-C',str(w),'status','--porcelain']).strip()
files=list((s/'ledger-cutoff-predecessor-red-r1').iterdir())+[s/'run-ledger-cutoff-red.py',Path(__file__)]
for f in files:subprocess.run(['python3',str(s/'copy-report.py'),str(f),str(prefix/f.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');d=c/'exchange/DOCKET-2026-09-26.md'
with d.open('a') as f:f.write(f'- ({t}) **PR77 actual predecessor UI RED preserved; bounded product released**. Exact {head}; three selected witnesses failed after successful current-component rendering because the labelled cutoff control is absent. Actual 3 failed,39 skipped,42 collected; Vitest4.23s, wrapper{result["wall_seconds"]}s. Downstream assertions were not reached and are not claimed RED. Child1 reaped, owned process group gone, temporary link removed, real target retained, source clean; no DB. Root may now implement only Ledger.tsx/conditional token CSS/derived map under recorded PR77, keeping all old/new witnesses unchanged. Final two independent source/copy truth reviews and finite UI verification remain owed. PR76 remains held.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'| root · PR77 predecessor RED and product release | {t} | GPT-6 Astra xhigh | unavailable | unavailable | Three selected failures,39 skipped;4.23s test duration,{result["wall_seconds"]}s wrapper; original streams preserved | 20 children unchanged; no repeated DB/oracle or held action |\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'at':t,'docket':len(d.read_text().splitlines()),'cost':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
