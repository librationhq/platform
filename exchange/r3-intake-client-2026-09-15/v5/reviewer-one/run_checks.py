from pathlib import Path
import subprocess, json
root=Path(__file__).resolve().parents[4]
out=Path(__file__).resolve().parent
node='/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node'
commands=[('ordinary01',[node,str(root/'web/node_modules/vitest/vitest.mjs'),'run','../files/web/src/ReportPage.test.tsx','--config',str(out/'vitest.config.mts'),'--configLoader','runner','--reporter','verbose']),('types01',[node,str(root/'web/node_modules/typescript/bin/tsc'),'-p',str(out.parent/'files/web/tsconfig.json'),'--noEmit'])]
results=[]
for name,cmd in commands:
    with (out/(name+'.txt')).open('w') as f:
        f.write('COMMAND '+json.dumps(cmd)+'\n'); f.flush()
        r=subprocess.run(cmd,cwd=root,stdout=f,stderr=subprocess.STDOUT,timeout=60)
        f.write('\nEXIT '+str(r.returncode)+'\n')
    results.append({'name':name,'exit':r.returncode})
print(json.dumps(results))
