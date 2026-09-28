*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import subprocess, os, json, time, signal, shutil, hashlib
s=Path(__file__).parent
w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
target=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform/web/node_modules')
out=s/'ledger-cutoff-verification-r2'
def git(*a): return subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
assert git('rev-parse','HEAD')=='f50ff788f53d5e7f6a6b4d3822edc3cf342ac4f1'
assert set(git('diff','--name-only').splitlines())=={'web/src/console/Ledger.tsx','web/src/console/console-shell.css'}
assert not git('diff','--cached','--name-only')
assert hashlib.sha256((w/'web/src/console/Ledger.test.tsx').read_bytes()).hexdigest()=='a1c654ff3fbf63417be9504e0cb48dad7748bf5b9c671b4e3355d6bd2532385c'
assert not out.exists(); out.mkdir()
source={p:hashlib.sha256((w/p).read_bytes()).hexdigest() for p in ['web/src/console/Ledger.tsx','web/src/console/Ledger.test.tsx','web/src/console/console-shell.css']}
(out/'source.json').write_text(json.dumps(source,indent=2)+'\n')
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
 f.write(f'- ({t}) **PR77 equivalent seat-identity correction and fresh frontend verification released**. Post-correction Git numstat {git("diff","--numstat")!r}; all committed witnesses unchanged. Root releases full frontend Vitest, TypeScript build, Vite build, pure console lexicon/design/panel guards and derived-map check, each owned process group bounded at300s and closed before the next; no DB/install/network. W1 real dependencies may be borrowed through one owned temporary W2 link, removed finally. New copy is not admitted by the existing Ledger-exempt panel guard; two independent truth reviews remain owed. Product uncommitted, outcome unknown.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
 f.write(f'| root · PR77 finite frontend verification release | {t} | GPT-6 Astra xhigh | unavailable | unavailable | Complete frontend suite/build and pure static guards released, actual outcomes pending | 20 distinct children unchanged; no DB/install/network |\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/'exchange/session-prepared-2026-09-25/scripts/cost-ledger-2026-09-26.md')
link=w/'web/node_modules'
for name in ('package.json','package-lock.json'): assert (w/'web'/name).read_bytes()==(target.parent/name).read_bytes()
assert not link.exists() and not link.is_symlink() and target.is_dir() and not target.is_symlink()
node=shutil.which('node'); assert node
commands=[
 ('vitest',[node,str(link/'vitest/vitest.mjs'),'run','--reporter=verbose'],w/'web'),
 ('typescript',[node,str(link/'typescript/bin/tsc'),'-b'],w/'web'),
 ('vite-build',[node,str(link/'vite/bin/vite.js'),'build'],w/'web'),
 ('console-guards',['python3','-B','-m','unittest','packages.spine.tests.test_console_lexicon','packages.spine.tests.test_console_design','packages.spine.tests.test_console_panel_sentences','-v'],w),
 ('archmap',['python3','-B','tools/archmap.py','--check'],w),
]
results=[]; child=None
link.symlink_to(target,target_is_directory=True)
try:
 for name,argv,cwd in commands:
  unit=out/name;unit.mkdir(); start=datetime.now(timezone.utc).isoformat(); tick=time.monotonic()
  (unit/'invocation.json').write_text(json.dumps({'argv':argv,'cwd':str(cwd),'started':start,'source':source},indent=2)+'\n')
  timed_out=False
  with (unit/'stdout.txt').open('w') as stdout,(unit/'stderr.txt').open('w') as stderr:
   child=subprocess.Popen(argv,cwd=cwd,env=dict(os.environ,CI='1',NO_COLOR='1',PYTHONDONTWRITEBYTECODE='1'),stdout=stdout,stderr=stderr,start_new_session=True)
   (unit/'child.json').write_text(json.dumps({'pid':child.pid,'pgid':child.pid})+'\n')
   try: code=child.wait(timeout=300)
   except subprocess.TimeoutExpired:
    timed_out=True;os.killpg(child.pid,signal.SIGTERM)
    try:code=child.wait(timeout=5)
    except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait(timeout=5)
  try:os.killpg(child.pid,0);gone=False
  except ProcessLookupError:gone=True
  result={'name':name,'started':start,'finished':datetime.now(timezone.utc).isoformat(),'returncode':code,'reaped':child.poll() is not None,'timed_out':timed_out,'owned_group_gone':gone,'seconds':time.monotonic()-tick}
  (unit/'result.json').write_text(json.dumps(result,indent=2)+'\n');results.append(result);print(json.dumps(result),flush=True)
  if timed_out or not gone:break
finally:
 assert child is not None and child.poll() is not None
 assert link.is_symlink() and link.resolve()==target;link.unlink()
closure={'commands':results,'source_unchanged':all(hashlib.sha256((w/p).read_bytes()).hexdigest()==h for p,h in source.items()),'owned_link_removed':not link.exists() and not link.is_symlink(),'real_target_retained':target.is_dir() and not target.is_symlink(),'status':git('status','--porcelain'),'limits':'Finite owned groups only; no universal escaped-descendant or host-loss guarantee.'}
(out/'result.json').write_text(json.dumps(closure,indent=2)+'\n');print(json.dumps(closure),flush=True)
raise SystemExit(0 if len(results)==len(commands) and all(r['returncode']==0 and r['owned_group_gone'] for r in results) and closure['source_unchanged'] else 1)
