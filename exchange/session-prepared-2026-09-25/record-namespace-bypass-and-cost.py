*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,hashlib,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
files=[s/'doors'/x for x in ['stranger-namespace-BYPASS-root.md','stranger-namespace-bypass-root.py','stranger-namespace-bypass-root.log','stranger-namespace-bypass-root-observations.json']]
fixture=s/'doors/stranger-namespace-bypass-root-artifacts';rows=[]
for p in sorted(fixture.rglob('*')):
 if p.is_file():assert not p.is_symlink();rows.append({'path':str(p.relative_to(s)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'copied':False})
m=s/'doors/stranger-namespace-BYPASS-root-manifest.json';assert not m.exists();m.write_text(json.dumps({'source':'24438a0fbbb0a73fbee6b84e607e085f858b1b65','files':[{'path':str(p.relative_to(s)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files],'reconstructible_fixture_inventory':rows},indent=2)+'\n')
files+=[m,s/'root-usage-20260928-1440.json',s/'record-namespace-bypass-and-cost.py',s/'record-pr55-and-stage2-handbacks.py']
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');o=json.loads((s/'doors/stranger-namespace-bypass-root-observations.json').read_text());u=json.loads((s/'root-usage-20260928-1440.json').read_text());v=u['info']['total_token_usage']
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
 f.write(f'- ({t}) **PR55 ordinary4645 actually dispatched; independent root PhaseA bypass REFUSED**. Source24438a0f; savedsource-firstbrief followedup inW3, noDB/runtimelease. Independentliteralmodel{len(o["cases"])}cases,{sum(x["matches"] for x in o["cases"])}matchedincludinglawful,{len(o["mismatches"])}typedstart-identityfalseacceptances; no runtime/ceremonypromotion. Whole rootaccount/scripts/observationscopied, reproduciblefictionalfixturemanifest retained. Initialmessagecountshorthandcorrectedinsame message; observations govern. Ordinarywholeaccount andsourcecuredecision stillpending; neithercheckerfixes.\n')
 f.write(f'- ({t}) **Measured root cumulative usage**. Token event{u["timestamp"]}; input{v["input_tokens"]}, cachedinput{v["cached_input_tokens"]}, cachewrite{v["cache_write_input_tokens"]}, output{v["output_tokens"]}, reasoningincluded{v["reasoning_output_tokens"]}, total{v["total_tokens"]}. Cachedrepeatedinputisnotuniquetext; reasoningnotadditive; childtotalanddollarsunavailable.20distinctchildren reused; root handledindependentoriginalreplayauditandbothmodelbypassesratherthannewdelegation.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
 f.write(f'|4645/root · PR55 ordinarydispatch/rootbypass|{t}|GPT-6 Astra high/xhigh(requested)|unavailable|unavailable|27cases24matches3typedfalseacceptances; no runtime|20distinctchildren reused; wholeoriginalcandidate remainsunsigned|\n')
 f.write(f'|root · measured cumulative|{u["timestamp"]}|GPT-6 Astra xhigh|input{v["input_tokens"]};cached{v["cached_input_tokens"]}|output{v["output_tokens"]};reasoningincluded{v["reasoning_output_tokens"]}|total{v["total_tokens"]};cachewrite0|childtotal/$unavailable; repeatsnotuniquetext|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md');print(json.dumps({'recorded':t,'whole_copies':len(files),'docket_lines':len((c/'exchange/DOCKET-2026-09-26.md').read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
