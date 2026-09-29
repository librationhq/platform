*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix='exchange/session-prepared-2026-09-25/'
def g(*args):return subprocess.check_output(['git','-C',str(c),*args],text=True).strip()
def cp(p):subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+p.name,str(c)],check=True,capture_output=True)
assert g('rev-parse','HEAD')=='51f3bab3acebd634f2114339f429fe36179d91b9'
p=prefix+'makers/governed-handoff-cut-b-4650-r3/03-artifacts.sql';r=subprocess.run(['git','-C',str(c),'diff','--cached','--check'],capture_output=True,text=True)
assert r.returncode==2 and not r.stderr and r.stdout==p+':216: new blank line at EOF.\n'
raw=s/'makers/governed-handoff-cut-b-4650-r3/03-artifacts.sql';assert (c/p).read_bytes()==raw.read_bytes() and raw.read_bytes().endswith(b'\n\n')
assert hashlib.sha256(raw.read_bytes()).hexdigest()=='ff45036cd5d627d9e3b4f32a0661fe8951a7cf3e4e99c9bb1d664900385cdf55'
receipt=s/'frozen-cut-b-checkpoint-whitespace.json';receipt.write_text(json.dumps({'at':datetime.now(timezone.utc).isoformat(),'exact_stdout':r.stdout,'exit':r.returncode,'retained':'One original final empty SQL-fragment line, exact frozen artifact bytes. Prior finish script assumed pairs of trailing-whitespace output lines and stopped; no commit occurred there. No checker changed.'},indent=2)+'\n')
for f in [receipt,Path(__file__)]:cp(f)
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write('- '+datetime.now(timezone.utc).isoformat()+' — **Frozen SQL EOF byte preserved.** Diff-check reports one final empty line in original03-artifacts.sql at216, exact size is recorded in frozen manifest; source identity ff45036c verified. Earlier finish script expected paired context-space diagnostics and stopped on this one-line EOF diagnostic. Raw diagnostic preserved; no commit at either failed preflight. All other staged paths pass; original source preserved unchanged.\n')
subprocess.run(['git','-C',str(c),'add','--','exchange/DOCKET-2026-09-26.md',prefix+receipt.name,prefix+Path(__file__).name],check=True,capture_output=True)
others=[x for x in g('diff','--cached','--name-only').splitlines() if x!=p];subprocess.run(['git','-C',str(c),'diff','--cached','--check','--',*others],check=True,capture_output=True)
num,short=g('diff','--cached','--numstat'),g('diff','--cached','--shortstat');msg=s/'frozen-cut-b-checkpoint.commit'
msg.write_text('records: preserve complete handoff proposal and active source review\n\nSave frozen r3 source package, two committed paired witnesses and actual independent-review dispatches. Four evidence copies explicitly redact the numeric INT32_MAX shape while naming its exact meaning; originals retained. Preserve one original final empty SQL-fragment line with exact diagnostic. No product/runtime/admission claim.\n\nWork manifest (Git numstat):\n'+num+'\n\nLanding-Basis: founder '+datetime.now(timezone.utc).date().isoformat()+' · active local evidence checkpoint\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(c),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg)],check=True,capture_output=True)
assert not g('status','--porcelain')
result={'at':datetime.now(timezone.utc).isoformat(),'head':g('rev-parse','HEAD'),'tree':g('rev-parse','HEAD^{tree}'),'shortstat':short,'clean':True,'raw_final_empty_lines':1,'raw_context_markers':0};(s/'frozen-cut-b-checkpoint-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
