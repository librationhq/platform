*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,hashlib
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');source='packages/spine/notify/reassess.py';test='packages/spine/tests/test_reassess_rides_order.py';red=json.loads((s/'reassess-rides-red-r1/result.json').read_text());out=s/'reassess-rides-authoring';out.mkdir(exist_ok=False)
def git(*args):return subprocess.check_output(['git','-C',str(w),*args],text=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert red['returncode']==1 and red['reaped'] and red['port_free_after'];assert sha(w/source)==red['product_sha256'] and sha(w/test)==red['test_sha256']
assert git('rev-parse','HEAD').strip()=='425afb52904cb20c3d80e78440d21ded4b5e44f3'
assert git('diff','--name-only')=='' and git('diff','--cached','--name-only')==''
(out/'before-source.py').write_bytes((w/source).read_bytes());(out/'red-tests.py').write_bytes((w/test).read_bytes())
git('add','--',test);ns=git('diff','--cached','--numstat');msg=out/'test-commit.txt'
msg.write_text('test: reproduce rides after replacement and withdrawal\\n\\n'.replace('\\n','\n')+'Two actual real-connection failure witnesses observed stale rides results and durable addition/reassessment rows after newer approval or named withdrawal won. The unchanged product produced two assertion failures, no errors. Additional finite controls specify both lock orders, lawful completion, ordinary app role and caller transaction commit/rollback. All incumbent tests remain unchanged.\n\nWork manifest (git numstat):\n'+ns+'\nLanding-Basis: unattended · ruling100 and PR67 · root ordinary recording-order cure; base and unit reviews owed\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
git('-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg));head=git('rev-parse','HEAD').strip()
(out/'test-commit.json').write_text(json.dumps({'head':head,'at':datetime.now(timezone.utc).isoformat(),'numstat':ns},indent=2)+'\n')
p=w/source;a=p.read_text();start=a.index('            if classification in ("invalidated", "retouch"):\n');end=a.index('                # THE CAS',start);old=a[start:end];lines=old.splitlines(True)
assert len(lines)==14,len(lines)
common='            # PR-67: every recorded result must still name its standing ceremony.\n'+''.join(line[4:] for line in lines[1:])+lines[0]
a=a[:start]+common+a[end:]
note='''**PR-67 — recording-order correction to the PR-66 limit above.**
Every branch now holds the existing parent-first notice lock and revalidates
its exact original approval through recording. Replacement/withdrawal before
that lock refuses a stale rides claim; a later ending waits for the earlier
record. Assessment stays outside this short lock. This does not add parent
base/protect predicates, deduplicate repeated rides, alter the send fence or
claim arbitrary isolation/lock-order guarantees. Caller-owned transactions
still control the durability of nested assessment and recording work.

'''
a=a.replace('**NOT BUILT (named, G-21-gated):**',note+'**NOT BUILT (named, G-21-gated):**',1)
compile(a,str(p),'exec');p.write_text(a);(out/'after-source.py').write_bytes(p.read_bytes())
print(json.dumps({'test_commit':head,'product_sha256':sha(p),'test_sha256':sha(w/test),'at':datetime.now(timezone.utc).isoformat()}))
