*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,hashlib
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix='exchange/session-prepared-2026-09-25/'
p=s/'doors/governed-fake-CORRECTION-4651.manifest.json';m=json.loads(p.read_text())
for r in [m['report'],*m['artifacts'],*m['inputs']]:
 b=Path(r['path']).read_bytes();assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256']
for src in [p,Path(m['report']['path']),*[Path(r['path']) for r in m['artifacts']],s/'governed-receipt-checkpoint-result.json',Path(__file__)]:
 subprocess.run(['python3',str(s/'copy-report.py'),str(src),prefix+str(src.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
 f.write('- '+t+' — **Receipt checkpoint committed; independent correction review complete.** Actual local records54c9d530cb323fd3cf6842db92c3edb429b191b2/tree d03ed6d465693824e16ddbaa49094496daadbed3, Git90 files changed/4682 insertions, clean after commit. Whole5340-byte correction review cc85b959 read and31 report/artifact/input identities verified. Reviewer independently found two constructor substitutions only, all46 assertion ASTs exact, nine tree-equal reconstruction pairs and all prior refs retained; final ownership1PASS1.029s and all-fivePASS with both process groups closed. Original10+13 behavioral review, all failures and bounded limits remain. This closes only the two ordinary integration corrections. Distinct bypass handback and incomplete Cut-B schema review remain pending; no overall unit/admission/external claim.\n')
print(json.dumps({'copied_review_bytes':m['report']['bytes'],'identities_verified':31,'at':t}))
