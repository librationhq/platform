"""Release an instrumented response without moving the browser's focus."""
import json
from pathlib import Path
import sys
from urllib.request import Request, urlopen

kind = sys.argv[1]
assert kind in ('identity', 'login')
with urlopen('http://127.0.0.1:4181/fixture/status', timeout=10) as response:
    before = json.load(response)
assert kind in before['pending'], before
request = Request('http://127.0.0.1:4181/fixture/release/' + kind, method='POST')
with urlopen(request, timeout=10) as response:
    released = json.load(response)
record = {'before': before, 'release': released}
with (Path(__file__).parent / 'instrument-controls.jsonl').open('a') as capture:
    capture.write(json.dumps(record) + '\n')
print(json.dumps(record))
