"""AST-selected pure functions/expressions only; no controller import or acquisition."""
import ast,copy,hashlib,json,re,time,types
from pathlib import Path
A=Path(__file__).parent;S=A.parent.parent
path=S/'run-namespace-pr57-qualification-4651.py';raw=path.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='ddaa055f15263588724bb8641862326ef40cb6cf037038291bbb82c05b231917'
tree=ast.parse(raw);defs={n.name:n for n in tree.body if isinstance(n,ast.FunctionDef)}
allowed={'need','digest','canonical','strict','process_identity','prefix_records','inspect_scope'}
source_sha='8f7bc96c1b092dfa7abba6b09f779de3c2ed9fc948b20e4917d2418c4aee3a88'
g={'hashlib':hashlib,'json':json,'re':re,'SOURCE_SHA':source_sha}
selected=[copy.deepcopy(defs[name]) for name in sorted(allowed)]
assert all(not n.decorator_list for n in selected)
exec(compile(ast.Module(body=selected,type_ignores=[]),str(path)+'#pure-functions','exec'),g)
audit={'controller_sha256':hashlib.sha256(raw).hexdigest(),'functions':sorted(allowed),
       'excluded':['all module imports/top-level execution','Commands','wall','main','case','snapshot','ready_capture I/O/polling','save','record'],
       'extra_expressions':[],'controller_imported_or_executed':False,'resource_acquisition':False}
def serialize(rows):return b''.join((json.dumps(r,sort_keys=True)+'\n').encode() for r in rows)
def rows():
    common={'attempt':'pr57-fictional-4645-4','source_sha256':source_sha}
    return [dict(common,seq=0,kind='start',scenario='held',namespace='pid:[7645]',supervisor={'pid':1,'start_ticks':30},nonce='7'*32),
            dict(common,seq=1,kind='leader',identity={'pid':3,'start_ticks':31}),
            dict(common,seq=2,kind='launching_closed')]
attempt='pr57-fictional-4645-4'; observations=[]
def case(name,fn,expected,category='determinate',input_value=None):
    try:value=fn();accepted=True;detail=None
    except (ValueError,TypeError,KeyError) as exc:accepted=False;detail=type(exc).__name__+': '+str(exc)
    observations.append(dict(name=name,accepted=accepted,expected=expected,match=accepted==expected,category=category,detail=detail,input=input_value))
def prefix(data):return g['prefix_records'](data,attempt,'held')
start=time.monotonic()
case('lawful three prefix',lambda:prefix(serialize(rows())),True)
case('lawful prefix with complete fourth',lambda:prefix(serialize(rows())+b'{"extra":"suffix handled separately"}\n'),True,'scope')
for index,key,value in [(0,'seq',False),(1,'seq',1.0),(2,'seq',1),(0,'kind','leader'),(1,'kind','launching_closed'),
                        (0,'attempt','foreign'),(1,'source_sha256','a'*64),(0,'scenario','direct'),(0,'namespace','pid:[0]'),
                        (0,'nonce','short'),(0,'extra',True),(1,'extra',True),(2,'extra',True),
                        (0,'supervisor',{'pid':True,'start_ticks':30}),(0,'supervisor',{'pid':1.0,'start_ticks':30}),
                        (0,'supervisor',{'pid':1,'start_ticks':30.0}),(1,'identity',{'pid':3,'start_ticks':29}),
                        (1,'identity',{'pid':3,'start_ticks':31.0}),(1,'identity',{'pid':1,'start_ticks':31})]:
    r=rows();r[index][key]=value;data=serialize(r)
    case(f'prefix {index} {key} {value!r}',lambda:prefix(data),False,input_value=data.decode())
for name,data in [('opaque',b'a\nb\nc\n'),('missing third',serialize(rows()[:2])),('truncated third',serialize(rows())[:-1]),
                  ('noncanonical',serialize(rows()).replace(b'"seq": 0',b'"seq":0',1)),
                  ('duplicate key',serialize(rows()).replace(b'"seq": 0',b'"seq": 8, "seq": 0',1))]:
    case(name,lambda:prefix(data),False,input_value=data.decode())
# Extract exactly the positive flag-comparison AST expression, not case's executable body.
flag_call=next(n for n in ast.walk(defs['case']) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='need' and len(n.args)>1 and isinstance(n.args[1],ast.Constant) and n.args[1].value=='validator flags')
flag_expr=compile(ast.Expression(flag_call.args[0]),str(path)+'#flags','eval')
audit['extra_expressions'].append({'purpose':'validator flags predicate','line':flag_call.lineno,'source':ast.unparse(flag_call.args[0])})
for value in [{'bounded_record_consistent':True,'runtime_qualified':False,'ceremony_complete':False},
              {'bounded_record_consistent':1,'runtime_qualified':0,'ceremony_complete':0},
              {'bounded_record_consistent':1.0,'runtime_qualified':0.0,'ceremony_complete':0.0}]:
    observed=eval(flag_expr,dict(g,validation=json.dumps(value).encode()))
    observations.append(dict(name='flag JSON types '+repr(value),predicate_true=observed,category='boundary',input=value))
