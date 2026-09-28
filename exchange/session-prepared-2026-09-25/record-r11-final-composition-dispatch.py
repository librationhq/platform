*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
r=json.loads((s/'local-integration-r11-rides/result.json').read_text());a=json.loads((s/'local-integration-r11-ancestry-proof.json').read_text());der=json.loads((s/'r11-oracle-wrapper-derivation.json').read_text())
files=[s/'prepare-r11-composition-review.py',s/'briefs/local-integration-r11-COMPOSITION-4645.md',s/'local-integration-inventory-r11.json',s/'local-integration-r11-ancestry-proof.json',s/'local-integration-r11-head.txt',s/'run-reviewed-integration-r11.py',s/'r11-oracle-wrapper-derivation.json',Path(__file__),*sorted((s/'local-integration-r11-rides').iterdir())]
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');d=c/'exchange/DOCKET-2026-09-26.md';label='Reviewed PR67 composed into final R11 candidate'
assert label not in d.read_text()
with d.open('a') as f:
    f.write(f'- ({t}) **{label}**. Actual two source picks preserve exact non-map blobs; no conflict. Intermediate map census again stale; raw failure retained and unchanged generator corrected it in separate additive commit. Final {r["head"]}, tree {r["tree"]}, clean at {r["completed"]}. PR67 git shortstat: {r["shortstat"]}. Combined R10-to-R11 git shortstat: {a["shortstat"]};{a["total_units"]} inventory units,{a["source_pick_count"]} distinct source picks,{a["commits_over_recorded_origin"]} ancestor commits over recorded origin. Root exact whole-diff/blob proofs for {len(a["nonmap_whole_diff_and_end_blob_proofs"])} non-map source-path pairs; old168 testpaths/126 migrations conserved. Independent combined verdict and fresh runtime still owed.\n')
    f.write(f'- ({t}) **R11 independent source-composition review actually dispatched to reused4645**. Complete frozen-source brief delivered with three whole unit reviews, nine picks and all composition receipts. Read-only Git/hash/map/all-five checks, no runtime/resource/source/ref or held action. Original checker failures and runtime qualifiers remain part of the acceptance boundary; no combined approval inferred before handback.\n')
    f.write(f'- ({t}) **R11 fulloracle wrapper prepared only**. Exact source {r["head"]}; wrapper {der["derived_sha256"]} differs from whole-read R10 mechanism only by r10-to-r11 labels and source pin. No release receipt and no invocation/resource lease yet. Prior350ms observer/cooperative reservation/descendant and host-loss limitations retained.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
    f.write(f'|root/door4645 · final R11 composition dispatch|{t}|GPT-6 Astra xhigh/high(requested/inherited)|unavailable|unavailable|Root integrated approved PR67, retained map failure and generated exact conservation inventory; source-only independent review actually dispatched|20 distinct children unchanged; fresh oracle prepared, not invoked|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'at':t,'files':len(files),'docket_lines':len(d.read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
