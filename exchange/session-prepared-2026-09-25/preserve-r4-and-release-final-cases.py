*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix='exchange/session-prepared-2026-09-25/'
def cp(p):subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+str(p.relative_to(s)),str(c)],check=True,capture_output=True)
def check(x):
 b=Path(x['path']).read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
r=s/'makers/governed-handoff-cut-b-4650-r4'
for x in json.loads((r/'MANIFEST-FINAL.json').read_text())['files']:check(x)
v=json.loads((s/'doors/governed-cut-b-rw1-cure-ORDINARY-4651.manifest.json').read_text())
for x in [v['output'],*v['inputs']]:check(x)
for x in v['git_objects']:
 b=subprocess.check_output(['git','-C',x['repository'],'show',x['object']]);assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
for p in [s/'doors/governed-cut-b-rw1-cure-ORDINARY-4651.md',s/'doors/governed-cut-b-rw1-cure-ORDINARY-4651.manifest.json',*[r/n for n in ['HANDOFF.md','MANIFEST-FINAL.json','INPUTS.json','STATIC-CHECKS.json','STATIC-CHECKS-first.json','product.patch']],s/'briefs/governed-cut-b-final-source-cases-4650.md',Path(__file__)]:cp(p)
t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/PRESUMED_RULINGS.md').open('a') as f:f.write('''\n\n## PR-96 — '''+t+''' — final finite B source coverage

- **Question:** How should the four remaining known B source gaps be made executable before product integration?
- **Assumed decision:** Release four finite additive source witnesses: structural intended-source quarantine, invalid ratifier at typed discovery, later claimed task owner plus historical known receipt after artifact-owner invalidation, and individually selectable genuine overdue page using actual30-minute policy. Existing maker writes scratch only; root integrates with independent review. No altered deadlines or policy.
- **Reasoning and evidence:** T2 fictional proof-adjacent source engineering; no real-use cliff. Root checked actual quarantine schema/folder shape, page clock and source interfaces. Whole r4 handback12697/e3d81dce and entire delta read;10 artifacts verified. Existing4645/4651 actually resumed for SQL/Python cure source review. RW1 independent5029/51737e32 report read and identities verified: bounded source SAFE only.
- **Reversal cost:** New appended test methods/helpers only in existing16-path ceiling, preserve71 method ASTs and full21413 prefix. No runtime lease or product/guard/permission/scanner/policy change. Long elapsed test remains a separate finite execution obligation.
- **Undo path:** Reviewed additive revert only; preserve original proposals and reports. Actual runtime and remaining C/admission/real-use obligations remain. General continuation grants no held verifier/percard/PR63/PR76/token/register/external/founder authority.
''')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write('- '+t+' — **Frozen r4 and RW1 cure signature preserved.** Root whole-read12697-byte r4 handback/e3d81dce and20155-byte delta;10 artifacts verified. Full6-path product patch saved, not applied. RW1 bounded ordinary source SAFE5029/51737e32 closes fixture defect only; current21413 remains unrun. Existing4645/4651 actually resumed for bounded SQL/Python source cure reviews, no new children/resources. PR96 final four source cases recorded before dispatch. Evidence checkpoint script failed on paired trailing-space/EOF diagnostics for one original unified-diff context line; no checkpoint commit occurred, source unchanged.\n')
print('r4/RW1 preserved; PR96 written before source-only dispatch.')
