*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,os,json,hashlib,time,threading,socket,sys,signal
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
label=sys.argv[1];mode=sys.argv[2];selectors=sys.argv[3:]
assert mode in ('collision','tests','probe')
assert mode!='tests' or selectors
release=json.loads((s/'living-candidate-consistency-release-4651.json').read_text());assert release['root_leases_closed'] and release['worker']==82
folder=s/label;folder.mkdir(exist_ok=False)
name='spine-intake-test-pg-82';port=5583
stamp=lambda:datetime.now(timezone.utc).isoformat()
def run(args):
    r=subprocess.run(args,capture_output=True,text=True,timeout=30)
    with (folder/'controller-commands.jsonl').open('a') as f:
        f.write(json.dumps({'argv':args,'returncode':r.returncode,'stdout':r.stdout,'stderr':r.stderr})+'\n')
    return r
pre=run(['docker','ps','-a','--filter',f'name=^/{name}$','--format','{{.ID}}']);assert pre.returncode==0 and not pre.stdout.strip()
im=run(['docker','image','inspect','pgvector/pgvector:pg18']);assert im.returncode==0,im.stderr
with socket.socket() as sock:sock.bind(('127.0.0.1',port))
(folder/'preflight.json').write_text(json.dumps({'at':stamp(),'name_absent':True,'port_free':True,'image':json.loads(im.stdout)[0]['Id'],'name':name,'port':port},indent=2)+'\n')
owned={};stop=threading.Event();errors=[]
def journal(row):
    with (folder/'observations.jsonl').open('a') as f:
        f.write(json.dumps(row)+'\n');f.flush();os.fsync(f.fileno())
def inspect_once():
    r=run(['docker','container','inspect',name])
    if r.returncode==0:
        item=json.loads(r.stdout)[0];cid=item['Id'];volumes={m['Name'] for m in item.get('Mounts',[]) if m.get('Type')=='volume'}
        if cid not in owned:
            assert item['Name']=='/'+name
            owned[cid]={'name':item['Name'],'created':item['Created'],'volumes':set()}
            journal({'event':'first_observation','at':stamp(),'id':cid,'name':item['Name'],'created':item['Created'],'volumes':sorted(volumes)})
        added=volumes-owned[cid]['volumes']
        if added:journal({'event':'volume_observation','at':stamp(),'id':cid,'volumes':sorted(added)})
        owned[cid]['volumes'].update(volumes)
    elif 'no such' not in r.stderr.lower():errors.append(r.stderr);journal({'event':'observer_error','at':stamp(),'stderr':r.stderr})
def watch():
    while not stop.is_set():
        try:inspect_once()
        except Exception as exc:errors.append(repr(exc));journal({'event':'observer_exception','error':repr(exc)})
        stop.wait(.35)
env=dict(os.environ,SPINE_TEST_WORKER='82',PYTHONDONTWRITEBYTECODE='1')
argv=['python3','-B',str(s/'living-candidate-predecessor-collision.py')] if mode=='collision' else ['python3','-B','-m','unittest','-v',*selectors]
if mode=='probe': argv=['python3','-B',str(s/'living-candidate-probes-4651.py')]
assert run(['git','-C',str(w),'rev-parse','HEAD']).stdout.strip()=='fe19e2b53ccbb58cced41d2210ed5adbc4c1ce56'
(folder/'invocation.json').write_text(json.dumps({'argv':argv,'cwd':str(w),'SPINE_TEST_WORKER':env.get('SPINE_TEST_WORKER'),'SPINE_WORKER_present':'SPINE_WORKER' in env,'SPINE_WORKER':env.get('SPINE_WORKER'),'PYTHONDONTWRITEBYTECODE':env.get('PYTHONDONTWRITEBYTECODE'),'child_bound_seconds':600,'termination_grace_seconds':10,'release':release},indent=2)+'\n')
start=stamp();tick=time.monotonic();p=subprocess.Popen(argv,cwd=w,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
t=threading.Thread(target=watch);t.start();timeout=False
try:
    try:out,err=p.communicate(timeout=600)
    except subprocess.TimeoutExpired:
        timeout=True;os.killpg(p.pid,signal.SIGTERM)
        try:out,err=p.communicate(timeout=10)
        except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate(timeout=10)
finally:
    stop.set();t.join(35);assert not t.is_alive();inspect_once()
elapsed=time.monotonic()-tick
(folder/'stdout.txt').write_text(out);(folder/'stderr.txt').write_text(err)
serial=lambda:{cid:dict(row,volumes=sorted(row['volumes'])) for cid,row in owned.items()}
receipt={'started':start,'child_returncode':p.returncode,'pid':p.pid,'reaped':p.poll() is not None,'timeout':timeout,'elapsed_seconds':elapsed,'observed':serial(),'observer_errors':errors}
(folder/'pre-cleanup.json').write_text(json.dumps(receipt,indent=2)+'\n')
cleanup=[]
for cid,row in owned.items():
    r=run(['docker','container','inspect',cid])
    if r.returncode==0:
        item=json.loads(r.stdout)[0];assert item['Name']==row['name'] and item['Created']==row['created']
        row['volumes'].update(m['Name'] for m in item.get('Mounts',[]) if m.get('Type')=='volume')
        removed=run(['docker','rm','-f','-v',cid]);assert removed.returncode==0,removed.stderr
    else:assert 'no such' in r.stderr.lower(),r.stderr
    for kind,identity in [('container',cid)]+[('volume',v) for v in sorted(row['volumes'])]:
        check=run(['docker',kind,'inspect',identity]);absent=check.returncode!=0 and 'no such' in check.stderr.lower()
        cleanup.append({'kind':kind,'id':identity,'absent':absent,'stderr':check.stderr});assert absent
assert owned,'No observed runtime container; provenance incomplete'
post=run(['docker','ps','-a','--filter',f'name=^/{name}$','--format','{{.ID}}']);assert post.returncode==0 and not post.stdout.strip()
with socket.socket() as sock:sock.bind(('127.0.0.1',port))
receipt.update({'completed':stamp(),'argv':argv,'observed':serial(),'cleanup':cleanup,'port_free_after':True,'head':run(['git','-C',str(w),'rev-parse','HEAD']).stdout.strip(),'limits':'350ms exact-name observations, not universal resource/descendant/host-loss proof'})
(folder/'result.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2));print(out);print(err)
assert not errors and not timeout
