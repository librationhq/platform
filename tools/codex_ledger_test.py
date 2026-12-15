"""Fictional evidence for tools/codex_ledger.py. Run directly with Python: `python3 tools/codex_ledger_test.py`.

Every test drives the public entry, `codex_ledger.main(argv, transport)`, over small git repositories built in
TMPDIR (main's road/tier.py, road/path_map.toml and the two status programs copied from this tree) and a fake
GitHub that answers GET only. No test reads the real repository or the network. The classes are the failure modes:

  Proof        "on main" without main holding the change, whatever the text looks like or the history's shape
  Settings     a user's, the machine's or the clone's setting, attribute, replaced or forged history moves a fate
  NoFetch      the tool fetches anything at all (so a walled object could arrive)
  Successors   a word that is absent, negated or about something else; a retired pull request as a successor; CI
  Walls        a walled path read, fetched or named; a protected path that escapes the docket
  Words        a file a pin of his words reads, or any proposed retirement, off the docket
  Output       injected Markdown; counts by hand; the wall clock; the order of the rows
  Retire       a retirement proposed without its ground, or beside a hidden path
  Pages        a pull request dropped or listed twice while the pages move
  Faults       one pull request's error, missing value or moving head stops or changes another
  Transport    anything but a GET
"""
import json, os, struct, subprocess, sys, tempfile, unittest, urllib.parse
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
TREE = HERE.parent
sys.path.insert(0, str(HERE))
import codex_ledger as L  # noqa: E402

REPO = "librationhq/platform"
READ_AT = "2026-12-01T12:00:00Z"
CREATED = "2026-11-21T12:00:00Z"
GIT_ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
GIT_ENV.update(GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.edu", GIT_COMMITTER_NAME="Fixture",
               GIT_COMMITTER_EMAIL="fixture@example.edu", GIT_AUTHOR_DATE="2026-11-01T00:00:00Z",
               GIT_COMMITTER_DATE="2026-11-01T00:00:00Z", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_NO_LAZY_FETCH="1")
RULINGS = (b"# The founder's product rulings, word for word\n\nRuling 1. A fictional ruling.\n"
           b"kept by: test_zebra.py ZebraTest::test_one\n\nRuling 2 names `route/apply.py::route_card`.\n")
LONG = "".join(f"line {i}\n" for i in range(1, 61))
REVIEWER = "fixture-reviewer[bot]"


def status(sha, context, state, login=REVIEWER):
    return dict(context=context, state=state, creator=dict(login=login),
                url=f"https://api.github.com/repos/{REPO}/statuses/{sha}")


def lines_with(changes):
    out = LONG.splitlines(keepends=True)
    for i, text in changes.items():
        out[i - 1] = text
    return "".join(out).encode()


