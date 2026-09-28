"""AST pure predicates only. Never import controller or execute acquisition/timers."""
import argparse, ast, copy, hashlib, json, re, time, types
from pathlib import Path
parser=argparse.ArgumentParser();parser.add_argument('--source',required=True);parser.add_argument('--output',required=True)
a=parser.parse_args();p=Path(a.source);raw=p.read_bytes();tree=ast.parse(raw)
defs={n.name:n for n in tree.body if isinstance(n,ast.FunctionDef)}
is_r2='validate_positive_flags' in defs
sha='8f7bc96c1b092dfa7abba6b09f779de3c2ed9fc948b20e4917d2418c4aee3a88'
g={'json':json,'hashlib':hashlib,'re':re,'SOURCE_SHA':sha}
allowed={'need','canonical','strict','process_identity','prefix_records'}
if is_r2:allowed|={'ready_in_budget','validate_positive_flags','validate_ready_suffix'}
selected=[copy.deepcopy(defs[n]) for n in sorted(allowed)]
assert all(not n.decorator_list for n in selected)
exec(compile(ast.Module(body=selected,type_ignores=[]),str(p)+'#pure-selected','exec'),g)
audit={'source_sha256':hashlib.sha256(raw).hexdigest(),'selected_pure_functions':sorted(allowed),'slices':[],
       'excluded':['all module imports/top-level execution','Commands','wall','main','case whole body','ready_capture whole body','snapshot','save','record'],
       'whole_controller_imported_or_run':False,'subprocess_signal_wall_or_runtime':False}
def code_slice(nodes,label):
    nodes=copy.deepcopy(nodes)
    audit['slices'].append({'name':label,'source_lines':[[n.lineno,n.end_lineno] for n in nodes], 'source':'\n'.join(ast.unparse(n) for n in nodes)})
    return compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),str(p)+'#'+label,'exec')
observations=[]
started=time.perf_counter()
def trial(name,fn,expected=True,inputs=None):
    try:value=fn();accepted=True;error=None
    except (ValueError,TypeError,KeyError,AssertionError) as exc:value=None;accepted=False;error=repr(exc)
    observations.append({'case':name,'accepted':accepted,'expected':expected,'match':accepted==expected,'input':inputs,'value':value,'error':error})
# Original AST readiness anchor, or r2's case-start anchored expression. Clocks are inert literals.
if is_r2:
    anchor=next(n for n in ast.walk(defs['case']) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='ready_until' for t in n.targets))
else:anchor=defs['ready_capture'].body[0]
audit['slices'].append({'name':'deadline anchor','source_lines':[[anchor.lineno,anchor.end_lineno]],'source':ast.unparse(anchor)})
anchor_code=compile(ast.Expression(copy.deepcopy(anchor.value)),str(p)+'#anchor','eval')
for return_at, case_until, expected in [(104.5,145.0,110.0),(100.0,145.0,110.0),(104.5,107.0,107.0)]:
    def check_anchor(return_at=return_at,case_until=case_until,expected=expected):
        value=eval(anchor_code,{'min':min,'deadline':case_until,'start_invoked':100.0,'time':types.SimpleNamespace(monotonic=lambda:return_at)})
        assert value==expected,(value,expected)
        return value
    trial('anchor return='+str(return_at)+' case='+str(case_until),check_anchor,inputs={'start':100,'return':return_at,'case_deadline':case_until,'expected_until':expected})
# Old already-present marker skips the only original deadline check; no actual filesystem/read/sleep.
old_loop=None
if not is_r2:
    loop=next(n for n in defs['ready_capture'].body if isinstance(n,ast.While))
    old_loop=code_slice([loop],'already-present readiness loop')
for phase in ['entry','acceptance','intervention']:
    for now,expected in [(109.999,True),(110.0,False),(111.0,False)]:
        def check_time(now=now):
            if is_r2:g['ready_in_budget'](110.0,now)
            else:
                # Virtual marker always exists: exactly the original loop's zero-iteration path.
                exec(old_loop,{**g,'run':Path('/fictional/no-read'),'until':110.0,
                    'os':types.SimpleNamespace(path=types.SimpleNamespace(lexists=lambda _:True)),
                    'time':types.SimpleNamespace(monotonic=lambda:now,sleep=lambda _:(_ for _ in ()).throw(AssertionError('polling forbidden')))})
        trial('ready '+phase+' at '+str(now),check_time,expected,{'until':110,'now':now,'model':'same exact original absent-entry-check path; r2 shared pure guard'})
# Exact original public flags predicate, or r2 helper with independently chosen JSON inputs.
if not is_r2:
    call=next(n for n in ast.walk(defs['case']) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='need' and len(n.args)>1 and isinstance(n.args[1],ast.Constant) and n.args[1].value=='validator flags')
    flag_code=code_slice([ast.Expr(value=call,lineno=call.lineno,col_offset=call.col_offset,end_lineno=call.end_lineno,end_col_offset=call.end_col_offset)],'flags predicate')
def flags(data):
    if is_r2:g['validate_positive_flags'](data)
    else:exec(flag_code,{**g,'validation':data})
valid={'bounded_record_consistent':True,'runtime_qualified':False,'ceremony_complete':False}
trial('exact lawful boolean flags',lambda:flags(json.dumps(valid).encode()))
for key,value in [('bounded_record_consistent',1),('bounded_record_consistent',1.0),('runtime_qualified',0),('runtime_qualified',0.0),('ceremony_complete',0),('ceremony_complete',0.0),('bounded_record_consistent',False),('runtime_qualified',True),('ceremony_complete',True)]:
    data={**valid,key:value}
    trial('flags '+key+'='+repr(value),lambda data=data:flags(json.dumps(data).encode()),False,data)
