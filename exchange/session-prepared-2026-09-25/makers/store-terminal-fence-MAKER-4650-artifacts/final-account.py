*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import collections
import hashlib
import json
from pathlib import Path
import re
import socket
import subprocess

A=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/store-terminal-fence-MAKER-4650-artifacts')
repo=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform')
records={};volumes=set();containers=set();runs={}
for path in sorted(A.glob('*.log')):
    raw=path.read_text()
    observations=[]
    for line in raw.splitlines():
        for kind in ('STORE_WITNESS','STORE_RACE','STORE_API','STORE_UPGRADE_LOCK','STORE_UPGRADE','STORE_CATALOGUE','STORE_TOUCH'):
            if kind+' {' in line:
                observations.append({'kind':kind,**json.loads(line.split(kind+' ',1)[1])})
                break
        if line.startswith('RESOURCE_ACQUIRED '):
            data=json.loads(line.removeprefix('RESOURCE_ACQUIRED '))
            assert data['container']=='spine-intake-test-pg-4650'
            containers.add(data['id']);volumes.update(data['volumes'])
    if observations: records[path.name]=observations
    stats=re.findall(r'Ran (\d+) tests? in ([0-9.]+)s',raw)
    if stats:
        runs[path.name]={'tests':int(stats[-1][0]),'seconds':float(stats[-1][1]),
            'result':'OK' if '\nOK\n' in raw else re.findall(r'^FAILED.*$',raw,re.M)[-1],
            'observations':dict(collections.Counter(o['kind'] for o in observations))}
final=(A/'final-targeted.log').read_text()
assert '\nOK\n' in final, 'not a complete green final run'
assert final.rstrip().endswith('"all_absent": true}'), 'no final closure'
modules=collections.Counter(re.findall(r'^test_\S+ \((packages\.spine\.tests\.[^.]+)\.',final,re.M))
rows=[]
for kind,names in [('container',['spine-intake-test-pg-4650',*sorted(containers)]),('volume',sorted(volumes))]:
    for name in names:
        cmd=['docker']+(['volume'] if kind=='volume' else [])+['inspect',name]
        result=subprocess.run(cmd,text=True,capture_output=True,timeout=20)
        assert result.returncode!=0 and ('no such' in result.stderr.lower()),result.stdout+result.stderr
        rows.append({'kind':kind,'name':name,'exit':result.returncode,'stdout':result.stdout,'stderr':result.stderr})
with socket.socket() as s:s.bind(('127.0.0.1',10151))
(A/'final-resource-closure.json').write_text(json.dumps({'port_bind_free':10151,'container_ids':len(containers),
    'volumes':len(volumes),'all_absent':True,'inspections':rows},indent=2)+'\n')
(A/'run-observations.json').write_text(json.dumps(records,indent=2)+'\n')
(A/'run-summary.json').write_text(json.dumps({'runs':runs,'final_modules':dict(modules)},indent=2)+'\n')
print(json.dumps({'runs':runs,'final_modules':dict(modules),'resources':{'containers':len(containers),'volumes':len(volumes),'all_absent':True}},indent=2))
