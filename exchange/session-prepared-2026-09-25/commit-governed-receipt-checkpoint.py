*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,hashlib
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix='exchange/session-prepared-2026-09-25/'
def g(*a):return subprocess.check_output(['git','-C',str(c),*a],text=True).strip()
a=json.loads((s/'governed-receipt-checkpoint-audit.json').read_text());assert g('rev-parse','HEAD')==a['base'] and a['privacy_prefix_scope_pass']
expected={prefix+'doors/governed-fake-ORDINARY-4651-artifacts/unit.diff',prefix+'doors/governed-handoff-CUT-A-SOURCE-4651-artifacts/unit.diff'}
assert {r['path'] for r in a['whitespace_paths']}==expected
for r in a['whitespace_paths']:assert hashlib.sha256((c/r['path']).read_bytes()).hexdigest()==r['sha256']
r=subprocess.run(['git','-C',str(c),'diff','--cached','--check'],capture_output=True,text=True)
assert r.returncode==2 and r.stdout+r.stderr==(s/'governed-receipt-checkpoint-whitespace.txt').read_text()
lines=r.stdout.splitlines();assert len(lines)==36 and all(line=='+ ' for line in lines[1::2])
for p in [Path(__file__),s/'governed-receipt-checkpoint-audit.json']:
 subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+p.name,str(c)],check=True,capture_output=True)
 subprocess.run(['git','-C',str(c),'add','--',prefix+p.name],check=True,capture_output=True)
subprocess.run(['git','-C',str(c),'diff','--cached','--check','--','.',*[':(exclude)'+p for p in sorted(expected)]],check=True,capture_output=True)
num=g('diff','--cached','--numstat');short=g('diff','--cached','--shortstat');msg=s/'governed-receipt-checkpoint.commit'
msg.write_text('records: preserve governed handoff witnesses and receipt verification\n\nPreserve whole Cut-A and receipt reviews, actual missing-route evidence, independent receipt controls, source guards, both declaration failures and exact-content corrections. Record PR82–85 scope, current scratch-only drafting and independent review, resource closure and measured cost. Eighteen context-space diagnostics in two hash-bound raw diff artifacts retain exact bytes; all other staged paths pass whitespace. No capability admission or external landing.\n\nWork manifest (Git numstat):\n'+num+'\n\nLanding-Basis: founder 2026-09-29 · live continuation, local evidence checkpoint only\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(c),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg)],check=True,capture_output=True)
assert not g('status','--porcelain')
r={'at':datetime.now(timezone.utc).isoformat(),'head':g('rev-parse','HEAD'),'tree':g('rev-parse','HEAD^{tree}'),'shortstat':short,'clean':True,'scope':'Local records preservation; continuing authorized build, no external landing or capability admission.'}
(s/'governed-receipt-checkpoint-result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
