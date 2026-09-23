"""Finite versioned focus/draft cure; no product or prior packet mutations."""
from pathlib import Path
import difflib,hashlib,json,shutil,subprocess,sys
BASE=Path(__file__).resolve().parent;PRE=BASE.parent;ROOT=PRE.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
EXPECTED={'candidate.patch':'f2ea6920de554e7c511d080d655cb1fff5ef600419dd4e668d2f6acf8d3487bd','consumer-only.patch':'7900975312d31de0daf8d7dd4510f5e5e7207df0b57c79e4dadc35762ac482e2','source-manifest.json':'8845c9413c4fa3c744bc628099710c95638c06bd8d2c3c13a6dd4b6f86faa5a4','reviewer-one/independent-review.md':'c63658ddff953c976eff32e0e5389698e3420c0277e1bc3d1f19c717b0a34177','reviewer-one/independent.test.tsx':'e70fda09d423de26532eca56631cef4e6c2234d7381c151b14d3d4b6919d658c','COPY-AND-COVERAGE.md':'63f57e213c92be484e9de57767630f3374a84faa75e79f14166b7d8e456470a6'}
for path,digest in EXPECTED.items():assert sha(PRE/path)==digest,path
old=json.loads((PRE/'source-manifest.json').read_text())
changed='web/src/console/CampusSends.tsx';newtest='web/src/console/CampusSendsReadRecovery.test.tsx'
for row in old['files']:
 assert sha(PRE/'candidate'/row['path'])==row['candidate_sha256'],row['path']
 if row['path']!=changed:assert sha(BASE/'candidate'/row['path'])==row['candidate_sha256'],row['path']
 source=ROOT/row['path'];assert (sha(source) if source.exists() else None)==row['source_sha256'],row['path']
assert sha(BASE/'probes/independent.test.tsx')==EXPECTED['reviewer-one/independent.test.tsx']
assert sha(BASE/'baseline/reviewer-one/independent.test.tsx')==EXPECTED['reviewer-one/independent.test.tsx']
assert (BASE/'candidate'/newtest).read_text().replace("from './","from '../candidate/web/src/console/")==(BASE/'probes/read-recovery.test.tsx').read_text()
for row in json.loads((BASE/'inputs.json').read_text()):
 assert sha(ROOT/row['source'])==row['sha256'],row['source']
 if row['target']!=changed:assert sha(BASE/'candidate'/row['target'])==row['sha256'],row['target']
if '--verify' in sys.argv:
 m=json.loads((BASE/'source-manifest.json').read_text())
 for r in m['files']:assert sha(BASE/'candidate'/r['path'])==r['candidate_sha256'],r['path']
 for name,digest in m['patches'].items():assert sha(BASE/name)==digest,name
 print('v1 originals/reviews, exact unchanged probes/dependencies, v2 source and patches verified; no writes.')
 raise SystemExit(0)
own=[r['path'] for r in old['files'] if r['role']=='own']+[newtest]
allfiles=[r['path'] for r in old['files']]+[newtest]
for label,paths,source_root in [('focus-and-draft-only.patch',[changed,newtest],PRE/'candidate'),('consumer-only.patch',own,ROOT),('candidate.patch',allfiles,ROOT)]:
 chunks=[]
 for rel in paths:
  before=source_root/rel;after=BASE/'candidate'/rel
  chunks.extend(difflib.unified_diff(before.read_text().splitlines(keepends=True) if before.exists() else [],after.read_text().splitlines(keepends=True),fromfile='a/'+rel if before.exists() else '/dev/null',tofile='b/'+rel))
 (BASE/label).write_text(''.join(chunks));work=BASE/('reconstruct-'+label.removesuffix('.patch'));assert not work.exists();work.mkdir()
 for rel in paths:
  source=source_root/rel
  if source.exists():dest=work/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dest)
 run=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(BASE/label)],cwd=work,capture_output=True,text=True);assert run.returncode==0,run.stdout+run.stderr
 for rel in paths:assert sha(work/rel)==sha(BASE/'candidate'/rel),rel
 print(f'{label}: exact {len(paths)}-target reconstruction; SHA256 {sha(BASE/label)}')
files=[]
for rel in allfiles:
 source=ROOT/rel;prior=PRE/'candidate'/rel
 files.append({'path':rel,'role':'own' if rel in own else 'unchanged dependency','original_sha256':sha(source) if source.exists() else None,'v1_sha256':sha(prior) if prior.exists() else None,'candidate_sha256':sha(BASE/'candidate'/rel)})
m={'scope':'T0 off-cliff exchange-only maker v2; no approval/landing','predecessor':EXPECTED,'files':files,'finite_inputs':json.loads((BASE/'inputs.json').read_text()),'patches':{name:sha(BASE/name) for name in ['candidate.patch','consumer-only.patch','focus-and-draft-only.patch']},'external_shared_changed':False,'new_product_copy':False,'server_dependency':old['reviewed_server_dependency']}
(BASE/'source-manifest.json').write_text(json.dumps(m,indent=2)+'\n');print('source-manifest.json: '+sha(BASE/'source-manifest.json'))
