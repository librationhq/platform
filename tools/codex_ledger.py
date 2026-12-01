#!/usr/bin/env python3
"""tools/codex_ledger.py: one proposed fate for each open pull request of the retired Codex sessions.

    python3 tools/codex_ledger.py --clone DIR --main SHA --read-at 2026-12-01T12:00:00Z \\
        --out-md ledger.md --out-json ledger.json [--fetch] [--gh gh] [--repo librationhq/platform]

The founder's decision of 1 December 2026: "A reviewed script gives every Codex pull request one fate." This is
that script's reporter. It READS: it closes nothing, posts nothing, and asks GitHub only with GET. It writes the
two files named, and, with --fetch only, objects into the clone: a pull request's head (`git fetch origin
refs/pull/<n>/head`) and a missing blob of a path that is no wall, read through the API and kept only when
`git hash-object` gives its id.

THE PULL REQUESTS: every OPEN pull request whose head branch starts with `codex/`, read page by page until a page
comes back short (more than 100 are never dropped).

THE FATES (one each; the first that holds):
  not checkable here  the change touches a path the map classes as the founder's own (WALL-FOUNDER: his sheets, his
                      lanes, dossiers, answer files, `.env*`), in any letter case; or what proof needs is not here.
                      Such a path is never read, fetched or named: its tree is not opened, it is only counted.
  on main             every changed line is proven present on main. The diff is the one from the merge base of main
                      and the head to the head, over every path that is no wall, renames read as a delete and an add.
                      A path is proven when main holds the head's own entry (same blob, same mode; a deleted path
                      absent), or when the path's part of the diff, reversed, applies to main (`git apply --cached
                      --reverse --check` on an index of main's entries) and main's mode is the head's. Each path's
                      part of the reversed diff applies alone to its own file, so the whole reversed diff applies
                      exactly when every part does. A diff with no path is nothing to carry: on main.
  in flight           an OPEN pull request (any lane) names it, in its body or a comment, in one clause with one of:
                      supersedes, carries, replaces, closes, successor, folds (any form of the word). A successor
                      that merged is no proof of anything: only the pull request's own diff proves "on main".
  retire (proposed)   the title says throwaway or fixture; or every path it changes existed at the merge base and is
                      gone from main; or it names issues and every one is closed. Proposed only, with its evidence.
  needs a successor   everything else; journey work is listed first.

THE DOCKET FLAG (on top of any fate): the change touches a path the repository treats as protected, read from main
and never listed here: a class of `road/path_map.toml` that is a wall (WALL-*), a floor (FLOOR-*, FLOOR) or asks for
the founder or an approver (main's `road/tier.py` judges each path, letter case and Unicode folding included); a file
`PRODUCT_RULINGS.md` names (a `kept by` test or a path in backticks, matched by its trailing name); or a path the
tool could not read (a wall applies when unsure).

MERGEABLE: GitHub's own answer; it computes it on a first read and says null meanwhile, so a pull request still
unknown after the proofs is asked once more (no waiting, no loop): "unknown" stays when GitHub still has none.

OUTPUT: a Markdown ledger and a JSON file holding the same rows, with counts per fate and the docket count,
stamped with main's commit and the read time passed in (the logic never reads the wall clock). Titles, bodies,
branch and path names are an author's text: in the Markdown each is escaped character by character, in the JSON it
is data; none is executed or followed.

Standard library only; Python 3.12 or later. Every git call runs with GIT_NO_LAZY_FETCH=1."""
import argparse, base64, concurrent.futures, datetime, json, os, re, subprocess, sys, tempfile, types, unicodedata
from collections import Counter, namedtuple

FATES = ("on main", "in flight", "needs a successor", "retire (proposed)", "not checkable here")
ORDER = {f: i for i, f in enumerate(("not checkable here", "on main", "in flight", "retire (proposed)",
                                     "needs a successor"))}
PREFIX = "codex/"
KEYWORD = re.compile(r"\b(?:supersed\w*|carr(?:y|ies|ied|ying)|replac\w*|clos(?:e|es|ed|ing)|successors?|"
                     r"folds?|folded|folding)\b", re.IGNORECASE)
