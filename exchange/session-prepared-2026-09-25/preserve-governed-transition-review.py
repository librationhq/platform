*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,subprocess
s=Path(__file__).parent
c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
p=s/'doors/governed-handoff-TRANSITION-DOOR-4651.manifest.json'
m=json.loads(p.read_text())
assert hashlib.sha256(p.read_bytes()).hexdigest()=='9dab819a064ab91440710a5287b10bf7e95782f8013cbd2b6c0826f3fea45104'
for r in [m['report'],*m['inputs_by_path'].values()]:
    b=Path(r['path']).read_bytes()
    if r['path'].endswith('/TRANSITION-CORRECTION.md'):
        b=b[:r['bytes']]
    assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256'],r['path']
for f in [p,Path(m['report']['path']),Path(__file__)]:
    subprocess.run(['python3',str(s/'copy-report.py'),str(f),'exchange/session-prepared-2026-09-25/'+str(f.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
    f.write('- '+t+' — **Whole transition review conditional R1 preserved.** Root read13388-byte account6a225d63 and verified report plus six inputs, with the subsequently extended correction checked against its exact26936-byte reviewed prefix. C1/C2 substantially resolve; recoverable not_seen settlement must use pending, not cancelled, and distinguish proven-settled from never-claimed pending. Maker appended12761 bytes with a structural settlement tuple, preserving history; root read it whole and found its later lease_claimed label inconsistent with the review. Terse correction dispatched: initial generation0 uses lease_claimed; settled prior generation uses lease_reclaimed at g+1; settlement itself only recovery_completed. Existing4651 rechecks the append and awaits final identity. No executable release, new agent, runtime or broader admission.\n')
print(json.dumps({'at':t,'report_and_inputs_verified':7,'correction_prefix_bytes':26936}))
