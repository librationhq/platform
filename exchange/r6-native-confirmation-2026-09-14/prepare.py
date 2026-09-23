#!/usr/bin/env python3
"""Finite exchange-only overlay. No gate, installation, Git or product writes."""
import argparse
import difflib
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
TARGETS = (
    'web/src/console/ReviewConfirm.tsx',
    'web/src/console/ReviewConfirm.test.tsx',
    'web/src/console/Escalations.tsx',
    'web/src/console/Escalations.test.tsx',
    'web/src/console/console-shell.css',
)
SUPPORT = ('web/src/console/reason.ts', 'web/src/console/lexicon.ts',
           'web/src/console/console-tokens.css')

def digest(data):
    return hashlib.sha256(data).hexdigest()

parser = argparse.ArgumentParser()
parser.add_argument('--mode', choices=('baseline', 'candidate'), default='candidate')
parser.add_argument('--name', required=True)
args = parser.parse_args()
if not args.name.replace('-', '').replace('_', '').isalnum():
    parser.error('name must contain only letters, numbers, hyphens and underscores')
out = HERE / 'overlays' / args.name
out.mkdir(parents=True, exist_ok=False)
manifest = {'mode': args.mode, 'originals': {}, 'candidate': {}, 'support': {}}
patch = []
for target in TARGETS:
    original = REPO / target
    candidate = HERE / 'candidate' / target
    if not candidate.is_file():
        raise SystemExit(f'missing candidate: {target}')
    old = original.read_bytes() if original.is_file() else b''
    new = candidate.read_bytes()
    manifest['originals'][target] = digest(old) if original.is_file() else None
    manifest['candidate'][target] = digest(new)
    overlay_bytes = old if args.mode == 'baseline' and target == 'web/src/console/Escalations.tsx' else new
    destination = out / target
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(overlay_bytes)
    patch.extend(difflib.unified_diff(old.decode().splitlines(True), new.decode().splitlines(True),
                 fromfile='a/' + target if original.is_file() else '/dev/null', tofile='b/' + target))
for target in SUPPORT:
    data = (REPO / target).read_bytes()
    manifest['support'][target] = digest(data)
    (out / target).write_bytes(data)
(out / 'web/node_modules').symlink_to(REPO / 'web/node_modules', target_is_directory=True)
(out / 'web/tsconfig.json').write_text(json.dumps({'compilerOptions': {
    'target': 'ES2022', 'lib': ['ES2022', 'DOM', 'DOM.Iterable'], 'module': 'ESNext',
    'moduleResolution': 'bundler', 'jsx': 'react-jsx', 'strict': True,
    'noUnusedLocals': True, 'noUnusedParameters': True, 'noEmit': True, 'skipLibCheck': True},
    'include': ['src']}, indent=2) + '\n')
(out / 'web/package.json').write_text('{"type":"module","private":true}\n')
(out / 'vitest.config.mjs').write_text(f'''import {{ defineConfig }} from {json.dumps(str(REPO / 'web/node_modules/vitest/dist/config.js'))}
import react from {json.dumps(str(REPO / 'web/node_modules/@vitejs/plugin-react/dist/index.js'))}
export default defineConfig({{
  root: {json.dumps(str(out / 'web'))}, cacheDir: {json.dumps(str(out / '.cache'))}, plugins: [react()],
  test: {{ environment: 'jsdom', globals: true, include: ['src/console/Escalations.test.tsx', 'src/console/ReviewConfirm.test.tsx'], reporters: ['verbose'] }}
}})
''')
(out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
if args.mode == 'candidate':
    (HERE / 'candidate.patch').write_text(''.join(patch))
    (HERE / 'source-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps({'overlay': str(out), 'config': str(out / 'vitest.config.mjs'), 'mode': args.mode}))
