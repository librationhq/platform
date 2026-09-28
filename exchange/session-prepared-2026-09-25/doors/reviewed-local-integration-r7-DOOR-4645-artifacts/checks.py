*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,os,json,time
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform');A=Path(__file__).parent
H='dedb9b2348e1ca6d21e257206b641fc69df990c0';B='ac26388c7d8173a6d0942dbbfb351a58ace913b3'
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env.pop('SPINE_TEST_WORKER',None);env.pop('SPINE_WORKER',None)
commands=[('source-contract',['python3','-c','from tools.stranger import check_source; c=check_source(); print("actual check_source accepted", len(c["files"]), "files", len(c["required_ids"]), "selectors")']),('map',['python3','tools/archmap.py','--check']),('all-five',['python3','evals/check_landing.py','--base',B,'--head',H]),('diff',['git','-C',str(W),'diff','--check',B,H]),('focused',['python3','-m','unittest','-v','packages.spine.tests.test_stranger','packages.spine.tests.test_suite_integrity','packages.spine.tests.test_tenancy_guard.CensusDetectionTest'])]
records=[]
for name,cmd in commands:
 start=time.monotonic()
 with (A/(name+'.log')).open('wb') as f:r=subprocess.run(cmd,cwd=W,env=env,stdout=f,stderr=subprocess.STDOUT)
 records.append(dict(name=name,argv=cmd,cwd=str(W),returncode=r.returncode,seconds=time.monotonic()-start,env_overrides={'PYTHONDONTWRITEBYTECODE':'1','SPINE_TEST_WORKER':None,'SPINE_WORKER':None}))
 (A/'checks-result.json').write_text(json.dumps(records,indent=2)+'\n')
 print(name,r.returncode,records[-1]['seconds'],flush=True)
assert all(x['returncode']==0 for x in records)
