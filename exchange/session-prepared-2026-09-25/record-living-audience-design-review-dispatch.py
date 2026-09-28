*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import hashlib,json,subprocess,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=s/'doors/living-audience-DESIGN-4651-artifacts/manifest.json';assert sha(m)=='30d71d66be9a004800fa0053eaacc694979bba89ec00beaf1ea075c229966a02'
rows=json.loads(m.read_text());assert len(rows)==8
u=s/'root-usage-20260928-175955.json';files=[m,u,Path(__file__),s/'briefs/living-audience-design-review-4645.md']
for e in rows:
 p=Path(e['path']);assert p.is_relative_to(s) and p.stat().st_size==e['bytes'] and sha(p)==e['sha256'];files.append(p)
d=c/'exchange/DOCKET-2026-09-26.md';label='Whole living-audience public-contract design preserved';assert label not in d.read_text()
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
us=json.loads(u.read_text());x=us['info']['total_token_usage']
with d.open('a') as f:
 f.write(f'- ({t}) **{label}**.29451-byte complete account8entries read/hash-verified/copied, including original28861-byte account and append-only control-index precision. Source shows existing assessment seals snapshots consumed by approval/console/dispatch, current graph and unsealed impact window; signed hold path distinguished. Proposed firstunit is pure explicit identity-set diagnostics only, with no writes, authorization, accepted revision or G-A14-a completion. Full sequence requires isolated candidate evidence, baseline/window, ratification, active revision and held dispatch boundary. B2/B5/SEC7 distinct; mixed-direction/denominator interpretation not enacted. No source or runtime; W2 clean.\n')
 f.write(f'- ({t}) **Independent living-audience design review actually dispatched to reused4645**. Different nonbuilder challenges useful separability and exact pure-core semantics, public law/source claims and negative controls. No executable authoring/runtime, policy ruling, source permission or status proposal. PR63 explicit two-file question and every older hold unchanged.\n')
 f.write(f"- ({t}) **Cumulative root usage measured during bounded design work**. Actual event{us['timestamp']}; input{x['input_tokens']},cachedinput{x['cached_input_tokens']},output{x['output_tokens']},reasoning subset{x['reasoning_output_tokens']},reportedtotal{x['total_tokens']}. Subsets not added again; combined dollars/child usage unavailable.20distinct children reused; no new runtime after completed R10.\n")
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
 f.write(f'|4651 · complete living-audience design|{t}|GPT-6 Astra high(requested)|unavailable|unavailable|29451bytes8entries; original report plus appended precision preserved; pure diagnostic proposal only|20distinct children unchanged; no source/runtime|\n')
 f.write(f'|4645 · independent living-audience design review dispatch|{t}|GPT-6 Astra high(requested)|unavailable|unavailable|Bounded source/design challenge of useful separation and policy semantics|20distinct children unchanged; no executable authorship|\n')
 f.write(f"|root · cumulative observed usage during design|{t};event{us['timestamp']}|GPT-6 Astra xhigh(requested)|{x['input_tokens']} input/{x['cached_input_tokens']} cached/{x['output_tokens']} output|dollars unavailable|reasoning subset{x['reasoning_output_tokens']};reportedtotal{x['total_tokens']}|Nonadditive cumulative figure;20distinct children|\n")
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'recorded':t,'copies':len(files),'docket_lines':len(d.read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
