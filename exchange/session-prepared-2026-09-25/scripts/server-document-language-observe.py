from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime,timezone
import sys,json,hashlib,subprocess
w=Path(sys.argv[1]);out=Path(sys.argv[2]);sys.dont_write_bytecode=True;sys.path.insert(0,str(w))
from packages.spine.api import app as module
class Observe(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.tags=[];self.text=[]
 def handle_starttag(self,tag,attrs):self.tags.append([tag,attrs])
 def handle_data(self,data):self.text.append(data)
def observe(name,body,headers=None,status=200):
 p=Observe();p.feed(body)
 return {'case':name,'html_roots':[dict(attrs) for tag,attrs in p.tags if tag=='html'],'text':p.text,'form_and_controls':[[tag,attrs] for tag,attrs in p.tags if tag in ['form','button','input','a']],'body':body,'body_sha256':hashlib.sha256(body.encode()).hexdigest(),'headers':headers,'status':status}
expiry=datetime(2030,1,1,tzinfo=timezone.utc);approved=datetime(2029,12,1,tzinfo=timezone.utc)
cases=[('active-counted',expiry,'campus-operator',None,False,True),('active-uncounted',expiry,'campus-operator',None,False,False),('clock-expired',expiry,'campus-operator',None,True,False),('no-expiry',None,'campus-operator',None,False,False),('no-approval',expiry,None,None,False,False),('unknown',expiry,'campus-operator',module.UNKNOWN_STATE,False,False)]
cases += [(name,expiry,'campus-operator',words,False,False) for name,words in module.OVER_STATES.items()]
rows=[]
for name,exp,appr,over,expired,counted in cases:
 rows.append(observe('notice-'+name,module._notice_html('Campus desk <north>',exp,appr,approved,over,expired,counted)))
for button in [True,False]:
 response=module._email_stop_html('Stop routine email' if button else 'Routine email stopped','Fictional routine campus notices.',button=button)
 rows.append(observe('email-'+('confirm' if button else 'result'),response.body.decode(),dict(response.headers),response.status_code))
result={'source_head':subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip(),'working_diff':subprocess.check_output(['git','-C',str(w),'diff','--numstat'],text=True),'app_source_sha256':hashlib.sha256((w/'packages/spine/api/app.py').read_bytes()).hexdigest(),'observations':rows}
out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'output':out.name,'cases':len(rows),'explicit_english_roots':sum(r['html_roots']==[{'lang':'en'}] for r in rows),'source_head':result['source_head'],'app_source_sha256':result['app_source_sha256']}))
