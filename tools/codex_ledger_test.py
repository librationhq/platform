"""Fictional evidence for tools/codex_ledger.py. Run directly with Python: `python3 tools/codex_ledger_test.py`.

Every test drives the public entry, `codex_ledger.main(argv, transport)`, over a small git repository built in
TMPDIR (main's road/tier.py, road/path_map.toml and the two status programs copied from this tree) and a fake
GitHub that answers GET only. The failure modes, each with the test that witnesses it:

  F1 closed as "on main" with one hunk missing           test_one_missing_hunk_is_not_on_main
  F2 a merged or keyword-less successor taken as proof   test_only_an_open_successor_that_says_so_is_in_flight
  F3 a walled path read, fetched or named                test_walled_paths_are_never_opened_fetched_or_named
  F4 a protected path escapes the docket flag            test_protected_paths_are_docketed_from_mains_own_files
  F5 a title or body injects Markdown or HTML            test_titles_and_bodies_are_escaped
  F6 more than one page of pull requests or comments     test_more_than_a_page_of_pull_requests_and_comments
  F7 a rename or a mode-only change misjudged            test_renames_and_mode_only_changes
  F8 an empty diff mishandled                            test_an_empty_diff_is_nothing_to_carry
  F9 counts by hand, or the wall clock in the logic      test_counts_are_generated_and_stamped_with_the_time_passed_in
  F10 a retirement proposed without its ground           test_retire_is_proposed_only_on_its_ground
  F11 a blob from the API kept without its hash          test_a_missing_blob_is_kept_only_when_it_hashes_to_its_id
  F12 anything but a GET; a head not fetched             test_the_gh_transport_gets_only_and_heads_are_fetched
  F13 GitHub's first null read as the mergeable answer   test_mergeable_is_asked_once_more_when_github_has_not_computed_it
"""
import base64, json, os, subprocess, sys, tempfile, unittest, urllib.parse
from pathlib import Path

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

    def commit(self, parent, files, parents=None):
        """files: {path: bytes | (bytes, mode) | None (remove)} on top of `parent`'s tree."""
        with tempfile.TemporaryDirectory() as folder:
            env = {"GIT_INDEX_FILE": os.path.join(folder, "index")}
            if parent:
                self.git("read-tree", parent, env=env)
            for path, body in files.items():
                if body is None:
                    self.git("update-index", "--force-remove", "--", path, env=env)
                    continue
                data, mode = body if isinstance(body, tuple) else (body, "100644")
                oid = self.git("hash-object", "-w", "--stdin", data=data)
                self.git("update-index", "--add", "--cacheinfo", f"{mode},{oid},{path}", env=env)
            tree = self.git("write-tree", env=env)
        ps = parents if parents is not None else ([parent] if parent else [])
        return self.git("commit-tree", tree, *[x for p in ps for x in ("-p", p)], "-m", "fixture")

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
            "PRODUCT_RULINGS.md": RULINGS, "README.md": b"fictional\n", "tools/long.py": LONG.encode(),
            "tools/a.py": b"a = 1\n", "tools/run.sh": b"echo fixture\n", "packages/spine/b.py": b"b = 1\n"}


