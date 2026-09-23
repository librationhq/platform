"""Run the unchanged finite candidate suites with owned worker and Python 3.12."""
import hashlib
from pathlib import Path
import sys
source = Path(__file__).resolve().parents[1] / "r6-notice-review-binding-2026-09-14/run.py"
raw = source.read_bytes()
assert hashlib.sha256(raw).hexdigest() == 'b43980293c3d70a459243e99cac9d220d6948971ccae6854893279bf1b284ab0'
code = raw.decode()
for old, new in (("choices=(4278,)", "choices=(4280,)"),
                 ("label = 'r6-notice-review'", "label = 'r6-notice-python312-root'")):
    assert code.count(old) == 1
    code = code.replace(old, new)
sys.argv = [str(source), '--integration', '--broader', '--worker', '4280']
exec(compile(code, str(source), 'exec'), {'__name__': '__main__', '__file__': str(source)})
