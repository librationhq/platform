"""Exact source/reconstruction/exception-scope checks on owned copies only."""
import ast,hashlib,json,subprocess
from pathlib import Path
O=Path(__file__).resolve().parent;S=O.parent;R=S.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expected={'README.md':'ee2b498c9563b84858a5e960297e73e3f7563a87080d959ee317063c7b1179e1','source-manifest.json':'5a5d2e1365e1b2bcec88c78819bc1bacdbde43c0f92d7b4e1d08b92283138f34','evidence.json':'81fe35344a02ea8d617695fab5d29e791a9282bb834744e8e7a413ff62e42b7d'}
for n,d in expected.items():assert sha(S/n)==d,n
m=json.loads((S/'source-manifest.json').read_text());old=json.loads((S.with_name('v3')/'source-manifest.json').read_text())
for n,d in m['parents'].items():assert sha(R/n)==d
for n,e in m['files'].items():
 assert sha(R/e['candidate_path'])==e['candidate_sha256'],n
 if n not in m['own_targets']:assert e['candidate_sha256']==old['files'][n]['candidate_sha256']
for n in m['own_targets']:compile((R/m['files'][n]['candidate_path']).read_text(),n,'exec')
checks=[]
for pn,ns in [('own-delta.patch',m['own_targets']),('candidate.patch',list(m['files']))]:
 assert sha(S/pn)==m['patches'][pn]
 d=O/('reconstruct-'+pn.removesuffix('.patch'));d.mkdir()
 for n in ns:
  p=d/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((R/m['files'][n]['candidate_path']).read_bytes())
 captures=[]
 for rev in (True,False):
  cmd=['patch','--batch','--fuzz=0','-p1','-i',str(S/pn)]+(['-R'] if rev else [])
  v=subprocess.run(cmd,cwd=d,text=True,capture_output=True)
  captures.append({'reverse':rev,'exit':v.returncode,'stdout':v.stdout,'stderr':v.stderr})
  assert v.returncode==0 and 'offset' not in v.stdout.lower() and 'with fuzz' not in v.stdout.lower()
  for n in ns:
   e=m['files'][n];p=d/n
   h=e['selected_parent_sha256'] if rev and pn=='own-delta.patch' else e['source_sha256'] if rev else e['candidate_sha256']
   assert (sha(p) if p.exists() else None)==h,(n,rev)
 (O/(pn+'.json')).write_text(json.dumps(captures,indent=2)+'\n');checks.append({'patch':pn,'targets':len(ns),'zero_fuzz_offset_exact':True})
def funcs(p):return {n.name:ast.dump(n) for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)}
a=funcs(S/'files/packages/spine/notify/send.py');b=funcs(R/old['files']['packages/spine/notify/send.py']['candidate_path'])
assert [n for n in b if a[n]!=b[n]]==['_drive_queued']
gap=funcs(S.parent/'post-entry-gap01/files/packages/spine/notify/send.py')
assert all(a[n]==gap[n] for n in ('run_send','_begin_delivery','_move'))
assert sha(O/'previous_probes.py')=='5bc3089e3771acec95f1564542dda1b3eb4dacf576d05c0a43a01f87572ea9a7'
assert sha(S.with_name('v3')/'reviewer-two/REPORT.md')=='5c8db9a4eb60566fb431256dd8b1666e87b48c0f8da10676468c2d66b82c776c'
e=json.loads((S/'evidence.json').read_text());assert all(sha(S/n)==d for n,d in e['files'].items())
result={'subject':expected,'own_patch':sha(S/'own-delta.patch'),'cumulative_patch':sha(S/'candidate.patch'),'candidates':len(m['files']),'unchanged_parent_targets':len(m['files'])-len(m['own_targets']),'owned_python_compile':len(m['own_targets']),'patch_checks':checks,'only_runtime_function_changed':'_drive_queued','unchanged_wire_gap_functions':['run_send','_begin_delivery','_move'],'exact_prior_probe_file':sha(O/'previous_probes.py'),'prior_refusal_unchanged':True,'maker_evidence_bindings_verified':len(e['files']),'own_sources':{n:m['files'][n]['candidate_sha256'] for n in m['own_targets']}}
(O/'source-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
