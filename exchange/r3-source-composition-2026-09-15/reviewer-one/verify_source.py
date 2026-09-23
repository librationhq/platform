"""Independent finite selection reconstruction; no product edits or scanner."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;PACKET=HERE.parent;ROOT=HERE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
bindings={'source-manifest.json':'72eaec6fb879b0e8fd4a3d081147b4247d3bd597f85aa431e6c3daf344e7e136','README.md':'6a8ea4e28cf49d8340aa4d5a45de94ffb2f53500fbbb8a770a12daac99ae2c70','evidence-manifest.json':'cf8874b1506458b793720278786de0c7fb1e67deac914668e2b31d1a341adbb5'}
for n,d in bindings.items():assert sha(PACKET/n)==d,n
m=json.loads((PACKET/'source-manifest.json').read_text());e=json.loads((PACKET/'evidence-manifest.json').read_text())
for n,d in e['files'].items():assert sha(PACKET/n)==d,n
parents={}
for n,d in m['parents'].items():
 assert sha(ROOT/n)==d,n;parents[n]=json.loads((ROOT/n).read_text())
base=parents['exchange/console-tenant-units-integration-2026-09-15/source-manifest-with-intake.json']
fold=parents['exchange/r3-receipt-engagement-2026-09-15/v2/source-manifest.json']
origin=parents['exchange/report-origin-access-foundation-2026-09-15/v3/source-manifest.json']
expected=dict(base['files']);assert len(expected)==65
fold_add={n:fold['files'][n] for n in fold['own_targets']};origin_add=origin['files'];assert len(fold_add)==len(origin_add)==4
assert not (set(expected)&set(fold_add) or set(expected)&set(origin_add) or set(fold_add)&set(origin_add))
expected.update(fold_add);expected.update(origin_add);assert expected==m['files']
assert set(m['own_targets'])==set(fold_add)|set(origin_add)
for n in fold['parent_test_only_changes']:assert expected[n]['candidate_sha256']==fold['files'][n]['candidate_sha256']
compiled=0
for n,en in expected.items():
 p=ROOT/en['candidate_path'];assert sha(p)==en['candidate_sha256'],n
 if n.endswith('.py'):compile(p.read_bytes(),n,'exec');compiled+=1
assert len(expected)==73 and compiled==68
r={'subject_bindings':bindings,'parent_bindings':m['parents'],'root_artifacts_verified':len(e['files']),'selected':73,'compiled':68,'base65_entries_identical':True,'fold_own4_and_origin4_only':True,'prior_fixture_corrections_identical':True,'composition_reconstructed':True,'added_targets':m['own_targets'],'authorship':'Reviewer authored none of the eight new selected files; earlier freeze-unit work is inherited and not independently reapproved here.'}
(HERE/'source-check.json').write_text(json.dumps(r,indent=2)+'\n')
# Adapt the exact existing finite helper before import/preflight; assigned worker only.
helper=ROOT/'exchange/dispatch-session-integration-2026-09-15/run_env.py'
s=helper.read_text().replace('ROOT = HERE.parents[1]','ROOT = HERE.parents[2]').replace("'4320'","'4318'").replace("'spine-intake-test-pg-4320'","'spine-intake-test-pg-4318'").replace('PORT = 9821','PORT = 9819').replace('dispatch-session-integration-20260915-4320','r3-source-review-one-20260915-4318-49bf0a')
s=s.replace("selected=HERE/'source-manifest.json'","selected=ROOT/'exchange/dispatch-session-integration-2026-09-15/source-manifest.json'")
joined="""joined=HERE.parent/'source-manifest.json'
assert sha(joined)=='72eaec6fb879b0e8fd4a3d081147b4247d3bd597f85aa431e6c3daf344e7e136'
hashes[str(joined.relative_to(ROOT))]=sha(joined)
for logical,entry in json.loads(joined.read_text())['files'].items():
    path=ROOT/entry['candidate_path'];assert sha(path)==entry['candidate_sha256'],logical
    sources[logical]=path;hashes[str(path.relative_to(ROOT))]=sha(path)
"""
s=s.replace('sys.meta_path.insert(0, Overlay())',joined+'sys.meta_path.insert(0, Overlay())').replace('assert len(db_util.MIGRATIONS) == 127','assert len(db_util.MIGRATIONS) == 129')
(HERE/'run_env.py').write_text(s)
print(json.dumps(r))
