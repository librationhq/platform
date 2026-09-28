*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,hashlib,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');w=Path('~/.codex/worktrees/records-part14/Libration AI Platform');prefix=Path('exchange/session-prepared-2026-09-25')
folder=s/'makers/living-signed-comparison-WITNESSES-4650-artifacts';m=folder/'manifest.json';r=folder/'receipts.json'
def check(e):
 p=Path(e['path']);assert p.stat().st_size==e['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==e['sha256'];return p
files=[check(e) for e in json.loads(m.read_text())['artifacts']]+[m,Path(__file__)]
receipt=json.loads(r.read_text())
for e in receipt['inputs']+receipt['unchanged_source']:check(e)
assert not (w/'packages/spine/tests/test_living_signed_comparison.py').exists()
assert not subprocess.check_output(['git','-C',str(w),'status','--porcelain']).strip()
assert subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip()=='fe19e2b53ccbb58cced41d2210ed5adbc4c1ce56'
for f in files:subprocess.run(['python3',str(s/'copy-report.py'),str(f),str(prefix/f.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');d=c/'exchange/DOCKET-2026-09-26.md'
with d.open('a') as f:f.write(f'- ({t}) **PR76 witness source held after automatic approval rejection**. Whole7,338-byte makerblockedaccount8341402b copied with2-artifactmanifest;5inputs4unchangedsource receipts verified,rootconfirmed W3clean exactfe19e2b5/newtestabsent. Rejection interpreted delegatedAGENTS report-only restriction; no retry/alternateactor/path/proxy. Founder approvalrequested for exactnewtest+derivedmap only andpending,not inferred. No witness/product/commit/runtime/resource exists. R14 and recordpreservation continue independently.\n')
with (c/'exchange/PRESUMED_RULINGS.md').open('a') as f:f.write(f'\n### PR-76 source hold — {t}\n\nAutomatic approval review rejected the delegated new witness creation under its reading of AGENTS report-only authority. The source action is held pending the explicitly requested founder approval; the earlier scope is not a bypass. New test absent, W3 clean exactfe19e2b5. No different actor, tool, destination or proxy may repeat the rejected action. Product and DB remain separately gated. R14 verification and record preservation are unaffected.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'|maker4650/root · PR76 source held handback|{t}|GPT-6 Astra high/xhigh(requested/inherited)|unavailable|unavailable|Whole7,338-byte account/2artifacts/5inputs4source receipts preserved; no source/tests/resources|20children unchanged; explicit approvalpending, no workaround|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'at':t,'docket':len(d.read_text().splitlines()),'presumed':len((c/'exchange/PRESUMED_RULINGS.md').read_text().splitlines()),'cost':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
