"""A later, separately approved enrollment on main must survive a clean stacked addition."""
from pathlib import Path
import shutil
import subprocess
import sys

from test_checks import Tmp, codeowners, commit, git, put, tier


class EvolvingEnrollment(Tmp):
    def test_concurrent_independent_enrollment_is_preserved_by_the_sibling(self):
        git(self.dir, "init", "-q", "-b", "main")
        seed = commit(self.dir, "fictional policy fixture", **{"README.md": "Fictional example.\n"})
        road = Path(self.dir) / "road"
        road.mkdir()
        source = Path(__file__).resolve().parent
        for module in ("decide", "tier", "trust", "attack_status", "codeowners", "scan"):
            shutil.copyfile(source / f"{module}.py", road / f"{module}.py")
        policy = (source / "path_map.toml").read_text().replace(tier.load_map()["trust"]["since"], seed)

        def store_map(text):
            mp = put(self.dir, "road/path_map.toml", text)
            put(self.dir, ".github/CODEOWNERS", codeowners.render(tier.load_map(mp)))

        def enroll(text, probe, anchor):
            rule = f'  {{ glob = "{probe}", class = "FLOOR-TEST" }},\n'
            self.assertEqual(text.count(anchor), 1)
            return text.replace(anchor, anchor + rule)

        store_map(policy)
        baseline = commit(self.dir, "base policy")
        first, second, other = [f"db/apply_probe_{name}.py" for name in ("cedar", "amber", "elm")]
        check = "def probe(query):\n    assert query('SELECT 1') == '1'\n"
        first_policy = enroll(policy, first, "rules = [\n")
        store_map(first_policy)
        parent = commit(self.dir, "first safeguard with its enrollment", **{first: check})
        sibling = commit(self.dir, "stack a new ordinary check", **{second: check})
        git(self.dir, "checkout", "-q", "--detach", baseline)
        git(self.dir, "merge", "--squash", parent)
        commit(self.dir, "approve first enrollment on main")
        anchor = '  { glob = "db/apply_harness.py", class = "FLOOR-TEST" },\n'
        store_map(enroll(first_policy, other, anchor))
        main = commit(self.dir, "approve a different safeguard on main", **{other: check})
        merged = git(self.dir, "merge-tree", "--write-tree", main, sibling)
        self.assertEqual(git(self.dir, "diff", "--name-status", main, merged), "A\t" + second)
        for path in (first, other, "road/path_map.toml", ".github/CODEOWNERS"):
            self.assertEqual(git(self.dir, "ls-tree", main, path), git(self.dir, "ls-tree", merged, path))

        def plan(event, head):
            return subprocess.run(
                [sys.executable, str(road / "decide.py"), "plan", "--repo", self.dir, "--event", event,
                 "--base", main, "--head", head, "--mode", "NO-QUEUE"], check=True, text=True, capture_output=True,
            ).stdout

        candidate = git(self.dir, "commit-tree", merged, "-p", main, "-p", sibling, "-m", "ordinary proposed merge")
        git(self.dir, "cherry-pick", sibling)
        fresh = git(self.dir, "rev-parse", "HEAD")
        self.assertEqual(git(self.dir, "rev-parse", fresh + "^{tree}"), merged)
        self.assertIn("founder | no", plan("pull_request_target", fresh))
        for event, head in (("pull_request", candidate), ("merge_group", candidate), ("push", candidate),
                            ("pull_request_target", sibling)):
            with self.subTest(event=event):
                summary = plan(event, head)
                self.assertIn("suite | YES", summary)
                self.assertIn("attack | YES", summary)
                self.assertIn("founder | no", summary)
