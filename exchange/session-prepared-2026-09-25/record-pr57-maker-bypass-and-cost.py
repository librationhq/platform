*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json,hashlib,subprocess,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
r=s/'makers/stranger-namespace-CURE-4651.md';assert r.stat().st_size==14851 and hashlib.sha256(r.read_bytes()).hexdigest()=='630c902aadc169fe1695e20aca3e738146b71456ad91fe314ebe285aec937b0c'
m=s/'makers/stranger-namespace-CURE-4651-artifacts/manifest.json';assert hashlib.sha256(m.read_bytes()).hexdigest()=='e84aa8ade5fbb1b5aad8dd08e62254f89e53434fafb812bf21e02f65cf307b41'
rows=json.loads(m.read_text());assert len(rows)==48;files=[r,m]
for e in rows:
 p=Path(e['path']);assert p.is_relative_to(s) and p.stat().st_size==e['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==e['sha256'];files.append(p)
own=[s/'doors'/x for x in ['stranger-namespace-cure-BYPASS-root.md','stranger-namespace-cure-bypass-root.py','stranger-namespace-cure-bypass-root.log','stranger-namespace-cure-bypass-root-observations.json','stranger-namespace-held-bypass-root.py','stranger-namespace-held-bypass-root.log','stranger-namespace-held-bypass-root-observations.json','stranger-namespace-cure-audit-root.py','stranger-namespace-cure-audit-root-r2.py','stranger-namespace-cure-audit-root.json']]
om=s/'doors/stranger-namespace-cure-BYPASS-root-manifest.json';assert not om.exists();om.write_text(json.dumps([{'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in own],indent=2)+'\n')
files+=own+[om,s/'root-usage-20260928-1522.json',s/'delivery-condition-public-search-root.txt',Path(__file__)]
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
 f.write(f'- ({t}) **PR57 whole maker and independent root bypass preserved**. Exact452bc9;14851-byte maker and48 companions verified/copied. Maker22/27.983s final pure/static, original24438/intermediate3c87 reds retained. Root unchanged27-case re-drive plus38 new determinate held/helper/ACK probes all match, one exploratory opaque-prefix acceptance explicitly correlation-only. Root independent491+/23- three-path conservation and14 bindings pass; initial overstrong whole-test-prefix audit failed, preserved and corrected separately to exact old prefix/tail/function/class conservation. Bounded source SAFE only; same ordinary still pending, no actual runtime/admission.\n')
 f.write(f'- ({t}) **Concrete namespace qualification controller preparation actually dispatched**. Reused4651 directed scratch-only unexecuted six-case controller/plan, no frozen source edits or Docker/image probe. Exact typed prefix parsing required before correlation helper; recorded image evidence only short78387bc3881b, future separately released inspect must resolve/retain full immutable local ID without pull. Current4650 DB lease remains exclusive; no PhaseB release.\n')
 f.write(f'- ({t}) **AC3 admitted-source dependency exposed**. Root broader allowed Markdown search retained133 matches, no twelve-condition enumeration found; sealed/founder lanes/vault/sheets/ANSWERS/DOSSIER excluded. Asked user asynchronously for approved public enumeration/path; no permission to open prohibited sources inferred. PR58 narrow receipt work continues, full floor remains owed.\n')
u=json.loads((s/'root-usage-20260928-1522.json').read_text());v=u['info']['total_token_usage']
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
 f.write(f'|4651 · PR57 whole maker and scratch controller follow-up|{t}|GPT-6 Astra high(requested)|unavailable|unavailable|14851bytes48companions;22/27.983s; no runtime|20distinct children unchanged|\n')
 f.write(f'|root · PR57 bypass and usage|{t}|GPT-6 Astra xhigh(requested)|{v["input_tokens"]}input;{v["cached_input_tokens"]}cached|{v["output_tokens"]}output;{v["reasoning_output_tokens"]}reasoning included|token_count timestamp {u["timestamp"]};27+38 determinate probes,1 exploratory; source conservation|20distinct children unchanged; cumulative cached input not unique text; child/$ total unavailable|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'recorded':t,'whole_copies':len(files),'docket_lines':len((c/'exchange/DOCKET-2026-09-26.md').read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
