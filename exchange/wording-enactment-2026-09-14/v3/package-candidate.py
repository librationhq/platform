"""Package only the two mechanism cures; preserve every other frozen v2 hunk."""
import difflib
import hashlib
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
V2 = HERE.parent/'v2'
REPO = HERE.parents[2]
original = (V2/'candidate.patch').read_bytes()
assert hashlib.sha256(original).hexdigest() == '8f3a3a1b22ef6a47945914a71d35bd5b7221aa80336b35c844a1e034efa56082'
assert (HERE/'COPY_CATALOG.json').read_bytes() == (V2/'COPY_CATALOG.json').read_bytes()
targets = {'packages/spine/tests/test_console_panel_sentences.py':'test_console_panel_sentences.py',
           'tools/console_strings.cjs':'console_strings.cjs'}
def difference(path, before, after):
    return ''.join(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
        fromfile='a/'+path if before else '/dev/null', tofile='b/'+path))

blocks = re.split(r'(?=^--- )', original.decode(), flags=re.M)
changed = set()
for i, block in enumerate(blocks):
    target = re.search(r'^\+\+\+ b/(.+)$', block, re.M)
    if target and target[1] in targets:
        path = target[1]; changed.add(path)
        before = (REPO/path).read_text() if (REPO/path).exists() else ''
        blocks[i] = difference(path, before, (HERE/targets[path]).read_text())
assert changed == set(targets)
(HERE/'candidate.patch').write_text(''.join(blocks))
(HERE/'cure.patch').write_text(''.join(difference(path, (V2/name).read_text(),
    (HERE/name).read_text()) for path, name in targets.items()))
