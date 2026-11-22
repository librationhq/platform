"""Independent ordinary enrollment and literal table declaration cases."""
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

from test_checks import Tmp, codeowners, commit, git, put, tier

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from db import apply_harness


class StackedProbeReview(Tmp):
    def setUp(self):
        super().setUp()
        git(self.dir, "init", "-q", "-b", "main")
        since = commit(self.dir, "fictional history", **{"README.md": "Fictional check fixture."})
        self.road = pathlib.Path(self.dir, "road")
        self.road.mkdir()
        for name in ("decide.py", "tier.py", "trust.py", "attack_status.py", "codeowners.py", "scan.py"):
            shutil.copyfile(ROOT / "road" / name, self.road / name)
        original_map = (ROOT / "road/path_map.toml").read_text()
        self.map_text = original_map.replace(tier.load_map()["trust"]["since"], since)
        map_path = put(self.dir, "road/path_map.toml", self.map_text)
        put(self.dir, ".github/CODEOWNERS", codeowners.render(tier.load_map(map_path)))
        self.base = commit(self.dir, "the ordinary check policy")

    def test_new_sibling_after_first_addition_and_its_ownership_have_landed(self):
        sibling = "db/apply_probe_amber.py"
        previous = "db/apply_probe_cedar.py"
        original = "def probe(query):\n    assert query('SELECT 1') == '1'\n"
        # The first PR adds the safeguard and enrolls it with its keeper immediately.
        put(self.dir, previous, original)
        rule = f'  {{ glob = "{previous}", class = "FLOOR-TEST" }},\n'
        enrolled = self.map_text.replace("rules = [\n", "rules = [\n" + rule)
        map_path = put(self.dir, "road/path_map.toml", enrolled)
        put(self.dir, ".github/CODEOWNERS", codeowners.render(tier.load_map(map_path)))
        first = commit(self.dir, "add and enroll cedar check")
        second = commit(self.dir, "add independent amber check", **{sibling: original})
        git(self.dir, "checkout", "-q", "--detach", self.base)
        git(self.dir, "merge", "--squash", first)
        main = commit(self.dir, "approved cedar check and its ownership land")
        merged = git(self.dir, "merge-tree", "--write-tree", main, second)
        self.assertEqual(git(self.dir, "diff", "--name-only", main, merged), sibling)
        for path in (previous, "road/path_map.toml", ".github/CODEOWNERS"):
            self.assertEqual(git(self.dir, "ls-tree", main, path), git(self.dir, "ls-tree", merged, path))
        result = subprocess.run(
            [sys.executable, str(pathlib.Path(self.road) / "decide.py"), "plan", "--event",
             "pull_request_target", "--base", main, "--head", second, "--repo", self.dir],
            text=True, capture_output=True, check=True,
        )
        self.assertIn("suite | YES", result.stdout)
        self.assertIn("attack | YES", result.stdout)
        self.assertIn("founder | no", result.stdout)


class TableDeclarationReview(unittest.TestCase):
    def test_literal_tuple_with_a_python_type_annotation(self):
        table = "spine.fictional_amber_events"
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder, "apply_probe_amber.py")
            for annotation in ("", ": tuple[str, ...]"):
                path.write_text(f"INSERT_ONLY_TABLES{annotation} = ({table!r},)\n", encoding="utf-8")
                with self.subTest(annotation=annotation, entry="membership"):
                    self.assertEqual(apply_harness.declared_insert_only_tables(folder), {table})
                with self.subTest(annotation=annotation, entry="apply"):
                    apply_harness.run_migration_probes(lambda _sql: self.fail("declaration-only"), folder)
