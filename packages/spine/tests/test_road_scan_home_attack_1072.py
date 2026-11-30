"""Attack on #1072 (head d559db02): the fast scan's home-directory path rule, driven the way road/check-fast
drives it (`change` for the change and its messages, `check_scan` for the verdict) on small git repositories with
fictional account names, and once on this repository's own tracked files.

No home-directory path is written whole in this file. Each one is joined from parts, so the scan under attack
passes this file. Each finding below names its kind: BLOCKING fails today; OPEN is marked as an expected failure,
and its mark names what it waits for."""
import importlib.machinery, importlib.util, os, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
ROAD = os.path.join(ROOT, "road")


def _load_check_fast():
    """road/check-fast as a module, as road/test_checks.py loads it; sys.path is put back afterwards."""
    saved = list(sys.path)
    try:
        sys.path.insert(0, ROAD)
        loader = importlib.machinery.SourceFileLoader("check_fast_attack_1072", os.path.join(ROAD, "check-fast"))
        module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
        loader.exec_module(module)
        return module
    finally:
        sys.path[:] = saved


fast = _load_check_fast()
ACCOUNT, LINUX_ACCOUNT = "jdoe" + "-example", "test" + "-user"  # fictional
BS = chr(92)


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
    with open(path, "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))


class Repo(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = os.path.realpath(tmp.name)
        git(self.dir, "init", "-q", "-b", "main")
        put(self.dir, "kept.md", "a\n"); put(self.dir, "AGENTS.md", "x\n"); put(self.dir, "CLAUDE.md", "x\n")
        git(self.dir, "add", "-A"); git(self.dir, "commit", "-qm", "base")
        git(self.dir, "update-ref", "refs/remotes/origin/main", "HEAD")
        self.base = git(self.dir, "rev-parse", "HEAD")

    def verdicts(self):
        """-> {mode: (verdict, words)} for a local run and for the workflow's run (`--history`)."""
        out = {}
        for mode, history in (("local", None), ("workflow", self.dir)):
            found = fast.change(self.dir, self.base, history)
            out[mode] = fast.check_scan(self.dir, found, history)
        return out

    def assert_refused(self, label):
        for mode, (verdict, words) in self.verdicts().items():
            with self.subTest(case=label, mode=mode):
                self.assertEqual(verdict, "FAIL", f"{label}: the scan passed a home-directory path ({mode})")
                self.assertIn("home-directory path", words)
                self.assertNotIn(ACCOUNT, words); self.assertNotIn(LINUX_ACCOUNT, words)

    def content_refused(self, label, data):
        put(self.dir, "notes/case.md", data)
        git(self.dir, "add", "-A"); git(self.dir, "commit", "-qm", "add notes")
        self.assert_refused(label)
        git(self.dir, "reset", "-q", "--hard", self.base)


class TreeTheRuleLandsOn(unittest.TestCase):
    def test_a_clean_edit_to_any_file_this_tree_holds_passes_the_scan(self):
        """BLOCKING. road/scan.py:76-83 reads the whole of every changed file, and PATH_START (road/scan.py:22-27)
        refuses a path under /Users or /home followed by any name. Main 78fe3d1b holds nine such lines in six files,
        landed by #881 and #916 after #762 was cut (the runner account's home: road/runner/stage-macos.sh:10,
        road/runner/INSTALL-MACOS.md:3 and :14, road/runner/device-install/README.md:131, apply.py:25, register.sh:13,
        .github/workflows/runner-guest-jobs.yml:236). Once the rule lands, a change that touches one of those files
        and adds no home path fails the required fast check. This test names every file the tree tracks as changed,
        with nothing added, and asks the scan line for its verdict: it must be clean."""
        listed = subprocess.run(["git", "-C", ROOT, "ls-files", "-z"], capture_output=True, check=True,
                                env=dict(os.environ, GIT_NO_LAZY_FETCH="1"))
        start = subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True, check=True,
                               env=dict(os.environ, GIT_NO_LAZY_FETCH="1")).stdout.strip()
        paths = sorted({os.fsdecode(p) for p in listed.stdout.split(b"\0") if p})
        changes = [("M", p) for p in paths
                   if os.path.isfile(os.path.join(ROOT, p)) and not os.path.islink(os.path.join(ROOT, p))]
        self.assertGreater(len(changes), 100, "the tree's own files were not found")
        verdict, words = fast.check_scan(ROOT, (start, changes, []))
        self.assertEqual(verdict, "ok", f"a clean edit to a file this tree already holds is refused: {words}")


class LinkTargets(Repo):
    def test_a_link_whose_target_is_a_home_directory_path_fails_the_scan(self):
        """BLOCKING. road/scan.py:76 opens a changed path only when it is a plain file, so a symbolic link is
        never read. Git stores a link's target as the blob itself: a link committed to a file in the author's own
        home folder lands that path, account name included, in the public history, and the scan says clean."""
        for label, target in (("macOS", home("Users", ACCOUNT, "notes.txt")),
                              ("Linux", home("home", LINUX_ACCOUNT, "notes.txt"))):
            os.makedirs(os.path.join(self.dir, "notes"), exist_ok=True)
            os.symlink(target, os.path.join(self.dir, "notes", "link"))
            git(self.dir, "add", "-A"); git(self.dir, "commit", "-qm", "add a link")
            self.assert_refused(label)
            git(self.dir, "reset", "-q", "--hard", self.base)


class OpenForms(Repo):
    @unittest.expectedFailure
    def test_the_harness_encoded_project_folder_is_refused(self):
        """OPEN. PATH_START (road/scan.py:22-27) knows only slash-separated forms. The agents' harness writes the
        project's home path with dashes for slashes in its scratch and memory folders, and agents quote those paths
        in notes and messages; the account name passes.
        EXPECTED_FAILURE: #475's answer 2 (a scan for the account name written without a path's slashes) is chosen and built, or road/scan.py gains a shape for a harness's dash-encoded home path; neither this change nor #475's answer 1 claims it
        EXPECTED_FAILURE_PATH: road/scan.py
        """
        self.content_refused("scratch folder", "see /private/tmp/claude-scratch/-Users-" + ACCOUNT + "-platform/scratchpad/x.txt\n")
        self.content_refused("memory folder", "see ~/.claude/projects/-Users-" + ACCOUNT + "-platform/memory/x.md\n")

    @unittest.expectedFailure
    def test_a_home_path_behind_a_prefix_or_a_url_host_is_refused(self):
        """OPEN. The look-behind (road/scan.py:23) treats a home path glued to a word character as relative, and
        the bracket branch (road/scan.py:26) consumes any bracketed text after `//`, not only an IPv6 address. Each
        form below is a real home-directory path that passes.
        EXPECTED_FAILURE: the look-behind and the bracketed-authority allowance are narrowed to what a repository-relative path or a URL's own route needs; until then a build flag, a Windows shell mount, a macOS firmlink path, an editor or host-named file URL, or a loopback URL passes
        EXPECTED_FAILURE_PATH: road/scan.py
        """
        for label, text in (
                ("include flag", "cc -I" + home("Users", ACCOUNT, "include") + " x.c"),
                ("library flag", "cc -L" + home("home", LINUX_ACCOUNT, "lib") + " x.c"),
                ("WSL mount", "/mnt/c" + home("Users", ACCOUNT, "notes.txt")),
                ("Git Bash drive", "/c" + home("Users", ACCOUNT, "notes.txt")),
                ("Windows extended-length", BS * 2 + "?" + BS + "C:" + BS + "Users" + BS + ACCOUNT + BS + "notes.txt"),
                ("macOS data volume", "/System/Volumes/Data" + home("Users", ACCOUNT, "notes.txt")),
                ("editor link", "vscode://file" + home("Users", ACCOUNT, "x.py") + ":10"),
                ("file URL with a host", "file://mac-mini" + home("Users", ACCOUNT, "notes.txt")),
                ("loopback sftp URL", "sftp://[::1]" + home("home", LINUX_ACCOUNT, "notes.txt")),
                ("bracketed text that is no address", "see //[x]" + home("home", LINUX_ACCOUNT, "notes.txt"))):
            self.content_refused(label, text + "\n")

    @unittest.expectedFailure
    def test_a_home_path_in_another_case_or_an_escape_is_refused(self):
        """OPEN. The POSIX branch (road/scan.py:24) matches `/Users` and `/home` in one letter case and a literal
        slash only; the file is read as UTF-8 (road/scan.py:78). macOS resolves `/users/<name>` to the home folder.
        EXPECTED_FAILURE: road/scan.py reads a POSIX home path in any letter case (as its Windows branch already does) and through the common escapes of a slash, and reads UTF-16 text; no tool where agents run emits these forms by default
        EXPECTED_FAILURE_PATH: road/scan.py
        """
        for label, data in (
                ("lower case", "see /users/" + ACCOUNT + "/notes.txt\n"),
                ("upper case", "see /USERS/" + ACCOUNT + "/notes.txt\n"),
                ("JSON-escaped slashes", '{"p": "' + BS + "/Users" + BS + "/" + ACCOUNT + BS + '/notes.txt"}\n'),
                ("percent-encoded slashes", "see %2FUsers%2F" + ACCOUNT + "%2Fnotes.txt\n"),
                ("unicode-escaped slashes", '{"p": "' + BS + "u002FUsers" + BS + "u002F" + ACCOUNT + '"}\n'),
                ("UTF-16 text", ("see " + home("Users", ACCOUNT, "notes.txt") + "\n").encode("utf-16"))):
            self.content_refused(label, data)


if __name__ == "__main__":
    unittest.main()
