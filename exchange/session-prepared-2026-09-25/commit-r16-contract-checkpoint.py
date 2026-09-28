*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,hashlib
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix='exchange/session-prepared-2026-09-25/'
def g(*a):return subprocess.check_output(['git','-C',str(c),*a],text=True).strip()
assert g('rev-parse','HEAD')=='7f2fb42959f71b805ba5778e003b1b386616bc89'
m=json.loads((s/'r16-contract-whitespace-summary.json').read_text());assert m['diagnostics']==1870 and len(m['paths'])==2
for r in m['paths']:assert hashlib.sha256((c/r['path']).read_bytes()).hexdigest()==r['sha256']
r=subprocess.run(['git','-C',str(c),'diff','--cached','--check'],capture_output=True,text=True);assert hashlib.sha256((r.stdout+r.stderr).encode()).hexdigest()==m['output_sha256']
ex=[':(exclude)'+r['path'] for r in m['paths']];subprocess.run(['git','-C',str(c),'diff','--cached','--check','--','.',*ex],check=True,capture_output=True)
for p in [Path(__file__),s/'r16-contract-whitespace-summary.json']:
 subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+p.name,str(c)],check=True,capture_output=True)
 subprocess.run(['git','-C',str(c),'add','--',prefix+p.name],check=True,capture_output=True)
subprocess.run(['git','-C',str(c),'diff','--cached','--check','--','.',*ex],check=True,capture_output=True)
num=g('diff','--cached','--numstat');short=g('diff','--cached','--shortstat');msg=s/'r16-contract-checkpoint.commit'
msg.write_text('records: preserve R16 green baseline and governed handoff contract\n\nRecord seven passing executed gates and positive observed-resource closure. Preserve the independent records audit and whole corrected handoff contract with independent bounded design SAFE. Record PR81 representation and witness-first scope; product and runtime remain separate releases. Two hash-bound historical whitespace transcripts retain exact bytes (1870 nested diagnostics); every other staged path passes. All specific holds remain.\n\nWork manifest (Git numstat):\n'+num+'\n\nLanding-Basis: live founder continuation 2026-09-29; local evidence preservation, no external or formal capability admission\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(c),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg)],check=True,capture_output=True)
assert not g('status','--porcelain');result={'head':g('rev-parse','HEAD'),'tree':g('rev-parse','HEAD^{tree}'),'shortstat':short,'clean':True,'at':datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST'),'next':'PR81 Cut-A root witness source only, runtime/producer separately released'}
(s/'r16-contract-checkpoint-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
