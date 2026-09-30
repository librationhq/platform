"""Door 4704: apply ONE named one-hunk sabotage inside the scratch worktree."""
import sys
from pathlib import Path
root, kind = Path(sys.argv[1]), sys.argv[2]
def swap(rel, old, new):
    p = root / rel
    data = p.read_bytes()
    assert data.count(old) == 1, (rel, old, data.count(old))
    p.write_bytes(data.replace(old, new))
    print('sabotaged', rel, repr(old), '->', repr(new))
if kind == 'byte':
    # one byte of the living loop: the element itself, 'h' -> 'H'
    swap('packages/spine/tests/test_living_loop.py', b'"emergency_handoff"', b'"emergency_Handoff"')
elif kind == 'hex':
    swap('tools/stranger_sources.json', b'"2ad86c75ef65', b'"3ad86c75ef65')
elif kind == 'name':
    swap('tools/stranger_sources.json',
         b'    "packages/spine/tests/test_living_loop.py": "2ad86c75ef65a5f532ffae6f2048d94db50995065f0487724a2ab7e0c541c8d6",\n', b'')
elif kind == 'id':
    swap('tools/stranger_sources.json',
         b'    "packages.spine.tests.test_journey_3_recipient_guided.RecipientGuided.test_the_RECIPIENT_is_GUIDED_and_a_STRANGER_VERIFIES_what_REACHED_them",\n', b'')
elif kind == 'olddigest':
    swap('tools/stranger_sources.json', b'2ad86c75ef65a5f532ffae6f2048d94db50995065f0487724a2ab7e0c541c8d6',
         b'04402b919bd61dd5366ad8851dae90f681f1f6e592a8d7820e5176baa0578ecf')
elif kind == 'extraname':
    swap('tools/stranger_sources.json', b'  "files": {\n',
         b'  "files": {\n    "README.md": "0000000000000000000000000000000000000000000000000000000000000000",\n')
else:
    raise SystemExit('unknown sabotage')
