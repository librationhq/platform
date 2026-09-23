"""Only the owned fixture controls; never product authentication or actions."""
import json
from pathlib import Path
import sys
import httpx

path = sys.argv[1]
assert path.startswith('/fixture/') and '..' not in path and '?' not in path
method = 'GET' if path == '/fixture/state' else 'POST'
r = httpx.request(method, 'http://127.0.0.1:4181' + path, timeout=20)
r.raise_for_status()
value = {'path': path, 'status': r.status_code, 'body': r.json()}
with (Path(__file__).parent / 'control-observations.jsonl').open('a') as f:
    f.write(json.dumps(value) + '\n')
print(json.dumps(value))
