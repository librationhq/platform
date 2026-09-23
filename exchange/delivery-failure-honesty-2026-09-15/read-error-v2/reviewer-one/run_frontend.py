"""Original reviewer probes byte-for-byte, three new controls, strict typing; no PG."""
import json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
WEB=HERE/'runtime/web'
NODE='/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node'
results={'node':subprocess.check_output([NODE,'--version'],text=True).strip(),'commands':[]}
for name,command in [('client-probes',[NODE,'node_modules/vitest/vitest.mjs','run','--config','vitest.reviewer.config.mjs']),('strict-types',[NODE,'node_modules/typescript/bin/tsc','--project','tsconfig.json'])]:
 out=HERE/(name+'.txt')
 assert not out.exists()
 run=subprocess.run(command,cwd=WEB,text=True,capture_output=True,timeout=60)
 out.write_text(run.stdout+run.stderr)
 results['commands'].append({'name':name,'argv':command,'cwd':str(WEB),'returncode':run.returncode,'capture':str(out)})
 print(name,'exit',run.returncode,flush=True)
 print((run.stdout+run.stderr)[-5000:],flush=True)
(HERE/'frontend-results.json').write_text(json.dumps(results,indent=2)+'\n')
