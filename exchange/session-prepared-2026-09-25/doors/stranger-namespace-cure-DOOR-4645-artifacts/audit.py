*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Source/evidence custody checks only. No namespace/daemon/runtime commands."""
import ast, hashlib, json, os, subprocess, time
from pathlib import Path
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform')
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
A=Path(__file__).parent; M=S/'makers/stranger-namespace-CURE-4651-artifacts'
base='24438a0fbbb0a73fbee6b84e607e085f858b1b65'; mid='3c87ab3010ea5fb821c30ec1fb8584010eae588b'; head='452bc9c79443b44a71e70373ec014683884e6b08'
def git(*args): return subprocess.check_output(['git','-C',str(W),*args])
def blob(ref,path):return git('show',ref+':'+path)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def obj(path):
    raw=Path(path).read_bytes();return {'path':str(path),'bytes':len(raw),'sha256':sha(raw)}
def inventory(ref):
    return {r.split(b'\t',1)[1].decode():r.split(b'\t',1)[0].decode() for r in git('ls-tree','-r',ref).splitlines()}
before,after=inventory(base),inventory(head)
changed=[p for p in sorted(set(before)|set(after)) if before.get(p)!=after.get(p)]
assert changed==['packages/spine/tests/test_stranger_namespace.py','tools/STRANGER_NAMESPACE.md','tools/stranger_namespace.py']
checks={'head':head,'base':base,'head_tree':git('rev-parse',head+'^{tree}').decode().strip(),
        'commits':git('rev-list','--reverse',base+'..'+head).decode().splitlines(),
        'old_paths':len(before),'new_paths':len(after),'changed':changed,
        'numstat':git('diff','--numstat',base,head).decode(),
        'identities':git('log','--format=%H%n%an <%ae>%n%cn <%ce>',base+'..'+head).decode()}
assert checks['commits']==[mid,head]
checks['doc_prefix_exact']=blob(head,changed[1]).startswith(blob(base,changed[1]));assert checks['doc_prefix_exact']
def defs(raw):
    text=raw.decode();return {n.name:ast.get_source_segment(text,n) for n in ast.walk(ast.parse(text)) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
olddefs,newdefs=defs(blob(base,changed[0])),defs(blob(head,changed[0]))
checks['old_test_definitions_exact']={k:newdefs.get(k)==v for k,v in olddefs.items()};assert all(checks['old_test_definitions_exact'].values())
prefix=blob(base,changed[0]).split(b'if __name__ == "__main__":')[0]
checks['test_prefix_before_main_exact']=blob(head,changed[0]).startswith(prefix);assert checks['test_prefix_before_main_exact']
def scenarios(raw):
    tree=ast.parse(raw)
    return next(ast.dump(n,include_attributes=False) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='SCENARIOS' for t in n.targets))
checks['original_SCENARIOS_assignment_exact']=scenarios(blob(base,changed[2]))==scenarios(blob(head,changed[2]));assert checks['original_SCENARIOS_assignment_exact']
contract=json.loads(blob(head,'tools/stranger_sources.json'))
checks['binding_contract_exact']=blob(base,'tools/stranger_sources.json')==blob(head,'tools/stranger_sources.json')
checks['fourteen_bindings']=[{'path':p,'old_new_equal':blob(base,p)==blob(head,p),'actual_sha256':sha(blob(head,p)),'contract_declared_sha256':digest} for p,digest in contract['files'].items()]
assert len(checks['fourteen_bindings'])==14 and all(r['old_new_equal'] for r in checks['fourteen_bindings'])
checks['changed_file_hashes']=[{'path':p,'bytes':len(blob(head,p)),'sha256':sha(blob(head,p))} for p in changed]
manifest=json.loads((M/'manifest.json').read_text()); verification=[]
for entry in manifest:
    measured=obj(entry['path']);assert measured==entry;verification.append(measured)
checks['maker_companions_verified']=len(verification)
checks['maker_report']=obj(S/'makers/stranger-namespace-CURE-4651.md')
checks['maker_manifest']=obj(M/'manifest.json')
assert checks['maker_report']['sha256']=='630c902aadc169fe1695e20aca3e738146b71456ad91fe314ebe285aec937b0c'
assert checks['maker_manifest']['sha256']=='e84aa8ade5fbb1b5aad8dd08e62254f89e53434fafb812bf21e02f65cf307b41'
checks['maker_snapshots']={
    'old_tool':(M/'original-24438-tool.py').read_bytes()==blob(base,changed[2]),
    'old_tests':(M/'original-24438-tests.py').read_bytes()==blob(base,changed[0]),
    'intermediate_tool':(M/'helper-red-3c87-tool.py').read_bytes()==blob(mid,changed[2]),
    'first_red_tests':(M/'red-tests-exact.py').read_bytes()==blob(mid,changed[0]),
    'helper_red_tests':(M/'helper-red-tests-exact.py').read_bytes()==blob(head,changed[0]),
    'final_tool':(M/'stranger_namespace.py').read_bytes()==blob(head,changed[2]),
    'final_tests':(M/'test_stranger_namespace.py').read_bytes()==blob(head,changed[0]),
    'final_docs':(M/'STRANGER_NAMESPACE.md').read_bytes()==blob(head,changed[1])}
assert all(checks['maker_snapshots'].values())
checks['prior_refusals']=[obj(S/'doors/stranger-namespace-DOOR-4645.md'),obj(S/'doors/stranger-stage2-synthetic-DOOR-4645.md')]
checks['refs']=git('for-each-ref','--format=%(refname) %(objectname)','refs/heads/codex').decode().splitlines()
(A/'source-audit.json').write_text(json.dumps(checks,indent=2)+'\n')
(A/'maker-companion-verification.json').write_text(json.dumps(verification,indent=2)+'\n')
for ref in [mid,head]: (A/(ref[:8]+'-diff.txt')).write_bytes(git('show','--format=fuller',ref))
commands=[('all-five',['python3','evals/check_landing.py','--base',base,'--head',head]),
          ('map-check',['python3','tools/archmap.py','--check']),
          ('diff-check',['git','diff','--check',base,head])]
outcomes=[]
for name,argv in commands:
    start=time.monotonic();p=subprocess.run(argv,cwd=W,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'),stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    (A/(name+'.log')).write_bytes(p.stdout)
    outcomes.append(dict(name=name,argv=argv,exit=p.returncode,seconds=time.monotonic()-start));assert p.returncode==0
(A/'static-checks.json').write_text(json.dumps(outcomes,indent=2)+'\n')
pins={'CARD_SHA256_lines':[l for l in blob(head,'3_Engineering.md').decode().splitlines() if 'CARD_SHA256' in l],
      'vision_sha256':sha(blob(head,'1_Vision.md')),'checkout_head':git('rev-parse','HEAD').decode().strip(),
      'status':git('status','--porcelain').decode()}
(A/'pins-release.json').write_text(json.dumps(pins,indent=2)+'\n')
assert pins['checkout_head']==head and not pins['status']
print(json.dumps({'inventory':{k:checks[k] for k in ('old_paths','new_paths','changed','maker_companions_verified','maker_snapshots')},'checks':outcomes,'pins':pins},indent=2))
