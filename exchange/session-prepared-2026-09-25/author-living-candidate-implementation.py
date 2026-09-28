*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import ast, hashlib, json, shutil, subprocess, time
s=Path(__file__).parent
w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
out=s/'living-candidate-root'
prefix=Path('exchange/session-prepared-2026-09-25')
base='88f9603a54e100d2bef1a866c34fa8f033d4a50b'
witness='aff71b0af4f4a7579242fabd768ec08a255c26fa'
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True)
def capture(label,args):
    start=time.monotonic();r=subprocess.run(args,cwd=w,capture_output=True,text=True,timeout=90)
    (out/(label+'.stdout')).write_text(r.stdout);(out/(label+'.stderr')).write_text(r.stderr)
    receipt={'command':args,'exit':r.returncode,'wall_seconds':time.monotonic()-start}
    (out/(label+'.json')).write_text(json.dumps(receipt,indent=2)+'\n')
    return receipt
assert git('rev-parse','HEAD').strip()==witness and not git('status','--porcelain')
assert hashlib.sha256((w/'packages/spine/tests/test_living_candidate.py').read_bytes()).hexdigest()=='2a064ec431b45dab1198d4b5f2389cee1d5bd907daaeed58830f660c2c67cead'
assert '## PR-70 ' in (c/'exchange/PRESUMED_RULINGS.md').read_text()
red=json.loads((s/'living-candidate-predecessor-red-r1/result.json').read_text())
assert red['reaped'] and red['port_free_after'] and not red['observer_errors'] and all(x['absent'] for x in red['cleanup'])
inv=json.loads((s/'reviewed-local-integration-r13-invocation.json').read_text())
recut=json.loads((out/'recut-r2.json').read_text())
assert inv['source']==base and recut['head']==witness
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
d=c/'exchange/DOCKET-2026-09-26.md'
with d.open('a') as f:
    f.write(f'- ({t}) **R13 actual invocation and PR70 witness re-cut recorded**. Invocation started{inv["started"]}, exact{base}, sole root fulloracle lease still requires actual result/positive closure. PR70 new W2suffix head{witness}/tree{recut["tree"]}, identical30435-byte/20-method witness SHA2a064ec4; original two source picks preserved in recut-r2.json. No DB runtime assigned to candidate during oracle.\n')
for p in (s/'reviewed-local-integration-r13-invocation.json',out/'recut-r2.json',Path(__file__)):
    subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
    f.write(f'|root · R13 actual start and PR70 source work|{t}|GPT-6 Astra xhigh|unavailable|unavailable|Recorded actual invocation and witness-only re-cut; author reader underPR70|20distinctchildren unchanged; no competing DB or status promotion|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
draft=s/'living-candidate-implementation-draft.py';raw=draft.read_bytes();ast.parse(raw)
p=w/'packages/spine/notify/living_candidate.py';assert not p.exists();p.write_bytes(raw)
(w/'ARCHITECTURE_MAP.md').write_bytes(subprocess.check_output(['python3','-B',str(w/'tools/archmap.py')],cwd=w))
r=capture('inputs-green-r1',['python3','-B','-m','unittest','-v','packages.spine.tests.test_living_candidate.LivingCandidateInputs'])
print(json.dumps(r));print((out/'inputs-green-r1.stderr').read_text());assert r['exit']==0
checks=[]
for label,args in [('implementation-map-r1',['python3','-B',str(w/'tools/archmap.py'),'--check']),('implementation-diff-r1',['git','-C',str(w),'diff','--check'])]:
    q=capture(label,args);checks.append(q);assert q['exit']==0,q
result={'at':datetime.now(timezone.utc).isoformat(),'witness_head':witness,'base':base,'product_bytes':len(raw),'product_sha256':hashlib.sha256(raw).hexdigest(),'pure_input_checks':r,'checks':checks,'numstat_unstaged':git('diff','--numstat'),'runtime':'Only two pure input methods; DB acquisition tests await positive fulloracle closure and new lease','independent_review':'owed'}
(out/'implementation-authored-r1.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
