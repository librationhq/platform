# ACT0 support incumbent baseline — complete proposed pure operation

UNRUN and UNARMED. D made this finite source proposal; B/root must inspect all literal bytes and the source before any dispatch. Only BaselinePlanning B01/B02 are selected. FutureOwner/FutureCapture and F's future helper/collector/runner are NOT selected or imported. No discovery, real subprocess/Docker/SQL/socket, provider or Q44 consumer is reached by the incumbent source; the exact whole helper is compiled into a disclosed private temporary module. The actual subprocess.run boundary is strictly intercepted and time.sleep has a disclosed no-delay interception. Synthetic filesystem/env/migrations are owned unit fixtures only. The first control must complete its five planned commands; the second must complete the same actual five intentions despite explicitly incomplete ACT opt-in, then fail the no-acquisition assertion. No setup/import/missing-API/fake-boundary failure can count as intended red. The full native unittest traceback and actual planned argv/stdin hashes remain for independent root classification.

The child retains native1 for the intended AssertionError. Parent native0 with BASELINE_CAPTURED means complete recorded expected baseline evidence, NOT a passing test, repaired support or ACT red acceptance. Any other failure/exit/inventory, missing callbacks, setup exception, supervision or capture failure remains nonpositive. The actual future reviewer must check the failure location, source guard and recorded command sequence, not trust the summary label.

Exact fixed interpreter is the already qualified CPython3.14.3 binary (52448/cbf84109626aa1013bbe408fbb9590bd0f1c1548f038b2221c6b8b87de26ca43); -I -S -B, env cleared except LC_ALL=C, cwd/private/tmp, DEVNULL and new child sessions. Reuse of Q01's inspected custody pattern is explicit: new source/selector/expected native1 predicate and new homes only, with unchanged 15/2/2 child/TERM/KILL grace and30 outer observation. These are proposed bounds needing their own R209 binding; prior Q01 registration is not this dispatch. No old Q01 home/receipt is reused. Homes /private/tmp/libration-act0-support-baseline-run-20261004 and /private/tmp/libration-act0-support-baseline-outer-20261004 are prospective only; neither was created or probed by this authoring act. Acquisition is exclusive0700 with four O_EXCL0600 files in each home. A live child stays owed; timeout cannot pass; the outer never signals the parent. No alternate home, adoption, cleanup/record recreation or retry.

## Complete child

