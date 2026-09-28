*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,sys,os,hashlib,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix='exchange/session-prepared-2026-09-25/'
sys.dont_write_bytecode=True;sys.path.insert(0,str(c));from packages.spine import pii
def git(*a,check=True):return subprocess.run(['git','-C',str(c),*a],check=check,capture_output=True,text=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert git('rev-parse','HEAD').stdout.strip()=='1729efb08911c6c02a74775ae34a8731c00b5f4b' and not git('diff','--cached','--name-only').stdout
roll=Path('~/.codex/sessions/2026/09/28/rollout-2026-09-28T03-10-09-01a0e4cf-a8dd-7192-a269-3dc3f201f094.jsonl')
with roll.open('rb') as f:f.seek(max(0,roll.stat().st_size-12000000));lines=f.read().splitlines()
for line in reversed(lines):
 try:r=json.loads(line)
 except (ValueError,UnicodeDecodeError):continue
 p=r.get('payload',{})
 if p.get('type')=='token_count' and p.get('info',{}).get('total_token_usage'):
  usage={'timestamp':r['timestamp'],'usage':p['info']['total_token_usage'],'scope':'Cumulative root only; cached and reasoning are subsets. No child sum or dollars.'};break
else:raise AssertionError('usage unavailable')
up=s/'root-usage-r15-green-checkpoint.json';assert not up.exists();up.write_text(json.dumps(usage,indent=2)+'\n')
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');u=usage['usage']
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'| root · R15 green checkpoint usage | {t} | GPT-6 Astra xhigh | {u["input_tokens"]} cumulative input, including {u["cached_input_tokens"]} cached | {u["output_tokens"]} cumulative output | Event {usage["timestamp"]}; source, tests and fictional browser evidence preserved | 20 distinct children unchanged; two completed Ledger reviews; one source-only next-unit review active; child totals and dollars unavailable |\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
for src in (up,Path(__file__),s/'inspect-r15-processes.py',s/'r15-progress-process-read.json'):
 subprocess.run(['python3',str(s/'copy-report.py'),str(src),prefix+str(src.relative_to(s)),str(c)],check=True,capture_output=True)
modified=git('diff','--name-only').stdout.splitlines();new=git('ls-files','--others','--exclude-standard').stdout.splitlines()
assert set(modified)=={'exchange/DOCKET-2026-09-26.md','exchange/PRESUMED_RULINGS.md',prefix+'scripts/cost-ledger-2026-09-26.md'}
images={prefix+'ledger-cutoff-browser-r1/'+name for name in ['desktop-cutoff.png','narrow-cutoff-focus.png','narrow-cutoff-limits.png']}
for name in modified+new:
 assert name in modified or name.startswith(prefix),name
 if name in images:
  assert sha(c/name)==sha(s/Path(name).relative_to(prefix));continue
 text=(c/name).read_text()
 if name in modified:
  old=git('show','HEAD:'+name).stdout;assert text.startswith(old),name;text=text[len(old):]
 assert not pii.non_fictional_pii(text),name
 assert '/Users/'+os.environ['USER'] not in text and '-Users-'+os.environ['USER'] not in text,name
assert git('diff','--check',check=False).returncode==0
exact={'exchange/session-prepared-2026-09-25/doors/as-recorded-console-DOOR-4651-artifacts/final-ledger/stdout.txt': 'cc7f378d994fa0447ab25bf592e24b8d360a1528fd21927c664ffdc8bb0e7070', 'exchange/session-prepared-2026-09-25/doors/as-recorded-console-DOOR-4651-artifacts/frozen-commits.txt': '3dbeac553aaa83689eae0861d1a4fb942c68cc57a6e9a863bae491639da0553f', 'exchange/session-prepared-2026-09-25/doors/as-recorded-console-DOOR-4651-artifacts/frozen.diff': '1f81bd54cf3402e15c6084f4b0bcfec10d42a9fa5b8b339b2254c267800a8855', 'exchange/session-prepared-2026-09-25/doors/as-recorded-console-DOOR-4651-artifacts/independent-probes-r2/stdout.txt': 'f057ad8c7cf258faab52b3bdefe9b113bac212035049a37a957ee349166101b4', 'exchange/session-prepared-2026-09-25/doors/as-recorded-console-DOOR-4651-artifacts/independent-probes/stderr.txt': '93ed8eac2e0ce50555a59923a4c56360fca6cf49145d8c423cf5b61faf6927dd', 'exchange/session-prepared-2026-09-25/doors/as-recorded-console-DOOR-4651-artifacts/independent-probes/stdout.txt': 'f0d25bde9b4f9cf14b0f8de65a372ba15d187aeacc8f5ee0660cf0afcdef31c2', 'exchange/session-prepared-2026-09-25/doors/as-recorded-console-DOOR-4651-artifacts/predecessor-red/stderr.txt': '904cdcf2a9f3beb8fd3c7944adc80e7be330ad621a2ae94d93f0f86c913d9436', 'exchange/session-prepared-2026-09-25/doors/as-recorded-console-DOOR-4651-artifacts/predecessor-red/stdout.txt': '1fbfd6c08dadf9de1a298d375dd47eff1c59757819de0843565623eb8b449edf'}
for p,h in exact.items():assert sha(c/p)==h
git('add','--',*modified,*new)
r=git('diff','--cached','--check',check=False);(s/'checkpoint-r15-green-raw-whitespace.txt').write_text(r.stdout+r.stderr)
paths={line.split(':')[0] for line in r.stdout.splitlines() if line.startswith('exchange/')}
assert r.returncode==2 and paths==set(exact),(r.returncode,paths)
numstat=git('diff','--cached','--numstat').stdout;shortstat=git('diff','--cached','--shortstat').stdout.strip();msg=s/'checkpoint-r15-green-handoff.commit'
msg.write_text('records: preserve Ledger reviews and green R15 integration\n\nStore both complete independent Ledger implementation and copy reviews, the original checker-query failure and appended case-count correction, and the full R15 oracle and positively audited resource closure. Seven executed rows pass with two unchanged standing waivers; no capability, historical-proof or real-use promotion. Preserve the complete source-only next-frontier proposal and dispatch of its independent design review, which is not yet signed at this checkpoint. Eight exact raw transcript/diff artifacts retain their measured whitespace; no product-check waiver. PR76 and every external sequencing hold remain.\n\nWork manifest (git numstat):\n'+numstat+'\nLanding-Basis: unattended under the door, rulings89 99 100; local continuity checkpoint, independent records review and external landing owed\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
git('-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg))
result={'head':git('rev-parse','HEAD').stdout.strip(),'shortstat':shortstat,'files':len(modified+new),'clean':not git('status','--porcelain').stdout,'at':datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST'),'preserved_raw_whitespace_paths':sorted(paths),'usage':usage}
(s/'checkpoint-r15-green-handoff-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
