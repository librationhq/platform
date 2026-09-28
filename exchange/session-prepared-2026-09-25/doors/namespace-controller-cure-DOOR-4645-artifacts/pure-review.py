"""Independent r2 predicates only. No controller import, acquisition or real timers."""
import ast,copy,hashlib,json,re,types,time
from pathlib import Path
A=Path(__file__).parent;S=A.parent.parent
p=S/'run-namespace-pr57-qualification-4651-r2.py';raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='46ae08492df882373acb0935b7aef8d73943045a3606a62f9245cebdc524a174'
t=ast.parse(raw);defs={n.name:n for n in t.body if isinstance(n,ast.FunctionDef)}
allowed={'need','digest','canonical','strict','process_identity','prefix_records','ready_in_budget','validate_positive_flags','validate_ready_suffix'}
source_sha='8f7bc96c1b092dfa7abba6b09f779de3c2ed9fc948b20e4917d2418c4aee3a88'
g={'hashlib':hashlib,'json':json,'re':re,'SOURCE_SHA':source_sha}
sel=[copy.deepcopy(defs[k]) for k in sorted(allowed)];assert all(not n.decorator_list for n in sel)
exec(compile(ast.Module(body=sel,type_ignores=[]),str(p)+'#pure-only','exec'),g)
obs=[];audit={'candidate_sha256':hashlib.sha256(raw).hexdigest(),'allowed_functions':sorted(allowed),'selected_expressions':[],'excluded':['module imports/top-level execution','Commands','wall','main','whole case','ready_capture I/O','snapshot','save','record'],'actual_controller_import_or_run':False,'acquisition':False}
def check(name,fn,want,input=None):
 try:fn();got=True;error=None
 except (ValueError,TypeError,KeyError) as e:got=False;error=str(e)
 obs.append({'name':name,'input':input,'expected_accept':want,'accepted':got,'match':got==want,'error':error})
attempt='pr57-fictional-4645-4'
def rows():
 c={'attempt':attempt,'source_sha256':source_sha}
 return [dict(c,seq=0,kind='start',scenario='held',namespace='pid:[7645]',supervisor={'pid':1,'start_ticks':30},nonce='7'*32),dict(c,seq=1,kind='leader',identity={'pid':3,'start_ticks':31}),dict(c,seq=2,kind='launching_closed')]
def encode(r):return b''.join(g['canonical'](x) for x in r)
def prefix(b):return g['prefix_records'](b,attempt,'held')
check('lawful prefix',lambda:prefix(encode(rows())),True)
for i,k,v in [(0,'seq',False),(1,'seq',1.0),(2,'seq',1),(0,'kind','leader'),(1,'kind','launching_closed'),(0,'attempt','foreign'),(1,'source_sha256','a'*64),(0,'scenario','direct'),(0,'namespace','pid:[0]'),(0,'nonce','short'),(0,'extra',True),(1,'extra',True),(2,'extra',True),(0,'supervisor',{'pid':True,'start_ticks':30}),(0,'supervisor',{'pid':1.0,'start_ticks':30}),(0,'supervisor',{'pid':1,'start_ticks':30.0}),(1,'identity',{'pid':3,'start_ticks':29}),(1,'identity',{'pid':3,'start_ticks':31.0}),(1,'identity',{'pid':1,'start_ticks':31})]:
 r=rows();r[i][k]=v;b=encode(r);check(f'prefix {i} {k} {v!r}',lambda:prefix(b),False,b.decode())
for name,b in [('opaque',b'a\nb\nc\n'),('missing third',encode(rows()[:2])),('truncated third',encode(rows())[:-1]),('noncanonical',encode(rows()).replace(b'"seq": 0',b'"seq":0',1)),('duplicate key',encode(rows()).replace(b'"seq": 0',b'"seq": 8, "seq": 0',1))]:check(name,lambda:prefix(b),False,b.decode())
# Exact flag helper, including duplicate input bytes and nonobject JSON.
flags={'bounded_record_consistent':True,'runtime_qualified':False,'ceremony_complete':False}
check('flags lawful',lambda:g['validate_positive_flags'](json.dumps(flags)),True)
for k in flags:
 for v in ([1,1.0,False,None,'true'] if k=='bounded_record_consistent' else [0,0.0,True,None,'false']):
  f=dict(flags);f[k]=v;check('flags '+k+' '+repr(v),lambda:g['validate_positive_flags'](json.dumps(f)),False,f)
