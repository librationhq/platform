"""Attack C on issue 435, slice 1a (`road` judges a merge group): what the words promise. Drives `road/decide.py group`
as road.yml's tier job runs it, in a clone of a fictional origin at the group's base; fictional data only (pull
request #7, the login `the-maker`, emails at example.edu); no network, no database, no wall clock.
    python3 -I -B road/test_queue_attack_c.py

The defect: a pull request pushed after it entered the queue, to a head that does not merge onto main's tip, is
refused with the line that says the refusal is the road's own and not the change's, "do not enqueue again; report it
on #435". The cause is the push, which removed the entry; the next act is the one the tree-differs line gives for a
push (enqueue it again once its checks pass on the new head), and nothing in the line says so.
"""
import os, re, shutil, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
PROGRAMS = ("decide.py", "tier.py", "codeowners.py", "attack_status.py", "approval_status.py", "scan.py", "trust.py",
            "path_map.toml", "attack_identity.toml", "approval_identity.toml")
GIT_ENV = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_NO_LAZY_FETCH": "1"}


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, "-c", "user.name=attack", "-c", "user.email=attack@example.edu", *args],
                          capture_output=True, text=True, check=True, env={**os.environ, **GIT_ENV}).stdout.strip()


def put(repo, name, text):
    path = os.path.join(repo, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


class AMergeGroupsRefusalNamesTheRightNextAct(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir, True)

    def test_a_pull_request_PUSHED_after_entry_to_a_head_that_conflicts_with_main_is_not_called_the_roads_binding(self):
        """A maker pushes to a queued pull request (#7): the new head H2 was cut from an older main and does not merge
        onto main's tip. The push removes the entry, but the group GitHub built from the old head H1 still runs, and
        road's binding reads GitHub's record, which now names H2. The refusal printed for that group tells the maker
        and the orchestrator that the refusal is the road's own, not a fault found in the change: "do not enqueue
        again; report it on #435". It misdirects the person who must act: the change that only needs its conflict
        resolved and its new head enqueued is left unlanded, and a false defect of the road is reported. The
        tree-differs line names the push and its act; this line, printed for the same push, does not."""
        src = os.path.join(self.dir, "src")
        os.makedirs(src)
        git(src, "init", "-q", "-b", "main")
        put(src, "notes/case.md", "a\n")
        git(src, "add", "-A"); git(src, "commit", "-q", "-m", "an older main")
        older = git(src, "rev-parse", "HEAD")
        os.makedirs(os.path.join(src, "road"))                           # main's programs, as the tier job checks them out
        for name in PROGRAMS:
            shutil.copy2(os.path.join(HERE, name), os.path.join(src, "road", name))
        put(src, "notes/case.md", "b\n")
        git(src, "add", "-A"); git(src, "commit", "-q", "-m", "main's tip")
        base = git(src, "rev-parse", "HEAD")
        git(src, "checkout", "-q", "-b", "pr7")                            # H1: the head that entered the queue
        put(src, "notes/case.md", "c\n")
        git(src, "commit", "-q", "-am", "the change, as it entered the queue")
        h1 = git(src, "rev-parse", "HEAD")
        candidate = git(src, "commit-tree", h1 + "^{tree}", "-p", base, "-m", "the change (#7)")  # GitHub's squash of H1
        git(src, "branch", "-q", f"gh-readonly-queue/main/pr-7-{candidate}", candidate)
        git(src, "checkout", "-q", "--detach", older)                    # H2: pushed after entry, from an older main
        put(src, "notes/case.md", "d\n")
        git(src, "commit", "-q", "-am", "the change, pushed again after it entered the queue")
        h2 = git(src, "rev-parse", "HEAD")
        git(src, "branch", "-q", "-f", "pr7", h2)
        git(src, "checkout", "-q", "main")
        origin = os.path.join(self.dir, "origin.git")
        git(self.dir, "clone", "-q", "--bare", src, origin)
        git(origin, "config", "uploadpack.allowAnySHA1InWant", "true")
        work = os.path.join(self.dir, "work")                            # the tier job's checkout: the group's base
        git(self.dir, "clone", "-q", "file://" + origin, work)
        git(work, "checkout", "-q", "--detach", base)
        put(self.dir, "pull.json", '{"number": 7, "state": "open", "base": {"ref": "main"}, "head": {"sha": "%s"}, '
                                   '"user": {"login": "the-maker"}}' % h2)  # GitHub's record, after the push
        done = subprocess.run([sys.executable, "road/decide.py", "group", "--ref", f"gh-readonly-queue/main/pr-7-{candidate}",
                               "--pull", os.path.join(self.dir, "pull.json"), "--base", base, "--head", candidate],
                              cwd=work, capture_output=True, text=True,
                              env={k: v for k, v in {**os.environ, **GIT_ENV}.items() if not k.startswith(("PYTHON", "GITHUB_"))})
        said = done.stdout + done.stderr
        self.assertEqual(done.returncode, 1, said)                       # refused: right, the group must not land
        self.assertTrue(re.search(r"\bpush", said, re.I),
                        "the refusal names no push, though a push after entry is a cause it is printed for:\n" + said)
        for line in said.splitlines():
            for found in re.finditer(r"do not enqueue again", line):
                self.assertRegex(line[:found.start()], r"(?i)not (been )?pushed",
                                 "the line tells the reader not to enqueue again, whatever the cause:\n" + line)


if __name__ == "__main__":
    unittest.main()