THROWAWAY = re.compile(r"\b(?:throw[\s-]?away|fixtures?)\b", re.IGNORECASE)
HEX40 = re.compile(r"[0-9a-f]{40}")
SHOWN = 5  # paths named in one evidence line
PROBE = "codex-ledger-probe"  # a neutral name, matched by no rule of its own: what a folder holds, as the map reads it
Entry = namedtuple("Entry", "mode type oid")
Change = namedtuple("Change", "path old new")  # old, new: Entry or None (absent)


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
        return json.loads(done.stdout or b"null")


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
        return [p for p in self._pages("pulls?state=open") if p.get("state") == "open"]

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

    def blob(self, sha):
        got = self.t.get(f"repos/{self.repo}/git/blobs/{_sha(sha)}")
        if not isinstance(got, dict) or got.get("encoding") != "base64":
            raise RuntimeError("GitHub gave no base64 blob")
        return base64.b64decode(got.get("content") or "")


def _sha(sha):
    if not isinstance(sha, str) or not HEX40.fullmatch(sha):
        raise ValueError("not a commit or object id")
    return sha


class Git:
    """git in the clone, never fetching lazily, pathspecs literal, no user diff settings that change a patch."""

    def __init__(self, clone):
        self.clone = clone
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0", GIT_LITERAL_PATHSPECS="1", LC_ALL="C")
        self.env, self._trees = env, {}

    def run(self, *args, data=None, env=None, check=True):
        done = subprocess.run(["git", "-C", self.clone, *args], input=data, capture_output=True,
                              env={**self.env, **(env or {})})
        if check and done.returncode:
            raise RuntimeError(f"git {args[0]} failed (exit {done.returncode})")
        return done

    def commit(self, sha):
        done = self.run("rev-parse", "--verify", "--quiet", "--end-of-options", f"{sha}^{{commit}}", check=False)
        return done.stdout.decode().strip() if done.returncode == 0 else None

    def root(self, commit):
        return self.run("rev-parse", "--verify", "--end-of-options", f"{commit}^{{tree}}").stdout.decode().strip()

    def merge_base(self, a, b):
        done = self.run("merge-base", a, b, check=False)
        return done.stdout.decode().strip() if done.returncode == 0 else None

    def show(self, commit, name):
        return self.run("cat-file", "blob", f"{commit}:{name}").stdout

    def tree(self, oid):
        """{name: Entry} of ONE tree object, read with ls-tree. The caller has judged its path no wall."""
        if oid not in self._trees:
            out = {}
            for rec in self.run("ls-tree", "-z", "--full-tree", oid).stdout.split(b"\0"):
                if rec:
                    meta, _, name = rec.partition(b"\t")
                    mode, kind, obj = meta.decode().split(" ")
                    out[os.fsdecode(name)] = Entry(mode, kind, obj)
            self._trees[oid] = out
        return self._trees[oid]

    def missing(self, oids):
        if not oids:
            return set()
        done = self.run("cat-file", "--batch-check", data="".join(o + "\n" for o in oids).encode())
        return {line.split(" ")[0] for line in done.stdout.decode().splitlines() if line.endswith(" missing")}

    def hash_blob(self, data, write=False):
        args = ["hash-object", "-t", "blob", "--no-filters", "--stdin"] + (["-w"] if write else [])
        return self.run(*args, data=data).stdout.decode().strip()


