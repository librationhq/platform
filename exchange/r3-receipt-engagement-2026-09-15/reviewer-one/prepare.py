import hashlib,json,shutil,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[2];V=P.parent/'v2';sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
assert sha(V/'source-manifest.json')=='8e6f7e69a91a5be3f720592b45b4979b5af743831a69e01ad69a53419f909b57'
m=json.loads((V/'source-manifest.json').read_text());base={};prior={};checked={}
for key,destination in [('base',base),('predecessor',prior)]:
    for n,h in m[key].items():assert sha(R/n)==h;destination.update(json.loads((R/n).read_text()));checked[n]=h
assert len(m['files'])==58
for n,e in m['files'].items():
    path=R/e['candidate_path'];assert sha(path)==e['candidate_sha256'],n
    assert (sha(R/n)if(R/n).exists()else None)==e['source_sha256'],n
    checked[e['candidate_path']]=e['candidate_sha256']
    if n.endswith('.py'):compile(path.read_bytes(),str(path),'exec')
for n,h in m['finite_caller_schema_reads'].items():assert sha(R/n)==h;checked[n]=h
for n,h in m['runtime_evidence_inputs'].items():assert sha(R/n)==h;checked[n]=h
for n,e in base['files'].items():assert m['files'][n]['candidate_sha256']==e['candidate_sha256'],n
changed=[n for n,e in m['files'].items()if e['candidate_sha256']!=prior['files'][n]['candidate_sha256']]
assert sorted(changed)==sorted(m['own_targets']+m['parent_test_only_changes'])
recon={}
for kind,basis in [('own-delta',base),('candidate',None),('v2-only',prior)]:
    patch=V/(kind+'.patch');assert sha(patch)==m['patches'][patch.name]
    d=P/'reconstruction'/kind;d.mkdir(parents=True)
    for n in m['files']:
        path=R/basis['files'][n]['candidate_path'] if basis and n in basis['files'] else R/n
        if path.exists():target=d/n;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,target)
    result=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(patch)],cwd=d,capture_output=True,text=True)
    (P/(kind+'-reconstruction.txt')).write_text(result.stdout+result.stderr)
    assert result.returncode==0 and 'offset'not in result.stdout and 'fuzz'not in result.stdout
    assert all(sha(d/n)==e['candidate_sha256']for n,e in m['files'].items())
    recon[kind]={'sha256':sha(patch),'all58_match':True,'offset':0,'fuzz':0}
(P/'source-verification.json').write_text(json.dumps({'subject':sha(V/'source-manifest.json'),'58_targets_checked':True,'all54_current_base_targets_exact':True,'seven_changed_from_v1':changed,'python_compile':'pass','patch_reconstruction':recon,'checked':checked},indent=2)+'\n')
print('All58 targets and current54 base exact; allthree patches reconstructed, zerooffset/fuzz; four own + three inherited fixture changes only.')
