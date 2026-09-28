"""Read-only closure follow-up; no acquisition, restart or removal."""
import json,pathlib,socket,subprocess
D=pathlib.Path(__file__).resolve().parent
owned=json.loads((D/'owned-identities.json').read_text());run=json.loads((D/'run.json').read_text());results=[]
def check(argv, phrase):
 r=subprocess.run(argv,capture_output=True,text=True,timeout=5)
 item={'argv':argv,'returncode':r.returncode,'stdout':r.stdout,'stderr':r.stderr}
 results.append(item)
 (D/'closure-followup.json').write_text(json.dumps(results,indent=2)+'\n')
 assert r.returncode!=0 and phrase in r.stderr.lower(),item
for i,obj in owned.items():
 check(['docker','container','inspect',i],'no such container')
 for m in obj['mounts']:
  if m['Type']=='volume':check(['docker','volume','inspect',m['Name']],'no such volume')
check(['docker','container','inspect','spine-intake-test-pg-82'],'no such container')
r=subprocess.run(['ps','-p',str(run['pid']),'-o','pid=,stat=,command='],capture_output=True,text=True,timeout=5)
results.append({'argv':['ps','-p',str(run['pid']),'-o','pid=,stat=,command='],'returncode':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
assert r.returncode==1 and not r.stdout.strip()
with socket.socket() as s:s.bind(('127.0.0.1',5583))
results.append({'port':5583,'bind_check_free':True,'own_test_pid_absent':run['pid'],'scope':'captured identities and direct child only; no universal descendant census'})
(D/'closure-followup.json').write_text(json.dumps(results,indent=2)+'\n')
print('All three captured container IDs and three captured volumes absent; leased name absent, port free, recorded direct child PID absent. No cleanup mutation performed.')
