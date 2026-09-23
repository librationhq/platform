"""Pinned ABI pipeline entrypoint; enabled after independent source and instrument review."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
SUITE = 'pipeline'
OUTPUT = HERE / 'run01'
SELECTION = HERE / 'SELECTION-v2.json'
SELECTION_SHA = '8602f632564a42b9efbc5c7d504ecef7dace318c508d897386c77ca6f14c2d42'
COMMON = HERE.parent / 'common.py'
COMMON_SHA = 'a25d4c54e421db1f803d654b815c577dcc737b9528cad28f68dfea7c1b069aa5'
_source = COMMON.read_bytes()
if hashlib.sha256(_source).hexdigest() != COMMON_SHA:
    raise RuntimeError('The shared reviewed instrument changed.')
exec(compile(_source, str(COMMON), 'exec'), globals())
