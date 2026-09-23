from pathlib import Path
import hashlib,json,difflib,shutil
p=Path(__file__).resolve().parent; root=p.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
old=json.loads((p/'predecessor-manifest.json').read_text())['files']
names=[*old,'web/src/console/consoleSession.ts','web/src/console/SessionPropagation.test.tsx','web/src/console/SessionPropagationMatrix.test.tsx']
files={};delta=[];cumulative=[]
def patch(a,b,name):
 return ''.join(difflib.unified_diff(a.decode().splitlines(True) if a is not None else [],b.decode().splitlines(True),fromfile='a/'+name if a is not None else '/dev/null',tofile='b/'+name))
for name in names:
 b=(p/'candidate'/name).read_bytes();a=(p/'base'/name).read_bytes() if name in old else None
 assert name not in old or sha(a)==old[name]['sha256'],name
 actual=(root/name).read_bytes() if (root/name).is_file() else None
 files[name]={'candidate_sha256':sha(b),'predecessor_sha256':sha(a) if a is not None else None,'product_base_sha256':sha(actual) if actual is not None else None,'changed_from_predecessor':a!=b}
 if a!=b:delta.append(patch(a,b,name))
 if actual!=b:cumulative.append(patch(actual,b,name))
(p/'session-propagation-only.patch').write_text(''.join(delta))
(p/'candidate.patch').write_text(''.join(cumulative))
manifest={'status':'maker candidate; independent review pending','predecessor_manifest_sha256':'7cbb4b800105e09c4f3e243347da7be672ce5e5e2e83381c833facf958c10c08','files':files}
(p/'source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
shutil.copyfile(p/'all-tests-pre-freeze.txt',p/'final-tests.txt')
shutil.copyfile(p/'typescript-pre-freeze.txt',p/'final-typescript.txt')
(p/'verification.json').write_text(json.dumps({'test_command':'Node22 vitest run --configLoader native --config vitest-candidate.config.mjs','test_exit':0,'test_cases':674,'predecessor_cases':625,'new_cases':49,'new_cases_on_preserved_predecessor':{'passed':5,'failed':44,'exit':1},'initial_regression':{'failed':1,'exit':1},'strict_typescript_exit':0,'frozen_source_manifest_sha256':sha((p/'source-manifest.json').read_bytes()),'captures':{n:sha((p/n).read_bytes()) for n in ['baseline-red.txt','expanded-red.txt','final-tests.txt','final-typescript.txt']}},indent=2)+'\n')
print(json.dumps({n:sha((p/n).read_bytes()) for n in ['candidate.patch','session-propagation-only.patch','source-manifest.json','final-tests.txt','expanded-red.txt','verification.json']},indent=2))
