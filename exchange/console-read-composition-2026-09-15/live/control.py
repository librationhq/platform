"""Owned fictional transport controls; no product or browser automation."""
import json,sys
from urllib.request import Request,urlopen
choices = {'state':('GET','/fixture/state'), 'release':('POST','/fixture/release-case')}
choices.update({'case-'+m:('POST','/fixture/arm-case/'+m) for m in ('actual','invalid','outage')})
choices.update({'aux-'+m:('POST','/fixture/aux-mode/'+m) for m in ('actual','malformed','undecodable')})
method,path=choices[sys.argv[1]]
with urlopen(Request('http://127.0.0.1:4181'+path,data=b'' if method=='POST' else None,method=method),timeout=10) as r:
    print(json.dumps({'status':r.status,'body':json.loads(r.read())}))
