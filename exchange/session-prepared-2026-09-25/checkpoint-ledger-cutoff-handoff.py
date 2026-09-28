*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,sys,os,hashlib,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix='exchange/session-prepared-2026-09-25/'
sys.dont_write_bytecode=True;sys.path.insert(0,str(c));from packages.spine import pii
def git(*a,check=True):return subprocess.run(['git','-C',str(c),*a],check=check,capture_output=True,text=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert git('rev-parse','HEAD').stdout.strip()=='67449c558263b48b03d641f97832f55635f1bab0' and not git('diff','--cached','--name-only').stdout
roll=Path('~/.codex/sessions/2026/09/28/rollout-2026-09-28T03-10-09-01a0e4cf-a8dd-7192-a269-3dc3f201f094.jsonl')
with roll.open('rb') as f:f.seek(max(0,roll.stat().st_size-12000000));lines=f.read().splitlines()
for line in reversed(lines):
 try:r=json.loads(line)
 except (ValueError,UnicodeDecodeError):continue
 p=r.get('payload',{})
 if p.get('type')=='token_count' and p.get('info',{}).get('total_token_usage'):
  usage={'timestamp':r['timestamp'],'usage':p['info']['total_token_usage'],'scope':'Cumulative root only; cached and reasoning are subsets. No child sum or dollars.'};break
else:raise AssertionError('usage unavailable')
up=s/'root-usage-ledger-cutoff-handoff.json';assert not up.exists();up.write_text(json.dumps(usage,indent=2)+'\n')
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');u=usage['usage']
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'| root · PR77 review handoff usage | {t} | GPT-6 Astra xhigh | {u["input_tokens"]} cumulative input, including {u["cached_input_tokens"]} cached | {u["output_tokens"]} cumulative output | Event {usage["timestamp"]}; source, tests and fictional browser evidence preserved | 20 distinct children unchanged; two reused independent reviewers active; child totals and dollars unavailable |\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
for src in (up,Path(__file__),s/'record-ledger-doors.py'):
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
exact={
 prefix+'ledger-cutoff-first-product.diff':'a33f29e962fa70ed7c172af4a1e7cdab8605ea052f1c40b6c915ca2f10e64c67',
 prefix+'ledger-cutoff-predecessor-red-r1/stderr.txt':'70fcee50862f211407047799bf4030353f5f98639d884ccd9cde7a5bbaa1af8a',
 prefix+'ledger-cutoff-predecessor-red-r1/stdout.txt':'083d715c89df6c6ba906470d4bcbd1f343b00490fd07db8ed674b4c573262fb8',
 prefix+'ledger-cutoff-verification-r1/vitest/stdout.txt':'8da09cdb1966376ea5b1a51087121666c4b207293d648a478686d9f1a54b2b31',
 prefix+'ledger-cutoff-verification-r2/vitest/stdout.txt':'bccf9eadae6d615d7d964602cc82d7bc881c6503fbfd153337f0d6c1372a0874',
}
for p,h in exact.items():assert sha(c/p)==h
git('add','--',*modified,*new)
r=git('diff','--cached','--check',check=False);(s/'checkpoint-ledger-cutoff-raw-whitespace.txt').write_text(r.stdout+r.stderr)
paths={line.split(':')[0] for line in r.stdout.splitlines() if line.startswith('exchange/')}
assert r.returncode==2 and paths==set(exact),(r.returncode,paths)
numstat=git('diff','--cached','--numstat').stdout;shortstat=git('diff','--cached','--shortstat').stdout.strip();msg=s/'checkpoint-ledger-cutoff-handoff.commit'
msg.write_text('records: preserve bounded Ledger UI and review handoff\n\nStore the whole feasibility and maker accounts, witness-first RED, original static failure, equivalent identity correction, final frontend/static/build results and fictional browser evidence. Preserve immediate port-bind failure and later positive closure separately. Two independent feature/copy truth reviews are now active, not presumed passed; Ledger exemption supplies no copy approval. Five exact raw transcripts/diff retain their measured whitespace; no source-check exception. Three fictional screenshots are byte-preserved. PR76 and external sequencing holds remain.\n\nWork manifest (git numstat):\n'+numstat+'\nLanding-Basis: unattended under the door, rulings89 99 100; local continuity checkpoint, independent records review and external landing owed\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
git('-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg))
result={'head':git('rev-parse','HEAD').stdout.strip(),'shortstat':shortstat,'files':len(modified+new),'clean':not git('status','--porcelain').stdout,'at':datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST'),'preserved_raw_whitespace_paths':sorted(paths),'usage':usage}
(s/'checkpoint-ledger-cutoff-handoff-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
