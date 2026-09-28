*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import os,subprocess,json,sys
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');E=Path(__file__).parent;name=sys.argv[1]
commands={'focused':['python3','-m','unittest','packages.spine.tests.test_stranger','packages.spine.tests.test_suite_integrity','packages.spine.tests.test_tenancy_guard.CensusDetectionTest','-v'],'python312':['/opt/homebrew/bin/python3.12','-m','unittest','packages.spine.tests.test_stranger','-v'],'archmap':['python3','tools/archmap.py','--check'],'diff-check':['git','-C',str(W),'diff','--check'],'all-five':['python3','evals/check_landing.py','--base','0ae8471493caf1601b450aa4cb9a6fc67549a374','--head','HEAD']}
argv=commands[name];env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
with (E/(name+'.log')).open('x') as h:
 h.write(json.dumps({'argv':argv,'cwd':str(W),'scope':'PR51 synthetic/source checks only; exact static CensusDetectionTest, never whole tenancy or real selectors','env':{k:env.get(k) for k in ('PYTHONDONTWRITEBYTECODE','SPINE_TEST_WORKER','SPINE_WORKER')}})+'\n');h.flush();p=subprocess.run(argv,cwd=W,env=env,stdout=h,stderr=subprocess.STDOUT);h.write('\nexit='+str(p.returncode)+'\n')
print(name,p.returncode);sys.exit(p.returncode)
