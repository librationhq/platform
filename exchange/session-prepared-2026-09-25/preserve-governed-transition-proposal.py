*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, subprocess
s=Path(__file__).parent
c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
d=s/'makers/governed-handoff-cut-b-4650-r2'
identity=json.loads((d/'transition-correction-final-identity.json').read_text())
b=Path(identity['path']).read_bytes()
assert len(b)==identity['bytes'] and hashlib.sha256(b).hexdigest()==identity['sha256']
prior=identity['preserved_first_draft_prefix']
assert hashlib.sha256(b[:prior['bytes']]).hexdigest()==prior['sha256']
inputs=json.loads((d/'transition-correction-inputs.json').read_text())
for r in inputs:
    data=Path(r['path']).read_bytes()
    assert len(data)==r['bytes'] and hashlib.sha256(data).hexdigest()==r['sha256']
files=[d/n for n in ['TRANSITION-CORRECTION.md','transition-correction-identity.json','transition-correction-final-identity.json','transition-correction-inputs.json']]+[Path(__file__)]
for f in files:
    subprocess.run(['python3',str(s/'copy-report.py'),str(f),'exchange/session-prepared-2026-09-25/'+str(f.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
    f.write('- '+t+' — **C1/C2 correction delivered and independently re-dispatched.** Root read whole26936-byte e768ae93 proposal and verified three inputs plus preserved23702-byte prefix. U0–U8 and S1–S5 now specify observation provenance, absorption, restoration and ordered proofs; proposed origin_corrected/seam_restored make13 existing operations15, and four private DB-generated episode UUID slots reserve restart-stable identity only. These remain proposals, no executable release. Existing4651 independently rechecks; root specifically flagged recoverable S4b cancel/settle wording against terminal cancelled=never calls. Original guard design and v1 directory remain frozen; no runtime/resource acquisition or new agent.\n')
print(json.dumps({'at':t,'proposal_bytes':len(b),'inputs_verified':len(inputs),'prefix_verified':True,'copied':len(files)}))
