from pathlib import Path
import hashlib,json,subprocess
root=Path.cwd();packet=root/'exchange/r6-freeze-review-binding-2026-09-14';out=packet/'reviewer-two'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expected={'README.md':'74ddc97e8ab9ea9d74d1a34bce2de986ae86def2c72bc8b7545824da8cd7acae','candidate.patch':'0752a314671243cf0aa620ca05d2398266efa79a24340a527b2dc97333e93ed1','freeze-only.patch':'d57cd92d3b1aa60ba715f3f50b3c7eb2184f309afdce51dc4b3b99e0790602f5','source-manifest.json':'44db8c73aba9b10ec071d116ce11479cbf16be0b3d4c9a3438be791a9d392649'}
for n,h in expected.items():assert sha(packet/n)==h,n
m=json.loads((packet/'source-manifest.json').read_text());base=root/'exchange/r6-notice-review-binding-2026-09-14'
checks={'artifacts':expected,'files':{},'dependencies':{}}
for name,expected in m['files'].items():
 p=root/name
 assert (not p.exists()) if expected['source_sha256'] is None else sha(p)==expected['source_sha256'],name
 assert sha(packet/'files'/name)==expected['candidate_sha256'],name
 if expected['dependency_sha256']:assert sha(base/'files'/name)==expected['dependency_sha256'],name
 checks['files'][name]=expected
for group in ('runtime_dependency_files','frozen_approval_submitted_files'):
 for name,h in m[group].items():
  assert sha(root/name)==h,name
  checks['dependencies'][name]=h
for target,kind in [('reconstruct-cumulative','source_sha256'),('reconstruct-delta','dependency_sha256')]:
 folder=out/target;folder.mkdir(exist_ok=True)
 for name,meta in m['files'].items():
  src=base/'files'/name if kind=='dependency_sha256' and meta[kind] is not None else root/name
  present=meta['source_sha256'] is not None if kind=='source_sha256' else (meta[kind] is not None or meta['source_sha256'] is not None)
  if present:
   dest=folder/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(src.read_bytes())
 patch=packet/('candidate.patch' if kind=='source_sha256' else 'freeze-only.patch')
 r=subprocess.run(['/usr/bin/patch','-p1','--batch'],cwd=folder,input=patch.read_bytes(),capture_output=True)
 assert r.returncode==0,r.stdout+r.stderr
 for name,meta in m['files'].items():assert sha(folder/name)==meta['candidate_sha256'],(target,name)
 checks[target]={'exit':0,'matches':len(m['files'])}
(out/'source-verification.json').write_text(json.dumps(checks,indent=2)+'\n')
# Reuse inspected finite load and fixture plumbing only, not maker tests.
s=(packet/'run.py').read_text().replace('HERE = Path(__file__).resolve().parent','HERE = Path(__file__).resolve().parents[1]').replace('choices=(4284,)','choices=(4287,)').replace("label = 'r6-freeze-review'","label = 'r6-freeze-review-two'")
start=s.index("module = load('packages.spine.tests.test_freeze_review'")
end=s.index('try:\n    print(',start)
s=s[:start]+"load('packages.spine.tests.test_freeze_review', HERE / 'files/packages/spine/tests/test_freeze_review.py')\nmodule = load('reviewer_two_probes', HERE / 'reviewer-two/probes.py')\nsuite = unittest.defaultTestLoader.loadTestsFromTestCase(module.IndependentFreeze)\n"+s[end:]
(out/'run.py').write_text(s)
print('All 21 originals/candidates, named finite dependencies and both independent patch applications match.')
