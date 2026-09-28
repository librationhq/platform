*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Read-only original-file audit. No Docker/process/resource calls or controller import."""
from pathlib import Path
import json,hashlib,re,stat
A=Path(__file__).parent;S=A.parent.parent;Q=S/'namespace-pr57-qualification-pr61-root-r1';L=S/'namespace-pr61-launch-root-r1';V=Path('~/.codex/visualizations/2026/09/27/01a0e4cf-a8dd-7192-a269-3dc3f201f094/private-evidence/namespace-pr61-root-r1')
SHA='8f7bc96c1b092dfa7abba6b09f779de3c2ed9fc948b20e4917d2418c4aee3a88'
def digest(b):return hashlib.sha256(b).hexdigest()
def strict(b):
 def pairs(xs):
  d={}
  for k,v in xs:assert k not in d;d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs)
def read(p):return strict(p.read_bytes())
def canon(d):return (json.dumps(d,sort_keys=True)+'\n').encode()
def inventory(root,manifest,key):
 entries=read(root/manifest);names=[]
 for e in entries:
  p=root/e[key];assert not p.is_symlink() and stat.S_ISREG(p.lstat().st_mode);raw=p.read_bytes();assert len(raw)==e['bytes'] and digest(raw)==e['sha256'];names.append(e[key])
 actual={str(p.relative_to(root)) for p in root.rglob('*') if p.is_file()};assert len(names)==len(set(names));assert actual==set(names)|{manifest}
 for rel in actual:assert (root/rel).read_bytes()==(V/root.name/rel).read_bytes(),rel
 assert {str(p.relative_to(V/root.name)) for p in (V/root.name).rglob('*') if p.is_file()}==actual
 return {'entries':len(entries),'bytes':sum(e['bytes'] for e in entries),'manifest_sha256':digest((root/manifest).read_bytes()),'exact_file_census':True,'all_private_copies_byte_equal':True}
manifest_results={'controller':inventory(Q,'original-artifact-manifest.json','relative_path'),'launcher':inventory(L,'manifest.json','name')};assert manifest_results['controller']['entries']==363 and manifest_results['launcher']['entries']==5
for n in ['namespace-pr61-external-tool-start.json','namespace-pr61-external-tool-result.json']:assert (S/n).read_bytes()==(V/n).read_bytes()
assert digest((Q/'supervisor.py').read_bytes())==SHA
assert digest((S/'run-namespace-pr57-qualification-4651-r2.py').read_bytes())=='46ae08492df882373acb0935b7aef8d73943045a3606a62f9245cebdc524a174'
assert digest((S/'launch-namespace-pr61-root-r1.py').read_bytes())=='9adea08aadc35cc378f8bd0bcd2d7682c0fc6c8007f1fd9c232a43d32fbf6aee'
outer=read(L/'result.json');assert outer['fault'] is None and outer['controller_exit']==0 and outer['own_controller_reaped'] is True
assert outer['supervisor_sha256_after']==SHA and outer['controller_sha256_after']=='46ae08492df882373acb0935b7aef8d73943045a3606a62f9245cebdc524a174'
assert not (L/'stdout.bin').read_bytes() and not (L/'stderr.bin').read_bytes()
ext=read(S/'namespace-pr61-external-tool-result.json');assert ext['results'][-1]['exit_code']==0 and strict(ext['results'][-1]['output'])==outer
# Load every original command stream; an empty stderr is a distinct observed fact.
commands=[]
def load_commands(folder):
 rows=[]
 for p in sorted(folder.glob('command-*-start.json')):
  stem=p.name.removesuffix('-start.json');d=read(p);r=read(folder/(stem+'-result.json'));out=(folder/(stem+'-stdout.bin')).read_bytes();err=(folder/(stem+'-stderr.bin')).read_bytes()
  assert r['fault'] is None and type(r['exit']) is int and 0<=r['elapsed_seconds']<=d['timeout_seconds']<=5
  row={'folder':str(folder.relative_to(Q)),'stem':stem,'start':d,'result':r,'stdout_sha256':digest(out),'stderr_sha256':digest(err),'stdout_bytes':len(out),'stderr_bytes':len(err)};commands.append(row);rows.append((d,r,out,err))
 return rows
pre=load_commands(Q/'preflight');assert len(pre)==2 and all(r[1]['exit']==0 for r in pre)
context=strict(pre[0][2])[0];assert context['Name']=='desktop-linux' and context['Endpoints']['docker']['Host'].startswith('unix://')
im=strict(pre[1][2])[0];image=im['Id'];assert image==read(Q/'resolved-local-image-pin.json')['id'];assert re.fullmatch('sha256:78387bc3881b[0-9a-f]{52}',image) and (im['Os'],im['Architecture'])==('linux','arm64')
assert not im['Config'].get('Volumes') and not im['Config'].get('ExposedPorts') and not im['Config'].get('Healthcheck') and im['Config'].get('WorkingDir','') in ('','/')
results=[];snapshots=[]
for index,folder in enumerate(sorted(Q.glob('case-*')),1):
 obs=folder/'observer';run=folder/'container-output/run';cr=read(obs/'case-result.json');scenario=cr['scenario'];control=cr['control'];attempt='pr57-pr61-root-r1-'+str(index);name='libration-'+attempt
 assert cr['case']==index and cr['attempt']==attempt and cr['failure'] is None and cr['cli_unclosed'] is False and cr['closure_confirmed'] is True and cr['case_expectation_met'] is True
 cs=load_commands(obs);assert all(d['argv'][:3]==['docker','--context','desktop-linux'] or 'validate-records' in d['argv'] for d,r,o,e in cs)
 kinds=[('validate-records' if 'validate-records' in d['argv'] else d['argv'][3]) for d,r,o,e in cs]
 expected=['container','create','inspect','start']+(['inspect'] if scenario=='held' else [])+(['kill'] if control=='supervisor-loss' else [])+['wait','logs','inspect','validate-records','inspect','rm','container'];assert kinds==expected,kinds
 assert cs[0][1]['exit']==0 and cs[0][2]==b'' and 'name=^/'+name+'$' in cs[0][0]['argv']
 create=cs[1];assert create[1]['exit']==0 and re.fullmatch(rb'[0-9a-f]{64}\n',create[2]);cid=create[2].decode().strip()
 ins=[strict(o)[0] for d,r,o,e in cs if d['argv'][3:4]==['inspect']];created=ins[0]['Created']
 cmd=['-I','/supervisor.py','supervise','--attempt',attempt,'--scenario',scenario,'--output','/evidence/run']
 for x in ins:
  assert (x['Id'],x['Created'],x['Name'],x['Image'])==(cid,created,'/'+name,image)
  cf=x['Config'];hc=x['HostConfig'];assert cf['Image']==image and cf['Entrypoint']==['python3'] and cf['Cmd']==cmd and cf['User']=='0:0' and cf['Labels']['libration.pr57.attempt']==attempt
  assert not cf.get('Volumes') and not cf.get('ExposedPorts') and not cf.get('Healthcheck') and cf.get('WorkingDir','') in ('','/')
  assert hc['NetworkMode']=='none' and hc['Privileged'] is False and hc['ReadonlyRootfs'] is True and hc['PidMode'] in ('','private') and not hc.get('Init')
  assert hc['IpcMode']=='private' and hc.get('UTSMode','')=='' and hc['RestartPolicy']['Name']=='no'
  assert hc['CapDrop']==['ALL'] and not hc['CapAdd'] and set(hc['SecurityOpt']) in ({'no-new-privileges'},{'no-new-privileges:true'})
  assert (hc['PidsLimit'],hc['Memory'],hc['NanoCpus'])==(32,134217728,1000000000) and hc['Tmpfs']=={'/tmp':'rw,noexec,nosuid,size=16m'}
  assert not hc.get('PortBindings') and not hc.get('Devices') and not hc.get('DeviceRequests') and not hc.get('VolumesFrom')
  mounts=x['Mounts'];assert len(mounts)==2 and all(m['Type']=='bind' and m['Propagation']=='rprivate' for m in mounts)
  got={m['Destination']:(m['Source'],m['RW']) for m in mounts};assert got=={'/supervisor.py':(str(Q/'supervisor.py'),False),'/evidence':(str(folder/'container-output'),True)}
 assert ins[0]['State']['Status']=='created';assert all(x['State']['Status']=='exited' and x['State']['Running'] is False and x['State']['OOMKilled'] is False for x in ins[-2:])
 if scenario=='held':assert ins[1]['State']['Status']=='running' and ins[1]['State']['Running'] is True
 exit_code=ins[-1]['State']['ExitCode'];assert type(exit_code) is int and exit_code==([0,0,0,0,137,2][index-1])
 wait=cs[kinds.index('wait')];assert wait[1]['exit']==0 and wait[2]==str(exit_code).encode()+b'\n'
 val=cs[kinds.index('validate-records')];assert val[1]['exit']==(0 if control=='positive' else 2)
 assert all(r['exit']==0 for d,r,o,e in cs if 'validate-records' not in d['argv'])
 assert cs[-2][0]['argv'][3:]==['rm','-f','-v',cid] and cs[-2][2]==cid.encode()+b'\n'
 assert cs[-1][1]['exit']==0 and cs[-1][2]==b'' and cs[-1][3]==b'' and 'id='+cid in cs[-1][0]['argv'];assert read(obs/'actual-closure-volumes.json')==[]
 binding=read(obs/'binding.json');assert binding['container_id']==cid and binding['created']==created and binding['image_id']==image and binding['container_exit_code']==exit_code and binding['oom_killed'] is False
 for snap in sorted(obs.glob('*/artifact-manifest.json')):
  entries=read(snap);assert {p.name for p in snap.parent.iterdir() if p.is_file()}=={e['name'] for e in entries}|{'artifact-manifest.json'}
  for e in entries:
   b=(snap.parent/e['name']).read_bytes();assert len(b)==e['bytes'] and digest(b)==e['sha256'];assert b==(run/e['name']).read_bytes()
  snapshots.append({'case':index,'path':str(snap.relative_to(Q)),'entries':len(entries),'verified':True})
 journal=run/('preserved-events.jsonl' if index==6 else 'events.jsonl');raw=journal.read_bytes();rows=[strict(l) for l in raw.splitlines()]
 assert raw==b''.join(canon(x) for x in rows)
 for j,x in enumerate(rows):assert type(x['seq']) is int and x['seq']==j and x['attempt']==attempt and x['source_sha256']==SHA
 assert [x['kind'] for x in rows[:3]]==['start','leader','launching_closed'];assert rows[0]['scenario']==scenario
 for ident,init in [(rows[0]['supervisor'],True),(rows[1]['identity'],False)]:assert set(ident)=={'pid','start_ticks'} and type(ident['pid']) is int and type(ident['start_ticks']) is int and ident['start_ticks']>0 and (ident['pid']==1 if init else ident['pid']>1)
 assert rows[1]['identity']['start_ticks']>=rows[0]['supervisor']['start_ticks']
 if control=='positive':
  vr=strict(val[2]);assert set(vr)=={'bounded_record_consistent','runtime_qualified','ceremony_complete'} and vr['bounded_record_consistent'] is True and vr['runtime_qualified'] is False and vr['ceremony_complete'] is False
  receipt=read(run/'receipt.json');assert receipt['events_sha256']==digest(raw) and receipt['events_bytes']==len(raw) and receipt['record_count']==len(rows)
  assert [x['kind'] for x in rows[-2:]]==['empty','complete'] and rows[-2]['basis']=='waitid-ECHILD' and rows[-2]['launching_closed'] is True
  reaped=[x for x in rows if x['kind']=='reaped'];assert len(reaped)==[1,3,2,1][index-1] and all(type(x['exit_code']) is int and x['exit_code']==0 for x in reaped)
 else:assert not (run/'receipt.json').exists()
 timing=None
 if scenario=='held':
  readyraw=(obs/'ready-original.json').read_bytes();ready=strict(readyraw);prefix=(obs/'prefix-original.jsonl').read_bytes();atready=(obs/'journal-at-ready.jsonl').read_bytes();ro=read(obs/'ready-observation.json')
  assert readyraw==(run/'ready.json').read_bytes()==canon(ready);assert prefix==b''.join(canon(x) for x in rows[:3])
  assert ready['attempt']==attempt and ready['source_sha256']==SHA and ready['namespace']==rows[0]['namespace'] and ready['nonce']==rows[0]['nonce'] and ready['supervisor']==rows[0]['supervisor'] and ready['leader']==rows[1]['identity']
  assert ready['prefix_bytes']==len(prefix) and ready['prefix_records']==3 and ready['prefix_sha256']==digest(prefix)
  suffix=atready[len(prefix):];assert atready.startswith(prefix) and canon({'seq':3,'kind':'ready','attempt':attempt,'source_sha256':SHA,'marker':ready}).startswith(suffix)
  assert cr['start_invoked_monotonic']<=cr['start_returned_monotonic']<=ro['observed_monotonic']<cr['ready_until_monotonic']==ro['ready_until_monotonic'];assert cr['ready_until_monotonic']==cr['start_invoked_monotonic']+10
  postlive=cs[4][0]['monotonic'];waitmono=wait[0]['monotonic'];assert ro['observed_monotonic']<postlive<waitmono<cr['ready_until_monotonic']
  if index==5:
   kill=cs[kinds.index('kill')];assert kill[0]['argv'][3:]==['kill','--signal','KILL',cid];assert postlive<kill[0]['monotonic']<waitmono
   assert not (run/'release.json').exists() and not (obs/'release-original.json').exists()
  else:
   release=(run/'release.json').read_bytes();assert release==(obs/'release-original.json').read_bytes();assert strict(release)==dict(ready,phase='release-held-child',ready_sha256=digest(readyraw))
  if index==6:
   assert not (run/'events.jsonl').exists()
   for snap in ['after-rename-before-release','terminal-originals']:
    e=next(e for e in read(obs/snap/'artifact-manifest.json') if e['name']=='preserved-events.jsonl');assert e['device_inode']==ro['journal_inode']
   assert not (obs/'after-rename-before-release/release.json').exists()
  timing={'start_return_delay':cr['start_returned_monotonic']-cr['start_invoked_monotonic'],'ready_after_invocation':ro['observed_monotonic']-cr['start_invoked_monotonic'],'wait_after_invocation':waitmono-cr['start_invoked_monotonic'],'remaining_at_ready':cr['ready_until_monotonic']-ro['observed_monotonic'],'suffix_bytes':len(suffix),'journal_inode':ro['journal_inode']}
 results.append({'case':index,'scenario':scenario,'control':control,'container_id':cid,'created':created,'commands':len(cs),'actual_volume_count':0,'exit':exit_code,'validator_exit':val[1]['exit'],'validator_stdout':val[2].decode(),'validator_stderr':val[3].decode(),'journal_rows':len(rows),'kinds':[x['kind'] for x in rows],'case_seconds':cr['total_case_and_closure_seconds'],'timing':timing,'recorded_exact_id_absence':True,'inspections':len(ins)})
root=read(S/'namespace-pr61-root-audit.json')
for r,c in zip(root['current_exact_id_absence'],results):assert 'id='+c['container_id'] in r['argv'] and r['exit']==0 and r['stdout']==r['stderr']==''
for p in Q.rglob('*.json'):
 d=read(p)
 if isinstance(d,dict):
  for k in ['runtime_qualified','ceremony_complete']:
   if k in d:assert d[k] is False
output={'manifests':manifest_results,'cases':results,'snapshot_manifests':snapshots,'command_count':len(commands),'all_command_faults_null':True,'max_command_seconds':max(c['result']['elapsed_seconds'] for c in commands),'outer':outer,'image':{'id':image,'os':im['Os'],'architecture':im['Architecture'],'python_version':[x for x in im['Config']['Env'] if x.startswith('PYTHON_VERSION=')]},'root_later_absence_records_matched':6,'new_resource_probe':False,'source_sha256':SHA}
(A/'original-evidence-audit.json').write_text(json.dumps(output,indent=2)+'\n');(A/'commands-audit.json').write_text(json.dumps(commands,indent=2)+'\n')
print(json.dumps(output,indent=2))
