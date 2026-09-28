*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
import os,subprocess,signal,socket,time,json,hashlib,shutil
s=Path(__file__).parent;h=s/'ledger-cutoff-browser-r1';w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');target=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform/web/node_modules')
r=json.loads((s/'ledger-cutoff-verification-r2/result.json').read_text());assert all(x['returncode']==0 and x['owned_group_gone'] for x in r['commands']) and r['owned_link_removed']
source=json.loads((s/'ledger-cutoff-verification-r2/source.json').read_text());assert all(hashlib.sha256((w/p).read_bytes()).hexdigest()==v for p,v in source.items())
with socket.socket() as probe: probe.bind(('127.0.0.1',4177))
links=[w/'web/node_modules',h/'node_modules'];assert all(not p.exists() and not p.is_symlink() for p in links)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
 f.write(f'- ({t}) **PR77 frontend/static recheck GREEN and finite fictional browser release**. All5r2 commands exit0/groupsgone,sourceunchanged/linkremoved/realtargetretained. Root releases one600s local Vite harness at127.0.0.1:4177 with actual Ledger/CSS and clearly labelled fictional fetch responses; configFilefalse/envDirfalse, no backend/auth/DB/provider. Existing dependencies borrowed through two owned links; child/group/port/links close on stop/deadline. Own browser tab only, screenshots, keyboard and narrow-width observations; no real account/storage data. Skill runtime bootstrap/sync omitted under the user's no-unrelated-egress/writes boundary; purpose browser tool preferred. Two independent final source/copy reviews still owed.\n')
node=shutil.which('node'); assert node
start=datetime.now(timezone.utc).isoformat();tick=time.monotonic(); child=None
for p in links:p.symlink_to(target,target_is_directory=True)
try:
 with (h/'server.stdout').open('w') as stdout,(h/'server.stderr').open('w') as stderr:
  child=subprocess.Popen([node,str(h/'server.mjs')],cwd=h,stdout=stdout,stderr=stderr,start_new_session=True)
  (h/'server-invocation.json').write_text(json.dumps({'pid':child.pid,'pgid':child.pid,'started':start,'source':source,'maximum_seconds':600,'port':4177},indent=2)+'\n')
  print(json.dumps({'pid':child.pid,'started':start,'port':4177}),flush=True)
  while child.poll() is None and time.monotonic()-tick<600 and not (h/'STOP').exists():time.sleep(.25)
  if child.poll() is None:
   os.killpg(child.pid,signal.SIGTERM)
   try:child.wait(timeout=5)
   except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);child.wait(timeout=5)
finally:
 assert child is not None and child.poll() is not None
 for p in links:assert p.is_symlink() and p.resolve()==target;p.unlink()
try:os.killpg(child.pid,0);gone=False
except ProcessLookupError:gone=True
with socket.socket() as probe:
 try:probe.bind(('127.0.0.1',4177));free=True
 except OSError:free=False
result={'started':start,'finished':datetime.now(timezone.utc).isoformat(),'returncode':child.returncode,'reaped':True,'owned_group_gone':gone,'port_free':free,'owned_links_removed':all(not p.exists() and not p.is_symlink() for p in links),'real_target_retained':target.is_dir() and not target.is_symlink(),'source_unchanged':all(hashlib.sha256((w/p).read_bytes()).hexdigest()==v for p,v in source.items()),'seconds':time.monotonic()-tick,'limits':'Browser tab closure recorded separately; owned group observations do not prove arbitrary escaped descendants or host-loss cleanup.'}
(h/'server-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
