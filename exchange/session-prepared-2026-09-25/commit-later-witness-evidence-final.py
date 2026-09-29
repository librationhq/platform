*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import json,subprocess
s=Path(__file__).parent
c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
prefix='exchange/session-prepared-2026-09-25/'
raw=prefix+'makers/governed-handoff-cut-b-witnesses-4650-r2/apply-harness-witness.patch'
diag=prefix+'later-witness-evidence-whitespace.txt'
def g(*args):return subprocess.check_output(['git','-C',str(c),*args],text=True).strip()
assert g('rev-parse','HEAD')=='0b591e927c95ecb1ea8723bc1672ae61d61c2537'
assert (c/diag).read_bytes()==(s/'later-witness-evidence-whitespace.txt').read_bytes()
for n in [111,112,123,128]:assert (c/raw).read_text().splitlines()[n-1]==' '
for n in [2,4,6,8]:assert (c/diag).read_text().splitlines()[n-1]=='+ '
out=subprocess.run(['git','-C',str(c),'diff','--cached','--check'],capture_output=True,text=True)
expected=''.join(diag+':'+str(n)+': trailing whitespace.\n++ \n' for n in [2,4,6,8])+''.join(raw+':'+str(n)+': trailing whitespace.\n+ \n' for n in [111,112,123,128])
assert out.returncode==2 and out.stdout==expected and not out.stderr
t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
    f.write('- '+t+' — **Diagnostic copy also preserves its literal evidence spaces.** The continuation stopped on the four quoted context-space lines in the saved diagnostic text itself (lines2/4/6/8), after the original four raw-patch markers had been verified. Final inspection finds exactly those eight diagnostics in two evidence files and none elsewhere. Both failed checkpoint scripts and raw output remain; current source files are unaffected. This is disclosed raw-evidence preservation, not a changed checker or runtime/admission result.\n')
subprocess.run(['python3',str(s/'copy-report.py'),str(Path(__file__)),prefix+Path(__file__).name,str(c)],check=True,capture_output=True)
subprocess.run(['git','-C',str(c),'add','--','exchange/DOCKET-2026-09-26.md',prefix+Path(__file__).name],check=True,capture_output=True)
others=[p for p in g('diff','--cached','--name-only').splitlines() if p not in {raw,diag}]
subprocess.run(['git','-C',str(c),'diff','--cached','--check','--',*others],check=True,capture_output=True)
num,short=g('diff','--cached','--numstat'),g('diff','--cached','--shortstat')
msg=s/'later-witness-release-checkpoint.commit'
msg.write_text('records: preserve reviewed handoff witnesses and corrected-source continuation\n\nSave the frozen witness package, ordinary source signature and remaining B/C obligations. Record local source commitment, finite interface adoption and source maker/bypass dispatches. Preserve four raw unified-diff context spaces plus four identical quoted diagnostic spaces, with failed checkpoint attempts retained. All other staged paths pass diff-check; no source checker was changed. No product implementation, runtime or formal admission is claimed.\n\nWork manifest (Git numstat):\n'+num+'\n\nLanding-Basis: founder 2026-09-29 · live continuation, local evidence checkpoint\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(c),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg)],check=True,capture_output=True)
assert not g('status','--porcelain')
result={'at':datetime.now(timezone.utc).isoformat(),'head':g('rev-parse','HEAD'),'tree':g('rev-parse','HEAD^{tree}'),'shortstat':short,'clean':True,'raw_evidence_diagnostics':8,'evidence_paths_with_diagnostics':2}
(s/'later-witness-release-checkpoint-result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
