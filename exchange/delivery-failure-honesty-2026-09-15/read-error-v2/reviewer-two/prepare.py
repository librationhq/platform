from pathlib import Path
import hashlib,json,shutil,subprocess
ROOT=Path.cwd()
PACKET=ROOT/'exchange/delivery-failure-honesty-2026-09-15/read-error-v2'
OUT=PACKET/'reviewer-two'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(PACKET/'source-manifest.json')=='feead8950e182df806b5e02f94f6f006dc73545dc8c54fcdf43335c452c4f52d'
m=json.loads((PACKET/'source-manifest.json').read_text())
verified={}
for rel,v in m['submitted_files'].items():
 src=PACKET/'candidate'/rel
 assert sha(src)==v['candidate_sha256'],rel
 verified[rel]=sha(src)
 if rel.startswith('web/'):
  dest=OUT/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest)
for patchname,baseline in [('own-delta.patch','own-reconstruction'),('candidate.patch','cumulative-reconstruction')]:
 assert sha(PACKET/patchname)==m['patches'][patchname]['sha256']
 target=OUT/baseline;target.mkdir()
 chosen=m['own_targets'] if patchname=='own-delta.patch' else m['submitted_files']
 for rel in chosen:
  v=m['submitted_files'][rel]
  src=ROOT/v['predecessor_path'] if patchname=='own-delta.patch' and v['predecessor_path'] else ROOT/rel
  expected=v['predecessor_sha256'] if patchname=='own-delta.patch' else v['actual_original_sha256']
  if expected:
   assert sha(src)==expected,(rel,sha(src),expected)
   dest=target/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest)
 run=subprocess.run(['patch','-p1','--batch','--fuzz=0','-i',str(PACKET/patchname)],cwd=target,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 (OUT/(baseline+'.txt')).write_text(run.stdout)
 assert run.returncode==0 and 'offset' not in run.stdout and 'fuzz' not in run.stdout,run.stdout
 for rel in chosen:
  assert sha(target/rel)==m['submitted_files'][rel]['candidate_sha256'],rel
for n in ['tsconfig.json']:
 shutil.copyfile(PACKET/'candidate/web'/n,OUT/'web'/n)
(OUT/'web/node_modules').symlink_to(ROOT/'web/node_modules',target_is_directory=True)
(OUT/'web/vitest.config.mjs').write_text("import {defineConfig} from 'vitest/config'\nexport default defineConfig({cacheDir:'.cache-reviewer-two',test:{environment:'jsdom',globals:true,include:['src/console/CaseRoom.test.tsx','src/console/CaseReadFailure.test.tsx','src/console/FailureHonestyIndependent.test.tsx','src/console/FailureReadAbsenceIndependent.test.tsx','src/console/ReadRecoveryIndependent.test.tsx']}})\n")
(OUT/'source-bindings.json').write_text(json.dumps({'subject_manifest':sha(PACKET/'source-manifest.json'),'sources':verified,'patches':m['patches'],'reconstructions':'zero-fuzz and no-offset exact match for all respective targets'},indent=2)+'\n')
print(json.dumps({'verified_sources':len(verified),'web_sources':sum(s.startswith('web/') for s in verified),'own_targets':len(m['own_targets']),'cumulative_sources':len(m['submitted_files']),'proof':'all hashes and both reconstructions match'}))
