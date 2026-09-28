*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
import json,hashlib,subprocess,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=s/'doors/local-integration-r10-COMPOSITION-4645-artifacts/manifest.json';assert sha(m)=='f1922dd934d8c1cdb8a5227767aadac6477f75a0428a81e65639062982d58276'
rows=json.loads(m.read_text())['entries'];assert len(rows)==13;files=[m]
for e in rows:
 p=Path(e['path']);assert p.is_relative_to(s) and p.stat().st_size==e['bytes'] and sha(p)==e['sha256'];files.append(p)
assert sha(s/'run-reviewed-integration-r10.py')=='02e8c16af24ad9ccb61942ce87caa6bfcea8975f5c0a53c05f7b49b162213017'
old=(s/'run-reviewed-integration-r9.py').read_text();new=(s/'run-reviewed-integration-r10.py').read_text();assert new==old.replace('r9','r10').replace('66325fbbc8fe63315f4b5d1f0b1a435d8de3d5c1','25b48aef2bdf9ff39e5f97ef9dab211c354ff136')
reports=['doors/local-integration-r10-COMPOSITION-4645.md','makers/stranger-stage2-CURE-4650.md','doors/stranger-stage2-cure-DOOR-4645.md','doors/stranger-stage2-cure-BYPASS-root.md','doors/stranger-namespace-cure-DOOR-4645.md','doors/stranger-namespace-cure-BYPASS-root.md','makers/delivery-receipt-recovery-MAKER-4650.md','doors/delivery-receipt-recovery-DOOR-4645.md','doors/delivery-receipt-recovery-root-source-audit.json']
proof={'source':'25b48aef2bdf9ff39e5f97ef9dab211c354ff136','ordinary_bounded_safe':True,'bypass_bounded_safe':True,'composition_bounded_safe':True,'all_leases_released':True,'parent_accepted_complete_accounts':True,'reports':[{'path':str(s/r),'bytes':(s/r).stat().st_size,'sha256':sha(s/r)} for r in reports],'limits':'Final source only. Three stale intermediate maps and failed first audit remain. All prior scope limits/refusals and external/admission holds remain. New wrapper exactly prior R9 mechanism with labels and source pin changed, root reviewed; composition checker explicitly did not review it. Cooperative exact-name observation, no universal descendant/host-loss guarantee. Full oracle not yet invoked.','recorded':datetime.now(timezone.utc).isoformat()}
p=s/'integration-r10-independent-reviews-read.json';assert not p.exists();p.write_text(json.dumps(proof,indent=2)+'\n');files.extend([p,s/'run-reviewed-integration-r10.py',Path(__file__)])
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
 f.write(f'- ({t}) **Whole R10 independent source-composition SAFE preserved**.15735-byte complete account and13entries read/hash-verified/copied. Exact25b48aef final20non-map diffs/end blobs and9final unit blobs equal,164old tests126migrations14bindings conserved; independent finalmap and all-five pass. Initial stricter audit failed on three stale intermediate150/142 totals versus151/143; later disclosed regeneration fixes finaltree, no intermediate admission/history repair. Checker never built composition and did not certify root runtime wrapper. No runtime or admission inferred.\n')
 f.write(f'- ({t}) **R10 fulloracle sole runtime lease released to root before invocation**. Every prior resource lease positively closed, active4651source-only. Wrapper02e8 matches prior R9 mechanism except filenames/exactsource25b48; all fullsuite rows requested with SPINE_SHARD_INDEX absent,n6 and workers0,1-6,7000 plus fixed scratch. Exactname/port absence checked by wrapper before acquisition, only borrowed dependency link,350ms owned-ID observation and post-return closure. Fullraw log retained; timeout/interruption never proves descendants closed. This is permission to perform one exact attempt, not an act/result. No external/status/register action.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
 f.write(f'|4645 · complete R10 composition review|{t}|GPT-6 Astra high(requested)|unavailable|unavailable|15735bytes13entries;20 non-map whole-diff guards; finalmap/all-five pass;3intermediate drifts retained|20distinct children unchanged; no runtime|\n')
 f.write(f'|root · R10 fulloracle release|{t}|GPT-6 Astra xhigh(requested)|unavailable|unavailable|Exact25b48 source, sole resource lease, guarded fullsuite prepared; invocation not yet claimed|No delegated runtime or borrowed green|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'recorded':t,'copies':len(files),'docket_lines':len((c/'exchange/DOCKET-2026-09-26.md').read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
