from pathlib import Path
import hashlib,json
p=Path(__file__).resolve().parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
m=json.loads((p/'source-manifest.json').read_text())
assert sha(p/'source-manifest.json')=='434ff1e1b94033450bb2d2bff30d3acb86f4f99ec67fda901bdefe9e40a3ae46'
assert sha(p/'base-manifest.json')==m['base_manifest_sha256']
for target,expected in m['files'].items():
 assert sha(p/'candidate'/target)==expected['candidate_sha256'],target
 if expected['base_sha256'] is not None:assert sha(p/'base'/target)==expected['base_sha256'],target
 for kind in ['delta','cumulative']:assert sha(p/'reconstruction/1'/kind/target)==expected['candidate_sha256'],(kind,target)
for kind in ['candidate','own-delta']:
 key='candidate_patch_sha256' if kind=='candidate' else 'own_delta_patch_sha256'
 assert sha(p/(kind+'.patch'))==m[key],kind
for target,expected in m['test_support'].items():assert sha(p/target)==expected,target
for value in m['reconstruction'].values():assert sha(p/value['capture'])==value['sha256']
print(json.dumps({'verified_targets':len(m['files']),'delta_targets':len(m['delta_files']),'base_preserved':True,'both_reconstructions_match':True,'patches_match':True,'source_manifest_sha256':sha(p/'source-manifest.json')},indent=2))
