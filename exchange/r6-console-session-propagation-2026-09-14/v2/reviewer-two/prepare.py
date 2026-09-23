from pathlib import Path
import hashlib,json,subprocess
r=Path.cwd();p=r/'exchange/r6-console-session-propagation-2026-09-14/v2';o=p/'reviewer-two';base=p.parent
h=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
expected={'README.md':'5ae4163d9585c7f17229b21077d8ddbabddcd7c526b0df239673e1cd875e8d95','source-manifest.json':'21436bd666f7f410caf6ef9d5abe0d94f6293751311fce54f330b9f0dc44fc6b','candidate.patch':'4a6d7e20cc6cab5374abd1db95bfccefee982bbd7822042e203317c97543d836','public-refusal-only.patch':'b354df3133caa8ccc55f348c04e8a57179b9c7e172d5063ea3c85970f717d96b'}
for n,s in expected.items():assert h(p/n)==s,n
m=json.loads((p/'source-manifest.json').read_text());assert h(base/'source-manifest.json')==m['predecessor_source_manifest_sha256']
for n,v in m['files'].items():
 assert h(p/'candidate'/n)==v['candidate_sha256'],n
 assert (h(base/'candidate'/n) if (base/'candidate'/n).exists() else None)==v['predecessor_sha256'],n
 assert (h(r/n) if (r/n).exists() else None)==v['product_base_sha256'],n
 for kind,src,sha in [('candidate',p/'candidate'/n,v['candidate_sha256']),('predecessor',base/'candidate'/n,v['predecessor_sha256'])]:
  if sha is not None:to=o/kind/n;to.parent.mkdir(parents=True,exist_ok=True);to.write_bytes(src.read_bytes())
counts={}
for name,patch,key,original in [('cumulative','candidate.patch','product_base_sha256',r),('narrow','public-refusal-only.patch','predecessor_sha256',base/'candidate')]:
 d=o/('reconstruct-'+name);d.mkdir()
 for n,v in m['files'].items():
  if v[key] is not None:to=d/n;to.parent.mkdir(parents=True,exist_ok=True);to.write_bytes((original/n).read_bytes())
 cp=subprocess.run(['/usr/bin/patch','--batch','--fuzz=0','-p1'],cwd=d,input=(p/patch).read_bytes(),capture_output=True)
 (o/(name+'-reconstruction.txt')).write_bytes(cp.stdout+cp.stderr);assert cp.returncode==0
 for n,v in m['files'].items():assert h(d/n)==v['candidate_sha256'],n
 counts[name]=len(m['files'])
probes=o/'probes';probes.mkdir()
for n,s in [('public-refusal.test.tsx','7aacdd718a4733e8ecba7b094560075171763a43317f2987acdf8f7bc2359480'),('public-states.test.tsx','0a2c0c5cd1ff40ae32fc428575d593137f72f4cc9398ff09b04d6c05e650811a')]:
 src=base/'reviewer-one/probes'/n;assert h(src)==s;(probes/n).write_bytes(src.read_bytes())
for directory in [o,o/'candidate/web',o/'predecessor/web']:(directory/'node_modules').symlink_to(r/'web/node_modules',target_is_directory=True)
(o/'candidate/web/tsconfig.json').write_text(json.dumps({'compilerOptions':{'target':'ES2022','lib':['ES2022','DOM','DOM.Iterable'],'module':'ESNext','moduleResolution':'bundler','jsx':'react-jsx','strict':True,'noUnusedLocals':True,'noUnusedParameters':True,'noEmit':True,'skipLibCheck':True},'include':['src','../../probes']},indent=2))
(o/'candidate/web/src/reviewer-two-assets.d.ts').write_text("declare module '*.css?raw' { const value: string; export default value }\n")
config='import {defineConfig} from '+json.dumps(str(r/'web/node_modules/vitest/dist/config.js'))+';\nimport react from '+json.dumps(str(r/'web/node_modules/@vitejs/plugin-react/dist/index.js'))+';\nexport default defineConfig({root:'+json.dumps(str(o))+',cacheDir:'+json.dumps(str(o/'cache'))+',plugins:[react()],test:{css:true,environment:"jsdom",globals:true,include:["probes/*.test.tsx","candidate/web/src/console/SessionPropagationMatrix.test.tsx","candidate/web/src/console/SessionPropagation.test.tsx","candidate/web/src/console/PublicSessionRevocation.test.tsx"],reporters:["verbose"]}});\n'
(o/'vitest.config.mjs').write_text(config)
(o/'source-verification.json').write_text(json.dumps({'artifacts':expected,'source_manifest':m,'reconstruction':counts,'present_originals':sum(v['product_base_sha256'] is not None for v in m['files'].values()),'absent_originals':sum(v['product_base_sha256'] is None for v in m['files'].values())},indent=2)+'\n')
print(json.dumps(counts))
