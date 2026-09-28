*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,hashlib
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix='exchange/session-prepared-2026-09-25/'
p=s/'doors/governed-handoff-GUARD-DESIGN-4651.manifest.json';m=json.loads(p.read_text())
for r in [m['report'],*m['inputs_by_path'].values()]:
 b=Path(r['path']).read_bytes();assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256']
for r in m['git_sources']:
 b=subprocess.check_output(['git','-C',r['repository'],'show',r['ref']+':'+r['path']]);assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256']
b=(s/'makers/governed-handoff-cut-b-4650-r2/GUARD-DESIGN.md').read_bytes()
for r in m['design_prefixes']:assert hashlib.sha256(b[:r['bytes']]).hexdigest()==r['sha256']
for f in [p,Path(m['report']['path']),s/'governed-cure-checkpoint-result.json',Path(__file__)]:
 subprocess.run(['python3',str(s/'copy-report.py'),str(f),prefix+str(f.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
 f.write('- '+t+' — **Blocked schema design independently conditional; exact corrections dispatched.** Whole15,050-byte independent review d0785044 read; report/6 file inputs/4 immutable source inputs/4 design prefixes verified. Structural SQL versus trusted external observation boundary and native xid8 proposal are coherent but untested. C1 requires deterministic uncertainty/absorption and truthful missing-lookup evidence; C2 requires complete source/proof/revision/mirror mapping and non-null discovery origin. Root accepts the explicit simulated trust limit, not fullSEC5/AC4 or forged-credential protection; no executable correction released. Maker4650 is drafting a separate immutable transition correction; existing4651 separately reviews the31-line stock receipt witness as ordinary reviewer. Root corrects its earlier private message: contract line53 contains13 closed operation names, not14. Reviewer disclosed read-only public documentation access despite no-network brief; preserved as a scope error, no further access.\n')
 f.write('- '+t+' — **Receipt and blocked-draft checkpoint actually committed.** Local b4db9e96cdac888ede1fcf606f3761c386b2548e/tree2d73807cdb85f986f7660849beb7586b9f19052c; Git108 files changed/11105 insertions, clean after commit. Ten exact whitespace diagnostics remain only in six hash-bound raw draft/evidence copies; all other staged paths passed. No schema integration, fulloracle, capability/status or external landing follows.\n')
print(json.dumps({'at':t,'verified_report':1,'file_inputs':len(m['inputs_by_path']),'git_inputs':len(m['git_sources']),'prefixes':len(m['design_prefixes'])}))
