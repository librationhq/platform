*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Independent selected exception/return predicates with inert objects only.
No launcher/controller import, Popen, acquisition, signal, timer or runtime probe.
"""
import ast,copy,hashlib,json,time,types
from pathlib import Path
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad');A=Path(__file__).parent
p=S/'launch-namespace-pr61-root-r1.py';raw=p.read_bytes()
assert len(raw)==4623 and hashlib.sha256(raw).hexdigest()=='9adea08aadc35cc378f8bd0bcd2d7682c0fc6c8007f1fd9c232a43d32fbf6aee'
tree=ast.parse(raw);main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
original=next(n for n in main.body if isinstance(n,ast.Try))
assert len(original.body)==4
assert ast.unparse(original.body[0].value.func)=='subprocess.Popen'
assert ast.unparse(original.body[1].value.func)=='record'
# Deliberately exclude Popen and owned-record acquisition. Keep original communicate,
# reaped assignment, and full exception handler operating only on the fake object.
selected=ast.Try(body=copy.deepcopy(original.body[2:]),handlers=copy.deepcopy(original.handlers),orelse=[],finalbody=[])
code=compile(ast.fix_missing_locations(ast.Module(body=[selected],type_ignores=[])),str(p)+'#inert-communication-handler','exec')
# Constructor/pre-communication failure modeled by one injected raise plus exact handler.
injected=ast.Try(body=[ast.Raise(exc=ast.Name(id='injected_error',ctx=ast.Load()),cause=None)],handlers=copy.deepcopy(original.handlers),orelse=[],finalbody=[])
fault_code=compile(ast.fix_missing_locations(ast.Module(body=[injected],type_ignores=[])),str(p)+'#inert-precommunication-error','exec')
ret=next(n for n in main.body if isinstance(n,ast.Return))
retcode=compile(ast.Expression(copy.deepcopy(ret.value)),str(p)+'#exit-predicate','eval')
# Only the two preflight ifs; no mkdir/save/record/hash read side effect.
preflight=compile(ast.Module(body=copy.deepcopy(main.body[:2]),type_ignores=[]),str(p)+'#inert-preflight','exec')
class ModelTimeout(Exception):
    def __init__(self,message,output=None,stderr=None):super().__init__(message);self.output=output;self.stderr=stderr
class ModelProcess:
    def __init__(self,responses,returncode=0,poll=None,kill_error=None):
        self.responses=list(responses);self.final_returncode=returncode;self.returncode=None;self.poll_result=poll;self.kill_error=kill_error;self.calls=[]
    def communicate(self,timeout):
        self.calls.append(['communicate',timeout]);response=self.responses.pop(0)
        if isinstance(response,BaseException):raise response
        self.returncode=self.final_returncode
        return response
    def poll(self):
        self.calls.append(['poll'])
        if self.poll_result is not None:self.returncode=self.poll_result
        return self.poll_result
    def kill(self):
        self.calls.append(['kill-own-model-child'])
        if self.kill_error:raise self.kill_error
C='c'*64;T='d'*64
observations=[];started=time.perf_counter()
def run(label,process,expected_exit,reaped,expected_out,expected_err,expected_fault,injected_error=None,after=None):
    g={'subprocess':types.SimpleNamespace(TimeoutExpired=ModelTimeout),'process':process,'out':b'','err':b'','fault':None,'own_controller_reaped':False,'injected_error':injected_error}
    exec(fault_code if injected_error else code,g)
    after=after or {'controller_sha256_after':C,'supervisor_sha256_after':T}
    g.update(result=after,CONTROLLER_SHA=C,SOURCE_SHA=T)
    actual=eval(retcode,g)
    row={'case':label,'launcher_exit_predicate':actual,'expected_exit':expected_exit,'own_controller_reaped':g['own_controller_reaped'],'expected_reaped':reaped,'stdout_hex':g['out'].hex(),'stderr_hex':g['err'].hex(),'fault':g['fault'],'calls':process.calls if process else [],'hashes_after':after}
    row['match']=(actual==expected_exit and g['own_controller_reaped'] is reaped and g['out']==expected_out and g['err']==expected_err and (g['fault'] is not None)==expected_fault)
    observations.append(row)
run('ordinary child0 stable hashes',ModelProcess([(b'full-out',b'full-err')]),0,True,b'full-out',b'full-err',False)
run('child nonzero preserved',ModelProcess([(b'out',b'err')],returncode=2),2,True,b'out',b'err',False)
run('timeout then own kill/reap remains refused',ModelProcess([ModelTimeout('420 expired',b'partial',b'partial-err'),(b'partial-final',b'partial-err-final')],returncode=-9),2,True,b'partial-final',b'partial-err-final',True)
run('timeout after child already exited skips kill',ModelProcess([ModelTimeout('late pipes',b'p',b'e'),(b'p-complete',b'e-complete')],returncode=0,poll=0),2,True,b'p-complete',b'e-complete',True)
run('kill failure preserves initial timeout partials',ModelProcess([ModelTimeout('expired',b'p',b'e')],kill_error=OSError('inert kill denial')),2,False,b'p',b'e',True)
run('reap timeout preserves second partials',ModelProcess([ModelTimeout('expired',b'p',b'e'),ModelTimeout('five expired',b'p2',b'e2')]),2,False,b'p2',b'e2',True)
run('reap timeout with no new partial preserves earlier',ModelProcess([ModelTimeout('expired',b'p',b'e'),ModelTimeout('five expired')]),2,False,b'p',b'e',True)
run('reap other failure leaves unresolved',ModelProcess([ModelTimeout('expired',b'p',b'e'),RuntimeError('inert read failure')]),2,False,b'p',b'e',True)
run('keyboard interrupt retained after reap',ModelProcess([KeyboardInterrupt('inert'),(b'available',b'error')],returncode=-9),2,True,b'available',b'error',True)
run('systemexit retained after reap',ModelProcess([SystemExit(7),(b'available',b'')],returncode=-9),2,True,b'available',b'',True)
run('Popen raised with no returned owned object',None,2,False,b'',b'',True,injected_error=OSError('inert constructor failure; ownership uncertain'))
run('owned record failure after constructor returns',ModelProcess([(b'available',b'error')],returncode=-9),2,True,b'available',b'error',True,injected_error=OSError('inert owned record write failed'))
run('controller mutated after child0',ModelProcess([(b'',b'')]),2,True,b'',b'',False,after={'controller_sha256_after':'x'*64,'supervisor_sha256_after':T})
run('supervisor mutated after child0',ModelProcess([(b'',b'')]),2,True,b'',b'',False,after={'controller_sha256_after':C,'supervisor_sha256_after':'x'*64})
for label,c_hash,s_hash,root_exists,output_exists,okay in [('lawful preflight',C,T,False,False,True),('controller mismatch','x',T,False,False,False),('supervisor mismatch',C,'x',False,False,False),('root collision',C,T,True,False,False),('output collision',C,T,False,True,False)]:
    g={'CONTROLLER':'controller','SOURCE':'source','CONTROLLER_SHA':C,'SOURCE_SHA':T,'ROOT':'root','OUTPUT':'output','digest':lambda name:{'controller':c_hash,'source':s_hash}[name],'os':types.SimpleNamespace(path=types.SimpleNamespace(lexists=lambda name:{'root':root_exists,'output':output_exists}[name]))}
    try:exec(preflight,g);accepted=True;error=None
    except ValueError as e:accepted=False;error=str(e)
    observations.append({'case':label,'accepted':accepted,'expected':okay,'match':accepted==okay,'error':error})
# Static full-main statement order: failed writes or after-hash evaluation cannot reach return0.
audit={'source_sha256':hashlib.sha256(raw).hexdigest(),'selected_original_communicate_lines':[[n.lineno,n.end_lineno] for n in original.body[2:]],'exact_handler_lines':[original.handlers[0].lineno,original.handlers[0].end_lineno],'exit_expression':ast.unparse(ret.value),'preflight_lines':[[n.lineno,n.end_lineno] for n in main.body[:2]],'excluded':['all launcher module imports/top-level','actual main body','Popen construction','owned-controller record write','real communicate/poll/kill','filesystem record/digest writes','controller/Docker/runtime'],'selected_inert_code':ast.unparse(selected),'main_top_level_statement_order':[{'line':n.lineno,'type':type(n).__name__,'first_line':ast.unparse(n).splitlines()[0]} for n in main.body],'model_timeout_is_custom_exception':True,'real_signals_timers_or_subprocesses':False}
report={'observations':observations,'count':len(observations),'mismatches':[x['case'] for x in observations if not x['match']],'elapsed_seconds':time.perf_counter()-started,'scope':'Only exact selected exception/return/preflight AST with inert process/path/hash objects. No launcher/controller import or real acquisition/runtime.','runtime_qualified':False}
(A/'extraction-audit.json').write_text(json.dumps(audit,indent=2)+'\n');(A/'observations.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='observations'},indent=2))
assert not report['mismatches']