```python
import sys
if not (sys.flags.isolated==1 and sys.flags.no_site==1 and sys.dont_write_bytecode):raise SystemExit(2)
import builtins,hashlib,json,time,traceback,types,unittest
from pathlib import Path
SOURCE=Path('/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/witnesses/act0-owned-support-2026-10-04/test_act0_owned_support.py')
SOURCE_SHA='59d9582c4df452bd93716710741dac32bba3db790b338519e98f997952d550c3'
SOURCE_BYTES=35348
BINARY=Path('/opt/homebrew/Cellar/python@3.14/3.14.3_1/Frameworks/Python.framework/Versions/3.14/bin/python3.14')
BINARY_SHA='cbf84109626aa1013bbe408fbb9590bd0f1c1548f038b2221c6b8b87de26ca43'
NAME='act0_support_baseline'
METHODS=['test_B01_unselected_incumbent_planning_positive','test_B02_explicit_partial_ACT_must_not_acquire']
ids=[NAME+'.BaselinePlanning.'+n for n in METHODS]
r={'schema_version':1,'decision':'SETUP_FAILURE','source_sha256':SOURCE_SHA,'tests_run':0,
   'callbacks':[],'failures':[],'errors':[],'skipped':0,'expected_failures':0,'unexpected_successes':0,
   'observations':{},'elapsed_seconds':None}
start=time.monotonic();code=2;real_import=builtins.__import__;module=None
try:
    if Path(sys.executable).resolve(strict=True)!=BINARY or tuple(sys.version_info[:3])!=(3,14,3):raise RuntimeError('INTERPRETER_IDENTITY')
    if hashlib.sha256(BINARY.read_bytes()).hexdigest()!=BINARY_SHA:raise RuntimeError('INTERPRETER_DIGEST')
    raw=SOURCE.read_bytes()
    if len(raw)!=SOURCE_BYTES or hashlib.sha256(raw).hexdigest()!=SOURCE_SHA:raise RuntimeError('SOURCE_IDENTITY')
    def bounded_import(name,*args,**kw):
        if name.split('.')[0] in ('packages','psycopg','fastapi'):raise RuntimeError('FORBIDDEN_FIXTURE_IMPORT')
        return real_import(name,*args,**kw)
    builtins.__import__=bounded_import
    if NAME in sys.modules:raise RuntimeError('MODULE_COLLISION')
    module=types.ModuleType(NAME);module.__file__=str(SOURCE);sys.modules[NAME]=module
    exec(compile(raw,str(SOURCE),'exec'),module.__dict__)
    class Observed(unittest.TextTestResult):
        def startTest(self,test):r['callbacks'].append({'kind':'start','id':test.id()});super().startTest(test)
        def addSuccess(self,test):r['callbacks'].append({'kind':'success','id':test.id()});super().addSuccess(test)
        def addFailure(self,test,err):r['callbacks'].append({'kind':'failure','id':test.id(),'type':err[0].__name__});super().addFailure(test,err)
        def addError(self,test,err):r['callbacks'].append({'kind':'error','id':test.id(),'type':err[0].__name__});super().addError(test,err)
        def stopTest(self,test):r['callbacks'].append({'kind':'stop','id':test.id()});super().stopTest(test)
    selected=[module.BaselinePlanning(n) for n in METHODS]
    if [t.id() for t in selected]!=ids:raise RuntimeError('SELECTOR_IDENTITY')
    result=unittest.TextTestRunner(verbosity=2,resultclass=Observed).run(unittest.TestSuite(selected))
    r.update(tests_run=result.testsRun,failures=[t.id() for t,_ in result.failures],errors=[t.id() for t,_ in result.errors],
       skipped=len(result.skipped),expected_failures=len(result.expectedFailures),unexpected_successes=len(result.unexpectedSuccesses),
       observations=module.BASELINE_OBSERVATIONS)
    expected=[{'kind':'start','id':ids[0]},{'kind':'success','id':ids[0]},{'kind':'stop','id':ids[0]},
       {'kind':'start','id':ids[1]},{'kind':'failure','id':ids[1],'type':'AssertionError'},{'kind':'stop','id':ids[1]}]
    evidence=(set(r['observations'])==set(ids) and all(v['source_sha256']==module.BASELINE_SHA and
        v['real_native_calls']==0 and len(v['native_intents'])==5 for v in r['observations'].values()) and
        r['observations'][ids[0]]['malformed_selection'] is False and r['observations'][ids[1]]['malformed_selection'] is True)
    valid=(r['tests_run']==2 and r['callbacks']==expected and r['failures']==[ids[1]] and not r['errors'] and
        not any(r[k] for k in ('skipped','expected_failures','unexpected_successes')) and evidence)
    if valid:r['decision']='INCUMBENT_RED_CANDIDATE';code=1
    else:r['decision']='SETUP_OR_INVENTORY_FAILURE';code=2
except BaseException as exc:
    traceback.print_exc();r['setup_exception_type']=type(exc).__name__
finally:
    builtins.__import__=real_import
    if module is not None and sys.modules.get(NAME) is module:del sys.modules[NAME]
    r['elapsed_seconds']=time.monotonic()-start
    print(json.dumps(r,sort_keys=True,separators=(',',':'),allow_nan=False),flush=True)
raise SystemExit(code)
```

## Complete controlling parent