class FakeGitHub:
    """GitHub's GET answers for the fixture; it records each path asked."""

    def __init__(self):
        self.pulls, self.comments, self.issues, self.blobs = [], {}, {}, {}
        self.runs, self.statuses, self.calls, self.mergeable_later = {}, {}, [], {}

    def add_pull(self, number, sha, ref, title="A fictional change", body="", state="open", draft=False, **extra):
        self.pulls.append(dict(number=number, title=title, body=body, state=state, draft=draft,
                               head=dict(ref=ref, sha=sha), base=dict(ref="main"), created_at=CREATED,
                               merged_at=extra.get("merged_at"), mergeable=extra.get("mergeable", True),
                               mergeable_state="clean"))

    def get(self, path):
        self.calls.append(path)
        u = urllib.parse.urlsplit(path)
        q = dict(urllib.parse.parse_qsl(u.query))
        parts = u.path.split("/")
        assert parts[:3] == ["repos", "librationhq", "platform"], path
        rest = parts[3:]

        def page(items):
            per, n = int(q.get("per_page", 30)), int(q.get("page", 1))
            return items[(n - 1) * per: n * per]
        if rest == ["pulls"]:
            want = q.get("state", "open")
            return page([p for p in self.pulls if want == "all" or p["state"] == want])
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
        if rest[:2] == ["git", "blobs"]:
            if rest[2] not in self.blobs:
                raise L.NotFound(path)
            return {"encoding": "base64", "content": base64.b64encode(self.blobs[rest[2]]).decode()}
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

    def run_ledger(self, main, *extra, read_at=READ_AT, transport=None):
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
    def test_one_missing_hunk_is_not_on_main(self):
        """F1: a pull request with two hunks, of which main holds one, stays off "on main"; with both it is on main
        even after main moved the file on elsewhere."""
        head = self.land(self.root, {"tools/long.py": lines_with({5: "five, changed\n", 50: "fifty, changed\n"})})
        self.gh.add_pull(11, head, "codex/two-hunks")
        half = self.land(self.root, {"tools/long.py": lines_with({5: "five, changed\n"})})
        rows = self.run_ledger(half)
        self.assertEqual(rows[11]["fate"], "needs a successor")
        self.assertIn("tools/long.py (its reversed diff does not apply to main)", rows[11]["evidence"][0])
        both = self.land(self.root, {"tools/long.py": lines_with({5: "five, changed\n", 50: "fifty, changed\n",
                                                                  30: "thirty, moved on by main\n"})})
        rows = self.run_ledger(both)
        self.assertEqual(rows[11]["fate"], "on main")
        self.assertIn("the reversed diff applies to main", " ".join(rows[11]["evidence"]))

    def test_one_missing_path_of_many_is_not_on_main(self):
        """F1, across files: every path is weighed, not the first one (the missing one sorts last)."""
        head = self.land(self.root, {"tools/a.py": b"a = 2\n", "packages/spine/b.py": b"b = 2\n"})
        self.gh.add_pull(12, head, "codex/two-files")
        main = self.land(self.root, {"packages/spine/b.py": b"b = 2\n"})
        rows = self.run_ledger(main)
        self.assertEqual(rows[12]["fate"], "needs a successor")
        self.assertIn("1 of 2 changed path(s) not proven on main: tools/a.py", rows[12]["evidence"][0])

    def test_renames_and_mode_only_changes(self):
        """F7: a rename is a delete and an add, each proven; a mode-only change is proven by the mode."""
        renamed = self.land(self.root, {"tools/a.py": None, "tools/a2.py": b"a = 1\n"})
        chmod = self.land(self.root, {"tools/run.sh": (b"echo fixture\n", "100755")})
        self.gh.add_pull(21, renamed, "codex/rename")
        self.gh.add_pull(22, chmod, "codex/chmod")
        rows = self.run_ledger(self.land(self.root, {"tools/a2.py": b"a = 1\n"}))  # added, the old one kept
        self.assertEqual(rows[21]["fate"], "needs a successor")
        self.assertIn("tools/a.py (removed by the pull request, still on main)", rows[21]["evidence"][0])
        self.assertEqual(rows[22]["fate"], "needs a successor")
        self.assertIn("tools/run.sh (mode 100755 on the head, 100644 on main)", rows[22]["evidence"][0])
        main = self.land(self.root, {"tools/a.py": None, "tools/a2.py": b"a = 1\n", "README.md": b"moved on\n",
                                     "tools/run.sh": (b"echo fixture\n", "100755")})
        rows = self.run_ledger(main)
        self.assertEqual((rows[21]["fate"], rows[22]["fate"]), ("on main", "on main"))
        # main took the new mode and changed the script's words: the mode-only change is still on main
        main = self.land(self.root, {"tools/run.sh": (b"echo other words\n", "100755")})
        self.assertEqual(self.run_ledger(main)[22]["fate"], "on main")

    def test_an_empty_diff_is_nothing_to_carry(self):
        """F8: a branch that merged main after its work landed has an empty diff: on main, said so; a squash-landed
        branch that did not merge main is proven by its blobs."""
        work = self.land(self.root, {"tools/a.py": b"a = 3\n"})
        main = self.land(self.root, {"tools/a.py": b"a = 3\n", "README.md": b"main moved on\n"})  # landed, squashed
        merged = self.repo.commit(main, {}, parents=[work, main])  # the branch merges main: its tree is main's
        self.gh.add_pull(31, merged, "codex/merged-main")
        self.gh.add_pull(32, work, "codex/squashed")
        rows = self.run_ledger(main)
        self.assertEqual(rows[31]["fate"], "on main")
        self.assertIn("nothing to carry", rows[31]["evidence"][0])
        self.assertEqual(rows[31]["changed_paths"], 0)
        self.assertEqual(rows[32]["fate"], "on main")
        self.assertIn("1 path(s) hold the head's own blob and mode on main", rows[32]["evidence"][0])

    def test_a_missing_blob_is_kept_only_when_it_hashes_to_its_id(self):
        """F11: a blob the clone lacks comes from the API only with --fetch, and only when it hashes to its id."""
        new = lines_with({5: "five, changed\n"})
        head = self.land(self.root, {"tools/long.py": new})
        main = self.land(self.root, {"tools/long.py": lines_with({5: "five, changed\n", 40: "main moved on\n"})})
        self.gh.add_pull(41, head, "codex/missing-blob")
        oid = self.repo.oid(f"{head}:tools/long.py")
        self.repo.drop(oid)
        rows = self.run_ledger(main)
        self.assertEqual(rows[41]["fate"], "not checkable here")
        self.assertIn("not in the clone (run with --fetch)", rows[41]["evidence"][0])
        self.gh.blobs[oid] = new + b"one more line\n"  # wrong bytes
        rows = self.run_ledger(main, "--fetch")
        self.assertEqual(rows[41]["fate"], "not checkable here")
        self.assertIn("do not hash to it: refused", rows[41]["evidence"][0])
        self.gh.blobs[oid] = new
        rows = self.run_ledger(main, "--fetch")
        self.assertEqual(rows[41]["fate"], "on main")


