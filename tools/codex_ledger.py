#!/usr/bin/env python3
"""tools/codex_ledger.py: one proposed fate for each open pull request of the retired Codex sessions.

    python3 tools/codex_ledger.py --clone DIR --main SHA --read-at 2026-12-01T12:00:00Z \\
        --out-md ledger.md --out-json ledger.json [--gh gh] [--repo librationhq/platform]

The founder's decision of 1 December 2026: "A reviewed script gives every Codex pull request one fate." This is
that script's reporter. It READS: it closes nothing, posts nothing, and asks GitHub's API only with GET. It writes
the two files named, and nothing else: it fetches nothing (FETCH, below).

THE PULL REQUESTS: every OPEN pull request whose head branch starts with `codex/` (or whose head GitHub does not
give), one row for each number. The list is read oldest first, page by page until a page comes back short, again
and again until two reads in a row give the same numbers; after five reads that never agree there is no ledger.

THE FATES (one each; the first that holds):
  not checkable here  the pull request touches a path the map classes as the founder's own (WALL-FOUNDER: his
                      sheets, his lanes, dossiers, answer files, `.env*`), in any letter case; or something needed
                      to judge it could not be read; or GitHub's last answer for it is not what was judged.
                      A walled path is never opened, fetched or named: it is only counted, and nothing is proposed
                      beside it.
  on main             proven, by the rule below, at every path the pull request touches, and at one path or more.
  in flight           an OPEN pull request that is not itself a retired `codex/` one names it, in its body or a
                      comment: "supersedes", "carries", "replaces", "closes", "folds" or "successor to/of/for",
                      then the reference (or a list that holds it) with only linking words between, and no negation
                      or condition earlier in the clause; quoted lines do not count. That pull request is read again
                      before it counts. A successor, open or merged, is no proof of "on main".
  retire (proposed)   the title begins with throwaway or fixture; or it has no change of its own (nothing to
                      carry); or every path it touches existed before it and is gone from main; or it names issues and
                      every one is closed. Proposed only, with its evidence; journey work is never proposed for
                      retirement (it needs a successor, and the ground is said).
  needs a successor   everything else; journey work is listed first.

THE RULE OF "ON MAIN". The paths a pull request touches are those where its head differs from ANY merge base with
main, and those where any commit the head has and main has not differs from its parent (for a merge commit: from
every parent). A rename is a delete and an add. At each path there are starts (what the merge bases and those
commits' parents held) and ends (what those commits wrote). An entry is a blob, link or submodule id with its mode,
or nothing. A path is proven when main's entry IS the head's entry, is one of the ends, and is none of the starts.
  It proves that main now holds, to the byte and in the same mode, what the pull request's own commits wrote there,
  and that this is not what was there before them. No text is compared: repeated lines, moved blocks, whitespace,
  line endings, binary bytes and a copy elsewhere cannot stand in for the change.
  It cannot prove, and so calls NOT proven: work that landed and whose file main changed afterwards, in any other
  line too; work that landed in another file, or reworded; a path the pull request's own commits changed and then
  put back (or added and then removed); a merge that kept only main's side; and a pull request with no change of
  its own. Those need a check by hand. It does not say which commit of main brought the bytes.

GIT'S SETTINGS change nothing. Every read of history goes through a new, empty repository whose only link to the
clone is the clone's object store, so the clone's own settings, attributes, replacement refs, grafts and shallow
mark take no part; its commit-graph file is not used; the person's and the machine's settings and every GIT_*
variable are left out. An object that is missing is an error, never a lazy fetch, and an error proves nothing.

FETCH: none. No git command here talks to a remote, and the API is never asked for a blob (the proof reads none),
so no walled object can arrive through this tool. A head the clone lacks is "not checkable here": whoever runs it
fetches the heads first, with a filter that brings no blob.

THE DOCKET FLAG (on top of any fate): the pull request touches a path the repository treats as protected, read from
main and never listed here: a class of `road/path_map.toml` that is a wall (WALL-*), a floor (FLOOR-*, FLOOR) or
asks for the founder or an approver (main's `road/tier.py` judges each path, letter case and Unicode folding
included); a file one of his word pins reads, as the pin spells it (below); a file `PRODUCT_RULINGS.md` names (a
`kept by` test or a path in backticks, matched by its trailing name, in any letter case); or its paths could not be
read (a wall applies when unsure). And EVERY proposed retirement is on the docket: no class of path is free
(`FREE` is empty), because his rulings and words are kept in every kind of file: product code, tests behind a
ruling's "(+N more)", prose (FORKS.md), and a tool's own code (crucible/check_census.py). Whether a retirement that
touches only some class may ever leave his docket is the founder's to widen, by naming the class in `FREE`.

WHAT A WORD PIN READS: the pins are the Python files main's map classes WALL-WORDS, and each pin's text is read,
never run, in four spellings only: a path built from string parts (`REPO / "web" / "src"`), a path written as one
string (`REPO / "notes/seated.md"`), a module it imports (`from packages.spine.understand import prompts`: that
module's file or its package's `__init__.py`), and a file name it quotes (`"CaseRoom.tsx"`). A path matches where
the pin's folders or names appear whole within it, so a path joined to any root is found. A read in any other
spelling (`importlib`, `os.path.join` or `read_text` over a variable, a glob over a folder built that way) is NOT
seen: such a file is on the docket only when it is retired (every retirement is), and under any other fate it is
not.

MAIN: the ledger holds only for the main it names, read at the time it names. `--main` must BE GitHub's main, read
with one GET of `branches/main` (a commit id, no blob or tree) when the run starts and again when it ends, and the
clone's own `refs/remotes/origin/main`; otherwise the tool refuses. An ancestor is a past main, and a past main can
prove "on main" for work main has since reverted, so it is refused. A GET that fails or answers no commit id is a
refusal, never an assumption; a main that moves between the two reads is a refusal too. Nothing is fetched to check.
This is checked before main's road/tier.py and road/attack_status.py run in this process. A later main may hold more
or less than the ledger says: run it again.

A FAULT IS ONE ROW'S. A pull request that cannot be read, or that moves while the ledger is read, is "not checkable
here" and changes no other row. A source that could not be read for a successor (comments, checks) or an issue is
listed under "Not read"; where comments are missing, a row that found no successor says one may be missing. The
list of pull requests itself must be read whole, or there is no ledger.

OTHER COLUMNS. A successor's `attack` is the newest status that main's `road/attack_status.py` counts for that
commit, by main's `road/attack_identity.toml`; its CI is the check runs and the newest of each other status but the
approval's. `mergeable` is GitHub's answer at the last read: it says null while it computes it, and the first read
sets it to work, so "unknown" means it still had none.

OUTPUT: a Markdown ledger and a JSON file holding the same rows, with counts per fate and the docket count, stamped
with main's commit and the read time passed in, and the sentence saying they hold for that main only (the logic never
reads the wall clock). The output depends on what
GitHub answers, the commits and that time alone. Titles, bodies, branch and path names are an author's text: in the
Markdown each is escaped character by character, in the JSON it is data; none is executed or followed. (Main's own
road/tier.py and road/attack_status.py ARE run, from main's commit; nothing of a pull request is.)

Standard library only; Python 3.12 or later."""
import argparse, ast, concurrent.futures, datetime, itertools, json, os, re, string, subprocess, sys, tempfile, types
import unicodedata
from collections import Counter, namedtuple

