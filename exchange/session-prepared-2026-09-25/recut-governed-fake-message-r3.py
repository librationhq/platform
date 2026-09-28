*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime, timezone
import subprocess,json,re,importlib.util
s=Path(__file__).parent
w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
base='76ba356a48290a665aaa9a988f574b219e00e9ba'
oldhead='2c5163e269c922037fe1eebc11d010470bf80303'
def g(*a): return subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
assert g('rev-parse','HEAD')==oldhead and not g('status','--porcelain')
commits=g('rev-list','--reverse',base+'..'+oldhead).splitlines()
assert len(commits)==5
messages=[]
for old in commits:
 msg=g('show','-s','--format=%B',old)
 assert msg.count('Landing-Basis: founder 2026-09-29;')==1
 msg=msg.replace('Landing-Basis: founder 2026-09-29;','Landing-Basis: founder 2026-09-29 ·')
 body,trailers=msg.rsplit('\n\n',1)
 msg=body+'\n\nPR84 second metadata correction: date boundary now follows the existing checker grammar. Exact source tree and both earlier branches retained.\n(cherry picked from commit '+old+')\n\n'+trailers+'\n'
 parsed=subprocess.check_output(['git','-C',str(w),'interpret-trailers','--parse'],input=msg,text=True)
 bases=[line.split(':',1)[1].strip() for line in parsed.splitlines() if line.lower().startswith('landing-basis:')]
 assert len(bases)==1 and re.match(r'^(founder \d{4}-\d{2}-\d{2}|unattended)(\s|$)',bases[0])
 messages.append((old,msg))
now=datetime.now(timezone.utc).isoformat()
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
 f.write('\n- '+now+' — PR84 correction remains necessary: r2 source guards pass all 34 tests and pure fake passes 10, but landing check rejects all five message trailers because a semicolon directly follows the date. Root now repeats the already recorded exact-content recut on a new r3 branch, changing that boundary to whitespace. No product change, guard weakening, history deletion, external act or admission. Earlier r1/r2 failures remain evidence.\n')
subprocess.run(['git','-C',str(w),'switch','-c','codex/governed-handoff-root-r3',base],check=True,capture_output=True)
rows=[]
for old,msg in messages:
 subprocess.run(['git','-C',str(w),'cherry-pick','--no-commit',old],check=True,capture_output=True)
 p=s/'governed-fake-r3.commit';p.write_text(msg)
 subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(p)],check=True,capture_output=True)
 new=g('rev-parse','HEAD');tree=g('rev-parse','HEAD^{tree}')
 assert tree==g('rev-parse',old+'^{tree}') and not g('status','--porcelain')
 rows.append({'previous':old,'recut':new,'tree':tree,'tree_equal':True})
assert g('rev-parse','codex/governed-handoff-root-r2')==oldhead
assert g('rev-parse','codex/governed-handoff-root')=='5812028b06d3aaf058dcfaba2546aff80d535894'
r={'at':datetime.now(timezone.utc).isoformat(),'source':g('rev-parse','HEAD'),'tree':g('rev-parse','HEAD^{tree}'),'branch':g('branch','--show-current'),'commits':rows,'all_original_refs_retained':True,'source_tree_equal':True}
(s/'governed-fake-recut-r3-result.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
