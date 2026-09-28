*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,sys,os,hashlib
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
prefix='exchange/session-prepared-2026-09-25/'
sys.dont_write_bytecode=True;sys.path.insert(0,str(c));from packages.spine import pii
def git(*a,check=True):return subprocess.run(['git','-C',str(c),*a],check=check,capture_output=True,text=True)
assert git('rev-parse','HEAD').stdout.strip()=='495ed6f8c218a6924b6bd31cb38456fc5e1984aa'
assert not git('diff','--cached','--name-only').stdout
modified=git('diff','--name-only').stdout.splitlines();new=git('ls-files','--others','--exclude-standard').stdout.splitlines()
assert set(modified)=={'exchange/DOCKET-2026-09-26.md','exchange/PRESUMED_RULINGS.md',prefix+'scripts/cost-ledger-2026-09-26.md'}
fictional=json.loads((s/'checkpoint-r13-fictional-receipt-boundary.json').read_text())
for name in modified+new:
    assert name in modified or name.startswith(prefix),name
    text=(c/name).read_text()
    if name in modified:
        old=git('show','HEAD:'+name).stdout;assert text.startswith(old),name;text=text[len(old):]
    if pii.non_fictional_pii(text):
        # Preserve one literal measurement of the accidental phone-shaped
        # RANDOM fixture label. Exact file/hash and residue bind this exception;
        # it is not a general waiver of data handling or the product PII gate.
        assert name==fictional['path'],name
        assert hashlib.sha256((c/name).read_bytes()).hexdigest()==fictional['sha256']
        record=json.loads(text[text.index('{'):]);token=record['matched_phone_shape']
        assert token in record['original_failing_label']
        assert record['original_failing_label'].startswith('space-d1-candidate-')
        assert len(token)==10 and token.isdigit()
        assert not pii.non_fictional_pii(text.replace(token,'FICTIONAL_RANDOM_LABEL_DIGITS'))
    assert '/Users/'+os.environ['USER'] not in text and '-Users-'+os.environ['USER'] not in text,name
r=git('diff','--check',check=False);assert r.returncode==0,(r.stdout,r.stderr)
git('add','--',*modified,*new)
r=git('diff','--cached','--check',check=False)
raw=s/'checkpoint-r13-and-candidate-raw-whitespace.txt';raw.write_text(r.stdout+r.stderr)
if r.returncode:
    paths={line.split(':')[0] for line in r.stdout.splitlines() if line.startswith('exchange/')}
    exact={prefix+'checkpoint-r12-red-and-witnesses-raw-whitespace.txt'}
    for folder in ('living-candidate-root','living-candidate-acquisition-green-attempt-r1','living-candidate-acquisition-green-attempt-r2'):
        exact.update(prefix+str(p.relative_to(s)) for p in (s/folder).iterdir()
                     if p.suffix in ('.stdout','.stderr') or p.name in ('stdout.txt','stderr.txt'))
    assert r.returncode==2 and paths and all(p in exact or p.startswith((prefix+'makers/',prefix+'doors/')) for p in paths),(r.returncode,paths)
numstat=git('diff','--cached','--numstat').stdout;shortstat=git('diff','--cached','--shortstat').stdout.strip()
msg=s/'checkpoint-r13-and-candidate.commit';msg.write_text('records: preserve R13 green and isolated candidate evidence\n\nExact independently reviewed R13 fulloracle green and sampled resource closure; all earlier failures preserved. New fictional candidate witnesses precede implementation. Preserve first fixture setup failure, additive bijective label correction, unchanged assertions and product, final20-method finite green and7pure guard checks. Complete maker account and57-artifact manifest saved; independent reviewer4651 now owns only worker82 while source remains frozen. No new candidate fulloracle, reviewer verdict, acceptance/status promotion, formal records landing or external act claimed. All holds persist.\n\nWork manifest (git numstat):\n'+numstat+'\nLanding-Basis: unattended under the door, rulings89 99 100; local continuity checkpoint, formal records review and landing owed\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
git('-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg))
result={'head':git('rev-parse','HEAD').stdout.strip(),'shortstat':shortstat,'files':len(modified+new),'clean':not git('status','--porcelain').stdout,'at':datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')}
(s/'checkpoint-r13-and-candidate-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
