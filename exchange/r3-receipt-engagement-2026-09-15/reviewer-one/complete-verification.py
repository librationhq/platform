"""Correct the reviewer-only patch-scope expectation; preserve its first script.

v2-only.patch declares four targets, not inherited test changes. The first
reviewer script incorrectly checked all58 against that narrow patch; its
reconstructed trees and failing script remain unchanged.
"""
import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[2];V=P.parent/'v2';sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
assert sha(V/'source-manifest.json')=='8e6f7e69a91a5be3f720592b45b4979b5af743831a69e01ad69a53419f909b57'
m=json.loads((V/'source-manifest.json').read_text());base={};prior={};checked={}
for key,destination in [('base',base),('predecessor',prior)]:
    for n,h in m[key].items():assert sha(R/n)==h;destination.update(json.loads((R/n).read_text()));checked[n]=h
for n,e in m['files'].items():
    assert sha(R/e['candidate_path'])==e['candidate_sha256'];assert (sha(R/n)if(R/n).exists()else None)==e['source_sha256'];checked[e['candidate_path']]=e['candidate_sha256']
    if n.endswith('.py'):compile((R/e['candidate_path']).read_bytes(),n,'exec')
for n,h in m['finite_caller_schema_reads'].items():assert sha(R/n)==h;checked[n]=h
for n,h in m['runtime_evidence_inputs'].items():assert sha(R/n)==h;checked[n]=h
assert len(m['files'])==58 and all(m['files'][n]['candidate_sha256']==e['candidate_sha256']for n,e in base['files'].items())
changed=[n for n,e in m['files'].items()if e['candidate_sha256']!=prior['files'][n]['candidate_sha256']];assert sorted(changed)==sorted(m['own_targets']+m['parent_test_only_changes'])
recon={}
for kind in ['own-delta','candidate','v2-only']:
    assert sha(V/(kind+'.patch'))==m['patches'][kind+'.patch']
    log=(P/(kind+'-reconstruction.txt')).read_text();assert 'offset'not in log and 'fuzz'not in log and 'FAILED'not in log
    for n,e in m['files'].items():
        expected=prior['files'][n]['candidate_sha256'] if kind=='v2-only'and n not in m['own_targets']else e['candidate_sha256']
        assert sha(P/'reconstruction'/kind/n)==expected,(kind,n)
    recon[kind]={'sha256':m['patches'][kind+'.patch'],'declared_target_count':4 if kind!='candidate' else 58,'all_declared_hashes_match':True,'untouched_base_preserved':True,'offset':0,'fuzz':0}
(P/'source-verification.json').write_text(json.dumps({'subject':sha(V/'source-manifest.json'),'58_targets_checked':True,'all54_current_base_targets_exact':True,'seven_changed_from_v1':changed,'python_compile':'pass','patch_reconstruction':recon,'reviewer_scope_error_preserved':'prepare.py initially expected inherited3 changes from four-target v2-only.patch; corrected against declared scope with previous reconstruction untouched','checked':checked},indent=2)+'\n')
print('All58 sources/current54 base verified. Three patches match exact declared scope; four-target narrow patch intentionally leaves predecessor inherited tests unchanged.')
