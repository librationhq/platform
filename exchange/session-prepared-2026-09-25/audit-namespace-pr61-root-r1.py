*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, os, re, shutil, subprocess

s=Path(__file__).parent
root=s/'namespace-pr57-qualification-pr61-root-r1'
launch=s/'namespace-pr61-launch-root-r1'
archive=Path('~/.codex/visualizations/2026/09/27/01a0e4cf-a8dd-7192-a269-3dc3f201f094/private-evidence/namespace-pr61-root-r1')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def verify(folder, manifest, key):
    rows=read(folder/manifest)
    actual=[]
    for p in sorted(folder.rglob('*')):
        assert not p.is_symlink(),str(p)
        if p.is_file() and p!=folder/manifest:actual.append(str(p.relative_to(folder)))
    assert sorted(x[key] for x in rows)==actual
    for e in rows:
        rel=Path(e[key]);assert not rel.is_absolute() and '..' not in rel.parts
        p=folder/rel;assert p.stat().st_size==e['bytes'] and sha(p)==e['sha256'],str(p)
    return {'entries':len(rows),'bytes':sum(x['bytes'] for x in rows),'manifest_sha256':sha(folder/manifest)}

controller_manifest=verify(root,'original-artifact-manifest.json','relative_path')
launcher_manifest=verify(launch,'manifest.json','name')
outer=read(launch/'result.json');assert outer['controller_exit']==0 and outer['own_controller_reaped'] is True and outer['fault'] is None
assert outer['controller_sha256_after']=='46ae08492df882373acb0935b7aef8d73943045a3606a62f9245cebdc524a174'
assert outer['supervisor_sha256_after']==sha(root/'supervisor.py')=='8f7bc96c1b092dfa7abba6b09f779de3c2ed9fc948b20e4917d2418c4aee3a88'
result=read(root/'controller-result.json');assert result['failure'] is None and result['preflight_cli_unclosed'] is False
assert result['six_case_expectations_met'] is True and len(result['results'])==6
assert result['runtime_qualified'] is result['ceremony_complete'] is False
pin=read(root/'resolved-local-image-pin.json');assert re.fullmatch('sha256:78387bc3881b[0-9a-f]{52}',pin['id'])
cases=[]
for entry,folder in zip(result['results'],sorted(root.glob('case-*'))):
    assert entry['case_expectation_met'] is entry['closure_confirmed'] is True
    assert entry['cli_unclosed'] is False and entry['failure'] is None
    obs=folder/'observer';assert read(obs/'case-result.json')==entry
    command_rows=[];inspects=[];creates=[];removals=[];absence=[];validators=[]
    for start_file in sorted(obs.glob('command-*-start.json')):
        start=read(start_file);stem=str(start_file)[:-len('-start.json')]
        end=read(Path(stem+'-result.json'));out=Path(stem+'-stdout.bin').read_bytes();err=Path(stem+'-stderr.bin').read_bytes()
        assert end['fault'] is None
        args=start['argv'];command_rows.append({'argv':args,'exit':end['exit'],'elapsed_seconds':end['elapsed_seconds'],'stdout_sha256':hashlib.sha256(out).hexdigest(),'stderr_sha256':hashlib.sha256(err).hexdigest()})
        if args[:3]==['docker','--context','desktop-linux']:
            a=args[3:];assert end['exit']==0
            if a[0]=='create':assert re.fullmatch(b'[0-9a-f]{64}\n',out);creates.append(out.decode().strip())
            if a[0]=='inspect':
                objects=json.loads(out);assert len(objects)==1;inspects.append(objects[0])
            if a[0]=='rm':removals.append(a)
            if a[:2]==['container','ls'] and any(x.startswith('id=') for x in a):
                assert out==b'';absence.append(a)
        else:
            assert args[1:3]==['-I',str(root/'supervisor.py')] and args[3]=='validate-records'
            validators.append({'exit':end['exit'],'stdout':out.decode(),'stderr':err.decode()})
    assert len(creates)==len(removals)==len(absence)==len(validators)==1
    cid=creates[0];first=inspects[0]
    assert len(inspects)>=3 and all(x['Id']==cid and x['Created']==first['Created'] and x['Image']==pin['id'] for x in inspects)
    assert all(not [m for m in x['Mounts'] if m['Type']=='volume'] for x in inspects)
    assert read(obs/'actual-closure-volumes.json')==[]
    assert removals==[['rm','-f','-v',cid]] and 'id='+cid in absence[0]
    final=inspects[-1];code=final['State']['ExitCode'];assert final['State']['Running'] is False and final['State']['OOMKilled'] is False
    validator=validators[0]
    if entry['control']=='positive':
        assert code==validator['exit']==0
        flags=json.loads(validator['stdout']);assert flags['bounded_record_consistent'] is True and flags['runtime_qualified'] is flags['ceremony_complete'] is False
    else:
        assert code!=0 and validator['exit']==2 and not (folder/'container-output/run/receipt.json').exists()
        if entry['control']=='supervisor-loss':assert code==137 and not (folder/'container-output/run/release.json').exists()
        else:assert not (folder/'container-output/run/events.jsonl').exists() and (folder/'container-output/run/preserved-events.jsonl').is_file()
    if entry['scenario']=='held':
        ready=read(obs/'ready-observation.json');assert ready['observed_monotonic']<ready['ready_until_monotonic']==entry['ready_until_monotonic']
    cases.append({'case':entry['case'],'scenario':entry['scenario'],'control':entry['control'],'container_id':cid,'created':first['Created'],'actual_volumes':[],
                  'actual_exit':code,'validator':validator,'commands':command_rows,'recorded_owned_id_absence':True,'case_seconds':entry['total_case_and_closure_seconds']})

# Separate, read-only current absence check on each exact ID proven in the original records.
closure=[]
for e in cases:
    argv=['docker','--context','desktop-linux','container','ls','--all','--no-trunc','--filter','id='+e['container_id'],'--format','{{.ID}}']
    q=subprocess.run(argv,capture_output=True,timeout=5)
    closure.append({'argv':argv,'exit':q.returncode,'stdout':q.stdout.decode(),'stderr':q.stderr.decode(),'observed_at':datetime.now(timezone.utc).isoformat()})
    assert q.returncode==0 and q.stdout==b''

# Keep exact originals outside the public repository as a second durable copy.
assert not archive.exists();archive.mkdir(parents=True)
for folder in [root,launch]:shutil.copytree(folder,archive/folder.name)
for p in [s/'namespace-pr61-external-tool-start.json',s/'namespace-pr61-external-tool-result.json']:
    shutil.copyfile(p,archive/p.name);assert sha(p)==sha(archive/p.name)
for folder in [root,launch]:
    for p in folder.rglob('*'):
        if p.is_file():assert sha(p)==sha(archive/folder.name/p.relative_to(folder))
summary={'checked_at':datetime.now(timezone.utc).isoformat(),'controller_manifest':controller_manifest,'launcher_manifest':launcher_manifest,
         'image':pin,'outer':outer,'cases':cases,'current_exact_id_absence':closure,'container_count':6,'actual_volume_count':0,
         'private_original_archive':str(archive),'raw_originals_preserved':True,'runtime_qualified':False,'ceremony_complete':False,
         'scope':'Six concrete normal/loss profiles on pinned toy source and observed local image; no full backend/M5/admission or hostile-history authentication. Independent whole-record review remains owed.'}
(s/'namespace-pr61-root-audit.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({k:summary[k] for k in ['checked_at','controller_manifest','launcher_manifest','container_count','actual_volume_count','runtime_qualified','ceremony_complete']}))
