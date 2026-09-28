*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import hashlib,json,subprocess,shutil
s=Path(__file__).parent
c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
prefix=Path('exchange/session-prepared-2026-09-25')
folder=s/'audience-diagnostic-witnesses-r1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
result=json.loads((folder/'result.json').read_text())
assert result['all_expected'] and len(result['records'])==13
assert sha(w/'packages/spine/notify/audience_delta.py')==result['source_sha256']
assert sha(w/'packages/spine/tests/test_audience_delta.py')==result['test_sha256']
for row in result['records']:
 assert row['direct_child_reaped'] and not row['timed_out'] and row['unittest']['errors']==0
 assert json.loads((folder/(row['label']+'.stdout')).read_text())==row['unittest']
 if row['requested_red']:
  assert sum(x.startswith('@@') for x in (folder/(row['label']+'.patch')).read_text().splitlines())==1
  assert 'AssertionError' in (folder/(row['label']+'.stderr')).read_text()
  assert sha(folder/(row['label']+'.py'))==row['product_sha256']
files=sorted(folder.iterdir())
assert all(p.is_file() for p in files)
manifest=[{'path':str(p.relative_to(s)),'bytes':p.stat().st_size,'sha256':sha(p)} for p in files]
m=s/'audience-diagnostic-witnesses-r1-manifest.json'
assert json.loads(m.read_text()) == {'kind':'raw-original-identities-not-redacted-copy-identities','artifacts':manifest}
for p in [*files,m,s/'preserve-audience-witness-result.py',Path(__file__)]:
 subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
d=c/'exchange/DOCKET-2026-09-26.md';label='PR64 actual pure mutation reds and unchanged candidate green preserved'
assert label not in d.read_text()
with d.open('a') as f:
 f.write(f'- ({t}) **{label}**. Controller ran {result["started"]} through {result["finished"]}, wall {result["elapsed_seconds"]}seconds.12 single-hunk product mutants each caused actual assertion failures with zero errors; b2-or-to-and produced5 subtest failures, each other mutant1. Unchanged candidate12 discovered/run methods,0 failures/errors,exit0,wall{result["records"][-1]["elapsed_seconds"]}seconds. Source96f1 and witness69e6 SHA prefixes unchanged before/after. All13 direct owned children reaped; bounded pure lease released. Initial copy stopped on OS filesystem boundary before any C evidence/docket write; explicit filesystem access needed. Raw originals and complete logs/mutants retained;{len(files)} raw artifacts copied whole with disclosed redactions and original hash manifest. No E* run/full SIGNAL, current caller repair, independence signature, integration, ledger admission or external action.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
 f.write(f'|root · PR64 actual pure witness hand-back|{t}|GPT-6 Astra xhigh(requested)|unavailable|unavailable|12 actual mutant reds and unchanged12-method green;13 direct owned children reaped;wall{result["elapsed_seconds"]}s|20 distinct children unchanged; independent source review still owed; no E* or DB|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'recorded':t,'raw_files':len(files),'raw_bytes':sum(r['bytes'] for r in manifest),'manifest_sha256':sha(m),'docket_lines':len(d.read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
