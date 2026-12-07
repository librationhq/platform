"""An attack on #1183: two files the founder ruled keeper-owned are given to an approver.

His recorded answers of 22 November 2026, each posted by the agents' App:
  issue 480, comment 7072_523_599: "Preserve his approved update format in one keeper-owned file. The format needs
  the authorized source words and a protected adoption change." (the file: PLATFORM_UPDATE_FORMAT.md, #672)
  issue 476, comment 7072_522_667: "Admit only the previously kept, founder-authorized floor wording to a
  keeper-protected file" (the file: exchange/FLOOR-ENUMERATIONS.md, #676)

The handover of #973 names its files one by one and names neither. A change to either must ask for him, by the tier
and by the code-owner file. No network.     python3 -E -s -B -m unittest road.test_approve_attack_1183_keepers"""
import json, os, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KEEPERS = ("PLATFORM_UPDATE_FORMAT.md", "exchange/FLOOR-ENUMERATIONS.md")


class FilesTheFounderRuledKeeperOwned(unittest.TestCase):
    def test_a_change_to_one_asks_for_the_founder(self):
        """Through the program the deciding workflow runs: for an added file and for a later edit."""
        for name in KEEPERS:
            for status in ("A", "M"):
                with self.subTest(name=name, status=status), tempfile.TemporaryDirectory() as folder:
                    changes = os.path.join(folder, "changes.tsv")
                    with open(changes, "w", encoding="utf-8") as fh:
                        fh.write(f"{status}\t{name}\n")
                    done = subprocess.run([sys.executable, os.path.join(HERE, "tier.py"), "--changes", changes],
                                          capture_output=True, text=True)
                    self.assertEqual(done.returncode, 0, done.stderr)
                    answer = json.loads(done.stdout)
                    self.assertTrue(answer["needs"]["founder"], answer["line"])

    def test_the_code_owner_file_gives_one_to_the_keepers(self):
        """By git's own matcher in exact letter case; every line of the file has the one owner."""
        with open(os.path.join(ROOT, ".github", "CODEOWNERS"), encoding="utf-8") as fh:
            lines = [line.split() for line in fh if line.strip() and not line.startswith("#")]
        self.assertEqual({words[1] for words in lines}, {"@librationhq/keepers"})
        with tempfile.TemporaryDirectory() as repo:
            subprocess.run(["git", "init", "-q", repo], check=True, capture_output=True)
            with open(os.path.join(repo, ".git", "info", "exclude"), "w", encoding="utf-8") as fh:
                fh.writelines(words[0] + "\n" for words in lines)
            done = subprocess.run(["git", "-C", repo, "-c", "core.ignorecase=false", "check-ignore", "--no-index",
                                   "--stdin", "-z"], input="\0".join(KEEPERS + ("REVIEW.md",)).encode(),
                                  capture_output=True)
        owned = set(done.stdout.decode().split("\0")) - {""}
        self.assertIn("REVIEW.md", owned)  # the matcher sees what it is for
        self.assertEqual(sorted(set(KEEPERS) - owned), [])


if __name__ == "__main__":
    unittest.main()
