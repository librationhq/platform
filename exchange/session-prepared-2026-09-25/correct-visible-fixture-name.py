*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import json,subprocess,time,ast
s=Path(__file__).parent;w=Path('~/.codex/worktrees/records-part14/Libration AI Platform');out=s/'reassess-visible-fixture-root';out.mkdir(exist_ok=False)
base='ee39139f7518002d002ef31a820c6a086024d850'
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True)
def command(*a):return ['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]',*a]
def capture(label,args):
    tick=time.monotonic();r=subprocess.run(args,cwd=w,capture_output=True,text=True,timeout=60)
    (out/(label+'.stdout')).write_text(r.stdout);(out/(label+'.stderr')).write_text(r.stderr)
    receipt={'label':label,'argv':args,'exit':r.returncode,'wall_seconds':time.monotonic()-tick};(out/(label+'.json')).write_text(json.dumps(receipt,indent=2)+'\n');return receipt
assert git('rev-parse','HEAD').strip()==base and not git('status','--porcelain')
assert '## PR-71 ' in Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/PRESUMED_RULINGS.md').read_text()
subprocess.run(command('switch','-c','codex/reassess-visible-fixture-root',base),check=True,capture_output=True)
red=capture('red',['python3','-B','-m','unittest','-v','packages.spine.tests.test_suite_integrity.SuiteIntegrityTest.test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE']);assert red['exit']==1 and 'failures=1' in (out/'red.stderr').read_text()
path='packages/spine/tests/test_reassess_identity_visible.py';p=w/path;before=p.read_text();assert before.count('TENANT')==2
after=before.replace('TENANT','TENANT_UUID');assert after.replace('TENANT_UUID','TENANT')==before
p.write_text(after)
green=capture('green',['python3','-B','-m','unittest','-v','packages.spine.tests.test_suite_integrity','packages.spine.tests.test_reassess_identity_visible','packages.spine.tests.test_reassess_identity.IdentityEvidenceBoundary','packages.spine.tests.test_reason_visible.Predicate','packages.spine.tests.test_reason_visible.NoGateMayGoBackToStrip']);assert green['exit']==0,green
msg=out/'commit-message.txt';msg.write_text('test: distinguish pure tenant fixture from database marker\n\nRename the new pure UUID fixture and its sole reference from TENANT to TENANT_UUID. Preserve every input/assertion and product byte. The unchanged suite guard classifies any TENANT attribute as a DB access marker; no database, skip, exemption or scanner change is added. R12 failure and narrow red/green remain recorded.\n\nLanding-Basis: unattended · ruling100, PR71 · mechanical local fixture correction, separate review owed\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(command('add','--',path),check=True,capture_output=True);r=capture('commit',command('commit','-F',str(msg)));assert r['exit']==0
head=git('rev-parse','HEAD').strip();checks=[]
for label,args in [('map',['python3','-B',str(w/'tools/archmap.py'),'--check']),('all-five',['python3','-B',str(w/'evals/check_landing.py'),'--base',base,'--head',head]),('diff',['git','-C',str(w),'diff','--check',base,head])]:
    r=capture(label,args);checks.append(r);assert r['exit']==0,r
assert git('diff','--name-only',base,head).splitlines()==[path]
assert not git('status','--porcelain')
r={'base':base,'head':head,'tree':git('rev-parse','HEAD^{tree}').strip(),'at':datetime.now(timezone.utc).isoformat(),'numstat':git('diff','--numstat',base,head),'red':red,'green':green,'checks':checks,'mechanical_reverse_byte_equality':True,'scope':'one new pure fixture identifier/reference, all assertions and all other source unchanged; fulloracle still owed'}
(out/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2));print((out/'green.stderr').read_text())
