from pathlib import Path
from datetime import datetime,timezone,timedelta
import json,sys
out=Path(__file__).resolve().parent/'runtime/web/src/console/python-times.json'
rows=[]
for y,m,d in ((99,3,1),(1900,3,1),(1969,12,31),(2000,2,29),(2026,9,14),(9998,12,31)):
 for micros in (1,999,1000,123456,999999):
  original=datetime(y,m,d,12,0,0,micros,tzinfo=timezone.utc)
  for offset in (-735,345,1425):
   a=original.isoformat(timespec='microseconds');b=original.astimezone(timezone(timedelta(minutes=offset))).isoformat(timespec='microseconds')
   changed=(original+timedelta(microseconds=1)).astimezone(timezone(timedelta(minutes=offset))).isoformat(timespec='microseconds')
   rows.append({'a':a,'b':b,'expected':original==datetime.fromisoformat(b)})
   rows.append({'a':a,'b':changed,'expected':original==datetime.fromisoformat(changed)})
out.write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps({'python':sys.version,'pairs':len(rows),'equal':sum(x['expected'] for x in rows),'unequal':sum(not x['expected'] for x in rows)},indent=2))