FATES = ("on main", "in flight", "needs a successor", "retire (proposed)", "not checkable here")
ORDER = {f: i for i, f in enumerate(("not checkable here", "on main", "in flight", "retire (proposed)",
                                     "needs a successor"))}
PREFIX = "codex/"
WORD = re.compile(r"\b(?:supersedes|carries|replaces|closes|folds|successor(?=\W+(?:to|of|for)\b))\b", re.IGNORECASE)
LINK = r"(?:[\s`*_,:&\[\]]|\b(?:to|of|for|in|into|the|work|and|forward|pull|requests?|prs?)\b)*"
BLOCK = re.compile(r"\b(?:no|not|never|neither|nor|without|cannot|whether|if|unless|until|may|might|could|should|would|"
                   r"needs?|needed|lacks?|awaits?|wants?)\b|n['\u2019]t\b", re.IGNORECASE)
THROWAWAY = re.compile(r"^\W*(?:throw[\s-]?away|fixtures?)\b", re.IGNORECASE)  # its first word: not one it mentions
HEX40 = re.compile(r"[0-9a-f]{40}")
SHOWN = 5  # paths named in one evidence line
READS = 5  # how often the list of pull requests is read before it is said never to settle
MOVED = "it changed on GitHub while the ledger was read: run the tool again"
UNREAD = "its paths could not be read here (a wall applies when unsure)"
FREE = ()  # the classes a retirement may touch off his docket: none; widening it is the founder's
SPELLINGS = ("a path built from string parts", "a path written as one string", "a module it imports",
             "a file name it quotes")
PIN_READING = (f"Word pins are read in four spellings: {', '.join(SPELLINGS)}. A read in any other spelling is not "
               "seen; only the retirement rule catches it (every proposed retirement is on the docket).")
PROBE = "codex-ledger-probe"  # a neutral name, matched by no rule of its own: what a folder holds, as the map reads it
Entry = namedtuple("Entry", "mode type oid")


class Unsure(Exception):
    """Nothing can be said of this pull request here. Its words hold no path and no author's text."""


class NotFound(Exception):
    """GitHub answered 404."""


class GhTransport:
    """GET only, through the `gh` command line (its token comes from its own environment and is never read here)."""

    def __init__(self, gh="gh"):
        self.gh = gh

    def get(self, path):
        done = subprocess.run([self.gh, "api", "--method", "GET", path], capture_output=True)
        if done.returncode:
            if b"HTTP 404" in done.stderr:
                raise NotFound(path)
            raise RuntimeError(f"gh api GET {path.split('?')[0]}: exit {done.returncode}")
        if not done.stdout or not done.stdout.strip():
            raise RuntimeError(f"gh api GET {path.split('?')[0]}: empty response")
        return json.loads(done.stdout)


