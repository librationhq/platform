from pathlib import Path
import hashlib,json,shutil,difflib,subprocess
p=Path(__file__).resolve().parent;root=p.parent.parent.parent;v1=p.parent/'client-candidate'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
old=json.loads((p/'predecessor-manifest.json').read_text());assert sha(p/'predecessor-manifest.json')=='434ff1e1b94033450bb2d2bff30d3acb86f4f99ec67fda901bdefe9e40a3ae46'
base=json.loads((v1/'base-manifest.json').read_text())
new='web/src/console/QuarantineGeneration.test.tsx';targets=sorted(set(old['files'])|{new});files={};diffs={x:[] for x in ['v2-delta','own-delta','candidate']}
for name in targets:
 expected=old['files'].get(name,{});current=p/'candidate'/name;prev=p/'base'/name;ancestor=v1/'base'/name;actual=root/name
 if name in old['files']:assert sha(prev)==expected['candidate_sha256'],name
 assert (sha(actual) if actual.exists() else None)==expected.get('actual_original_sha256'),name
 after=current.read_text();files[name]={'candidate_sha256':sha(current),'predecessor_sha256':expected.get('candidate_sha256'),'base_sha256':expected.get('base_sha256'),'actual_original_sha256':expected.get('actual_original_sha256'),'changed_in_v2':name==new or sha(current)!=expected['candidate_sha256']}
 for kind,source,exists in [('v2-delta',prev,name in old['files']),('own-delta',ancestor,name in base['submitted_files']),('candidate',actual,actual.exists())]:
  before=source.read_text() if exists else ''
  diffs[kind].append(''.join(difflib.unified_diff(before.splitlines(keepends=True),after.splitlines(keepends=True),fromfile='a/'+name if exists else '/dev/null',tofile='b/'+name)))
for kind,parts in diffs.items():(p/(kind+'.patch')).write_text(''.join(parts))
proof={}
for kind in diffs:
 dest=p/'reconstruction'/kind;dest.mkdir(parents=True)
 for name in targets:
  src=p/'base'/name if kind=='v2-delta' and name in old['files'] else v1/'base'/name if kind=='own-delta' and name in base['submitted_files'] else root/name if kind=='candidate' else None
  if src is not None and src.exists():out=dest/name;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,out)
 run=subprocess.run(['patch','--batch','--fuzz=0','-p1','-i',str(p/(kind+'.patch'))],cwd=dest,capture_output=True,text=True)
 capture=p/'reconstruction'/(kind+'.txt');capture.write_text(run.stdout+run.stderr)
 assert run.returncode==0 and 'offset' not in run.stdout and 'fuzz' not in run.stdout,(kind,run.stdout)
 for name,v in files.items():assert sha(dest/name)==v['candidate_sha256'],(kind,name)
 proof[kind]={'patch_sha256':sha(p/(kind+'.patch')),'capture_sha256':sha(capture),'reconstructed_targets':len(files)}
manifest={'status':'frozen maker successor; two independent reviews and actual browser/API qualification owed','predecessor_manifest_sha256':sha(p/'predecessor-manifest.json'),'ancestor61_manifest_sha256':sha(v1/'base-manifest.json'),'files':files,'v2_changed_files':[n for n,v in files.items() if v['changed_in_v2']],'reconstruction':proof,'test_support':{n:sha(p/'candidate/web'/n) for n in ['vitest.config.mjs','tsconfig.json','probe.config.mjs','generation.config.mjs']},'replayed_reviewer_sources':{n:sha(p/'candidate/web/src/console'/n) for n in ['ReviewerOneQuarantine.test.tsx','ReviewerTwo.test.tsx']}}
(p/'source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({'source_manifest_sha256':sha(p/'source-manifest.json'),'targets':len(files),'changed_in_v2':manifest['v2_changed_files'],'runtime':files['web/src/console/Quarantine.tsx']['candidate_sha256'],'patches':{k:v['patch_sha256'] for k,v in proof.items()}},indent=2))
