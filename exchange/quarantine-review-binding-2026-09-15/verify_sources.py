"""Read only the finite sources named by this investigation's manifest."""
from pathlib import Path
import hashlib
import json

packet = Path(__file__).resolve().parent
root = packet.parent.parent
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
record = json.loads((packet / 'source-verification.json').read_text())
counts = {}
for name, composition in record['compositions'].items():
    assert sha(root / composition['manifest']) == composition['manifest_sha256']
    for target, item in composition['files'].items():
        assert sha(root / item['path']) == item['sha256'], (name, target)
    counts[name] = len(composition['files'])
for path, item in record['named_inputs'].items():
    assert sha(root / path) == item['sha256'], path
print(json.dumps({'matched_composition_files': counts,
                  'matched_named_inputs': len(record['named_inputs']),
                  'runtime_tests_run': 0}, sort_keys=True))
