from pathlib import Path
import hashlib,json,difflib,subprocess,shutil
p=Path(__file__).resolve().parent;root=p.parent.parent.parent
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
base=json.loads((p/'base-manifest.json').read_text())
assert sha(p/'base-manifest.json')=='6567b65caa7440f5b24d6fb44714b1eec94c05d1b54756d3d873b4420d3f2891'
new=['web/src/console/quarantineReview.ts','web/src/console/quarantineFixtures.ts','web/src/console/quarantineReview.test.ts','web/src/console/QuarantineReview.test.tsx','web/src/console/QuarantinePredecessor.test.tsx']
targets=sorted(set(base['submitted_files'])|set(new));manifest={};delta=[];own=[];cumulative=[]
for target in targets:
 candidate=p/'candidate'/target;old=p/'base'/target;actual=root/target
 expected=base['submitted_files'].get(target,{})
 baseline=old.read_text() if target in base['submitted_files'] else ''
 if target in base['submitted_files']:assert sha(old)==expected['candidate_sha256'],target
 before=actual.read_text() if actual.exists() else ''
 if target in base['submitted_files']:assert (sha(actual) if actual.exists() else None)==expected['actual_original_sha256'],target
 after=candidate.read_text();changed=baseline!=after
 if changed:delta.append(target)
 def diff(before_text):return ''.join(difflib.unified_diff(before_text.splitlines(keepends=True),after.splitlines(keepends=True),fromfile='a/'+target if before_text else '/dev/null',tofile='b/'+target))
 own.append(diff(baseline));cumulative.append(diff(before))
 manifest[target]={'candidate_sha256':sha(candidate),'base_sha256':expected.get('candidate_sha256'),'actual_original_sha256':sha(actual) if actual.exists() else None,'changed_here':changed}
(p/'own-delta.patch').write_text(''.join(own));(p/'candidate.patch').write_text(''.join(cumulative))
replays=p/'reconstruction';replays.mkdir(exist_ok=True);run=replays/str(len(list(replays.iterdir()))+1);run.mkdir()
proof={}
for kind,patch in [('delta','own-delta.patch'),('cumulative','candidate.patch')]:
 dest=run/kind;dest.mkdir()
 for target in targets:
  src=p/'base'/target if kind=='delta' and target in base['submitted_files'] else root/target if kind=='cumulative' else None
  if src is not None and src.exists():
   to=dest/target;to.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,to)
 done=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(p/patch)],cwd=dest,text=True,capture_output=True)
 (run/(kind+'.txt')).write_text(done.stdout+done.stderr);assert done.returncode==0,(kind,done.stdout,done.stderr)
 assert 'offset' not in done.stdout and 'fuzz' not in done.stdout
 for target,v in manifest.items():assert sha(dest/target)==v['candidate_sha256'],(kind,target)
 proof[kind]={'capture':str((run/(kind+'.txt')).relative_to(p)),'sha256':sha(run/(kind+'.txt')),'verified_files':len(manifest)}
result={'status':'frozen maker candidate; independent reviews and composed actual API/browser verification owed','base_manifest_sha256':sha(p/'base-manifest.json'),'files':manifest,'delta_files':delta,'candidate_patch_sha256':sha(p/'candidate.patch'),'own_delta_patch_sha256':sha(p/'own-delta.patch'),'reconstruction':proof,'test_support':{str(f.relative_to(p)):sha(f) for f in [p/'candidate/web/vitest.config.mjs',p/'candidate/web/tsconfig.json']}}
(p/'source-manifest.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'targets':len(targets),'changed_here':len(delta),'source_manifest_sha256':sha(p/'source-manifest.json'),'candidate_patch_sha256':sha(p/'candidate.patch'),'own_delta_patch_sha256':sha(p/'own-delta.patch'),'runtime':{f:manifest[f]['candidate_sha256'] for f in ['web/src/console/Quarantine.tsx','web/src/console/quarantineReview.ts']}},indent=2))
