"""Pinned cure entry; reuse the exact paired instrument without copying it."""
import hashlib
from pathlib import Path
import sys

args = sys.argv[1:]
if (len(args) != 6 or args[0] != '--entry-sha' or args[2] != '--runner-sha'
        or args[4] != '--selection-sha'
        or any(len(s) != 64 or any(c not in '0123456789abcdef' for c in s)
               for s in (args[1], args[3], args[5]))):
    raise SystemExit('Externally supplied entry, shared runner and selection hashes required.')
entry = Path(__file__).resolve()
if hashlib.sha256(entry.read_bytes()).hexdigest() != args[1]:
    raise SystemExit('The cure entry changed.')
core = entry.parent.parent / 'baseline-rehearsal-v2/run.py'
source = core.read_bytes()
if hashlib.sha256(source).hexdigest() != args[3]:
    raise SystemExit('The shared OIDC instrument changed.')
namespace = {'__name__': 'oidc_paired_instrument', '__file__': str(core)}
exec(compile(source, str(core), 'exec'), namespace)
raise SystemExit(namespace['main'](args[2:], variant='candidate01'))
