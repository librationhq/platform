*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import os,subprocess,json,sys
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');E=Path(__file__).parent;name=sys.argv[1]
commands={'focused':(['python3','-m','unittest','packages.spine.tests.test_stranger','packages.spine.tests.test_suite_integrity','packages.spine.tests.test_tenancy_guard.CensusDetectionTest','-v'],'30 synthetic instrument cases plus6 unchanged collection/static suite integrity and2 exact static census; no whole tenancy suite or real selectors'),'archmap':(['python3','tools/archmap.py','--check'],'static derived-map byte comparison'),'diff-check':(['git','-C',str(W),'diff','--check'],'source whitespace/conflict check'),'all-five':(['python3','evals/check_landing.py','--base','643c7e7812c0cff6bead1323b431435b8241fe20','--head','HEAD'],'source landing metadata check only')}
argv,classification=commands[name];env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
with (E/(name+'.log')).open('x') as h:
 h.write(json.dumps({'argv':argv,'cwd':str(W),'classification':classification,'env':{k:env.get(k) for k in ('PYTHONDONTWRITEBYTECODE','SPINE_TEST_WORKER','SPINE_WORKER')}})+'\n');h.flush();p=subprocess.run(argv,cwd=W,env=env,stdout=h,stderr=subprocess.STDOUT);h.write('\nexit='+str(p.returncode)+'\n')
print(name,p.returncode);sys.exit(p.returncode)
