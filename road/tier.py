#!/usr/bin/env python3
"""road/tier.py: what a change needs to merge, computed from the paths it touches and road/path_map.toml.

    tier.py --base <commit> --head <commit> [--trust-at <commit>] [--tree <dir>]     in a checkout
    tier.py --changes <file> [--tree <dir>]      lines `status<TAB>path` (optionally `<TAB>added<TAB>removed`, not used)

Prints one JSON object: `classes` (class -> number of paths), `needs` (suite, attack, founder, approval,
attack_after_merge), `reasons` (for each true flag the first three causes), `unknown_paths`, `trust_at`, and `line`.
Exit code 0 unless it could not compute (2): it reports, the workflow decides.

WHO APPROVES (#959; APPROVAL.md). `founder`: the founder's approval, which GitHub asks for through the code-owner file
(road/codeowners.py writes it from the classes whose row names `founder`): his own paths, the law, and the files that
say who must approve with a harness's settings, every workflow file and all of road/ (WALL-RULE). `approval`: an approver's status on the head commit,
which road.yml's `approval` job asks for: the other checks, his words as implemented, the floors' probes. No class
asks for both. A class that asks for either is a WALL: its rules match in any letter case and Unicode form a file
system may fold.

`attack`: a reviewer's attack is required before the merge. `attack_after_merge`: every path that needs attack is
in a class road/trust.py has widened, so the change may merge without the reviewer and the attack is owed after.
While the map's `[trust] widening` is off (as the road lands) no class is widened and this flag is never true.
`--trust-at`: the revision at which trust is read (the workflow names main's tip). Without it trust is read at
`--base`, and the output says so: a change cut from an old commit would otherwise carry that old commit's trust.

It decides from statuses and path NAMES alone (`git diff --name-status --no-renames -z`: two trees). It never
opens, stats or follows a changed path. A rename is a delete and an add. A path no rule names is UNKNOWN and
carries the full weight. A path under the founder's wall is named in `reasons` by its rule, never by its name.
A path that is, or runs through, a name a wall stands at, in any letter case or Unicode form a file system may
fold (`fold`), is weighed as that wall too (`measure`): where names fold, git puts it in the wall's place (#721).
The guard refuses names it cannot judge with the common Unicode 15.0 repertoire of the two supported toolchains.
It also refuses a path some machine that clones this repository cannot write (`require_writable`, #747): it asks the
suite, an attack and the founder for it (the walls it can keep from arriving are his), and never shows its name.
`--changes`: a line that cannot be read makes the program exit 2; a name with a tab or a newline has no such form.

The ONE place it reads file contents is `--tree <dir>`, and there only the test files of that checkout (the
base's: `packages/*/tests/**/*.py`, `web/src/**/*.test.*`; never one whose own name is under the founder's wall):
a changed path of class PROSE or TOOL whose path or base name one of them names needs the suite ("named by
<test file>"). Their words are collected once per run. If the scan cannot run, the suite is needed.
Standard library only; runs on Python 3.12."""
import argparse, json, os, re, subprocess, sys, tomllib, unicodedata
from bisect import bisect_right
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
FLAGS = ("suite", "attack", "founder", "approval", "attack_after_merge")
ASKED = ("founder", "approval")  # the two approvals a class may ask for: the founder's (GitHub) and an approver's (road)
NEEDS = {  # what ANY change of a path of the class needs, beyond the fast checks: added, modified, deleted, renamed
    "WALL-FOUNDER": ("founder",),
    "WALL-LAW": ("founder",),
    "WALL-RULE": ("suite", "attack", "founder"),  # the files that say who must approve: attacked, and his
    "WALL-CHECKS": ("suite", "attack", "approval"),  # a change to the checks is attacked, whatever trust says
    "WALL-WORDS": ("suite", "approval"),
    "FLOOR-TEST": ("suite", "attack", "approval"),  # the floors' own probes
    "FLOOR": ("suite", "attack"),  # the tests that keep a product promise: never on the ladder
    "PRODUCT": ("suite", "attack"),
    "TEST": ("suite", "attack"),  # a new test file too: nothing but trust lightens a test
    "INSTRUMENT": ("suite", "attack"),  # operating instruments always receive independent review before merge
    "PROSE": (),
    "TOOL": (),
    "UNKNOWN": ("suite", "attack"),
}
LADDER_CLASSES = ("PRODUCT", "TEST")  # the only classes road/trust.py may move to attack after the merge
FREE_CLASSES = ("PROSE", "TOOL")  # need nothing, unless a test of the base names the path (--tree)
UNREADABLE = object()  # --tree was given and its tests could not be scanned
APPLY_PROBE_NAME = re.compile(r"apply_probe_[a-z0-9][a-z0-9_]*\.py")


