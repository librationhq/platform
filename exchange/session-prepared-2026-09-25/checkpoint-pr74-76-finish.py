*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,sys,os,hashlib
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix='exchange/session-prepared-2026-09-25/'
sys.dont_write_bytecode=True;sys.path.insert(0,str(c));from packages.spine import pii
def git(*args,check=True):return subprocess.run(['git','-C',str(c),*args],check=check,capture_output=True,text=True)
assert git('rev-parse','HEAD').stdout.strip()=='3a865a41d35865bb27baa6e055c393d6d4aa3e5c'
assert git('diff','--cached','--name-only').stdout  # previous raw-evidence whitespace refusal left this owned index staged
for src in (s/'checkpoint-pr74-76-preflight.json',Path(__file__)):
    subprocess.run(['python3',str(s/'copy-report.py'),str(src),prefix+str(src.relative_to(s)),str(c)],check=True,capture_output=True)
modified=git('diff','HEAD','--name-only','--diff-filter=M').stdout.splitlines();new=git('diff','HEAD','--name-only','--diff-filter=A').stdout.splitlines()+git('ls-files','--others','--exclude-standard').stdout.splitlines()
assert set(modified)=={'exchange/DOCKET-2026-09-26.md','exchange/PRESUMED_RULINGS.md',prefix+'scripts/cost-ledger-2026-09-26.md'}
inventory=[]
for name in modified+new:
    assert name in modified or name.startswith(prefix),name
    text=(c/name).read_text()
    if name in modified:
        old=git('show','HEAD:'+name).stdout;assert text.startswith(old),name;text=text[len(old):]
    assert not pii.non_fictional_pii(text),name
    assert '/Users/'+os.environ['USER'] not in text and '-Users-'+os.environ['USER'] not in text,name
    inventory.append({'path':name,'sha256':hashlib.sha256((c/name).read_bytes()).hexdigest()})
assert git('diff','--check',check=False).returncode==0
git('add','--',*modified,*new)
r=git('diff','--cached','--check',check=False)
(s/'checkpoint-pr74-76-finish-raw-whitespace.txt').write_text(r.stdout+r.stderr)
paths={line.split(':')[0] for line in r.stdout.splitlines() if line.startswith('exchange/')}
if r.returncode:
    exact={prefix+'checkpoint-r13-and-candidate-raw-whitespace.txt',prefix+'doors/living-candidate-consistency-4651-evidence/cure.diff',prefix+'doors/living-candidate-consistency-4651-evidence/upstream-semantics.txt'}
    for folder in ('living-candidate-consistency-root','living-candidate-consistency-red-r1','living-candidate-consistency-green-r1','living-candidate-consistency-probes-4651-r1','living-candidate-consistency-current-4651-r1','living-candidate-current-4651-r1','living-candidate-predecessor-4651-r1','living-candidate-predecessor-4651-r2','living-candidate-probes-4651-r1','doors/living-candidate-acquisition-4651-evidence','doors/living-candidate-consistency-4651-evidence'):
        exact.update(prefix+str(p.relative_to(s)) for p in (s/folder).iterdir() if p.suffix in ('.stdout','.stderr') or p.name in ('stdout.txt','stderr.txt'))
    assert r.returncode==2 and paths and all(p in exact or (p.startswith(prefix+'doors/') and p.endswith('.md')) for p in paths),(r.returncode,paths)
numstat=git('diff','--cached','--numstat').stdout;shortstat=git('diff','--cached','--shortstat').stdout.strip()
msg=s/'checkpoint-pr74-76-finish.commit'
msg.write_text('records: preserve candidate recheck and signed-comparison witness scope\n\nPreserve the original conditional acquisition account, three actual regression failures, additive bounded cure and whole independent SAFE recheck with original runtime streams and finite resource closures. Preserve the whole next comparison design and independent design-only review, literal contract, reconciled PR76 witness-only scope and actual reused maker dispatch. PR76 source creation was subsequently rejected by automatic approval review; whole blocked account and positive source absence preserved. Explicit founder approval is pending, no workaround. R14 fulloracle has started on exact fe19e2b5; no result is inferred. No acceptance, status, production or external act. All prior holds remain.\n\nWork manifest (git numstat):\n'+numstat+'\nLanding-Basis: unattended under the door, rulings89 99 100; local continuity checkpoint, formal records review and landing owed\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
git('-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg))
result={'head':git('rev-parse','HEAD').stdout.strip(),'shortstat':shortstat,'files':len(inventory),'clean':not git('status','--porcelain').stdout,'at':datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST'),'raw_whitespace_preserved_paths':sorted(paths)}
(s/'checkpoint-pr74-76-finish-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
