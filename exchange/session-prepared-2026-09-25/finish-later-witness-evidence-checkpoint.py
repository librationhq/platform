*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
s=Path(__file__).parent
c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
prefix='exchange/session-prepared-2026-09-25/'
raw=prefix+'makers/governed-handoff-cut-b-witnesses-4650-r2/apply-harness-witness.patch'
def g(*args):return subprocess.check_output(['git','-C',str(c),*args],text=True).strip()
assert g('rev-parse','HEAD')=='0b591e927c95ecb1ea8723bc1672ae61d61c2537'
p=s/'makers/governed-handoff-cut-b-witnesses-4650-r2/apply-harness-witness.patch'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='1cfa0a48828a98ab19ed51f60a524a84a3a5cc785e11dd4ff950fbe935c51c8d'
diagnostic=(s/'later-witness-evidence-whitespace.txt').read_text()
expected=''.join(raw+':'+str(n)+': trailing whitespace.\n+ \n' for n in [111,112,123,128])
assert diagnostic==expected
for n in [111,112,123,128]:assert (c/raw).read_text().splitlines()[n-1]==' '
others=[p for p in g('diff','--cached','--name-only').splitlines() if p!=raw]
subprocess.run(['git','-C',str(c),'diff','--cached','--check','--',*others],check=True,capture_output=True)
t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
    f.write('- '+t+' — **Raw witness evidence whitespace retained after explicit inspection.** First checkpoint script stopped before commit on four trailing-space diagnostics in the preserved apply-harness-witness.patch copy, lines111/112/123/128: each is exactly the single-space context marker of its unified diff. Original maker patch1cfa0a48 remains exact. Every other staged path passes diff-check. The four diagnostics and failed script remain; no source/evidence normalization, checker change, runtime or admission follows.\n')
for p in [Path(__file__),s/'later-witness-evidence-whitespace.txt']:
    subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+str(p.relative_to(s)),str(c)],check=True,capture_output=True)
subprocess.run(['git','-C',str(c),'add','--','exchange/DOCKET-2026-09-26.md',prefix+Path(__file__).name,prefix+'later-witness-evidence-whitespace.txt'],check=True,capture_output=True)
subprocess.run(['git','-C',str(c),'diff','--cached','--check','--','exchange/DOCKET-2026-09-26.md',prefix+Path(__file__).name,prefix+'later-witness-evidence-whitespace.txt'],check=True,capture_output=True)
num,short=g('diff','--cached','--numstat'),g('diff','--cached','--shortstat')
msg=s/'later-witness-release-checkpoint.commit'
msg.write_text('records: preserve reviewed handoff witnesses and corrected-source continuation\n\nSave the whole frozen witness package, ordinary source signature and explicit remaining B/C obligations. Record actual local source commitment, finite private interface adoption and corrected-source/bypass dispatches. Four exact raw unified-diff context-space diagnostics are preserved as evidence; all other paths pass diff-check. No product implementation, runtime or formal admission is claimed.\n\nWork manifest (Git numstat):\n'+num+'\n\nLanding-Basis: founder 2026-09-29 · live continuation, local evidence checkpoint\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(c),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg)],check=True,capture_output=True)
assert not g('status','--porcelain')
result={'at':datetime.now(timezone.utc).isoformat(),'head':g('rev-parse','HEAD'),'tree':g('rev-parse','HEAD^{tree}'),'shortstat':short,'clean':True,'product_head':subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip(),'raw_context_space_diagnostics':4}
(s/'later-witness-release-checkpoint-result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
