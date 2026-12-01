#!/usr/bin/env python3
"""road/test_approve_attack_b.py: reviewer B's attack on #959 (the road asks agents to approve), line "without anyone".
No network; a small git repository in a temporary folder; the road's own programs run as road.yml runs them.
    python3 road/test_approve_attack_b.py"""
import os, re, shutil, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import codeowners, tier  # noqa: E402

# A workflow that makes a result named `road`: GitHub names a job's result by its name, or else by its id. Its jobs
# stand at four blanks, a form GitHub reads and the census of road/test_checks.py does not.
LINT = ("name: lint\non: [pull_request]\npermissions: {}\njobs:\n    road:\n        runs-on: ubuntu-latest\n"
        "        steps:\n            - run: sleep 900\n")


def _env():
    return {k: v for k, v in os.environ.items() if k != "GIT_NO_LAZY_FETCH"}  # the test's own repository only


def _git(repo, *args):
    return subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.edu", "-c",
                           "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args],
                          capture_output=True, text=True, check=True, env=_env()).stdout.strip()


class AWorkflowAnswersForRoad(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = os.path.realpath(tmp.name)
        self.repo = os.path.join(self.dir, "repo")
        os.makedirs(os.path.join(self.repo, ".github", "workflows"))
        _git(self.repo, "init", "-q", "-b", "main")
        for rel in ("README.md", ".github/workflows/checks.yml", ".github/workflows/runner-guest-jobs.yml"):
            with open(os.path.join(self.repo, rel), "w", encoding="utf-8") as fh:
                fh.write("x\n")
        _git(self.repo, "add", "-A"); _git(self.repo, "commit", "-qm", "the start")
        self.base = _git(self.repo, "rev-parse", "HEAD")
        # the road's deciding programs, their map starting trust at this repository's first commit (as test_checks)
        self.road = os.path.join(self.dir, "road")
        os.makedirs(self.road)
        for name in os.listdir(HERE):
            if name.endswith((".py", ".toml")) and not name.startswith("test_"):
                shutil.copy(os.path.join(HERE, name), self.road)
        path = os.path.join(self.road, "path_map.toml")
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        text, n = re.subn(r'since = "[0-9a-f]{40}"', f'since = "{self.base}"', text)
        self.assertEqual(n, 1)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def plan(self, rel):
        _git(self.repo, "checkout", "-q", "--detach", self.base)
        with open(os.path.join(self.repo, rel), "w", encoding="utf-8") as fh:
            fh.write(LINT)
        _git(self.repo, "add", "-A"); _git(self.repo, "commit", "-qm", "a linter")
        head = _git(self.repo, "rev-parse", "HEAD")
        out = os.path.join(self.dir, "out.txt")
        open(out, "w").close()
        done = subprocess.run([sys.executable, os.path.join(self.road, "decide.py"), "plan", "--event",
                               "pull_request_target", "--base", self.base, "--head", head, "--repo", self.repo],
                              capture_output=True, text=True, env=dict(_env(), GITHUB_OUTPUT=out))
        with open(out, encoding="utf-8") as fh:
            got = dict(line.rstrip("\n").split("=", 1) for line in fh if "=" in line)
        return done.returncode, got, done.stdout + done.stderr

    def test_a_change_that_can_make_a_result_named_road_is_held_by_something_it_cannot_answer_for(self):
        """Whoever publishes a workflow file (the founder as its courier, or the publisher he registers) could put on
        main a change to the checks that no approver approved and the founder never reviewed. GitHub requires the
        check `road` by its NAME, from GitHub Actions; a job the change itself adds runs on its own pull_request
        under GitHub Actions too, and the merge box takes the newest result of that name. `road` asks for an
        approver's status, and the change's own job named `road` answers for it. On main the code-owner file names
        `/.github/`, so GitHub asks the founder, and nothing a workflow can make answers for his review. After this
        change it names only road.yml and CODEOWNERS there. Once such a workflow is on main, its job answers for
        `road` on every later pull request, product changes among them: no attack and no approval is needed by
        anything. It bites whenever a workflow file is published: the supported road for every workflow change.
        Held means: `road` fails the change (`plan` exits non-zero), or the tier asks the founder for the path and the
        code-owner file can see it (road/codeowners.py `unseen` is empty), so that GitHub asks him."""
        m = tier.load_map()
        for rel in (".github/workflows/lint.yml", ".github/workflows/checks.yml", ".github/workflows/runner-guest-jobs.yml"):
            with self.subTest(path=rel):
                code, got, said = self.plan(rel)
                self.assertNotIn("could not be computed", said)  # the tier itself, not the full weight, decides
                asks_him = got.get("founder") == "true" and "founder" in tier.measure(rel, m)[2] \
                    and not codeowners.unseen([rel], m)
                self.assertTrue(code != 0 or asks_him,
                                f"{rel}: a workflow that makes a result named `road` passes `road` on an approval "
                                f"status alone (exit {code}, founder={got.get('founder')}, "
                                f"run_approval={got.get('run_approval')}); nothing it cannot answer for holds it")


if __name__ == "__main__":
    unittest.main()
