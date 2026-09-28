*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import os,subprocess,time,json
from pathlib import Path
A=Path(__file__).parent
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform')
P='/opt/homebrew/opt/python@3.14/bin/python3.14'
env=dict(os.environ); env['PYTHONDONTWRITEBYTECODE']='1'
for k in list(env):
 if k.startswith(('LIBRATION_TEST_WORKER','LIBRATION_SHARD','LIBRATION_TEST_SHARD')): env.pop(k)
checks=[('focused',[P,'-m','unittest','packages.spine.tests.test_stranger_namespace','packages.spine.tests.test_suite_integrity','packages.spine.tests.test_tenancy_guard.CensusDetectionTest','-v']),('map',[P,'tools/archmap.py','--check']),('all-five',[P,'evals/check_landing.py','--base','77475881def7f3594806c7e94623d0ab50b100c8','--head','24438a0fbbb0a73fbee6b84e607e085f858b1b65']),('diff-check',['git','-C',str(W),'diff','--check','77475881def7f3594806c7e94623d0ab50b100c8','24438a0fbbb0a73fbee6b84e607e085f858b1b65'])]
out=[]
for name,cmd in checks:
 start=time.monotonic()
 with (A/(name+'.log')).open('w') as f:
  f.write(json.dumps({'argv':cmd,'cwd':str(W),'source':'24438a0fbbb0a73fbee6b84e607e085f858b1b65','scope':'pure/static; no namespace child, DB, Docker or probe'})+'\n'); f.flush()
  p=subprocess.run(cmd,cwd=W,env=env,stdout=f,stderr=subprocess.STDOUT)
 out.append({'name':name,'argv':cmd,'exit':p.returncode,'elapsed_seconds':time.monotonic()-start})
 print(json.dumps(out[-1]),flush=True)
(A/'check-results.json').write_text(json.dumps(out,indent=2)+'\n')
