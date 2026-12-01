"""Attack on #1168 (head 164a0132): a letter-case twin of a file the change walls as his words loses its attack.

The change makes `README.md` and `PLATFORM_UPDATE_FORMAT.md` WALL-WORDS, and wall rules match in any letter case
(road/tier.py `_any_case`). On main (acda07e1) no rule names `README.MD` or `PLATFORM_UPDATE_FORMAT.MD` (the PROSE
rule `**/*.md` reads letter case), so a change adding one is UNKNOWN and carries the full weight: the suite and an
attack. With the change it is WALL-WORDS: the suite and an approval, and no attack. The road's standing guard
(road/test_road.py `no_lighter`, against main's road before #959, and against main today) calls that lighter; the
guard's own samples hold no such spelling, so its test passes. The change says it is strictly additive.
    python3 -B road/test_attack_1168_words_twin.py
"""
import json, os, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_road as road  # noqa: E402  (the standing guard's own helpers: baseline_tier, asked, no_lighter, M)
import tier  # noqa: E402

FULL = {"suite", "attack"}  # what main's road asks for a change adding any of these names: UNKNOWN, the full weight
TWINS = ("README.MD", "Readme.MD", "README.Md", "PLATFORM_UPDATE_FORMAT.MD", "platform_update_format.MD")


class ACaseTwinOfANewWordsFile(unittest.TestCase):
    def test_the_standing_guard_finds_no_twin_lighter_than_on_main(self):
        before = road.baseline_tier()
        mb = before.load_map()
        lighter = []
        for path in TWINS:
            was, now = road.asked(before, mb, path), road.asked(tier, road.M, path)
            self.assertEqual(was, FULL, path)  # main's road before #959 asked what main asks today
            if not (road.no_lighter(was, now, path) and road.no_lighter(FULL, now, path)):
                lighter.append(f"{path}: main {sorted(FULL)} now {sorted(now)}")
        self.assertEqual(lighter, [], "\n".join(lighter))

    def test_the_tier_program_still_asks_for_the_attack(self):
        """Through the program road.yml runs (road/tier.py --changes): adding the twin needs an attack, as on main."""
        for path in TWINS:
            with self.subTest(path=path), tempfile.NamedTemporaryFile("w", suffix=".txt", encoding="utf-8") as fh:
                fh.write(f"A\t{path}\n"); fh.flush()
                done = subprocess.run([sys.executable, "-B", os.path.join(HERE, "tier.py"), "--changes", fh.name],
                                      capture_output=True, text=True)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertTrue(json.loads(done.stdout)["needs"]["attack"], f"{path}: {json.loads(done.stdout)['line']}")


if __name__ == "__main__":
    unittest.main()
