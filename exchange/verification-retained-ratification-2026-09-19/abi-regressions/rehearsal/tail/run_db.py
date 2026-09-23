"""Pinned ABI tail entrypoint; disabled until separately reviewed."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
SUITE = 'tail'
OUTPUT = HERE / 'run01'
SELECTION = HERE / 'SELECTION.json'
SELECTION_SHA = '3806ce956a2b08a7b0a67bd6ff6e29d4adcd91176d5680f6954dbc383e15dad6'
COMMON = HERE.parent / 'common.py'
COMMON_SHA = 'a25d4c54e421db1f803d654b815c577dcc737b9528cad28f68dfea7c1b069aa5'
_source = COMMON.read_bytes()
if hashlib.sha256(_source).hexdigest() != COMMON_SHA:
    raise RuntimeError('The shared reviewed instrument changed.')
exec(compile(_source, str(COMMON), 'exec'), globals())
