from pathlib import Path
import hashlib,json,subprocess
r=Path.cwd();p=r/'exchange/r6-holds-client-2026-09-14/v2';o=p/'reviewer-two';base=p.parent
h=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
expected={'README.md':'5f0218787e8d57fbe515046a24c0c825f464be1cc19075cc4cefcad5a8d1ccdb','source-manifest.json':'18ed55b7e51b5e134ab29d7998d684f044bcc4a542e5f9ad28b156f8562bc633','COPY-DELTA.md':'79e19397e3f48ccfc4b9786c3f31505090d7c1ae9bd23bd19653b9bbcfa1cf6c'}
for n,s in expected.items():assert h(p/n)==s,n
m=json.loads((p/'source-manifest.json').read_text());assert h(base/'source-manifest.json')==m['v1_manifest_sha256']
session=r/'exchange/r6-console-session-propagation-2026-09-14/v2';assert h(session/'source-manifest.json')==m['session_v2_manifest_sha256']
for n,s in m['patches'].items():assert h(p/n)==s,n
for n,v in m['submitted_files'].items():
 assert h(p/'candidate'/n)==v['candidate_sha256'],n
 assert (h(base/'candidate'/n) if (base/'candidate'/n).exists() else None)==v['v1_sha256'],n
 assert (h(r/n) if (r/n).exists() else None)==v['actual_original_sha256'],n
 if n in m['session_runtime_overrides']:assert h(session/'candidate'/n)==v['candidate_sha256'],n
 to=o/'candidate'/n;to.parent.mkdir(parents=True,exist_ok=True);to.write_bytes((p/'candidate'/n).read_bytes())
counts={}
for label,patch,names,key,src in [('own','holds-only.patch',m['own_targets'],'v1_sha256',base/'candidate'),('successor','successor.patch',m['own_targets']+m['session_runtime_overrides'],'v1_sha256',base/'candidate'),('cumulative','candidate.patch',list(m['submitted_files']),'actual_original_sha256',r)]:
 d=o/('reconstruct-'+label);d.mkdir()
 for n in names:
  if m['submitted_files'][n][key] is not None:to=d/n;to.parent.mkdir(parents=True,exist_ok=True);to.write_bytes((src/n).read_bytes())
 cp=subprocess.run(['/usr/bin/patch','--batch','--fuzz=0','-p1'],cwd=d,input=(p/patch).read_bytes(),capture_output=True);(o/(label+'-reconstruction.txt')).write_bytes(cp.stdout+cp.stderr);assert cp.returncode==0
 for n in names:assert h(d/n)==m['submitted_files'][n]['candidate_sha256'],n
 counts[label]=len(names)
web=o/'candidate/web';(web/'node_modules').symlink_to(r/'web/node_modules',target_is_directory=True)
(web/'tsconfig.json').write_bytes((p/'candidate/web/tsconfig.json').read_bytes())
(web/'src/reviewer-assets.d.ts').write_text("declare module '*.css?raw' { const value: string; export default value }\n")
config='import {defineConfig} from '+json.dumps(str(r/'web/node_modules/vitest/dist/config.js'))+';\nimport react from '+json.dumps(str(r/'web/node_modules/@vitejs/plugin-react/dist/index.js'))+';\nexport default defineConfig({root:'+json.dumps(str(web))+',cacheDir:'+json.dumps(str(o/'cache'))+',plugins:[react()],test:{css:true,environment:"jsdom",globals:true,include:["src/console/reviewer*.test.tsx","src/console/HoldsReview.test.tsx","src/console/HoldsRecovery.test.tsx","src/console/HoldsRemovalProbe.test.tsx"],reporters:["verbose"]}});\n'
(o/'vitest.config.mjs').write_text(config)
(o/'source-verification.json').write_text(json.dumps({'artifacts':expected,'manifest':m,'reconstruction':counts},indent=2)+'\n');print(json.dumps(counts))
