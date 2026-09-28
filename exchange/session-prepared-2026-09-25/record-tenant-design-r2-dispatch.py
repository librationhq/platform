*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json,hashlib,subprocess,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
m=s/'makers/tenant-head-proof-DESIGN-CURE-4650-artifacts/manifest.json';assert hashlib.sha256(m.read_bytes()).hexdigest()=='ba1457f281fc1a0ce5d6d2169b84f32582b2c3daf581bf688f8275a7836af1c1'
rows=json.loads(m.read_text())['entries'];assert len(rows)==10;files=[m]
for e in rows:
 p=Path(e['path']);assert p.is_relative_to(s) and p.stat().st_size==e['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==e['sha256'];files.append(p)
files.extend([s/'briefs/tenant-head-proof-DESIGN-CURE-REVIEW-4651.md',Path(__file__)])
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write(f'- ({t}) **Whole tenant-head r2 design preserved and same independent reviewer actually redispatched**.18198-byte complete account and ten entries read/hash-verified/copied; original design/review retained. Immutable pre-signer CA custody, original query nonce plus response imprint, post-callback connection checks, and uncertain commit acknowledgement are explicit; strict v1 raw syntax and legacy candidate fallback distinguished.139 conserved source objects/14 bindings/six IDs claimed against exactR10, source-only review4651 dispatched to verify. No implementation, runtime or admission.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
 f.write(f'|4650 · complete tenant-head r2 design|{t}|GPT-6 Astra high(requested)|unavailable|unavailable|18198bytes10entries;139 source objects compared; no runtime/source changes|20distinct children unchanged|\n')
 f.write(f'|4651 · tenant-head r2 independent review dispatch|{t}|GPT-6 Astra high(requested)|unavailable|unavailable|Complete revised design and original review; exact R10 source-only check|No implementation/runtime lease|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'recorded':t,'copies':len(files),'docket_lines':len((c/'exchange/DOCKET-2026-09-26.md').read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
