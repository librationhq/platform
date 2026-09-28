*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""External ownership observer; ordinary unittest, no imported test callbacks."""
import datetime,json,os,pathlib,socket,subprocess,time,sys
W=pathlib.Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform')
A=pathlib.Path(__file__).parent
NAME='spine-intake-test-pg-4650'
HEAD=sys.argv[2]
LABEL=sys.argv[1]
MODULES=sys.argv[3:]
assert LABEL.replace('-','').isalnum() and MODULES
owned={}
def docker(*args):
 return subprocess.run(['docker',*args],capture_output=True,text=True,timeout=30)
def inspect():
 p=docker('inspect',NAME)
 if p.returncode:
  assert 'no such object' in p.stderr.lower() or 'no such container' in p.stderr.lower(),p.stderr
  return None
 return json.loads(p.stdout)[0]
def capture():
 obj=inspect()
 if obj:
  owned[obj['Id']]={'name':NAME,'id':obj['Id'],'created':obj['Created'],'volumes':[m['Name'] for m in obj['Mounts'] if m['Type']=='volume']}
  (A/(LABEL+'-owned.json')).write_text(json.dumps(list(owned.values()),indent=2)+'\n')
 return obj
def git(*args):return subprocess.check_output(['git','-C',str(W),*args],text=True).strip()
assert git('rev-parse','HEAD')==HEAD
initial_status=git('status','--porcelain')
assert inspect() is None,'occupied; no removal'
with socket.socket() as sock:sock.bind(('127.0.0.1',10151))
image=docker('image','inspect','pgvector/pgvector:pg18')
assert image.returncode==0,'no image; no pull authorized'
(A/(LABEL+'-image.json')).write_text(image.stdout)
env=os.environ.copy();env['SPINE_TEST_WORKER']='4650';env['PYTHONDONTWRITEBYTECODE']='1'
assert not initial_status,initial_status
argv=['python3','-m','unittest','-v',*MODULES]
result={'head':HEAD,'argv':argv,'cwd':str(W),'env':{'SPINE_TEST_WORKER':'4650','PYTHONDONTWRITEBYTECODE':'1'},'started':datetime.datetime.now(datetime.timezone.utc).isoformat(),'initial_name_absent':True,'initial_port_free':10151,'initial_status':initial_status}
(A/(LABEL+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
t=time.monotonic()
try:
 with (A/(LABEL+'-full.log')).open('w') as f:
  p=subprocess.Popen(argv,cwd=W,env=env,stdout=f,stderr=subprocess.STDOUT)
  while p.poll() is None:
   capture();time.sleep(.2)
  result['exit']=p.wait()
  result['elapsed_seconds']=time.monotonic()-t
finally:
 obj=inspect()
 if obj:
  assert obj['Id'] in owned,'unknown container; refusing removal'
  r=docker('rm','-f','-v',obj['Id']);assert r.returncode==0,r.stderr
 checks=[]
 assert inspect() is None
 for ident,obj in owned.items():
  r=docker('inspect',ident);assert r.returncode and 'no such object' in r.stderr.lower(),r.stdout+r.stderr
  checks.append({'kind':'container','id':ident,'absent':True})
  for vol in obj['volumes']:
   r=docker('volume','inspect',vol);assert r.returncode and 'no such volume' in r.stderr.lower(),r.stdout+r.stderr
   checks.append({'kind':'volume','id':vol,'absent':True})
 assert owned,'no acquisition captured'
 with socket.socket() as sock:sock.bind(('127.0.0.1',10151))
 result.update({'completed':datetime.datetime.now(datetime.timezone.utc).isoformat(),'owned':list(owned.values()),'closure':checks,'final_name_absent':True,'final_port_free':10151,'final_head':git('rev-parse','HEAD'),'source_status':git('status','--porcelain')})
 (A/(LABEL+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