class Walls:
    """The repository's own judgment of a path, read from main: main's road/tier.py over main's road/path_map.toml,
    and the names PRODUCT_RULINGS.md gives."""

    def __init__(self, git, main):
        tier = types.ModuleType("codex_ledger_main_tier")
        with tempfile.TemporaryDirectory() as folder:
            tier.__file__ = os.path.join(folder, "tier.py")
            exec(compile(git.show(main, "road/tier.py"), "main:road/tier.py", "exec"), tier.__dict__)
            with open(os.path.join(folder, "path_map.toml"), "wb") as fh:
                fh.write(git.show(main, "road/path_map.toml"))
            self.map = tier.load_map(fh.name)
        self.tier = tier
        self.ruled = ruled_names(git.show(main, "PRODUCT_RULINGS.md").decode("utf-8", "replace"))
        context = re.search(rb'^CONTEXT = "([^"\n]+)"$', git.show(main, "road/attack_status.py"), re.MULTILINE)
        if not context:
            raise RuntimeError("main's road/attack_status.py names no CONTEXT")
        self.attack_context = context.group(1).decode()
        approval = git.run("cat-file", "blob", f"{main}:road/approval_status.py", check=False).stdout
        context = re.search(rb'^CONTEXT = "([^"\n]+)"$', approval, re.MULTILINE)
        self.approval_context = context.group(1).decode() if context else None
        self._judged = {}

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
                else:
                    name = next((n for n in self.ruled if p == n or p.endswith("/" + n)), None)
                    self._judged[p] = (False, f"named by PRODUCT_RULINGS.md ({name})" if name else None)
        return self._judged[p]

    def walled(self, p, folder=False):
        """A file (or link, or submodule) at `p` is walled when main's map gives it to the founder. A FOLDER at `p`
        is walled when what it holds is his: the map's word for a neutral name inside it (a folder named like one of
        his files is not his; `measure` of the bare name answers for a file standing there)."""
        return self.judge(p + "/" + PROBE if folder else p)[0]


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
    """-> ([Change], walled count) between two trees, as `git diff --no-renames` pairs them. A node whose path is
    walled is counted when its two entries differ and is never opened."""
    changes, walled = [], 0
    ta, tb = git.tree(a) if a else {}, git.tree(b) if b else {}
    for name in sorted(set(ta) | set(tb)):
        ea, eb = ta.get(name), tb.get(name)
        if ea == eb:
            continue
        p = prefix + name
        a_tree, b_tree = bool(ea and ea.type == "tree"), bool(eb and eb.type == "tree")
        if (((a_tree or b_tree) and walls.walled(p, folder=True))
                or (((ea and not a_tree) or (eb and not b_tree)) and walls.walled(p))):
            walled += 1
            continue
        if a_tree or b_tree:
            sub, w = tree_diff(git, walls, ea.oid if a_tree else None, eb.oid if b_tree else None, p + "/")
            changes += sub
            walled += w
            if ea and not a_tree:
                changes.append(Change(p, ea, None))
            if eb and not b_tree:
                changes.append(Change(p, None, eb))
        else:
            changes.append(Change(p, ea, eb))
    return changes, walled


def entry_at(git, walls, root, p):
    """main's entry at path `p`, or None; every folder on the way is judged before it is opened."""
    segs, cur = p.split("/"), root
    for i, seg in enumerate(segs[:-1]):
        if walls.walled("/".join(segs[:i + 1]), folder=True):
            raise RuntimeError("a walled folder on the way")
        e = git.tree(cur).get(seg)
        if not e or e.type != "tree":
            return None
        cur = e.oid
    return git.tree(cur).get(segs[-1])


def _names(paths):
    paths = list(paths)
    return ", ".join(paths[:SHOWN]) + (f" and {len(paths) - SHOWN} more" if len(paths) > SHOWN else "")


