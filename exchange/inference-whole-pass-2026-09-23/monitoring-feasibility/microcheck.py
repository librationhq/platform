"""Standalone CPython mechanics only: no repository or third-party import."""
import sys
import json
import threading
import time
import hashlib
from pathlib import Path
m=sys.monitoring;e=m.events;tool=3
assert sys.version_info[:3]==(3,12,14)
assert m.get_tool(tool) is None and sys.getprofile() is None and sys.gettrace() is None
out={'scope':'Synthetic CPython mechanics only; no product evidence','python':sys.version,'checks':{}}
rows=[];body=[];registered=[];codes=[]
def target(x):
    body.append(x)
    return x+1

def event_start(code,offset):
    frame=sys._getframe(1)
    rows.append(('start',code.co_name,frame.f_code is code,frame.f_locals.get('x'),threading.get_ident()))
def event_return(code,offset,value):
    frame=sys._getframe(1)
    rows.append(('return',code.co_name,frame.f_code is code,value,threading.get_ident()))
def callback(ev,fn):
    old=m.register_callback(tool,ev,fn);registered.append(ev);return old
m.use_tool_id(tool,'fictional-stdlib-feasibility')
try:
    callback(e.PY_START,event_start);callback(e.PY_RETURN,event_return)
    codes.append(target.__code__);m.set_local_events(tool,target.__code__,e.PY_START|e.PY_RETURN)
    assert target(7)==8
    child=threading.Thread(target=target,args=(11,));child.start();child.join(2);assert not child.is_alive()
    out['checks']['local_frames_and_threads']={'rows':rows[:],'all_frames_exact':all(x[2]for x in rows),'body':body[:],'global_mask':m.get_events(tool)}
    failures={}
    for name in ('RAISE','PY_UNWIND','EXCEPTION_HANDLED','RERAISE','PY_THROW'):
        ev=getattr(e,name)
        try:m.set_local_events(tool,target.__code__,ev)
        except ValueError as ex:failures[name]=type(ex).__name__
        else:failures[name]='accepted'
    out['checks']['exception_locality']=failures
    m.set_local_events(tool,target.__code__,e.PY_START|e.PY_RETURN)
    marker=SystemExit('fictional guard');count=0
    def forbid(code,offset):
        global count
        count+=1
        raise marker
    old=m.register_callback(tool,e.PY_START,forbid);assert old is event_start
    caught=[]
    for _ in range(2):
        try:target(99)
        except BaseException as ex:caught.append(ex is marker)
    out['checks']['raised_guard']={'same_object_both':caught,'callback_count':count,'body_never_entered':99 not in body,'local_mask_retained':m.get_local_events(tool,target.__code__),'callback_identity_retained':m.register_callback(tool,e.PY_START,event_start) is forbid}
    m.set_local_events(tool,target.__code__,0)
    class FictionalDBError(Exception):
        sqlstate='PXTEST'
    def leaf():raise FictionalDBError('fictional only')
    def catches():
        try:leaf()
        except FictionalDBError:return 'caught'
    def unwinds():leaf()
    selected={leaf.__code__,catches.__code__,unwinds.__code__}
    exception_rows=[]
    def event_exception(name):
        def receive(code,offset,exc):
            if code in selected:
                frame=sys._getframe(1)
                exception_rows.append((name,code.co_name,frame.f_code is code,type(exc).__name__))
        return receive
    evs=[('RAISE',e.RAISE),('PY_UNWIND',e.PY_UNWIND),('EXCEPTION_HANDLED',e.EXCEPTION_HANDLED)]
    for name,ev in evs:callback(ev,event_exception(name))
    m.set_events(tool,e.RAISE|e.PY_UNWIND|e.EXCEPTION_HANDLED)
    assert catches()=='caught'
    try:unwinds()
    except FictionalDBError:pass
    m.set_events(tool,0)
    out['checks']['exception_events']=exception_rows
    # Same observer/control distinction as trace vs profile, using only synthetic functions.
    ordering=[]
    def traced(x):return x
    def mon_start(code,offset):ordering.append('monitor-start')
    def mon_return(code,offset,value):ordering.append('monitor-return')
    def prof(frame,event,value):
        if frame.f_code is traced.__code__:ordering.append('profile-'+event)
    def trace(frame,event,value):
        if frame.f_code is traced.__code__:
            ordering.append('trace-'+event)
            return trace
        return None
    m.register_callback(tool,e.PY_START,mon_start);m.register_callback(tool,e.PY_RETURN,mon_return)
    codes.append(traced.__code__);m.set_local_events(tool,traced.__code__,e.PY_START|e.PY_RETURN)
    sys.settrace(trace);sys.setprofile(prof)
    try:traced(1)
    finally:sys.setprofile(None);sys.settrace(None)
    out['checks']['legacy_order']=ordering
    m.set_local_events(tool,traced.__code__,0)
    # Quantify only callback volume on an intentionally library-like synthetic call graph.
    counters={'profile':0,'local':0}
    def inner(x):return x+1
    def outer(n):
        s=0
        for _ in range(n):s=inner(s)
        return s
    def profiler(frame,event,arg):counters['profile']+=1
    def local(*args):counters['local']+=1
    n=50000;times={}
    for label in ('plain','profile','local'):
        if label=='profile':sys.setprofile(profiler)
        if label=='local':
            m.register_callback(tool,e.PY_START,local);m.register_callback(tool,e.PY_RETURN,local)
            codes.append(outer.__code__);m.set_local_events(tool,outer.__code__,e.PY_START|e.PY_RETURN)
        started=time.perf_counter();assert outer(n)==n;times[label]=time.perf_counter()-started
        if label=='profile':sys.setprofile(None)
        if label=='local':m.set_local_events(tool,outer.__code__,0)
    out['checks']['synthetic_callback_volume']={'calls':n,'callbacks':counters,'seconds_single_observation':times,'product_performance_evidence':False}
    # free_tool_id does not clean configuration: verify before explicit teardown.
    m.set_local_events(tool,target.__code__,e.PY_START);m.register_callback(tool,e.PY_START,event_start)
    m.free_tool_id(tool)
    out['checks']['free_does_not_clear']={'tool_name':m.get_tool(tool),'local_mask':m.get_local_events(tool,target.__code__)}
    m.use_tool_id(tool,'fictional-stdlib-feasibility')
finally:
    sys.setprofile(None);sys.settrace(None)
    m.set_events(tool,0)
    for code in set(codes):m.set_local_events(tool,code,0)
    for ev in set(registered):m.register_callback(tool,ev,None)
    m.free_tool_id(tool)
    out['cleanup']={'tool_free':m.get_tool(tool) is None,'global_zero':m.get_events(tool)==0,'all_local_zero':all(m.get_local_events(tool,c)==0 for c in codes),'profile_none':sys.getprofile() is None,'trace_none':sys.gettrace() is None,'child_dead':not child.is_alive()}
print(json.dumps(out,indent=2))