class Successors(LedgerCase):
    def test_only_an_open_successor_that_says_so_is_in_flight(self):
        """F2: an open pull request that names it with a successor's word puts it in flight, with that successor's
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
        self.gh.statuses[other] = [{"context": "attack", "state": "success"}, {"context": "attack", "state": "pending"}]
        rows = self.run_ledger(self.root)
        self.assertEqual(rows[51]["fate"], "in flight")
        self.assertEqual(rows[51]["successors"], [dict(number=93, state="open", draft=True, ci="red",
                                                       attack="success", named_in="comment 7001",
                                                       head_ref="antigravity/successor")])
        self.assertIn("&#35;93 open draft, CI red, attack success", self.md)


class Walls(LedgerCase):
    def test_walled_paths_are_never_opened_fetched_or_named(self):
        """F3: a change to the founder's own paths (any letter case, any depth) is not checkable here, docketed, its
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
        rows = self.run_ledger(main, "--fetch")
        for n in (61, 62):
            self.assertEqual(rows[n]["fate"], "not checkable here")
            self.assertTrue(rows[n]["docket"])
            self.assertEqual(rows[n]["walled_paths"], 3)
        self.assertIn("the founder's own paths (not named) (3)", rows[61]["docket_reasons"])
        text = self.md + json.dumps(self.data)
        self.assertNotIn("zz-hidden", text)
        asked = " ".join(self.gh.calls)
        self.assertFalse([o for o in secret if o in asked])

    def test_protected_paths_are_docketed_from_mains_own_files(self):
        """F4: every path main's map walls or floors, PRODUCT_RULINGS.md names, or the road folds onto a wall is
        docketed; a plain tool is not; and a rule main's map gains is followed, so nothing is hand-listed."""
        cases = {71: {"PRODUCT_RULINGS.md": RULINGS + b"more\n"},                       # WALL-WORDS
                 72: {"packages/spine/tests/test_appeals.py": b"x = 1\n"},               # FLOOR
                 73: {"road/helper.py": b"x = 1\n"},                                     # WALL-RULE
                 74: {"ROAD/helper.py": b"x = 1\n"},                                     # a twin of road/
                 75: {"packages/spine/tests/test_zebra.py": b"x = 1\n"},                 # kept by a ruling
                 76: {"packages/spine/route/apply.py": b"x = 1\n"},                      # named by a ruling
                 77: {"tools/plain.py": b"x = 1\n"},                                     # no wall
                 78: {"notes/words.md": b"x = 1\n"}}                                     # walled only by main's map
        for n, files in cases.items():
            self.gh.add_pull(n, self.land(self.root, files), f"codex/p{n}")
        rows = self.run_ledger(self.root)
        self.assertEqual({n for n in cases if rows[n]["docket"]}, {71, 72, 73, 74, 75, 76})
        self.assertEqual(rows[71]["docket_reasons"], ["WALL-WORDS (1)"])
        self.assertEqual(rows[72]["docket_reasons"], ["FLOOR (1)"])
        self.assertEqual(rows[75]["docket_reasons"], ["named by PRODUCT_RULINGS.md (test_zebra.py) (1)"])
        self.assertEqual(self.data["docket"], 6)
        grown = (TREE / "road" / "path_map.toml").read_text().replace(
            '  { glob = "PRODUCT_RULINGS.md", class = "WALL-WORDS" },',
            '  { glob = "PRODUCT_RULINGS.md", class = "WALL-WORDS" },\n  { glob = "notes/words.md", class = "WALL-WORDS" },')
        main = self.land(self.root, {"road/path_map.toml": grown.encode()})
        rows = self.run_ledger(main)
        self.assertEqual(rows[78]["docket_reasons"], ["WALL-WORDS (1)"])
        self.assertFalse(rows[77]["docket"])


