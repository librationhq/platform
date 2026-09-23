from pathlib import Path
import hashlib,json,difflib
p=Path(__file__).resolve().parent;v1=p.parent;root=p.parents[2]
sha=lambda b:hashlib.sha256(b).hexdigest()
old=json.loads((p/'predecessor-manifest.json').read_text())['files']
names=[*old,'web/src/console/PublicSessionRevocation.test.tsx'];files={};delta=[];cumulative=[]
def patch(a,b,n):return ''.join(difflib.unified_diff(a.decode().splitlines(True) if a is not None else [],b.decode().splitlines(True),fromfile='a/'+n if a is not None else '/dev/null',tofile='b/'+n))
for n in names:
 b=(p/'candidate'/n).read_bytes();a=(p/'base'/n).read_bytes() if n in old else None
 if n in old:
  assert sha(a)==old[n]['candidate_sha256'],n
  assert sha((v1/'candidate'/n).read_bytes())==old[n]['candidate_sha256'],n
 actual=(root/n).read_bytes() if (root/n).is_file() else None
 if n in old:assert (sha(actual) if actual is not None else None)==old[n]['product_base_sha256'],n
 files[n]={'candidate_sha256':sha(b),'predecessor_sha256':sha(a) if a is not None else None,'product_base_sha256':sha(actual) if actual is not None else None,'changed_from_predecessor':a!=b}
 if a!=b:delta.append(patch(a,b,n))
 if actual!=b:cumulative.append(patch(actual,b,n))
(p/'public-refusal-only.patch').write_text(''.join(delta));(p/'candidate.patch').write_text(''.join(cumulative))
(p/'source-manifest.json').write_text(json.dumps({'status':'maker successor; independent rechecks required','predecessor_source_manifest_sha256':sha((p/'predecessor-manifest.json').read_bytes()),'files':files},indent=2)+'\n')
probes={}
for n in ['public-refusal.test.tsx','public-states.test.tsx']:
 b=(v1/'reviewer-one/probes'/n).read_bytes();assert b==(p/'candidate/reviewer-probes'/n).read_bytes()==(p/'base/reviewer-probes'/n).read_bytes();probes[n]=sha(b)
(p/'verification.json').write_text(json.dumps({'cases':{'retained':674,'maker_new':23,'reviewer_unchanged':8,'total':705,'passed':705},'strict_typescript_exit':0,'reviewer_red':{'failed':7,'passed':1},'maker_red':{'failed':16,'passed':7},'reviewer_probe_hashes':probes,'captures':{n:sha((p/n).read_bytes()) for n in ['final-tests.txt','final-typescript.txt','reviewer-probe-red.txt','reviewer-expanded-red.txt','public-cure-red.txt','reviewer-green.txt']},'source_manifest_sha256':sha((p/'source-manifest.json').read_bytes())},indent=2)+'\n')
print(json.dumps({n:sha((p/n).read_bytes()) for n in ['candidate.patch','public-refusal-only.patch','source-manifest.json','verification.json','final-tests.txt']},indent=2))
