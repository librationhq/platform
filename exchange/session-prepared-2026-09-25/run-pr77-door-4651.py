*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import pathlib,subprocess,os,json,hashlib,time,signal,datetime,sys
S=pathlib.Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
A=S/'doors/as-recorded-console-DOOR-4651-artifacts';A.mkdir(exist_ok=True)
W=pathlib.Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
D=pathlib.Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform/web/node_modules')
H='173274fc65f5319a55b01d853965445498bf4ca2';B='fe19e2b53ccbb58cced41d2210ed5adbc4c1ce56';T='f50ff788f53d5e7f6a6b4d3822edc3cf342ac4f1'
def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
def blob(ref,p):return git('show',ref+':'+p)
def dump(name,data): (A/name).write_text(json.dumps(data,indent=2)+'\n')
def stamp():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
paths=git('ls-tree','-r','--name-only',H,'--','web').decode().splitlines()
paths=[p for p in paths if p.startswith('web/src/') and pathlib.PurePosixPath(p).suffix in ('.ts','.tsx','.css') or p in ['web/package.json','web/package-lock.json','web/tsconfig.json','web/vitest.config.ts','web/vite.config.ts','web/index.html']]
assert all('.env' not in pathlib.PurePosixPath(p).parts for p in paths)
source={p:sha(blob(H,p)) for p in paths}
dump('source.json',{'head':git('rev-parse','HEAD').decode().strip(),'tree':git('rev-parse',H+'^{tree}').decode().strip(),'web_files':source,'changed':git('diff','--name-only',B,H).decode().splitlines(),'old_test_bytes':len(blob(B,'web/src/console/Ledger.test.tsx')),'old_tests_prefix':blob(H,'web/src/console/Ledger.test.tsx').startswith(blob(B,'web/src/console/Ledger.test.tsx')),'witness_unchanged':blob(H,'web/src/console/Ledger.test.tsx')==blob(T,'web/src/console/Ledger.test.tsx'),'backend_unchanged':{p:blob(B,p)==blob(H,p) for p in ['packages/spine/console/ledger.py','packages/spine/api/console_api.py']}})
assert git('rev-parse','HEAD').decode().strip()==H
links=[];results=[]
def prepare(name,old=False):
 root=A/name;root.mkdir(exist_ok=False)
 for p in paths:
  dest=root/pathlib.PurePosixPath(p).relative_to('web');dest.parent.mkdir(parents=True,exist_ok=True)
  dest.write_bytes(blob(B if old and p in ['web/src/console/Ledger.tsx','web/src/console/console-shell.css'] else H,p))
 nm=root/'node_modules';nm.mkdir()
 # Directory stays owned; Vite temporary/cache writes cannot reach W1's directory.
 for target in D.iterdir():
  if target.name.startswith('.'):continue
  link=nm/target.name;link.symlink_to(target,target_is_directory=target.is_dir());links.append(link)
 return root

def run(name,argv,cwd):
 out=A/name;out.mkdir(exist_ok=False);env=os.environ.copy();env['PYTHONDONTWRITEBYTECODE']='1'
 for key in ['VITE_API_URL','VITE_API_BASE_URL']:env.pop(key,None)
 inv={'argv':argv,'cwd':str(cwd),'started':stamp(),'timeout_s':300,'classification':'frontend/static only; no DB/browser server','PYTHONDONTWRITEBYTECODE':'1'}
 (out/'invocation.json').write_text(json.dumps(inv,indent=2)+'\n');t=time.monotonic();timed=False
 with (out/'stdout.txt').open('wb') as stdout,(out/'stderr.txt').open('wb') as stderr:
  child=subprocess.Popen(argv,cwd=cwd,env=env,stdout=stdout,stderr=stderr,start_new_session=True)
  (out/'child.json').write_text(json.dumps({'pid':child.pid,'pgid':child.pid})+'\n')
  try:code=child.wait(timeout=300)
  except subprocess.TimeoutExpired:
   timed=True;os.killpg(child.pid,signal.SIGTERM)
   try:code=child.wait(timeout=5)
   except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait(timeout=5)
  try:os.killpg(child.pid,0);gone=False
  except ProcessLookupError:gone=True
  if not gone:
   os.killpg(child.pid,signal.SIGTERM)
   until=time.monotonic()+5
   while time.monotonic()<until:
    try:os.killpg(child.pid,0)
    except ProcessLookupError:gone=True;break
    time.sleep(.05)
   if not gone:raise RuntimeError('Owned group remained after closure: '+str(child.pid))
 res={'name':name,'returncode':code,'seconds':time.monotonic()-t,'timed_out':timed,'reaped':True,'group_gone':gone,'finished':stamp()};(out/'result.json').write_text(json.dumps(res,indent=2)+'\n');results.append(res);print(json.dumps(res),flush=True)
 return code
try:
 old=prepare('predecessor-web',True);final=prepare('final-web')
 node='/opt/homebrew/bin/node';cli=str(D/'vitest/vitest.mjs')
 run('predecessor-red',[node,cli,'run','src/console/Ledger.test.tsx','--reporter=verbose','-t','keeps the exact offset|shows a cutoff-empty|returns to current mode'],old)
 run('final-ledger',[node,cli,'run','src/console/Ledger.test.tsx','--reporter=verbose'],final)
 # Later independent probes are deliberately a separate file, never appended to product witnesses.
 probe=S/'pr77-independent-4651.test.tsx'
 if probe.exists():
  (final/'src/console/Independent4651.test.tsx').write_bytes(probe.read_bytes())
  run('independent-probes',[node,cli,'run','src/console/Independent4651.test.tsx','--reporter=verbose'],final)
 run('console-static',[sys.executable,'-B','-m','unittest','packages.spine.tests.test_console_lexicon','packages.spine.tests.test_console_design','packages.spine.tests.test_console_panel_sentences','-v'],W)
 run('map',[sys.executable,'-B','tools/archmap.py','--check'],W)
 run('all-five',[sys.executable,'-B','evals/check_landing.py','--base',B,'--head',H],W)
 run('diff',['git','-C',str(W),'diff','--check',B,H],W)
finally:
 removed=[]
 for p in links:
  assert p.is_symlink() and str(p.readlink()).startswith(str(D)+'/');p.unlink();removed.append(str(p))
 dump('closure.json',{'at':stamp(),'commands':results,'owned_links_removed':removed,'remaining_owned_links':[str(p) for p in links if p.is_symlink()],'real_target_retained':D.is_dir(),'source_worktree_files_equal_frozen':all((W/p).read_bytes()==blob(H,p) for p in paths),'head_unchanged':git('rev-parse','HEAD').decode().strip()==H,'limitations':'Finite direct process groups; no universal escaped-descendant or host-loss guarantee. No server/container/resource port was acquired.'})
