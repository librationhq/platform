from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,time
s=Path(__file__).parent
proof=json.loads((s/'integration-r16-independent-reviews-read.json').read_text())
head=(s/'local-integration-r16-head.txt').read_text().strip()
assert proof['source']==head and proof['all_leases_released'] and proof['composition_bounded_safe']
record=s/'reviewed-local-integration-r16-invocation.json'
log=s/'reviewed-local-integration-r16-oracle.log'
assert not record.exists() and not log.exists()
argv=['python3',str(s/'run-reviewed-integration-r16.py')]
started=datetime.now(timezone.utc).isoformat();tick=time.monotonic()
record.write_text(json.dumps({'started':started,'source':head,'argv':argv,'log':str(log)},indent=2)+'\n')
print(json.dumps({'started':started,'source':head,'log':str(log)}),flush=True)
with log.open('w') as f:
    result=subprocess.run(argv,stdout=f,stderr=subprocess.STDOUT)
finished=datetime.now(timezone.utc).isoformat()
receipt={'source':head,'started':started,'finished':finished,'exit':result.returncode,'wall_seconds':time.monotonic()-tick,'scope':'Direct oracle-wrapper subprocess returned. Resource and source closure separately recorded by wrapper and require audit.'}
(s/'reviewed-local-integration-r16-invocation-result.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt),flush=True)
raise SystemExit(result.returncode)
