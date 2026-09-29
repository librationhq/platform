*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');prefix='exchange/session-prepared-2026-09-25/'
m=s/'doors/governed-cut-b-frozen-sql-ORDINARY-4645.manifest.json';v=json.loads(m.read_text())
for x in v['artifacts']:
 b=Path(x['path']).read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
a=json.loads((s/'doors/governed-cut-b-frozen-sql-ORDINARY-4645.audit.json').read_text())
for x in a['additional_receipts']:
 b=subprocess.check_output(['git','-C',str(w),'show',x['git']+':'+x['path']]) if 'git' in x else Path(x['path']).read_bytes()
 assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
for name,key in [('MANIFEST-FINAL.json','files'),('INPUTS-FINAL.json',None)]:
 raw=json.loads((s/'makers/governed-handoff-cut-b-4650-r3'/name).read_text());raw=raw[key] if key else raw
 expected={(x['path'],x.get('git')):(x['bytes'],x['sha256']) for x in raw};actual={(x['path'],x.get('git')):(x['bytes'],x['sha256']) for x in a['checks'][name]['entries']};assert actual==expected
for p in [m,*[Path(x['path']) for x in v['artifacts']],Path(__file__)]:subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+str(p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write('- '+t+' — **Whole frozen SQL review received: CONDITIONAL SQ-1/SQ-2/SQ-3.** Root read complete17693-byte11cf1d9e account, verified report/four companions and additional inputs; nested39+147 receipts agree with the already root-verified frozen identities. SQ-1 agrees with FP-1 and includes durable invalidity classification; SQ-2 current actor predicates exceed durable invalid-reason/discovery/cancellation checks; SQ-3 numeric bound matches unchanged phone-shape scanner. Root inspected actual affected predicates and accepted ordinary same-contract corrections, without source cure/integration yet. Full SQL review completed, all runtime/admission/remaining-B qualifications retained; no resource lease.\n')
print('Whole SQL account, four companions and complete limitations preserved.')