class Output(LedgerCase):
    def test_titles_and_bodies_are_escaped(self):
        """F5: a title is an author's text: no tag, link, table cell, mention or reference reaches the Markdown; the
        JSON keeps it exactly."""
        title = ("<img src=x onerror=alert(1)> | **bold** [link](https://example.edu/x) @someone #563 `code` "
                 "www.example.edu \u202eevil\nnext line")
        self.gh.add_pull(81, self.land(self.root, {"tools/a.py": b"a = 8\n"}), "codex/<b>ref</b>", title=title)
        rows = self.run_ledger(self.root)
        self.assertEqual(rows[81]["title"], title)
        row = next(line for line in self.md.splitlines() if line.startswith("| #81 "))
        self.assertEqual(row.count("|"), 10)
        for raw in ("<img", "<b>", "**", "](", "[link", "@someone", "#563", "`", "www.example", "\u202e", "https:"):
            self.assertNotIn(raw, row)
        self.assertFalse([line for line in self.md.splitlines() if line.startswith("next line")])

    def test_counts_are_generated_and_stamped_with_the_time_passed_in(self):
        """F9: counts and the docket count are tallied from the rows; main's commit and the read time passed in are
        the stamp; the age is the read time's, not the machine's clock."""
        self.gh.add_pull(85, self.land(self.root, {"tools/a.py": b"a = 9\n"}), "codex/one")
        self.gh.add_pull(86, self.root, "codex/two")
        self.gh.add_pull(87, self.land(self.root, {"PRODUCT_RULINGS.md": b"x\n"}), "codex/three")
        self.gh.add_pull(88, self.root, "buildout/not-codex")
        rows = self.run_ledger(self.root, read_at="2030-01-01T00:00:00Z")
        self.assertEqual(set(rows), {85, 86, 87})
        self.assertEqual(self.data["counts"], {"on main": 1, "in flight": 0, "needs a successor": 2,
                                               "retire (proposed)": 0, "not checkable here": 0})
        self.assertEqual((self.data["main"], self.data["read_at"], self.data["docket"]),
                         (self.root, "2030-01-01T00:00:00Z", 1))
        self.assertEqual(rows[85]["age_days"], 1136)
        self.assertIn(f"from main `{self.root}`, read at `2030-01-01T00&#58;00&#58;00Z`", self.md)
        self.assertIn("Counts: on main 1, in flight 0, needs a successor 2, retire (proposed) 0, not checkable here 0; "
                      "total 3. Docket: 1.", self.md)
        self.run_ledger(self.root, read_at="2026-11-22T12:00:00+00:00")
        self.assertEqual(self.data["rows"][0]["age_days"], 1)

    def test_mergeable_is_asked_once_more_when_github_has_not_computed_it(self):
        """F13: GitHub answers null while it computes `mergeable`: the ledger asks once more, and says unknown only
        when GitHub still has no answer."""
        self.gh.add_pull(95, self.root, "codex/later")
        self.gh.add_pull(96, self.root, "codex/never")
        self.gh.mergeable_later = {95: [None, False], 96: [None]}
        rows = self.run_ledger(self.root)
        self.assertEqual((rows[95]["mergeable"], rows[96]["mergeable"]), ("no", "unknown"))
        self.assertRegex(self.md, r"\| #95 \|.*\| ready \| no \| 10 \|")


