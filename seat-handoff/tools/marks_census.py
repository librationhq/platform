"""marks_census.py <tree> <file with changed paths>: marks (main's own reader) whose paths include a changed path."""
import pathlib, sys
tree = pathlib.Path(sys.argv[1]); changed = set(pathlib.Path(sys.argv[2]).read_text().split())
sys.path.insert(0, str(tree))
from road.expected_failures import read_marks, is_test_source
n = touched = 0
for p in sorted((tree / "packages/spine/tests").glob("test*.py")):
    rel = p.relative_to(tree).as_posix()
    if not is_test_source(rel): continue
    try: marks = read_marks(p.read_text(encoding="utf-8"), rel)
    except Exception as e: print("unreadable:", rel, type(e).__name__); continue
    for test, mark in marks.items():
        n += 1
        hit = sorted(set(mark.paths) & changed)
        if hit:
            touched += 1
            print(f"  {test.split('packages.spine.tests.')[-1][:100]} | {mark.condition[:42]} | {', '.join(h.split('/')[-1] for h in hit)}")
print(f"{n} Python marks read; {touched} name a changed path")
