from pathlib import Path
import hashlib,json,subprocess,time
out=Path(__file__).resolve().parent;node=Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
paths=[]
for variant in ['candidate','parent']:
 paths.extend(variant+'/'+p for p in ['src/ReportPage.tsx','src/reportSubmission.ts','src/ReportPage.test.tsx','src/Whitespace.independent-v2.test.tsx','vitest.independent-v2.config.mts','tsconfig.independent-v2.json'])
before={p:sha(out/p) for p in paths};(out/'probe-v2-freeze.json').write_text(json.dumps(before,indent=2)+'\n')
runs=[('independent-v2-types','candidate',['node_modules/typescript/bin/tsc','--noEmit','-p','tsconfig.independent-v2.json']),('independent-v2-candidate','candidate',['node_modules/vitest/vitest.mjs','run','--config','vitest.independent-v2.config.mts','--configLoader','runner','--reporter','verbose']),('independent-v2-parent','parent',['node_modules/vitest/vitest.mjs','run','--config','vitest.independent-v2.config.mts','--configLoader','runner','--reporter','verbose'])]
results=[]
for name,variant,args in runs:
 start=time.monotonic();r=subprocess.run([str(node),*args],cwd=out/variant,text=True,capture_output=True,timeout=90);p=out/(name+'.txt');p.write_text(r.stdout+r.stderr)
 row={'name':name,'argv':[str(node),*args],'exit_code':r.returncode,'seconds':round(time.monotonic()-start,3),'capture_sha256':sha(p)};results.append(row);print(json.dumps(row),flush=True)
result={'runs':results,'changed_inputs':[p for p in before if before[p]!=sha(out/p)]};(out/'probe-v2-results.json').write_text(json.dumps(result,indent=2)+'\n');print('CHANGED_INPUTS',result['changed_inputs'])