_WALLED = {k: any(f in v for f in ASKED) for k, v in NEEDS.items()}


def walled(klass):
    """A class that asks for an approval, the founder's or an approver's: a wall."""
    return _WALLED[klass]


def _any_case(klass):
    """Rules of these classes match in any letter case: a twin of such a path is read as that path."""
    return walled(klass) or klass == "FLOOR"


def _folds(rule):
    """Rules that match in any letter case and Unicode form a file system may fold."""
    if "fold" in rule:
        return bool(rule["fold"])
    return _any_case(rule["class"]) or (rule["class"] == "INSTRUMENT" and not rule.get("retired", False))


def _weight(klass):
    """How heavy a class is where two walls meet in one path: the founder's own first, then a class that asks for
    him (so his need is never read as an approver's), then one that asks for an approval, then the most needs."""
    needs = NEEDS[klass]
    return (klass == "WALL-FOUNDER", "founder" in needs, "approval" in needs, len(needs))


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
        retired = r.get("retired", False) is True
        # Active operating instructions are read from checkouts that can fold letter case or Unicode form.
        fold = _folds({"class": r["class"], "retired": retired})
        rules.append({"glob": r["glob"], "class": r["class"], "retired": retired,
                      "fold": fold, "re": _glob_re(r["glob"], fold)})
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


# The road gate uses Python 3.12 (UCD 15.0); checks uses Python 3.14
# (UCD 16.0). Compare only scalar values both can represent. This sorted
# delta records assigned scalar intervals in the Python 3.14 Unicode
# database that are unassigned in Python 3.12's database. It is derived
# from unicodedata.category, excluding Cn and Cs in both versions.
# Use only these two Unicode data versions until their common repertoire
# and normalization are deliberately checked again.
_PORTABLE_DATABASES = {"15.0.0", "16.0.0"}
_ASSIGNED_AFTER_15 = (
    (0x897, 0x897),
    (0x1B4E, 0x1B4F),
    (0x1B7F, 0x1B7F),
    (0x1C89, 0x1C8A),
    (0x2427, 0x2429),
    (0x2FFC, 0x2FFF),
    (0x31E4, 0x31E5),
    (0x31EF, 0x31EF),
    (0xA7CB, 0xA7CD),
    (0xA7DA, 0xA7DC),
    (0x105C0, 0x105F3),
    (0x10D40, 0x10D65),
    (0x10D69, 0x10D85),
    (0x10D8E, 0x10D8F),
    (0x10EC2, 0x10EC4),
    (0x10EFC, 0x10EFC),
    (0x11380, 0x11389),
    (0x1138B, 0x1138B),
    (0x1138E, 0x1138E),
    (0x11390, 0x113B5),
    (0x113B7, 0x113C0),
    (0x113C2, 0x113C2),
    (0x113C5, 0x113C5),
    (0x113C7, 0x113CA),
    (0x113CC, 0x113D5),
    (0x113D7, 0x113D8),
    (0x113E1, 0x113E2),
    (0x116D0, 0x116E3),
    (0x11BC0, 0x11BE1),
    (0x11BF0, 0x11BF9),
    (0x11F5A, 0x11F5A),
    (0x13460, 0x143FA),
    (0x16100, 0x16139),
    (0x16D40, 0x16D79),
    (0x18CFF, 0x18CFF),
    (0x1CC00, 0x1CCF9),
    (0x1CD00, 0x1CEB3),
    (0x1E5D0, 0x1E5FA),
    (0x1E5FF, 0x1E5FF),
    (0x1F8B2, 0x1F8BB),
    (0x1F8C0, 0x1F8C1),
    (0x1FA89, 0x1FA89),
    (0x1FA8F, 0x1FA8F),
    (0x1FABE, 0x1FABE),
    (0x1FAC6, 0x1FAC6),
    (0x1FADC, 0x1FADC),
    (0x1FADF, 0x1FADF),
    (0x1FAE9, 0x1FAE9),
    (0x1FBCB, 0x1FBEF),
    (0x2EBF0, 0x2EE5D),
)


