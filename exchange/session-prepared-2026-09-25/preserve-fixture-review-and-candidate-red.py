*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,hashlib,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
red=json.loads((s/'living-candidate-predecessor-red-r1/result.json').read_text())
assert red['child_returncode']==1 and red['reaped'] and not red['timeout'] and not red['observer_errors'] and red['port_free_after'] and all(e['absent'] for e in red['cleanup'])
assert 'FAILED (failures=4)' in (s/'living-candidate-predecessor-red-r1/stderr.txt').read_text()
measured=json.loads((s/'living-candidate-predecessor-red-r1/stdout.txt').read_text())
assert (measured['before_snapshot_rows'],measured['after_snapshot_rows'],measured['before_staging_rows'],measured['after_staging_rows'])==(1,2,8,9) and measured['console_changed'] and measured['strictly_later_snapshot_time']
files=[Path(__file__),s/'correct-visible-fixture-name.py',s/'briefs/reassess-visible-fixture-DOOR-4645.md']
for folder in ['reassess-visible-fixture-root','living-candidate-predecessor-red-r1']:
    files.extend(p for p in (s/folder).iterdir() if p.is_file())
manifest=s/'fixture-cure-and-candidate-red-manifest.json';assert not manifest.exists()
manifest.write_text(json.dumps({'artifacts':[{'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]},indent=2)+'\n')
for p in [*files,manifest]:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');d=c/'exchange/DOCKET-2026-09-26.md'
with d.open('a') as f:
    f.write(f'- ({t}) **PR71 mechanical fixture correction verified locally**. W3clean88f9603a54e100d2bef1a866c34fa8f033d4a50b/treea9f2f41a022f32e90dd8f3da91fdd419df127b35;2+/2− solely purefixture definition/reference. Inverse rename gives exact originalbytes. One incumbent ownership guard RED then all6suite-integrity+13puremethods GREEN19tests28.508s, wrapper28.946232042013435s;map/allfive/diffPASS. Every assertion/input/product and scanner unchanged; no DB. Complete originals preserved.\n')
    f.write(f'- ({t}) **PR71 nonbuilder review actually dispatched to reused4645**. Exact frozen one-file correction, complete originalR12RED and new rawguards supplied. Pure finite source/static review only; root authored and cannot sign it. No resource or futurefulloracle granted by this dispatch.\n')
    f.write(f'- ({t}) **PR70 actual predecessor incompatibility RED and runtime closure preserved**. Invocation{red["started"]}–{red["completed"]};child1reaped,no timeout/observererror,15.675035499996739s wrapper. One actual producer-created active fictional notice, in-process FakeAdapter only; real _assess in strictly later transaction changed ordinary snapshots1→2, staging8→9, newestcount2→3 and console. Four conservation assertions fail in1test15.275s; this demonstrates a lawful sealer is incompatible with proposed isolated reader, not an old-product defect or missing-importRED. One capturedID/Created/volume with2absencechecks,port5582free;worker81released. Full20newcandidate tests still unrun, product absent. Scope PR70 now permits root product implementation; no DBlease survives this attempt.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
    f.write(f'|root/door4645 · pure fixture repair review|{t}|GPT-6 Astra xhigh/high(requested/inherited)|unavailable|unavailable|One byte-reversible identifier repair;19tests28.508s;actualreview dispatched|20distinctchildren; no DB delegated|\n')
    f.write(f'|root · candidate predecessor RED|{t}|GPT-6 Astra xhigh|unavailable|unavailable|1test4assertfailures15.275s;actual baseline writer collision,ownedresources closed|No product implementation or20-methodgreen yet; no missing-import credit|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'at':t,'files':len(files)+1,'manifest_sha256':hashlib.sha256(manifest.read_bytes()).hexdigest(),'docket_lines':len(d.read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
