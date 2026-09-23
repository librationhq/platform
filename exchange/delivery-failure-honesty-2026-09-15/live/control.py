"""Explicit test-instrument controls; never a browser or product interaction."""
import json
import sys
from urllib.request import Request, urlopen

path = {
    'complaint': '/fixture/complaint',
    **{mode: '/fixture/read-mode/'+mode for mode in ('actual','legacy','invalid','outage')},
}[sys.argv[1]]
with urlopen(Request('http://127.0.0.1:4181'+path, data=b'', method='POST'), timeout=10) as response:
    print(json.dumps({'status':response.status,'body':json.loads(response.read())}))