class PortableNameError(ValueError):
    """A Git path cannot be judged under the common Unicode policy."""


def _require_portable_database():
    if unicodedata.unidata_version not in _PORTABLE_DATABASES:
        raise PortableNameError("portable Unicode comparison needs Unicode data 15.0 or 16.0")


def require_portable_name(path):
    _require_portable_database()
    for character in path:
        if character.isascii():
            continue
        cp = ord(character)
        index = bisect_right(_ASSIGNED_AFTER_15, (cp, 0x10FFFF)) - 1
        if unicodedata.category(character) in ("Cn", "Cs") or (
            index >= 0 and cp <= _ASSIGNED_AFTER_15[index][1]
        ):
            # A name might belong to the founder. Keep both the name and
            # its unsupported character out of diagnostics.
            raise PortableNameError("name contains a character outside portable Unicode 15.0")


# #747: what every machine that clones this repository can write, measured on the agents' Mac (APFS, git 2.56.1): a
# path arrives while the clone's folder and the path together are at most 1,023 bytes of UTF-8 as stored; a name may be
# 255 UTF-16 units there and 255 BYTES on Linux, where the workflows run; a symbolic link whose target is 1,024 bytes or
# more stops a clone; git refuses a name that folds to `.git`, and `git~1`, and a tree holding one aborts the clone.
# The bound leaves 511 bytes for the clone's folder (the largest in use is 137) and is far above main's longest
# path (77). A whole path is taken in the longer of its stored and its decomposed UTF-8 form (a tree may hold either);
# a name is held to 255 bytes as stored (Linux) and 255 UTF-16 units once decomposed (HFS+ stores names so).
PATH_BOUND, NAME_BOUND = 512, 255


class UnwritablePathError(PortableNameError):
    """A path some machine that clones this repository cannot write."""


def _bytes(text):
    return max(len(text.encode("utf-8", "surrogateescape")),
               len(unicodedata.normalize("NFD", text).encode("utf-8", "surrogateescape")))


