from pathlib import Path
import hashlib,json,subprocess
r=Path.cwd();p=r/'exchange/r6-holds-client-2026-09-14/v3';o=p/'reviewer-two';base=p.parent/'v2'
h=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
expected={'README.md':'e7b9b8a0342ebf760c075cec2be0a55f55dd29282a988781ab4aba4875cfa492','source-manifest.json':'621120b65227df8a10b6b5bb273d086753f6169671e318031c32f2d774823d7f'}
for n,s in expected.items(): assert h(p/n)==s,n
m=json.loads((p/'source-manifest.json').read_text());assert h(base/'source-manifest.json')==m['predecessor_manifest_sha256']
for n,s in m['patches'].items():assert h(p/n)==s,n
for n,v in m['submitted_files'].items():
 assert h(p/'candidate'/n)==v['candidate_sha256'],n
 assert (h(base/'candidate'/n) if (base/'candidate'/n).exists() else None)==v['predecessor_sha256'],n
 assert (h(r/n) if (r/n).exists() else None)==v['actual_original_sha256'],n
 to=o/'candidate'/n;to.parent.mkdir(parents=True,exist_ok=True);to.write_bytes((p/'candidate'/n).read_bytes())
counts={}
for label,patch,names,key,src in [('ownership','ownership-only.patch',m['own_targets'],'predecessor_sha256',base/'candidate'),('cumulative','candidate.patch',list(m['submitted_files']),'actual_original_sha256',r)]:
 d=o/('reconstruct-'+label);d.mkdir()
 for n in names:
  if m['submitted_files'][n][key] is not None:to=d/n;to.parent.mkdir(parents=True,exist_ok=True);to.write_bytes((src/n).read_bytes())
 cp=subprocess.run(['/usr/bin/patch','--batch','--fuzz=0','-p1'],cwd=d,input=(p/patch).read_bytes(),capture_output=True);(o/(label+'-reconstruction.txt')).write_bytes(cp.stdout+cp.stderr);assert cp.returncode==0
 for n in names:assert h(d/n)==m['submitted_files'][n]['candidate_sha256'],n
 counts[label]=len(names)
web=o/'candidate/web';(web/'node_modules').symlink_to(r/'web/node_modules',target_is_directory=True)
(web/'tsconfig.json').write_bytes((p/'candidate/web/tsconfig.json').read_bytes())
(web/'src/reviewer-assets.d.ts').write_text("declare module '*.css?raw' { const value: string; export default value }\n")
for name in ['reviewer-cancelled-preparation.test.tsx','reviewer-new-recovery.test.tsx']:
 s=(base/'reviewer-two'/name).read_bytes();(o/name).write_bytes(s);(web/'src/console'/name).write_bytes(s)
config='import {defineConfig} from '+json.dumps(str(r/'web/node_modules/vitest/dist/config.js'))+';\nimport react from '+json.dumps(str(r/'web/node_modules/@vitejs/plugin-react/dist/index.js'))+';\nexport default defineConfig({root:'+json.dumps(str(web))+',cacheDir:'+json.dumps(str(o/'cache'))+',plugins:[react()],test:{css:true,environment:"jsdom",globals:true,include:["src/console/reviewer*.test.tsx","src/console/HoldsPreparationOwnership.test.tsx","src/console/HoldsRecovery.test.tsx"],reporters:["verbose"]}});\n'
(o/'vitest.config.mjs').write_text(config)
assert h(base/'reviewer-two/independent-review.md')=='8891b2ecde92cdb7bf9ee152038572c01d996fc93ca89bbcbe1bece4c3d7e7a4'
(o/'source-verification.json').write_text(json.dumps({'artifacts':expected,'manifest':m,'reconstruction':counts,'v2_refusal_unchanged':True},indent=2)+'\n');print(json.dumps(counts))
