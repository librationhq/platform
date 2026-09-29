*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');r=s/'makers/governed-handoff-cut-b-4650-r4';r3=s/'makers/governed-handoff-cut-b-4650-r3'
def g(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
def cp(p):subprocess.run(['python3',str(s/'copy-report.py'),str(p),'exchange/session-prepared-2026-09-25/'+p.name,str(c)],check=True,capture_output=True)
assert g('rev-parse','HEAD')=='57a8dcc20b7ec2e7f2473c78d006dcb27976e740' and not g('diff','--cached','--name-only')
targets={'db/migrations/0127_governed_emergency_handoff.sql':r/'0127_governed_emergency_handoff.sql','packages/spine/triage/handoff.py':r/'handoff.py',
'packages/spine/api/console_api.py':r3/'console_api.candidate.py.txt','packages/spine/statespec/model.py':r3/'statespec-model.candidate.py.txt',
'packages/spine/store/fold.py':r3/'fold.candidate.py.txt','verifier/EXPORT_FORMAT.md':r3/'EXPORT_FORMAT.candidate.md'}
changed=g('diff','--name-only').splitlines()+g('ls-files','--others','--exclude-standard').splitlines();assert set(changed)==set(targets)
for name,p in targets.items():assert (w/name).read_bytes()==p.read_bytes(),name
tests=(w/'packages/spine/tests/test_governed_handoff.py').read_bytes();assert hashlib.sha256(tests).hexdigest()=='8a94ab183979478dd92c33d4e1c4e91be19d347ce90b6a7e2baaf48427cedff4'
assert (w/'ARCHITECTURE_MAP.md').read_bytes()==subprocess.check_output(['git','-C',str(w),'show','HEAD:ARCHITECTURE_MAP.md'])
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write('- '+datetime.now(timezone.utc).isoformat()+' — **Integration preparation stopped on an overstrict map-change assumption.** Exact six reviewed candidates applied and parsed, map generator succeeded but map bytes stayed identical. Script expected a seventh changed path and stopped before staging/commit. This is a root validation assumption, not product/runtime failure. Separate finish verifies exactly six target byte streams, unchanged test/map and normal diff-check; original script preserved.\n')
subprocess.run(['git','-C',str(w),'diff','--check'],check=True,capture_output=True)
subprocess.run(['git','-C',str(w),'add','--',*changed],check=True,capture_output=True)
num=g('diff','--cached','--numstat');short=g('diff','--cached','--shortstat');p=s/'cut-b-product.commit'
p.write_text('feat: add governed emergency handoff authority and durable state\n\nInstall independently reviewed artifact approval, source-bound episodes, guarded attempts and permits, proof mirrors and private reads. Existing performer and tests conserved; runtime validation pending. Generated architecture map unchanged.\n\nWork manifest:\n'+num+'\n\nLanding-Basis: founder '+datetime.now(timezone.utc).date().isoformat()+' · PR98 local reviewed source integration\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(p)],check=True,capture_output=True)
assert not g('status','--porcelain')
result={'at':datetime.now(timezone.utc).isoformat(),'head':g('rev-parse','HEAD'),'tree':g('rev-parse','HEAD^{tree}'),'test_sha256':hashlib.sha256(tests).hexdigest(),'shortstat':short,'clean':True,'runtime_executed':False,'generated_map_unchanged':True}
p=s/'cut-b-product-integration-result.json';p.write_text(json.dumps(result,indent=2)+'\n')
for artifact in [p,Path(__file__),s/'integrate-reviewed-cut-b.py']:cp(artifact)
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write('- '+result['at']+' — **Complete reviewed B source committed.** W2'+result['head']+'/tree'+result['tree']+'; '+short+'. Exact six candidate byte streams, generated map/tests unchanged, clean. Source-only: no runtime or full B verdict.\n')
print(json.dumps(result,indent=2))
