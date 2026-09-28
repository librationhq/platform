*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,sys,os
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
sys.dont_write_bytecode=True;sys.path.insert(0,str(c));from packages.spine import pii
def git(*args,check=True):return subprocess.run(['git','-C',str(c),*args],capture_output=True,text=True,check=check)
assert git('rev-parse','HEAD').stdout.strip()=='33881abddb00192f9f529b55a55cd29ba12f97e2'
staged=git('diff','--cached','--name-only').stdout.splitlines()
for name in staged:
 assert subprocess.check_output(['git','-C',str(c),'show',':'+name])==(c/name).read_bytes(),name
changes=[line.split('\t',1) for line in git('diff','HEAD','--name-status').stdout.splitlines()]
assert all(kind in ('M','A') for kind,name in changes),changes
modified=[name for kind,name in changes if kind=='M'];new=[name for kind,name in changes if kind=='A']+git('ls-files','--others','--exclude-standard').stdout.splitlines()
allowed={'exchange/DOCKET-2026-09-26.md','exchange/PRESUMED_RULINGS.md','exchange/session-prepared-2026-09-25/scripts/cost-ledger-2026-09-26.md'}
assert set(modified)<=allowed,modified
for name in modified:
 assert (c/name).read_text().startswith(git('show','HEAD:'+name).stdout),name
for name in modified+new:
 assert name in allowed or name.startswith('exchange/session-prepared-2026-09-25/'),name
 text=(c/name).read_text()
 if name in modified:text=text[len(git('show','HEAD:'+name).stdout):]
 assert not pii.non_fictional_pii(text),name
 assert '/Users/'+os.environ['USER'] not in text and '-Users-'+os.environ['USER'] not in text,name
# Preserve original whitespace only in reports and complete raw runtime streams.
r=git('diff','--check',check=False)
assert r.returncode==0,(r.stdout,r.stderr)
git('add','--',*modified,*new)
r=git('diff','--cached','--check',check=False)
if r.returncode:
 paths={line.split(':')[0] for line in r.stdout.splitlines() if line.startswith('exchange/')}
 prefixes=('exchange/session-prepared-2026-09-25/doors/','exchange/session-prepared-2026-09-25/makers/','exchange/session-prepared-2026-09-25/reviewed-r7-partition-diagnostic/','exchange/session-prepared-2026-09-25/reviewed-r8-stage1-replay/')
 exact={'exchange/session-prepared-2026-09-25/reviewed-local-integration-r7-oracle.log','exchange/session-prepared-2026-09-25/reviewed-local-integration-r9-all-five.log'}
 assert r.returncode==2 and paths and all(p in exact or p.startswith(prefixes) for p in paths),(r.returncode,paths)
 (s/'checkpoint-r9-reviewed-units-raw-whitespace.txt').write_text(r.stdout+r.stderr)
manifest=git('diff','--cached','--numstat').stdout;summary=git('diff','--cached','--shortstat').stdout.strip()
msg=s/'checkpoint-r9-reviewed-units.commit';msg.write_text('records: preserve independent fixes and next local integration\n\nComplete PR51 maker/ordinary/root bypass and source conservation; complete PR52 maker/ordinary/root model bypass and observed resource closure. Preserved local R9 cut with exact reviewed source identity, composition review in flight, full oracle and fresh replay still owed. PR53 bounded synthetic groundwork and read-only backend investigation dispatched separately. Original failed replay unchanged; no completed ceremony, full AC9, capability admission, remote act or real-use authority. Formal records review and landing owed.\n\nWork manifest (git numstat):\n'+manifest+'\nLanding-Basis: unattended under the door, rulings89 99 100; local continuity checkpoint, formal records review and landing owed\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
git('-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg))
result={'head':git('rev-parse','HEAD').stdout.strip(),'shortstat':summary,'clean':not git('status','--porcelain').stdout,'completed':datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST'),'files':len(set(modified+new))}
(s/'checkpoint-r9-reviewed-units-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