class Reader:
    """What the ledger reads from GitHub. `transport.get(path)` -> parsed JSON; tests hand in a fake."""
    PER_PAGE = 100

    def __init__(self, transport, repo):
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
            raise ValueError("--repo must be owner/name")
        self.t, self.repo = transport, repo

    def _pages(self, path, key=None):
        out, page, sep = [], 1, "&" if "?" in path else "?"
        while True:
            got = self.t.get(f"repos/{self.repo}/{path}{sep}per_page={self.PER_PAGE}&page={page}")
            items = got.get(key) if key and isinstance(got, dict) else got
            if not isinstance(items, list):
                raise RuntimeError(f"GitHub gave no list for {path.split('?')[0]}")
            out.extend(items)
            if len(items) < self.PER_PAGE:
                return out
            page += 1

    def open_pulls(self):
        """-> (the open pull requests by number, how many were listed without one). A pull request opened or closed
        between two pages moves the others across the page's edge: only two equal reads in a row are believed."""
        last = None
        for _ in range(READS):
            listed = [p for p in self._pages("pulls?state=open&sort=created&direction=asc")
                      if _get(p, "state") != "closed"]
            now = {p["number"]: p for p in listed if type(_get(p, "number")) is int}
            if last is not None and now.keys() == last.keys():
                return [now[n] for n in sorted(now)], sum(type(_get(p, "number")) is not int for p in listed)
            last = now
        raise RuntimeError(f"the list of open pull requests did not settle in {READS} reads")

    def main_head(self):
        """GitHub's main: its commit id, from one GET of branches/main. -> the id; RuntimeError when it cannot say."""
        try:
            sha = _get(self.t.get(f"repos/{self.repo}/branches/main"), "commit", "sha")
        except Exception:
            sha = None
        if not isinstance(sha, str) or not HEX40.fullmatch(sha):
            raise RuntimeError("GitHub's main could not be read: the ledger names no main it did not read")
        return sha

    def pull(self, number):
        return self.t.get(f"repos/{self.repo}/pulls/{int(number)}")

    def comments(self, number):
        return self._pages(f"issues/{int(number)}/comments")

    def issue(self, number):
        try:
            return self.t.get(f"repos/{self.repo}/issues/{int(number)}")
        except NotFound:
            return None

    def check_runs(self, sha):
        return self._pages(f"commits/{_sha(sha)}/check-runs", key="check_runs")

    def statuses(self, sha):
        return self._pages(f"commits/{_sha(sha)}/statuses")


def _get(value, *names):
    """A nested field of GitHub's answer, or None where any part of the way is missing or no object."""
    for name in names:
        value = value.get(name) if isinstance(value, dict) else None
    return value


def _sha(sha):
    if not isinstance(sha, str) or not HEX40.fullmatch(sha):
        raise ValueError("not a commit or object id")
    return sha


class Git:
    """git over the clone's OBJECTS: each call runs in a new, empty repository whose object store is the clone's, with
    no setting of the person, the machine or the clone (see GIT'S SETTINGS above)."""

    def __init__(self, clone):
        self.clone, self._trees = clone, {}
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_NO_LAZY_FETCH="1",
                        GIT_NO_REPLACE_OBJECTS="1", GIT_TERMINAL_PROMPT="0", LC_ALL="C")
        self._empty = tempfile.TemporaryDirectory()
        try:
            self.plain = dict(self.env)  # for the clone's own answers: where its objects are, its origin/main
            objects = self.run("-C", clone, "rev-parse", "--path-format=absolute", "--git-path", "objects").stdout
            self.run("init", "-q", "--bare", "--template=", "--object-format=sha1", self._empty.name)
            self.env.update(GIT_DIR=self._empty.name, GIT_OBJECT_DIRECTORY=os.fsdecode(objects[:-1]))
        except BaseException:
            self._empty.cleanup()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        self._empty.cleanup()

    def run(self, *args, env=None, check=True):
        done = subprocess.run(["git", "-c", "core.commitGraph=false", *args], capture_output=True,
                              env=env or self.env, stdin=subprocess.DEVNULL)
        if check and done.returncode:
            raise Unsure(f"git could not read what it needs here (exit {done.returncode})")
        return done

    def commit(self, sha):
        return self.run("rev-parse", "--verify", "--quiet", "--end-of-options", f"{sha}^{{commit}}",
                        check=False).stdout.decode().strip() == sha

    def root(self, commit):
        return self.run("rev-parse", "--verify", "--end-of-options", f"{commit}^{{tree}}").stdout.decode().strip()

    def is_origin_main(self, sha):
        """Is `sha` the clone's refs/remotes/origin/main itself? An ancestor is a past main. (Nothing is fetched.)"""
        tip = self.run("-C", self.clone, "rev-parse", "--verify", "--quiet", "refs/remotes/origin/main^{commit}",
                       env=self.plain, check=False).stdout.decode().strip()
        return bool(HEX40.fullmatch(tip)) and sha == tip

    def merge_bases(self, a, b):
        done = self.run("merge-base", "--all", a, b, check=False)
        if done.returncode not in (0, 1) or done.stderr:
            raise Unsure("git could not read the history it shares with main")
        return done.stdout.decode().split()

    def own_commits(self, main, head):
        """[[commit, its parents...]] of the commits the head has and main has not."""
        return [line.split() for line in self.run("rev-list", "--parents", head, f"^{main}").stdout.decode().splitlines()]

    def show_entry(self, entry):
        return self.run("cat-file", "blob", entry.oid).stdout

    def show(self, commit, name, check=True):
        return self.run("cat-file", "blob", f"{commit}:{name}", check=check).stdout

    def tree(self, oid):
        """{name: Entry} of ONE tree object, read with ls-tree. The caller has judged its path no wall."""
        if oid not in self._trees:
            out = {}
            for rec in self.run("ls-tree", "-z", "--full-tree", oid).stdout.split(b"\0"):
                if rec:
                    meta, _, name = rec.partition(b"\t")
                    out[os.fsdecode(name)] = Entry(*meta.decode().split(" "))
            self._trees[oid] = out
        return self._trees[oid]


