"""Pinned ABI tail entrypoint; enabled after independent source and instrument review."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
SUITE = 'tail'
OUTPUT = HERE / 'run01'
SELECTION = HERE / 'SELECTION-v2.json'
SELECTION_SHA = '8109f5ef5b5a705d4ecc89c7f36f2705080db75e6003508923d44115a4637675'
COMMON = HERE.parent / 'common.py'
COMMON_SHA = 'a25d4c54e421db1f803d654b815c577dcc737b9528cad28f68dfea7c1b069aa5'
_source = COMMON.read_bytes()
if hashlib.sha256(_source).hexdigest() != COMMON_SHA:
    raise RuntimeError('The shared reviewed instrument changed.')
exec(compile(_source, str(COMMON), 'exec'), globals())
