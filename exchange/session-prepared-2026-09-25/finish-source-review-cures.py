*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import json,os,re,subprocess,sys
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix='exchange/session-prepared-2026-09-25/'
def g(*a):return subprocess.check_output(['git','-C',str(c),*a],text=True).strip()
def cp(p):subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+p.name,str(c)],check=True,capture_output=True)
assert g('rev-parse','HEAD')=='28f93f7cb36d0ba6a788ec02603600e89b068ac9'
cp(Path(__file__))
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write('- '+datetime.now(timezone.utc).isoformat()+' — **PR96 source draft actually dispatched.** Existing4650 resumed for four finite remaining source cases against21413. No runtime/product/checkouts released,20 distinct children unchanged. Original RW1 patch line25 is exactly a single-space unified-diff context line at EOF, producing two diagnostics; original preserved, no checker/source normalization.\n')
names=sorted(set(g('diff','HEAD','--name-only').splitlines()+g('ls-files','--others','--exclude-standard').splitlines()))
sys.dont_write_bytecode=True;sys.path.insert(0,str(c));from packages.spine import pii
for n in names:
 assert n in {'exchange/DOCKET-2026-09-26.md','exchange/PRESUMED_RULINGS.md','session/HANDOFF_LOG.md'} or n.startswith(prefix),n
 b=(c/n).read_bytes();prior=subprocess.run(['git','-C',str(c),'show','HEAD:'+n],capture_output=True)
 if prior.returncode==0:assert b.startswith(prior.stdout),n;b=b[len(prior.stdout):]
 t=b.decode();assert not pii.non_fictional_pii(t),(n,pii.non_fictional_pii(t));assert '/Users/'+os.environ['USER'] not in t and '-Users-'+os.environ['USER'] not in t,n
subprocess.run(['git','-C',str(c),'add','--',*names],check=True,capture_output=True)
r=subprocess.run(['git','-C',str(c),'diff','--cached','--check'],capture_output=True,text=True)
exceptions=[]
if r.returncode:
 assert r.returncode==2 and not r.stderr
 lines=r.stdout.splitlines();i=0
 while i<len(lines):
  m=re.fullmatch(r'(.+):(\d+): (trailing whitespace|new blank line at EOF)\.',lines[i]);assert m,lines[i]
  p,n,kind=m.group(1),int(m.group(2)),m.group(3);assert p.startswith(prefix) and p.endswith(('.patch','.diff'))
  source=(c/p).read_text().splitlines();assert source[n-1]==' '
  if kind=='trailing whitespace':assert lines[i+1]=='+ ';i+=1
  else:assert n==len(source)
  exceptions.append({'path':p,'line':n,'kind':kind});i+=1
 p=s/'source-review-cures-whitespace.json';p.write_text(json.dumps({'exact_stdout':r.stdout,'exceptions':exceptions},indent=2)+'\n');cp(p)
 subprocess.run(['git','-C',str(c),'add','--',prefix+p.name],check=True,capture_output=True)
 others=[n for n in names if n not in {x['path'] for x in exceptions}]
 subprocess.run(['git','-C',str(c),'diff','--cached','--check','--',*others],check=True,capture_output=True)
short=g('diff','--cached','--shortstat');num=g('diff','--cached','--numstat');p=s/'source-review-cures.commit'
p.write_text('records: preserve handoff source corrections and independent review\n\nSave whole conditional and cure reports, source-first witnesses, frozen r4 proposal and active continuation. Preserve original unified-diff context-space diagnostics. No runtime, completion or admission claim.\n\nWork manifest:\n'+num+'\n\nLanding-Basis: founder '+datetime.now(timezone.utc).date().isoformat()+' · local evidence checkpoint\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(c),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(p)],check=True,capture_output=True)
assert not g('status','--porcelain')
result={'at':datetime.now(timezone.utc).isoformat(),'head':g('rev-parse','HEAD'),'tree':g('rev-parse','HEAD^{tree}'),'shortstat':short,'clean':True,'raw_patch_diagnostics':len(exceptions)}
(s/'source-review-cures-checkpoint-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
