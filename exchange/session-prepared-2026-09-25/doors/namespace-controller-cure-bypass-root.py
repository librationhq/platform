"""AST-selected pure helpers + inert case fault model; never import/run controller."""
from pathlib import Path
import ast, json, hashlib, re, time, os, contextlib, copy
s=Path(__file__).parent.parent;p=s/'run-namespace-pr57-qualification-4651-r2.py'
raw=p.read_bytes();sha=hashlib.sha256(raw).hexdigest();assert sha=='46ae08492df882373acb0935b7aef8d73943045a3606a62f9245cebdc524a174'
tree=ast.parse(raw);names={'need','digest','canonical','strict','process_identity','prefix_records'}
nodes=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in names];assert len(nodes)==len(names)
scope={'json':json,'hashlib':hashlib,'re':re,'SOURCE_SHA':'8f7bc96c1b092dfa7abba6b09f779de3c2ed9fc948b20e4917d2418c4aee3a88'}
exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),str(p)+'::pure-selected','exec'),scope)
context={'attempt':'root-controller-fictional','source_sha256':scope['SOURCE_SHA'],'scenario':'held','nonce':'a'*32,'namespace':'pid:[2026]','supervisor':{'pid':1,'start_ticks':10}}
rows=[{'seq':0,'kind':'start',**context},{'seq':1,'kind':'leader','attempt':context['attempt'],'source_sha256':scope['SOURCE_SHA'],'identity':{'pid':4,'start_ticks':11}},{'seq':2,'kind':'launching_closed','attempt':context['attempt'],'source_sha256':scope['SOURCE_SHA']}]
def encode(rows):return b''.join(scope['canonical'](x) for x in rows)
observations=[]
for name in ['lawful','opaque','bool_seq','float_ticks','stale_leader','wrong_order','unknown_field','duplicate_key','wrong_source','noncanonical']:
 rr=copy.deepcopy(rows)
 if name=='bool_seq':rr[0]['seq']=False
 elif name=='float_ticks':rr[1]['identity']['start_ticks']=11.0
 elif name=='stale_leader':rr[1]['identity']['start_ticks']=9
 elif name=='wrong_order':rr[1]['kind']='launching_closed'
 elif name=='unknown_field':rr[2]['extra']=None
 elif name=='wrong_source':rr[2]['source_sha256']='0'*64
 b=encode(rr)
 if name=='opaque':b=b'opaque\nopaque\nopaque\n'
 elif name=='duplicate_key':b=b.replace(b'"seq": 0',b'"seq": 9, "seq": 0',1)
 elif name=='noncanonical':b=b.replace(b'"seq": 0',b'"seq":0',1)
 try:scope['prefix_records'](b,context['attempt'],'held');accepted=True;error=None
 except (ValueError,KeyError,TypeError) as e:accepted=False;error=str(e)
 observations.append({'case':name,'expected':name=='lawful','accepted':accepted,'matches':accepted==(name=='lawful'),'error':error,'input':b.decode()})
# Execute only the selected case function against inert command/wall/record substitutes.
# It creates fresh scratch directories, but no subprocess, signal, Docker, child or image operation.
root=s/'doors/namespace-controller-cure-root-inert-case';root.mkdir(exist_ok=False)
records=[]
class InertCommands:
 def __init__(self,folder):self.cli_unclosed=False
 def docker(self,args,deadline):
  self.cli_unclosed=True
  raise RuntimeError('simulated pre-create CLI timeout with unresolved owned CLI')
@contextlib.contextmanager
def inert_wall(seconds):yield time.monotonic()+seconds
case_node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='case')
inert={**scope,'Commands':InertCommands,'wall':inert_wall,'record':lambda path,value:records.append({'path':str(path),'value':copy.deepcopy(value)}),'time':time,'os':os}
exec(compile(ast.fix_missing_locations(ast.Module(body=[case_node],type_ignores=[])),str(p)+'::inert-case','exec'),inert)
result=inert['case'](None,1,'direct','positive',root,'inert-only','sha256:'+'b'*64,root/'not-read.py')
assert result['case_expectation_met'] is False and result['cli_unclosed'] is True and result['closure_confirmed'] is False
report={'controller_sha256':sha,'scope':'No whole module import/execution. Only six selected pure helpers and one case function with inert commands/wall/records; scratch directory creation only. Fault injection is a control-flow model, never measured process closure.','prefix_cases':observations,'prefix_mismatches':[x['case'] for x in observations if not x['matches']],'closure_fault_model':result,'required_result':'closure_confirmed must be false when the owned CLI closure is unresolved','qualified':False}
(s/'doors/namespace-controller-cure-bypass-root-observations.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
