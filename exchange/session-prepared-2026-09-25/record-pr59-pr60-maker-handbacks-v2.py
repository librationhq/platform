*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json,hashlib,subprocess,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
files=[]
for rel,sha,count in [('makers/delivery-receipt-recovery-MAKER-4650-artifacts/manifest-final.json','32ae29de85319d5632d2e8ee85672f81179138dca8580c01adc2b3587f78ed47',27),('namespace-pr57-qualification-4651-r2-MANIFEST.json','79cd83e57e89f77319af692b4e27dfb53cacb750492307aa2cc67ec5589da69f',23)]:
 m=s/rel;assert hashlib.sha256(m.read_bytes()).hexdigest()==sha
 obj=json.loads(m.read_text());rows=obj['entries'] if isinstance(obj,dict) else obj;assert len(rows)==count;files.append(m)
 for e in rows:
  p=Path(e['path']);assert p.is_relative_to(s) and p.stat().st_size==e['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==e['sha256'];files.append(p)
files.extend([s/'doors/delivery-receipt-recovery-root-source-audit.json',Path(__file__)])
files=list(dict.fromkeys(files))
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
 f.write(f'- ({t}) **PR59 whole maker handback preserved; independent door still active**. Exact2e140b58 receipt replay/cancellation recovery, whole19715-byte final account and authoritative27-entry manifest verified/copied, historical initial manifest/report retained. Own isolated fab50 red3/15.885s three assertion failures; final84/111.625s exit0,95 observations; six container/volume pairs12absence records and10151 release. These are event_staging rows and payloads, not external sealing/anchoring/TSA/export. Root AST audit removes only two identities plus carrier-delivered break to reproduce old send AST;164 old test paths/14bindings conserved. Ordinary4645 owns10146 and remains in progress; no independent verdict or admission inferred.\n')
 f.write(f'- ({t}) **PR60 whole r2 maker handback preserved, runtime withheld**. Controller26249bytes SHA46ae08492df882373acb0935b7aef8d73943045a3606a62f9245cebdc524a174; whole11615-byte maker account,19372-byte complete plan and23-entry manifest verified/copied. Same46 pure expectations: original17 mismatches0.0031707920134067535s; r2 zero0.002766083023743704s. Initial serialization failure retained separately. Only case/ready_capture change plus three pure helpers; original refusal/history and452 supervisor unchanged. Root whole source/plan read; source/pure recheck continues, same ordinary pending. No Docker/image/controller execution or lease; future -I -B is plan only.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
 f.write(f'|4650 · complete PR59 maker handback|{t}|GPT-6 Astra high(requested)|unavailable|unavailable|19715bytes27entries; isolated red3/15.885s; final84/111.625s;95 observations;6pairs closed|20distinct children unchanged; independent door active|\n')
 f.write(f'|4651 · complete PR60 source/pure handback|{t}|GPT-6 Astra high(requested)|unavailable|unavailable|11615bytes23entries; original46/17mismatches versus r2 46/zero;0.0031707920134067535s/0.002766083023743704s|No runtime; same ordinary and root recheck required|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'recorded':t,'whole_copies':len(files),'docket_lines':len((c/'exchange/DOCKET-2026-09-26.md').read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
