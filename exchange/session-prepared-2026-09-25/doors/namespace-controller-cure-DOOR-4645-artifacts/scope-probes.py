"""Only need+inspect_scope AST functions; literal engine-shaped data, no engine."""
import ast,copy,hashlib,json,time
from pathlib import Path
A=Path(__file__).parent;S=A.parent.parent
p=S/'run-namespace-pr57-qualification-4651-r2.py';raw=p.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='46ae08492df882373acb0935b7aef8d73943045a3606a62f9245cebdc524a174'
t=ast.parse(raw)
nodes=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name in {'need','inspect_scope'}]
assert len(nodes)==2 and all(not n.decorator_list for n in nodes)
g={};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p)+'#pure-scope','exec'),g)
cid='a'*64;created='2026-09-28T00:00:00Z';name='libration-fictional-4645';image='sha256:'+'b'*64
source='/fictional/tool.py';parent='/fictional/case';attempt='fictional-4645';cmd=['-I','/supervisor.py','supervise']
baseline={'Id':cid,'Created':created,'Name':'/'+name,'Image':image,
          'Config':{'Image':image,'Entrypoint':['python3'],'Cmd':cmd,'User':'0:0','Volumes':None,'WorkingDir':'',
                    'Healthcheck':None,'Labels':{'libration.pr57.attempt':attempt},'ExposedPorts':None},
          'HostConfig':{'RestartPolicy':{'Name':'no'},'IpcMode':'private','UTSMode':'','NetworkMode':'none','Privileged':False,
                        'ReadonlyRootfs':True,'PidMode':'','Init':False,'CapAdd':None,'CapDrop':['ALL'],
                        'SecurityOpt':['no-new-privileges'],'PortBindings':None,'PidsLimit':32,'Memory':134217728,
                        'NanoCpus':1000000000,'Tmpfs':{'/tmp':'rw,noexec,nosuid,size=16m'},'Devices':None,
                        'DeviceRequests':None,'VolumesFrom':None},
          'Mounts':[{'Type':'bind','Destination':'/supervisor.py','Source':source,'RW':False,'Propagation':'rprivate'},
                    {'Type':'bind','Destination':'/evidence','Source':parent,'RW':True,'Propagation':'rprivate'}]}
result=[];start=time.monotonic()
def check(label,obj,expected):
    try:out=g['inspect_scope'](obj,cid,created,name,image,source,parent,attempt,cmd);accepted=True;detail=out
    except (ValueError,KeyError,TypeError) as e:accepted=False;detail=str(e)
    result.append(dict(name=label,accepted=accepted,expected=expected,match=accepted==expected,result=detail))
check('lawful scope',copy.deepcopy(baseline),True)
for field,value in [('Id','c'*64),('Created','2026-09-28T00:00:01Z'),('Image','sha256:'+'c'*64),('Name','/foreign')]:
    obj=copy.deepcopy(baseline);obj[field]=value;check(field,obj,False)
for field,value in [('PidMode','host'),('Init',True),('NetworkMode','host'),('Privileged',True),('ReadonlyRootfs',False),
                    ('CapAdd',['SYS_ADMIN']),('SecurityOpt',[]),('Tmpfs',{}),('VolumesFrom',['foreign']),
                    ('RestartPolicy',{'Name':'always'})]:
    obj=copy.deepcopy(baseline);obj['HostConfig'][field]=value;check(field,obj,False)
for field,value in [('Cmd',['arbitrary']),('Labels',{'libration.pr57.attempt':'foreign'}),('Healthcheck',{'Test':['CMD','arbitrary']}),
                    ('WorkingDir','/foreign'),('Volumes',{'/extra':{}})]:
    obj=copy.deepcopy(baseline);obj['Config'][field]=value;check(field,obj,False)
for field,value in [('Source','/foreign/tool.py'),('RW',True),('Propagation','shared'),('Type','volume')]:
    obj=copy.deepcopy(baseline);obj['Mounts'][0][field]=value;check('source mount '+field,obj,False)
obj=copy.deepcopy(baseline);obj['Mounts'].append({'Type':'volume','Name':'foreign','Destination':'/other'})
check('extra actual volume',obj,False)
output={'count':len(result),'elapsed_seconds':time.monotonic()-start,'observations':result,'mismatches':[r for r in result if not r['match']],
        'extracted_functions':['need','inspect_scope'],'engine_called':False,'baseline':baseline}
(A/'scope-observations.json').write_text(json.dumps(output,indent=2)+'\n')
print(json.dumps({k:v for k,v in output.items() if k not in ['observations','baseline']},indent=2))
assert not output['mismatches']
