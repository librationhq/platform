*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,hashlib,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
manifest=s/'doors/reassess-rides-order-source-DOOR-4651.manifest.json'
assert hashlib.sha256(manifest.read_bytes()).hexdigest()=='e1f2df7971360c6750280a72e6641096ca0963421945a5c2d91beda814647413'
entries=json.loads(manifest.read_text())['artifacts'];assert len(entries)==29
files=[manifest,Path(__file__),s/'integrate-reassess-rides-r11.py',s/'root-usage-r11.json']
for e in entries:
    p=Path(e['path']);assert p.is_relative_to(s) and p.stat().st_size==e['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==e['sha256'];files.append(p)
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
usage=json.loads((s/'root-usage-r11.json').read_text());u=usage['payload']['info']['total_token_usage']
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');d=c/'exchange/DOCKET-2026-09-26.md';label='PR67 whole independent bounded SAFE accepted before integration'
assert label not in d.read_text()
with d.open('a') as f:
    f.write(f'- ({t}) **{label}**. Complete13,735-byte report3cf34542 and29-entry manifest e1f2df79 read/hash-verified/copied. Exacta074ff/tree febdd9e approved for ordinary autocommit/default-isolation and caller transaction profiles; old169test paths/126migrations conserved, AST existing lock/compare relocation exact. Own11 behavioral methods47.567s and8 static guards28.218s pass; map and both all-five ranges pass. Initial sandbox denial and controller exit1 from uppercase/lowercase volume parser retained; no final child-status/reaped receipt invented. Separate read-only check confirms captured3IDs/3volumes absent, exact childPID absent and port5583free; worker82released. Parent-state/directSQL/dedupe/identity-read-timing/fulloracle and all held limits remain. Supplemental original helper traceback retrospective provenance retained.\n')
    f.write(f'- ({t}) **Cumulative root usage measured for R11 review milestone**. Actual token event {usage["timestamp"]}: input{u["input_tokens"]}, cached-input subset{u["cached_input_tokens"]}, output{u["output_tokens"]}, reasoning subset{u["reasoning_output_tokens"]}, total{u["total_tokens"]}. No subset double-counting, unique-token inference or combined child/dollar cost.20 distinct children unchanged; three retained roles reused, root retains integration and runtime custody.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
    f.write(f'|door4651 · PR67 complete implementation handback|{t}|GPT-6 Astra high(requested/inherited)|unavailable|unavailable|13,735-byte bounded SAFE;11 behavioral and8 static methods; original controller failures and separate closure retained|29-entry manifest verified; no child reaping receipt invented|\n')
    f.write(f'|root · R11 cumulative usage|{t}|GPT-6 Astra xhigh(requested)|{u["input_tokens"]} input including {u["cached_input_tokens"]} cached|{u["output_tokens"]} output including {u["reasoning_output_tokens"]} reasoning|Actual event {usage["timestamp"]}; reported total{u["total_tokens"]}|Cumulative, not incremental;20 distinct children; combined dollars/child totals unavailable|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'at':t,'copied_files':len(files),'docket_lines':len(d.read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
