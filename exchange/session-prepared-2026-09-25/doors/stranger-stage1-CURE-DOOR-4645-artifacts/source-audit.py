*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import ast,hashlib,json,re,subprocess
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform');O=Path(__file__).parent
BASE='ac26388c7d8173a6d0942dbbfb351a58ace913b3';OLD='3a1c4021734d4eb02f7c47e78657bf5be7237631';HEAD='cc50e961636cac641338655e141c9eab8302ec02'
def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
def sha(b):return hashlib.sha256(b).hexdigest()
assert git('rev-parse','HEAD').decode().strip()==HEAD and not git('status','--porcelain')
contract=json.loads(git('show',HEAD+':tools/stranger_sources.json'));oldcontract=json.loads(git('show',OLD+':tools/stranger_sources.json'));assert contract['required_ids']==oldcontract['required_ids'];binding=[];fixtures=[]
for name,expected in contract['files'].items():
 b=git('show',HEAD+':'+name);assert sha(b)==expected;binding.append(dict(path=name,sha256=expected,changed=oldcontract['files'][name]!=expected))
 if name.endswith('test_living_loop.py') or '/test_journey_' in name:
  old=git('show',OLD+':'+name);base=git('show',BASE+':'+name);assert b==old
  s=b.decode().replace('\n\nfrom packages.spine.tests import stranger_capture as capture\n','\n')
  s=''.join(l for l in s.splitlines(keepends=True) if not l.strip().startswith(('capture_before = capture.before_response(','capture.response(','capture.before_invocation(','capture.invocation(')))
  s=re.sub(r'(        )captured_response = (self\.client\.get\([^\n]+\))\n        bundle = captured_response\.json\(\)',r'\1bundle = \2.json()',s)
  assert s.encode()==base
  fixtures.append(dict(path=name,unchanged_from_original_candidate=True,base_bytes_restored=True,sha256=sha(b),base_sha256=sha(base)))
assert len(binding)==14 and sum(x['changed'] for x in binding)==2 and len(fixtures)==6
# Public callback bodies are unchanged and each preserves one direct super call.
cur=ast.parse(git('show',HEAD+':tools/stranger.py'));prior=ast.parse(git('show',OLD+':tools/stranger.py'))
a=next(x for x in cur.body if isinstance(x,ast.ClassDef) and x.name=='ReplayResult');b=next(x for x in prior.body if isinstance(x,ast.ClassDef) and x.name=='ReplayResult');assert ast.dump(a)==ast.dump(b)
# Safe selection's previously read imports/setup code is byte-identical.
unchanged=[]
for name in ('packages/spine/tests/test_suite_integrity.py','packages/spine/tests/test_tenancy_guard.py','packages/spine/tests/db_util.py','packages/spine/tests/__init__.py'):
 assert git('show',OLD+':'+name)==git('show',HEAD+':'+name);unchanged.append(name)
r=dict(source=HEAD,base=BASE,original=OLD,bindings=binding,fixtures=fixtures,result_class_unchanged=True,static_classification_sources_unchanged=unchanged,numstat=git('diff','--numstat',OLD,HEAD).decode(),commits=git('log','--format=%H %s','--reverse',OLD+'..'+HEAD).decode())
(O/'source-audit.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