class Prover:
    def __init__(self, git, walls, reader, main, fetch):
        self.git, self.walls, self.reader, self.main, self.fetch = git, walls, reader, main, fetch
        self.main_root = git.root(main)

    def ensure_blobs(self, oids):
        """Every blob in `oids` is here at the end, or the answer says why not. Only blobs of paths that are no wall
        reach this; one read through the API is kept only when it hashes to its own id."""
        gone = self.git.missing(sorted(oids))
        if gone and not self.fetch:
            return f"{len(gone)} blob(s) of the diff are not in the clone (run with --fetch)"
        for oid in sorted(gone):
            try:
                data = self.reader.blob(oid)
            except Exception:
                return f"blob {oid[:12]} could not be read from GitHub"
            if self.git.hash_blob(data) != oid:
                return f"GitHub's bytes for blob {oid[:12]} do not hash to it: refused"
            self.git.hash_blob(data, write=True)
        return None

    def patch(self, base, head, paths):
        out = b""
        for i in range(0, len(paths), 100):
            out += self.git.run("-c", "diff.noprefix=false", "-c", "diff.mnemonicprefix=false", "diff", "--no-color",
                                "--no-ext-diff", "--no-textconv", "--no-renames", "--no-relative", "--binary",
                                "--full-index", "--src-prefix=a/", "--dst-prefix=b/", base, head, "--",
                                *paths[i:i + 100]).stdout
        return out

    def reverse_applies(self, base, head, pairs):
        """`git apply --cached --reverse --check` of the diff of these paths on an index holding main's entries."""
        with tempfile.TemporaryDirectory() as folder:
            env = {"GIT_INDEX_FILE": os.path.join(folder, "index")}
            info = b"".join(f"{m.mode} {m.oid}\t".encode() + os.fsencode(c.path) + b"\0" for c, m in pairs if m)
            self.git.run("update-index", "-z", "--add", "--index-info", data=info, env=env)
            patch = self.patch(base, head, [c.path for c, _m in pairs])
            if not patch:
                return False
            done = self.git.run("apply", "--cached", "--reverse", "--check", "--whitespace=nowarn", "-",
                                data=patch, env=env, check=False)
            return done.returncode == 0

    def prove(self, head):
        """-> dict(state=on main|not on main|not checkable, evidence, changes, walled, base)."""
        if not self.git.commit(head):
            return dict(state="not checkable", evidence=["its head commit is not in the clone"], changes=None, walled=0)
        base = self.git.merge_base(self.main, head)
        if not base:
            return dict(state="not checkable", evidence=["no merge base with main"], changes=None, walled=0)
        changes, walled = tree_diff(self.git, self.walls, self.git.root(base), self.git.root(head))
        out = dict(changes=changes, walled=walled, base=base)
        if walled:
            return dict(out, state="not checkable",
                        evidence=[f"it changes {walled} walled path(s): not read, fetched or named here"])
        if not changes:
            return dict(out, state="on main", evidence=[f"no change from the merge base {base[:12]} to the head: "
                                                        "nothing to carry"])
        same, short, apply = [], [], []
        for c in changes:
            m, h = entry_at(self.git, self.walls, self.main_root, c.path), c.new
            if m == h:
                same.append(c.path)
            elif h is None:
                short.append(f"{c.path} (removed by the pull request, still on main)")
            elif m is None:
                short.append(f"{c.path} (absent on main)")
            elif m.mode != h.mode:
                short.append(f"{c.path} (mode {h.mode} on the head, {m.mode} on main)")
            elif c.old is None:
                short.append(f"{c.path} (added by the pull request, other bytes on main)")
            elif "160000" in (m.mode, h.mode, c.old.mode) or c.old.type != "blob":
                short.append(f"{c.path} (a submodule or a type change that differs on main)")
            else:
                apply.append((c, m))
        if not short and apply:
            why = self.ensure_blobs({x.oid for c, m in apply for x in (c.old, c.new, m)})
            if why:
                return dict(out, state="not checkable", evidence=[why])
            if not self.reverse_applies(base, head, apply):
                short = [f"{c.path} (its reversed diff does not apply to main)"
                         for c, m in apply if not self.reverse_applies(base, head, [(c, m)])]
                short = short or ["the reversed diff does not apply to main"]
        if short:
            return dict(out, state="not on main",
                        evidence=[f"{len(short)} of {len(changes)} changed path(s) not proven on main: {_names(short)}"])
        ev = []
        if same:
            ev.append(f"{len(same)} path(s) hold the head's own blob and mode on main")
        if apply:
            ev.append(f"{len(apply)} path(s): the reversed diff applies to main (git apply --reverse --check), "
                      "modes equal")
        return dict(out, state="on main", evidence=ev)


def refs_to(number, repo, text):
    """Does `text` name pull request `number` (`#n` or its URL)?"""
    return re.search(rf"(?<![\w/&])#{number}(?!\d)|github\.com/{re.escape(repo)}/(?:pull|issues)/{number}(?!\d)",
                     text, re.IGNORECASE) is not None


def clauses(text):
    return [c for c in re.split(r"[\r\n]+|(?<=[.;!?])\s+", text or "") if c.strip()]


def named_issues(repo, number, text):
    found = {int(n) for n in re.findall(r"(?<![\w/&])#(\d{1,7})(?!\d)", text or "")}
    found |= {int(n) for n in re.findall(rf"github\.com/{re.escape(repo)}/(?:issues|pull)/(\d{{1,7}})(?!\d)",
                                         text or "", re.IGNORECASE)}
    return sorted(found - {number})


