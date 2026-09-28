"""Only read-only validate-records on original retained files; never supervise."""
from pathlib import Path
import subprocess,sys,json,hashlib,time
A=Path(__file__).parent;S=A.parent.parent;Q=S/'namespace-pr57-qualification-pr61-root-r1'
assert hashlib.sha256((Q/'supervisor.py').read_bytes()).hexdigest()=='8f7bc96c1b092dfa7abba6b09f779de3c2ed9fc948b20e4917d2418c4aee3a88'
results=[]
for i,folder in enumerate(sorted(Q.glob('case-*')),1):
 argv=[sys.executable,'-I','-B',str(Q/'supervisor.py'),'validate-records','--output',str(folder/'container-output/run'),'--binding',str(folder/'observer/binding.json')]
 began=time.monotonic();r=subprocess.run(argv,capture_output=True,timeout=10);elapsed=time.monotonic()-began
 (A/f'revalidate-{i}-stdout.bin').write_bytes(r.stdout);(A/f'revalidate-{i}-stderr.bin').write_bytes(r.stderr)
 results.append({'case':i,'argv':argv,'exit':r.returncode,'elapsed_seconds':elapsed,'stdout':r.stdout.decode(),'stderr':r.stderr.decode(),'expected_exit':0 if i<=4 else 2})
 assert r.returncode==(0 if i<=4 else 2)
 if i<=4:
  d=json.loads(r.stdout);assert set(d)=={'bounded_record_consistent','ceremony_complete','runtime_qualified'} and d['bounded_record_consistent'] is True and d['ceremony_complete'] is False and d['runtime_qualified'] is False
for e in json.loads((Q/'original-artifact-manifest.json').read_text()):
 raw=(Q/e['relative_path']).read_bytes();assert len(raw)==e['bytes'] and hashlib.sha256(raw).hexdigest()==e['sha256']
(A/'revalidation-results.json').write_text(json.dumps({'read_only_calls':6,'new_supervision_or_resource_probe':False,'original363_entries_unchanged_after':True,'results':results},indent=2)+'\n')
print(json.dumps(results,indent=2))
