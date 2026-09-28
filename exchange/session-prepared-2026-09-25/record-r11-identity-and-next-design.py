*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,shutil,hashlib
s=Path(__file__).parent
c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
prefix=Path('exchange/session-prepared-2026-09-25')
r=json.loads((s/'local-integration-r11-identity/result.json').read_text())
supp=s/'reassess-rides-authoring-first-failure-transcript.json'
assert hashlib.sha256(supp.read_bytes()).hexdigest()=='57d35ac93dcf0952a64042bbf1e1dfce7470b9c4038cd10de4de03b003fcd075'
files=[s/'integrate-reassess-identity-r11.py',s/'briefs/living-candidate-isolation-design-4650.md',supp,Path(__file__),*sorted((s/'local-integration-r11-identity').iterdir())]
for p in files:
    subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
d=c/'exchange/DOCKET-2026-09-26.md';label='Reviewed PR66 composed into the R11 candidate'
assert label not in d.read_text()
with d.open('a') as f:
    f.write(f'- ({t}) **{label}**. Actual three source picks retain exact non-map blobs; no merge conflict. Intermediate generated-map census failed (155/146 versus actual156/147), retained raw, then unchanged generator corrected it in separate additive commit. Final {r["head"]}, tree {r["tree"]}, clean at {r["completed"]}. Git shortstat: {r["shortstat"]}. All {r["unchanged_old_paths"]} unaffected old paths equal; final map, unit/full-R10 all-five and diff checks pass. PR67 not included; combined oracle and independent composition verdict still owed.\n')
    f.write(f'- ({t}) **PR67 original authoring error supplemented from the exact transcript**. Reviewer4651 correctly identified that the original31-file manifest had scripts/accounts but no standalone traceback. New7,065-byte supplemental receipt57d35ac9 contains exact original call/output timestamps14:44:25.742Z/14:44:39.180Z, exit1 and AssertionError13. This is retrospective extraction, not contemporaneous standalone capture or rerun; two incorrect extraction-shape attempts are disclosed. Original manifest and all earlier evidence unchanged. Reviewer was sent the precise supplemental path/hash after extraction.\n')
    f.write(f'- ({t}) **Living-candidate isolation source-only design actually dispatched to reused4650**. Whole separate brief delivered; bind immutable PR67 and intermediate R11 objects, not moving files. Define next useful computation/evidence step without ordinary-baseline side effects, hidden authority or invented complete-history/generation claims. Earlier public design/independent conditions constrain it. T0 report only, no executable drafts/imports/runtime/source/ref or held action; no source permission or capability admission inferred.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
    f.write(f'|root · PR66 local R11 composition|{t}|GPT-6 Astra xhigh(requested)|unavailable|unavailable|Three reviewed picks, exact old-path conservation, one retained stale-map failure and additive regeneration|No runtime or remote act; all holds remain|\n')
    f.write(f'|maker4650 · candidate isolation design|{t}|GPT-6 Astra high(requested/inherited)|unavailable|unavailable|One separate source-only design beyond reviewed diagnostic; no executable/source work|20 distinct children unchanged, reusing idle hand during review|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'at':t,'files':len(files),'docket_lines':len(d.read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
