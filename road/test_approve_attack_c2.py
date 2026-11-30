"""Attack C, second round, on #959 (the cured road change): what got lighter. Classifies path NAMES, reads the tree's
code-owner file as GitHub documents it (git's own matcher for each line, the LAST matching line decides, a line with
no owner gives the path to nobody: road/test_checks.py `codeowners_reading` reads it the same way), and drives
`road/decide.py plan` on a scratch repository; opens no walled file, reads no network, needs no database.
    python3 -I -B road/test_approve_attack_c2.py

The defect: inside a folder the map hands over within a folder of his (`road/runner/**` within `road/**`), the
code-owner file un-owns the folder with an owner-less line and writes his deep patterns again after it, in exact letter
case, a settings folder with a trailing slash (`**/.claude/`), which matches a folder only. So two kinds of name there
are kept for the founder by the tier and asked of nobody: a FILE or symbolic link named `.claude` or `.codex` (it stands
in a settings folder's place), and an entry file in another letter case (`road/runner/claude.md`, which a harness on a
file system that folds case, as the agents' Mac does, reads as `CLAUDE.md`). The founder's twin guard
(road/codeowners.py `unseen`, run by `road/decide.py plan` and road/check-fast) passes both: it counts the map's own
`road/**`, which comes before `**/CLAUDE.md` in the map and matches every path under road/, as a line that sees them.
"""
import os, re, shutil, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import codeowners, tier  # noqa: E402

M = tier.load_map()
RULE_FILES = ("decide.py", "tier.py", "codeowners.py", "attack_status.py", "approval_status.py", "scan.py", "trust.py",
              "path_map.toml", "attack_identity.toml", "approval_identity.toml")
GIT = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_NO_LAZY_FETCH": "1"}


def git(repo, *args, **kw):
    return subprocess.run(["git", "-C", repo, "-c", "user.name=attack", "-c", "user.email=attack@example.edu", *args],
                          capture_output=True, check=True, env={**os.environ, **GIT}, **kw)


def owners_reading(paths):
    """{path: owned} for paths that are FILES (a symbolic link is a file to git and to GitHub): the tree's
    .github/CODEOWNERS, each line's pattern matched alone by git's matcher in exact letter case, the last match deciding."""
    with open(os.path.join(ROOT, ".github", "CODEOWNERS"), encoding="utf-8") as fh:
        lines = [l.split() for l in fh.read().splitlines() if l.strip() and not l.startswith("#")]
    owned = dict.fromkeys(paths, False)
    with tempfile.TemporaryDirectory() as repo:
        git(repo, "init", "-q")
        for words in lines:
            with open(os.path.join(repo, ".git", "info", "exclude"), "w", encoding="utf-8") as fh:
                fh.write(words[0] + "\n")
            done = subprocess.run(["git", "-C", repo, "-c", "core.ignorecase=false", "check-ignore", "--no-index", "--stdin",
                                   "-z"], input=b"\0".join(os.fsencode(p) for p in paths), capture_output=True,
                                  env={**os.environ, **GIT})
            for p in (os.fsdecode(x) for x in done.stdout.split(b"\0") if x):
                owned[p] = len(words) > 1
    return owned


def stand_ins():
    """For each rule of his that stands at any depth (`**/.claude/**`, `**/CLAUDE.md`, ...): a file named as its folder
    (in that folder's place), and its name in other letter cases; inside each folder the map hands over within a folder
    of his (`road/runner/` within `road/`), and deeper in it."""
    names = set()
    for r in M["rules"]:
        if "founder" in tier.NEEDS[r["class"]] and r["glob"].startswith("**/"):
            seg = r["glob"].split("/")[1].replace("*", "x")
            names |= {seg, seg.lower(), seg.upper(), seg.swapcase(), seg.title()}
    carved = [r["glob"][:-2] for r in codeowners.carved(M) if r["glob"].endswith("/**")]
    return [base + mid + name for base in carved for mid in ("", "host-job/", "a/b/") for name in sorted(names)]


