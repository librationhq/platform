*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json,hashlib,subprocess,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=s/'doors/living-audience-DESIGN-REVIEW-4645-artifacts/manifest.json';assert sha(m)=='6b22f0485eb61d92c6eaf7414863b39f37a4883a3aee0f0faa70dc3625918d3a'
rows=json.loads(m.read_text());assert len(rows)==2;files=[m,Path(__file__),s/'briefs/living-audience-design-r2-4651.md']
for e in rows:
 p=Path(e['path']);assert p.is_relative_to(s) and p.stat().st_size==e['bytes'] and sha(p)==e['sha256'];files.append(p)
d=c/'exchange/DOCKET-2026-09-26.md';label='Whole independent living-audience design CONDITIONAL preserved';assert label not in d.read_text()
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
with d.open('a') as f:
 f.write(f'- ({t}) **{label}**.20450-byte whole account2entries read/hash-verified/copied. Eight maker artifacts/21source identities/two additional source receipts verified by nonbuilder; snapshot-sideeffects and signed-hold distinction confirmed. Useful separable A remains notsource-ready: exact arithmetic/unknown results without newgrossfloor; cumulative accounting versus current obligations/withdrawal; typed context/identity/completeness; versioned immutable input view; confidentiality-safe errors/results. Historical prefix-check EOF and corrected bounded compare preserved; no code/runtime or status assertion. W3/W4 unchanged clean, no resources.\n')
 f.write(f'- ({t}) **Living-audience A-only design clarification actually dispatched to reused4651**. Complete independent five-condition review supplied; standalone exact field/result/finite-case tables requested with previous accounts untouched. No architecture expansion, new floor, executable authoring, runtime, source permission, token workaround or admission. All previous holds remain.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
 f.write(f'|4645 · complete independent living-audience design review|{t}|GPT-6 Astra high(requested)|unavailable|unavailable|20450bytes2entries;8artifacts21source identities2direct receipts; CONDITIONAL five corrections|20distinct children unchanged; no runtime/source|\n')
 f.write(f'|4651 · living-audience A-only design r2 dispatch|{t}|GPT-6 Astra high(requested)|unavailable|unavailable|Exact field/result/finite-case specification under five design conditions|20distinct children unchanged; no source grant or newfloor|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'recorded':t,'copies':len(files),'docket_lines':len(d.read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
