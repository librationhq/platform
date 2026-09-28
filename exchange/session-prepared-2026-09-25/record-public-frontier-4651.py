*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json,hashlib,subprocess,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=s/'doors/remaining-public-code-frontier-4651-artifacts/manifest.json'
assert sha(m)=='75f6f71abd6d606b0ba3ebf69a9f64ca3fcd895ed70d3a4ccce6b21706737a48'
rows=json.loads(m.read_text());assert len(rows)==5;files=[m,Path(__file__)]
for e in rows:
 p=Path(e['path']);assert p.is_relative_to(s) and p.stat().st_size==e['bytes'] and sha(p)==e['sha256'];files.append(p)
label='Whole bounded public-code frontier account preserved'
d=c/'exchange/DOCKET-2026-09-26.md';assert label not in d.read_text()
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
with d.open('a') as f:
 f.write(f'- ({t}) **{label}**.10422-byte whole account5entries read/hash-verified/copied; four deep candidates after25-unit inventory comparison yield zero newly qualified small implementation units, not global absence or completion. Root separately checked exactR10 active-notice refusal/count-only warning, queued API/render/drain gap and existing empty-oracle refusal. G-A2-b remains the previously blocked token-maintenance work despite enacted77/98 wording; G-A14-a needs active-revision/set-difference/ratification design; G-A4-a queue-render custody depends on held drain authority; G-A8-a is incomplete instrument evidence with partial existing witnesses, not a newly demonstrated product failure. No new code/runtime/status claim, no held-path read or authorization bypass. W2 unchanged/clean and no resources acquired. PR63 two-file question and older holds remain pending.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
 f.write(f'|4651 · complete bounded public-code frontier|{t}|GPT-6 Astra high(requested)|unavailable|unavailable|10422bytes5entries;4deep candidates0newly qualified small units; all25 existing scopes compared|20distinct children unchanged; no runtime/source override|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'recorded':t,'copies':len(files),'docket_lines':len(d.read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
