*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import json,subprocess,time,hashlib
s=Path(__file__).parent;out=s/'reassess-visible-root'
w=Path('~/.codex/worktrees/records-part14/Libration AI Platform')
base='b7f67b8a6a5f91b23826306ae8e1ca43da71e095';test='d6538121f89d593065c8cbc95b343cb1233d706f'
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True)
def mutate(*a):return ['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]',*a]
def capture(label,args):
    start=time.monotonic();p=subprocess.run(args,cwd=w,capture_output=True,text=True,timeout=60)
    (out/(label+'.stdout')).write_text(p.stdout);(out/(label+'.stderr')).write_text(p.stderr)
    return {'label':label,'command':args,'exit':p.returncode,'wall_seconds':time.monotonic()-start}
assert git('rev-parse','HEAD').strip()==test and not git('status','--porcelain')
assert json.loads((out/'red.json').read_text())['exit']==1
p=w/'packages/spine/notify/reassess.py';text=p.read_text()
assert text.count('not member.strip()')==2
text=text.replace('from packages.spine.tenancy import assert_session_tenant','from packages.spine.reasons import has_visible_character\nfrom packages.spine.tenancy import assert_session_tenant').replace('not member.strip()', 'not has_visible_character(member)')
p.write_text(text)
(w/'ARCHITECTURE_MAP.md').write_bytes(subprocess.check_output(['python3','-B',str(w/'tools/archmap.py')],cwd=w))
green=capture('green',['python3','-B','-m','unittest','-v','packages.spine.tests.test_reassess_identity_visible','packages.spine.tests.test_reassass_identity.IdentityEvidenceBoundary'.replace('reassass','reassess'),'packages.spine.tests.test_reason_visible.Predicate','packages.spine.tests.test_reason_visible.NoGateMayGoBackToStrip'])
(out/'green.json').write_text(json.dumps(green,indent=2)+'\n');assert green['exit']==0,green
message=out/'cure-commit-message.txt'
message.write_text('fix: reject invisible-only reassessment identities\n\nUse the existing shared visible-character predicate at both identity boundaries. Preserve every accepted identifier exactly; no normalization, policy or existing-test changes. Original R11 full-suite failure and witness-first pure regressions remain recorded.\n\nLanding-Basis: unattended · ruling100, PR68 · local repair, independent review owed\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(mutate('add','--','packages/spine/notify/reassess.py','ARCHITECTURE_MAP.md'),check=True,capture_output=True)
commit=capture('cure-commit',mutate('commit','-F',str(message)));assert commit['exit']==0,commit
head=git('rev-parse','HEAD').strip()
checks=[]
for label,args in [('map',['python3','-B',str(w/'tools/archmap.py'),'--check']),('all-five',['python3','-B',str(w/'evals/check_landing.py'),'--base',base,'--head',head]),('diff',['git','-C',str(w),'diff','--check',base,head])]:
    r=capture(label,args);checks.append(r);assert r['exit']==0,r
def tree(ref):return {e.split('\t',1)[1]:e.split('\t',1)[0] for e in git('ls-tree','-r',ref).splitlines()}
old,new=tree(base),tree(head);allowed={'packages/spine/notify/reassess.py','ARCHITECTURE_MAP.md'}
assert {k for k in old if old[k]!=new.get(k)}==allowed
assert set(new)-set(old)=={'packages/spine/tests/test_reassess_identity_visible.py'}
assert not git('status','--porcelain')
r={'base':base,'test_commit':test,'head':head,'tree':git('rev-parse','HEAD^{tree}').strip(),'at':datetime.now(timezone.utc).isoformat(),'checks':checks,'green':green,'numstat':git('diff','--numstat',base,head),'unchanged_incumbent_paths':len(old)-2,'scope':'Root-authored three-path cure;13 pure test methods. Full suite and independent review still owed.'}
(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2));print((out/'green.stderr').read_text())
