"""Freeze six explicit public frontend inputs for independent browser checks."""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MAKER = ROOT / 'exchange/r6-native-confirmation-2026-09-14'
parser = argparse.ArgumentParser()
parser.add_argument('--name', required=True)
args = parser.parse_args()
if not args.name.replace('-', '').isalnum():
    parser.error('name must contain only letters, numbers and hyphens')
record = json.loads((MAKER / 'source-manifest.json').read_text())
candidate = ('web/src/console/Escalations.tsx',
             'web/src/console/ReviewConfirm.tsx',
             'web/src/console/console-shell.css')
support = ('web/src/console/console-tokens.css',
           'web/src/console/lexicon.ts', 'web/src/console/reason.ts')
inputs = {}
for name in candidate + support:
    source = MAKER / 'candidate' / name if name in candidate else ROOT / name
    data = source.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    assert digest == record['candidate' if name in candidate else 'support'][name], name
    inputs[name] = data
out = HERE / args.name
out.mkdir(exist_ok=False)
for name, data in inputs.items():
    target = out / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
manifest = {'kind': 'fictional browser fixture, no backend qualification',
            'maker_patch_sha256': hashlib.sha256((MAKER / 'candidate.patch').read_bytes()).hexdigest(),
            'inputs': {name: hashlib.sha256(data).hexdigest() for name, data in inputs.items()}}
(HERE / f'{args.name}-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps(manifest, indent=2))
