from pathlib import Path
import json,hashlib,subprocess
root=Path.cwd();p=root/'exchange/r6-holds-review-binding-2026-09-14';out=p/'reviewer-two';h=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
expected={'candidate.patch':'88a5499af1e7a40be362a5c919051c22b7da0f2fe715ebdb2373fa9338a0a6d8','own-delta.patch':'0d4ae276d5a99db2518ae1c1c98fcd37940affce29424ef74efde83ebf50f485','source-manifest.json':'e13772753b8bdf15d76f1b46e3addb15adbdca1a835a1c4e92c5ca8c726288a2'}
for n,v in expected.items():assert h(p/n)==v,n
m=json.loads((p/'source-manifest.json').read_text());base=json.loads((root/'exchange/r6-freeze-review-binding-2026-09-14/composition-v2/source-manifest.json').read_text())
for n,sha in m['dependencies'].items():assert h(root/n)==sha,n
for n,sha in m['frozen_originals'].items():assert h(root/n)==sha,n
for n,r in m['files'].items():
 assert h(root/r['candidate_path'])==r['candidate_sha256'],n
 assert (h(root/n) if (root/n).exists() else None)==r['source_sha256'],n
 if n in base['files'] and n not in m['delta_files']:assert r['candidate_sha256']==base['files'][n]['candidate_sha256'],n
checks={}
for label,patch,files in [('delta','own-delta.patch',m['delta_files']),('cumulative','candidate.patch',list(m['files']))]:
 dest=out/label;dest.mkdir(exist_ok=True)
 for n in files:
  r=m['files'][n]
  old=(root/base['files'][n]['candidate_path'] if n in base['files'] else root/n) if label=='delta' else root/n
  oldsha=r['delta_base_sha256'] if label=='delta' else r['source_sha256']
  assert (h(old) if old.exists() else None)==oldsha,n
  if oldsha is not None:
   to=dest/n;to.parent.mkdir(parents=True,exist_ok=True);to.write_bytes(old.read_bytes())
 result=subprocess.run(['/usr/bin/patch','-p1','--batch','--fuzz=0'],cwd=dest,input=(p/patch).read_bytes(),capture_output=True)
 (out/(label+'-patch.txt')).write_bytes(result.stdout+result.stderr);assert result.returncode==0
 for n in files:assert h(dest/n)==m['files'][n]['candidate_sha256'],n
 checks[label]=len(files)
(out/'source-verification.json').write_text(json.dumps({'expected':expected,'checked_files':m['files'],'checked_frozen_originals':m['frozen_originals'],'dependencies':m['dependencies'],'reconstructed':checks},indent=2)+'\n')
# Bound the already-read maker runner to our independent methods and owned worker.
s=(p/'run.py').read_text().replace('HERE = Path(__file__).resolve().parent','HERE = Path(__file__).resolve().parents[1]').replace('choices=(4286,)','choices=(4290,)').replace("label = 'r6-holds-review-binding'","label = 'r6-holds-reviewer-two-4290'")
start=s.index("suite=(unittest.TestSuite(module.HoldsReview(name)")
end=s.index('\ntry:\n    print(',start)
s=s[:start]+"independent=load('holds_reviewer_two',HERE/'reviewer-two/probes.py')\nsuite=unittest.defaultTestLoader.loadTestsFromTestCase(independent.Independent)\n"+s[end:]
s=s.replace("sys.dont_write_bytecode = True","assert hashlib.sha256((HERE/'source-manifest.json').read_bytes()).hexdigest() == 'e13772753b8bdf15d76f1b46e3addb15adbdca1a835a1c4e92c5ca8c726288a2'\nsys.dont_write_bytecode = True")
(out/'run.py').write_text(s)
print(json.dumps(checks))
