"""Door 4704: hash every bound file in a root against a given contract file."""
import hashlib, json, sys
from pathlib import Path
root, contract_path = Path(sys.argv[1]), Path(sys.argv[2])
contract = json.loads(contract_path.read_bytes())
bad = 0
for name, expected in contract['files'].items():
    actual = hashlib.sha256((root / name).read_bytes()).hexdigest()
    ok = actual == expected
    bad += not ok
    print(('MATCH ' if ok else 'DIFFER') + ' ' + actual + ' ' + name + ('' if ok else ' bound=' + expected))
print('files', len(contract['files']), 'differ', bad)
sys.exit(1 if bad else 0)
