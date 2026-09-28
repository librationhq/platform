*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,os,json,sys
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform'); E=Path(__file__).parent
commands=[('focused',['python3','-m','unittest','packages.spine.tests.test_stranger','packages.spine.tests.test_suite_integrity','packages.spine.tests.test_tenancy_guard.CensusDetectionTest','-v'],'synthetic unittest plus collection/static integrity and exact source-only CensusDetectionTest; no whole tenancy module'),('python312',['/opt/homebrew/bin/python3.12','-m','unittest','packages.spine.tests.test_stranger','-v'],'synthetic instrument cases only'),('source-preservation',['python3',str(E.parent/'stranger-stage1-artifacts/compare-source.py')],'AST and full-byte comparison only'),('archmap',['python3','tools/archmap.py','--check'],'static map check'),('diff-check',['git','-C',str(W),'diff','--check'],'source whitespace check')]
name=sys.argv[1];row=next(r for r in commands if r[0]==name);env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
record={'argv':row[1],'cwd':str(W),'classification':row[2],'env':{k:env.get(k) for k in ('PYTHONDONTWRITEBYTECODE','SPINE_TEST_WORKER','SPINE_WORKER')}}
with (E/(name+'.log')).open('x') as h:
 h.write(json.dumps(record)+'\n');h.flush();p=subprocess.run(row[1],cwd=W,env=env,stdout=h,stderr=subprocess.STDOUT);h.write('\nexit='+str(p.returncode)+'\n')
print(name,p.returncode);sys.exit(p.returncode)