```python
import sys
if not (sys.flags.isolated == 1 and sys.flags.no_site == 1 and sys.dont_write_bytecode):
    raise SystemExit(2)
import hashlib, json, os, signal, subprocess, time
from pathlib import Path
BINARY = Path('/opt/homebrew/Cellar/python@3.14/3.14.3_1/Frameworks/Python.framework/Versions/3.14/bin/python3.14')
BINARY_SHA = 'cbf84109626aa1013bbe408fbb9590bd0f1c1548f038b2221c6b8b87de26ca43'
SOURCE = Path('/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/witnesses/act0-owned-support-2026-10-04/test_act0_owned_support.py')
SOURCE_SHA = '59d9582c4df452bd93716710741dac32bba3db790b338519e98f997952d550c3'
OUT = Path('/private/tmp/libration-act0-support-baseline-run-20261004')
CHILD = "import sys\nif not (sys.flags.isolated==1 and sys.flags.no_site==1 and sys.dont_write_bytecode):raise SystemExit(2)\nimport builtins,hashlib,json,time,traceback,types,unittest\nfrom pathlib import Path\nSOURCE=Path('/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/witnesses/act0-owned-support-2026-10-04/test_act0_owned_support.py')\nSOURCE_SHA='59d9582c4df452bd93716710741dac32bba3db790b338519e98f997952d550c3'\nSOURCE_BYTES=35348\nBINARY=Path('/opt/homebrew/Cellar/python@3.14/3.14.3_1/Frameworks/Python.framework/Versions/3.14/bin/python3.14')\nBINARY_SHA='cbf84109626aa1013bbe408fbb9590bd0f1c1548f038b2221c6b8b87de26ca43'\nNAME='act0_support_baseline'\nMETHODS=['test_B01_unselected_incumbent_planning_positive','test_B02_explicit_partial_ACT_must_not_acquire']\nids=[NAME+'.BaselinePlanning.'+n for n in METHODS]\nr={'schema_version':1,'decision':'SETUP_FAILURE','source_sha256':SOURCE_SHA,'tests_run':0,\n   'callbacks':[],'failures':[],'errors':[],'skipped':0,'expected_failures':0,'unexpected_successes':0,\n   'observations':{},'elapsed_seconds':None}\nstart=time.monotonic();code=2;real_import=builtins.__import__;module=None\ntry:\n    if Path(sys.executable).resolve(strict=True)!=BINARY or tuple(sys.version_info[:3])!=(3,14,3):raise RuntimeError('INTERPRETER_IDENTITY')\n    if hashlib.sha256(BINARY.read_bytes()).hexdigest()!=BINARY_SHA:raise RuntimeError('INTERPRETER_DIGEST')\n    raw=SOURCE.read_bytes()\n    if len(raw)!=SOURCE_BYTES or hashlib.sha256(raw).hexdigest()!=SOURCE_SHA:raise RuntimeError('SOURCE_IDENTITY')\n    def bounded_import(name,*args,**kw):\n        if name.split('.')[0] in ('packages','psycopg','fastapi'):raise RuntimeError('FORBIDDEN_FIXTURE_IMPORT')\n        return real_import(name,*args,**kw)\n    builtins.__import__=bounded_import\n    if NAME in sys.modules:raise RuntimeError('MODULE_COLLISION')\n    module=types.ModuleType(NAME);module.__file__=str(SOURCE);sys.modules[NAME]=module\n    exec(compile(raw,str(SOURCE),'exec'),module.__dict__)\n    class Observed(unittest.TextTestResult):\n        def startTest(self,test):r['callbacks'].append({'kind':'start','id':test.id()});super().startTest(test)\n        def addSuccess(self,test):r['callbacks'].append({'kind':'success','id':test.id()});super().addSuccess(test)\n        def addFailure(self,test,err):r['callbacks'].append({'kind':'failure','id':test.id(),'type':err[0].__name__});super().addFailure(test,err)\n        def addError(self,test,err):r['callbacks'].append({'kind':'error','id':test.id(),'type':err[0].__name__});super().addError(test,err)\n        def stopTest(self,test):r['callbacks'].append({'kind':'stop','id':test.id()});super().stopTest(test)\n    selected=[module.BaselinePlanning(n) for n in METHODS]\n    if [t.id() for t in selected]!=ids:raise RuntimeError('SELECTOR_IDENTITY')\n    result=unittest.TextTestRunner(verbosity=2,resultclass=Observed).run(unittest.TestSuite(selected))\n    r.update(tests_run=result.testsRun,failures=[t.id() for t,_ in result.failures],errors=[t.id() for t,_ in result.errors],\n       skipped=len(result.skipped),expected_failures=len(result.expectedFailures),unexpected_successes=len(result.unexpectedSuccesses),\n       observations=module.BASELINE_OBSERVATIONS)\n    expected=[{'kind':'start','id':ids[0]},{'kind':'success','id':ids[0]},{'kind':'stop','id':ids[0]},\n       {'kind':'start','id':ids[1]},{'kind':'failure','id':ids[1],'type':'AssertionError'},{'kind':'stop','id':ids[1]}]\n    evidence=(set(r['observations'])==set(ids) and all(v['source_sha256']==module.BASELINE_SHA and\n        v['real_native_calls']==0 and len(v['native_intents'])==5 for v in r['observations'].values()) and\n        r['observations'][ids[0]]['malformed_selection'] is False and r['observations'][ids[1]]['malformed_selection'] is True)\n    valid=(r['tests_run']==2 and r['callbacks']==expected and r['failures']==[ids[1]] and not r['errors'] and\n        not any(r[k] for k in ('skipped','expected_failures','unexpected_successes')) and evidence)\n    if valid:r['decision']='INCUMBENT_RED_CANDIDATE';code=1\n    else:r['decision']='SETUP_OR_INVENTORY_FAILURE';code=2\nexcept BaseException as exc:\n    traceback.print_exc();r['setup_exception_type']=type(exc).__name__\nfinally:\n    builtins.__import__=real_import\n    if module is not None and sys.modules.get(NAME) is module:del sys.modules[NAME]\n    r['elapsed_seconds']=time.monotonic()-start\n    print(json.dumps(r,sort_keys=True,separators=(',',':'),allow_nan=False),flush=True)\nraise SystemExit(code)\n"
ENV = {'LC_ALL': 'C'}
if tuple(sys.version_info[:3]) != (3,14,3) or Path(sys.executable).resolve(strict=True) != BINARY:
    raise SystemExit('parent interpreter identity mismatch')
if hashlib.sha256(BINARY.read_bytes()).hexdigest() != BINARY_SHA:
    raise SystemExit('parent interpreter digest mismatch')
raw = SOURCE.read_bytes()
if len(raw) != 35348 or hashlib.sha256(raw).hexdigest() != SOURCE_SHA:
    raise SystemExit('parent source identity mismatch')
# mkdir itself refuses an existing file/directory/symlink; no adoption or cleanup.
OUT.mkdir(mode=0o700)
def write_new(name, data):
    fd = os.open(OUT/name, os.O_WRONLY|os.O_CREAT|os.O_EXCL, 0o600)
    with os.fdopen(fd,'wb') as target: target.write(data)
def cj(value): return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
def identity(name):
    b = (OUT/name).read_bytes()
    return {'path':name,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
argv = [str(BINARY), '-I', '-S', '-B', '-c', CHILD]
write_new('INVOCATION.json', cj({'schema_version':1,'argv':argv,'cwd':'/private/tmp','env':ENV,
    'stdin':'DEVNULL','start_new_session':True,'source_bytes':35348,'source_sha256':SOURCE_SHA,
    'binary_sha256':BINARY_SHA,'child_driver_sha256':hashlib.sha256(CHILD.encode()).hexdigest(),
    'wall_seconds':15,'term_grace_seconds':2,'kill_grace_seconds':2}))
record = {'schema_version':1,'decision':'SETUP_FAILURE','child_pid':None,'native_exit':None,
          'timed_out':False,'cleanup':'NO_CHILD_STARTED','elapsed_seconds':None}
start = time.monotonic(); proc = None; parent_exit = 2
out_fd=os.open(OUT/'stdout.bin',os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
err_fd=os.open(OUT/'stderr.bin',os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
with os.fdopen(out_fd,'wb') as stdout, os.fdopen(err_fd,'wb') as stderr:
    try:
        proc = subprocess.Popen(argv,cwd='/private/tmp',env=ENV,stdin=subprocess.DEVNULL,
                                stdout=stdout,stderr=stderr,start_new_session=True)
        record['child_pid']=proc.pid
        try:
            record['native_exit']=proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            record['timed_out']=True; record['decision']='TIMEOUT_SETUP_FAILURE'
    except BaseException as exc:
        record['parent_exception_type']=type(exc).__name__
    finally:
        if proc is not None:
            if proc.poll() is None:
                record['cleanup']='RETIREMENT_OWED'
                for sig,grace in ((signal.SIGTERM,2),(signal.SIGKILL,2)):
                    if proc.poll() is not None: break
                    try: os.killpg(proc.pid,sig)
                    except ProcessLookupError: pass
                    except BaseException as exc: record.setdefault('retirement_errors',[]).append(type(exc).__name__)
                    try: proc.wait(timeout=grace)
                    except subprocess.TimeoutExpired: pass
                    except BaseException as exc: record.setdefault('retirement_errors',[]).append(type(exc).__name__)
            record['native_exit']=proc.poll()
            record['cleanup']='CHILD_REAPED' if proc.returncode is not None else 'RETIREMENT_OWED'
record['elapsed_seconds']=time.monotonic()-start
record['raw_captures']=[identity('stdout.bin'),identity('stderr.bin')]
if record['cleanup']=='RETIREMENT_OWED' or record.get('retirement_errors'):
    record['decision']='RETIREMENT_SETUP_FAILURE';parent_exit=3
elif 'parent_exception_type' in record:
    # A late child success never recovers a failed supervisor operation.
    # Native child exit/raw JSON and raw-stream identities stay independently retained.
    record['decision']='SUPERVISOR_SETUP_FAILURE';parent_exit=2
elif not record['timed_out'] and record['native_exit']==1:
    try:
        cr=json.loads((OUT/'stdout.bin').read_bytes())
        ids=['act0_support_baseline.BaselinePlanning.test_B01_unselected_incumbent_planning_positive',
             'act0_support_baseline.BaselinePlanning.test_B02_explicit_partial_ACT_must_not_acquire']
        callbacks=[{'kind':'start','id':ids[0]},{'kind':'success','id':ids[0]},{'kind':'stop','id':ids[0]},
          {'kind':'start','id':ids[1]},{'kind':'failure','id':ids[1],'type':'AssertionError'},{'kind':'stop','id':ids[1]}]
        observations=cr['observations']
        valid=(cr['decision']=='INCUMBENT_RED_CANDIDATE' and cr['tests_run']==2 and cr['source_sha256']==SOURCE_SHA and
          cr['callbacks']==callbacks and cr['failures']==[ids[1]] and cr['errors']==[] and
          not any(cr[k] for k in ('skipped','expected_failures','unexpected_successes')) and
          'setup_exception_type' not in cr and set(observations)==set(ids) and
          all(o['real_native_calls']==0 and o['source_sha256']=='1fdd84c38d3f3dd06b4dbe7dc2e88a8fea40dc52b571e25ff3851365b50c7673' and
              len(o['native_intents'])==5 for o in observations.values()) and
          observations[ids[0]]['malformed_selection'] is False and observations[ids[1]]['malformed_selection'] is True)
        if not valid:raise ValueError('incomplete baseline observation')
        record['child_record']=cr;record['decision']='BASELINE_CAPTURED';parent_exit=0
    except BaseException as exc:
        record['decision']='RESULT_SETUP_FAILURE';record['result_exception_type']=type(exc).__name__
elif not record['timed_out']:
    record['decision']='UNEXPECTED_CHILD_EXIT';parent_exit=2
write_new('RESULT.json',cj(record))
print(json.dumps({'decision':record['decision'],'result':identity('RESULT.json')},sort_keys=True),flush=True)
raise SystemExit(parent_exit)
```

