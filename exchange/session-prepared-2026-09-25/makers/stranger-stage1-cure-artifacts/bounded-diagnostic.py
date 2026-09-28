*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json,hashlib
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');E=Path(__file__).parent
p=W/'packages/spine/tests/stranger_capture.py';s=p.read_text();old="        elif kind in self.COMPLETION:\n            self.finish()\n";new="        elif kind in self.COMPLETION:\n            if self.errors:\n                raise Refused('completion follows an invalid lifecycle')\n            self.finish()\n";assert s.count(old)==1;p.write_text(s.replace(old,new))
p=W/'packages/spine/tests/test_stranger.py';s=p.read_text();old="                with self.assertRaises(capture.Refused):\n                    stranger.validate_child(output, 'artifact-run')\n";new="                with self.assertRaises(capture.Refused) as refused:\n                    stranger.validate_child(output, 'artifact-run')\n                self.assertLess(len(str(refused.exception)), 10000,\n                                'completion must not recursively duplicate earlier errors')\n";assert s.count(old)==2;p.write_text(s.replace(old,new))
p=W/'tools/stranger_sources.json';v=json.loads(p.read_text());v['files']['packages/spine/tests/stranger_capture.py']=hashlib.sha256((W/'packages/spine/tests/stranger_capture.py').read_bytes()).hexdigest();p.write_text(json.dumps(v,indent=2)+'\n')
