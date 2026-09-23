"""Bound the narrow preparation fix without requalifying the whole classifier."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;PACKET=HERE.parent;ROOT=HERE.parents[3]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expected={'source-manifest.json':'f120e061f59df308751fce696b51697b28d7891c142fc43f671c3c919efeacec',
 'cumulative.patch':'4b0d6b9baa623df462cb4097b7f1571a751bf3a35e850b8d0ffbc6d5d52f9713',
 'candidate.patch':'b9bad042dfe2a7066ab48a4cca2388b21d7ce7fb8b2da7ef6b13a080fcbf228c'}
for name,digest in expected.items():assert sha(PACKET/name)==digest,name
m=json.loads((PACKET/'source-manifest.json').read_text());parent=ROOT/m['parent']['path']
assert sha(parent)==m['parent']['sha256'];old=json.loads(parent.read_text())
for name,e in m['files'].items():
 assert sha(ROOT/e['candidate_path'])==e['candidate_sha256'],name
 if name not in m['own_targets']:assert e==old['files'][name],name
logical='packages/spine/console/quarantine_review.py'
before=(ROOT/old['files'][logical]['candidate_path']).read_text();after=(ROOT/m['files'][logical]['candidate_path']).read_text()
oldline="damper._validate(**{k: v for k, v in payload.items() if k != 'reporter_ref'})"
assert before.count(oldline)==1 and before.replace(oldline,'damper._validate(**payload)')==after
test='packages/spine/tests/test_overflow_error_classification.py'
assert (ROOT/m['files'][test]['candidate_path']).read_bytes().startswith((ROOT/old['files'][test]['candidate_path']).read_bytes())
rec=HERE/'reconstruction';rec.mkdir()
for n in m['own_targets']:
 src=ROOT/old['files'][n]['candidate_path'];dst=rec/n;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(src.read_bytes())
r=subprocess.run(['patch','-p1','--batch','--fuzz=0','-i',str(PACKET/'candidate.patch')],cwd=rec,text=True,capture_output=True)
assert r.returncode==0 and 'offset' not in r.stdout.lower() and 'fuzz' not in r.stdout.lower(),r.stdout+r.stderr
for n in m['own_targets']:
 assert sha(rec/n)==m['files'][n]['candidate_sha256'];compile((rec/n).read_text(),n,'exec')
previous=PACKET.parent/'reviewer-two'
preserved={'REPORT.md':'ce4be179c558ffd86214a40f6e650e8bf8f3416cbd9e4ce21ca6c1d6e2a2d872',
 'probes.py':'f9f5c28f9294460d94aebba91cda588e070ec8bd12b92d40e02590c09954234b',
 'parent01/results.json':'abd060597d2bb5016a73d2da7f05054b4939ff99138e72a8cddd1e923c53d8ef',
 'candidate01/results.json':'30cc92dba3564e0a2d41db8d2bb9070aae4e494fee5826dead69e8352096f8c6'}
for n,d in preserved.items():assert sha(previous/n)==d,n
wording=Path('/Users/deepankerseth/Work/libration-campaign/BUILDOUT-WORDING-DECISION-2026-09-14.md')
result={'subject':expected,'python':sys.version,'selected_hashes':{n:e['candidate_sha256'] for n,e in m['files'].items()},
 'sole_runtime_change':'effective_payload passes actual reporter_ref to the existing validator',
 'other60_selected_entries_unchanged':True,'predecessor_test_prefix_preserved':True,
 'own_patch_reconstruction':r.stdout,'preserved_original_review_and_probe_results':preserved,
 'wording_basis':{str(wording):sha(wording)},'whole_cumulative_review':False}
(HERE/'source-check.json').write_text(json.dumps(result,indent=2)+'\n')
print({'selected':len(m['files']),'one_runtime_line':True,'reconstruction':True,'prior_history_unchanged':True})
