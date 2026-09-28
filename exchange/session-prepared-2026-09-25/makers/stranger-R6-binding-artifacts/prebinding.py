*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import sys,json,hashlib,subprocess,traceback
sys.dont_write_bytecode=True
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');E=Path(__file__).parent;sys.path.insert(0,str(W))
from tools import stranger
b=(W/'tools/stranger_sources.json').read_bytes();(E/'prebinding-stranger_sources.json').write_bytes(b)
rows=[]
for name,expected in json.loads(b)['files'].items():
 actual=hashlib.sha256((W/name).read_bytes()).hexdigest();rows.append({'path':name,'expected':expected,'actual':actual,'matches':expected==actual})
(E/'prebinding-14-hashes.json').write_text(json.dumps(rows,indent=2)+'\n')
assert [r['path'] for r in rows if not r['matches']]==['packages/spine/tests/test_journey_3_recipient_guided.py','packages/spine/tests/test_living_loop.py']
print('source:',subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD'],text=True).strip(),flush=True)
print('argv: python3 prebinding.py; PYTHONDONTWRITEBYTECODE=1; source-only check_source, no fixture load or runtime',flush=True)
stranger.check_source()
raise AssertionError('stale source contract unexpectedly accepted')
