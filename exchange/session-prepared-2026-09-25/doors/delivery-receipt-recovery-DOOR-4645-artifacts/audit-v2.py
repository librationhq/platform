*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Independent source conservation and static checks; no database operations."""
import ast,hashlib,importlib.util,itertools,json,os,subprocess,sys,time
from pathlib import Path
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform');A=Path(__file__).parent;S=A.parent.parent
base='66325fbbc8fe63315f4b5d1f0b1a435d8de3d5c1';head='2e140b58cd1e5432bf1260c780740799262f2356';old='e676fb82bc8238feb1aa0bac975b8d278de42829';red='fab50cd56a2703dc4ed8c9f3385b619ea7f86d73';first='91b29587481936fd17f5983b4c686d94d83c89c1'
prod='packages/spine/notify/send.py';test='packages/spine/tests/test_delivery_receipt_matrix.py';model='packages/spine/tests/delivery_receipt_model.py'
def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
def blob(ref,p):return git('show',ref+':'+p)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def tree(ref):return {r.split(b'\t',1)[1].decode():r.split(b'\t',1)[0].decode() for r in git('ls-tree','-r',ref).splitlines()}
b,h=tree(base),tree(head);changed=[p for p in sorted(set(b)|set(h)) if b.get(p)!=h.get(p)]
assert changed==['ARCHITECTURE_MAP.md',prod,model,test]
def defs(raw):
 text=raw.decode();return {n.name:ast.get_source_segment(text,n) for n in ast.walk(ast.parse(text)) if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def body(raw):return ast.dump(ast.Module(body=ast.parse(raw).body[1:],type_ignores=[]),include_attributes=False)
result={'base':base,'head':head,'tree':git('rev-parse',head+'^{tree}').decode().strip(),'old_paths':len(b),'new_paths':len(h),'changed':changed,
        'unchanged_old_paths':sum(b[p]==h.get(p) for p in b),'numstat':git('diff','--numstat',base,head).decode(),
        'commits':git('log','--reverse','--format=%H%n%an <%ae>%n%cn <%ce>%n%B',base+'..'+head).decode(),
        'witness_first_production_equals_R9':blob(first,prod)==blob(base,prod),'isolated_production_equals_refused':blob(red,prod)==blob(old,prod),
        'witnesses_frozen':all(blob(first,p)==blob(red,p)==blob(head,p) for p in [test,model]),
        'model_AST_equals_refused':body(blob(old,model))==body(blob(head,model)),
        'old_test_paths':len([p for p in b if p.startswith('packages/spine/tests/')]),
        'old_migrations':len([p for p in b if p.startswith('db/migrations/') and p.endswith('.sql')])}
for p in b:
 if p.startswith('packages/spine/tests/') or p.startswith('db/migrations/'):assert b[p]==h[p]
olddefs,newdefs=defs(blob(old,test)),defs(blob(head,test))
oldtests={k:v for k,v in olddefs.items() if k.startswith('test_')}
result['retained_PR58_test_methods']={k:newdefs.get(k)==v for k,v in oldtests.items() if k in newdefs}
result['removed_unadmitted_PR58_methods']=[k for k in oldtests if k not in newdefs]
assert len(result['retained_PR58_test_methods'])==10 and all(result['retained_PR58_test_methods'].values())
assert len(result['removed_unadmitted_PR58_methods'])==1
oldfuncs,newfuncs=defs(blob(old,prod)),defs(blob(head,prod))
result['changed_production_definitions']=[k for k in oldfuncs if oldfuncs[k]!=newfuncs.get(k)]
assert result['changed_production_definitions']==['record_dlr']
oldast=ast.parse(oldfuncs['record_dlr']);newast=ast.parse(newfuncs['record_dlr'])
newfn=newast.body[0];loop=next(n for n in newfn.body if isinstance(n,ast.For));identity=next(n for n in loop.body if isinstance(n,ast.If) and ast.unparse(n.test)=='to == state')
addition=identity.body.pop(0);assert ast.unparse(addition)=="if to == 'carrier_delivered':\n    break"
result['only_added_production_AST_beyond_PR58']=ast.dump(oldast,include_attributes=False)==ast.dump(newast,include_attributes=False);assert result['only_added_production_AST_beyond_PR58']
marker='    if to == "carrier_delivered":\n        # **THE CASCADE FINALLY CANCELS'
cancel=lambda raw:raw.decode().split(marker,1)[1].split('\n\ndef mark_ambiguous',1)[0]
result['cancellation_block_exact']=cancel(blob(old,prod))==cancel(blob(head,prod));assert result['cancellation_block_exact']
contract=json.loads(blob(head,'tools/stranger_sources.json'));assert blob(head,'tools/stranger_sources.json')==blob(base,'tools/stranger_sources.json')
result['source_bindings']=[{'path':p,'sha256':sha(blob(head,p)),'unchanged':blob(head,p)==blob(base,p),'declared_matches':sha(blob(head,p))==d} for p,d in contract['files'].items()]
assert len(result['source_bindings'])==14 and all(r['unchanged'] and r['declared_matches'] for r in result['source_bindings'])
# Literal evidence outcomes written independently; neither production table nor migration is read to derive these.
spec=importlib.util.spec_from_file_location('door4645_receipt_model',W/model);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
admitted={('sms','gateway_accepted','delivered'):'carrier_delivered',('sms','carrier_delivered','delivered'):'carrier_delivered',
          ('sms','gateway_accepted','failed'):'failed',('sms','failed','failed'):'failed',
          ('email','dispatched','delivered'):'gateway_accepted',('email','gateway_accepted','delivered'):'gateway_accepted'}
for state in ('dispatched','gateway_accepted','failed'):
 for word in ('failed','complaint'):admitted[('email',state,word)]='failed'
cells=[]
for channel,state,word in itertools.product(m.CHANNELS,m.STATES,m.EVENTS):
 answer=m.expected(channel,state,word);key=(channel,state,word)
 wanted=(key in admitted,admitted.get(key,state),channel=='email' and word=='complaint')
 assert (answer.admitted,answer.state,answer.suppress)==wanted
 cells.append({'channel':channel,'origin':state,'word':word,'admitted':answer.admitted,'state':answer.state,'suppression':answer.suppress})
result['independent_model_cells']=cells
result['model_summary']={'cells':len(cells),'admitted':sum(c['admitted'] for c in cells),'moves':sum(c['admitted'] and c['state']!=c['origin'] for c in cells),'suppression':sum(c['suppression'] for c in cells)}
M=S/'makers/delivery-receipt-recovery-MAKER-4650-artifacts'
manifest=json.loads((M/'manifest-final.json').read_text())['entries'];verified=[]
for item in manifest:
 raw=Path(item['path']).read_bytes();actual=dict(path=item['path'],bytes=len(raw),sha256=sha(raw));assert actual==item;verified.append(actual)
result['maker_companions_verified']=len(verified)
(A/'maker-verification.json').write_text(json.dumps(verified,indent=2)+'\n')
result['source_hashes']=[{'path':p,'sha256':sha(blob(head,p)),'bytes':len(blob(head,p))} for p in changed]
result['refs']=git('for-each-ref','--format=%(refname) %(objectname)','refs/heads/codex').decode().splitlines()
(A/'source-audit.json').write_text(json.dumps(result,indent=2)+'\n')
(A/'source.diff').write_bytes(git('diff',base,head));(A/'PR58-derivation.diff').write_bytes(git('diff',old,head))
checks=[]
for label,argv in [('all-five',['python3','evals/check_landing.py','--base',base,'--head',head]),('map',['python3','tools/archmap.py','--check']),('diff',['git','diff','--check',base,head])]:
 start=time.monotonic();p=subprocess.run(argv,cwd=W,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'),capture_output=True)
 (A/(label+'.log')).write_bytes(p.stdout+p.stderr);checks.append(dict(label=label,argv=argv,exit=p.returncode,seconds=time.monotonic()-start));assert p.returncode==0
(A/'static-checks.json').write_text(json.dumps(checks,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ['old_paths','new_paths','unchanged_old_paths','old_test_paths','old_migrations','changed_production_definitions','only_added_production_AST_beyond_PR58','model_summary','maker_companions_verified','removed_unadmitted_PR58_methods']},indent=2))
print(json.dumps(checks,indent=2))