for label,data in [('extra',dict(valid,extra=False)),('missing',{k:v for k,v in valid.items() if k!='ceremony_complete'}),('array',[]),('null',None)]:
    trial('flags '+label,lambda data=data:flags(json.dumps(data).encode()),False,data)
dup=b'{"bounded_record_consistent":true,"runtime_qualified":false,"runtime_qualified":false,"ceremony_complete":false}'
trial('flags duplicate',lambda:flags(dup),False,dup.decode())
# Exact pure no-create branch; no Commands/case/wall or directory creation.
branch=next(n for n in ast.walk(defs['case']) if isinstance(n,ast.If) and isinstance(n.test,ast.UnaryOp) and isinstance(n.test.op,ast.Not) and isinstance(n.test.operand,ast.Name) and n.test.operand.id=='create_attempted')
branch_only=ast.If(test=copy.deepcopy(branch.test),body=copy.deepcopy(branch.body),orelse=[],lineno=branch.lineno,col_offset=branch.col_offset,end_lineno=branch.end_lineno,end_col_offset=branch.end_col_offset)
closure_code=code_slice([branch_only],'no-create closure branch only')
for unclosed in [False,True]:
    def closure(unclosed=unclosed):
        local={**g,'create_attempted':False,'commands':types.SimpleNamespace(cli_unclosed=unclosed),'result':{'closure_confirmed':False}}
        exec(closure_code,local)
        assert local['result']['closure_confirmed'] is True
    trial('no-create closure cli_unclosed='+str(unclosed),closure,not unclosed,{'cli_unclosed':unclosed,'container_created':False})
# Literal three-record context/ready shared across suffix cases, not sourced from maker helpers.
attempt='pr57-pure-4651-4'
common={'attempt':attempt,'source_sha256':sha}
rows=[dict(common,seq=0,kind='start',scenario='held',nonce='9'*32,namespace='pid:[24651]',supervisor={'pid':1,'start_ticks':100}),dict(common,seq=1,kind='leader',identity={'pid':2,'start_ticks':101}),dict(common,seq=2,kind='launching_closed')]
prefix=b''.join((json.dumps(x,sort_keys=True)+'\n').encode() for x in rows)
ready={'schema':1,'attempt':attempt,'source_sha256':sha,'scenario':'held','nonce':'9'*32,'namespace':'pid:[24651]','phase':'child-acknowledged-unreleased','supervisor':{'pid':1,'start_ticks':100},'leader':{'pid':2,'start_ticks':101},'prefix_bytes':len(prefix),'prefix_sha256':hashlib.sha256(prefix).hexdigest(),'prefix_records':3}
event={'seq':3,'kind':'ready',**common,'marker':ready}
expected=(json.dumps(event,sort_keys=True)+'\n').encode()
if not is_r2:
    body=defs['ready_capture'].body
    i=next(i for i,n in enumerate(body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='lines' for t in n.targets))
    suffix_code=code_slice(body[i:i+3],'suffix branch only')
def suffix(data):
    if is_r2:g['validate_ready_suffix'](prefix+data,prefix,attempt,ready)
    else:exec(suffix_code,{**g,'journal':prefix+data,'attempt':attempt,'ready':ready})
foreign=expected.replace(attempt.encode(),b'foreign',1)
duplicate=expected.replace(b'"seq": 3',b'"seq": 3, "seq": 3',1)
for label,data,okay in [('empty',b'',True),('one byte',expected[:1],True),('partial',expected[:80],True),('without newline',expected[:-1],True),('full',expected,True),('unrelated partial',b'CORRUPT',False),('unrelated full',b'CORRUPT\n',False),('foreign partial',foreign[:-1],False),('foreign full',foreign,False),('duplicate-key partial',duplicate[:-1],False),('duplicate complete event',expected+expected,False),('extra trailing byte',expected+b'x',False)]:
    trial('suffix '+label,lambda data=data:suffix(data),okay,data.decode())
# Preserve prefix truth controls while probing amended call sites.
trial('prefix lawful',lambda:g['prefix_records'](prefix,attempt,'held'))
for label,mutator in [('leader-before-init',lambda r:r[1]['identity'].update(start_ticks=99)),('float-init',lambda r:r[0]['supervisor'].update(start_ticks=100.0)),('wrong seq',lambda r:r[0].update(seq=False)),('foreign source',lambda r:r[2].update(source_sha256='a'*64))]:
    data=copy.deepcopy(rows);mutator(data);payload=b''.join(g['canonical'](x) for x in data)
    trial('prefix '+label,lambda payload=payload:g['prefix_records'](payload,attempt,'held'),False,payload.decode())
failures=[r['case'] for r in observations if not r['match']]
result={'source':str(p),'sha256':hashlib.sha256(raw).hexdigest(),'mode':'r2' if is_r2 else 'original','count':len(observations),'elapsed_seconds':time.perf_counter()-started,'failed_contract_expectations':failures,'observations':observations,'extraction':audit,'whole_controller_or_runtime_executed':False}
Path(a.output).write_text(json.dumps(result,indent=2,default=lambda value: {'bytes_hex':value.hex()} if isinstance(value,bytes) else repr(value))+'\n')
print(json.dumps({k:result[k] for k in ['source','sha256','mode','count','elapsed_seconds','failed_contract_expectations']},indent=2))
raise SystemExit(1 if failures else 0)