class Walls:
    """The repository's own judgment of a path, read from main: main's road/tier.py over main's road/path_map.toml,
    and the names PRODUCT_RULINGS.md gives."""

    def __init__(self, git, main):
        with tempfile.TemporaryDirectory() as folder:
            def load(name):
                module = types.ModuleType("codex_ledger_main_" + name)
                module.__file__ = os.path.join(folder, name + ".py")
                exec(compile(git.show(main, f"road/{name}.py"), f"main:road/{name}.py", "exec"), module.__dict__)
                return module

            def write(name, check=True):
                with open(os.path.join(folder, name), "wb") as fh:
                    fh.write(git.show(main, "road/" + name, check=check))
                return fh.name
            self.tier, self.attack = load("tier"), load("attack_status")
            self.map = self.tier.load_map(write("path_map.toml"))
            self.reviewer = self.attack.identity(write("attack_identity.toml", check=False))
        self.ruled = ruled_names(git.show(main, "PRODUCT_RULINGS.md").decode("utf-8", "replace"))
        self._judged, self.read_by = {}, []  # read_by: (pin, folders and files it builds, modules, quoted names)
        self.read_by = [
            (pin,
             tuple(q.casefold() for q in parts),
             tuple(q.casefold() for q in strings),
             frozenset(q.casefold() for q in modules),
             frozenset(q.casefold() for q in names))
            for pin, text in self.word_pins(git, git.root(main))
            for parts, strings, modules, names in (pin_reads(text),)
        ]
        self._judged = {}  # judged again now that the pins are known
        approval = re.search(rb'^CONTEXT = "([^"\n]+)"$', git.show(main, "road/approval_status.py", check=False), re.M)
        self.verdicts = {self.attack.CONTEXT, approval.group(1).decode() if approval else None}

    def judge(self, p):
        """-> (walled, protected reason or None). Walled: the founder's own, or a name the road cannot judge."""
        if p not in self._judged:
            try:
                klass, _rule, needs = self.tier.measure(p, self.map)
            except self.tier.PortableNameError:
                self._judged[p] = (True, "a name the road cannot judge")
            else:
                if klass == "WALL-FOUNDER":
                    self._judged[p] = (True, "WALL-FOUNDER")
                elif (klass.startswith(("WALL-", "FLOOR")) or self.tier.walled(klass)
                      or "founder" in needs or "approval" in needs):
                    self._judged[p] = (False, klass)
                elif self.pin_of(p):
                    self._judged[p] = (False, "read by a word pin ({}: {})".format(*self.pin_of(p)))
                else:
                    name = next((n for n in self.ruled if (p.casefold() + "/").endswith("/" + n.casefold() + "/")
                                 or p.casefold() == n.casefold()), None)
                    self._judged[p] = (False, f"named by PRODUCT_RULINGS.md ({name})" if name else None)
        return self._judged[p]

    def word_pins(self, git, root):
        """[(path, text)] of main's word pins: the Python files main's map classes WALL-WORDS, found by each such
        rule from the folder its glob fixes (the whole tree when it fixes none); walled folders are not opened."""
        found = set()
        for rule in self.map["rules"]:
            if rule["class"] != "WALL-WORDS":
                continue
            segs = rule["glob"].split("/")
            fixed = [seg for seg in itertools.takewhile(lambda seg: not set(seg) & set("*?["), segs)]
            if len(fixed) == len(segs):
                found.add(rule["glob"])
                continue
            tree = root
            for i, seg in enumerate(fixed):
                e = None if self.walled("/".join(fixed[:i + 1]), folder=True) else git.tree(tree).get(seg)
                tree = e.oid if e and e.type == "tree" else None
                if tree is None:
                    break
            found |= set(files_in(git, self, tree, "".join(f + "/" for f in fixed))) if tree else set()
        pins = sorted(p for p in found if p.endswith(".py") and self.judge(p)[1] == "WALL-WORDS")
        return [(p, git.show_entry(entry_at(git, self, root, p)).decode("utf-8", "replace")) for p in pins
                if entry_at(git, self, root, p) is not None]

    def pin_of(self, p):
        """(the first word pin that reads path `p`, in which of SPELLINGS), or None."""
        p_cf = p.casefold()
        name_cf, whole_cf = p_cf.rsplit("/", 1)[-1], "/" + p_cf + "/"
        for pin, parts, strings, modules, names in self.read_by:
            for spelling, hit in zip(SPELLINGS, (any("/" + q + "/" in whole_cf for q in parts),
                                                 any("/" + q + "/" in whole_cf for q in strings),
                                                 p_cf in modules, name_cf in names)):
                if hit:
                    return pin, spelling
        return None

    def free(self, p):
        """May a retirement touch `p` off the docket? Only a path of a class in FREE (none: the founder's to widen)
        that nothing above protects."""
        try:
            return self.tier.classify(p, self.map)[0] in FREE and not self.judge(p)[1]
        except self.tier.PortableNameError:
            return False

    def walled(self, p, folder=False):
        """A file (or link, or submodule) at `p` is walled when main's map gives it to the founder. A FOLDER at `p`
        is walled when what it holds is his: the map's word for a neutral name inside it (a folder named like one of
        his files is not his; `measure` of the bare name answers for a file standing there)."""
        return self.judge(p + "/" + PROBE if folder else p)[0]


def pin_reads(text):
    """What a word pin's text reads, in the four SPELLINGS: (paths built from string parts, paths written as one
    string, the module files it imports, file names in quotes). Read as text, never run."""
    places = {"/".join(re.findall(r"[\"']([^\"'\n/]+)[\"']", chain))
              for chain in re.findall(r"(?:/\s*(?:\"[^\"\n/]+\"|'[^'\n/]+')\s*)+", text)}
    dotted = set()
    try:
        tree = ast.parse(text)
    except SyntaxError:
        for line in re.findall(r"^\s*import\s+([^\n#]+)", text, re.M):
            for part in line.split(","):
                mod = re.sub(r"\bas\s+\w+", "", part).strip()
                if re.fullmatch(r"[\w.]+", mod):
                    dotted.add(mod)
        for base, names in re.findall(r"^\s*from\s+([\w.]+)\s+import\s+(\([^)]*\)|[^\n#]*)", text, re.M):
            cleaned = "\n".join(re.sub(r"#.*", "", row) for row in names.strip("()").splitlines())
            cleaned = re.sub(r"\bas\s+\w+", "", cleaned)
            dotted |= {base} | {f"{base}.{n.split()[0]}" for n in cleaned.split(",") if n.strip() and n.split()[0] != "*"}
    else:
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name:
                        dotted.add(alias.name)
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                dotted.add(node.module)
                for alias in node.names:
                    if alias.name and alias.name != "*":
                        dotted.add(f"{node.module}.{alias.name}")
    # an import reads one module: its file, or its package's __init__.py; never the package's other files
    modules = {m.replace(".", "/") + end for m in dotted for end in (".py", "/__init__.py")}
    names = set(re.findall(r"[\"']([\w.-]+\.[A-Za-z]{1,5})[\"']", text))
    strings = set(re.findall(r"[\"']([\w.-]+(?:/[\w.-]+)+)[\"']", text))  # `"a/b.md"`, joined to any root
    return {p for p in places if p}, strings, modules, names


