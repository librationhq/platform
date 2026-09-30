"""Door 4704: call the tree's own tools.stranger.check_source() and print its verdict."""
import sys
from pathlib import Path
root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root))
sys.dont_write_bytecode = True
from tools import stranger
assert Path(stranger.__file__).resolve().parents[1] == root, stranger.__file__
try:
    contract = stranger.check_source()
except stranger.capture.Refused as exc:
    print('REFUSED:', type(exc).__name__ + ':', exc)
    sys.exit(3)
print('PASSED: check_source returned the contract; files bound =', len(contract['files']))