## Complete controlling outer

```python
import sys
if not (sys.flags.isolated==1 and sys.flags.no_site==1 and sys.dont_write_bytecode):
    raise SystemExit(2)
import ast, hashlib, json, os, subprocess, time
from pathlib import Path
BINARY=Path('/opt/homebrew/Cellar/python@3.14/3.14.3_1/Frameworks/Python.framework/Versions/3.14/bin/python3.14')
BINARY_SHA='cbf84109626aa1013bbe408fbb9590bd0f1c1548f038b2221c6b8b87de26ca43'
PROPOSAL=Path('/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/witnesses/act0-owned-support-2026-10-04/BASELINE-RUN-PROPOSAL.md')
PARENT_START=7158
PARENT_END=18085
PARENT_SHA='fbdf68d38757cebe4688507abe72dd98dd778525c4de283f08eb307f93ae569f'
CHILD_SHA='549542c358d8bf1f6f26c0530955e297b385e88009393eb18e5860249d307db6'
OUT=Path('/private/tmp/libration-act0-support-baseline-outer-20261004')
INNER=Path('/private/tmp/libration-act0-support-baseline-run-20261004')
ENV={'LC_ALL':'C'}
if Path(sys.executable).resolve(strict=True)!=BINARY or tuple(sys.version_info[:3])!=(3,14,3):
    raise SystemExit('outer interpreter identity mismatch')
if hashlib.sha256(BINARY.read_bytes()).hexdigest()!=BINARY_SHA:
    raise SystemExit('outer interpreter digest mismatch')
parent=PROPOSAL.read_bytes()[PARENT_START:PARENT_END]
if len(parent)!=PARENT_END-PARENT_START or hashlib.sha256(parent).hexdigest()!=PARENT_SHA:
    raise SystemExit('parent extraction identity mismatch')
tree=ast.parse(parent)
children=[n.value.value for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.value,ast.Constant)
          and isinstance(n.value.value,str) and any(isinstance(t,ast.Name) and t.id=='CHILD' for t in n.targets)]
if len(children)!=1 or len(children[0].encode())!=4537 or hashlib.sha256(children[0].encode()).hexdigest()!=CHILD_SHA:
    raise SystemExit('embedded child identity mismatch')
if os.path.lexists(INNER): raise SystemExit('inner output home already exists; no adoption')
OUT.mkdir(mode=0o700) # Existing file, directory or symlink refuses; no retry.
def cj(value): return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
def write_new(name,data):
    fd=os.open(OUT/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'wb') as target: target.write(data)
def identity(path):
    b=path.read_bytes();return {'path':path.name,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
argv=[str(BINARY),'-I','-S','-B','-c',parent.decode('utf-8')]
write_new('INVOCATION.json',cj({'schema_version':1,'argv':argv,'env':ENV,'cwd':'/private/tmp',
    'stdin':'DEVNULL','start_new_session':True,'parent_span':[PARENT_START,PARENT_END],
    'parent_sha256':PARENT_SHA,'child_sha256':CHILD_SHA,'binary_sha256':BINARY_SHA,
    'outer_wait_seconds':30,'outer_timeout_signals':'NONE'}))
r={'schema_version':1,'decision':'SETUP_FAILURE','parent_pid':None,'parent_native_exit':None,
   'parent_reaped':False,'timed_out':False,'responsibility':'NO_PARENT_STARTED','elapsed_seconds':None}
proc=None;start=time.monotonic();code=2
out_fd=os.open(OUT/'stdout.bin',os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
err_fd=os.open(OUT/'stderr.bin',os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
with os.fdopen(out_fd,'wb') as stdout,os.fdopen(err_fd,'wb') as stderr:
    try:
        proc=subprocess.Popen(argv,cwd='/private/tmp',env=ENV,stdin=subprocess.DEVNULL,
                              stdout=stdout,stderr=stderr,start_new_session=True)
        r['parent_pid']=proc.pid
        try:r['parent_native_exit']=proc.wait(timeout=30)
        except subprocess.TimeoutExpired:r['timed_out']=True
    except BaseException as exc:r['outer_exception_type']=type(exc).__name__
    finally:
        if proc is not None:
            r['parent_native_exit']=proc.poll();r['parent_reaped']=proc.returncode is not None
            r['responsibility']='PARENT_REAPED_INNER_CUSTODY_OWED' if r['parent_reaped'] else 'LIVE_PARENT_RETAINED_BY_EXECUTING_HAND_AND_ROOT'
# No outer signals: even an error/timeout cannot pre-empt parent-owned child retirement.
r['elapsed_seconds']=time.monotonic()-start
r['capture_status']='FINAL_PARENT_STREAMS' if r['parent_reaped'] else 'PARTIAL_AT_OUTER_STOP_OR_NO_PARENT'
r['raw_parent_captures']=[identity(OUT/'stdout.bin'),identity(OUT/'stderr.bin')]
if proc is not None and not r['parent_reaped']:
    r['decision']='LIVE_PARENT_CUSTODY_UNRESOLVED';code=3
elif r.get('outer_exception_type') or r['timed_out']:
    r['decision']='OUTER_SETUP_FAILURE';code=2
elif r['parent_native_exit']!=0:
    r['decision']='NONZERO_PARENT';code=1 if r['parent_native_exit'] is not None else 2
else:
    try:
        announcement=json.loads((OUT/'stdout.bin').read_bytes())
        actual=identity(INNER/'RESULT.json');inner=json.loads((INNER/'RESULT.json').read_bytes())
        if announcement!={'decision':'BASELINE_CAPTURED','result':actual}:raise ValueError('parent result identity mismatch')
        if not (inner['decision']=='BASELINE_CAPTURED' and inner['native_exit']==1 and inner['cleanup']=='CHILD_REAPED'
                and not inner['timed_out'] and not inner.get('retirement_errors') and 'parent_exception_type' not in inner):
            raise ValueError('nonpositive inner operation')
        if inner['raw_captures']!=[identity(INNER/'stdout.bin'),identity(INNER/'stderr.bin')]:
            raise ValueError('inner raw-capture mismatch')
        if inner['child_record']['decision']!='INCUMBENT_RED_CANDIDATE':raise ValueError('nonpositive child record')
        r['inner_result']=actual;r['responsibility']='CREATED_PARENT_AND_CHILD_REAPED_EVIDENCE_RETAINED'
        r['decision']='BASELINE_CAPTURED';code=0
    except BaseException as exc:r['decision']='RESULT_SETUP_FAILURE';r['result_exception_type']=type(exc).__name__;code=2
write_new('RESULT.json',cj(r))
print(json.dumps({'decision':r['decision'],'result':identity(OUT/'RESULT.json')},sort_keys=True),flush=True)
raise SystemExit(code)
```