def require_writable(path):
    """Refuse a path longer than PATH_BOUND bytes, a name longer than NAME_BOUND bytes (or UTF-16 units once
    decomposed), a name git refuses to write (it folds to `.git`, or is `git~1`), or a segment whose folded form
    is empty, `.`, `..`, or introduces `/`. The message never holds the name: it may be the founder's."""
    require_portable_name(path)
    p = _norm(path) or path
    if _bytes(p) > PATH_BOUND:
        raise UnwritablePathError(f"a path longer than {PATH_BOUND} bytes: a machine that clones this repository may not write it")
    for seg in p.split("/"):
        if (len(seg.encode("utf-8", "surrogateescape")) > NAME_BOUND
                or len(unicodedata.normalize("NFD", seg).encode("utf-16-le", "surrogatepass")) // 2 > NAME_BOUND):
            raise UnwritablePathError(f"a name longer than {NAME_BOUND} bytes: a machine that clones this repository may not write it")
    for seg in path.split("/"):
        folded_seg = fold(seg)
        if folded_seg in (".git", "git~1"):
            raise UnwritablePathError("a name git refuses to write (.git or git~1 in some form): a clone of it stops")
        if "/" in folded_seg:
            raise UnwritablePathError("a name whose folded form contains a path separator: a clone cannot write it safely")
        if seg not in ("", ".", "..") and (folded_seg in ("", ".", "..") or not folded_seg.rstrip(". ")):
            raise UnwritablePathError("a name whose folded form is an empty or dot segment: a clone cannot write it safely")


def require_writable_target(target):
    """A symbolic link's target: at most PATH_BOUND bytes (at 1,024 the agents' Mac cannot make the link)."""
    if _bytes(target) > PATH_BOUND:
        raise UnwritablePathError(f"a symbolic link whose target is longer than {PATH_BOUND} bytes: a clone of it stops")


# Code points a file system may read away (Unicode's Default_Ignorable_Code_Point; HFS+ and Linux casefold drop them).
_IGNORABLE = re.compile("[\u00ad\u034f\u061c\u115f\u1160\u17b4\u17b5\u180b-\u180f\u200b-\u200f\u202a-\u202e"
                        "\u2060-\u206f\u3164\ufe00-\ufe0f\ufeff\uffa0\ufff0-\ufff8"
                        "\U0001bca0-\U0001bca3\U0001d173-\U0001d17a\U000e0000-\U000e0fff]")


def _fold_raw(seg):
    s = "".join(c for c in unicodedata.normalize("NFKD", seg)
                if not _IGNORABLE.match(c) and unicodedata.category(c) != "Cf")
    return unicodedata.normalize("NFKD", s.casefold())


def fold(path):
    """Return the road's comparison key for supported names, segment by segment.

    Decompose compatibility forms, drop ignorable and format characters,
    case-fold, decompose again and strip trailing dots and spaces. These
    comparisons cover the name equivalences measured for this guard.
    """
    require_portable_name(path)

    def one(seg):
        s = _fold_raw(seg)
        return s.rstrip(". ") or s
    return "/".join(one(seg) for seg in path.split("/"))


_held = {}  # id(rules) -> (rules, [(folded-name regex, exact-name regex, rule)] of the folders that hold a rule)


def _folders(m):
    """The folders a folding rule's glob names before its last segment (`road` of `road/**`, `.claude` at any
    depth of `**/.claude/**`): a file, link or submodule in such a folder's place replaces what the rule guards."""
    rules = m["rules"]
    if id(rules) not in _held or _held[id(rules)][0] is not rules:
        out = []
        for r in (r for r in rules if _folds(r)):
            segs = r["glob"].split("/")
            deep = segs[0] == "**"
            for i in range(1 + deep, len(segs)):
                if "**" in segs[i - 1]:
                    break
                glob = "/".join(segs[:i])
                out.append((_glob_re(glob, True), _glob_re(glob, False), r))
        _held[id(rules)] = (rules, out)
    return _held[id(rules)][1]


def _folded_parts(p):
    """Split `p` into folded segments, splitting any NFKD-introduced `/` before stripping trailing `. ` per piece."""
    require_portable_name(p)
    parts = []
    for seg in p.split("/"):
        for piece in _fold_raw(seg).split("/"):
            parts.append(piece.rstrip(". ") or piece)
    return parts


def _folded_norm(p):
    """Conservatively normalize folded segments of `p` into a tuple of segments.
    Drops `""` and `"."` and collapses `".."` (clamping at root if empty rather than returning None)."""
    out = []
    for piece in _folded_parts(p):
        trimmed = piece.rstrip(" ")
        if trimmed in ("", "."):
            continue
        if trimmed == "..":
            if out:
                out.pop()
        else:
            out.append(piece)
    return tuple(out)


def _through(p, m):
    """The folding rules whose place the path `p` takes where a file system folds names, read through `fold`, in
    order from the root: for each node (each folder on the way, and the path itself) the first rule its folded name
    matches (a folder where a guarded file was, or the guarded path itself); and, for the path itself, each rule whose
    folder its folded name is (a file, link or submodule where that folder was). A twin of a folder ON THE WAY
    takes no place: its files join the folder's, and the path itself says what they become."""
    segs, found, seen = p.split("/"), [], set()
    raw_folded = [fold(s) for s in segs]
    walls = [r for r in m["rules"] if _folds(r)]

    def _add(rule):
        if id(rule) not in seen:
            seen.add(id(rule))
            found.append(rule)

    def _check_name(name):
        if not name:
            return
        for r in walls:
            if r["re"].fullmatch(name):
                _add(r)
                break

    for i in range(1, len(segs) + 1):
        _check_name("/".join(raw_folded[:i]))
    stack = []
    for piece in _folded_parts(p):
        trimmed = piece.rstrip(" ")
        if trimmed in ("", "."):
            continue
        if trimmed == "..":
            if stack:
                stack.pop()
        else:
            stack.append(piece)
            _check_name("/".join(stack))
    finals = {"/".join(raw_folded)}
    if stack:
        finals.add("/".join(stack))
    for final in finals:
        for f, _exact, r in _folders(m):
            if f.fullmatch(final):
                _add(r)
    return found


def measure(path, m):
    """-> (class, rule or None, needs). The first rule that matches the path gives its own class. A path that is,
    or runs through, a name a wall (or a floor) stands at, in any letter case or Unicode form a file system may
    fold, is ALSO that wall: on such a file system git puts it in the wall's place; and a path that a later rule
    asking for the founder matches is also that rule's. Its needs are then its own
    class's and every such wall's together, and its class is the heaviest such wall (`_weight`: the founder's own
    first, then a class that asks for him) whenever that takes the path off trust's ladder, or adds a need and is
    no lighter than its own class: a rule file under a handed-over wall stays the rule file."""
    require_writable(path)
    p = _norm(path)
    klass, rule = "UNKNOWN", None
    if p:
        for r in m["rules"]:
            if r["re"].fullmatch(p):
                klass, rule = r["class"], r
                break
    if not _any_case(klass) and any(ord(c) < 32 or ord(c) == 127 for c in path):
        klass, rule = "UNKNOWN", None  # a control character in a name: never a light class
    needs = set(NEEDS[klass])
    # A later wall rule that matches the path itself is one the map's order put below the path's own rule: it is no
    # second wall, though a folder on the way may fall under it too (`.github/workflows` under `.github/**`). But
    # the founder's need is never lost where two walls meet in one path (`road/CLAUDE.md`, `.claude/CLAUDE.md`).
    direct = {id(r): r for r in m["rules"] if p and r is not rule and walled(r["class"]) and r["re"].fullmatch(p)}
    stood = [r for r in (_through(p, m) if p else []) if r["class"] != klass and id(r) not in direct]
    if "founder" not in NEEDS[klass]:
        stood += [r for r in direct.values() if "founder" in NEEDS[r["class"]]]
    for r in stood:
        needs |= set(NEEDS[r["class"]])
    if klass == "WALL-FOUNDER":  # his own path inside a wall of checks keeps its suite and its attack; he is asked
        for r in direct.values():
            needs |= set(NEEDS[r["class"]]) - {"approval"}
    heaviest = max(stood, key=lambda r: _weight(r["class"]), default=None)
    if heaviest and klass != "WALL-FOUNDER" and (
            heaviest["class"] == "WALL-FOUNDER" or klass in LADDER_CLASSES  # trust never moves a floor's place
            or (needs != set(NEEDS[klass]) and _weight(heaviest["class"]) >= _weight(klass))):
        klass, rule = heaviest["class"], heaviest
    return klass, rule, tuple(f for f in FLAGS if f in needs)


def classify(path, m):
    """-> (class, rule or None): `measure` without the needs."""
    return measure(path, m)[:2]


def twins(paths):
    """The names a tree holding `paths` (files, links, submodules) cannot hold where a file system folds names:
    -> sorted [[name, name, ...]], one list for each set of two or more distinct nodes whose names `fold` to one
    (given where they first meet, checking collisions per folded parent directory so an NFKD-slash or dot-folded
    decoy cannot mask sibling or cross-parent collisions), and [name, name + "/"] for a name that is both a
    file and a folder."""
    files, groups = set(paths), {}
    folders = {"/".join(p.split("/")[:i]) for p in files for i in range(1, p.count("/") + 1)}
    for n in files | folders:
        groups.setdefault(_folded_norm(n), set()).add(n)
    implied_folders = {}
    for p in files:
        norm = _folded_norm(p)
        for i in range(1, len(norm)):
            implied_folders.setdefault(norm[:i], set()).add(p)
    colliding_folders = {k for k, g in groups.items() if k and len(g) > 1}
    out = []
    for key, g in groups.items():
        if len(g) < 2:
            continue
        by_parent = {}
        for n in g:
            by_parent.setdefault(n.rpartition("/")[0], set()).add(n)
        parent_key = key[:-1]
        if parent_key in colliding_folders and all(
            p and _folded_norm(p) == parent_key for p in by_parent
        ):
            for sub in by_parent.values():
                if len(sub) > 1:
                    out.append(sorted(sub))
        else:
            out.append(sorted(g))
    for f in files:
        key = _folded_norm(f)
        if f not in folders and len(groups.get(key, ())) == 1:
            others = implied_folders.get(key, set()) - {f}
            if others:
                out.append(sorted({f} | others))
    return sorted(out + [[n, n + "/"] for n in files & folders])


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


_words = {}  # id(tests) -> (tests, index)
_MAX_CHAR_BUCKETS = 64
_MAX_TAIL_BUCKETS = 32
_MAX_TAIL_TRACKED = 1024
_TAIL_THRESHOLD = 4


def _build_word_index(tests):
    tokens = set()
    for text in tests.values():
        tokens.update(text.split())
    token_list = list(tokens)
    present_chars = set("".join(token_list))
    stride = token_list[::16]
    freq = {}
    for w in stride:
        for ch in set(w):
            freq[ch] = freq.get(ch, 0) + 1
    return {
        "tokens": tokens,
        "token_list": token_list,
        "present_chars": present_chars,
        "freq": freq,
        "char_limit": max(1, len(stride) // 4),
        "by_char": {},
        "by_tail": {},
        "tail_hits": {},
        "joined": None,
        "answers": {},
    }


def _token_contains(name, idx):
    """True iff whitespace-free `name` is a substring of some token in `idx['tokens']`."""
    if name in idx["tokens"]:
        return True
    if not idx["present_chars"].issuperset(name):
        return False
    tail = name[-3:] if len(name) >= 3 else ""
    if tail:
        by_tail = idx["by_tail"]
        if tail in by_tail:
            return name in by_tail[tail]
        tail_hits = idx["tail_hits"]
        if len(by_tail) < _MAX_TAIL_BUCKETS and (tail in tail_hits or len(tail_hits) < _MAX_TAIL_TRACKED):
            hits = tail_hits.get(tail, 0) + 1
            tail_hits[tail] = hits
            if hits >= _TAIL_THRESHOLD:
                sub = "\n".join(w for w in idx["token_list"] if tail in w)
                by_tail[tail] = sub
                if len(by_tail) == _MAX_TAIL_BUCKETS:
                    tail_hits.clear()
                return name in sub
    rch = min(name, key=lambda c: idx["freq"].get(c, 0))
    by_char = idx["by_char"]
    if rch in by_char:
        return name in by_char[rch]
    if len(by_char) < _MAX_CHAR_BUCKETS and idx["freq"].get(rch, 0) <= idx["char_limit"]:
        sub = "\n".join(w for w in idx["token_list"] if rch in w)
        by_char[rch] = sub
        return name in sub
    if idx["joined"] is None:
        idx["joined"] = "\n".join(idx["token_list"])
    return name in idx["joined"]


def named_by(path, tests):
    """The first test file, in order, whose text holds the path or its base name, or None. A text that holds the
    path holds its base name, so the base name decides. The whitespace-delimited tokens of all tests are collected
    ONCE; a whitespace-free base name that is a substring of none of them is in no text, and no file is searched
    for it."""
    name = path.rstrip("/").rsplit("/", 1)[-1] or _norm(path) or path
    if not name:
        return None
    if id(tests) not in _words or _words[id(tests)][0] is not tests:
        _words[id(tests)] = (tests, _build_word_index(tests))
    _, idx = _words[id(tests)]
    answers = idx["answers"]
    if name not in answers:
        absent = not any(c.isspace() for c in name) and not _token_contains(name, idx)
        answers[name] = None if absent else next((rel for rel, text in tests.items() if name in text), None)
    return answers[name]


def is_apply_probe_path(path):
    """Whether `path` (raw, slash-normalized, or case/Unicode-folded) enters `db/apply_probe_*.py`."""
    def _matches(parts):
        if len(parts) < 2:
            return False
        first, second = parts[0], parts[1]
        stripped = second.rstrip(". ")
        return first == "db" and (
            (second.startswith("apply_probe_") and second.endswith(".py"))
            or (stripped.startswith("apply_probe_") and stripped.endswith(".py"))
        )

    slash = path.replace("\\", "/")
    if _matches(slash.split("/")):
        return True
    norm = _norm(slash)
    if norm is not None and _matches(norm.split("/")):
        return True
    try:
        parts = _folded_parts(norm if norm is not None else slash)
        if _matches(parts):
            return True
        if _matches(_folded_parts("/".join(parts))):
            return True
    except (PortableNameError, UnwritablePathError):
        raw_parts = (norm or slash).split("/")
        if len(raw_parts) >= 2 and raw_parts[0].lower() == "db":
            seg = raw_parts[1].lower().rstrip(". ")
            if seg.startswith("apply_probe_") and seg.endswith(".py"):
                return True
        return False
    return False


def compute(changes, m, trust_states=None, tests=None):
    """changes: (status, path). trust_states: class -> "EVERY" or "AFTER" (None: every class EVERY).
    tests: None (no --tree), read_tests()'s result, or UNREADABLE."""
    _require_portable_database()
    classes, reasons, unknown = Counter(), {f: [] for f in FLAGS}, []
    held = False  # some path needs its attack BEFORE the merge
    for _status, path in changes:
        rule = None
        try:
            klass, rule, wants = measure(path, m)
            shown = f"<founder's path: {rule['glob']}>" if klass == "WALL-FOUNDER" else path
        except UnwritablePathError:
            # The mandatory fast scan refuses it. It can keep every wall from arriving: the founder's, with the rest.
            klass, wants = "UNKNOWN", ("suite", "attack", "founder")
            shown = "<path a clone cannot write>"
        except PortableNameError:
            # The mandatory fast scan refuses this metadata. The planner
            # can still name the other paths without showing this one.
            klass, wants = "UNKNOWN", NEEDS["UNKNOWN"]
            shown = "<name outside portable Unicode 15.0>"
        classes[klass] += 1
        if klass == "UNKNOWN":
            unknown.append(shown)
        for flag in wants:
            reasons[flag].append(shown)
        widened = klass in LADDER_CLASSES and (trust_states or {}).get(klass) == "AFTER"
        standalone_probe = (
            (klass == "TEST" and rule is not None and rule["glob"] == "db/apply_probe_*.py")
            or is_apply_probe_path(path)
        )
        if "attack" in wants and (standalone_probe or not widened):
            held = True
        if klass in FREE_CLASSES and tests is not None:
            namer = None if tests is UNREADABLE else named_by(path, tests)
            if tests is UNREADABLE or namer:
                reasons["suite"].append(f"{path}: " + (f"named by {namer}" if namer else "the tests under --tree could not be scanned"))
    needs = {"suite": bool(reasons["suite"]), "attack": held, "founder": bool(reasons["founder"]),
             "approval": bool(reasons["approval"]), "attack_after_merge": bool(reasons["attack"]) and not held}
    reasons["attack_after_merge"] = reasons["attack"]
    asked = [f for f in FLAGS if f != "attack_after_merge" and needs[f]]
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


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    for name in ("--base", "--head", "--trust-at", "--changes", "--tree"):
        ap.add_argument(name)
    a = ap.parse_args(argv)
    if bool(a.changes) == bool(a.base and a.head) or (a.trust_at and a.changes):
        ap.error("give --base and --head (and, with them, --trust-at), or --changes")
    changes = read_changes_file(a.changes) if a.changes else read_changes_git(a.base, a.head)
    m = load_map()
    tests = None
    if a.tree is not None:
        try:
            for _status, path in changes:
                require_portable_name(path)
            tests = read_tests(a.tree, m)
        except Exception:
            tests = UNREADABLE
    result, trust_at = compute(changes, m, None, tests), None
    if not a.changes and result["needs"]["attack"]:  # has trust widened its classes? history is read only when it matters
        sys.path.insert(0, HERE)
        import trust
        trust_at = a.trust_at or a.base
        try:
            states = {k: v["state"] for k, v in trust.final(trust.read_history(trust_at, ".", m["trust"]["since"]), m).items()}
        except trust.tier.PortableNameError:
            result["line"] += "; an unsupported name in history prevents trust from widening"
        else:
            result = compute(changes, m, states, tests)
            if not a.trust_at:
                result["line"] += "; trust was read at the change's own base (no --trust-at given)"
    result["trust_at"] = trust_at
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
