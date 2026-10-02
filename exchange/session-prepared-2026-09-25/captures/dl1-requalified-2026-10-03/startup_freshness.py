"""Bounded inert startup-file/candidate freshness; no site startup or test import."""
import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import time
TASK_DIR = Path(__file__).resolve().parent
W = Path('/Users/deepankerseth/.codex/worktrees/dl1-integration/Libration AI Platform')
EXE = Path('/opt/homebrew/bin/python3')
STDLIB = Path('/opt/homebrew/Cellar/python@3.14/3.14.3_1/Frameworks/Python.framework/Versions/3.14/lib/python3.14')
SYSTEM_SITES = [Path('/opt/homebrew/lib/python3.14/site-packages'), STDLIB/'site-packages']
ROOTS = [W, Path('/Users/deepankerseth/Library/Python/3.14/lib/python/site-packages'),
         STDLIB, STDLIB/'lib-dynload', *SYSTEM_SITES]
ENV = {'PATH':'/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin','LANG':'C','LC_ALL':'C',
 'PYTHONDONTWRITEBYTECODE':'1','PYTHONNOUSERSITE':'1',
 'PYTHONPATH':'/Users/deepankerseth/Library/Python/3.14/lib/python/site-packages',
 'SPINE_TEST_WORKER':'4805','SPINE_PAGE_BASE_URL':'https://notice.example.edu',
 'GIT_CONFIG_NOSYSTEM':'1','GIT_CONFIG_GLOBAL':'/dev/null','GIT_NO_LAZY_FETCH':'1',
 'GIT_ALLOW_PROTOCOL':'','GIT_NO_REPLACE_OBJECTS':'1','GIT_OPTIONAL_LOCKS':'0','GIT_TERMINAL_PROMPT':'0'}
METADATA = 'import sys, json, importlib.machinery as m; print(json.dumps({"executable":sys.executable,"prefix":sys.prefix,"base_prefix":sys.base_prefix,"path":sys.path,"source_suffixes":m.SOURCE_SUFFIXES,"bytecode_suffixes":m.BYTECODE_SUFFIXES,"extension_suffixes":m.EXTENSION_SUFFIXES},sort_keys=True))'
def identity(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def exists(p):return {'path':str(p),'exists':p.exists(),'symlink':p.is_symlink()}
def main():
 task=TASK_DIR/'startup-freshness';task.mkdir(exist_ok=False)
 rec={'start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'start_monotonic':time.monotonic(),'source':identity(Path(__file__)), 'supported':False}
 real_exe=EXE.resolve()
 cfgpaths=sorted(set([EXE.parent/'pyvenv.cfg',EXE.parent.parent/'pyvenv.cfg',real_exe.parent/'pyvenv.cfg',real_exe.parent.parent/'pyvenv.cfg']))
 rec['pyvenv_candidates']=[exists(p) for p in cfgpaths]
 rec['selected_executable']=str(EXE);rec['resolved_executable']=str(real_exe)
 if any(x['exists'] or x['symlink'] for x in rec['pyvenv_candidates']):
  rec['stop']='unexpected pyvenv candidate'
 else:
  argv=[str(EXE),'-I','-S','-c',METADATA];rec['argv']=argv;rec['env']=ENV
  with (task/'stdout.txt').open('xb') as out,(task/'stderr.txt').open('xb') as err:
   run=subprocess.run(argv,cwd=W,env=ENV,stdout=out,stderr=err,timeout=120)
  rec['native_exit']=run.returncode;rec['raw']={n:identity(task/n) for n in ('stdout.txt','stderr.txt')}
  if run.returncode!=0 or (task/'stderr.txt').stat().st_size:rec['stop']='isolated metadata failed'
  else:
   meta=json.loads((task/'stdout.txt').read_bytes());rec['metadata']=meta
   suffixes=meta['source_suffixes']+meta['bytecode_suffixes']+meta['extension_suffixes']
   candidates=[]
   for root in ROOTS:
    for stem in ('sitecustomize','usercustomize'):
     candidates.append(exists(root/stem))
     for suffix in suffixes:
      candidates.append(exists(root/(stem+suffix)))
      candidates.append(exists(root/stem/('__init__'+suffix)))
   rec['customization_candidates']=candidates
   rec['system_pth']=[{'directory':str(p),'resolved_directory':str(p.resolve()),'paths':[str(x) for x in sorted(p.glob('*.pth'))]} for p in SYSTEM_SITES]
   zip_candidates=[Path(p) for p in meta['path'] if Path(p).name=='python314.zip']
   rec['zip_candidates']=[exists(p) for p in zip_candidates]
   expected={str(STDLIB/'sitecustomize.py')}
   found={x['path'] for x in candidates if x['exists'] or x['symlink']}
   rec['startup_sources']=[{'path':str(p),**identity(p)} for p in (STDLIB/'site.py',STDLIB/'sitecustomize.py')]
   rec['supported']=(found==expected and all(not x['paths'] for x in rec['system_pth']) and len(zip_candidates)==1 and all(not x['exists'] and not x['symlink'] for x in rec['zip_candidates']) and rec['startup_sources'][0]['bytes']==25768 and rec['startup_sources'][0]['sha256']=='bf3567b10092d10189a9f7eb12eb1f0c72d023c0d4e72cfa93a5f2e7d3122fd0' and rec['startup_sources'][1]['bytes']==3773 and rec['startup_sources'][1]['sha256']=='cbf9d8d0f07943b63ed5e5983e2b33d91fadc54251e66df7eb7c31f1b816b5d6')
   if not rec['supported']:rec['stop']='named startup freshness differs'
 rec['end_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();rec['end_monotonic']=time.monotonic()
 with (task/'RESULT.json').open('x') as h:h.write(json.dumps(rec,indent=2)+'\n')
 print(json.dumps({'supported':rec['supported'],'native_exit':rec.get('native_exit'),'stop':rec.get('stop'),'customization_candidates':len(rec.get('customization_candidates',[])),'cfg_candidates':len(cfgpaths),'system_pth_counts':[len(x['paths']) for x in rec.get('system_pth',[])],'zip_candidates':len(rec.get('zip_candidates',[]))},sort_keys=True))
 return 0 if rec['supported'] else 1
if __name__=='__main__':raise SystemExit(main())