for name,b in [('extra',json.dumps(dict(flags,extra=False))),('missing',json.dumps({'bounded_record_consistent':True,'runtime_qualified':False})),('duplicate',json.dumps(flags).replace('"runtime_qualified": false','"runtime_qualified": false, "runtime_qualified": false')),('list','[]'),('null','null')]:check('flags '+name,lambda:g['validate_positive_flags'](b),False,b)
# Deadline arithmetic extracted before start invocation, only inert numbers.
anchor=next(n for n in defs['case'].body[0:] if False) if False else next(n for n in ast.walk(defs['case']) if isinstance(n,ast.Assign) and any(isinstance(q,ast.Name) and q.id=='ready_until' for q in n.targets))
code=compile(ast.Expression(anchor.value),str(p)+'#ready-anchor','eval');audit['selected_expressions'].append({'line':anchor.lineno,'source':ast.unparse(anchor)})
for deadline,invoked,returned,want in [(45,0,4.5,10),(8,0,4.5,8),(45,0,10,10),(45,3,5,13)]:
 got=eval(code,{'min':min,'deadline':deadline,'start_invoked':invoked});obs.append({'name':'deadline invocation '+repr((deadline,invoked,returned)),'until':got,'expected':want,'match':got==want})
for now,want in [(0,True),(9.999,True),(10,False),(10.001,False),(14.5,False)]:check('budget '+str(now),lambda:g['ready_in_budget'](10,now),want,now)
# No-create branch only, with inert commands; outside try/finally not executed.
branch=next(n for n in ast.walk(defs['case']) if isinstance(n,ast.If) and isinstance(n.test,ast.UnaryOp) and isinstance(n.test.operand,ast.Name) and n.test.operand.id=='create_attempted')
node=ast.If(test=copy.deepcopy(branch.test),body=copy.deepcopy(branch.body),orelse=[])
cc=compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),str(p)+'#no-create-only','exec');audit['selected_expressions'].append({'line':branch.lineno,'source':ast.unparse(node)})
for unclosed in [False,True]:
 env=dict(g,create_attempted=False,result={'closure_confirmed':False},commands=types.SimpleNamespace(cli_unclosed=unclosed))
 check('no-create CLI unclosed '+str(unclosed),lambda:exec(cc,env),not unclosed,unclosed)
 obs.append({'name':'no-create closure value '+str(unclosed),'closure_confirmed':env['result']['closure_confirmed'],'expected':not unclosed,'match':env['result']['closure_confirmed']==(not unclosed)})
# Prefix already parsed; marker correlator remains separate. Exhaust every split of one canonical ready record.
pref=encode(rows());ready={'fictional':'marker validated separately'}
full=g['canonical']({'seq':3,'kind':'ready','attempt':attempt,'source_sha256':source_sha,'marker':ready})
for n in range(len(full)+1):check('lawful suffix split '+str(n),lambda:g['validate_ready_suffix'](pref+full[:n],pref,attempt,ready),True,n)
for name,suffix in [('corrupt',b'CORRUPT'),('wrong incomplete',b'{"wrong":'),('foreign-attempt',full.replace(attempt.encode(),b'foreign')[:-1]),('duplicate-partial',b'{"attempt": "x", "attempt":'),('extra-byte',full+b'x'),('extra-newline',full+b'\n'),('extra-record',full+full),('wrong-full',b'CORRUPT\n')]:check('suffix '+name,lambda:g['validate_ready_suffix'](pref+suffix,pref,attempt,ready),False,suffix.hex())
check('suffix changed original prefix',lambda:g['validate_ready_suffix'](b'wrong'+full,pref,attempt,ready),False)
result={'count':len(obs),'observations':obs,'mismatches':[o for o in obs if not o['match']]}
(A/'pure-observations.json').write_text(json.dumps(result,indent=2)+'\n');(A/'extraction-audit.json').write_text(json.dumps(audit,indent=2)+'\n')
assert not result['mismatches'];print(json.dumps({'count':len(obs),'mismatches':len(result['mismatches']),'canonical_suffix_splits':len(full)+1,'no_actual_controller_run':True}))
