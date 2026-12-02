"""Attack on #1406, round 1: a past main proves "on main". Run directly: `python3 tools/codex_ledger_attack_1406.py`.

FINDING 1 (BLOCKING). The proof is judged against `--main`, and `--main` may be any ancestor of the clone's own
`refs/remotes/origin/main` (tools/codex_ledger.py:54-55, `Git.on_origin_main` at :215-220, `build` at :557-558).
Nothing compares it with GitHub's main, which the tool already reads with GET. So a pull request whose work
landed and was then reverted on main (the law's own undo) is proven "on main" against the main before the revert,
and the ledger is stamped "read at" a time when main did not hold that work. Under the founder's answer 2 a pull
request is closed only on main: this row would close one whose work main no longer holds.

The fixture: a Codex pull request changes `tools/a.py`; main lands the same bytes (a successor's squash), then
reverts them. Each test asks the ledger for that pull request's fate with --main, the clone's origin/main and
GitHub's main set one way. A refusal to build the ledger is an honest answer; "on main" is not.

Fictional repositories and a fake GitHub only, built by the change's own fixtures (tools/codex_ledger_test.py).
"""
import sys, unittest, urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import codex_ledger_test as T  # noqa: E402


class MainGitHub(T.FakeGitHub):
    """The fixture's GitHub, which also says which commit its main is, in each form its REST API gives."""

    def __init__(self, main):
        super().__init__()
        self.main = main

    def answer(self, path):
        u = urllib.parse.urlsplit(path)
        rest = "/".join(u.path.split("/")[3:])
        query = dict(urllib.parse.parse_qsl(u.query))
        ref = {"ref": "refs/heads/main", "object": {"sha": self.main, "type": "commit"}}
        known = {"": {"full_name": T.REPO, "default_branch": "main"},
                 "branches/main": {"name": "main", "commit": {"sha": self.main}},
                 "commits/main": {"sha": self.main}, "commits/heads/main": {"sha": self.main},
                 "commits/refs/heads/main": {"sha": self.main},
                 "git/ref/heads/main": ref, "git/refs/heads/main": ref, "git/matching-refs/heads/main": [ref]}
        if rest in known:
            self.calls.append(path)
            return known[rest]
        if rest == "commits" and query.get("sha") in ("main", "heads/main", "refs/heads/main"):
            self.calls.append(path)
            return [{"sha": self.main}]
        return super().answer(path)


class PastMain(T.LedgerCase):
    def setUp(self):
        super().setUp()
        self.head = self.land(self.root, {"tools/a.py": b"a = 77\n"})
        self.landed = self.land(self.root, {"tools/a.py": b"a = 77\n", "README.md": b"a successor landed it\n"})
        self.reverted = self.land(self.landed, {"tools/a.py": b"a = 1\n"})  # main's revert: the work is gone

    def fate(self, main, origin_main, github_main):
        self.gh = MainGitHub(github_main)
        self.gh.add_pull(11, self.head, "codex/landed-then-reverted")
        try:
            rows = self.run_ledger(main, origin_main=origin_main)
        except (ValueError, RuntimeError) as refused:  # an honest refusal
            return f"refused ({type(refused).__name__})"
        return rows[11]["fate"]

    def test_the_fixture_can_say_on_main_and_not(self):
        """The control: the same pull request is "on main" where every main holds it, and not where none does."""
        self.assertEqual(self.fate(self.landed, self.landed, self.landed), "on main")
        self.assertEqual(self.fate(self.reverted, self.reverted, self.reverted), "needs a successor")

    def test_a_main_older_than_the_clones_own_origin_main_proves_nothing(self):
        """--main is the landing, an ancestor of the clone's origin/main, which reverted it (and so did GitHub's)."""
        self.assertNotEqual(self.fate(self.landed, self.reverted, self.reverted), "on main")

    def test_a_clone_behind_githubs_main_proves_nothing(self):
        """--main is the clone's own origin/main, the landing; GitHub's main has reverted it since."""
        self.assertNotEqual(self.fate(self.landed, self.landed, self.reverted), "on main")


if __name__ == "__main__":
    unittest.main()
