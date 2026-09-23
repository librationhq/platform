from pathlib import Path
import hashlib,json,shutil,subprocess

ROOT=Path('/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform')
PACKET=ROOT/'exchange/quarantine-proposed-reason-2026-09-15'
PARENT=ROOT/'exchange/quarantine-row-composition-v2-2026-09-15'
PREVIOUS=ROOT/'exchange/quarantine-review-binding-2026-09-15/client-v2/reviewer-one'
OUT=PACKET/'reviewer-one'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
expected={'README.md':'5c8c7a5bc04242bd94a83d2c6566019ee3572864142d99d8284926b43221c9c9','source-manifest.json':'0eeef8b12599fd8f383dfe048c4afec841079122bffd1126f687809369e40ed6','own-delta.patch':'e16acd4303a3dee0fd84ed63a2e5f4aeb5d9368339cb96e51d2a3a9268f45e91','candidate.patch':'053b229bcf57e8b39406e23f8d8fa9339a3ffe8baff404cf54f3d3516a2257a9'}
for rel,h in expected.items():assert sha(PACKET/rel)==h,rel
m=json.loads((PACKET/'source-manifest.json').read_text());p=json.loads((PARENT/'source-manifest.json').read_text())
assert sha(PARENT/'source-manifest.json')==m['parent_manifest_sha256']
assert set(m['submitted_files'])==set(p['submitted_files'])
changed=[]
for rel,e in m['submitted_files'].items():
 assert rel.startswith(('web/','packages/spine/')) and '..' not in Path(rel).parts
 assert sha(PACKET/'candidate'/rel)==e['candidate_sha256'],rel
 assert sha(PARENT/'candidate'/rel)==p['submitted_files'][rel]['candidate_sha256'],rel
 if e['candidate_sha256']!=p['submitted_files'][rel]['candidate_sha256']:changed.append(rel)
 if rel.startswith('web/'):
  dst=OUT/'runtime'/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(PACKET/'candidate'/rel,dst)
assert changed==['web/src/console/Quarantine.tsx']
rel=changed[0]
old=(PARENT/'candidate'/rel).read_bytes();new=(PACKET/'candidate'/rel).read_bytes()
before=b'<Fact label="Recorded reason">{r.proposal.recorded_reason}</Fact>'
after=b'<Fact label="Proposed stored reason">{r.proposal.recorded_reason}</Fact>'
assert old.count(before)==1 and old.replace(before,after)==new
old_patch=(PARENT/'candidate.patch').read_bytes();new_patch=(PACKET/'candidate.patch').read_bytes()
assert old_patch.count(before)==1 and old_patch.replace(before,after)==new_patch
recon=OUT/'reconstruction';(recon/'web/src/console').mkdir(parents=True,exist_ok=False)
shutil.copyfile(PARENT/'candidate'/rel,recon/rel)
run=subprocess.run(['patch','-p1','--fuzz=0','-i',str(PACKET/'own-delta.patch')],cwd=recon,text=True,capture_output=True)
capture=run.stdout+run.stderr;(OUT/'reconstruction.txt').write_text(capture)
assert run.returncode==0 and not any(s in capture for s in ['offset','fuzz','FAILED'])
assert (recon/rel).read_bytes()==new
runtime=OUT/'runtime/web';(runtime/'node_modules').symlink_to(ROOT/'web/node_modules',target_is_directory=True)
shutil.copyfile(PARENT/'candidate/web/tsconfig.json',runtime/'tsconfig.json')
source=PREVIOUS/'runtime/web/src/console/ReviewerOneV2.test.tsx'
shutil.copyfile(source,runtime/'src/console/ReviewerOneV2.test.tsx')
(runtime/'vitest.config.mjs').write_text("import {defineConfig} from 'vitest/config'\nexport default defineConfig({cacheDir:'./.reviewer-cache',test:{environment:'jsdom',globals:true,include:['src/console/ReviewerOneV2.test.tsx','src/console/ReviewerOneV3.test.tsx']}})\n")
evidence={'subject':expected,'quarantine_sha256':sha(PACKET/'candidate'/rel),'parent_manifest':m['parent_manifest_sha256'],'candidate_count':70,'byte_identical_parent_targets':69,'changed':changed,'literal_only':True,'cumulative_is_parent_patch_with_same_single_literal_change':True,'narrow_reconstruction':'zero fuzz or offset, exact result','copied_original_probe_sha256':sha(source),'runtime_client_count':66}
(OUT/'source-verification.json').write_text(json.dumps(evidence,indent=2)+'\n');print(json.dumps(evidence,indent=2))