def files_in(git, walls, tree, prefix):
    """The paths of the files under one tree, walled folders and files left out (and never opened)."""
    for name, e in git.tree(tree).items():
        p = prefix + name
        if e.type == "tree":
            if not walls.walled(p, folder=True):
                yield from files_in(git, walls, e.oid, p + "/")
        elif not walls.walled(p):
            yield p


def ruled_names(text):
    """The files PRODUCT_RULINGS.md names: every test on a `kept by` line, and every path in backticks with an
    extension (a line range or `::` part cut off)."""
    names = set()
    for line in text.splitlines():
        if re.match(r"\s*kept by\b", line, re.IGNORECASE):
            names.update(re.findall(r"[\w.-]+\.(?:py|tsx?|jsx?|mjs)\b", line))
    for token in re.findall(r"`([^`\s]+)`", text):
        token = re.split(r"::|:\d", token)[0].strip("/")
        if re.fullmatch(r"[\w./-]+\.[A-Za-z]{1,5}", token) and ".." not in token:
            names.add(token)
    return sorted(names)


def tree_diff(git, walls, a, b, prefix=""):
    """-> ({path: (old, new)}, walled places) between two trees (None: an empty one), a rename as a delete and an
    add. A walled place is a file or the top of a folder: it is held when its two entries differ, never opened."""
    changes, walled = {}, set()
    ta, tb = git.tree(a) if a else {}, git.tree(b) if b else {}
    for name in sorted(set(ta) | set(tb)):
        ea, eb = ta.get(name), tb.get(name)
        if ea == eb:
            continue
        p = prefix + name
        a_tree, b_tree = bool(ea and ea.type == "tree"), bool(eb and eb.type == "tree")
        if (((a_tree or b_tree) and walls.walled(p, folder=True))
                or (((ea and not a_tree) or (eb and not b_tree)) and walls.walled(p))):
            walled.add(p)
            continue
        if a_tree or b_tree:
            sub, hidden = tree_diff(git, walls, ea.oid if a_tree else None, eb.oid if b_tree else None, p + "/")
            changes.update(sub)
            walled |= hidden
        old, new = None if a_tree else ea, None if b_tree else eb
        if old != new:
            changes[p] = (old, new)
    return changes, walled


def entry_at(git, walls, root, p):
    """The entry at path `p` (None: no file there, a folder included); each folder is judged before it is opened."""
    segs, cur = p.split("/"), root
    for i, seg in enumerate(segs[:-1]):
        if walls.walled("/".join(segs[:i + 1]), folder=True):
            raise Unsure("a walled folder is on the way to one of its paths")
        e = git.tree(cur).get(seg)
        if not e or e.type != "tree":
            return None
        cur = e.oid
    e = git.tree(cur).get(segs[-1])
    return e if e and e.type != "tree" else None


def _names(paths):
    paths = list(paths)
    return ", ".join(paths[:SHOWN]) + (f" and {len(paths) - SHOWN} more" if len(paths) > SHOWN else "")


def touched(git, walls, main, head, bases):
    """-> ({path: (starts, ends)}, walled places): THE RULE OF "ON MAIN" above says which paths and what they are."""
    paths, walled = {}, set()
    steps = [([base], head, False) for base in bases]
    steps += [(parents, commit, True) for commit, *parents in git.own_commits(main, head)]
    for parents, commit, own in steps:
        diffs = [tree_diff(git, walls, git.root(parent) if parent else None, git.root(commit))
                 for parent in parents or [None]]
        walled |= set.intersection(*(hidden for _changes, hidden in diffs))
        for p in set.intersection(*(set(changes) for changes, _hidden in diffs)):
            starts, ends = paths.setdefault(p, (set(), set()))
            starts.update(changes[p][0] for changes, _hidden in diffs)
            if own:
                ends.add(diffs[0][0][p][1])
    return paths, walled


def unproven(on_main, on_head, starts, ends):
    """Why this path is not proven on main, or None when it is."""
    if on_main != on_head:
        if on_main in starts:
            return "main still holds what the change started from"
        if on_main is None:
            return "absent on main"
        if on_head is None:
            return "removed by the pull request, still on main"
        return "main holds other bytes or another mode: landed and changed since, or never landed"
    if on_main in starts:
        return "main holds what the change started from: its own commits undo each other, or main went back"
    if on_main not in ends:
        return "none of its own commits wrote what main holds"
    return None


