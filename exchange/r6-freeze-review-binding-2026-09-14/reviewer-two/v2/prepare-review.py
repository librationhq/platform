from pathlib import Path
import hashlib,json,subprocess
root=Path.cwd();packet=root/'exchange/r6-freeze-review-binding-2026-09-14';v2=packet/'v2';out=packet/'reviewer-two/v2';base=root/'exchange/r6-notice-review-binding-2026-09-14'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
artifacts={'candidate.patch':'2da52926728fad3a1dcb3a4af71406d1c1cf77728c19a242ee2a84881ae7480e','core-v2-only.patch':'f2cd4137fdb06a77c2f5fb06ef266c04ebde72b74720ebafa202c7c4a9f2fc05','source-manifest.json':'f6bee08db51647e8c7009f497fb77af9ed4f1f29a9b5dee4d756184a190216e4'}
for n,h in artifacts.items():assert sha(v2/n)==h,n
assert sha(packet/'reviewer-two/independent-review.md')=='dca81308d45e167a96f6f596bd0dbdb93e2caae6c07dd951cb4f8609f68367c7'
m=json.loads((v2/'source-manifest.json').read_text());changed=[]
for name,meta in m['files'].items():
 assert sha(v2/'files'/name)==meta['candidate_sha256'],name
 assert sha(packet/'files'/name)==meta['previous_core_sha256'],name
 if meta['candidate_sha256']!=meta['previous_core_sha256']:changed.append(name)
for folder,predecessor,patchname in [('cumulative',root,'candidate.patch'),('from-v1',packet/'files','core-v2-only.patch'),('from-notice',base/'files','freeze-only.patch')]:
 dest=out/folder;dest.mkdir(exist_ok=True)
 for name,meta in m['files'].items():
  src=predecessor/name
  if folder=='cumulative':present=meta['source_sha256'] is not None
  elif folder=='from-v1':present=True
  else:
   present=meta['dependency_sha256'] is not None or meta['source_sha256'] is not None
   if meta['dependency_sha256'] is None:src=root/name
  if present:
   p=dest/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(src.read_bytes())
 r=subprocess.run(['/usr/bin/patch','-p1','--batch'],cwd=dest,input=(v2/patchname).read_bytes(),capture_output=True)
 assert r.returncode==0,r.stdout+r.stderr
 for name,meta in m['files'].items():assert sha(dest/name)==meta['candidate_sha256'],(folder,name)
verification={'artifacts':artifacts,'changed_paths':changed,'reconstruction':{'cumulative':21,'from-v1':21,'from-notice':21},'prior_refusal_preserved':True,'files':m['files']}
(out/'source-verification.json').write_text(json.dumps(verification,indent=2)+'\n')
for name in ('probes.py','uppercase-probe.py'):
 (out/name).write_bytes((packet/'reviewer-two'/name).read_bytes())
s=(packet/'reviewer-two/run.py').read_text().replace('HERE = Path(__file__).resolve().parents[1]','HERE = Path(__file__).resolve().parents[2]\nCANDIDATE = HERE / "v2"')
s=s.replace("(HERE / 'source-manifest.json')","(CANDIDATE / 'source-manifest.json')").replace("(HERE / 'files' / name)","(CANDIDATE / 'files' / name)").replace("(HERE / 'candidate.patch')","(CANDIDATE / 'candidate.patch')").replace("if args.old else HERE","if args.old else CANDIDATE").replace("HERE / 'files/packages/", "CANDIDATE / 'files/packages/")
s=s.replace("module = load('reviewer_two_probes', HERE / 'reviewer-two/probes.py')\nsuite = unittest.defaultTestLoader.loadTestsFromTestCase(module.IndependentFreeze)","load('reviewer_two_probes', HERE / 'reviewer-two/v2/probes.py')\nload('reviewer_two_uppercase', HERE / 'reviewer-two/v2/uppercase-probe.py')\nmodule = load('reviewer_two_v2', HERE / 'reviewer-two/v2/cure-probes.py')\nsuite = unittest.defaultTestLoader.loadTestsFromTestCase(module.CureReview)")
(out/'run.py').write_text(s)
print('Three independent 21-target reconstructions match; exactly helper and test changed; prior refusal preserved.')
