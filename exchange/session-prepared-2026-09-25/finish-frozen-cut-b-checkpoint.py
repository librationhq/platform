*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,re,subprocess,sys
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');prefix='exchange/session-prepared-2026-09-25/'
def g(repo,*args):return subprocess.check_output(['git','-C',str(repo),*args],text=True).strip()
def cp(p,dest=None):subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+(dest or str(p.relative_to(s))),str(c)],check=True,capture_output=True)
assert g(c,'rev-parse','HEAD')=='51f3bab3acebd634f2114339f429fe36179d91b9' and not g(c,'diff','--cached','--name-only')
cp(Path(__file__))
modified=g(c,'diff','--name-only').splitlines();new=g(c,'ls-files','--others','--exclude-standard').splitlines();allowed={'exchange/DOCKET-2026-09-26.md','exchange/PRESUMED_RULINGS.md','session/HANDOFF_LOG.md'}
sys.dont_write_bytecode=True;sys.path.insert(0,str(c));from packages.spine import pii
for name in modified+new:
 assert name in allowed or name.startswith(prefix),name
 b=(c/name).read_bytes()
 if name in modified:
  old=subprocess.check_output(['git','-C',str(c),'show','HEAD:'+name]);assert b.startswith(old),name;b=b[len(old):]
 text=b.decode();assert not pii.non_fictional_pii(text),(name,pii.non_fictional_pii(text));assert '/Users/'+os.environ['USER'] not in text and '-Users-'+os.environ['USER'] not in text,name
subprocess.run(['git','-C',str(c),'add','--',*modified,*new],check=True,capture_output=True)
r=subprocess.run(['git','-C',str(c),'diff','--cached','--check'],capture_output=True,text=True);exceptions=[]
if r.returncode:
 assert r.returncode==2 and not r.stderr
 lines=r.stdout.splitlines();assert len(lines)%2==0
 for i in range(0,len(lines),2):
  hit=re.fullmatch(r'(.+):(\d+): trailing whitespace\.',lines[i]);assert hit,lines[i]
  path,n=hit.group(1),int(hit.group(2));assert path.startswith(prefix) and path.endswith(('.patch','.diff'))
  assert (c/path).read_text().splitlines()[n-1]==' ' and lines[i+1]=='+ '
  exceptions.append({'path':path,'line':n,'kind':'original unified-diff context marker'})
 receipt=s/'frozen-cut-b-checkpoint-whitespace.json';receipt.write_text(json.dumps({'exit':r.returncode,'exact_stdout':r.stdout,'exceptions':exceptions},indent=2)+'\n');cp(receipt)
 with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write('- '+datetime.now(timezone.utc).isoformat()+' — **Frozen original patch whitespace retained.** Diff-check finds exactly'+str(len(exceptions))+' single-space unified-diff context markers in saved source patches. Each exact byte verified; lossless diagnostic retained. Other staged paths pass. No source/checker weakened or evidence normalized.\n')
 subprocess.run(['git','-C',str(c),'add','--','exchange/DOCKET-2026-09-26.md',prefix+receipt.name],check=True,capture_output=True)
 others=[p for p in g(c,'diff','--cached','--name-only').splitlines() if p not in {x['path'] for x in exceptions}]
 subprocess.run(['git','-C',str(c),'diff','--cached','--check','--',*others],check=True,capture_output=True)
num,short=g(c,'diff','--cached','--numstat'),g(c,'diff','--cached','--shortstat');msg=s/'frozen-cut-b-checkpoint.commit'
msg.write_text('records: preserve complete handoff source proposal and independent review dispatch\n\nSave frozen r3 source and exact manifests, PR92 paired source witnesses, actual review/remaining-witness dispatches and continuation. Preserve'+str(len(exceptions))+' raw-patch context markers with exact diagnostic. Source-only work: no migration, runtime or admission claim.\n\nWork manifest (Git numstat):\n'+num+'\n\nLanding-Basis: founder '+datetime.now(timezone.utc).date().isoformat()+' · active local evidence checkpoint\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(c),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg)],check=True,capture_output=True)
assert not g(c,'status','--porcelain')
result={'at':datetime.now(timezone.utc).isoformat(),'head':g(c,'rev-parse','HEAD'),'tree':g(c,'rev-parse','HEAD^{tree}'),'shortstat':short,'clean':True,'raw_context_markers':len(exceptions)}
(s/'frozen-cut-b-checkpoint-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