def prove(git, walls, main, head):
    """-> dict(proven, evidence, paths, gone, walled, bases); Unsure when it cannot be judged here."""
    if not git.commit(head):
        raise Unsure("its head commit is not in the clone")
    bases = git.merge_bases(main, head)
    if not bases:
        raise Unsure("no merge base with main")
    paths, walled = touched(git, walls, main, head, bases)
    out = dict(proven=False, paths=sorted(paths), gone=False, walled=len(walled), bases=sorted(bases))
    if walled:
        return dict(out, evidence=[f"it changes {len(walled)} walled path(s): not read, fetched or named here"])
    if not paths:
        return dict(out, evidence=["it has no change of its own to prove on main"])
    at = {p: entry_at(git, walls, git.root(main), p) for p in paths}
    out["gone"] = all(at[p] is None and None not in paths[p][0] for p in paths)
    short = [(p, unproven(at[p], entry_at(git, walls, git.root(head), p), *paths[p])) for p in sorted(paths)]
    short = [f"{p} ({why})" for p, why in short if why]
    if short:
        return dict(out, evidence=[f"{len(short)} of {len(paths)} changed path(s) not proven on main: {_names(short)}"])
    return dict(out, proven=True, evidence=[f"main holds the head's own entry (bytes and mode) at all {len(paths)} "
                                            "changed path(s), each written by its own commits"])


def carried(repo, text):
    """The numbers `text` says its pull request carries: see "in flight" above."""
    ref = re.compile(LINK + rf"(?:(?<![\w/&])#|https://github\.com/{re.escape(repo)}/(?:pull|issues)/)(\d{{1,7}})(?!\d)",
                     re.IGNORECASE)
    found = set()
    for clause in re.split(r"[\r\n]+|(?<=[.;!?])\s+", re.sub(r"\[([^\]\n]{0,300})\]\([^)\n]{0,300}\)", r"\1", text)):
        block = BLOCK.search(clause)
        for word in () if clause.lstrip().startswith(">") else WORD.finditer(clause):
            if block and block.start() < word.start():
                break
            named = ref.match(clause, word.end())
            while named:
                found.add(int(named.group(1)))
                named = ref.match(clause, named.end())
    return found


def named_issues(repo, number, text):
    found = {int(n) for n in re.findall(r"(?<![\w/&])#(\d{1,7})(?!\d)", text or "")}
    found |= {int(n) for n in re.findall(rf"github\.com/{re.escape(repo)}/(?:issues|pull)/(\d{{1,7}})(?!\d)",
                                         text or "", re.IGNORECASE)}
    return sorted(found - {number})


def ci_state(walls, sha, runs, statuses):
    """-> (CI: green|red|pending|none, the attack status that counts on this commit: its state or none). The
    attack's and the approval's statuses are verdicts, not CI."""
    verdict = walls.attack.newest(statuses, walls.reviewer, sha)
    newest = {}
    for s in statuses:  # GitHub lists them newest first
        newest.setdefault(_get(s, "context"), _get(s, "state"))
    states = [state for context, state in newest.items() if context not in walls.verdicts]
    for r in runs:
        done = _get(r, "status") == "completed"
        states.append("pending" if not done else "success" if _get(r, "conclusion") in ("success", "neutral", "skipped")
                      else "failure")
    ci = ("none" if not states else "red" if {"failure", "error"} & set(states) else
          "green" if set(states) == {"success"} else "pending")
    return ci, str(_get(verdict, "state") or "none")


def _when(text):
    """A plain ISO time with its zone: nothing else is taken (it is printed as it is)."""
    if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:Z|[+-]\d\d:\d\d)", str(text), re.ASCII):
        raise ValueError("a time must read like 2026-12-01T12:00:00Z")
    return datetime.datetime.fromisoformat(str(text).replace("Z", "+00:00"))


def _age(read, text):
    try:
        return (read - _when(text)).days
    except ValueError:
        return None


def _attempt(call, *args):
    """-> (the answer, True), or (None, False) where the call failed: its words are not kept (they may hold a path)."""
    try:
        return call(*args), True
    except Exception:
        return None, False


def _watched(p):
    """What the ledger read of a pull request and judged it by: a change in any of it is another pull request."""
    return [_get(p, *names) for names in (("number",), ("title",), ("body",), ("draft",), ("head", "ref"),
                                          ("head", "sha"), ("base", "ref"), ("created_at",))]


def _codex(p):
    ref = _get(p, "head", "ref")
    return not isinstance(ref, str) or ref.startswith(PREFIX)