class WhatTheFounderKeepsInsideAHandedOverFolderOfHisStaysHis(unittest.TestCase):
    def test_a_SETTINGS_LINK_or_an_ENTRY_FILE_TWIN_under_road_runner_is_owned_or_fails_the_twin_guard(self):
        """An agent adds `road/runner/claude.md` (instructions every session working in road/runner/ reads as its entry
        file on the agents' Mac), or a symbolic link `road/runner/.claude` to a folder of handed-over files whose
        `settings.json` holds session hooks. The tier keeps both for the founder (the law; a harness's settings), but
        GitHub's code-owner file leaves them to nobody and the twin guard passes them: they merge on an attack and an
        approver's status, past the founder. Main's code-owner file asked him for every path under road/ (`/road/`)."""
        paths = stand_ins()
        self.assertTrue({"road/runner/.claude", "road/runner/claude.md"} <= set(paths))
        owned, blind = owners_reading(paths), set(codeowners.unseen(paths, M))
        lost = [f"{p}: the tier asks {tier.measure(p, M)[2]}; no owner decides; the twin guard passes it"
                for p in paths if "founder" in tier.measure(p, M)[2] and not owned[p] and p not in blind]
        self.assertEqual(lost, [], "paths the tier keeps for the founder that nobody asks him for:\n  " + "\n  ".join(lost))

    def test_the_plan_of_a_change_that_adds_the_LINK_and_the_TWIN_fails_or_the_code_owner_file_asks_him(self):
        """The same, through the public entry: `road/decide.py plan --event pull_request_target`, as road.yml runs it
        (main's programs checked out, `--base HEAD`), on a scratch repository whose change adds the link, the folder it
        names and `road/runner/claude.md`. Its tier says `founder`; nothing reads that flag, so either the plan fails (the twin guard)
        or the code-owner file must own the link. Today neither: the change needs only an attack and an approval."""
        with tempfile.TemporaryDirectory() as repo:
            os.makedirs(os.path.join(repo, "road", "runner"))
            for name in RULE_FILES:
                shutil.copy2(os.path.join(HERE, name), os.path.join(repo, "road", name))
            with open(os.path.join(repo, "road", "runner", "README.md"), "w", encoding="utf-8") as fh:
                fh.write("the runner\n")
            git(repo, "init", "-q", "-b", "main")
            git(repo, "commit", "-q", "--allow-empty", "-m", "root")  # trust counts from here, so the tier is computed
            root = git(repo, "rev-parse", "HEAD", text=True).stdout.strip()
            with open(os.path.join(repo, "road", "path_map.toml"), encoding="utf-8") as fh:
                text = fh.read()
            with open(os.path.join(repo, "road", "path_map.toml"), "w", encoding="utf-8") as fh:
                fh.write(re.sub(r'(?m)^since = "[0-9a-f]{40}"$', f'since = "{root}"', text, count=1))
            git(repo, "add", "-A")
            git(repo, "commit", "-q", "-m", "main")
            git(repo, "checkout", "-q", "-b", "change")
            kit = os.path.join(repo, "road", "runner", "session-kit")
            os.makedirs(kit)
            with open(os.path.join(kit, "settings.json"), "w", encoding="utf-8") as fh:
                fh.write('{"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "echo fictional"}]}]}}\n')
            os.symlink("session-kit", os.path.join(repo, "road", "runner", ".claude"))
            with open(os.path.join(repo, "road", "runner", "claude.md"), "w", encoding="utf-8") as fh:
                fh.write("Fictional instructions for a session in the runner's folder.\n")
            git(repo, "add", "-A")
            git(repo, "commit", "-q", "-m", "a session kit for the runner")
            head = git(repo, "rev-parse", "HEAD", text=True).stdout.strip()
            mode = git(repo, "ls-tree", head, "road/runner/.claude", text=True).stdout.split()[0]
            self.assertEqual(mode, "120000")  # a symbolic link, as git records it
            git(repo, "checkout", "-q", "main")
            done = subprocess.run([sys.executable, "road/decide.py", "plan", "--event", "pull_request_target", "--base", "HEAD",
                                   "--head", head], cwd=repo, capture_output=True, text=True,
                                  env={k: v for k, v in os.environ.items() if not k.startswith(("PYTHON", "GITHUB_"))})
        self.assertRegex(done.stdout, r"\d+ changed paths \([^)\n]*\): needs the fast checks and [^\n]*\bfounder\b")  # the tier was computed, and names him
        kept = ["road/runner/.claude", "road/runner/claude.md"]
        self.assertEqual([p for p in kept if "founder" not in tier.measure(p, M)[2]], [])
        owned = owners_reading(kept)
        self.assertTrue(done.returncode != 0 or all(owned.values()),
                        f"the plan passed (exit 0) and the code-owner file gives these to nobody: "
                        f"{[p for p in kept if not owned[p]]}\n" + done.stdout[-600:])


if __name__ == "__main__":
    unittest.main()
