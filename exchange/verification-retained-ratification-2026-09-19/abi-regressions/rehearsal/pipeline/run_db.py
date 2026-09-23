"""Pinned ABI pipeline entrypoint; disabled until separately reviewed."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
SUITE = 'pipeline'
OUTPUT = HERE / 'run01'
SELECTION = HERE / 'SELECTION.json'
SELECTION_SHA = '41527422fae6620ec9223c5f35581b6fd98dc36675f6a3002a3ce94470f094fd'
COMMON = HERE.parent / 'common.py'
COMMON_SHA = 'a25d4c54e421db1f803d654b815c577dcc737b9528cad28f68dfea7c1b069aa5'
_source = COMMON.read_bytes()
if hashlib.sha256(_source).hexdigest() != COMMON_SHA:
    raise RuntimeError('The shared reviewed instrument changed.')
exec(compile(_source, str(COMMON), 'exec'), globals())
