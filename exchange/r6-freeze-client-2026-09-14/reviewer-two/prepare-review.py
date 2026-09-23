from pathlib import Path
import json,hashlib,subprocess,shutil
root=Path.cwd();packet=root/'exchange/r6-freeze-client-2026-09-14';out=packet/'reviewer-two';runtime=out/'runtime';web=runtime/'web'
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expected={'candidate.patch':'f2ea6920de554e7c511d080d655cb1fff5ef600419dd4e668d2f6acf8d3487bd','consumer-only.patch':'7900975312d31de0daf8d7dd4510f5e5e7207df0b57c79e4dadc35762ac482e2','source-manifest.json':'8845c9413c4fa3c744bc628099710c95638c06bd8d2c3c13a6dd4b6f86faa5a4'}
for n,v in expected.items():assert h(packet/n)==v,n
m=json.loads((packet/'source-manifest.json').read_text());check={'artifacts':expected,'files':m['files'],'inputs':{},'server_dependencies':{}}
for row in m['files']:
 p=root/row['path'];assert (h(p) if p.exists() else None)==row['source_sha256'],row['path'];assert h(packet/'candidate'/row['path'])==row['candidate_sha256']
for row in m['finite_inputs']:
 assert h(root/row['source'])==row['sha256'];check['inputs'][row['source']]=row['sha256']
 dest=runtime/row['target'];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes((root/row['source']).read_bytes())
for rel,sha in m['source_basis'].items():assert h(root/rel)==sha;check['inputs'][rel]=sha
for group,folder in [('core_v2',root/'exchange/r6-freeze-review-binding-2026-09-14/v2'),('posture_v2',root/'exchange/r6-freeze-review-binding-2026-09-14/posture-cure/v2')]:
 for suffix,name in [('patch','candidate.patch'),('manifest','source-manifest.json')]:
  assert h(folder/name)==m['reviewed_server_dependency'][group+'_'+suffix];check['server_dependencies'][str((folder/name).relative_to(root))]=h(folder/name)
for row in m['files']:
 dest=runtime/row['path'];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes((packet/'candidate'/row['path']).read_bytes())
for patchname in ('candidate.patch','consumer-only.patch'):
 dest=out/('reconstruct-'+patchname);dest.mkdir(exist_ok=True)
 selected=[r for r in m['files'] if patchname=='candidate.patch' or r['role']=='own']
 for row in selected:
  if row['source_sha256'] is not None:
   p=dest/row['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((root/row['path']).read_bytes())
 result=subprocess.run(['/usr/bin/patch','-p1','--batch','--fuzz=0'],cwd=dest,input=(packet/patchname).read_bytes(),capture_output=True)
 assert result.returncode==0,result.stdout+result.stderr
 for row in selected:assert h(dest/row['path'])==row['candidate_sha256']
 check['reconstruct-'+patchname]=len(selected)
if not (web/'node_modules').exists():(web/'node_modules').symlink_to(root/'web/node_modules',target_is_directory=True)
(out/'vitest.config.mjs').write_text('import {defineConfig} from '+json.dumps(str(root/'web/node_modules/vitest/dist/config.js'))+';\nimport react from '+json.dumps(str(root/'web/node_modules/@vitejs/plugin-react/dist/index.js'))+';\nexport default defineConfig({root:'+json.dumps(str(web))+',cacheDir:'+json.dumps(str(out/'cache'))+',plugins:[react()],test:{css:true,environment:"jsdom",globals:true,include:["src/console/reviewer-two.test.tsx"],reporters:["verbose"]}});\n')
(out/'source-verification.json').write_text(json.dumps(check,indent=2)+'\n')
print('11 cumulative and 8 own targets reconstruct exactly; source, finite inputs, and both server dependency artifacts match.')
