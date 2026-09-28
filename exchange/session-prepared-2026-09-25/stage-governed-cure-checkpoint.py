*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,hashlib,os,sys
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix='exchange/session-prepared-2026-09-25/'
sys.dont_write_bytecode=True;sys.path.insert(0,str(c));from packages.spine import pii
def git(*a,check=True):return subprocess.run(['git','-C',str(c),*a],capture_output=True,text=True,check=check)
assert git('rev-parse','HEAD').stdout.strip()=='54c9d530cb323fd3cf6842db92c3edb429b191b2'
assert not git('diff','--cached','--name-only').stdout
subprocess.run(['python3',str(s/'copy-report.py'),str(Path(__file__)),prefix+Path(__file__).name,str(c)],check=True,capture_output=True)
modified=git('diff','--name-only').stdout.splitlines();new=git('ls-files','--others','--exclude-standard').stdout.splitlines()
assert set(modified)=={'exchange/DOCKET-2026-09-26.md','exchange/PRESUMED_RULINGS.md',prefix+'scripts/cost-ledger-2026-09-26.md','session/HANDOFF_LOG.md'},modified
for name in modified+new:
 assert name in modified or name.startswith(prefix) or name=='exchange/HANDOFF-2026-09-29-clean-stop.md',name
 raw=(c/name).read_bytes();text=raw.decode()
 if name in modified:
  old=subprocess.check_output(['git','-C',str(c),'show','HEAD:'+name]);assert raw.startswith(old),name;text=raw[len(old):].decode()
 assert not pii.non_fictional_pii(text),(name,pii.non_fictional_pii(text))
 assert '/Users/'+os.environ['USER'] not in text and '-Users-'+os.environ['USER'] not in text,name
assert git('diff','--check',check=False).returncode==0
git('add','--',*modified,*new)
r=git('diff','--cached','--check',check=False);(s/'governed-cure-raw-whitespace.txt').write_text(r.stdout+r.stderr)
paths=sorted({l.split(':')[0] for l in r.stdout.splitlines() if l.startswith(('exchange/','session/'))})
details=[{'path':p,'sha256':hashlib.sha256((c/p).read_bytes()).hexdigest(),'bytes':(c/p).stat().st_size} for p in paths]
out={'base':git('rev-parse','HEAD').stdout.strip(),'modified':modified,'new_paths':new,'staged_paths':git('diff','--cached','--name-only').stdout.splitlines(),'numstat':git('diff','--cached','--numstat').stdout,'shortstat':git('diff','--cached','--shortstat').stdout.strip(),'diff_check_exit':r.returncode,'raw_whitespace_paths':details,'privacy_prefix_scope_pass':True};(s/'governed-cure-staging-audit.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({'paths':len(out['staged_paths']),'shortstat':out['shortstat'],'diff_check_exit':r.returncode,'raw_whitespace_paths':details},indent=2));print(r.stdout+r.stderr)
