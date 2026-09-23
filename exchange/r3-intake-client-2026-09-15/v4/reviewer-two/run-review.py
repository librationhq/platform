from pathlib import Path
import hashlib,json,subprocess,time
out=Path(__file__).resolve().parent
repo=out.parents[3]
node=Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
relative=[]
for variant in ['candidate','parent']:
 relative.extend([variant+'/'+p for p in ['src/ReportPage.tsx','src/reportSubmission.ts','src/ReportPage.test.tsx','src/Whitespace.independent.test.tsx','tsconfig.json','tsconfig.independent.json','vitest.config.mts','vitest.independent.config.mts']])
before={rel:sha(out/rel) for rel in relative}
meta={'inputs':before,'node':str(node),'node_sha256':sha(node),'node_versions':json.loads(subprocess.check_output([str(node),'-p','JSON.stringify(process.versions)'],text=True))}
(out/'execution-freeze.json').write_text(json.dumps(meta,indent=2)+'\n')
runs=[
 ('candidate-types','candidate',['node_modules/typescript/bin/tsc','--noEmit','-p','tsconfig.json']),
 ('independent-types','candidate',['node_modules/typescript/bin/tsc','--noEmit','-p','tsconfig.independent.json']),
 ('ordinary18','candidate',['node_modules/vitest/vitest.mjs','run','--config','vitest.config.mts','--configLoader','runner','--reporter','verbose']),
 ('independent6','candidate',['node_modules/vitest/vitest.mjs','run','--config','vitest.independent.config.mts','--configLoader','runner','--reporter','verbose']),
 ('parent-negative6','parent',['node_modules/vitest/vitest.mjs','run','--config','vitest.independent.config.mts','--configLoader','runner','--reporter','verbose']),
]
results=[]
for name,variant,args in runs:
 start=time.monotonic();result=subprocess.run([str(node),*args],cwd=out/variant,text=True,capture_output=True,timeout=90)
 (out/(name+'.txt')).write_text(result.stdout+result.stderr)
 row={'name':name,'cwd':str(out/variant),'argv':[str(node),*args],'exit_code':result.returncode,'seconds':round(time.monotonic()-start,3),'capture_sha256':sha(out/(name+'.txt'))}
 results.append(row);print(json.dumps(row),flush=True)
after={rel:sha(out/rel) for rel in relative}
changed=[rel for rel in before if before[rel]!=after[rel]]
result={'runs':results,'changed_inputs':changed,'after':after}
(out/'execution-results.json').write_text(json.dumps(result,indent=2)+'\n')
print('CHANGED_INPUTS',changed)
