from pathlib import Path
import hashlib,json,subprocess
r=Path.cwd();p=r/'exchange/r6-session-recovery-focus-2026-09-15';o=p/'reviewer-one';base=r/'exchange/r6-holds-client-2026-09-14/v3'
h=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
assert h(p/'source-manifest.json')=='81d7c107a105f198b10e215a21bf38542770ad1a6de5d74e3da940e3d8225c12'
m=json.loads((p/'source-manifest.json').read_text())
for n,v in m['patches'].items(): assert h(p/n)==v['sha256'],n
for n,v in m['submitted_files'].items():
 assert h(p/'candidate'/n)==v['candidate_sha256'],n
 assert (h(base/'candidate'/n) if (base/'candidate'/n).exists() else None)==v['predecessor_sha256'],n
 assert (h(r/n) if (r/n).exists() else None)==v['actual_original_sha256'],n
 to=o/'candidate'/n;to.parent.mkdir(parents=True,exist_ok=True);to.write_bytes((p/'candidate'/n).read_bytes())
counts={}
for label,patch,names,key,src in [('focus','focus-only.patch',m['own_targets'],'predecessor_sha256',base/'candidate'),('cumulative','candidate.patch',list(m['submitted_files']),'actual_original_sha256',r)]:
 d=o/('reconstruct-'+label);d.mkdir()
 for n in names:
  if m['submitted_files'][n][key] is not None:to=d/n;to.parent.mkdir(parents=True,exist_ok=True);to.write_bytes((src/n).read_bytes())
 cp=subprocess.run(['/usr/bin/patch','--batch','--fuzz=0','-p1'],cwd=d,input=(p/patch).read_bytes(),capture_output=True);(o/(label+'-reconstruction.txt')).write_bytes(cp.stdout+cp.stderr);assert cp.returncode==0
 for n in names:assert h(d/n)==m['submitted_files'][n]['candidate_sha256'],n
 counts[label]={'verified_result_files':len(names),'changed_targets':m['patches'][patch]['changed_targets']}
web=o/'candidate/web';(web/'node_modules').symlink_to(r/'web/node_modules',target_is_directory=True)
(web/'tsconfig.json').write_bytes((p/'candidate/web/tsconfig.json').read_bytes())
config='import {defineConfig} from '+json.dumps(str(r/'web/node_modules/vitest/dist/config.js'))+';\nimport react from '+json.dumps(str(r/'web/node_modules/@vitejs/plugin-react/dist/index.js'))+';\nexport default defineConfig({root:'+json.dumps(str(web))+',cacheDir:'+json.dumps(str(o/'cache'))+',plugins:[react()],test:{css:true,environment:"jsdom",globals:true,include:["src/console/reviewer*.test.tsx","src/console/SessionRecoveryFocus.test.tsx","src/console/ConsoleShell.test.tsx","src/console/SessionPropagation.test.tsx"],reporters:["verbose"]}});\n'
(o/'vitest.config.mjs').write_text(config)
(o/'source-verification.json').write_text(json.dumps({'manifest_sha256':h(p/'source-manifest.json'),'readme_sha256':h(p/'README.md'),'design_review_sha256':h(p/'design-review/independent-design-review.md'),'manifest':m,'reconstruction':counts},indent=2)+'\n');print(json.dumps(counts))
