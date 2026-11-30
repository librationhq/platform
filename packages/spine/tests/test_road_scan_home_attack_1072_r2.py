"""Attack on #1072, round two (head 67423cb2): the runner-account allowance and the link-target cure, driven the way
road/check-fast drives the scan (`change` for the change and its messages, `check_scan` for the verdict) on small git
repositories with fictional account names, in a local run and in the workflow's `--history` run.

No home-directory path is written whole in this file: each is joined from parts. The one finding here is OPEN and
is marked as an expected failure; its mark names what it waits for."""
import importlib.machinery, importlib.util, os, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
ROAD = os.path.join(ROOT, "road")


def _load_check_fast():
    """road/check-fast as a module, as road/test_checks.py loads it; sys.path is put back afterwards."""
    saved = list(sys.path)
    try:
        sys.path.insert(0, ROAD)
        loader = importlib.machinery.SourceFileLoader("check_fast_attack_1072_r2", os.path.join(ROAD, "check-fast"))
        module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
        loader.exec_module(module)
        return module
    finally:
        sys.path[:] = saved


fast = _load_check_fast()
ACCOUNT, LINUX_ACCOUNT = "jdoe" + "-example", "test" + "-user"  # fictional
RUNNER = "libration" + "-ci"  # the runner service account road/scan.py allows


def home(*parts):
    return "/".join(("",) + parts)


def own_env():
    return {k: v for k, v in os.environ.items() if k != "GIT_NO_LAZY_FETCH"}


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.edu",
                           "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false", *args],
                          capture_output=True, text=True, check=True, env=own_env()).stdout.strip()


def put(root, rel, data):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(data)


class TraversalForms(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = os.path.realpath(tmp.name)
        git(self.dir, "init", "-q", "-b", "main")
        put(self.dir, "kept.md", "a\n"); put(self.dir, "AGENTS.md", "x\n"); put(self.dir, "CLAUDE.md", "x\n")
        git(self.dir, "add", "-A"); git(self.dir, "commit", "-qm", "base")
        git(self.dir, "update-ref", "refs/remotes/origin/main", "HEAD")
        self.base = git(self.dir, "rev-parse", "HEAD")

    def assert_refused(self, label):
        for mode, history in (("local", None), ("workflow", self.dir)):
            with self.subTest(case=label, mode=mode):
                verdict, words = fast.check_scan(self.dir, fast.change(self.dir, self.base, history), history)
                self.assertEqual(verdict, "FAIL", f"{label}: the scan passed a home-directory path ({mode})")
                self.assertIn("home-directory path", words)
                self.assertNotIn(ACCOUNT, words); self.assertNotIn(LINUX_ACCOUNT, words)
        git(self.dir, "reset", "-q", "--hard", self.base)

    @unittest.expectedFailure
    def test_a_home_path_reached_by_traversal_is_refused(self):
        """OPEN. A home path written after `..` is read as relative: the look-behind (road/scan.py:28) refuses a
        match glued to `.`, so the path a reader resolves is never seen. Behind the runner allowance
        (road/scan.py:29) the same text reaches another account's home, in a file, a message or a link target.
        The class was in round one already (`/private/../Users/<name>` passed), and the allowance adds one prefix.
        EXPECTED_FAILURE: road/scan.py reads a home path reached through `..` segments (or resolves them before matching), in contents, messages and link targets; no tool where agents run is said to write such a path
        EXPECTED_FAILURE_PATH: road/scan.py
        """
        for label, text in (
                ("traversal under the runner home", home("Users", RUNNER, "..", ACCOUNT, "notes.txt")),
                ("out of the runner home and back in", home("Users", RUNNER, "..", "..", "Users", ACCOUNT, "x")),
                ("to a Linux home", home("Users", RUNNER, "..", "..", "home", LINUX_ACCOUNT, "x")),
                ("through another root", home("private", "..", "Users", ACCOUNT, "x"))):
            put(self.dir, "notes/case.md", text + "\n")
            git(self.dir, "add", "-A"); git(self.dir, "commit", "-qm", "add notes")
            self.assert_refused(label)
        put(self.dir, "notes/case.md", "clean\n")
        git(self.dir, "add", "-A"); git(self.dir, "commit", "-qm", "See " + home("Users", RUNNER, "..", ACCOUNT, "x"))
        self.assert_refused("a commit subject")
        os.makedirs(os.path.join(self.dir, "notes"), exist_ok=True)
        os.symlink("/".join([".."] * 6 + ["Users", ACCOUNT, "x"]), os.path.join(self.dir, "notes", "link"))
        git(self.dir, "add", "-A"); git(self.dir, "commit", "-qm", "add a link")
        self.assert_refused("a relative link target that climbs to a home")


if __name__ == "__main__":
    unittest.main()
