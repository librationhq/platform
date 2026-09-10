"""Differential probe: does the tree at 2961a1f read differently on Unicode
15.0.0 (py3.12) vs 16.0.0 (py3.14)?  Prints digests only, never content."""
import hashlib, json, os, pathlib, sys, unicodedata

ROOT = pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT))
from packages.spine.intake import tripwire, damper          # noqa: E402
from packages.spine import reasons                          # noqa: E402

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
    base = rel.split("/")[-1]
    return not base.startswith(SKIP_NAME_PREFIX)

files, skipped, undecodable = [], 0, 0
chars = set()
line_h = hashlib.sha256()
for p in sorted(ROOT.rglob("*")):
    if not p.is_file():
        continue
    rel = p.relative_to(ROOT).as_posix()
    if not eligible(rel):
        skipped += 1
        continue
    try:
        text = p.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        undecodable += 1
        continue
    files.append(rel)
    chars |= set(text)

# ---- A. character-level: every distinct char in the tree, every property the
#         guards read.
props = []
for c in sorted(chars):
    props.append((ord(c), c.isalpha(), c.isdigit(), c.isnumeric(), c.isalnum(),
                  c.isprintable(), c.isspace(), unicodedata.category(c),
                  unicodedata.combining(c), unicodedata.east_asian_width(c),
                  c.casefold(), c.lower(), c.upper(),
                  unicodedata.normalize("NFC", c), unicodedata.normalize("NFD", c),
                  unicodedata.normalize("NFKC", c), unicodedata.normalize("NFKD", c),
                  unicodedata.numeric(c, None)))
char_digest = hashlib.sha256(
    json.dumps(props, ensure_ascii=True, sort_keys=True).encode()).hexdigest()

# ---- B. function-level: the live guards over every line the tree holds, plus
#         every string value in the 13 corpus files.
def h(obj):
    return hashlib.sha256(repr(obj).encode("utf-8", "surrogatepass")).digest()

trip_h = hashlib.sha256(); fold_h = hashlib.sha256()
prio_h = hashlib.sha256(); key_h = hashlib.sha256()
scr_h = hashlib.sha256(); lep_h = hashlib.sha256(); vis_h = hashlib.sha256()
n_lines = 0
def feed(s):
    global n_lines
    n_lines += 1
    trip_h.update(h(tripwire.tripwire_hit(s)))
    fold_h.update(h(tripwire._fold(s)))
    prio_h.update(h(damper.priority_of(s)))
    key_h.update(damper.content_key(s))
    scr_h.update(h(damper._script_evidence(s)))
    lep_h.update(h(damper._looks_lep_or_low_confidence(s)))
    vis_h.update(h(reasons.has_visible_character(s)))

for rel in files:
    for ln in (ROOT / rel).read_text(encoding="utf-8").splitlines():
        feed(ln)

corpus_strings = 0
for cf in sorted((ROOT / "packages/spine/tests/corpus").glob("*.json")):
    def walk(o):
        global corpus_strings
        if isinstance(o, str):
            corpus_strings += 1
            feed(o)
        elif isinstance(o, list):
            for i in o:
                walk(i)
        elif isinstance(o, dict):
            for k, v in o.items():
                walk(k); walk(v)
    walk(json.loads((cf).read_text(encoding="utf-8")))

print(json.dumps({
    "python": sys.version.split()[0],
    "unidata": unicodedata.unidata_version,
    "files_read": len(files), "files_skipped_by_rule": skipped,
    "files_undecodable": undecodable,
    "distinct_chars": len(chars), "lines_fed": n_lines,
    "corpus_strings": corpus_strings,
    "A_char_property_digest": char_digest,
    "B_tripwire_hit": trip_h.hexdigest(),
    "B_tripwire_fold": fold_h.hexdigest(),
    "B_damper_priority_of": prio_h.hexdigest(),
    "B_damper_content_key": key_h.hexdigest(),
    "B_damper_script_evidence": scr_h.hexdigest(),
    "B_damper_looks_lep": lep_h.hexdigest(),
    "B_reasons_has_visible_character": vis_h.hexdigest(),
}, indent=2))
