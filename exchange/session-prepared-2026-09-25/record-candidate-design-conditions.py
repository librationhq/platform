*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,hashlib,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=s/'doors/living-candidate-isolation-DESIGN-REVIEW-4651.manifest.json';assert sha(m)=='6e3b3c1633496a4e59adeab1176d7caefd976310f348992e71e6670a4eb65c3e'
entries=json.loads(m.read_text())['artifacts'];assert len(entries)==21
report=s/'doors/living-candidate-isolation-DESIGN-REVIEW-4651.md';b=report.read_bytes();assert len(b)==18334 and sha(report)=='24e8c60f0f7c19f1af97a338bcca32f4a6b65dc78cc376af5f235ba1ed603bd6';assert hashlib.sha256(b[:16729]).hexdigest()=='f02cff285bf462791e3c801199357febc55718af334a32f963a52dd115687458'
files=[m,Path(__file__),s/'briefs/living-candidate-isolation-clarify-4650.md',s/'briefs/r11-runtime-evidence-DOOR-4645.md',s/'audit-r11-oracle-closure.py']
for e in entries:
    p=Path(e['path']);assert p.is_relative_to(s) and p.stat().st_size==e['bytes'] and sha(p)==e['sha256'];files.append(p)
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');d=c/'exchange/DOCKET-2026-09-26.md';label='Whole independent candidate-isolation CONDITIONAL preserved'
assert label not in d.read_text()
with d.open('a') as f:
    f.write(f'- ({t}) **{label}**.18,334-byte account24e8c60f/21-entry manifest6e3b3c16 read/verified/copied. Original16,729-byte report remains exact prefix and saved separately with its original18-entry manifest; later event-catalog precision is explicit. C1: non-render snapshot reads still need purpose/access-audit custody, registered render literal is not a demonstrated producer. C2: closed transaction ownership/completion/restoration outcomes. C3: finite result/refusal types, fractional inputs and known-empty versus no-reached distinction. Real approval/run_send/in-process FakeAdapter is source-attainable fictional activation, not newly run or a held-token workaround. No implementation readiness or runtime grant.\n')
    f.write(f'- ({t}) **Additive candidate-isolation clarification actually dispatched to reused4650**. Complete final review supplied after root read/hash verification. Accept C1 via the explicitly limited fictional internal engineering profile; production invocation remains blocked on separate purpose/access-audit custody. Scope preconditions are not authentication/security mechanisms. Close ordinary C2/C3 precisely without new event/token/role/floor or wider source scope. Original proposal unchanged; T0 report only, no executable draft/source/runtime/resource or held act. Root R11 oracle continues independently under its sole lease.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
    f.write(f'|door4651 · candidate design conditions|{t}|GPT-6 Astra high(requested/inherited)|unavailable|unavailable|18,334-byte complete CONDITIONAL;21 artifacts; original prefix and registered-event precision retained|No runtime/resource/source act; C1–C3 remain to close|\n')
    f.write(f'|maker4650 · candidate design clarification dispatch|{t}|GPT-6 Astra high(requested/inherited)|unavailable|unavailable|One additive exact-profile/transaction/interface clarification; fictional engineering-only proposed profile|20 distinct children unchanged; root owns fulloracle lease|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'at':t,'files':len(files),'docket_lines':len(d.read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
