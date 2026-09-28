*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,hashlib,shutil
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25');base='fe19e2b53ccbb58cced41d2210ed5adbc4c1ce56';rel='web/src/console/Ledger.test.tsx'
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True)
assert git('rev-parse','HEAD').strip()==base and not git('diff','--cached','--name-only')
assert git('diff','--name-only').splitlines()==[rel]
old=subprocess.check_output(['git','-C',str(w),'show',base+':'+rel]);assert (w/rel).read_bytes().startswith(old)
assert hashlib.sha256((w/rel).read_bytes()).hexdigest()=='a1c654ff3fbf63417be9504e0cb48dad7748bf5b9c671b4e3355d6bd2532385c'
numstat=git('diff','--numstat');msg=s/'ledger-cutoff-witnesses.commit'
msg.write_text('test: define bounded Ledger cutoff interaction before implementation\n\nAppend fictional mounted-component contracts for exact cutoff precision, server limits, empty/refusal distinctions, stale response and card/seat isolation, reset/export behavior and finite accessibility. Entire incumbent test file remains a byte prefix; product bytes and derived map are unchanged. Runtime is not yet performed and no missing-import RED is claimed.\n\nWork manifest (git numstat):\n'+numstat+'\nLanding-Basis: unattended under the door, ruling100, PR77; witness-first local source, nonbuilder implementation/copy review owed\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(w),'add','--',rel],check=True,capture_output=True)
subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg)],check=True,capture_output=True)
head=git('rev-parse','HEAD').strip();tree=git('rev-parse','HEAD^{tree}').strip();assert not git('status','--porcelain')
result={'head':head,'tree':tree,'base':base,'numstat':git('show','--format=','--numstat','HEAD'),'clean':True,'old_test_exact_prefix':True,'tests':'UNRUN','product_unchanged':True}
p=s/'ledger-cutoff-witness-commit.json';p.write_text(json.dumps(result,indent=2)+'\n')
for f in (s/'append-ledger-cutoff-witnesses.py',s/'ledger-cutoff-witness-source.json',p,Path(__file__)):
 subprocess.run(['python3',str(s/'copy-report.py'),str(f),str(prefix/f.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');d=c/'exchange/DOCKET-2026-09-26.md'
with d.open('a') as f:f.write(f'- ({t}) **PR77 Ledger witnesses committed before product**. Actual {head}, tree {tree}; Git numstat {result["numstat"].strip()!r}. All29,327 prior test bytes remain an exact prefix; product and map unchanged. Tests are UNRUN. Root now releases one finite selected frontend predecessor run using W1 existing dependencies through an owned W2 link, no installs/network/DB; exact source and link ownership must be checked and the child reaped/link removed after the run. PR76 hold remains untouched.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'| root · PR77 witness commit and finite frontend predecessor release | {t} | GPT-6 Astra xhigh | unavailable | unavailable | Existing test file gains250 lines, prior29,327 bytes exact; product unchanged | 20 distinct children unchanged; no DB or held-action retry |\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md');print(json.dumps(result))
