*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime, timezone
import json, os, re, subprocess, sys
s=Path(__file__).parent
c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
prefix='exchange/session-prepared-2026-09-25/'
def g(*a): return subprocess.check_output(['git','-C',str(c),*a],text=True).strip()
def cp(p): subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+p.name,str(c)],check=True,capture_output=True)
assert g('rev-parse','HEAD')=='28f93f7cb36d0ba6a788ec02603600e89b068ac9'
assert not g('diff','--cached','--name-only')
cp(Path(__file__))
with (c/'session/HANDOFF_LOG.md').open('a') as f:
    f.write('\n## '+datetime.now(timezone.utc).isoformat()+' — Active continuation: three source cures and corrected witness\n\nW2 clean21413ccc3ee451003f68c8e3d85f0841fed46300/tree9ad8d1992cfa23c86363c9d636937a2562a4ae27.71 test methods remain source commitments; product0127/producer absent. Whole ordinary SQL and producer reviews require distinct-later occurrence classification, actor invalidity/discovery alignment, and equivalent non-phone-shaped integer bound. Maker4650 prepares r4 only; no runtime/checkouts. The eleven-method append538f was independently reviewed CONDITIONAL RW-1: its wrong-link public assertion was unreachable from engaged. PR95 corrects that one subcase, retains engaged public gate, adds actual lower-level Python/SQL link checks;70 other ASTs unchanged.4651 now re-reviews exact cure. Whole reports and manifests retained here.\n\nNext: complete frozen r4, independent SQL/Python cure review; remaining quarantine, disabled-actor discovery/claimed-owner/historical-receipt and genuine30-minute overdue-page cases; source before product integration, then actual owned finite worker85 runtime. Do not rerun completed R16 or fake tests without changed reason. All specific held verifier/percard/PR63/PR76/token/EXCLUSIVE/register-metadata/sealed/founder/real-use/remote-sequencing boundaries persist. No new child or resource; active goal, not a stop.\n')
names=g('diff','--name-only').splitlines()+g('ls-files','--others','--exclude-standard').splitlines()
sys.dont_write_bytecode=True;sys.path.insert(0,str(c))
from packages.spine import pii
for n in names:
    assert n in {'exchange/DOCKET-2026-09-26.md','exchange/PRESUMED_RULINGS.md','session/HANDOFF_LOG.md'} or n.startswith(prefix),n
    b=(c/n).read_bytes()
    p=subprocess.run(['git','-C',str(c),'show','HEAD:'+n],capture_output=True)
    if p.returncode==0:
        assert b.startswith(p.stdout),n
        b=b[len(p.stdout):]
    t=b.decode();assert not pii.non_fictional_pii(t),(n,pii.non_fictional_pii(t))
    assert '/Users/'+os.environ['USER'] not in t and '-Users-'+os.environ['USER'] not in t,n
subprocess.run(['git','-C',str(c),'add','--',*names],check=True,capture_output=True)
r=subprocess.run(['git','-C',str(c),'diff','--cached','--check'],capture_output=True,text=True)
exceptions=[]
if r.returncode:
    assert r.returncode==2 and not r.stderr
    lines=r.stdout.splitlines();assert len(lines)%2==0
    for i in range(0,len(lines),2):
        m=re.fullmatch(r'(.+):(\d+): trailing whitespace\.',lines[i]);assert m,lines[i]
        p,n=m.group(1),int(m.group(2));assert p.startswith(prefix) and p.endswith(('.patch','.diff'))
        assert (c/p).read_text().splitlines()[n-1]==' ' and lines[i+1]=='+ '
        exceptions.append({'path':p,'line':n})
    p=s/'source-review-cures-whitespace.json';p.write_text(json.dumps({'exact_stdout':r.stdout,'exceptions':exceptions},indent=2)+'\n');cp(p)
    subprocess.run(['git','-C',str(c),'add','--',prefix+p.name],check=True,capture_output=True)
    others=[n for n in names if n not in {v['path'] for v in exceptions}]
    subprocess.run(['git','-C',str(c),'diff','--cached','--check','--',*others],check=True,capture_output=True)
num=g('diff','--cached','--numstat');short=g('diff','--cached','--shortstat')
p=s/'source-review-cures.commit';p.write_text('records: preserve handoff review findings and corrected source witnesses\n\nSave complete independent reports, exact source commitments and active continuation. Preserve '+str(len(exceptions))+' original unified-diff context spaces with diagnostics. No runtime or completion claim.\n\nWork manifest:\n'+num+'\n\nLanding-Basis: founder '+datetime.now(timezone.utc).date().isoformat()+' · local evidence checkpoint\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(c),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(p)],check=True,capture_output=True)
assert not g('status','--porcelain')
result={'at':datetime.now(timezone.utc).isoformat(),'head':g('rev-parse','HEAD'),'tree':g('rev-parse','HEAD^{tree}'),'shortstat':short,'clean':True,'raw_context_markers':len(exceptions)}
(s/'source-review-cures-checkpoint-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
