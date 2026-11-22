#!/usr/bin/env python3
"""road/tier.py: what a change needs to merge, computed from the paths it touches and road/path_map.toml.

    tier.py --base <commit> --head <commit> [--trust-at <commit>] [--tree <dir>]     in a checkout
    tier.py --changes <file> [--tree <dir>]      lines `status<TAB>path` (optionally `<TAB>added<TAB>removed`, not used)

Prints one JSON object: `classes` (class -> number of paths), `needs` (suite, attack, founder, attack_after_merge),
`reasons` (for each true flag the first three causes), `unknown_paths`, `trust_at`, and `line`.
Exit code 0 unless it could not compute (2): it reports, the workflow decides.

`attack`: a reviewer's attack is required before the merge. `attack_after_merge`: every path that needs attack is
in a class road/trust.py has widened, so the change may merge without the reviewer and the attack is owed after.
While the map's `[trust] widening` is off (as the road lands) no class is widened and this flag is never true.
`--trust-at`: the revision at which trust is read (the workflow names main's tip). Without it trust is read at
`--base`, and the output says so: a change cut from an old commit would otherwise carry that old commit's trust.

It decides from statuses and path NAMES alone (`git diff --name-status --no-renames -z`: two trees). It never
opens, stats or follows a changed path. A rename is a delete and an add. A path no rule names is UNKNOWN and
carries the full weight. A path under the founder's wall is named in `reasons` by its rule, never by its name.
`--changes`: a line that cannot be read makes the program exit 2; a name with a tab or a newline has no such form.

The ONE place it reads file contents is `--tree <dir>`, and there only the test files of that checkout (the
base's: `packages/*/tests/**/*.py`, `web/src/**/*.test.*`; never one whose own name is under the founder's wall):
a changed path of class PROSE or TOOL whose path or base name one of them names needs the suite ("named by
<test file>"). Their words are collected once per run. If the scan cannot run, the suite is needed.
Standard library only; runs on Python 3.12."""
import argparse, json, os, re, subprocess, sys, tomllib
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
FLAGS = ("suite", "attack", "founder", "attack_after_merge")
NEEDS = {  # what ANY change of a path of the class needs, beyond the fast checks: added, modified, deleted, renamed
    "WALL-FOUNDER": ("founder",),
    "WALL-CHECKS": ("suite", "attack", "founder"),  # a change to the checks is attacked, whatever trust says
    "WALL-LAW": ("founder",),
    "WALL-WORDS": ("suite", "founder"),
    "FLOOR-TEST": ("suite", "attack", "founder"),  # the floors' own probes
    "FLOOR": ("suite", "attack"),  # the tests that keep a product promise: never on the ladder
    "PRODUCT": ("suite", "attack"),
    "TEST": ("suite", "attack"),  # a new test file too: nothing but trust lightens a test
    "INSTRUMENT": ("suite", "attack"),  # operating instruments and retired names, always reviewed before merge
    "PROSE": (),
    "TOOL": (),
    "UNKNOWN": ("suite", "attack"),
}
LADDER_CLASSES = ("PRODUCT", "TEST")  # the only classes road/trust.py may move to attack after the merge
FREE_CLASSES = ("PROSE", "TOOL")  # need nothing, unless a test of the base names the path (--tree)
UNREADABLE = object()  # --tree was given and its tests could not be scanned
APPLY_PROBE_NAME = re.compile(r"apply_probe_[a-z0-9][a-z0-9_]*\.py")


def _any_case(klass):
    """Rules of these classes match in any letter case: a twin of such a path is read as that path."""
    return "founder" in NEEDS[klass] or klass == "FLOOR"


def _glob_re(glob, fold):
    out, i = [], 0
    while i < len(glob):
        if glob.startswith("**/", i):
            out.append("(?:.*/)?"); i += 3
        elif glob.startswith("**", i):
            out.append(".*"); i += 2
        elif glob[i] == "*":
            out.append("[^/]*"); i += 1
        elif glob[i] == "?":
            out.append("[^/]"); i += 1
        else:
            out.append(re.escape(glob[i])); i += 1
    return re.compile("".join(out), re.DOTALL | (re.IGNORECASE if fold else 0))


def load_map(path=None):
    with open(path or os.path.join(HERE, "path_map.toml"), "rb") as fh:
        return parse_map(tomllib.load(fh))


