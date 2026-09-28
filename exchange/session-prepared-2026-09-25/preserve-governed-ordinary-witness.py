*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, subprocess

s = Path(__file__).parent
c = Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
p = s / 'doors/governed-fake-WITNESS-ORDINARY-4651.manifest.json'
assert hashlib.sha256(p.read_bytes()).hexdigest() == '8fb23aae0650403eebe6621fde7cfa4f227eff7a5a67cafd5b1a038fdf691a90'
m = json.loads(p.read_text())
records = [m['report'], *m['own_artifacts'], *m['inputs_by_path'].values()]
for r in records:
    b = Path(r['path']).read_bytes()
    assert len(b) == r['bytes'] and hashlib.sha256(b).hexdigest() == r['sha256'], r['path']
for f in [p, Path(m['report']['path']), *[Path(r['path']) for r in m['own_artifacts']], Path(__file__)]:
    dest = 'exchange/session-prepared-2026-09-25/' + str(f.relative_to(s))
    subprocess.run(['python3', str(s/'copy-report.py'), str(f), dest, str(c)], check=True, capture_output=True)
t = datetime.now(timezone.utc).isoformat()
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
    f.write('- '+t+' — **PR86 additive receipt witness ordinary review preserved.** Whole8196-byte report750251d5 read; report, own source receipt and21 prior input identities verified. Independent bounded ordinary SAFE at de98eb615064cf4889e316d202c273685d45f16a, alongside distinct BF1 cure SAFE; source/evidence only, no new runtime. Exact31-line append preserves old witness prefix and product bytes. Earlier map-preparation and cleanup-assertion failures remain, with the separately recorded final closure. Formal instrument register/admission remains owed and held; no capability status or external landing. Maker4650 continues only the separate C1/C2 transition design correction.\n')
    f.write('- '+t+' — **Original verifier restriction rechecked, not retried.** Root reread the whole original per-card review. It explicitly excludes the missing hostile-input, fault-injection and source-mutation controls after the recorded harness restriction. Its47 unchanged tests and source review do not complete the requested review. No agent, new probe, source change or equivalent retry dispatched; sequencing question and hold remain.\n')
print(json.dumps({'at':t,'verified_identities':len(records),'input_count':len(m['inputs_by_path']),'copied':4}))