def ci_state(runs, statuses, attack_context, approval_context=None):
    """-> (CI: green|red|pending|none, attack status: its newest state or none). The attack's and the approval's
    statuses are verdicts, not CI."""
    newest = {}
    for s in statuses:  # GitHub lists them newest first
        newest.setdefault(s.get("context"), s.get("state"))
    attack = newest.pop(attack_context, None) or "none"
    newest.pop(approval_context, None)
    red = pending = False
    for r in runs:
        if r.get("status") != "completed":
            pending = True
        elif r.get("conclusion") not in ("success", "neutral", "skipped"):
            red = True
    for state in newest.values():
        red |= state in ("failure", "error")
        pending |= state == "pending"
    if not runs and not newest:
        return "none", attack
    return ("red" if red else "pending" if pending else "green"), attack


def _when(text):
    when = datetime.datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    if when.tzinfo is None:
        raise ValueError("a time without its zone")
    return when


def build(reader, git, main, read_at, fetch=False, workers=8):
    """The ledger as data: the public computation, for any reader and any clone."""
    read = _when(read_at)
    if not HEX40.fullmatch(main or "") or git.commit(main) != main:
        raise ValueError("--main must be a full commit id present in the clone")
    walls = Walls(git, main)
    prover = Prover(git, walls, reader, main, fetch)
    pulls = reader.open_pulls()
    codex = sorted((p for p in pulls if str(p.get("head", {}).get("ref", "")).startswith(PREFIX)),
                   key=lambda p: p["number"])
    pool = concurrent.futures.ThreadPoolExecutor(workers)
    comments = dict(zip([p["number"] for p in pulls], pool.map(lambda p: reader.comments(p["number"]), pulls)))
    details = dict(zip([p["number"] for p in codex], pool.map(lambda p: reader.pull(p["number"]), codex)))
    issues = {}

    def issue_state(n):
        if n not in issues:
            issues[n] = reader.issue(n)
        return issues[n]

    if fetch:
        for p in codex:
            head = _sha(p["head"]["sha"])
            if not git.commit(head):
                git.run("fetch", "--no-tags", "--quiet", "origin", f"refs/pull/{int(p['number'])}/head", check=False)
    succ_ci = {}
    rows = []
    for p in codex:
        n, head = p["number"], _sha(p["head"]["sha"])
        try:
            proof = prover.prove(head)
        except (RuntimeError, OSError, ValueError) as e:  # one pull request git cannot read stops no other
            proof = dict(state="not checkable", evidence=[f"git could not read it here: {e}"], changes=None, walled=0)
        changes = proof["changes"]
        # in flight: an open pull request names it with a successor's word
        succ = []
        for s in pulls:
            if s["number"] == n or s.get("state") != "open":
                continue
            texts = [("body", s.get("body") or "")] + [(f"comment {c.get('id')}", c.get("body") or "")
                                                       for c in comments.get(s["number"], [])]
            where = next((w for w, t in texts for c in clauses(t) if refs_to(n, reader.repo, c) and KEYWORD.search(c)),
                         None)
            if where:
                sha = _sha(s["head"]["sha"])
                if sha not in succ_ci:
                    succ_ci[sha] = ci_state(reader.check_runs(sha), reader.statuses(sha), walls.attack_context,
                                            walls.approval_context)
                ci, attack = succ_ci[sha]
                succ.append(dict(number=s["number"], state="open", draft=bool(s.get("draft")), ci=ci, attack=attack,
                                 named_in=where, head_ref=str(s.get("head", {}).get("ref", ""))))
        # retire candidates
        retire = []
        title = str(p.get("title") or "")
        if THROWAWAY.search(title):
            retire.append(f"the title says {THROWAWAY.search(title).group(0).lower()}")
        if changes:
            gone = [c.path for c in changes
                    if c.old is not None and entry_at(git, walls, prover.main_root, c.path) is None]
            if len(gone) == len(changes):
                retire.append(f"every path it changes is gone from main: {_names(gone)}")
        named = named_issues(reader.repo, n, title + "\n" + str(p.get("body") or ""))
        real = [(k, issue_state(k)) for k in named]
        real = [(k, i) for k, i in real if i is None or "pull_request" not in i]
        if real and all(i is not None and i.get("state") == "closed" for _k, i in real):
            retire.append("every issue it names is closed: " + ", ".join(f"#{k}" for k, _i in real))
        # docket
        docket = Counter()
        if changes is None:
            docket["its paths could not be read here (a wall applies when unsure)"] += 1
        else:
            if proof["walled"]:
                docket["the founder's own paths (not named)"] += proof["walled"]
            for c in changes:
                why = walls.judge(c.path)[1]
                if why:
                    docket[why] += 1
        # fate
        if proof["state"] == "not checkable":
            fate = "not checkable here"
        elif proof["state"] == "on main":
            fate = "on main"
        elif succ:
            fate = "in flight"
        elif retire:
            fate = "retire (proposed)"
        else:
            fate = "needs a successor"
        journey = bool(re.search("journey", title + " " + p["head"]["ref"], re.IGNORECASE)
                       or any("journey" in c.path.lower() for c in changes or []))
        d = details.get(n) or {}
        mergeable = {True: "yes", False: "no"}.get(d.get("mergeable"), "unknown")
        rows.append(dict(
            number=n, title=title, head_ref=str(p["head"]["ref"]), base_ref=str(p.get("base", {}).get("ref", "")),
            head_sha=head, merge_base=proof.get("base"), draft=bool(p.get("draft")), mergeable=mergeable,
            mergeable_state=str(d.get("mergeable_state") or "unknown"),
            age_days=(read - _when(p["created_at"])).days, fate=fate, evidence=proof["evidence"],
            successors=succ, retire_reasons=retire, docket=bool(docket),
            docket_reasons=[f"{k} ({v})" for k, v in sorted(docket.items())], journey=journey,
            changed_paths=None if changes is None else len(changes), walled_paths=proof["walled"]))
    # GitHub computes `mergeable` on the first read and answers null meanwhile: ask once more, after the proofs.
    again = [r for r in rows if r["mergeable"] == "unknown"]
    for r, d in zip(again, pool.map(lambda r: reader.pull(r["number"]), again)):
        r["mergeable"] = {True: "yes", False: "no"}.get((d or {}).get("mergeable"), "unknown")
        r["mergeable_state"] = str((d or {}).get("mergeable_state") or "unknown")
    pool.shutdown()
    rows.sort(key=lambda r: (ORDER[r["fate"]], not r["journey"], r["number"]))
    counts = {f: sum(r["fate"] == f for r in rows) for f in FATES}
    return dict(repo=reader.repo, main=main, read_at=read_at, total=len(rows), counts=counts,
                docket=sum(r["docket"] for r in rows), rows=rows)


