from pathlib import Path
import hashlib,json,difflib,subprocess
HERE=Path(__file__).resolve().parent;REPO=HERE.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=json.loads((HERE/'predecessor-manifest.json').read_text())
for name,entry in manifest.items():assert sha(REPO/entry['source'])==entry['sha256'],name
assert sha(REPO/'exchange/r6-contact-attempt-retention-2026-09-14/candidate.patch')=='2ada0a92c3507cbff49daa31ac119f290f280d3c88d115bdf8e648ce6e129077'
groups={'dispatch':['Dispatch.tsx','Dispatch.test.tsx','dispatchReview.ts'], 'contact':['Escalations.tsx','Escalations.test.tsx','EscalationsRetention.test.tsx']}
shared=['actionResponse.ts','actionResponse.test.tsx']
files={};patches={}
def target(name):return 'web/src/console/'+name
def patch(names,base):
 parts=[]
 for name in names:
  path=target(name);old=base/path if base else None;new=HERE/'candidate'/path
  before=old.read_text() if old and old.is_file() else '';after=new.read_text()
  if before==after:continue
  parts.append('diff --git a/'+path+' b/'+path+'\n')
  if not old or not old.is_file():parts.append('new file mode 100644\n')
  parts.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/'+path if old and old.is_file() else '/dev/null',tofile='b/'+path))
 return ''.join(parts)
for group,names in groups.items():
 for suffix,base in [('delta',HERE/'predecessor'),('cumulative',REPO)]:
  p=HERE/(group+'-'+suffix+'.patch');p.write_text(patch(names,base));patches[p.name]=sha(p)
p=HERE/'shared-response.patch';p.write_text(patch(shared,None));patches[p.name]=sha(p)
all_names=[*groups['dispatch'],*groups['contact'],*shared]
for name in all_names:
 path=target(name);original=REPO/path
 files[path]={'original_sha256':sha(original) if original.is_file() else None,'predecessor_sha256':manifest.get(name,{}).get('sha256'),'candidate_sha256':sha(HERE/'candidate'/path)}
recon={}
for mode,base in [('cumulative',REPO),('delta',HERE/'predecessor')]:
 out=HERE/'reconstruction'/mode;out.mkdir(parents=True)
 for name in all_names:
  path=target(name);original=base/path
  if original.is_file():dest=out/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(original.read_bytes())
 logs=[]
 for p in [f'dispatch-{mode}.patch',f'contact-{mode}.patch','shared-response.patch']:
  run=subprocess.run(['/usr/bin/patch','-p1','--batch','-d',str(out)],input=(HERE/p).read_text(),text=True,capture_output=True)
  logs.append(run.stdout+run.stderr);assert run.returncode==0,(p,run.stdout,run.stderr)
 (HERE/f'reconstruction-{mode}.txt').write_text(''.join(logs))
 recon[mode]={path:sha(out/path) for path in files}
 assert all(recon[mode][path]==f['candidate_sha256'] for path,f in files.items())
for path,f in files.items():assert (sha(REPO/path) if (REPO/path).is_file() else None)==f['original_sha256']
result={'scope':'exchange-only maker response-integrity cure; no approval/landing','files':files,'patches':patches,'external_unchanged':{name:entry for name,entry in manifest.items() if name not in [*groups['dispatch'],*groups['contact']]},'reconstruction':recon,'originals_unchanged':True}
(HERE/'source-manifest.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'patches':patches,'source_manifest_sha256':sha(HERE/'source-manifest.json'),'exact_reconstructions':2},indent=2))
