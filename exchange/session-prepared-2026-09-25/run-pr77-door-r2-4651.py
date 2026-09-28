*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import pathlib,os,subprocess,json,time,signal,datetime
S=pathlib.Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad');A=S/'doors/as-recorded-console-DOOR-4651-artifacts';W=A/'final-web';D=pathlib.Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform/web/node_modules');O=A/'independent-probes-r2';O.mkdir();links=[]
old=W/'src/console/Independent4651.test.tsx';assert old.read_bytes()==(S/'pr77-independent-4651.test.tsx').read_bytes()
# Preserve initial source; revised probe gets a new test filename and run selector.
(W/'src/console/Independent4651r2.test.tsx').write_bytes((S/'pr77-independent-4651-r2.test.tsx').read_bytes())
argv=['/opt/homebrew/bin/node',str(D/'vitest/vitest.mjs'),'run','src/console/Independent4651r2.test.tsx','--reporter=verbose'];started=datetime.datetime.now(datetime.timezone.utc).isoformat();result={}
try:
 for target in D.iterdir():
  if target.name.startswith('.'):continue
  link=W/'node_modules'/target.name;assert not link.exists() and not link.is_symlink();link.symlink_to(target,target_is_directory=target.is_dir());links.append(link)
 (O/'invocation.json').write_text(json.dumps({'argv':argv,'cwd':str(W),'started':started,'timeout_s':300,'correction':'Only split-text assertion now reads full container textContent; first source/output retained.'},indent=2)+'\n')
 t=time.monotonic()
 with (O/'stdout.txt').open('wb') as out,(O/'stderr.txt').open('wb') as err:
  p=subprocess.Popen(argv,cwd=W,stdout=out,stderr=err,start_new_session=True);(O/'child.json').write_text(json.dumps({'pid':p.pid,'pgid':p.pid})+'\n')
  try:code=p.wait(timeout=300)
  except subprocess.TimeoutExpired:
   os.killpg(p.pid,signal.SIGTERM)
   try:code=p.wait(timeout=5)
   except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);code=p.wait(timeout=5)
  try:os.killpg(p.pid,0);gone=False
  except ProcessLookupError:gone=True
  if not gone:raise RuntimeError('Group unexpectedly remains '+str(p.pid))
  result={'returncode':code,'seconds':time.monotonic()-t,'reaped':True,'group_gone':gone,'finished':datetime.datetime.now(datetime.timezone.utc).isoformat()}
finally:
 for link in links:
  assert link.is_symlink() and str(link.readlink()).startswith(str(D)+'/');link.unlink()
 result.update({'owned_links_removed':len(links),'remaining_owned_links':[str(p) for p in links if p.is_symlink()],'real_target_retained':D.is_dir(),'real_dependency_target':str(D.resolve())})
 (O/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