class Retire(LedgerCase):
    def test_retire_is_proposed_only_on_its_ground(self):
        """F10: proposed for a throwaway or fixture title, for paths all gone from main, or for named issues all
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
        main = self.land(self.root, {"tools/a.py": None})
        rows = self.run_ledger(main)
        self.assertEqual(rows[101]["fate"], "retire (proposed)")
        self.assertEqual(rows[101]["retire_reasons"][0], "the title says throwaway")
        self.assertEqual(rows[102]["retire_reasons"], ["every path it changes is gone from main: tools/a.py"])
        self.assertEqual(rows[103]["retire_reasons"], ["every issue it names is closed: #7, #8, #9"])
        self.assertEqual([rows[n]["fate"] for n in (104, 105, 106)], ["needs a successor"] * 3)


class Pages(LedgerCase):
    def test_more_than_a_page_of_pull_requests_and_comments(self):
        """F6: 230 open pull requests over three pages, and a successor's word on its second page of comments."""
        head = self.land(self.root, {"tools/a.py": b"a = 20\n"})
        for n in range(1000, 1230):
            self.gh.add_pull(n, self.root, f"codex/p{n}" if n in (1150, 1229) else f"buildout/p{n}")
        self.gh.add_pull(1230, head, "codex/late")
        self.gh.comments[1001] = [{"id": i, "body": "noise"} for i in range(130)] + [{"id": 999, "body": "Replaces #1230."}]
        rows = self.run_ledger(self.root)
        self.assertEqual(set(rows), {1150, 1229, 1230})
        self.assertEqual(rows[1230]["fate"], "in flight")
        self.assertEqual(rows[1230]["successors"][0]["number"], 1001)


class Transport(LedgerCase):
    def test_the_gh_transport_gets_only_and_heads_are_fetched(self):
        """F12: through the real `gh` transport every call is `gh api --method GET`; with --fetch a head the clone
        lacks is fetched from origin's refs/pull/<n>/head and judged."""
        origin = Repo(self.dir / "origin", bare=True)
        self.repo.git("push", "-q", origin.root, f"{self.root}:refs/heads/main")
        head = self.land(self.root, {"tools/a.py": b"a = 30\n"})
        self.repo.git("push", "-q", origin.root, f"{head}:refs/pull/120/head")
        self.repo.git("remote", "add", "origin", origin.root)
        clone = Repo(self.dir / "fresh")
        clone.git("fetch", "-q", origin.root, "refs/heads/main:refs/remotes/origin/main")
        clone.git("remote", "add", "origin", origin.root)
        self.repo = clone
        self.gh.add_pull(120, head, "codex/fetched")
        answers = self.dir / "answers.json"
        answers.write_text(json.dumps({
            "repos/librationhq/platform/pulls?state=open&per_page=100&page=1": self.gh.pulls,
            "repos/librationhq/platform/issues/120/comments?per_page=100&page=1": [],
            "repos/librationhq/platform/pulls/120": self.gh.pulls[0]}))
        log = self.dir / "gh.log"
        stub = self.dir / "gh"
        stub.write_text(f"#!{sys.executable}\nimport json, sys\nopen({str(log)!r}, 'a').write(json.dumps(sys.argv[1:]) + '\\n')\n"
                        f"a = json.load(open({str(answers)!r}))\nif sys.argv[1:4] != ['api', '--method', 'GET'] or "
                        "sys.argv[4] not in a:\n    sys.stderr.write('gh: HTTP 404\\n'); sys.exit(1)\n"
                        "print(json.dumps(a[sys.argv[4]]))\n")
        stub.chmod(0o755)
        rows = self.run_ledger(self.root, "--fetch", "--gh", str(stub), transport=False)
        self.assertEqual(rows[120]["fate"], "needs a successor")
        calls = [json.loads(line) for line in log.read_text().splitlines()]
        self.assertTrue(calls)
        self.assertTrue(all(c[:3] == ["api", "--method", "GET"] and len(c) == 4 for c in calls))


if __name__ == "__main__":
    unittest.main()