# Pure suffix-check slice: lines assignment, length predicate, optional fourth-record check.
ready_body=defs['ready_capture'].body
line_idx=next(i for i,n in enumerate(ready_body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='lines' for t in n.targets))
slice_nodes=ready_body[line_idx:line_idx+3]
assert isinstance(slice_nodes[0],ast.Assign) and isinstance(slice_nodes[1],ast.Expr) and isinstance(slice_nodes[2],ast.If)
suffix_code=compile(ast.Module(body=copy.deepcopy(slice_nodes),type_ignores=[]),str(path)+'#pure-suffix','exec')
audit['extra_expressions'].append({'purpose':'pure suffix slice','lines':[n.lineno for n in slice_nodes],'source':'\n'.join(ast.unparse(n) for n in slice_nodes)})
ready={'fictional':'marker fields were already verified separately'}
expected=g['canonical']({'seq':3,'kind':'ready','attempt':attempt,'source_sha256':source_sha,'marker':ready})
def suffix(data):exec(suffix_code,dict(g,journal=serialize(rows())+data,attempt=attempt,ready=ready))
case('valid complete fourth',lambda:suffix(expected),True)
case('valid partial fourth',lambda:suffix(expected[:12]),True)
case('wrong complete fourth',lambda:suffix(b'CORRUPT\n'),False)
case('wrong incomplete fourth',lambda:suffix(b'CORRUPT'),True,'boundary')
# Pure clock expression with literal virtual time; no signals or waiting.
deadline_expr=defs['ready_capture'].body[0].value
assert isinstance(defs['ready_capture'].body[0],ast.Assign)
deadline=eval(compile(ast.Expression(deadline_expr),str(path)+'#deadline','eval'),{'min':min,'deadline':45.0,'time':types.SimpleNamespace(monotonic=lambda:4.5)})
audit['extra_expressions'].append({'purpose':'ready deadline expression','line':defs['ready_capture'].body[0].lineno,'source':ast.unparse(deadline_expr)})
observations.append(dict(name='virtual start invocation at0, return at4.5',until=deadline,required_from_invocation=10.0,category='boundary'))
# Only the pure elif test/assignment from closure; not the surrounding acquisition body.
branch=next(n for n in ast.walk(defs['case']) if isinstance(n,ast.If) and isinstance(n.test,ast.UnaryOp) and isinstance(n.test.op,ast.Not) and isinstance(n.test.operand,ast.Name) and n.test.operand.id=='create_attempted')
assert len(branch.body)==1 and isinstance(branch.body[0],ast.Assign)
closure_slice=ast.If(test=copy.deepcopy(branch.test),body=copy.deepcopy(branch.body),orelse=[])
closure_code=compile(ast.fix_missing_locations(ast.Module(body=[closure_slice],type_ignores=[])),str(path)+'#closure-elif-only','exec')
local={'create_attempted':False,'result':{'closure_confirmed':False},'commands':types.SimpleNamespace(cli_unclosed=True)}
exec(closure_code,local)
audit['extra_expressions'].append({'purpose':'no-create closure branch only','line':branch.lineno,'source':ast.unparse(closure_slice)})
observations.append(dict(name='no create but owned CLI unclosed',cli_unclosed=True,closure_confirmed=local['result']['closure_confirmed'],category='boundary'))
result={'observations':observations,'count':len(observations),'elapsed_seconds':time.monotonic()-start,
        'mismatches':[o for o in observations if 'match' in o and not o['match']]}
(A/'extraction-audit.json').write_text(json.dumps(audit,indent=2)+'\n')
(A/'pure-observations.json').write_text(json.dumps(result,indent=2)+'\n')
assert not result['mismatches']
verified=[]
for item in json.loads((S/'namespace-pr57-qualification-4651-MANIFEST.json').read_text()):
    data=Path(item['path']).read_bytes();actual=dict(path=item['path'],bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    assert actual==item;verified.append(actual)
(A/'verified-inputs.json').write_text(json.dumps(verified,indent=2)+'\n')
print(json.dumps({'count':result['count'],'seconds':result['elapsed_seconds'],'mismatches':result['mismatches'],
                  'boundaries':[o for o in observations if o['category']=='boundary'],'manifest_entries_verified':len(verified)},indent=2))
