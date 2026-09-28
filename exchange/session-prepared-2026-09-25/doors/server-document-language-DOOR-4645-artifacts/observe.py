*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import ast, json, hashlib, subprocess, sys
from pathlib import Path
from datetime import datetime, timezone
from html.parser import HTMLParser
from starlette.responses import HTMLResponse
sys.dont_write_bytecode=True
w=Path('~/.codex/worktrees/records-part14/Libration AI Platform'); out=Path(__file__).parent
base='ac26388c7d8173a6d0942dbbfb351a58ace913b3'; head='f72717b4c8a455beaee9dde87a918c98c0165fab'
class Parser(HTMLParser):
 def __init__(self):super().__init__();self.events=[]
 def handle_starttag(self,t,a):self.events.append(['start',t,a])
 def handle_endtag(self,t):self.events.append(['end',t])
 def handle_data(self,s):self.events.append(['data',s])
 def handle_decl(self,s):self.events.append(['decl',s])
def parse(s):
 p=Parser();p.feed(s);p.close();return p.events
source={r:subprocess.check_output(['git','-C',str(w),'show',r+':packages/spine/api/app.py']).decode() for r in [base,head]}
assert source[head].encode()==(w/'packages/spine/api/app.py').read_bytes()
assert source[head].replace('<!doctype html><html lang=en>','<!doctype html>').replace('</body></html>','</body>')==source[base]
rows={}
for rev,text in source.items():
 tree=ast.parse(text); funcs={n.name:n for n in tree.body if isinstance(n,ast.FunctionDef)}
 selected=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in {'UNKNOWN_STATE','OVER_STATES','LIVE_STATES'} for t in n.targets)]
 selected += [funcs[n] for n in ['_notice_html','_email_stop_html']]
 ns={'HTMLResponse':HTMLResponse};exec(compile(ast.Module(body=selected,type_ignores=[]),str(w/'packages/spine/api/app.py'),'exec'),ns)
 expiry=datetime(2030,1,1,tzinfo=timezone.utc); approved=datetime(2029,12,1,tzinfo=timezone.utc)
 common=['Campus desk <north> & café',expiry,'campus-operator',approved,None,False,False]
 cases=[('active-counted',{6:True}),('active-uncounted',{}),('clock-expired',{5:True}),('no-expiry',{1:None}),('no-approval',{2:None}),('unknown',{4:ns['UNKNOWN_STATE']})]+[(k,{4:v}) for k,v in ns['OVER_STATES'].items()]
 records=[]
 for name,updates in cases:
  args=common.copy()
  for k,v in updates.items():args[k]=v
  body=ns['_notice_html'](*args)
  # Evaluate only the unchanged real route's final HTMLResponse expression.
  loc=dict(zip(['owner_ref','expiry','approver_ref','approved_at','over_by_state','expired_by_clock','counted'],args))
  route_return=funcs['notice_page'].body[-1];assert isinstance(route_return,ast.Return)
  response=eval(compile(ast.Expression(route_return.value),'<notice route return>','eval'),ns,loc)
  assert response.body==body.encode()
  records.append({'case':'notice-'+name,'body':body,'headers':dict(response.headers),'status':response.status_code,'measurement':'pure helper plus exact final route response expression; no DB/ASGI'})
 for name in ['email_stop_confirm','email_stop_record']:
  node=funcs[name].body[-1];assert isinstance(node,ast.Return)
  response=eval(compile(ast.Expression(node.value),'<email route return>','eval'),ns)
  records.append({'case':name,'body':response.body.decode(),'headers':dict(response.headers),'status':response.status_code,'measurement':'exact real route final helper call expression only; no token check/DB/ASGI'})
 rows[rev]=records
comparisons=[]
for b,a in zip(rows[base],rows[head]):
 assert b['case']==a['case'];bb=b['body'].encode();ab=a['body'].encode()
 assert ab==bb.replace(b'<!doctype html>',b'<!doctype html><html lang=en>',1)+b'</html>'
 assert len(ab)-len(bb)==21
 be=parse(b['body']);ae=parse(a['body'])
 assert [e for e in ae if e[:2]==['start','html']]==[['start','html',[('lang','en')]]]
 assert sum(e==['end','html'] for e in ae)==1
 assert [e for e in ae if e[:2] not in [['start','html'],['end','html']]]==be
 assert a['status']==b['status']==200
 for r in (b,a):assert int(r['headers']['content-length'])==len(r['body'].encode())
 assert {k:v for k,v in a['headers'].items() if k!='content-length'}=={k:v for k,v in b['headers'].items() if k!='content-length'}
 comparisons.append({'case':a['case'],'before_bytes':len(bb),'after_bytes':len(ab),'delta':21,'only_root_and_closure':True,'parser_other_events_preserved':True,'status':200,'nonlength_headers_preserved':True,'content_length_correct':True})
result={'base':base,'head':head,'source_hashes':{r:hashlib.sha256(t.encode()).hexdigest() for r,t in source.items()},'observations':rows,'comparisons':comparisons,'limits':'Pure exact-source generator/return-expression observations; no route execution, authorization check, browser, AT, or conformance claim.'}
(out/'generated-output.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(comparisons,indent=2))
