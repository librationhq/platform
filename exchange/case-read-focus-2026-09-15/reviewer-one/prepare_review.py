"""Finite exchange-only reconstruction for independent focus review."""
import hashlib,json,shutil,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
PACKET=HERE.parent
ROOT=HERE.parents[2]
EXPECTED={'README.md':'c06ac2d99f8f7ef6a3b39efb64af384b7cb731f4e4b0d48564157bd039839faf','source-manifest.json':'6dfc13885d2c01e6457a41f26afe3b6bbcf74687715214b90e9165d9ed6c7328','own-delta.patch':'fea9824721f4b593c8c05ef0b7d6eb7a5e7a201b82ebd2bef01c517f3e40b393','candidate.patch':'23ac1239e7a118e9d0d84a4f7fbe19e855d8a73de9f3796f54f76bc9fb20dae4'}
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def safe(name):
 p=Path(name)
 assert not p.is_absolute() and '..' not in p.parts
 assert not any(x in name.lower() for x in ('vault','dossier','founder-lane','sealed-lane','answers','.env','sheets/'))
 return p
assert ROOT.name=='Libration AI Platform'
for name,want in EXPECTED.items():assert sha(PACKET/name)==want,name
m=json.loads((PACKET/'source-manifest.json').read_text())
previous=ROOT/'exchange/delivery-failure-honesty-2026-09-15/read-error-v2/source-manifest.json'
assert sha(previous)==m['predecessor_manifest_sha256']
prior=json.loads(previous.read_text())
assert len(m['submitted_files'])==60
for name in ('runtime','own-reconstruction','cumulative-reconstruction'):
 assert not (HERE/name).exists()
 (HERE/name).mkdir()
changes=[]
for name,item in m['submitted_files'].items():
 rel=safe(name)
 assert name.startswith(('web/','packages/spine/'))
 source=ROOT/safe(item['candidate_path'])
 assert sha(source)==item['candidate_sha256'],name
 before=ROOT/safe(item['predecessor_path']) if item['predecessor_path'] else None
 if before:assert sha(before)==item['predecessor_sha256'],name
 original=ROOT/rel
 if item['actual_original_sha256']:assert sha(original)==item['actual_original_sha256'],name
 else:assert not original.exists(),name
 for folder,origin in [('runtime',source),('own-reconstruction',before),('cumulative-reconstruction',original if item['actual_original_sha256'] else None)]:
  dest=HERE/folder/rel
  dest.parent.mkdir(parents=True,exist_ok=True)
  if origin:shutil.copyfile(origin,dest)
 if name not in prior['submitted_files'] or prior['submitted_files'][name]['candidate_sha256']!=item['candidate_sha256']:changes.append(name)
assert set(changes)==set(m['own_targets']) and len(changes)==2
patches={}
for folder,patch in [('own-reconstruction','own-delta.patch'),('cumulative-reconstruction','candidate.patch')]:
 result=subprocess.run(['patch','-p1','--batch','--forward','--fuzz=0','-i',str(PACKET/patch)],cwd=HERE/folder,text=True,capture_output=True)
 (HERE/(folder+'.txt')).write_text(result.stdout+result.stderr)
 assert result.returncode==0 and 'fuzz' not in result.stdout.lower() and 'offset' not in result.stdout.lower(),result.stdout+result.stderr
 for name,item in m['submitted_files'].items():assert sha(HERE/folder/name)==item['candidate_sha256'],(folder,name)
 patches[patch]=sum(line.startswith('+++ b/') for line in (PACKET/patch).read_text().splitlines())
web=HERE/'runtime/web'
(web/'node_modules').symlink_to(ROOT/'web/node_modules',target_is_directory=True)
shutil.copyfile(PACKET/'candidate/web/tsconfig.json',web/'tsconfig.json')
(web/'vitest.reviewer.config.mjs').write_text("import {defineConfig} from 'vitest/config'\nexport default defineConfig({cacheDir:'./.vite-reviewer',test:{environment:'jsdom',globals:true,include:['src/console/CaseReadFocusReviewerOne.test.tsx'],reporters:['verbose']}})\n")
result={'status':'all finite source and patch checks passed','subject':EXPECTED,'source_count':60,'changed_from_predecessor':changes,'unchanged_inherited':58,'patch_counts':patches,'backend_and_copy_and_parser_unchanged':all(m['submitted_files'][name]['candidate_sha256']==item['candidate_sha256'] for name,item in prior['submitted_files'].items() if name.startswith('packages/') or name in ('web/src/console/lexicon.ts','web/src/console/noticeReview.ts'))}
(HERE/'preparation-results.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
