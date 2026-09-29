*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import json,subprocess,hashlib
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix='exchange/session-prepared-2026-09-25/'
p=prefix+'doors/governed-cut-b-instrument-SOURCE-BYPASS-4645.artifacts/candidate.diff'
def g(*args):return subprocess.check_output(['git','-C',str(c),*args],text=True).strip()
def copy(src):subprocess.run(['python3',str(s/'copy-report.py'),str(src),prefix+src.name,str(c)],check=True,capture_output=True)
assert g('rev-parse','HEAD')=='c34783c72f8783389cecc1060bfcb932dd320ed4'
for n in [16,17,125,130]:assert (c/p).read_text().splitlines()[n-1]==' '
expected=''.join(p+':'+str(n)+': trailing whitespace.\n+ \n' for n in [16,17,125,130])
r=subprocess.run(['git','-C',str(c),'diff','--cached','--check'],capture_output=True,text=True)
assert r.returncode==2 and r.stdout==expected and not r.stderr
assert (s/'handoff-timing-cure-whitespace.txt').read_text()==expected
receipt=s/'handoff-timing-cure-whitespace.json';receipt.write_text(json.dumps({'raw_sha256':hashlib.sha256(expected.encode()).hexdigest(),'exact_stdout':expected,'exit':2,'explanation':'Four single-space unified-diff context markers in the original nonbuilder evidence; no source whitespace cure or checker relaxation.'},indent=2)+'\n');copy(receipt)
t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write('- '+t+' — **Four raw review-diff context spaces conserved.** The evidence checkpoint stopped before commit because the original bypass candidate.diff has single-space context markers at16/17/125/130. Root verified exact original bytes and exact four-line diagnostic; the diagnostic is preserved losslessly as JSON text to avoid manufacturing further whitespace warnings. Other staged paths pass diff-check; no product checker changed. Initial checkpoint script and failure remain.\n')
copy(Path(__file__))
subprocess.run(['git','-C',str(c),'add','--','exchange/DOCKET-2026-09-26.md',prefix+receipt.name,prefix+Path(__file__).name],check=True,capture_output=True)
others=[x for x in g('diff','--cached','--name-only').splitlines() if x!=p]
subprocess.run(['git','-C',str(c),'diff','--cached','--check','--',*others],check=True,capture_output=True)
num,short=g('diff','--cached','--numstat'),g('diff','--cached','--shortstat');msg=s/'handoff-timing-cure-checkpoint.commit'
msg.write_text('records: preserve handoff commit-timing cure and independent source reviews\n\nKeep original conditional finding, exact additive witness correction, finite synthetic control-flow evidence and both whole nonbuilder cure accounts. Preserve four original review-diff context spaces with their diagnostic; all other paths pass diff-check. Actual SQL and full Cut-B remain unverified; corrected product source is still in progress.\n\nWork manifest (Git numstat):\n'+num+'\n\nLanding-Basis: founder '+datetime.now(timezone.utc).date().isoformat()+' · live continuation, local evidence checkpoint\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(c),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg)],check=True,capture_output=True)
assert not g('status','--porcelain')
result={'at':datetime.now(timezone.utc).isoformat(),'head':g('rev-parse','HEAD'),'tree':g('rev-parse','HEAD^{tree}'),'shortstat':short,'clean':True,'preserved_raw_evidence_context_spaces':4}
(s/'handoff-timing-cure-checkpoint-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
