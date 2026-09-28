*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import os,sys,subprocess,time,json
A=Path(__file__).parent
W='~/.codex/worktrees/records-part14/Libration AI Platform'
H='b9a4a9ef339b8dca8b0e3811060ab90e276b5d8d'
assert subprocess.check_output(['git','-C',W,'rev-parse','HEAD'],text=True).strip()==H
assert not subprocess.check_output(['git','-C',W,'status','--porcelain=v1'],text=True)
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
for key in ('SPINE_TEST_WORKER','SPINE_WORKER','SPINE_SHARD_INDEX','SPINE_SHARDS'):
    env.pop(key,None)
commands={
'focused':[sys.executable,'-m','unittest','packages.spine.tests.test_stranger_ceremony','packages.spine.tests.test_stranger','packages.spine.tests.test_suite_integrity','packages.spine.tests.test_tenancy_guard.CensusDetectionTest','-v'],
'map':[sys.executable,'tools/archmap.py','--check'],
'all-five':[sys.executable,'evals/check_landing.py','--base','b0208d8bd7ca400d7a0b82512598effb931a0d4f','--head',H],
'diff-check':['git','-C',W,'diff','--check','b0208d8bd7ca400d7a0b82512598effb931a0d4f',H]}
results=[]
for name,argv in commands.items():
    start=time.monotonic()
    with (A/(name+'.log')).open('x') as out:
        out.write(json.dumps({'argv':argv,'cwd':W,'source':H,'worker':'unset','scope':'synthetic/static only; no DB/Docker/TSA'})+'\n');out.flush()
        p=subprocess.run(argv,cwd=W,env=env,stdout=out,stderr=subprocess.STDOUT)
    row={'name':name,'argv':argv,'exit':p.returncode,'elapsed_seconds':time.monotonic()-start};results.append(row);print(json.dumps(row),flush=True)
    if p.returncode:break
(A/'check-results.json').write_text(json.dumps(results,indent=2)+'\n')
