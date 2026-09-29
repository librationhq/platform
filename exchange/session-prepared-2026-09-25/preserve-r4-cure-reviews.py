*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix='exchange/session-prepared-2026-09-25/'
def cp(p):subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+str(p.relative_to(s)),str(c)],check=True,capture_output=True)
def check(x):
 b=Path(x['path']).read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
p=s/'doors/governed-cut-b-r4-producer-cure-ORDINARY-4651.manifest.json';m=json.loads(p.read_text())
for x in [m['output'],*m['inputs'],*m['unchanged_candidates'],*m['package_identity_receipts']]:check(x)
for x in [p,Path(m['output']['path'])]:cp(x)
p=s/'doors/governed-cut-b-r4-sql-cure-ORDINARY-4645.manifest.json';m=json.loads(p.read_text())
for x in m['artifacts']:check(x);cp(Path(x['path']))
cp(p);cp(Path(__file__));cp(s/'source-review-cures-checkpoint-result.json')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write('- '+datetime.now(timezone.utc).isoformat()+' — **Both r4 cure reviews received whole and preserved.** Root read complete producer8249/3f584fd6 and SQL11808/910146f8 reports; manifests and all bound outputs verified. FP1/SQ1/2/3 bounded source SAFE only. Root separately verified all148 r4 input receipts, including exact2149-byte PR94 section inside later ledger. Reviewer original audit failure on one extra boundary LF and separate corrected audit preserved. No runtime or full B/admission signature. C776240e0/tree7354606a checkpoint was50files11240insertions clean; W221413 still source tests only. Product full patch applies cleanly without mutation. Existing4650 prepares final four source cases; no new resource/child or remote act.\n')
print('Whole independent cure reviews preserved; runtime remains pending.')
