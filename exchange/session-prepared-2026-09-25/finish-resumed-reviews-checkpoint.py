*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,hashlib
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix='exchange/session-prepared-2026-09-25/'
def g(*a):return subprocess.check_output(['git','-C',str(c),*a],text=True).strip()
assert g('rev-parse','HEAD')=='3a84585ee2f66f9fd63b051ca472110a34748328'
p='exchange/session-prepared-2026-09-25/doors/deflection-channel-BYPASS-4651-artifacts/probe-c1-r2-proposed.diff'
r=subprocess.run(['git','-C',str(c),'diff','--cached','--check'],capture_output=True,text=True)
expected=''.join(f'{p}:{n}: trailing whitespace.\n+ \n' for n in [17,34,35]);assert r.returncode==2 and r.stdout==expected and not r.stderr
subprocess.run(['git','-C',str(c),'diff','--cached','--check','--','.',':(exclude)'+p],check=True,capture_output=True)
summary={'scope':'Exactly three saved raw unified-diff context-space diagnostics. Original bytes retained; every other staged path passes. No global waiver.','path':p,'sha256':hashlib.sha256((c/p).read_bytes()).hexdigest(),'lines':[17,34,35],'exit':r.returncode}
a=s/'resumed-reviews-whitespace-summary.json';a.write_text(json.dumps(summary,indent=2)+'\n')
for q in [a,Path(__file__)]:subprocess.run(['python3',str(s/'copy-report.py'),str(q),prefix+q.name,str(c)],check=True,capture_output=True)
subprocess.run(['git','-C',str(c),'add','--',prefix+a.name,prefix+Path(__file__).name],check=True,capture_output=True)
subprocess.run(['git','-C',str(c),'diff','--cached','--check','--','.',':(exclude)'+p],check=True,capture_output=True)
num=subprocess.check_output(['git','-C',str(c),'diff','--cached','--numstat'],text=True);short=g('diff','--cached','--shortstat');msg=s/'resumed-reviews-checkpoint.commit'
msg.write_text('records: preserve completed channel review and resumed integration\n\nPreserve the original incomplete review and its narrow successful correction, exact candidate verification and pending full oracle. Record the independent governed-handoff design conditions and source-only contract revision. Three context-space lines of the hash-bound raw review diff stay exact; every other path passes whitespace checking. No feature admission or external landing.\n\nWork manifest (Git numstat):\n'+num+'\nLanding-Basis: live founder continuation 2026-09-29; local evidence preservation, not formal admission or external landing\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(c),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg)],check=True,capture_output=True)
assert not g('status','--porcelain')
r={'head':g('rev-parse','HEAD'),'tree':g('rev-parse','HEAD^{tree}'),'shortstat':short,'at':datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST'),'clean':True,'oracle_state':'running at latest recorded observation, no result/closure claim','contract_state':'source-only revision in progress'};(s/'resumed-reviews-checkpoint-result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
