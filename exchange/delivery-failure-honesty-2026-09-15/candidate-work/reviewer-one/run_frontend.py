"""Run only independently authored probes plus strict typing in the finite copied client."""
import json
import subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
WEB=HERE/'runtime/web'
NODE='/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node'
results={'node':subprocess.check_output([NODE,'--version'],text=True).strip(),'commands':[]}
for name, command in [('client-probes',[NODE,'node_modules/vitest/vitest.mjs','run','--config','vitest.reviewer.config.mjs']),('strict-types',[NODE,'node_modules/typescript/bin/tsc','--project','tsconfig.json'])]:
    output=HERE/(name+'.txt')
    assert not output.exists()
    result=subprocess.run(command,cwd=WEB,capture_output=True,text=True,timeout=60)
    output.write_text(result.stdout+result.stderr)
    results['commands'].append({'name':name,'argv':command,'cwd':str(WEB),'returncode':result.returncode,'capture':str(output)})
    print(name, 'exit',result.returncode, flush=True)
    print((result.stdout+result.stderr)[-5000:], flush=True)
(HERE/'frontend-results.json').write_text(json.dumps(results,indent=2)+'\n')
