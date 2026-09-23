"""Separate immutable successor recheck; preserve the original reviewer refusal."""
import hashlib,json,shutil,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
PACKET=HERE.parent
ROOT=HERE.parents[3]
PRIOR=PACKET.parent/'candidate-work'
EXPECTED={
 'README.md':'34e60a1a2cf8ab249c2514a9d5e28362fcd6eceaa4aeee561863961bbe0c8111',
 'source-manifest.json':'feead8950e182df806b5e02f94f6f006dc73545dc8c54fcdf43335c452c4f52d',
 'own-delta.patch':'742e1a8011ada738990725e564d0c9a7ecde6fa90e4ad5fd2a250fc2786d8aee',
 'candidate.patch':'30c98f6dd64ddb2bcc9a371213ba0878e998f4089fa80f3f22099ffd276c1db3'}
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def relpath(name):
 p=Path(name)
 assert not p.is_absolute() and '..' not in p.parts
 assert not any(x in str(p).lower() for x in ('vault','dossier','founder-lane','sealed-lane','answers','.env','sheets/'))
 return p
for name,want in EXPECTED.items():assert sha(PACKET/name)==want,name
m=json.loads((PACKET/'source-manifest.json').read_text())
prior_manifest=json.loads((PRIOR/'source-manifest.json').read_text())
assert m['parent_manifest_sha256']==sha(PRIOR/'source-manifest.json')
assert len(m['submitted_files'])==59
for name in ('own-reconstruction','cumulative-reconstruction','runtime'):
 assert not (HERE/name).exists()
 (HERE/name).mkdir()
differences=[]
for name,item in m['submitted_files'].items():
 rel=relpath(name)
 assert name.startswith(('web/','packages/spine/'))
 candidate=PACKET/'candidate'/rel
 assert sha(candidate)==item['candidate_sha256'],name
 original=ROOT/rel
 if item['actual_original_sha256']:assert sha(original)==item['actual_original_sha256'],name
 else:assert not original.exists(),name
 previous=ROOT/relpath(item['predecessor_path']) if item['predecessor_path'] else None
 if previous:assert sha(previous)==item['predecessor_sha256'],name
 if name not in prior_manifest['submitted_files'] or prior_manifest['submitted_files'][name]['candidate_sha256']!=item['candidate_sha256']:differences.append(name)
 for directory,source in [('own-reconstruction',previous),('cumulative-reconstruction',original if item['actual_original_sha256'] else None),('runtime',candidate)]:
  dest=HERE/directory/rel
  dest.parent.mkdir(parents=True,exist_ok=True)
  if source:shutil.copyfile(source,dest)
assert set(differences)==set(m['own_targets']) and len(differences)==4
patch_counts={}
for directory,patch in [('own-reconstruction','own-delta.patch'),('cumulative-reconstruction','candidate.patch')]:
 run=subprocess.run(['patch','-p1','--batch','--forward','--fuzz=0','-i',str(PACKET/patch)],cwd=HERE/directory,capture_output=True,text=True)
 (HERE/(directory+'.txt')).write_text(run.stdout+run.stderr)
 assert run.returncode==0 and 'offset' not in run.stdout.lower() and 'fuzz' not in run.stdout.lower(),run.stdout+run.stderr
 for name,item in m['submitted_files'].items():assert sha(HERE/directory/name)==item['candidate_sha256'],(directory,name)
 patch_counts[patch]=sum(line.startswith('+++ b/') for line in (PACKET/patch).read_text().splitlines())
assert patch_counts=={'own-delta.patch':4,'candidate.patch':55}
web=HERE/'runtime/web'
shutil.copyfile(PACKET/'candidate/web/tsconfig.json',web/'tsconfig.json')
(web/'node_modules').symlink_to(ROOT/'web/node_modules',target_is_directory=True)
old_probe=PRIOR/'reviewer-one/runtime/web/src/console/FailureReviewerOne.test.tsx'
shutil.copyfile(old_probe,web/'src/console/FailureReviewerOne.test.tsx')
(web/'vitest.reviewer.config.mjs').write_text("import {defineConfig} from 'vitest/config'\nexport default defineConfig({cacheDir:'./.vite-reviewer',test:{environment:'jsdom',globals:true,include:['src/console/FailureReviewerOne.test.tsx','src/console/ReadErrorReviewerOne.test.tsx']}})\n")
results={'status':'exact successor preparation verified','subject':EXPECTED,'sources':59,'changed_from_prior':differences,'unchanged_from_prior':55,'patches':patch_counts,'original_nine_probe_sha256':sha(old_probe),'copied_probe_byte_identical':sha(old_probe)==sha(web/'src/console/FailureReviewerOne.test.tsx'),'all_four_backend_and_parser_unchanged':all(m['submitted_files'][name]['candidate_sha256']==item['candidate_sha256'] for name,item in prior_manifest['submitted_files'].items() if name.startswith('packages/') or name=='web/src/console/noticeReview.ts')}
(HERE/'preparation-results.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results,indent=2))