_SAFE = frozenset("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 ,.-/'();=?%+")


def md(text, limit=300):
    """An author's text as one Markdown table cell's plain words: every character that Markdown, HTML or an
    autolink could read is written as a numeric entity; a control, format or separator character is shown by its
    code point; a `.` after `www` is an entity too (GitHub links `www.` names)."""
    s, out = str(text), []
    for i, ch in enumerate(s[:limit]):
        cat = unicodedata.category(ch)
        if ch == "." and s[max(0, i - 3):i].lower() == "www":
            out.append("&#46;")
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
        f"Generated by `tools/codex_ledger.py` from main `{ledger['main']}`, read at `{md(ledger['read_at'])}`. "
        "Generated: run the tool again rather than editing it. Fates are proposals for review; the tool closes "
        "nothing.",
        "",
        "Counts: " + ", ".join(f"{f} {c[f]}" for f in FATES) + f"; total {ledger['total']}. "
        f"Docket: {ledger['docket']}.",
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
            "draft" if r["draft"] else "ready", md(r["mergeable"]), str(int(r["age_days"])),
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
    ap.add_argument("--fetch", action="store_true", help="fetch missing pull request heads and blobs")
    a = ap.parse_args(argv)
    reader = Reader(transport or GhTransport(a.gh), a.repo)
    ledger = build(reader, Git(os.path.abspath(a.clone)), a.main, a.read_at, fetch=a.fetch)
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
