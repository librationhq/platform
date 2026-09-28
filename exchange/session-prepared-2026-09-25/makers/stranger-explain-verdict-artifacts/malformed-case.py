*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json,hashlib
E=Path(__file__).parent;W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
p=W/'packages/spine/tests/stranger_capture.py';s=p.read_text();old="if re.match(r'(?:GREEN|RED|UNUSABLE)\\b', line.lstrip())]";new="if re.match(r'(?:GREEN|RED|UNUSABLE)\\b', line.lstrip(), re.IGNORECASE)]";assert s.count(old)==1;p.write_text(s.replace(old,new))
old="               (green + 'RED broken conclusion\\n', 0)]";new="               (green + 'RED broken conclusion\\n', 0),\n               (green + 'red [timestamp]: malformed case\\n', 0)]"
for p in (W/'packages/spine/tests/test_stranger.py',E/'additive-tests.txt'):
 s=p.read_text();assert s.count(old)==1;p.write_text(s.replace(old,new))
p=W/'tools/stranger_sources.json';v=json.loads(p.read_bytes());v['files']['packages/spine/tests/stranger_capture.py']=hashlib.sha256((W/'packages/spine/tests/stranger_capture.py').read_bytes()).hexdigest();p.write_text(json.dumps(v,indent=2)+'\n')