class Ledger:
    """What was read of GitHub once, and the row of each pull request. No row changes what another reads."""

    def __init__(self, reader, git, main, read, pulls, pool):
        self.reader, self.git, self.main, self.read, self.pulls = reader, git, main, read, pulls
        self.walls = Walls(git, main)
        self.not_read, self._kept, self.named = set(), {}, {}
        for p, (comments, ok) in zip(pulls, pool.map(lambda p: _attempt(reader.comments, p["number"]), pulls)):
            if not ok:
                self.not_read.add(f"the comments of #{p['number']}")
            texts = [("body", _get(p, "body"))] + sorted((f"comment {_get(c, 'id')}", str(_get(c, "body") or ""))
                                                         for c in comments or [])
            self.named[p["number"]] = where = {}
            for source, text in texts:
                for n in carried(reader.repo, text) if isinstance(text, str) else ():
                    where.setdefault(n, source)
        self.comments_missing = bool(self.not_read)

    def once(self, what, call, *args):
        """One answer for the whole ledger; a failed one is None, and said."""
        if what not in self._kept:
            self._kept[what], ok = _attempt(call, *args)
            if not ok:
                self.not_read.add(what)
        return self._kept[what]

    def successors(self, n):
        """-> (the open successors, by number; what to say of the retired pull requests that name it)"""
        found, said = [], []
        for s in self.pulls:
            k, where = s["number"], self.named[s["number"]].get(n)
            if k == n or where is None:
                continue
            if _codex(s):
                said.append(f"named by #{k}, itself a retired Codex pull request: no successor")
                continue
            what = f"the second reading of #{k}"
            s = self.once(what, self.reader.pull, k)
            if not isinstance(s, dict) or not isinstance(_get(s, "state"), str):
                self.not_read.add(what)
                continue
            if s["state"] != "open":
                continue
            ref = _get(s, "head", "ref")
            if _codex(s) or not ref:
                if isinstance(ref, str) and ref.startswith(PREFIX):
                    if where != "body" or n in carried(self.reader.repo, str(_get(s, "body") or "")):
                        said.append(f"named by #{k}, itself a retired Codex pull request: no successor")
                else:
                    self.not_read.add(what)
                continue
            if where == "body" and n not in carried(self.reader.repo, str(_get(s, "body") or "")):
                continue
            sha = _get(s, "head", "sha")
            ci, attack = self.once(f"the checks of #{k}", lambda: ci_state(
                self.walls, sha, self.reader.check_runs(sha), self.reader.statuses(sha))) or ("unknown", "unknown")
            found.append(dict(number=k, state="open", draft=bool(_get(s, "draft")), ci=ci, attack=attack,
                              named_in=where, head_ref=ref))
        return found, said

    def retire(self, n, title, body, gone, paths):
        reasons = []
        if THROWAWAY.search(title):
            reasons.append(f"the title says {THROWAWAY.search(title).group(0).strip(' [(:').lower()}")
        if not paths:
            reasons.append("it has no change of its own: nothing to carry")
        if gone:
            reasons.append(f"every path it changes is gone from main: {_names(paths)}")
        named = [(k, self.once(f"issue #{k}", self.reader.issue, k))
                 for k in named_issues(self.reader.repo, n, title + "\n" + body)]
        named = [(k, i) for k, i in named if not isinstance(i, dict) or "pull_request" not in i]
        if named and all(_get(i, "state") == "closed" for _k, i in named):
            reasons.append("every issue it names is closed: " + ", ".join(f"#{k}" for k, _i in named))
        return reasons

    def judge(self, p):
        """-> the parts of the row that a proof needs."""
        n, title, body = p["number"], str(_get(p, "title") or ""), str(_get(p, "body") or "")
        if not (isinstance(_get(p, "head", "ref"), str) and HEX40.fullmatch(str(_get(p, "head", "sha")))):
            raise Unsure("GitHub gave no head for it")
        proof = prove(self.git, self.walls, self.main, p["head"]["sha"])
        docket = Counter(why for why in (self.walls.judge(path)[1] for path in proof["paths"]) if why)
        if proof["walled"]:
            docket["the founder's own paths (not named)"] = proof["walled"]
        found, said = ([], []) if proof["walled"] else self.successors(n)
        retire = [] if proof["walled"] else self.retire(n, title, body, proof["gone"], proof["paths"])
        journey = any("journey" in text.lower() for text in (title, p["head"]["ref"], *proof["paths"]))
        if retire and journey and not proof["proven"] and not found:
            said.append(f"journey work is never proposed for retirement (its ground: {retire[0]})")
            retire = []
        fate = ("not checkable here" if proof["walled"] else "on main" if proof["proven"] else
                "in flight" if found else "retire (proposed)" if retire else "needs a successor")
        if fate == "retire (proposed)" and (not proof["paths"] or not all(self.walls.free(path) for path in proof["paths"])):
            docket["a proposed retirement: every one is his to see"] = 1
        if self.comments_missing and fate in ("retire (proposed)", "needs a successor"):
            said.append("a successor may be missing: not everything was read")
        return dict(fate=fate, evidence=proof["evidence"] + said, successors=found, retire_reasons=retire,
                    docket=bool(docket), docket_reasons=[f"{k} ({v})" for k, v in sorted(docket.items())],
                    journey=journey,
                    changed_paths=len(proof["paths"]), walled_paths=proof["walled"], merge_bases=proof["bases"])

    def unsure(self, p, why):
        """The row of a pull request that cannot be judged here: from the list alone."""
        title, ref = str(_get(p, "title") or ""), str(_get(p, "head", "ref") or "")
        return dict(number=p["number"], title=title, head_ref=ref, base_ref=str(_get(p, "base", "ref") or ""),
                    head_sha=_get(p, "head", "sha"), draft=bool(_get(p, "draft")), mergeable="unknown",
                    mergeable_state="unknown", age_days=_age(self.read, _get(p, "created_at")),
                    fate="not checkable here", evidence=[why], successors=[], retire_reasons=[], docket=True,
                    docket_reasons=[f"{UNREAD} (1)"], journey="journey" in (title + " " + ref).lower(),
                    changed_paths=None, walled_paths=0, merge_bases=[])

    def row(self, p):
        try:
            return {**self.unsure(p, ""), **self.judge(p)}
        except Unsure as e:
            return self.unsure(p, str(e))
        except Exception as e:  # its kind only: its words may hold a path
            return self.unsure(p, f"it could not be judged here ({type(e).__name__})")

    def settle(self, p, row, last):
        """The row, unless the last answer for its pull request is missing or is not what was judged."""
        try:
            return {**row, **same(p, last)}
        except Unsure as e:
            return self.unsure(p, str(e))


def same(p, answer):
    """GitHub's word on merging, from an (answer, whether it came) that is still the pull request `p` as listed."""
    now, came = answer
    if not came:
        raise Unsure("GitHub did not answer for it")
    if _get(now, "state") != "open" or _watched(now) != _watched(p):
        raise Unsure(MOVED)
    return dict(mergeable={True: "yes", False: "no"}.get(_get(now, "mergeable"), "unknown"),
                mergeable_state=str(_get(now, "mergeable_state") or "unknown"))


