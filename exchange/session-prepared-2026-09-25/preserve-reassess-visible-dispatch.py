*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import hashlib,json,subprocess,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
files=[p for p in (s/'reassess-visible-root').iterdir() if p.is_file()]+[s/'author-reassess-visible-witness.py',s/'cure-reassess-visible.py',s/'makers/reassess-visible-MAKER-root.md',s/'briefs/reassess-visible-DOOR-4645.md',Path(__file__)]
manifest=s/'reassess-visible-root-manifest.json';assert not manifest.exists()
manifest.write_text(json.dumps({'artifacts':[{'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]},indent=2)+'\n')
for p in [*files,manifest]:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');d=c/'exchange/DOCKET-2026-09-26.md';label='PR68 pure regression RED then correction GREEN preserved'
assert label not in d.read_text()
result=json.loads((s/'reassess-visible-root/result.json').read_text())
with d.open('a') as f:
    f.write(f'- ({t}) **{label}**. Witness d6538121 precedes root cure ee39139f/tree719949f6 from exact failedR11 b7f67b8a. New helper regressions give8failed subtests plus unchanged static guard,5methods0.201s; actual product accepted four invisible-only inputs per helper. Minimal existing-predicate cure then13methods0.197s pass, map/allfive/diff clean. Exact numstat saved:map2/1,reassess3/2,newtest73/0;1477other incumbent paths unchanged. No DB/resource or fullsuitegreen claim. Source/test commits, whole maker report and raw logs/manifests copied with disclosures.\n')
    f.write(f'- ({t}) **PR68 concrete nonbuilder review actually dispatched to reused4645**. Complete frozen-source brief delivered; source/spec first, pure finite controls only, no DB/Docker/provider/fulloracle lease. Review includes exact spelling, Unicode refusals, original red distinction and unchanged incumbents. Root authored source and cannot sign it. No new agents; all held actions remain.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'|root/door4645 · visible identity cure and review dispatch|{t}|GPT-6 Astra xhigh/high(requested/inherited)|unavailable|unavailable|Witness-first8subtest+1guard RED;13puremethods GREEN; independent review pending|Root3-line product change, no unnecessary maker delegation;20distinctchildren unchanged|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'at':t,'files':len(files)+1,'manifest_sha256':hashlib.sha256(manifest.read_bytes()).hexdigest(),'docket_lines':len(d.read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
