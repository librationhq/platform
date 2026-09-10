"""Isolation pass: dump per-character and per-line verdicts so the two
interpreters' outputs can be diffed. Emits NO source text — only positions,
codepoints and booleans."""
import hashlib, json, pathlib, sys, unicodedata

ROOT = pathlib.Path(sys.argv[1]).resolve()
OUT = pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
TAG = sys.argv[3]
sys.path.insert(0, str(ROOT))
from packages.spine.intake import tripwire, damper          # noqa: E402

SKIP_DIRS = {".git", "node_modules", "dist", "__pycache__", ".pytest_cache",
             ".venv", "sheets"}
SKIP_PREFIX = ("exchange/founder-lane/", "exchange/sealed-lane/",
               "crucible/ANSWERS")
SKIP_NAME_PREFIX = ("DOSSIER", ".env")

def eligible(rel):
    if SKIP_DIRS & set(rel.split("/")):
        return False
    if rel.startswith(SKIP_PREFIX):
        return False
    return not rel.split("/")[-1].startswith(SKIP_NAME_PREFIX)

files, chars = [], set()
for p in sorted(ROOT.rglob("*")):
    if not p.is_file():
        continue
    rel = p.relative_to(ROOT).as_posix()
    if not eligible(rel):
        continue
    try:
        text = p.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        continue
    files.append(rel)
    chars |= set(text)

with (OUT / f"chars-{TAG}.txt").open("w") as fh:
    for c in sorted(chars):
        fh.write("U+%04X\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n" % (
            ord(c), c.isalpha(), c.isdigit(), c.isnumeric(), c.isalnum(),
            c.isprintable(), c.isspace(), unicodedata.category(c),
            unicodedata.combining(c), unicodedata.east_asian_width(c),
            ascii(c.casefold()), ascii(unicodedata.normalize("NFC", c)),
            ascii(unicodedata.normalize("NFKC", c)),
            unicodedata.numeric(c, None)))

def sig(s):
    return "%s\t%s\t%s\t%s" % (
        tripwire.tripwire_hit(s), damper.priority_of(s),
        hashlib.sha1(damper.content_key(s)).hexdigest()[:12],
        hashlib.sha1(tripwire._fold(s).encode("utf-8", "surrogatepass")).hexdigest()[:12])

with (OUT / f"lines-{TAG}.txt").open("w") as fh:
    for rel in files:
        for n, ln in enumerate((ROOT / rel).read_text(encoding="utf-8").splitlines(), 1):
            fh.write("%s:%d\t%s\n" % (rel, n, sig(ln)))
    for cf in sorted((ROOT / "packages/spine/tests/corpus").glob("*.json")):
        seq = []
        def walk(o, path):
            if isinstance(o, str):
                seq.append((path, o))
            elif isinstance(o, list):
                for i, v in enumerate(o):
                    walk(v, "%s[%d]" % (path, i))
            elif isinstance(o, dict):
                for k, v in o.items():
                    seq.append(("%s.<key>" % path, k)); walk(v, "%s.%s" % (path, k))
        walk(json.loads(cf.read_text(encoding="utf-8")), cf.name)
        for path, s in seq:
            fh.write("corpus:%s\t%s\n" % (path, sig(s)))
print("wrote", TAG, len(files), "files", len(chars), "chars")
