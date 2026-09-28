*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,sys,os,select,hashlib
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
sys.dont_write_bytecode=True;sys.path.insert(0,str(c));from packages.spine import pii
def git(*args,check=True):return subprocess.run(['git','-C',str(c),*args],capture_output=True,text=True,check=check)
assert git('rev-parse','HEAD').stdout.strip()=='12918bdf8d7e936a15ec15b3cbe6bbd7def9e08f'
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
 if pii.non_fictional_pii(text):
  assert name == 'exchange/session-prepared-2026-09-25/makers/stranger-stage2-backend-INVESTIGATE-4651-artifacts/facility-inventory.json',name
  assert hashlib.sha256((c/name).read_bytes()).hexdigest() == '8516bee6bce94b7d0a0f85b60431a8a4246b70adb18d9ca93e6004abdb7a9f9c'
  inventory=json.loads(text)
  assert inventory['select_symbols']=={key:getattr(select,key) for key in inventory['select_symbols']}
  assert pii.PHONE.findall(text.encode()) == [str(select.KQ_NOTE_EXIT).encode()]
  assert not pii.non_fictional_pii(text.replace(str(select.KQ_NOTE_EXIT),'KQ_NOTE_EXIT_CONSTANT'))

 assert '/Users/'+os.environ['USER'] not in text and '-Users-'+os.environ['USER'] not in text,name
# Preserve original whitespace only in reports and complete raw runtime streams.
r=git('diff','--check',check=False)
assert r.returncode==0,(r.stdout,r.stderr)
git('add','--',*modified,*new)
r=git('diff','--cached','--check',check=False)
if r.returncode:
 paths={line.split(':')[0] for line in r.stdout.splitlines() if line.startswith('exchange/')}
 prefixes=('exchange/session-prepared-2026-09-25/doors/','exchange/session-prepared-2026-09-25/makers/','exchange/session-prepared-2026-09-25/reviewed-r7-partition-diagnostic/','exchange/session-prepared-2026-09-25/reviewed-r8-stage1-replay/','exchange/session-prepared-2026-09-25/reviewed-r9-stage1-replay/','exchange/session-prepared-2026-09-25/reviewed-r10-stage1-replay/')
 exact={'exchange/session-prepared-2026-09-25/checkpoint-r9-reviewed-units-initial-whitespace.log','exchange/session-prepared-2026-09-25/reviewed-local-integration-r7-oracle.log','exchange/session-prepared-2026-09-25/reviewed-local-integration-r9-all-five.log'}
 # Exact preserved conflict/diff/static-output artifacts, never active source.
 exact.update({'exchange/session-prepared-2026-09-25/local-integration-r10-composition/24438a0fbbb0a73fbee6b84e607e085f858b1b65-map-conflict.txt', 'exchange/session-prepared-2026-09-25/local-integration-r10-composition/all-five.log', 'exchange/session-prepared-2026-09-25/local-integration-r10-composition/24438a0fbbb0a73fbee6b84e607e085f858b1b65-resolved-index.patch', 'exchange/session-prepared-2026-09-25/local-integration-r10-composition/91b29587481936fd17f5983b4c686d94d83c89c1-map-conflict.txt', 'exchange/session-prepared-2026-09-25/local-integration-r10-composition/91b29587481936fd17f5983b4c686d94d83c89c1-resolved-index.patch'})
 exact.add('exchange/session-prepared-2026-09-25/checkpoint-pr61-original-whitespace.txt')
 assert r.returncode==2 and paths and all(p in exact or p.startswith(prefixes) for p in paths),(r.returncode,paths)
 (s/'checkpoint-r10-reviewed-and-public-dependencies-raw-whitespace.txt').write_text(r.stdout+r.stderr)
manifest=git('diff','--cached','--numstat').stdout;summary=git('diff','--cached','--shortstat').stdout.strip()
msg=s/'checkpoint-r10-reviewed-and-public-dependencies.commit';msg.write_text('records: preserve independent R10 runtime verdict and public dependencies\n\nComplete independent R10 original-evidence review with 27 input receipts and original-versus-derivative comparisons. The seven passing oracle rows and two standing waivers, six-test replay, original capture/private archive consistency and historical observed-ID closure are bounded signatures only. One empty first-observed mount list and 350 ms sampling limits remain explicit; full ceremony and universal closure remain unestablished. Expanded 384-path admitted public-source search did not locate the exact mandated AC3 twelve; no held source opened and no list invented. Compact continuing-state snapshot preserves the pending two-file source override, all older holds, exact docket pointers and current separate SMS HELP source investigation. No source override, ledger/status/register admission, external action or claim of complete platform functionality. Formal records review and landing remain owed.\n\nWork manifest (git numstat):\n'+manifest+'\nLanding-Basis: unattended under the door, rulings89 99 100; local continuity checkpoint, formal records review and landing owed\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
git('-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg))
result={'head':git('rev-parse','HEAD').stdout.strip(),'shortstat':summary,'clean':not git('status','--porcelain').stdout,'completed':datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST'),'files':len(set(modified+new))}
(s/'checkpoint-r10-reviewed-and-public-dependencies-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