class Repo:
    """A fictional repository built with git's plumbing: no working tree is ever written."""

    def __init__(self, root, bare=False):
        self.root = str(root)
        os.makedirs(self.root)
        self.git("init", "-q", *(["--bare"] if bare else []), "-b", "main")

    def git(self, *args, data=None, env=None):
        done = subprocess.run(["git", "-C", self.root, *args], input=data, capture_output=True,
                              env={**GIT_ENV, **(env or {})})
        if done.returncode:
            raise AssertionError(f"git {args}: {done.stderr.decode()}")
        return done.stdout.decode().strip()

    def commit(self, parent, files, parents=None, date=None):
        """files: {path: bytes | (bytes, mode) | (commit id, "160000") | None (remove)} on top of `parent`'s tree."""
        with tempfile.TemporaryDirectory() as folder:
            env = {"GIT_INDEX_FILE": os.path.join(folder, "index")}
            if parent:
                self.git("read-tree", parent, env=env)
            for path, body in files.items():
                if body is None:
                    self.git("update-index", "--force-remove", "--", path, env=env)
                    continue
                data, mode = body if isinstance(body, tuple) else (body, "100644")
                oid = data if mode == "160000" else self.git("hash-object", "-w", "--stdin", data=data)
                self.git("update-index", "--add", "--cacheinfo", f"{mode},{oid},{path}", env=env)
            tree = self.git("write-tree", env=env)
        ps = parents if parents is not None else ([parent] if parent else [])
        return self.git("commit-tree", tree, *[x for p in ps for x in ("-p", p)], "-m", "fixture",
                        env={"GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date} if date else None)

    def has(self, oid):
        return subprocess.run(["git", "-C", self.root, "cat-file", "-e", oid], capture_output=True,
                              env=GIT_ENV).returncode == 0

    def oid(self, rev):
        return self.git("rev-parse", rev)

    def drop(self, oid):
        """Remove a loose object: the clone then lacks it, as the agents' clone lacks a walled one."""
        os.remove(os.path.join(self.root, ".git", "objects", oid[:2], oid[2:]))


def base_files():
    road = TREE / "road"
    return {"road/tier.py": (road / "tier.py").read_bytes(), "road/path_map.toml": (road / "path_map.toml").read_bytes(),
            "road/attack_status.py": (road / "attack_status.py").read_bytes(),
            "road/approval_status.py": (road / "approval_status.py").read_bytes(),
            "road/attack_identity.toml": f'creator = "{REVIEWER}"\nunbound_allowed = false\n'.encode(),
            "PRODUCT_RULINGS.md": RULINGS, "README.md": b"fictional\n", "tools/long.py": LONG.encode(),
            "tools/a.py": b"a = 1\n", "tools/run.sh": b"echo fixture\n", "packages/spine/b.py": b"b = 1\n"}


class FakeGitHub:
    """GitHub's GET answers for the fixture; it records each path asked. `instead`: {path under the repository:
    an answer, or an exception to raise}. `before(path)` runs ahead of each answer, to move the world."""

    def __init__(self):
        self.pulls, self.comments, self.issues, self.instead = [], {}, {}, {}
        self.github_main = None  # GitHub's main, when a test sets it; else the run's --main (see run_ledger)
        self.run_main = None
        self.before = lambda path: None
        self.runs, self.statuses, self.calls, self.mergeable_later = {}, {}, [], {}

    def add_pull(self, number, sha, ref, title="A fictional change", body="", state="open", draft=False, **extra):
        self.pulls.append(dict(number=number, title=title, body=body, state=state, draft=draft,
                               head=dict(ref=ref, sha=sha), base=dict(ref="main"), created_at=CREATED,
                               merged_at=extra.get("merged_at"), mergeable=extra.get("mergeable", True),
                               mergeable_state="clean"))

    def get(self, path):
        """Each answer is its own copy, as parsed JSON is: what is moved later does not move what was read."""
        return json.loads(json.dumps(self.answer(path)))

    def answer(self, path):
        self.calls.append(path)
        u = urllib.parse.urlsplit(path)
        q = dict(urllib.parse.parse_qsl(u.query))
        parts = u.path.split("/")
        assert parts[:3] == ["repos", "librationhq", "platform"], path
        rest = parts[3:]
        self.before(path)
        if "/".join(rest) in self.instead:
            answer = self.instead["/".join(rest)]
            if isinstance(answer, Exception):
                raise answer
            return answer

        def page(items):
            per, n = int(q.get("per_page", 30)), int(q.get("page", 1))
            return items[(n - 1) * per: n * per]
        if rest == ["branches", "main"]:
            return {"name": "main", "commit": {"sha": self.github_main or self.run_main}}
        if rest == ["pulls"]:
            want = q.get("state", "open")
            listed = sorted((p for p in self.pulls if want == "all" or p["state"] == want),
                            key=lambda p: p["number"], reverse=q.get("direction", "desc") == "desc")
            return page(listed)
        if rest[0] == "pulls" and len(rest) == 2:
            pull = dict(next(p for p in self.pulls if p["number"] == int(rest[1])))
            later = self.mergeable_later.get(pull["number"])
            if later:  # GitHub's null on a first read, its answer on a later one
                pull["mergeable"] = later.pop(0) if len(later) > 1 else later[0]
            return pull
        if rest[0] == "issues" and len(rest) == 3 and rest[2] == "comments":
            return page(self.comments.get(int(rest[1]), []))
        if rest[0] == "issues" and len(rest) == 2:
            if int(rest[1]) not in self.issues:
                raise L.NotFound(path)
            return self.issues[int(rest[1])]
        if rest[0] == "commits" and rest[2] == "check-runs":
            runs = self.runs.get(rest[1], [])
            return {"total_count": len(runs), "check_runs": page(runs)}
        if rest[0] == "commits" and rest[2] == "statuses":
            return page(self.statuses.get(rest[1], []))
        raise AssertionError(f"unexpected GET {path}")


class LedgerCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.repo = Repo(self.dir / "clone")
        self.gh = FakeGitHub()
        self.root = self.repo.commit(None, base_files())

    def land(self, parent, files):
        return self.repo.commit(parent, files)

    def run_ledger(self, main, *extra, read_at=READ_AT, transport=None, origin_main=True):
        if origin_main:
            self.repo.git("update-ref", "refs/remotes/origin/main", main if origin_main is True else origin_main)
        if isinstance(self.gh, FakeGitHub):
            self.gh.run_main = main
        out_md, out_json = self.dir / "ledger.md", self.dir / "ledger.json"
        argv = ["--clone", self.repo.root, "--main", main, "--read-at", read_at, "--out-md", str(out_md),
                "--out-json", str(out_json), *extra]
        with open(os.devnull, "w") as quiet:
            old, sys.stdout = sys.stdout, quiet
            try:
                L.main(argv, transport=self.gh if transport is None else transport)
            finally:
                sys.stdout = old
        self.md, self.data = out_md.read_text(), json.loads(out_json.read_text())
        return {r["number"]: r for r in self.data["rows"]}


class Proof(LedgerCase):
    def fates(self, main, heads):
        """{name: fate} of one pull request for each {name: head}."""
        self.gh.pulls = []
        for n, (name, head) in enumerate(heads.items(), 11):
            self.gh.add_pull(n, head, f"codex/shape-{n}")
        rows = self.run_ledger(main)
        return {name: rows[n]["fate"] for n, name in enumerate(heads, 11)}

    def test_one_missing_hunk_is_not_on_main(self):
        """Two hunks, of which main holds one: not proven. Both, and nothing else: proven. Both, and an edit of
        main's own in the same file: not proven either (the rule's known limit), and the evidence says to look."""
        change = {5: "five, changed\n", 50: "fifty, changed\n"}
        self.gh.add_pull(11, self.land(self.root, {"tools/long.py": lines_with(change)}), "codex/two-hunks")
        rows = self.run_ledger(self.land(self.root, {"tools/long.py": lines_with({5: change[5]})}))
        self.assertEqual(rows[11]["fate"], "needs a successor")
        both = self.land(self.root, {"tools/long.py": lines_with(change), "README.md": b"main moved on\n"})
        self.assertEqual(self.run_ledger(both)[11]["fate"], "on main")
        rows = self.run_ledger(self.land(both, {"tools/long.py": lines_with({**change, 30: "main's own edit\n"})}))
        self.assertEqual(rows[11]["fate"], "needs a successor")
        self.assertIn("tools/long.py (main holds other bytes or another mode: landed and changed since, or never landed)",
                      rows[11]["evidence"][0])

    def test_one_missing_path_of_many_is_not_on_main(self):
        """Every path is weighed, not the first one (the missing one sorts last)."""
        head = self.land(self.root, {"tools/a.py": b"a = 2\n", "packages/spine/b.py": b"b = 2\n"})
        self.gh.add_pull(12, head, "codex/two-files")
        rows = self.run_ledger(self.land(self.root, {"packages/spine/b.py": b"b = 2\n"}))
        self.assertEqual(rows[12]["fate"], "needs a successor")
        self.assertIn("1 of 2 changed path(s) not proven on main: tools/a.py (main still holds what the change "
                      "started from)", rows[12]["evidence"][0])

    def test_text_that_only_looks_landed_is_not_proven(self):
        """P1-1: main never took the change, but a text match could say it did. Each shape is tried against a main
        that did not move, one that edited another line of the file, and one that holds the head's own bytes (the
        only one that proves it)."""
        tail = "".join(f"tail {i}\n" for i in range(30))
        x, block = "x = 0\n" * 8, "try:\n    step()\nexcept OSError:\n" * 5
        shapes = {
            "a repeated line added": ((x + tail), ("x = 0\n" + x + tail)),
            "a repeated line removed": (("x = 0\n" + x + tail), (x + tail)),
            "a repeated block added": ((block + tail), (block[:len(block) // 5] + block + tail)),
            "a repeated block removed": ((block + tail), (block[len(block) // 5:] + tail)),
            "a block moved": (("def one():\n    return 1\n" + x + tail), (x + "def one():\n    return 1\n" + tail)),
            "indentation": (("if ready:\n    go()\n    stop()\n" + tail), ("if ready:\n    go()\nstop()\n" + tail)),
            "trailing spaces": (("go()\n" + tail), ("go()  \n" + tail)),
            "line endings": (("go()\n" + tail), ("go()\r\n" + tail)),
            "a blank line": (("\n\n\n\n\n" + tail), ("\n\n\n\n\n\n" + tail)),
            "the final newline": ((tail + "end"), (tail + "end\n")),
            "binary": (("\0\1\2" + tail), ("\0\1\3" + tail)),
        }
        for name, (old, new) in shapes.items():
            base = self.land(self.root, {"tools/shape.py": old.encode()})
            head = self.land(base, {"tools/shape.py": new.encode()})
            edited = old.replace("tail 20\n", "tail 20, main's own\n")
            self.assertNotIn(edited, (old, new))
            for what, text, want in (("unmoved", None, False), ("edited elsewhere", edited, False),
                                     ("a line added at the end", old + "# main's own comment\n", False),
                                     ("holds the head's bytes", new, True)):
                with self.subTest(shape=name, main=what):
                    files = {"README.md": b"main moved on\n", **({"tools/shape.py": text.encode()} if text else {})}
                    fate = self.fates(self.land(base, files), {name: head})[name]
                    self.assertEqual(fate, "on main" if want else "needs a successor")

    def test_the_other_copy_of_a_block_is_not_the_change(self):
        """P1 1 of the second audit: two blocks alike; the pull request changes the first, main the second."""
        block = lambda word: f"def check():\n    value = read()\n    {word}(value)\n    return value\n\n".encode()
        sep = b"# between\n" * 8  # each copy stands between the same lines: its context is the other's
        base = self.land(self.root, {"tools/twice.py": sep + block("keep") + sep + block("keep") + sep})
        head = self.land(base, {"tools/twice.py": sep + block("send") + sep + block("keep") + sep})
        main = self.land(base, {"tools/twice.py": sep + block("keep") + sep + block("send") + sep})
        self.assertEqual(self.fates(main, {"twice": head})["twice"], "needs a successor")

    def test_the_same_bytes_landed_by_another_commit_are_on_main(self):
        """The rule's other side, said on purpose: with squash merges a pull request's own commits never reach main;
        what reaches it is its bytes, through its own landing or a successor's. Main holding, at every path, the
        bytes its commits wrote is "on main", whichever commit brought them."""
        head = self.land(self.root, {"tools/a.py": b"a = 41\n"})
        successor = self.land(self.land(self.root, {"README.md": b"other work\n"}), {"tools/a.py": b"a = 41\n"})
        self.assertEqual(self.fates(successor, {"carried": head})["carried"], "on main")

    def test_work_main_does_not_hold_now_is_not_proven(self):
        """P1-1, changes that cancel out: a diff that is empty, or shorter than the work, proves nothing of the part
        it does not show."""
        root, land = self.root, self.land
        feature = land(root, {"tools/a.py": b"a = 2\n"})
        undone = land(feature, {"tools/a.py": b"a = 1\n"})
        added = land(land(root, {"tools/new.py": b"new = 1\n"}), {"tools/new.py": None})
        part = land(undone, {"packages/spine/b.py": b"b = 2\n"})
        squashed = land(root, {"tools/a.py": b"a = 2\n", "README.md": b"landed\n"})
        merged = self.repo.commit(squashed, {}, parents=[feature, squashed])
        theirs = land(root, {"tools/a.py": b"a = 9\n"})  # main's own other change of the same line
        dropped = self.repo.commit(theirs, {}, parents=[feature, theirs])  # the merge kept main's side only
        refused = self.repo.commit(feature, {}, parents=[feature, theirs])  # the merge kept the branch's side only
        for name, main, head in (
                ("added then undone", land(root, {"README.md": b"moved\n"}), undone),
                ("a file added then removed", land(root, {"README.md": b"moved\n"}), added),
                ("one part landed, one undone", land(root, {"packages/spine/b.py": b"b = 2\n"}), part),
                ("landed, merged back, then reverted on main", land(squashed, {"tools/a.py": b"a = 1\n"}), merged),
                ("the merge dropped the work", theirs, dropped),
                ("the merge dropped main's change", theirs, refused),
                ("no commit of its own", land(root, {"README.md": b"moved\n"}), root)):
            with self.subTest(name):
                self.assertEqual(self.fates(main, {name: head})[name],
                                 "retire (proposed)" if name == "no commit of its own" else "needs a successor")
        self.assertEqual(self.fates(squashed, {"landed": merged})["landed"], "on main")
        wrote = self.repo.commit(theirs, {"tools/a.py": b"a = 29\n"}, parents=[feature, theirs])  # a merge's own words
        for name, a, fate in (("landed", b"a = 29\n", "on main"), ("not landed", b"a = 9\n", "needs a successor")):
            with self.subTest("a merge that wrote something itself", main=name):
                main = land(theirs, {"tools/a.py": a, "README.md": b"moved\n"})
                self.assertEqual(self.fates(main, {"merge": wrote})["merge"], fate)

    def test_a_branch_that_merged_main_after_its_work_landed_is_proven_by_its_own_commits(self):
        """A squash-landed branch is proven by its entries, and still is after it merged main (an empty diff)."""
        work = self.land(self.root, {"tools/a.py": b"a = 3\n"})
        main = self.land(self.root, {"tools/a.py": b"a = 3\n", "README.md": b"main moved on\n"})
        merged = self.repo.commit(main, {}, parents=[work, main])
        self.gh.add_pull(31, merged, "codex/merged-main")
        self.gh.add_pull(32, work, "codex/squashed")
        rows = self.run_ledger(main)
        for n in (31, 32):
            self.assertEqual((rows[n]["fate"], rows[n]["changed_paths"]), ("on main", 1))
            self.assertIn("main holds the head's own entry (bytes and mode) at all 1 changed path(s)",
                          rows[n]["evidence"][0])

    def test_one_path_does_not_prove_another(self):
        """Files that appear more than once: main changed the copy, not the file the pull request changes."""
        base = self.land(self.root, {"tools/copy.py": b"a = 1\n"})
        head = self.land(base, {"tools/a.py": b"a = 4\n"})
        self.assertEqual(self.fates(self.land(base, {"tools/copy.py": b"a = 4\n"}), {"copy": head})["copy"],
                         "needs a successor")

    def test_renames_modes_links_and_submodules(self):
        """A rename is a delete and an add, each proven; a mode, a link's target, a submodule's commit and a change
        of type are part of the entry."""
        heads = {"rename": {"tools/a.py": None, "tools/a2.py": b"a = 1\n"},
                 "mode": {"tools/run.sh": (b"echo fixture\n", "100755")},
                 "link": {"tools/run.sh": (b"echo fixture\n", "120000")},
                 "submodule": {"vendor": (self.root, "160000")},
                 "file to folder": {"README.md": None, "README.md/one": b"1\n"}}
        commits = {name: self.land(self.root, files) for name, files in heads.items()}
        half = {"rename": {"tools/a2.py": b"a = 1\n"},                   # added, the old one kept
                "mode": {"tools/run.sh": (b"echo other\n", "100755")},  # the mode, over other words
                "link": {"tools/run.sh": (b"echo fixture\n", "100755")},
                "submodule": {"vendor": (commits["mode"], "160000")},
                "file to folder": {"README.md": None, "README.md/one": b"2\n"}}
        for name, files in heads.items():
            with self.subTest(name):
                self.assertEqual(self.fates(self.land(self.root, half[name]), {name: commits[name]})[name],
                                 "needs a successor")
                whole = self.land(self.root, {**files, "tools/long.py": b"main moved on\n"})
                self.assertEqual(self.fates(whole, {name: commits[name]})[name], "on main")
        rows = self.run_ledger(self.land(self.root, half["file to folder"]))
        self.assertIn("README.md/one (main holds other bytes", rows[11]["evidence"][0])

    def test_every_merge_base_counts(self):
        """P2-4: a criss-cross history has two merge bases. Seen from one, only landed work differs; the other shows
        a path the branch put back. Whichever git lists first, it is not proven; a walled one is still seen."""
        for path, fate in (("notes/q.md", "needs a successor"), ("sheets/q.md", "not checkable here")):
            for newer in ("main", "branch"):
                with self.subTest(path=path, newer=newer):
                    day = {"main": "2026-11-02T00:00:00Z", "branch": "2026-11-02T00:00:00Z",
                           newer: "2026-11-03T00:00:00Z"}
                    late = "2026-11-04T00:00:00Z"
                    root = self.repo.commit(self.root, {path: b"0\n"})
                    ours = self.repo.commit(root, {path: b"1\n"}, date=day["main"])
                    theirs = self.repo.commit(root, {"README.md": b"branch\n"}, date=day["branch"])
                    main = self.repo.commit(ours, {"README.md": b"branch\n"}, parents=[ours, theirs], date=late)
                    cross = self.repo.commit(theirs, {}, parents=[theirs, ours], date=late)  # drops main's change
                    head = self.repo.commit(cross, {"tools/a.py": b"a = 6\n"}, date=late)
                    main = self.repo.commit(main, {"tools/a.py": b"a = 6\n"}, date=late)
                    self.assertEqual(len(self.repo.git("merge-base", "--all", main, head).split()), 2)
                    self.assertEqual(self.fates(main, {"cross": head})["cross"], fate)

    def test_what_cannot_be_proven_here_says_so(self):
        """A head that is not in the clone and a history that shares nothing with main are not checkable here."""
        alone = self.repo.commit(None, {"tools/a.py": b"a = 1\n"})
        self.gh.add_pull(41, "0" * 40, "codex/absent")
        self.gh.add_pull(42, alone, "codex/unrelated")
        rows = self.run_ledger(self.root)
        self.assertEqual([rows[n]["fate"] for n in (41, 42)], ["not checkable here"] * 2)
        self.assertEqual(rows[41]["evidence"], ["its head commit is not in the clone"])
        self.assertEqual(rows[42]["evidence"], ["no merge base with main"])
        self.assertTrue(rows[41]["docket"] and rows[42]["docket"])


class Settings(LedgerCase):
    """P1-2: the same commits give the same ledger, whatever the person, the machine or the clone has set."""
    HOSTILE = [f"[{section}]\n\t{line}\n" for section, line in (  # one at a time: some hide what others do
        ("apply", "ignoreWhitespace = change"), ("apply", "whitespace = fix"), ("diff", "context = 0"),
        ("diff", "context = 1"), ("diff", "interHunkContext = 50"), ("diff", "algorithm = patience"),
        ("diff", "suppressBlankEmpty = true"), ("diff", "noprefix = true"), ("diff", "renames = copies"),
        ("core", "quotePath = true"), ("core", "abbrev = 4"), ("core", "attributesFile = /nonexistent/attributes"))]

    def setUp(self):
        super().setUp()
        inner = b"if one:\n    if two:\n        go()\n"
        base = self.land(self.root, {"tools/i.py": inner + b"    stop()\n"})
        head = self.land(base, {"tools/i.py": inner + b"        stop()\n"})  # only deeper (4 to 8 spaces), never landed
        self.main = self.land(base, {"tools/a.py": b"a = 2\n",
                                     "tools/long.py": lines_with({10: "ten, changed\n", 12: "main's own edit\n"})})
        self.gh.add_pull(110, self.land(base, {"tools/long.py": lines_with({10: "ten, changed\n"})}), "codex/near-edit")
        self.gh.add_pull(111, head, "codex/indentation")
        self.gh.add_pull(112, self.land(base, {"tools/a.py": b"a = 2\n"}), "codex/landed")
        self.run_ledger(self.main)
        self.plain = self.data
        self.assertEqual({r["number"]: r["fate"] for r in self.plain["rows"]},
                         {110: "needs a successor", 111: "needs a successor", 112: "on main"})

    def same(self):
        self.run_ledger(self.main)
        self.assertEqual(self.data, self.plain)

    def test_the_persons_settings_change_nothing(self):
        for text in (*self.HOSTILE, "[this file stops git\n"):
            for place in (".gitconfig", "xdg/git/config") if text == "[this file stops git\n" else (".gitconfig",):
                with self.subTest(place=place, text=text):
                    home = Path(tempfile.mkdtemp(dir=self.dir))
                    (home / place).parent.mkdir(parents=True, exist_ok=True)
                    (home / place).write_text(text)
                    with mock.patch.dict(os.environ, {"HOME": str(home), "XDG_CONFIG_HOME": str(home / "xdg")}):
                        self.same()

    def test_the_environments_settings_change_nothing(self):
        broken = self.dir / "broken"
        broken.write_text("[this file stops git\n")
        for names in ({"GIT_CONFIG_GLOBAL": str(broken)}, {"GIT_CONFIG_SYSTEM": str(broken), "GIT_CONFIG_NOSYSTEM": "0"},
                      {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "apply.ignoreWhitespace", "GIT_CONFIG_VALUE_0": "change"},
                      {"GIT_DIR": str(self.dir)}, {"GIT_OBJECT_DIRECTORY": str(self.dir)},
                      {"GIT_GRAFT_FILE": str(broken)}, {"GIT_DIFF_OPTS": "-u0"}):
            with self.subTest(sorted(names)[0]), mock.patch.dict(os.environ, names):
                self.same()

    def test_the_clones_settings_and_attributes_change_nothing(self):
        inside = Path(self.repo.root) / ".git"
        config = (inside / "config").read_text()
        for text in self.HOSTILE:
            with self.subTest(text):
                (inside / "config").write_text(config + text)
                self.same()
        (inside / "config").write_text(config)
        (inside / "info").mkdir(exist_ok=True)
        for text in ("*.py -text diff=off ident\n* whitespace=-trailing-space\n", "*.py -diff\n", "* binary\n"):
            with self.subTest(attributes=text):
                (inside / "info" / "attributes").write_text(text)
                self.same()

    def test_replaced_grafted_and_shallow_history_changes_nothing(self):
        head, inside = self.gh.pulls[1]["head"]["sha"], Path(self.repo.root) / ".git"
        (inside / "info").mkdir(exist_ok=True)
        for name, one, other in (("main read as the head", self.main, head), ("the head read as main", head, self.main)):
            with self.subTest("a replacement ref: " + name):
                self.repo.git("replace", one, other)
                try:
                    self.same()
                finally:
                    self.repo.git("replace", "-d", one)
        with self.subTest("a commit of the shared history is missing: nothing is proven"):
            gone = self.repo.oid(f"{self.main}^")
            file = Path(self.repo.root) / ".git" / "objects" / gone[:2] / gone[2:]
            kept = file.read_bytes()
            file.unlink()
            try:
                self.run_ledger(self.main)
                self.assertEqual({r["fate"] for r in self.data["rows"]}, {"not checkable here"})
                self.assertEqual({r["evidence"][0] for r in self.data["rows"]},
                                 {"git could not read the history it shares with main"})
            finally:
                file.write_bytes(kept)
        for name, file, text in (("a graft: main's parent is the head", "info/grafts", f"{self.main} {head}\n"),
                                 ("a shallow mark: main's history is cut", "shallow", f"{self.main}\n"),
                                 ("a shallow mark: the head's history is cut", "shallow", f"{head}\n")):
            with self.subTest(name):
                (inside / file).write_text(text)
                try:
                    self.same()
                finally:
                    (inside / file).unlink()

    def test_a_forged_commit_graph_changes_nothing(self):
        """The clone's commit-graph file says main's parent is a commit of the branch: unpinned, git believes it."""
        first = self.land(self.root, {"packages/spine/b.py": b"b = 5\n"})  # never landed
        head = self.land(first, {"tools/a.py": b"a = 5\n"})
        main = self.root
        for n in range(4):
            main = self.land(main, {"README.md": f"main {n}\n".encode(), **({"tools/a.py": b"a = 5\n"} if n == 3 else {})})
        self.gh.pulls = []
        self.gh.add_pull(113, head, "codex/forged")
        self.assertEqual(self.run_ledger(main)[113]["fate"], "needs a successor")
        self.repo.git("update-ref", "refs/heads/main", main)
        self.repo.git("update-ref", "refs/heads/work", head)
        self.repo.git("-c", "commitGraph.generationVersion=1", "commit-graph", "write", "--reachable")
        file = Path(self.repo.root) / ".git" / "objects" / "info" / "commit-graph"
        data = bytearray(file.read_bytes())
        chunks = {}
        for i in range(data[6]):
            name, at = struct.unpack_from(">4sQ", data, 8 + 12 * i)
            chunks[name] = at
        ids = sorted(self.repo.git("rev-list", "--all").split())
        struct.pack_into(">I", data, chunks[b"CDAT"] + 36 * ids.index(main) + 20, ids.index(first))
        file.chmod(0o644)
        file.write_bytes(data)
        self.assertEqual(self.repo.git("merge-base", main, head), first)  # the forgery works on an unpinned git
        self.assertEqual(self.run_ledger(main)[113]["fate"], "needs a successor")

    def test_every_git_call_is_pinned(self):
        """The machine's own file cannot be changed by a test, so each call's environment is read instead."""
        real, seen = subprocess.run, []

        def spy(words, **more):
            if words[0] == "git":
                seen.append((words, more["env"]))
            return real(words, **more)
        with mock.patch.object(L.subprocess, "run", spy), mock.patch.dict(os.environ, {"GIT_TRACE": "0"}):
            self.run_ledger(self.main, origin_main=False)  # set up already set it: only the tool's own calls here
        self.assertGreater(len(seen), 5)
        for words, env in seen:
            self.assertEqual({k: env.get(k) for k in ("GIT_CONFIG_NOSYSTEM", "GIT_CONFIG_GLOBAL", "GIT_NO_LAZY_FETCH",
                                                      "GIT_NO_REPLACE_OBJECTS", "GIT_TERMINAL_PROMPT")},
                             {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_NO_LAZY_FETCH": "1",
                              "GIT_NO_REPLACE_OBJECTS": "1", "GIT_TERMINAL_PROMPT": "0"}, words)
            self.assertNotIn("GIT_TRACE", env)


class NoFetch(LedgerCase):
    """P1-3 of the first audit, P1 2 of the second: the tool fetches nothing, so it cannot fetch a walled object.
    A head the clone lacks is not checkable here."""

    def test_there_is_no_fetch(self):
        origin = Repo(self.dir / "origin", bare=True)
        self.repo.git("push", "-q", origin.root, f"{self.root}:refs/heads/main")
        head = self.land(self.root, {"sheets/zz-hidden.md": b"fictional sheet, in no other file\n", "tools/a.py": b"a = 30\n"})
        self.repo.git("push", "-q", origin.root, f"{head}:refs/pull/121/head")
        blobs = [self.repo.oid(f"{head}:{name}") for name in ("sheets/zz-hidden.md", "tools/a.py")]
        self.repo = Repo(self.dir / "fresh")
        self.repo.git("fetch", "-q", "--no-write-fetch-head", origin.root, "refs/heads/main:refs/remotes/origin/main")
        self.repo.git("remote", "add", "origin", origin.root)
        self.gh.add_pull(121, head, "codex/absent")
        with self.assertRaises(SystemExit), mock.patch("sys.stderr"):
            self.run_ledger(self.root, "--fetch")
        real, seen = subprocess.run, []

        def spy(words, **more):
            seen.append(words)
            return real(words, **more)
        with mock.patch.object(L.subprocess, "run", spy):
            row = self.run_ledger(self.root)[121]
        self.assertEqual((row["fate"], row["evidence"]), ("not checkable here", ["its head commit is not in the clone"]))
        self.assertFalse([w for w in seen if {"fetch", "ls-remote", "fetch-pack", "remote"} & set(w)])
        self.assertEqual([o for o in [head, *blobs] if self.repo.has(o)], [])
        self.assertFalse((Path(self.repo.root) / ".git" / "FETCH_HEAD").exists())
        self.assertFalse([c for c in self.gh.calls if "/git/" in c])  # nor a blob through the API


class Successors(LedgerCase):
    def test_only_an_open_successor_that_says_so_is_in_flight(self):
        """An open pull request that names it with a successor's word puts it in flight, with that successor's
        state; a merged one, one without the word, or one naming #510 for #51, does not; none is proof of "on main"."""
        head = self.land(self.root, {"tools/a.py": b"a = 5\n"})
        self.gh.add_pull(51, head, "codex/carried")
        other = self.land(self.root, {"README.md": b"successor\n"})
        self.gh.add_pull(90, other, "buildout/merged-one", state="closed", body="Supersedes #51.",
                         merged_at="2026-11-30T00:00:00Z")
        self.gh.add_pull(91, other, "buildout/mentions", body="See #51 for the background.")
        self.gh.add_pull(92, other, "buildout/near-number", body="Carries #510 forward.")
        rows = self.run_ledger(self.root)
        self.assertEqual(rows[51]["fate"], "needs a successor")
        self.assertEqual(rows[51]["successors"], [])
        self.gh.comments[93] = [{"id": 7001, "body": "Context first.\nThis folds in #51 and its tests."}]
        self.gh.add_pull(93, other, "antigravity/successor", draft=True)
        self.gh.runs[other] = [{"status": "completed", "conclusion": "failure"}]
        self.gh.statuses[other] = [status(other, "attack", "success"), status(other, "attack", "pending")]
        rows = self.run_ledger(self.root)
        self.assertEqual(rows[51]["fate"], "in flight")
        self.assertEqual(rows[51]["successors"], [dict(number=93, state="open", draft=True, ci="red",
                                                       attack="success", named_in="comment 7001",
                                                       head_ref="antigravity/successor")])
        self.assertIn("&#35;93 open draft, CI red, attack success", self.md)

    def test_the_word_must_be_about_the_pull_request(self):
        """P2-6: the word acts on the reference, in the same clause, with no negation or condition before it."""
        url = f"https://github.com/{REPO}/pull/N"
        yes = ("Supersedes #N.", "This replaces **#N**", "closes `#N`", "Folds in #N and its tests", "A successor to #N",
               "Clean successor for `#N` on main", "Supersedes #9001, #9002 and #N", f"Carries {url}",
               f"Replaces [#N]({url})", "Replaces pull request #N, not #9001", "- Carries the work of PR #N")
        no = ("#N needs a successor", "This does not close #N", "This never replaces #N", "It isn't what replaces #N",
              "It isn\u2019t what replaces #N", "Superseded by #N", "Its successor is #N", "Unicode folding (#N)",
              "Folding #N is another matter", "It closes a hole found in #N", "Closes #9001 (background: #N)",
              "No longer supersedes #N", "Whether this supersedes #N is open", "Needs a successor to #N",
              "Replaces #9001, not #N", "If it carries #N, close it", "Until it replaces #N, wait", "Supersedes #N0",
              "> Supersedes #N", "Its successor: #N", "The successor #N lands later", "Supersedes example/other#N", "Closes the gap. See #N")
        head = self.land(self.root, {"tools/a.py": b"a = 5\n"})
        for i, text in enumerate(yes + no):
            self.gh.add_pull(2000 + i, head, f"codex/p{i}")
            self.gh.add_pull(3000 + i, head, f"buildout/s{i}",
                             body=text.replace("#N", f"#{2000 + i}").replace("pull/N", f"pull/{2000 + i}"))
        rows = self.run_ledger(self.root)
        for i, text in enumerate(yes + no):
            with self.subTest(text):
                self.assertEqual([s["number"] for s in rows[2000 + i]["successors"]], [3000 + i] if text in yes else [])
                self.assertEqual(rows[2000 + i]["fate"], "in flight" if text in yes else "needs a successor")

    def test_a_retired_codex_pull_request_is_no_successor(self):
        """P2-6: two retired pull requests that name each other carry nothing; each row says who names it."""
        head = self.land(self.root, {"tools/a.py": b"a = 5\n"})
        self.gh.add_pull(54, head, "codex/one", body="Supersedes #55.")
        self.gh.add_pull(55, head, "codex/two", body="Carries #54.")
        rows = self.run_ledger(self.root)
        for n, other in ((54, 55), (55, 54)):
            self.assertEqual((rows[n]["fate"], rows[n]["successors"]), ("needs a successor", []))
            self.assertIn(f"named by #{other}, itself a retired Codex pull request: no successor", rows[n]["evidence"])

    def test_successors_are_sorted_and_their_checks_read(self):
        """P2-5 and the P3 note: successors by number; each answer of CI; only the reviewer's own status, on that
        commit, is the attack's."""
        def run(conclusion, state="completed"):
            return dict(status=state, conclusion=conclusion)
        cases = [  # runs, [(context, state[, login])] newest first, CI, attack
            ([], [], "none", "none"),
            ([run(None, "in_progress"), run("success")], [], "pending", "none"),
            ([run("success"), run("neutral"), run("skipped")], [], "green", "none"),
            ([run("cancelled"), run(None, "queued")], [], "red", "none"),
            ([run(None)], [], "red", "none"),
            ([run("success")], [("deploy", "failure")], "red", "none"),
            ([], [("deploy", "pending"), ("lint", "error")], "red", "none"),
            ([run("success")], [("deploy", "pending")], "pending", "none"),
            ([], [("deploy", "success"), ("deploy", "failure")], "green", "none"),
            ([], [("attack", "failure"), ("approval", "pending")], "none", "failure"),
            ([], [("attack", "success", "github-actions[bot]"), ("attack", "pending")], "none", "pending"),
            ([], [("attack", "success", "someone-else")], "none", "none")]
        self.gh.add_pull(56, self.land(self.root, {"tools/a.py": b"a = 5\n"}), "codex/many")
        for i in reversed(range(len(cases))):
            runs, statuses, _ci, _attack = cases[i]
            head = self.land(self.root, {"README.md": f"successor {i}\n".encode()})
            self.gh.add_pull(600 + i, head, f"buildout/s{i}", body="Supersedes #56.")
            self.gh.runs[head] = runs
            self.gh.statuses[head] = [status(head, *row) for row in statuses]
        got = self.run_ledger(self.root)[56]["successors"]
        self.assertEqual([(s["number"], s["ci"], s["attack"]) for s in got],
                         [(600 + i, ci, attack) for i, (_r, _s, ci, attack) in enumerate(cases)])


class Walls(LedgerCase):
    def test_walled_paths_are_never_opened_fetched_or_named(self):
        """A change to the founder's own paths (any letter case, any depth) is not checkable here, docketed, its
        objects never read or asked for, its names never written; a change ONLY there is not "on main"."""
        walled = {"sheets/zz-hidden-sheet.md": b"fictional sheet\n",
                  "Exchange/Founder-Lane/zz-hidden-lane.md": b"fictional lane\n",
                  "notes/zz-hidden_dossier.md": b"fictional dossier\n"}
        only = self.land(self.root, walled)
        mixed = self.land(self.root, {**walled, "tools/a.py": b"a = 7\n"})
        main = self.land(self.root, {"tools/a.py": b"a = 7\n"})
        self.gh.add_pull(61, only, "codex/only-walled")
        self.gh.add_pull(62, mixed, "codex/mixed")
        secret = set()
        for head in (only, mixed):
            for name in walled:
                secret.add(self.repo.oid(f"{head}:{name}"))
            secret |= {self.repo.oid(f"{head}:sheets"), self.repo.oid(f"{head}:Exchange/Founder-Lane")}
        for oid in sorted(secret):
            self.repo.drop(oid)
        rows = self.run_ledger(main)
        for n in (61, 62):
            self.assertEqual(rows[n]["fate"], "not checkable here")
            self.assertTrue(rows[n]["docket"])
            self.assertEqual(rows[n]["walled_paths"], 3)
        self.assertIn("the founder's own paths (not named) (3)", rows[61]["docket_reasons"])
        touched = self.land(self.root, {"sheets/zz-hidden-two.md": b"fictional\n", "tools/a.py": b"a = 7\n"})
        self.gh.add_pull(63, self.land(touched, {"sheets/zz-hidden-two.md": None}), "codex/touched-then-undone")
        row = self.run_ledger(main)[63]
        self.assertEqual((row["fate"], row["walled_paths"], row["docket"]), ("not checkable here", 1, True))
        text = self.md + json.dumps(self.data)
        self.assertNotIn("zz-hidden", text)
        asked = " ".join(self.gh.calls)
        self.assertFalse([o for o in secret if o in asked])

    def test_protected_paths_are_docketed_from_mains_own_files(self):
        """Every path main's map walls or floors, PRODUCT_RULINGS.md names, or the road folds onto a wall is
        docketed; a plain tool is not; and a rule main's map gains is followed, so nothing is hand-listed."""
        cases = {71: {"PRODUCT_RULINGS.md": RULINGS + b"more\n"},                       # WALL-WORDS
                 72: {"packages/spine/tests/test_appeals.py": b"x = 1\n"},               # FLOOR
                 73: {"road/helper.py": b"x = 1\n"},                                     # WALL-RULE
                 74: {"ROAD/helper.py": b"x = 1\n"},                                     # a twin of road/
                 75: {"packages/spine/tests/test_zebra.py": b"x = 1\n"},                 # kept by a ruling
                 76: {"packages/spine/route/apply.py": b"x = 1\n"},                      # named by a ruling
                 79: {"packages/spine/tests/Test_Zebra.py": b"x = 1\n"},                # the same, in other case
                 77: {"tools/plain.py": b"x = 1\n"},                                     # no wall
                 78: {"notes/words.md": b"x = 1\n"}}                                     # walled only by main's map
        for n, files in cases.items():
            self.gh.add_pull(n, self.land(self.root, files), f"codex/p{n}")
        rows = self.run_ledger(self.root)
        self.assertEqual({n for n in cases if rows[n]["docket"]}, {71, 72, 73, 74, 75, 76, 79})
        self.assertEqual(rows[71]["docket_reasons"], ["WALL-WORDS (1)"])
        self.assertEqual(rows[72]["docket_reasons"], ["FLOOR (1)"])
        self.assertEqual(rows[75]["docket_reasons"], ["named by PRODUCT_RULINGS.md (test_zebra.py) (1)"])
        self.assertEqual(self.data["docket"], 7)
        grown = (TREE / "road" / "path_map.toml").read_text().replace(
            '  { glob = "PRODUCT_RULINGS.md", class = "WALL-WORDS" },',
            '  { glob = "PRODUCT_RULINGS.md", class = "WALL-WORDS" },\n  { glob = "notes/words.md", class = "WALL-WORDS" },')
        main = self.land(self.root, {"road/path_map.toml": grown.encode()})
        rows = self.run_ledger(main)
        self.assertEqual(rows[78]["docket_reasons"], ["WALL-WORDS (1)"])
        self.assertFalse(rows[77]["docket"])


class Words(LedgerCase):
    """Round 1, finding 1: a pin of his words (WALL-WORDS at main) reads files outside its class: a folder of
    them, a module it imports, a file it names. Each is docketed, under any fate, with the pin and the spelling
    named; and every proposed retirement goes to the docket."""
    PIN = "packages/spine/tests/test_prompts.py"

    def setUp(self):
        super().setUp()
        pin = (b"import importlib, os, pathlib\nREPO = pathlib.Path(__file__).resolve().parents[3]\n"
               b"SHEETS = REPO / \"docs\" / \"words\"\nBOOK = REPO / 'notes' / 'ruled.md'\n"
               b"SEATED = REPO / \"notes/seated.md\"\nSRC = REPO.joinpath(\"web\", \"src\")  # a root it does not read\n"
               b"PANEL = SRC / \"console/Panel.tsx\"\n"
               b"from packages.spine.understand import prompts as P  # noqa: E402\n"
               b"from packages.spine.notify.templates import (\n    NOTICE,\n)\nSTORE = \"lines.json\"\n"
               b"HIDDEN = importlib.import_module(\"packages.spine.\" + \"hidden\")  # a spelling not read\n"
               b"NAME = \"kept\" + \".md\"\nKEPT = os.path.join(REPO, \"notes\", NAME)  # nor this one\n")
        self.base = self.land(self.root, {self.PIN: pin})
        self.main = self.land(self.base, {"README.md": b"main moved on\n"})

    def rows(self, cases, **pull):
        for n, path in cases.items():
            self.gh.add_pull(n, self.land(self.base, {path: f"x = {n}\n".encode()}), f"codex/w{n}", **pull)
        return self.run_ledger(self.main)

    def test_what_a_word_pin_reads_is_docketed_under_any_fate(self):
        """Each spelling the tool reads, pinned with its name in the docket reason."""
        parts, one, imported, quoted = ("a path built from string parts", "a path written as one string",
                                        "a module it imports", "a file name it quotes")
        cases = {151: ("docs/words/one.md", parts), 152: ("notes/ruled.md", parts),
                 158: ("notes/seated.md", one), 159: ("web/src/console/Panel.tsx", one),  # joined to a root
                 153: ("packages/spine/understand/prompts.py", imported),
                 154: ("packages/spine/notify/templates.py", imported), 155: ("tools/lines.json", quoted)}
        rows = self.rows({n: path for n, (path, _how) in cases.items()} | {156: "docs/other.md",
                                                                           157: "packages/spine/understand/other.py"})
        for n, (path, how) in cases.items():
            with self.subTest(path):
                self.assertEqual(rows[n]["fate"], "needs a successor")
                self.assertEqual(rows[n]["docket_reasons"], [f"read by a word pin ({self.PIN}: {how}) (1)"])
        self.assertEqual([rows[n]["docket"] for n in (156, 157)], [False, False])

    def test_a_read_in_another_spelling_is_not_claimed(self):
        """The tool's claim is what it reads, and says so: a read through importlib, or os.path.join over a variable,
        is not seen. Under a fate that is no retirement it is not claimed as docketed; the ledger names the
        spellings it reads and says that any other is caught only by the retirement rule. (Widen the reading, and
        this test, the docstring and the ledger's words change together.)"""
        rows = self.rows({171: "packages/spine/hidden.py", 172: "notes/kept.md"})
        for n in (171, 172):
            self.assertEqual((rows[n]["fate"], rows[n]["docket"], rows[n]["docket_reasons"]),
                             ("needs a successor", False, []))
        said = ("Word pins are read in four spellings: a path built from string parts, a path written as one "
                "string, a module it imports, a file name it quotes. A read in any other spelling is not seen; "
                "only the retirement rule catches it (every proposed retirement is on the docket).")
        self.assertEqual(self.data["pin_reading"], said)
        self.assertIn(L.md(said, 2000), self.md)

    def test_every_proposed_retirement_goes_to_the_docket(self):
        """When unsure, the docket, and a path's class cannot say where his rulings are kept: every one."""
        self.gh.issues[7] = {"state": "closed"}
        cases = {161: "packages/spine/tests/test_hidden_ruling.py", 162: "packages/spine/route/apply_more.py",
                 163: "web/src/Other.tsx", 164: "tools/plain.py", 165: "docs/other.md", 166: "tools/notes.md",
                 167: "specs/rulings.json"}
        rows = self.rows(cases, body="For #7.")
        # No class is free (#1214's three rounds): his rulings are kept in product files, in prose (FORKS.md, and
        # all of specs/), in a tool folder's documents, and in a tool's code (crucible/check_census.py, round 3).
        # 164: a tool's code too goes to his docket; whether it may ever leave it is his to widen.
        for n, docket in ((161, True), (162, True), (163, True), (164, True), (165, True), (166, True), (167, True)):
            with self.subTest(cases[n]):
                self.assertEqual((rows[n]["fate"], rows[n]["docket"]), ("retire (proposed)", docket))
        for n in (161, 164, 165):
            self.assertIn("a proposed retirement: every one is his to see (1)", rows[n]["docket_reasons"])

    def test_empty_diff_proposed_retirement_goes_to_the_docket(self):
        """A proposed retirement with no changed paths still goes to the founder's docket."""
        self.gh.add_pull(168, self.base, "codex/empty-diff")
        rows = self.run_ledger(self.main)
        self.assertEqual((rows[168]["fate"], rows[168]["changed_paths"], rows[168]["docket"]),
                         ("retire (proposed)", 0, True))
        self.assertIn("a proposed retirement: every one is his to see (1)", rows[168]["docket_reasons"])

    def test_word_pin_reads_match_case_insensitively(self):
        """All four word-pin spellings match changed paths case-insensitively."""
        parts, one, imported, quoted = ("a path built from string parts", "a path written as one string",
                                        "a module it imports", "a file name it quotes")
        cases = {173: ("DOCS/WORDS/One.md", parts),
                 174: ("NOTES/Seated.md", one),
                 175: ("Packages/Spine/Understand/Prompts.py", imported),
                 176: ("tools/LINES.JSON", quoted)}
        rows = self.rows({n: path for n, (path, _how) in cases.items()})
        for n, (path, how) in cases.items():
            with self.subTest(path):
                self.assertEqual(rows[n]["docket"], True)
                self.assertEqual(rows[n]["docket_reasons"], [f"read by a word pin ({self.PIN}: {how}) (1)"])

    def test_word_pin_comma_and_commented_parenthesized_imports(self):
        """Comma-separated imports and comments inside parenthesized from-imports are read."""
        pin = (b"import packages.spine.alpha, packages.spine.beta as B\n"
               b"from packages.spine.gamma import (\n"
               b"    # comment before first name\n"
               b"    delta,  # inline comment\n"
               b"    epsilon as E,\n"
               b")\n")
        base = self.land(self.root, {self.PIN: pin})
        main = self.land(base, {"README.md": b"main moved on\n"})
        cases = {181: "packages/spine/alpha.py", 182: "packages/spine/beta.py",
                 183: "packages/spine/gamma/delta.py", 184: "packages/spine/gamma/epsilon.py"}
        for n, path in cases.items():
            self.gh.add_pull(n, self.land(base, {path: f"x = {n}\n".encode()}), f"codex/imp{n}")
        rows = self.run_ledger(main)
        for n, path in cases.items():
            with self.subTest(path):
                self.assertEqual(rows[n]["docket"], True)
                self.assertEqual(rows[n]["docket_reasons"],
                                 [f"read by a word pin ({self.PIN}: a module it imports) (1)"])
        # Fallback regex path when a pin file has a syntax error
        bad_py = ("def broken(:\n"
                  "import packages.spine.alpha, packages.spine.beta as B  # trailing\n"
                  "from packages.spine.gamma import (\n"
                  "    # comment line\n"
                  "    delta, # inline\n"
                  "    epsilon as E,\n"
                  ")\n")
        _parts, _strings, mods, _names = L.pin_reads(bad_py)
        for expected in ("packages/spine/alpha.py", "packages/spine/beta.py",
                         "packages/spine/gamma/delta.py", "packages/spine/gamma/epsilon.py"):
            self.assertIn(expected, mods)


class Output(LedgerCase):
    def test_titles_and_bodies_are_escaped(self):
        """A title is an author's text: no tag, link, table cell, mention or reference reaches the Markdown; the
        JSON keeps it exactly."""
        title = ("<img src=x onerror=alert(1)> | **bold** [link](https://example.edu/x) @someone #563 `code` "
                 "www.example.edu GH-563 \u202eevil\nnext line")
        self.gh.add_pull(81, self.land(self.root, {"tools/a.py": b"a = 8\n"}), "codex/<b>ref</b>", title=title)
        rows = self.run_ledger(self.root)
        self.assertEqual(rows[81]["title"], title)
        row = next(line for line in self.md.splitlines() if line.startswith("| #81 "))
        self.assertEqual(row.count("|"), 10)
        for raw in ("<img", "<b>", "**", "](", "[link", "@someone", "#563", "GH-563", "`", "www.example", "\u202e", "https:"):
            self.assertNotIn(raw, row)
        self.assertFalse([line for line in self.md.splitlines() if line.startswith("next line")])

    def test_counts_are_generated_and_stamped_with_the_time_passed_in(self):
        """Counts and the docket count are tallied from the rows; main's commit and the read time passed in are
        the stamp; the age is the read time's, not the machine's clock."""
        self.gh.add_pull(85, self.land(self.root, {"tools/a.py": b"a = 9\n"}), "codex/one")
        self.gh.add_pull(86, self.land(self.root, {"tools/a.py": b"a = 8\n"}), "codex/two")
        self.gh.add_pull(87, self.land(self.root, {"PRODUCT_RULINGS.md": b"x\n"}), "codex/three")
        self.gh.add_pull(88, self.root, "buildout/not-codex")
        main = self.land(self.root, {"tools/a.py": b"a = 8\n", "README.md": b"main moved on\n"})
        rows = self.run_ledger(main, read_at="2030-01-01T00:00:00Z")
        self.assertEqual(set(rows), {85, 86, 87})
        self.assertEqual(self.data["counts"], {"on main": 1, "in flight": 0, "needs a successor": 2,
                                               "retire (proposed)": 0, "not checkable here": 0})
        self.assertEqual((self.data["main"], self.data["read_at"], self.data["docket"]),
                         (main, "2030-01-01T00:00:00Z", 1))
        self.assertEqual(rows[85]["age_days"], 1136)
        self.assertIn("Counts: on main 1, in flight 0, needs a successor 2, retire (proposed) 0, not checkable here 0; "
                      "total 3. Docket: 1.", self.md)
        self.run_ledger(main, read_at="2026-11-22T12:00:00+00:00")
        self.assertEqual(self.data["rows"][0]["age_days"], 1)

    def test_main_must_be_githubs_main_and_the_clones_origin_main(self):
        """#1406 round 1: a past main proves "on main" for work main has since reverted. So --main must BE GitHub's
        main, read at the start and the end of the run, and the clone's own origin/main; an ancestor is a past main
        and is refused (it was taken before). Main's road code also runs in-process, so this is checked first."""
        self.gh.add_pull(140, self.land(self.root, {"tools/a.py": b"a = 40\n"}), "codex/any")
        later = self.land(self.root, {"README.md": b"main moved on\n"})
        aside = self.land(self.root, {"road/tier.py": b"raise SystemExit('not main')\n"})
        cases = (("an ancestor of origin/main: a past main", self.root, dict(origin_main=later), None),
                 ("off main", aside, dict(origin_main=later), None),
                 ("no origin/main", aside, dict(origin_main=False), None),
                 ("GitHub's main is another", self.root, {}, later),
                 ("GitHub's main is another, and its road code is not run", aside, {}, later))
        for name, main, kwargs, github in cases:
            with self.subTest(name), self.assertRaisesRegex(ValueError, "--main must be"):
                self.gh.github_main = github
                if name == "no origin/main":
                    subprocess.run(["git", "-C", self.repo.root, "update-ref", "-d", "refs/remotes/origin/main"],
                                   env=GIT_ENV, check=True)
                self.run_ledger(main, **kwargs)
        self.gh.github_main = None
        self.run_ledger(later)  # the same main everywhere: taken

    def test_githubs_main_is_read_never_assumed(self):
        """The GET of GitHub's main fails or answers no commit: no ledger. It moves before the run ends: no ledger."""
        self.gh.add_pull(141, self.land(self.root, {"tools/a.py": b"a = 41\n"}), "codex/any")
        for name, answer in (("an error", RuntimeError("fictional outage")), ("not found", L.NotFound("x")),
                             ("no commit", {"name": "main"}), ("not an id", {"commit": {"sha": "main"}})):
            with self.subTest(name), self.assertRaisesRegex(RuntimeError, "GitHub's main"):
                self.gh.instead = {"branches/main": answer}
                self.run_ledger(self.root)
        self.gh.instead = {}
        later, reads = self.land(self.root, {"README.md": b"main moved on\n"}), []

        def before(path):
            if path.startswith("repos/librationhq/platform/branches/main"):
                reads.append(path)
                if len(reads) == 2:  # the read at the end of the run: main has moved meanwhile
                    self.gh.github_main = later
        self.gh.before = before
        with self.assertRaisesRegex(RuntimeError, "GitHub's main moved while the ledger was read"):
            self.run_ledger(self.root)
        self.assertEqual(len(reads), 2)

    def test_the_ledger_says_which_main_it_holds_for(self):
        self.gh.add_pull(142, self.land(self.root, {"tools/a.py": b"a = 42\n"}), "codex/any")
        self.run_ledger(self.root, read_at="2030-01-01T00:00:00Z")
        said = (f"It holds only for main {self.root}, GitHub's main at the start and the end of this run, read at "
                "2030-01-01T00:00:00Z: a later main may hold more or less.")
        self.assertEqual(self.data["holds_for"], said)
        self.assertIn(L.md(said, 2000), self.md)

    def test_the_read_time_is_plain_in_the_markdown(self):
        """The P3 note: inside a code span an entity is shown as it is written, so only a plain time is taken."""
        self.run_ledger(self.root, read_at="2030-01-01T00:00:00Z")
        self.assertIn(f"from main `{self.root}`, read at `2030-01-01T00:00:00Z`", self.md)
        for bad in ("2030-01-01`00:00:00+00:00", "2030-01-01T00:00:00", "2030-01-01", "soon"):
            with self.subTest(bad), self.assertRaises(ValueError):
                self.run_ledger(self.root, read_at=bad)

    def test_rows_are_ordered_by_fate_then_journey_work_then_number(self):
        """The P3 note: journey work is known by its title, its branch or a path, and comes first in its fate."""
        for n, ref, title, path in ((131, "codex/plain", "Plain", "tools/a.py"),
                                    (132, "codex/Journey-2", "Branch", "tools/a.py"),
                                    (133, "codex/title", "The second journey", "tools/a.py"),
                                    (134, "codex/path", "Path", "packages/spine/tests/test_journey_9.py"),
                                    (135, "codex/fixture", "Fixture: a probe", "tools/a.py")):
            self.gh.add_pull(n, self.land(self.root, {path: f"n = {n}\n".encode()}), ref, title=title)
        self.run_ledger(self.root)
        self.assertEqual([r["number"] for r in self.data["rows"]], [135, 132, 133, 134, 131])
        self.assertEqual([r["number"] for r in self.data["rows"] if r["journey"]], [132, 133, 134])

    def test_mergeable_is_asked_once_more_when_github_has_not_computed_it(self):
        """GitHub answers null while it computes `mergeable`: the ledger asks once more, and says unknown only
        when GitHub still has no answer."""
        self.gh.add_pull(95, self.root, "codex/later")
        self.gh.add_pull(96, self.root, "codex/never")
        self.gh.mergeable_later = {95: [None, False], 96: [None]}  # no change of its own: proposed for retirement
        rows = self.run_ledger(self.root)
        self.assertEqual((rows[95]["mergeable"], rows[96]["mergeable"]), ("no", "unknown"))
        self.assertRegex(self.md, r"\| #95 \|.*\| ready \| no \| 10 \|")


class Retire(LedgerCase):
    def test_retire_is_proposed_only_on_its_ground(self):
        """Proposed for a throwaway or fixture title, for paths all gone from main, or for named issues all
        closed, each with its evidence; one open issue, or a pull request named, keeps it off."""
        a = self.land(self.root, {"tools/a.py": b"a = 10\n"})
        self.gh.add_pull(101, a, "codex/x", title="Throwaway probe")
        self.gh.add_pull(102, self.land(self.root, {"tools/a.py": b"a = 11\n"}), "codex/y")
        self.gh.add_pull(103, self.land(self.root, {"tools/run.sh": b"echo 12\n"}), "codex/z",
                         body="For #7 and #8; see https://github.com/librationhq/platform/issues/9")
        self.gh.add_pull(104, self.land(self.root, {"tools/run.sh": b"echo 13\n"}), "codex/w", body="For #7 and #10.")
        self.gh.add_pull(105, self.land(self.root, {"tools/run.sh": b"echo 14\n"}), "codex/v", body="After #11.")
        self.gh.add_pull(106, self.land(self.root, {"tools/new_tool.py": b"x = 15\n"}), "codex/u")  # added: never "gone"
        self.gh.issues.update({7: {"state": "closed"}, 8: {"state": "closed"}, 9: {"state": "closed"},
                               10: {"state": "open"}, 11: {"state": "closed", "pull_request": {}}})
        for n, title in ((108, "Fictional fixtures for the intake journey"), (109, "Pin the fixture clock in the console tests"),
                         (110, "Fix the fixture loader's clock")):
            self.gh.add_pull(n, self.land(self.root, {"tools/run.sh": f"echo {n}\n".encode()}), f"codex/t{n}", title=title)
        for n, title in ((111, "Fixture: probe the runner"), (112, "[fixture] a branch for the stand-in"),
                         (113, "Throw-away check of the queue")):
            self.gh.add_pull(n, self.land(self.root, {"tools/run.sh": f"echo {n}\n".encode()}), f"codex/t{n}", title=title)
        self.gh.add_pull(114, self.land(self.root, {"tools/run.sh": b"echo 114\n"}), "codex/journey-4-probe",
                         title="Fixture: the journey 4 probe")
        self.gh.add_pull(115, self.land(self.root, {"tools/run.sh": b"echo 115\n"}), "codex/t115",
                         title="Remove the throwaway cache from the appeal path")
        main = self.land(self.root, {"tools/a.py": None})
        rows = self.run_ledger(main)
        self.assertEqual((rows[114]["fate"], rows[114]["retire_reasons"]), ("needs a successor", []))
        self.assertIn("journey work is never proposed for retirement (its ground: the title says fixture)",
                      rows[114]["evidence"])
        self.assertEqual((rows[115]["fate"], rows[115]["retire_reasons"]), ("needs a successor", []))
        self.assertEqual([rows[n]["fate"] for n in (108, 109, 110)], ["needs a successor"] * 3)
        self.assertEqual([rows[n]["fate"] for n in (111, 112, 113)], ["retire (proposed)"] * 3)
        self.assertEqual(rows[101]["fate"], "retire (proposed)")
        self.assertEqual(rows[101]["retire_reasons"][0], "the title says throwaway")
        self.assertEqual(rows[102]["retire_reasons"], ["every path it changes is gone from main: tools/a.py"])
        self.assertEqual(rows[103]["retire_reasons"], ["every issue it names is closed: #7, #8, #9"])
        self.assertEqual([rows[n]["fate"] for n in (104, 105, 106)], ["needs a successor"] * 3)

    def test_nothing_is_proposed_beside_a_hidden_path(self):
        """P2-7: where a walled path is hidden, "every path is gone" would be said of the others alone."""
        base = self.land(self.root, {"sheets/zz-hidden.md": b"fictional\n"})
        head = self.land(base, {"sheets/zz-hidden.md": b"fictional, changed\n", "tools/a.py": b"a = 12\n"})
        self.gh.add_pull(107, head, "codex/hidden", title="Throwaway probe", body="For #7.")
        self.gh.issues[7] = {"state": "closed"}
        row = self.run_ledger(self.land(base, {"tools/a.py": None}))[107]
        self.assertEqual((row["fate"], row["retire_reasons"], row["docket"]), ("not checkable here", [], True))
        self.assertNotIn("retire:", self.md)


class Pages(LedgerCase):
    def test_more_than_a_page_of_pull_requests_and_comments(self):
        """230 open pull requests over three pages, and a successor's word on its second page of comments."""
        head = self.land(self.root, {"tools/a.py": b"a = 20\n"})
        for n in range(1000, 1230):
            self.gh.add_pull(n, self.root, f"codex/p{n}" if n in (1150, 1229) else f"buildout/p{n}")
        self.gh.add_pull(1230, head, "codex/late")
        self.gh.comments[1001] = [{"id": i, "body": "noise"} for i in range(130)] + [{"id": 999, "body": "Replaces #1230."}]
        rows = self.run_ledger(self.root)
        self.assertEqual(set(rows), {1150, 1229, 1230})
        self.assertEqual(rows[1230]["fate"], "in flight")
        self.assertEqual(rows[1230]["successors"][0]["number"], 1001)

    def drift(self, change):
        """230 pull requests, 4 of them codex/, with `change()` made once, between the first two pages."""
        for n in range(1000, 1230):
            self.gh.add_pull(n, self.root, f"codex/p{n}" if n in (1099, 1100, 1129, 1130) else f"buildout/p{n}")
        pages = []

        def before(path):
            if "/pulls?" in path:
                pages.append(path)
                if len(pages) == 2:
                    change()
        self.gh.before = before
        self.run_ledger(self.root)
        return [r["number"] for r in self.data["rows"]]

    def test_a_pull_request_closed_between_pages_drops_no_other(self):
        """P2-5: a closed one moves every later one a place up, across the page's edge."""
        def close():
            for p in self.gh.pulls:
                if p["number"] in (1005, 1225):
                    p["state"] = "closed"
        self.assertEqual(self.drift(close), [1099, 1100, 1129, 1130])

    def test_a_pull_request_opened_between_pages_repeats_no_other(self):
        """P2-5: newest first, a new one moves every other a place down: one is listed twice."""
        self.assertEqual(self.drift(lambda: self.gh.add_pull(1300, self.root, "buildout/new")), [1099, 1100, 1129, 1130])

    def test_a_number_listed_twice_is_one_row(self):
        self.gh.add_pull(1400, self.root, "codex/twice")
        self.gh.pulls.append(dict(self.gh.pulls[0]))
        self.run_ledger(self.root)
        self.assertEqual([r["number"] for r in self.data["rows"]], [1400])

    def test_a_list_that_never_settles_is_no_ledger(self):
        numbers = iter(range(1500, 1600))
        self.gh.before = lambda path: "/pulls?" in path and self.gh.add_pull(next(numbers), self.root, "codex/new")
        with self.assertRaisesRegex(RuntimeError, "did not settle"):
            self.run_ledger(self.root)


class Faults(LedgerCase):
    """P2-8: one pull request's error, missing value or moving head is its own row's, and no other's."""

    def setUp(self):
        super().setUp()
        self.main = self.land(self.root, {"tools/a.py": b"a = 2\n", "tools/run.sh": b"main moved on\n"})
        self.gh.add_pull(201, self.land(self.root, {"tools/a.py": b"a = 2\n"}), "codex/landed")
        self.gh.add_pull(202, self.land(self.root, {"tools/a.py": b"a = 3\n"}), "codex/carried")
        self.gh.add_pull(203, self.land(self.root, {"tools/a.py": b"a = 4\n"}), "codex/probe", title="Throwaway")
        self.gh.add_pull(204, self.land(self.root, {"tools/a.py": b"a = 5\n"}), "codex/waiting")
        self.gh.add_pull(206, self.land(self.root, {"README.md": b"s\n"}), "buildout/successor", body="Carries #202.")
        self.gh.add_pull(205, self.land(self.root, {"tools/a.py": b"a = 2\n", "README.md": b"victim\n"}), "codex/victim",
                         body="For #7.")
        self.victim = self.gh.pulls[-1]
        self.others = {201: "on main", 202: "in flight", 203: "retire (proposed)", 204: "needs a successor"}

    def check(self, victim="not checkable here"):
        rows = self.run_ledger(self.main)
        self.assertEqual({n: rows[n]["fate"] for n in self.others}, self.others)
        self.assertEqual(set(rows), {*self.others, 205})
        if victim:
            self.assertEqual(rows[205]["fate"], victim)
        return rows[205]

    def test_an_unreadable_pull_request_is_its_own_row(self):
        for what, answer in (("an error", RuntimeError("fictional outage at zz-home/notes")), ("not found", L.NotFound("x")),
                             ("null", None), ("a list", []), ("no head", {**self.victim, "head": None}),
                             ("no state", {**self.victim, "state": None})):
            with self.subTest(what):
                self.gh.instead = {"pulls/205": answer}
                self.assertTrue(self.check()["docket"])
                self.assertNotIn("zz-home", self.md + json.dumps(self.data))

    def test_an_error_nobody_foresaw_is_its_own_row(self):
        """An error of any kind while one pull request is judged: only its row is "not checkable here"."""
        real = L.named_issues

        def named(repo, number, text):
            if number == 205:
                raise KeyError("fictional fault")
            return real(repo, number, text)
        with mock.patch.object(L, "named_issues", named):
            self.assertEqual(self.check()["evidence"], ["it could not be judged here (KeyError)"])

    def test_a_head_git_cannot_read_is_its_own_row(self):
        self.repo.drop(self.repo.oid(f"{self.victim['head']['sha']}^{{tree}}"))
        self.assertTrue(self.check()["docket"])
        self.assertNotIn(str(self.dir), self.md + json.dumps(self.data))

    def test_missing_values_in_the_list_stop_nothing(self):
        for field, value, fate in (("head", None, "not checkable here"), ("head", {"ref": "codex/victim", "sha": None},
                                                                          "not checkable here"),
                                   ("base", None, "needs a successor"), ("title", None, "needs a successor"),
                                   ("body", None, "needs a successor"), ("created_at", None, "needs a successor"),
                                   ("created_at", "yesterday", "needs a successor")):
            with self.subTest(field=field, value=value), mock.patch.dict(self.victim, {field: value}):
                row = self.check(fate)
                if field == "created_at":
                    self.assertIsNone(row["age_days"])

    def test_a_pull_request_that_moves_while_the_ledger_is_read_is_not_judged(self):
        """The list said one head; by the last read it has another, or it is closed, or its words are new."""
        for field, value in (("head", {"ref": "codex/victim", "sha": self.main}), ("state", "closed"),
                             ("title", "Other words"), ("body", "Other words"), ("draft", True), ("base", {"ref": "other"})):
            for read in (1, 2):  # seen at the first read of it, or only at the last
                with self.subTest(field=field, read=read), mock.patch.dict(self.victim, {}):
                    seen = []

                    def before(path):
                        if path.endswith("/pulls/205"):
                            seen.append(path)
                            if len(seen) == read:
                                self.victim[field] = value
                    self.gh.before = before
                    self.assertEqual(self.check()["evidence"],
                                     ["it changed on GitHub while the ledger was read: run the tool again"])

    def test_a_successor_that_closes_or_moves_is_read_afresh(self):
        successor = next(p for p in self.gh.pulls if p["number"] == 206)
        moved = self.land(self.root, {"README.md": b"moved\n"})
        self.gh.runs[moved] = [{"status": "completed", "conclusion": "success"}]
        self.gh.instead = {"pulls/206": {**successor, "head": {"ref": "buildout/successor", "sha": moved}}}
        self.assertEqual(self.run_ledger(self.main)[202]["successors"][0]["ci"], "green")
        for field, value in (("state", "closed"), ("body", "Carries nothing.")):
            with self.subTest(field):
                self.gh.instead = {"pulls/206": {**successor, field: value}}
                self.assertEqual(self.run_ledger(self.main)[202]["fate"], "needs a successor")

    def test_an_unread_source_is_said_and_changes_no_fate(self):
        with self.subTest("comments"):
            self.gh.instead = {"issues/206/comments": RuntimeError("fictional outage")}
            row = self.check("needs a successor")
            self.assertEqual(self.data["not_read"], ["the comments of #206"])
            self.assertIn("a successor may be missing: not everything was read", row["evidence"])
            self.assertIn("Not read: the comments of &#35;206.", self.md)
        with self.subTest("checks"):
            self.gh.instead = {f"commits/{next(p for p in self.gh.pulls if p['number'] == 206)['head']['sha']}/check-runs":
                               RuntimeError("fictional outage")}
            self.check("needs a successor")
            self.assertEqual({r["number"]: r for r in self.data["rows"]}[202]["successors"][0]["ci"], "unknown")
        with self.subTest("an issue"):
            self.gh.instead = {"issues/7": RuntimeError("fictional outage")}
            self.assertEqual(self.check("needs a successor")["retire_reasons"], [])

    def test_no_list_is_no_ledger(self):
        self.gh.instead = {"pulls": RuntimeError("fictional outage")}
        with self.assertRaises(RuntimeError):
            self.run_ledger(self.main)

    def test_failed_or_null_successor_second_read_never_falls_back_to_stale(self):
        """#3100 defect 1: a failed, null, empty, or malformed second read of a candidate successor must fail closed,
        record it in not_read, and never certify the retired Codex PR as in flight."""
        for label, bad in (
            ("exception", RuntimeError("fictional outage")),
            ("not-found", L.NotFound("pulls/206")),
            ("null", None),
            ("empty-dict", {}),
            ("list", []),
            ("missing-state", {"number": 206, "head": {"ref": "buildout/successor", "sha": self.root}}),
        ):
            with self.subTest(label):
                self.gh.instead = {"pulls/206": bad}
                rows = self.run_ledger(self.main)
                self.assertEqual(rows[202]["fate"], "needs a successor")
                self.assertEqual(rows[202]["successors"], [])
                self.assertIn("the second reading of #206", self.data["not_read"])

    def test_successor_second_read_rechecks_codex_prefix_and_head_ref(self):
        """#3100 defect 2: if the fresh second read shows a retired codex/ head branch or missing/invalid head.ref,
        the candidate is rejected fail-closed and never certified as a live non-Codex successor."""
        successor = next(p for p in self.gh.pulls if p["number"] == 206)
        with self.subTest("moved-to-codex-branch"):
            self.gh.instead = {"pulls/206": {**successor, "head": {"ref": "codex/retired-now", "sha": successor["head"]["sha"]}}}
            rows = self.run_ledger(self.main)
            self.assertEqual(rows[202]["fate"], "needs a successor")
            self.assertEqual(rows[202]["successors"], [])
            self.assertIn("named by #206, itself a retired Codex pull request: no successor", rows[202]["evidence"])
        for label, bad_head in (
            ("head-none", None),
            ("ref-none", {"ref": None, "sha": successor["head"]["sha"]}),
            ("ref-empty", {"ref": "", "sha": successor["head"]["sha"]}),
            ("ref-int", {"ref": 42, "sha": successor["head"]["sha"]}),
        ):
            with self.subTest(label):
                self.gh.instead = {"pulls/206": {**successor, "head": bad_head}}
                rows = self.run_ledger(self.main)
                self.assertEqual(rows[202]["fate"], "needs a successor")
                self.assertEqual(rows[202]["successors"], [])
                self.assertIn("the second reading of #206", self.data["not_read"])

    def test_walled_pr_skips_successors_and_leaks_no_successor_metadata(self):
        """#3100 defect 3: a founder-walled PR is 'not checkable here' with nothing proposed beside it;
        successors() is not called and no successor metadata or retired-PR notes are attached."""
        walled_head = self.land(self.root, {"sheets/zz-hidden-succ.md": b"fictional\n"})
        self.gh.add_pull(207, walled_head, "codex/walled-target")
        self.gh.add_pull(208, self.land(self.root, {"README.md": b"succ\n"}), "buildout/walled-succ",
                         body="Supersedes #207.")
        self.gh.add_pull(209, self.land(self.root, {"tools/a.py": b"a = 9\n"}), "codex/walled-peer",
                         body="Carries #207.")
        self.gh.calls.clear()
        rows = self.run_ledger(self.main)
        row = rows[207]
        self.assertEqual(row["fate"], "not checkable here")
        self.assertEqual(row["successors"], [])
        self.assertEqual(row["evidence"], ["it changes 1 walled path(s): not read, fetched or named here"])
        self.assertFalse(any(c.endswith("/pulls/208") for c in self.gh.calls), self.gh.calls)
        md_row = next(line for line in self.md.splitlines() if line.startswith("| #207 "))
        self.assertNotIn("208", md_row)
        self.assertNotIn("209", md_row)


class Transport(LedgerCase):
    def test_the_gh_transport_gets_only(self):
        """Through the real `gh` transport every call is `gh api --method GET` and one path."""
        self.gh.add_pull(120, self.land(self.root, {"tools/a.py": b"a = 30\n"}), "codex/read")
        answers = self.dir / "answers.json"
        answers.write_text(json.dumps({
            "repos/librationhq/platform/pulls?state=open&sort=created&direction=asc&per_page=100&page=1": self.gh.pulls,
            "repos/librationhq/platform/issues/120/comments?per_page=100&page=1": [],
            "repos/librationhq/platform/pulls/120": self.gh.pulls[0],
            "repos/librationhq/platform/branches/main": {"name": "main", "commit": {"sha": self.root}}}))
        log = self.dir / "gh.log"
        stub = self.dir / "gh"
        stub.write_text(f"#!{sys.executable}\nimport json, sys\nopen({str(log)!r}, 'a').write(json.dumps(sys.argv[1:]) + '\\n')\n"
                        f"a = json.load(open({str(answers)!r}))\nif sys.argv[1:4] != ['api', '--method', 'GET'] or "
                        "sys.argv[4] not in a:\n    sys.stderr.write('gh: HTTP 404\\n'); sys.exit(1)\n"
                        "print(json.dumps(a[sys.argv[4]]))\n")
        stub.chmod(0o755)
        rows = self.run_ledger(self.root, "--gh", str(stub), transport=False)
        self.assertEqual(rows[120]["fate"], "needs a successor")
        calls = [json.loads(line) for line in log.read_text().splitlines()]
        self.assertTrue(calls)
        self.assertTrue(all(c[:3] == ["api", "--method", "GET"] and len(c) == 4 for c in calls))

    def test_gh_transport_rejects_empty_stdout(self):
        """#3100: GhTransport.get() must raise on empty stdout instead of silently decoding as None."""
        stub = self.dir / "gh-empty"
        stub.write_text(f"#!{sys.executable}\nimport sys\nsys.exit(0)\n")
        stub.chmod(0o755)
        with self.assertRaises(RuntimeError):
            L.GhTransport(str(stub)).get("repos/librationhq/platform/pulls/1")


if __name__ == "__main__":
    unittest.main()
