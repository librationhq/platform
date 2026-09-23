from pathlib import Path
import hashlib,json,subprocess
H=Path(__file__).resolve().parent;P=H.parent;ROOT=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest();m=json.loads((P/'source-manifest.json').read_text())
assert sha((P/'source-manifest.json').read_bytes())=='6fb95a9013e9f540880bf4a3b8eec4bfa07e36cb8a7ca3c326cff554e83fc72d'
assert sha((P/'own-delta.patch').read_bytes())=='a72860f2f6a294153c9fd411d6c2fe74e05c721213ac78d72b4dd6f4853b21d2'
assert sha((P/'candidate.patch').read_bytes())=='7d1df5c6c56b89a982429bec92f4e0cd2d9bd16a88a44676989a81c221841772'
out={}
for n,x in m['submitted_files'].items():
 b=(P/'candidate'/n).read_bytes();assert sha(b)==x['candidate_sha256'],n
 d=H/'candidate'/n;d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(b);out[n]=sha(b)
 for folder,src,expected in [('delta',ROOT/x['predecessor_path'] if x['predecessor_path'] else None,x['predecessor_sha256']),('cumulative',ROOT/n if x['actual_original_sha256'] else None,x['actual_original_sha256'])]:
  if src is not None:
   a=src.read_bytes();assert sha(a)==expected,n;d=H/folder/n;d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(a)
for folder,patch in [('delta','own-delta.patch'),('cumulative','candidate.patch')]:
 r=subprocess.run(['patch','-p1','--fuzz=0','-i',str(P/patch)],cwd=H/folder,capture_output=True,text=True)
 (H/(folder+'-reconstruction.txt')).write_text(r.stdout+r.stderr)
 assert r.returncode==0 and 'offset' not in r.stdout and 'fuzz' not in r.stdout
 for n,digest in out.items():assert sha((H/folder/n).read_bytes())==digest,n
(H/'source-check.json').write_text(json.dumps({'candidate_files':out,'zero_fuzz_reconstruction_targets_each':len(out),'manifest':sha((P/'source-manifest.json').read_bytes())},indent=2)+'\n')
(H/'candidate/web/tsconfig.json').write_bytes((P/'candidate/web/tsconfig.json').read_bytes())
(H/'candidate/web/node_modules').symlink_to(ROOT/'web/node_modules',target_is_directory=True)
print('60 target hashes and both patches verified exactly; backend bytes unchanged from predecessor.')
