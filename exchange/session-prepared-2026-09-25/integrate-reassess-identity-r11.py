*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime, timezone
import subprocess, json, hashlib, time
s=Path(__file__).parent
w=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform')
base='204452fe4c406d594dc7f3a1ded9b0d5b2c02cf9'
r10='25b48aef2bdf9ff39e5f97ef9dab211c354ff136'
sources=['e804439a0ecf54643f2ad3a5eb998b1b8c9ea053','32a6a0c358982494b8316b4d558a8528207c2086','425afb52904cb20c3d80e78440d21ded4b5e44f3']
out=s/'local-integration-r11-identity'
out.mkdir(exist_ok=False)
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True)
def capture(label,args):
    tick=time.monotonic()
    r=subprocess.run(args,cwd=w,capture_output=True,text=True,timeout=60)
    (out/(label+'.stdout')).write_text(r.stdout)
    (out/(label+'.stderr')).write_text(r.stderr)
    return {'name':label,'exit':r.returncode,'wall_seconds':time.monotonic()-tick}
def mutate(*a):
    return ['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]',*a]
assert git('rev-parse','HEAD').strip()==base and not git('status','--porcelain')
assert git('branch','--show-current').strip()=='codex/reviewed-local-integration-r11'
report=s/'doors/approved-reassess-identity-source-DOOR-4645.md'
assert hashlib.sha256(report.read_bytes()).hexdigest()=='ebaf52a9f233d5d34827d08640248e4a45d8d96f3632fe8f2365ea0a5488f795'
picks=[]
for source in sources:
    receipt=capture(source,mutate('cherry-pick','-x',source))
    conflict=git('diff','--name-only','--diff-filter=U').splitlines()
    if receipt['exit']:
        assert conflict==['ARCHITECTURE_MAP.md'],(receipt,conflict)
        (out/(source+'.conflicted-map')).write_bytes((w/'ARCHITECTURE_MAP.md').read_bytes())
        generated=subprocess.check_output(['python3','-B',str(w/'tools/archmap.py')],cwd=w)
        (w/'ARCHITECTURE_MAP.md').write_bytes(generated)
        subprocess.run(mutate('add','--','ARCHITECTURE_MAP.md'),check=True,capture_output=True)
        continued=capture(source+'-continue',mutate('cherry-pick','--continue'))
        assert continued['exit']==0,continued
    head=git('rev-parse','HEAD').strip()
    source_paths=git('diff-tree','--no-commit-id','--name-only','-r',source).splitlines()
    for path in source_paths:
        if path!='ARCHITECTURE_MAP.md':
            assert git('rev-parse',head+':'+path)==git('rev-parse',source+':'+path),path
    entry={'source':source,'head':head,'receipt':receipt,'map_conflict':bool(conflict),'numstat':git('show','--format=','--numstat',head),'at':datetime.now(timezone.utc).isoformat()}
    picks.append(entry)
    (out/'progress.json').write_text(json.dumps(picks,indent=2)+'\n')
mapcheck=capture('map-before-final-check',['python3','-B',str(w/'tools/archmap.py'),'--check'])
if mapcheck['exit']:
    before=(w/'ARCHITECTURE_MAP.md').read_bytes()
    (out/'map-before-regeneration.md').write_bytes(before)
    generated=subprocess.check_output(['python3','-B',str(w/'tools/archmap.py')],cwd=w)
    (w/'ARCHITECTURE_MAP.md').write_bytes(generated)
    message=out/'map-commit-message.txt'
    message.write_text('docs: refresh map for reviewed R11 composition\n\nRegenerate the unchanged architecture-map instrument after combining independently reviewed PR64/65 and PR66. Original per-unit evidence and any intermediate census failure remain recorded.\n\nLanding-Basis: unattended · ruling100, PR64/65 and PR66 · reviewed local composition only\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
    subprocess.run(mutate('add','--','ARCHITECTURE_MAP.md'),check=True,capture_output=True)
    checked=capture('map-regeneration-commit',mutate('commit','-F',str(message)))
    assert checked['exit']==0,checked
head=git('rev-parse','HEAD').strip()
checks=[]
for label,args in [('map',['python3','-B',str(w/'tools/archmap.py'),'--check']),('unit-all-five',['python3','-B',str(w/'evals/check_landing.py'),'--base',base,'--head',head]),('r10-all-five',['python3','-B',str(w/'evals/check_landing.py'),'--base',r10,'--head',head]),('diff',['git','-C',str(w),'diff','--check',base,head])]:
    row=capture(label,args);checks.append(row);assert row['exit']==0,row
oldpaths=git('ls-tree','-r','--name-only',base).splitlines()
changed={'packages/spine/notify/reassess.py','ARCHITECTURE_MAP.md'}
for path in oldpaths:
    if path not in changed:assert git('rev-parse',base+':'+path)==git('rev-parse',head+':'+path),path
assert not git('status','--porcelain')
result={'base':base,'head':head,'tree':git('rev-parse','HEAD^{tree}').strip(),'picks':picks,'checks':checks,'initial_map_check':mapcheck,'unchanged_old_paths':len(oldpaths)-len(changed),'shortstat':git('diff','--shortstat',base,head).strip(),'numstat':git('diff','--numstat',base,head),'clean':True,'completed':datetime.now(timezone.utc).isoformat(),'scope':'Local PR66 composition with reviewed PR64/65. PR67 not included; no combined runtime/full oracle/admission/external act.'}
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
