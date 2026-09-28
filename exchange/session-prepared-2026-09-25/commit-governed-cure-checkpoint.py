*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,hashlib
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix='exchange/session-prepared-2026-09-25/'
def g(*a):return subprocess.check_output(['git','-C',str(c),*a],text=True).strip()
a=json.loads((s/'governed-cure-staging-audit.json').read_text());assert g('rev-parse','HEAD')==a['base'] and a['privacy_prefix_scope_pass']
expected={prefix+x for x in ['doors/governed-fake-BYPASS-CURE-4645.artifacts/mutant.unittest.txt','doors/governed-fake-CORRECTION-4651-artifacts/correction.diff','governed-fake-digest-r1/mutant.stderr.txt','makers/governed-handoff-cut-b-4650/apply_harness.additions.py.txt','makers/governed-handoff-cut-b-4650/apply_harness.patch','makers/governed-handoff-cut-b-4650/migrations-instrument.patch']}
assert {r['path'] for r in a['raw_whitespace_paths']}==expected
for r in a['raw_whitespace_paths']:assert hashlib.sha256((c/r['path']).read_bytes()).hexdigest()==r['sha256']
r=subprocess.run(['git','-C',str(c),'diff','--cached','--check'],capture_output=True,text=True)
assert r.returncode==2 and r.stdout+r.stderr==(s/'governed-cure-raw-whitespace.txt').read_text()
assert sum(line.startswith('exchange/') for line in r.stdout.splitlines())==10
for p in [Path(__file__),s/'governed-cure-staging-audit.json']:
 subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+p.name,str(c)],check=True,capture_output=True)
 subprocess.run(['git','-C',str(c),'add','--',prefix+p.name],check=True,capture_output=True)
subprocess.run(['git','-C',str(c),'diff','--cached','--check','--','.',*[':(exclude)'+p for p in sorted(expected)]],check=True,capture_output=True)
num=g('diff','--cached','--numstat');short=g('diff','--cached','--shortstat');msg=s/'governed-cure-checkpoint.commit'
msg.write_text('records: preserve receipt regression proof and blocked schema draft\n\nSave whole ordinary correction and distinct bypass/cure accounts, original failures and measured regression discrimination. Preserve the explicitly not-ready Cut-B package, eight guard gaps and frozen native-transaction design under independent review. All owned runtime is closed; source remains separately committed. Ten exact whitespace diagnostics in six hash-bound raw evidence/draft files remain; all other staged paths pass. No schema integration, capability admission or external action.\n\nWork manifest (Git numstat):\n'+num+'\n\nLanding-Basis: founder 2026-09-29 · live continuation, local evidence checkpoint\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(c),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg)],check=True,capture_output=True)
assert not g('status','--porcelain')
r={'at':datetime.now(timezone.utc).isoformat(),'head':g('rev-parse','HEAD'),'tree':g('rev-parse','HEAD^{tree}'),'shortstat':short,'clean':True,'next':'Adjudicate exact guard-design conditions; no weak0127 integration.'}
(s/'governed-cure-checkpoint-result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
