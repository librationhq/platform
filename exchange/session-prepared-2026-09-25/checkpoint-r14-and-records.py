*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,sys,os,hashlib,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix='exchange/session-prepared-2026-09-25/'
sys.dont_write_bytecode=True;sys.path.insert(0,str(c));from packages.spine import pii
def git(*args,check=True):return subprocess.run(['git','-C',str(c),*args],check=check,capture_output=True,text=True)
assert git('rev-parse','HEAD').stdout.strip()=='2958e3e0b24e9c2713d2ad4d4bf588153b8b1b2d' and not git('diff','--cached','--name-only').stdout
roll=Path('~/.codex/sessions/2026/09/28/rollout-2026-09-28T03-10-09-01a0e4cf-a8dd-7192-a269-3dc3f201f094.jsonl')
with roll.open('rb') as f:f.seek(max(0,roll.stat().st_size-12000000));lines=f.read().splitlines()
for line in reversed(lines):
 try:r=json.loads(line)
 except (ValueError,UnicodeDecodeError):continue
 p=r.get('payload',{})
 if p.get('type')=='token_count' and p.get('info',{}).get('total_token_usage'):
  usage={'timestamp':r['timestamp'],'usage':p['info']['total_token_usage'],'scope':'Cumulative root only; cached and reasoning figures are subsets. No child sum/dollars.'};break
else:raise AssertionError('usage unavailable')
up=s/'root-usage-r14-green.json';assert not up.exists();up.write_text(json.dumps(usage,indent=2)+'\n')
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');u=usage['usage']
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'| root · R14 green milestone usage | {t} | GPT-6 Astra xhigh | {u["input_tokens"]} cumulative input, including {u["cached_input_tokens"]} cached | {u["output_tokens"]} cumulative output | Event {usage["timestamp"]}; completed verification and read-only feasibility work | 20 distinct children unchanged; subset figures are not additive; combined child cost and dollars unavailable |\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
for src in (up,Path(__file__)):
 subprocess.run(['python3',str(s/'copy-report.py'),str(src),prefix+str(src.relative_to(s)),str(c)],check=True,capture_output=True)
modified=git('diff','--name-only').stdout.splitlines();new=git('ls-files','--others','--exclude-standard').stdout.splitlines()
assert set(modified)=={'exchange/DOCKET-2026-09-26.md',prefix+'scripts/cost-ledger-2026-09-26.md'}
for name in modified+new:
 assert name in modified or name.startswith(prefix),name
 text=(c/name).read_text()
 if name in modified:
  old=git('show','HEAD:'+name).stdout;assert text.startswith(old),name;text=text[len(old):]
 assert not pii.non_fictional_pii(text),name
 assert '/Users/'+os.environ['USER'] not in text and '-Users-'+os.environ['USER'] not in text,name
assert git('diff','--check',check=False).returncode==0
git('add','--',*modified,*new)
r=git('diff','--cached','--check',check=False)
(s/'checkpoint-r14-and-records-raw-whitespace.txt').write_text(r.stdout+r.stderr)
paths={line.split(':')[0] for line in r.stdout.splitlines() if line.startswith('exchange/')}
if r.returncode:
 exact=prefix+'doors/records-pr74-76-DOOR-4645-artifacts/immutable-diff-whitespace.txt'
 assert r.returncode==2 and paths=={exact},(r.returncode,paths)
 raw=s/'doors/records-pr74-76-DOOR-4645-artifacts/immutable-diff-whitespace.txt'
 assert hashlib.sha256(raw.read_bytes()).hexdigest()=='884cf0aecdcd38b6596d53c5ea9fc6df797a571cc7c6b301a03bbad931771af5'
numstat=git('diff','--cached','--numstat').stdout;shortstat=git('diff','--cached','--shortstat').stdout.strip()
msg=s/'checkpoint-r14-and-records.commit'
msg.write_text('records: preserve R14 green and independent checkpoint review\n\nExact reviewed fe19e2b5 fulloracle green: seven executed rows passed, two standing waivers unchanged, full log and finite resource closure preserved. Original failures remain. Whole independent records SAFE covers only the preceding 3a865a41..2958e3e0 checkpoint, not these appends. PR76 source approval is still pending; no retry or workaround. Separate existing as-recorded console feasibility is read-only and in progress. No acceptance, production, external act or completed-platform claim.\n\nWork manifest (git numstat):\n'+numstat+'\nLanding-Basis: unattended under the door, rulings89 99 100; local continuity checkpoint, formal records review and landing owed\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
git('-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg))
result={'head':git('rev-parse','HEAD').stdout.strip(),'shortstat':shortstat,'files':len(modified+new),'clean':not git('status','--porcelain').stdout,'at':datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST'),'preserved_raw_whitespace_paths':sorted(paths),'usage':usage}
(s/'checkpoint-r14-and-records-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
