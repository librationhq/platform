from pathlib import Path
import hashlib,json,subprocess
root=Path.cwd();p=root/'exchange/r6-freeze-client-2026-09-14';out=p/'integration/reviewer-two'
h=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
expected={'v2/source-manifest.json':'b86ee04ff9ce9300b66d9535f6119e8003c6929e1c398b913938e8e9323e2fed','v2/focus-and-draft-only.patch':'78792514846d3ff829e57c79b0d22012a83db573a15b7dffd534a12429f8587d','integration/source-manifest.json':'126618e0a2a6936fd36bdcbf165be6e5693deb835954d2867475633bf65cab64','integration/cure.patch':'0e80e158de0af0f4c3171c724eb7db5048c1d7f700caf27c2a9c494c5bb7614d','live-snapshot-manifest.json':'a049936b5da902b7dacc9fac1740a63221b682f98a63f901ad4a7fa0555f472e'}
for path,sha in expected.items(): assert h(p/path)==sha,path
am=json.loads((p/'v2/source-manifest.json').read_text()); bm=json.loads((p/'integration/source-manifest.json').read_text());sm=json.loads((p/'live-snapshot-manifest.json').read_text())
for name,sha in am['patches'].items():assert h(p/'v2'/name)==sha
for row in am['files']:
 assert h(p/'v2/candidate'/row['path'])==row['candidate_sha256']
 old=p/'candidate'/row['path'];assert (h(old) if old.exists() else None)==row['v1_sha256']
for path,row in bm['files'].items():
 assert h(root/row['candidate_path'])==row['candidate_sha256']
 assert (h(root/row['before_path']) if row['before_path'] else None)==row['before_sha256']
for path,row in sm['files'].items():
 assert h(root/row['source'])==row['sha256'];assert h(p/'live-snapshot'/path)==row['sha256']
def write(dest,data):dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
for mode in ['current','before-A','before-B']:
 runtime=out/mode
 for path,row in sm['files'].items():write(runtime/path,(p/'live-snapshot'/path).read_bytes())
 if mode!='before-A':write(runtime/'web/src/console/CampusSends.tsx',(p/'v2/candidate/web/src/console/CampusSends.tsx').read_bytes())
 if mode!='before-B':
  for path,row in bm['files'].items():write(runtime/path,(root/row['candidate_path']).read_bytes())
 mods=runtime/'web/node_modules'
 if not mods.exists():mods.symlink_to(root/'web/node_modules',target_is_directory=True)
 config='import {defineConfig} from '+json.dumps(str(root/'web/node_modules/vitest/dist/config.js'))+';\nimport react from '+json.dumps(str(root/'web/node_modules/@vitejs/plugin-react/dist/index.js'))+';\nexport default defineConfig({root:'+json.dumps(str(runtime/'web'))+',cacheDir:'+json.dumps(str(runtime/'cache'))+',plugins:[react()],test:{css:true,environment:"jsdom",globals:true,include:["src/console/reviewer-two.test.tsx"],reporters:["verbose"]}});\n'
 (out/(mode+'.config.mjs')).write_text(config)
# Reconstruct both reviewed narrow diffs at zero fuzz against exact predecessor bytes.
counts={}
for label,patch,rows in [('A',p/'v2/focus-and-draft-only.patch',[(r['path'],p/'candidate'/r['path'] if r['v1_sha256'] else None,p/'v2/candidate'/r['path']) for r in am['files'] if r['v1_sha256']!=r['candidate_sha256']]),('B',p/'integration/cure.patch',[(path,root/r['before_path'] if r['before_path'] else None,root/r['candidate_path']) for path,r in bm['files'].items()])]:
 dest=out/('reconstruct-'+label);dest.mkdir(exist_ok=True)
 for path,before,after in rows:
  if before:write(dest/path,before.read_bytes())
 res=subprocess.run(['/usr/bin/patch','--batch','--fuzz=0','-p1'],cwd=dest,input=patch.read_bytes(),capture_output=True)
 (out/('reconstruct-'+label+'.txt')).write_bytes(res.stdout+res.stderr);assert res.returncode==0
 for path,before,after in rows:assert h(dest/path)==h(after)
 counts[label]=len(rows)
record={'artifact_checks':expected,'A_files':am['files'],'B_files':bm['files'],'snapshot_inputs':sm['files'],'reconstructed_targets':counts,'current_runtime':{str(x.relative_to(out/'current')):h(x) for x in (out/'current/web/src').rglob('*') if x.is_file()}}
(out/'source-verification.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({'verified_A_files':len(am['files']),'verified_B_files':len(bm['files']),'verified_snapshot_files':len(sm['files']),'reconstructed_targets':counts}))
