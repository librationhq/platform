*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json,hashlib,subprocess,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
r=s/'doors/stranger-stage2-cure-DOOR-4645.md';assert r.stat().st_size==16222 and hashlib.sha256(r.read_bytes()).hexdigest()=='bd17ff6cc906f4ec3f3e71b9aff398cd2abf941e5d217883b691993215763ffd'
m=s/'doors/stranger-stage2-cure-DOOR-4645-artifacts/manifest.json';assert hashlib.sha256(m.read_bytes()).hexdigest()=='bb1d03003752975861edc93dc2a4e2ac3205aae1e2ecfb7eb549e4870abb4dcd';rows=json.loads(m.read_text());assert len(rows)==21;files=[r,m]
for e in rows:
 p=Path(e['path']);assert p.stat().st_size==e['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==e['sha256'];files.append(p)
files += [s/'briefs/r9-runtime-evidence-DOOR-4645.md',s/'record-pr56-ordinary.py']
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write(f'- ({t}) **PR56 sameordinary whole boundedSAFE read/accepted/preserved**. Exactb9a4,16222byteaccount21companionsverified/copied. Own56/85.347s,map/allfive/diff0, sixoriginalmodels/fourCLI/16helpervectors expected; source-firsthonored,1469oldpaths15oldfunctions/wholeprefixes14bindings/30makerartifacts conserved. Root19+7bypass separate andcomplete; originalb020 refusalunchanged. No backend/redactionauthenticity/fullceremony/admission/remoteact. W3released. Focused independentR9 original-runtime-evidence briefprepared, no newruntime requested anddispatchnotyetclaimed.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'|4645 · PR56 complete ordinaryhandback|{t}|GPT-6 Astra high(requested)|unavailable|unavailable|16222bytes21companions;56/85.347s;6models4CLI16vectors|20distinctchildren unchanged; boundedSAFE only|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md');print(json.dumps({'recorded':t,'whole_copies':len(files),'docket_lines':len((c/'exchange/DOCKET-2026-09-26.md').read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
