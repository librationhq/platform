*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json,hashlib,subprocess,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
m=s/'doors/tenant-head-proof-DESIGN-CURE-REVIEW-4651-artifacts/manifest.json';assert hashlib.sha256(m.read_bytes()).hexdigest()=='4d46d251b0fdf2e3ba72bda2b81a256c9028e72a2e40e9d8d7286ce524c61ffe'
obj=json.loads(m.read_text());rows=obj['entries'] if isinstance(obj,dict) else obj;assert len(rows)==12;files=[m]
for e in rows:
 p=Path(e['path']);assert p.is_relative_to(s) and p.stat().st_size==e['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==e['sha256'];files.append(p)
files.extend([s/'briefs/tenant-head-proof-WITNESS-4650.md',s/'reviewed-local-integration-r10-invocation.json',Path(__file__)])
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
pr=f"""\n## PR-63 — {t} — additive tenant-head proof with witness-first staged authority

- **Question:** How can immutable NULL-card tenant events gain a verifiable full-chain proof without silently dropping existing card obligations or making a member-access promise?
- **Assumed decision:** Adopt the independently reviewed r2 versioned tenant proof design as ordinary engineering. Prepare independent witnesses on a new additive branch from exactR10 first. Current dispatch is limited to two new test files, no runtime or production. Separately authorize the actual old-CLI signed-wrapper red only after root resource closure, and only then implement the approved twelve-path scope; actual census-only deltas and one of14 CLI hashes require truthful remeasurement and unchanged predicates. No runtime or production authorization is inferred from this record alone.
- **Reasoning and evidence:** T2 proof-truth cliff-adjacent. Complete18198-byte r2 design and9972-byte independent SAFE design review read;139 seams/migrations conserved. Exact89-byte tenant/genesis/head digest, original request nonce, pre-signer CA-byte custody, exclusive connection boundaries, acknowledged versus uncertain commit, strict new raw syntax, preserved official legacy/per-card fallback and mandatory external pins are explicit. Existing full-chain legacy NULL coverage gap is a concrete prerequisite, not authorization to implement member identity/retention/appeal delivery or invent acceptance cells. R10 fulloracle is currently running; no green borrowed.
- **Reversal cost:** Additive branch and eventual12-path local unit, including a new immutable table; no old schema/grants/role defaults or tests weakened. Disable new producer/export/verifier entry via additive reversal while preserving immutable rows/migration and old-format behavior; no rollback by deleting checkpoint history. Tests-first phase edits only two new paths.
- **Undo path:** Preserve every source/ref/report/red attempt. Stop dependent action on contradiction; additive fix or fresh suffixed candidate, no reset/amend/rebase. Independent ordinary and distinct bypass plus proposed register/revert record before any later integration/admission. Fullscope production follows measured red and separately released resources. Root alone owns currentfulloracle; W1 real dependency directory is borrowed and preserved. No sealed/canon/ledger/status/actualregister, external action, new authority, real data/send or held lane.
"""
with (c/'exchange/PRESUMED_RULINGS.md').open('a') as f:f.write(pr)
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
 f.write(f'- ({t}) **R10 fulloracle actually invoked, still in progress**. Exact25b48 source; external invocation record starts2026-09-28T11:21:16.998587+00:00. Wrapper confirmed reserved names absent/ports free and created only its owned dependency link. Fullraw log retained; no result or release claimed.\n')
 f.write(f'- ({t}) **Whole tenant-head r2 independent SAFE design review preserved; PR63 recorded before witness edits**.9972-byte whole account12entries read/hash-verified/copied. Three earlier corrections closed as design only;139objects14actualbindings6IDs independently equal. Two-new-test-file source preparation authorized, brief prepared but not dispatched yet; no production/schema/old-test/binding/runtime authority. Full approved design remains12paths under staged red-before-production and separate resource release.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'|4651 · complete tenant-head r2 design review|{t}|GPT-6 Astra high(requested)|unavailable|unavailable|9972bytes12entries;139objects14bindings6IDs verified source-only|20distinct children unchanged; no implementation result|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'recorded':t,'copies':len(files),'docket_lines':len((c/'exchange/DOCKET-2026-09-26.md').read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
