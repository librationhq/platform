from pathlib import Path
import hashlib,json,subprocess
r=Path.cwd();p=r/'exchange/r6-holds-client-2026-09-14';o=p/'reviewer-two';h=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
e={'README.md':'aeb06738fca59ace9ee26e417f510cbcf39b9a5532d92ba8a786c3251b91447f','COPY.md':'b19043836aee621093abb2dd5013c7b4c366caa99a3859c1c47529914ac1fb5d','source-manifest.json':'920179e9ac3b3e06a45e015c14c39957cb483668ee90514e689663eb2a6d707c','own-delta.patch':'f2d88e169cfafe6ecacbd2e871b32c1181c8ea4ad5bc1aa11f04730c588d5476','candidate.patch':'6d01d0cd8d2bba3063bec480e127427d43cd60e332faa98550123eee41e28d47'}
for n,s in e.items():assert h(p/n)==s,n
m=json.loads((p/'source-manifest.json').read_text());base=(r/m['base_manifest']).parent;assert h(r/m['base_manifest'])==m['base_manifest_sha256']
for n,s in m['source_basis'].items():assert h(r/n)==s,n
for n,row in m['submitted_files'].items():
 assert h(p/'candidate'/n)==row['candidate_sha256'],n
 assert (h(r/n) if (r/n).exists() else None)==row['actual_original_sha256'],n
 old=base/'candidate'/n;assert (h(old) if old.exists() else None)==row['predecessor_sha256'],n
 to=o/'runtime'/n;to.parent.mkdir(parents=True,exist_ok=True);to.write_bytes((p/'candidate'/n).read_bytes())
counts={}
for label,name,names in [('own','own-delta.patch',m['own_targets']),('cumulative','candidate.patch',list(m['submitted_files']))]:
 d=o/label;d.mkdir(exist_ok=True)
 for n in names:
  row=m['submitted_files'][n];old=base/'candidate'/n if label=='own' else r/n
  sha=row['predecessor_sha256'] if label=='own' else row['actual_original_sha256']
  if sha is not None:to=d/n;to.parent.mkdir(parents=True,exist_ok=True);to.write_bytes(old.read_bytes())
 result=subprocess.run(['/usr/bin/patch','--batch','--fuzz=0','-p1'],cwd=d,input=(p/name).read_bytes(),capture_output=True)
 (o/(label+'-reconstruct.txt')).write_bytes(result.stdout+result.stderr);assert result.returncode==0
 for n in names:assert h(d/n)==m['submitted_files'][n]['candidate_sha256'],n
 counts[label]=len(names)
web=o/'runtime/web';(web/'node_modules').symlink_to(r/'web/node_modules',target_is_directory=True)
(web/'tsconfig.json').write_bytes((p/'candidate/web/tsconfig.json').read_bytes())
config='import {defineConfig} from '+json.dumps(str(r/'web/node_modules/vitest/dist/config.js'))+';\nimport react from '+json.dumps(str(r/'web/node_modules/@vitejs/plugin-react/dist/index.js'))+';\nexport default defineConfig({root:'+json.dumps(str(web))+',cacheDir:'+json.dumps(str(o/'cache'))+',plugins:[react()],test:{css:true,environment:"jsdom",globals:true,include:["src/console/reviewer-two.test.tsx","src/console/holdsReview.test.ts","src/console/HoldsReview.test.tsx"],reporters:["verbose"]}});\n'
(o/'vitest.config.mjs').write_text(config)
(o/'source-verification.json').write_text(json.dumps({'artifacts':e,'submitted':m['submitted_files'],'source_basis':m['source_basis'],'base_manifest_sha256':m['base_manifest_sha256'],'reconstruction':counts},indent=2)+'\n')
print(json.dumps(counts))