def parse_map(raw):
    if set(raw) != {"rules", "trust"}:
        raise ValueError(f"path map: keys must be rules, trust; found {sorted(raw)}")
    trust = dict(raw["trust"])
    if (set(trust) - {"widening"} != {"widen_after", "narrow_for", "since"} or type(trust["since"]) is not str
            or not re.fullmatch(r"[0-9a-f]{40}", trust["since"])
            or not all(type(trust[k]) is int and trust[k] >= 1 for k in ("widen_after", "narrow_for"))):
        raise ValueError("path map: [trust] must hold widen_after and narrow_for (integers >= 1), since (a commit, 40 hex) "
                         "and may hold widening; nothing else")
    trust["widening"] = trust.get("widening") is True  # the switch: missing, or anything but a plain true, is OFF
    rules = []
    for r in raw["rules"]:
        if not set(r) <= {"glob", "class", "retired"} or r.get("class") not in NEEDS or r["class"] == "UNKNOWN":
            raise ValueError(f"path map: bad rule {r}")
        rules.append({"glob": r["glob"], "class": r["class"], "retired": r.get("retired", False) is True,
                      "re": _glob_re(r["glob"], _any_case(r["class"]))})
    return {"rules": rules, "trust": trust}


def _norm(path):
    """`./a//b/../c` -> `a/c`; None when the path climbs out of the tree."""
    out = []
    for seg in path.split("/"):
        if seg in ("", "."):
            continue
        if seg == "..":
            if not out:
                return None
            out.pop()
        else:
            out.append(seg)
    return "/".join(out)


def classify(path, m):
    """-> (class, rule or None). First matching rule wins."""
    p = _norm(path)
    klass, rule = "UNKNOWN", None
    if p:
        for r in m["rules"]:
            if r["re"].fullmatch(p):
                klass, rule = r["class"], r
                break
    if not _any_case(klass) and any(ord(c) < 32 or ord(c) == 127 for c in path):
        klass, rule = "UNKNOWN", None  # a control character in a name: never a light class
    return klass, rule


def read_tests(tree, m):
    """-> {test file, relative to `tree`: its text}. The only file contents this program reads. A test file whose
    own name the map classes WALL-FOUNDER is never opened, and a symbolic link is never followed."""
    found = {}
    for top, wanted in (("packages", lambda rel: re.fullmatch(r"packages/[^/]+/tests/.*\.py", rel)),
                        ("web/src", lambda rel: re.fullmatch(r"web/src/(?:.*/)?[^/]*\.test\.[^/]*", rel))):
        for folder, _dirs, names in os.walk(os.path.join(tree, top)):
            for name in names:
                rel = os.path.relpath(os.path.join(folder, name), tree).replace(os.sep, "/")
                if wanted(rel) and classify(rel, m)[0] != "WALL-FOUNDER" and not os.path.islink(os.path.join(folder, name)):
                    with open(os.path.join(folder, name), encoding="utf-8", errors="replace") as fh:
                        found[rel] = fh.read()
    if not found:
        raise ValueError(f"no test file under {tree}")
    return dict(sorted(found.items()))


_WORD = re.compile(r"[^\s\"'`()\[\]{}<>,;:|*?!\\/]+")  # a run of characters a file name is made of
_words = {}  # id(tests) -> (tests, every distinct word of its texts joined by newlines, {base name: answer})


def named_by(path, tests):
    """The first test file, in order, whose text holds the path or its base name, or None. A text that holds the
    path holds its base name, so the base name decides. The words of all the tests are collected ONCE; a base name
    made of word characters that is in none of them is in no text, and no file is searched for it."""
    name = path.rstrip("/").rsplit("/", 1)[-1] or _norm(path) or path
    if not name:
        return None
    if id(tests) not in _words or _words[id(tests)][0] is not tests:
        _words[id(tests)] = (tests, "\n".join({w for text in tests.values() for w in _WORD.findall(text)}), {})
    _, words, answers = _words[id(tests)]
    if name not in answers:
        absent = _WORD.fullmatch(name) and name not in words
        answers[name] = None if absent else next((rel for rel, text in tests.items() if name in text), None)
    return answers[name]


