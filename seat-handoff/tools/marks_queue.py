"""marks_queue.py <tree of main> <pr> ...  -- for each open pull request: the Python and web expected-failure marks
in <tree> whose path lines name a file it changes. Python marks are read with main's own reader; web marks by their
EXPECTED_FAILURE_PATH comment lines. Reads file lists through `gh api` (run under as-app); writes nothing."""
import json, pathlib, re, subprocess, sys

REPO = "repos/librationhq/platform"
tree = pathlib.Path(sys.argv[1])
sys.path.insert(0, str(tree))
from road.expected_failures import is_test_source, read_marks

py, web = [], []
for p in sorted((tree / "packages/spine/tests").glob("test*.py")):
    rel = p.relative_to(tree).as_posix()
    if is_test_source(rel):
        for test, mark in read_marks(p.read_text(encoding="utf-8"), rel).items():
            py.append((test.rsplit(".", 1)[-1], mark.condition, set(mark.paths)))
for p in sorted((tree / "web/src").rglob("*.test.ts*")):
    lines = p.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        if re.search(r"EXPECTED_FAILURE:", lines[i]):
            cond, paths, j = lines[i].split("EXPECTED_FAILURE:", 1)[1].strip(), set(), i + 1
            while j < len(lines) and lines[j].lstrip().startswith("//"):
                if "EXPECTED_FAILURE_PATH:" in lines[j]:
                    paths.add(lines[j].split("EXPECTED_FAILURE_PATH:", 1)[1].strip())
                j += 1
            if paths:
                web.append((f"{p.name}:{i + 1}", cond, paths))
            i = j
        else:
            i += 1
print(f"marks in the tree: {len(py)} Python, {len(web)} web")
for n in sys.argv[2:]:
    info = json.loads(subprocess.run(["gh", "api", f"{REPO}/pulls/{n}"], capture_output=True, text=True).stdout or "{}")
    if info.get("state") != "open":
        print(f"#{n}: {info.get('state', 'unreadable')}, skipped"); continue
    files, page = set(), 1
    while True:
        chunk = json.loads(subprocess.run(["gh", "api", f"{REPO}/pulls/{n}/files?per_page=100&page={page}"],
                                          capture_output=True, text=True).stdout or "[]")
        files |= {f["filename"] for f in chunk} | {f["previous_filename"] for f in chunk if f.get("previous_filename")}
        if len(chunk) < 100:
            break
        page += 1
    hp = [(t, c, sorted(p & files)) for t, c, p in py if p & files]
    hw = [(t, c, sorted(p & files)) for t, c, p in web if p & files]
    issues = sorted({m for _, c, _ in hp + hw for m in re.findall(r"(?:#|issue )(\d{3,4})", c[:60])}, key=int)
    print(f"#{n} {info['head']['sha'][:8]}: {len(hp)} Python, {len(hw)} web mark(s) touched"
          + (f"; issues named first: {', '.join('#' + x for x in issues)}; files: "
             + ", ".join(sorted({x.split('/')[-1] for _, _, ps in hp + hw for x in ps})) if hp or hw else ""))
