"""Finite independent reconstruction of exact successor and cumulative patches."""
import ast,hashlib,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent;PACKET=HERE.parent;ROOT=HERE.parents[3]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expected={'README.md':'bbbc82280b80f1426614f5b1b2f71338e655a4374fbf8a498aa29384b5840de1','source-manifest.json':'f120e061f59df308751fce696b51697b28d7891c142fc43f671c3c919efeacec','cumulative.patch':'4b0d6b9baa623df462cb4097b7f1571a751bf3a35e850b8d0ffbc6d5d52f9713','evidence-manifest.json':'6f8d8c2540716256b6622e77223d2b368b7028350e904a279b83dd315b74a4f6'}
for n,d in expected.items():assert sha(PACKET/n)==d,n
m=json.loads((PACKET/'source-manifest.json').read_text());parent=ROOT/m['parent']['path'];base=ROOT/m['cumulative_base']['path']
assert sha(parent)==m['parent']['sha256'] and sha(base)==m['cumulative_base']['sha256']
previous=json.loads(parent.read_text());common=json.loads(base.read_text())
compiled=0
for n,e in m['files'].items():
 p=ROOT/e['candidate_path'];assert sha(p)==e['candidate_sha256'],n
 if n not in m['own_targets']:assert e==previous['files'][n],n
 if n not in m['cumulative_targets']:assert e==common['files'][n],n
 if n.endswith('.py'):compile(p.read_bytes(),n,'exec');compiled+=1
reconstructed={}
for patch_name,targets,startmap in [('candidate.patch',m['own_targets'],previous),('cumulative.patch',m['cumulative_targets'],common)]:
 assert sha(PACKET/patch_name)==m['patches'][patch_name]
 dest=HERE/('reconstruction-'+patch_name.split('.')[0]);dest.mkdir()
 for n in targets:
  if n in startmap['files']:
   e=startmap['files'][n];p=ROOT/e['candidate_path'];assert sha(p)==e['candidate_sha256']
   out=dest/n;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(p.read_bytes())
 r=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(PACKET/patch_name)],cwd=dest,capture_output=True,text=True)
 assert r.returncode==0 and 'offset' not in r.stdout and 'fuzz' not in r.stdout,r.stdout+r.stderr
 for n in targets:assert sha(dest/n)==m['files'][n]['candidate_sha256']
 reconstructed[patch_name]=r.stdout
logical='packages/spine/console/quarantine_review.py';old=(ROOT/previous['files'][logical]['candidate_path']).read_bytes();new=(ROOT/m['files'][logical]['candidate_path']).read_bytes()
assert new==old.replace(b"damper._validate(**{k: v for k, v in payload.items() if k != 'reporter_ref'})",b'damper._validate(**payload)')
logical='packages/spine/tests/test_overflow_error_classification.py';test=(ROOT/m['files'][logical]['candidate_path']).read_bytes();assert test.startswith((ROOT/previous['files'][logical]['candidate_path']).read_bytes())
classes={n.name:[x.name for x in n.body if isinstance(x,ast.FunctionDef) and x.name.startswith('test_')] for n in ast.parse(test).body if isinstance(n,ast.ClassDef)}
assert {k:len(v) for k,v in classes.items()}=={'OverflowErrorClassification':7,'QuarantineReporterValidation':3}
oldreport=PACKET.parent/'reviewer-one/REPORT.md';assert sha(oldreport)=='e9579efa5ea541338e4f43ab8421b8082f39f4c1f4fa4e369ea59f774804f2a8'
(HERE/'source-check.json').write_text(json.dumps({'frozen_bindings':expected,'selected':len(m['files']),'compiled':compiled,'reconstruction':reconstructed,'cumulative_targets':m['cumulative_targets'],'unchanged_damper':True,'one_line_caller_cure':True,'original_test_prefix_exact':True,'inherited_entries_match':True,'test_methods':classes,'original_refusal_preserved':sha(oldreport),'authorship':'Reviewer authored none of the cumulative three targets.'},indent=2)+'\n')
# Adapt only our predecessor-owned finite runner, never peer probes.
s=(PACKET.parent/'reviewer-one/run_env.py').read_text().replace('ROOT = HERE.parents[2]','ROOT = HERE.parents[3]').replace("'4319'","'4317'").replace("'spine-intake-test-pg-4319'","'spine-intake-test-pg-4317'").replace('PORT = 9820','PORT = 9818').replace('overflow-classification-review-one-20260915-4319','overflow-classification-v2-review-one-20260915-4317-7c89b2')
overlay="""successor=ROOT/'exchange/overflow-error-classification-2026-09-15/v2/source-manifest.json'
assert sha(successor)=='f120e061f59df308751fce696b51697b28d7891c142fc43f671c3c919efeacec'
hashes[str(successor.relative_to(ROOT))]=sha(successor)
for logical,entry in json.loads(successor.read_text())['files'].items():
    path=ROOT/entry['candidate_path'];assert sha(path)==entry['candidate_sha256'],logical
    sources[logical]=path;hashes[str(path.relative_to(ROOT))]=sha(path)
"""
s=s.replace('sys.meta_path.insert(0, Overlay())',overlay+'sys.meta_path.insert(0, Overlay())');(HERE/'run_env.py').write_text(s)
s=(PACKET.parent/'reviewer-one/probes.py').read_text();s=s[:s.index('    def test_quarantine_final_generic_diagnostic_does_not_echo_private_reporter')]+s[s.index('    def test_quarantine_final_generic_diagnostic_does_not_echo_private_reporter'):].replace('test_quarantine_final_generic_diagnostic_does_not_echo_private_reporter','test_quarantine_preparation_generic_diagnostic_does_not_echo_private_reporter')
old="""                self.assertEqual(review.status_code,200,review.text);self.assertNotIn(marker,review.text)
                result=client.post(url,json={'reason':'Fictional review attempt.','review_commitment':review.json()['commitment']})
                self.assertEqual(result.status_code,409,result.text);self.assertEqual(result.json(),{'detail':'reporter_ref must be a string or None'});self.assertNotIn(marker,result.text)"""
new="""                self.assertEqual(review.status_code,409,review.text)
                self.assertEqual(review.json(),{'detail':'reporter_ref must be a string or None'})
                self.assertNotIn(marker,review.text);self.assertNotIn('commitment',review.json())"""
assert old in s;s=s.replace(old,new).replace("{'case':'quarantine-actual-generic-diagnostic','review_http':200,'final_http':409,'detail':result.json()['detail']", "{'case':'quarantine-preparation-caller-cure','field_malformed_before_preparation':True,'field_changed_after_preparation':False,'review_http':409,'review_artifact_absent':True,'detail':review.json()['detail']")
(HERE/'probes.py').write_text(s)
print(json.dumps({'selected':len(m['files']),'compiled':compiled,'both_patches_reconstruct':True,'own_runtime_change':'one-line full validator call','original_refusal_preserved':True}))