def compute(changes, m, trust_states=None, tests=None):
    """changes: (status, path). trust_states: class -> "EVERY" or "AFTER" (None: every class EVERY).
    tests: None (no --tree), read_tests()'s result, or UNREADABLE."""
    classes, reasons, unknown = Counter(), {f: [] for f in FLAGS}, []
    held = False  # some path needs its attack BEFORE the merge
    for _status, path in changes:
        klass, rule = classify(path, m)
        classes[klass] += 1
        shown = f"<founder's path: {rule['glob']}>" if klass == "WALL-FOUNDER" else path
        if klass == "UNKNOWN":
            unknown.append(path)
        for flag in NEEDS[klass]:
            reasons[flag].append(shown)
        if "attack" in NEEDS[klass] and not (klass in LADDER_CLASSES and (trust_states or {}).get(klass) == "AFTER"):
            held = True
        if klass in FREE_CLASSES and tests is not None:
            namer = None if tests is UNREADABLE else named_by(path, tests)
            if tests is UNREADABLE or namer:
                reasons["suite"].append(f"{path}: " + (f"named by {namer}" if namer else "the tests under --tree could not be scanned"))
    needs = {"suite": bool(reasons["suite"]), "attack": held, "founder": bool(reasons["founder"]),
             "attack_after_merge": bool(reasons["attack"]) and not held}
    reasons["attack_after_merge"] = reasons["attack"]
    asked = [f for f in FLAGS[:3] if needs[f]]
    line = (f"{len(changes)} changed paths ({', '.join(f'{k} {v}' for k, v in sorted(classes.items())) or 'none'}): "
            + ("needs the fast checks and " + ", ".join(asked) if asked else "needs only the fast checks")
            + ("; may merge without the reviewer, an attack is owed after the merge" if needs["attack_after_merge"] else "")
            + (f"; {len(unknown)} paths match no rule" if unknown else ""))
    return {"classes": dict(sorted(classes.items())), "needs": needs,
            "reasons": {f: reasons[f][:3] for f in FLAGS if needs[f]}, "unknown_paths": unknown, "line": line}


_STATUS = re.compile(r"[ACDMRTUXB][0-9]{0,3}\Z")


def read_changes_file(path):
    """Lines `status TAB path`, `status TAB path TAB added TAB removed`, or `R<n> TAB old TAB new` (a rename is a
    delete and an add; a copy is an add). One trailing CR is dropped. Any other line: ValueError."""
    changes = []
    with open(path, encoding="utf-8", errors="surrogateescape", newline="\n") as fh:
        for n, line in enumerate(fh.read().split("\n"), 1):
            line = line[:-1] if line.endswith("\r") else line
            if not line:
                continue
            f = line.split("\t")
            if not _STATUS.match(f[0]) or not all(f[1:]) or any(ord(c) < 32 or ord(c) == 127 for c in line.replace("\t", "")):
                raise ValueError(f"{path}: line {n} cannot be read")
            if f[0][0] in "RC" and len(f) == 3:
                changes += [("D", f[1])] * (f[0][0] == "R") + [("A", f[2])]
            elif f[0][0] not in "RC" and (len(f) == 2 or (len(f) == 4 and all(x.isdigit() or x == "-" for x in f[2:]))):
                changes.append((f[0], f[1]))
            else:
                raise ValueError(f"{path}: line {n} cannot be read")
    return changes


def read_changes_git(base, head, repo="."):
    """Statuses and names from the two trees, NUL-separated; nothing else is read."""
    tok = subprocess.run(["git", "-C", repo, "diff", "--name-status", "--no-renames", "-z", "--end-of-options", base, head],
                         capture_output=True, check=True).stdout.split(b"\0")
    return [(tok[i].decode("ascii", "replace"), os.fsdecode(tok[i + 1])) for i in range(0, len(tok) - 1, 2)]


def assess(changes, *, repo=".", trust_at=None, tree=None):
    """Classify the supplied change list with this checkout's policy and the named history."""
    m = load_map()
    tests = None
    if tree is not None:
        try:
            tests = read_tests(tree, m)
        except Exception:
            tests = UNREADABLE
    result = compute(changes, m, None, tests)
    if trust_at and result["needs"]["attack"]:  # has trust widened its classes? history is read only when it matters
        sys.path.insert(0, HERE)
        import trust
        states = {k: v["state"] for k, v in trust.final(trust.read_history(trust_at, repo, m["trust"]["since"]), m).items()}
        result = compute(changes, m, states, tests)
        result["trust_at"] = trust_at
    else:
        result["trust_at"] = None
    return result


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    for name in ("--base", "--head", "--trust-at", "--changes", "--tree"):
        ap.add_argument(name)
    a = ap.parse_args(argv)
    if bool(a.changes) == bool(a.base and a.head) or (a.trust_at and a.changes):
        ap.error("give --base and --head (and, with them, --trust-at), or --changes")
    changes = read_changes_file(a.changes) if a.changes else read_changes_git(a.base, a.head)
    result = assess(changes, trust_at=None if a.changes else a.trust_at or a.base, tree=a.tree)
    if result["trust_at"] and not a.trust_at:
        result["line"] += "; trust was read at the change's own base (no --trust-at given)"
    print(json.dumps(result, indent=1))
    return 0


def cli(argv=None):
    try:
        return main(argv)
    except Exception as e:  # could not compute: say so, exit 2, the workflow takes the full weight
        print(f"tier.py: could not compute: {type(e).__name__}: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(cli())
