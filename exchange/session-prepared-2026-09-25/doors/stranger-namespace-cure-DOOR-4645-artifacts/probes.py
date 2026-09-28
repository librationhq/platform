*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Independent literal models and local-file helpers; never invoke a supervisor."""
import ast, copy, hashlib, json, os, subprocess, tempfile, time, types
from pathlib import Path
from unittest.mock import patch
W = Path('~/.codex/worktrees/records-part14/Libration AI Platform')
A = Path(__file__).parent
OLD = '24438a0fbbb0a73fbee6b84e607e085f858b1b65'
NEW = '452bc9c79443b44a71e70373ec014683884e6b08'
def module(ref):
    source = subprocess.check_output(['git','-C',str(W),'show',ref+':tools/stranger_namespace.py'])
    m = types.ModuleType('independent_'+ref[:8]); m.__file__ = str(W/'tools/stranger_namespace.py')
    exec(compile(source, ref+':tools/stranger_namespace.py','exec'),m.__dict__)
    return m
old, new = module(OLD), module(NEW)
def canonical(value): return (json.dumps(value,sort_keys=True)+'\n').encode()
def rawrows(rows): return b''.join(canonical(r) for r in rows)
def model(held=False):
    common = {'attempt':'fictional-door-4645','source_sha256':'d'*64}
    parent = {'pid':1,'start_ticks':50}; leader={'pid':7,'start_ticks':55}
    binding = dict(common,scenario='held' if held else 'direct',namespace='pid:[7645]',supervisor=parent,
                   container_id='c'*64,created='2026-09-28T01:02:03Z',image_id='sha256:'+'e'*64,
                   container_state='exited',container_exit_code=0,oom_killed=False)
    rows = [dict(kind='start',scenario=binding['scenario'],namespace=binding['namespace'],supervisor=copy.deepcopy(parent)),
            dict(kind='leader',identity=leader),dict(kind='launching_closed')]
    if held:
        binding['nonce']='9'*32; rows[0]['nonce']='9'*32
    rows=[dict(common,seq=i,**r) for i,r in enumerate(rows)]
    prefix=rawrows(rows)
    ready = dict(schema=1,**{k:binding[k] for k in ('attempt','nonce','source_sha256','scenario','namespace','supervisor')},
                 phase='child-acknowledged-unreleased',leader=leader,prefix_bytes=len(prefix),
                 prefix_sha256=hashlib.sha256(prefix).hexdigest(),prefix_records=3) if held else None
    release=dict(ready,phase='release-held-child',ready_sha256=hashlib.sha256(canonical(ready)).hexdigest()) if held else None
    if held: rows += [dict(common,kind='ready',marker=ready),dict(common,kind='release',marker=release)]
    rows += [dict(common,kind='reaped',identity=leader,exit_code=0),
             dict(common,kind='empty',basis='waitid-ECHILD',launching_closed=True),dict(common,kind='complete')]
    rows=[dict(r,seq=i) for i,r in enumerate(rows)]
    return rows,binding,prefix,ready,release
def validate(m,rows,b):
    raw=rawrows(rows)
    receipt={'schema':1,'attempt':b['attempt'],'source_sha256':b['source_sha256'],
             'events_bytes':len(raw),'events_sha256':hashlib.sha256(raw).hexdigest(),
             'record_count':len(rows),'outcome':'complete'}
    return m.validate_records(raw,receipt,b)
observations=[]
def case(name,fn,expected,kind='determinate'):
    try: value=fn(); accepted=True; detail=value
    except (ValueError,OSError,TypeError,KeyError) as exc: accepted=False; detail=type(exc).__name__+': '+str(exc)
    observations.append(dict(name=name,accepted=accepted,expected=expected,match=accepted==expected,kind=kind,result=detail))
start=time.monotonic()
for label,m in [('old',old),('new',new)]:
    rows,b,*_=model(); case(label+' lawful direct',lambda:validate(m,rows,b),True)
    for field,value in [('pid',True),('pid',1.0),('start_ticks',50.0)]:
        rows,b,*_=model(); rows[0]['supervisor'][field]=value
        case(label+' start '+field+' '+repr(value),lambda:validate(m,rows,b),label=='old')
rows,b,p,r,q=model(True)
case('new held complete',lambda:validate(new,rows,b),True)
for name,indices in [('no-ready',[0,1,2,4,5,6,7]),('no-release',[0,1,2,3,5,6,7]),
                     ('release-before-ready',[0,1,2,4,3,5,6,7]),('duplicate-release',[0,1,2,3,4,4,5,6,7])]:
    rows,b,*_=model(True); bad=[dict(rows[j],seq=i) for i,j in enumerate(indices)]
    case(name,lambda:validate(new,bad,b),False)
for field,value in [('schema',True),('attempt','foreign'),('nonce','1'*32),('namespace','pid:[99]'),
                    ('source_sha256','a'*64),('prefix_records',3.0),('prefix_bytes',True),
                    ('prefix_sha256','0'*64),('extra',0)]:
    rows,b,p,r,q=model(True)
    case('ready '+field,lambda:new.validate_ready(dict(r,**{field:value}),b,r['leader'],p),False)
    case('release '+field,lambda:new.validate_release(dict(q,**{field:value}),r,canonical(r)),False)
for field,value in [('attempt',True),('source_sha256','short'),('namespace','invalid')]:
    rows,b,p,r,q=model(True); b[field]=value; r[field]=value
    case('matching malformed '+field,lambda:new.validate_ready(r,b,r['leader'],p),False)
rows,b,p,r,q=model(True)
case('release wrong ready digest',lambda:new.validate_release(dict(q,ready_sha256='f'*64),r,canonical(r)),False)
case('noncanonical original ready',lambda:new.validate_release(q,r,json.dumps(r).encode()),False)
case('duplicate marker JSON',lambda:new.strict_json(b'{"schema":1,"schema":1}'),False)
case('truncated marker JSON',lambda:new.strict_json(b'{"schema":'),False)
case('ACK complete live',lambda:new.accept_ack(b'READY\n',True),True)
for data,live in [(b'',True),(b'READY',True),(b'READY\nX',True),(b'READY\n',False),(b'READY\n',1)]:
    case('ACK '+repr((data,live)),lambda:new.accept_ack(data,live),False)
case('before deadline',lambda:new.remaining(3,2),True)
case('at deadline',lambda:new.remaining(3,3),False)
case('after deadline',lambda:new.remaining(3,4),False)
with tempfile.TemporaryDirectory(prefix='namespace-door4645-pure-') as d:
    root=Path(d); target=root/'marker.json'
    case('publish fresh',lambda:new.publish_once(target,b'fictional\n'),True)
    case('preexisting marker no overwrite',lambda:new.publish_once(target,b'replacement\n'),False)
    original,owned=new.read_owned(target)
    assert original==b'fictional\n'
    target.rename(root/'retained.json')
    case('renamed promised path absent',lambda:new.check_path(target,owned),False)
    target.write_bytes(original)
    case('replacement same bytes wrong inode',lambda:new.check_path(target,owned),False)
    target.unlink();target.symlink_to(root/'retained.json')
    case('symlink read refuses',lambda:new.read_owned(target),False)
    (root/'release.json').write_bytes(b'preexisting')
    rows,b,p,r,q=model(True)
    with patch.object(new,'await_ack',lambda *a:None),patch.object(new,'child_live',lambda *a:True):
        case('preexisting release before ready (mocked ACK/liveness)',
             lambda:new.held_handshake(root,b,r['leader'],types.SimpleNamespace(pid=7),0,1,lambda *a,**k:None,p),False)
    assert not (root/'ready.json').exists()
# Scope probes have intentional acceptance expectations, not inferred defects.
rows,b,p,r,q=model(True); p=b'opaque-one\nopaque-two\nopaque-three\n'
r.update(prefix_bytes=len(p),prefix_sha256=hashlib.sha256(p).hexdigest())
case('opaque three-line prefix standalone',lambda:new.validate_ready(r,b,r['leader'],p),True,'scope')
rows,b,p,r,q=model(True); r['leader']['start_ticks']=49
case('predating leader standalone',lambda:new.validate_ready(r,b,r['leader'],p),True,'scope')
case('predating leader full records',lambda:validate(new,rows,b),False)
held_ast=ast.parse(new.SCENARIOS['held'])
byte_literals=[n.value.hex() for n in ast.walk(held_ast) if isinstance(n,ast.Constant) and isinstance(n.value,bytes)]
assert set(byte_literals)=={b'READY\n'.hex(),b'GO\n'.hex()}
result={'source_old':OLD,'source_new':NEW,'elapsed_seconds':time.monotonic()-start,
        'cases':observations,'count':len(observations),'mismatches':[o for o in observations if not o['match']],
        'held_child_AST_byte_literals_hex':byte_literals,'actual_child_executed':False,'runtime_lease':False}
(A/'probes.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='cases'},indent=2))
assert not result['mismatches']