## Actual native-operation specification, proposed only

The later executor retains the whole verified proposal once, pins its externally supplied whole-file identity, extracts exactly the outer half-open UTF-8 bytes[18131,24029) and verifies 5898 bytes/SHA256f314a7e01fb2622909db2c31aa7f43fdb83a4d65befbeb5ff5c86b529a7efb72. The outer extracts parent[7158,18085), 10927/fbdf68d38757cebe4688507abe72dd98dd778525c4de283f08eb307f93ae569f; its sole CHILD is 4537/549542c358d8bf1f6f26c0530955e297b385e88009393eb18e5860249d307db6. Child/parent both pin the actual full test35348/59d9582c4df452bd93716710741dac32bba3db790b338519e98f997952d550c3. No source extraction/mirroring or self-hash cycle is used; external root dispatch must bind the proposal's final whole digest and all five source package hashes.

Exact native argv is [fixed_binary,'-I','-S','-B','-c',verified_outer.decode('utf-8')], ENV={'LC_ALL':'C'}, cwd/private/tmp, DEVNULL. For shell-backed tool use /usr/bin/env -i LC_ALL=C followed by the fixed binary, -I -S -B -c, mechanically POSIX-single-quoted exact outer bytes, then </dev/null. Surround with single quotes and replace each embedded single quote by the exact shell sequence '"'"'; never JSON/shell-substitution rewrite. Native tool shell/bin/zsh, login=false, tty=false, workdir/private/tmp; no additional kill deadline. Retain actual tool command/native exit/stdout/stderr/elapsed/session without transcript access. If the tool yields a live session, wait for real completion, do not abandon/cancel/replay.

Outer invocation/result and raw parent streams retain actual PID/status/elapsed/custody. Parent invocation/result/raw child streams retain actual native1 and full child observations/callbacks; no exception/timeout/capture failure becomes BASELINE_CAPTURED. The outer joins actual parent announcement, inner result and raw-stream identities. All exact stdout/stderr must stay complete or explicitly partial; a still-live process carries its PID/owner duty and cannot be accepted. Before/after native clocks, tool wall and outer/parent/child monotonic observations are distinct quantities. Failure before acquisition remains actual tool-native failure without a fabricated result. No third driver file, generic executor or support invention at firing is allowed.

All literal sources inertly AST-parsed only. New numerical/binary/import/temporary-fixture/capture bindings and actual modes/native receipts still require B/root review and one separately authorized firing. This package proposes the entire operation, but claims neither execution readiness granted by its maker nor an observed red. New collector/owner controls remain UNRUN until real source/API and the actual runtime closure are supplied; absent future API is setup debt. Q39–Q44 remain unanswered and irrelevant held/native scopes are not released by this pure proposal. Stop for different checking.