def build(reader, git, main, read_at, workers=8):
    """The ledger as data: the public computation, for any reader and any clone."""
    read = _when(read_at)
    if not HEX40.fullmatch(main or "") or not git.commit(main):
        raise ValueError("--main must be a full commit id present in the clone")
    if reader.main_head() != main:
        raise ValueError("--main must be GitHub's main, read now: the ledger holds only for the main it names")
    if not git.is_origin_main(main):
        raise ValueError("--main must be the clone's own origin/main, not an ancestor of it: a past main proves "
                         "nothing of main now")
    pulls, nameless = reader.open_pulls()
    codex = [p for p in pulls if _codex(p)]
    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        def ask():
            return list(pool.map(lambda p: _attempt(reader.pull, p["number"]), codex))
        first = ask()  # it sets GitHub to work on `mergeable`; the last answer is the one compared and kept
        ledger = Ledger(reader, git, main, read, pulls, pool)
        rows = [ledger.row(p) for p in codex]
        rows = [ledger.settle(p, row, answer) for p, row, answer in zip(codex, rows, ask())]
    if reader.main_head() != main:
        raise RuntimeError("GitHub's main moved while the ledger was read: run the tool again")
    if nameless:
        ledger.not_read.add(f"{nameless} listed pull request(s) without a number")
    rows.sort(key=lambda r: (ORDER[r["fate"]], not r["journey"], r["number"]))
    return dict(repo=reader.repo, main=main, read_at=read_at, total=len(rows),
                counts={f: sum(r["fate"] == f for r in rows) for f in FATES},
                docket=sum(r["docket"] for r in rows), pin_reading=PIN_READING, not_read=sorted(ledger.not_read),
                holds_for=f"It holds only for main {main}, GitHub's main at the start and the end of this run, read at "
                          f"{read_at}: a later main may hold more or less.",
                rows=rows)


_SAFE = frozenset(string.ascii_letters + string.digits + " ,.-/'();=?%+")


def md(text, limit=300):
    """An author's text as one Markdown table cell's plain words: every character that Markdown, HTML or an
    autolink could read is written as a numeric entity; a control, format or separator character is shown by its
    code point; a `.` after `www` is an entity too (GitHub links `www.` names)."""
    s, out = str(text), []
    for i, ch in enumerate(s[:limit]):
        cat = unicodedata.category(ch)
        if ch == "." and s[max(0, i - 3):i].lower() == "www":
            out.append("&#46;")
        elif ch == "-" and s[max(0, i - 2):i].lower() == "gh":  # GitHub links GH-123
            out.append("&#45;")
        elif ch in _SAFE or (ord(ch) > 127 and cat[0] in "LN"):
            out.append(ch)
        elif cat[0] in "CZ" or cat[0] == "M":
            out.append(f"&#91;U+{ord(ch):04X}&#93;")
        else:
            out.append(f"&#{ord(ch)};")
    return "".join(out) + ("&#8230;" if len(s) > limit else "")


def render_md(ledger):
    c = ledger["counts"]
    lines = [
        "# Codex pull requests: one fate each",
        "",
        f"Generated by `tools/codex_ledger.py` from main `{ledger['main']}`, read at `{ledger['read_at']}`. "
        "Generated: run the tool again rather than editing it. Fates are proposals for review; the tool closes "
        "nothing.",
        "",
        "Counts: " + ", ".join(f"{f} {c[f]}" for f in FATES) + f"; total {ledger['total']}. "
        f"Docket: {ledger['docket']}. {md(ledger['pin_reading'], 2000)}",
        "",
        md(ledger["holds_for"], 2000),
        *(["", f"Not read: {md('; '.join(ledger['not_read']), 2000)}."] if ledger["not_read"] else []),
        "",
        "| PR | title | fate | evidence | successor | draft | mergeable | age (days) | docket |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in ledger["rows"]:
        evidence = "; ".join(r["evidence"] + [f"retire: {x}" for x in r["retire_reasons"]]
                             + (["journey work"] if r["journey"] else []))
        succ = "; ".join(f"#{s['number']} open{' draft' if s['draft'] else ''}, CI {s['ci']}, attack {s['attack']}"
                         for s in r["successors"]) or "none"
        lines.append("| " + " | ".join([
            f"#{int(r['number'])}", md(r["title"], 120), md(r["fate"]), md(evidence, 600), md(succ),
            "draft" if r["draft"] else "ready", md(r["mergeable"]), md("unknown" if r["age_days"] is None else r["age_days"]),
            md("yes: " + "; ".join(r["docket_reasons"]) if r["docket"] else "no")]) + " |")
    lines += ["", f"## Docket ({ledger['docket']})", ""]
    lines += [f"- #{int(r['number'])} ({md(r['fate'])}): {md('; '.join(r['docket_reasons']))}"
              for r in ledger["rows"] if r["docket"]] or ["- none"]
    return "\n".join(lines) + "\n"


def main(argv=None, transport=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--clone", required=True)
    ap.add_argument("--main", required=True, help="main's full commit id")
    ap.add_argument("--read-at", required=True, help="the read time, ISO 8601 with its zone")
    ap.add_argument("--out-md", required=True)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--repo", default="librationhq/platform")
    ap.add_argument("--gh", default="gh")
    a = ap.parse_args(argv)
    reader = Reader(transport or GhTransport(a.gh), a.repo)
    with Git(os.path.abspath(a.clone)) as git:
        ledger = build(reader, git, a.main, a.read_at)
    with open(a.out_json, "w", encoding="utf-8") as fh:
        json.dump(ledger, fh, indent=2, ensure_ascii=True)
        fh.write("\n")
    with open(a.out_md, "w", encoding="utf-8") as fh:
        fh.write(render_md(ledger))
    print(json.dumps({"total": ledger["total"], "counts": ledger["counts"], "docket": ledger["docket"],
                      "main": ledger["main"], "read_at": ledger["read_at"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
