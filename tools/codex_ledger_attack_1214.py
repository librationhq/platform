"""The attack on #1214, round 1 (head bb34d4d9): two witnesses for tools/codex_ledger.py, each failing on that head.
Run directly with Python: `python3 tools/codex_ledger_attack_1214.py`.

They reuse the fixtures of tools/codex_ledger_test.py (small git repositories built in TMPDIR, main's road/ copied
from this tree, and a fake GitHub that answers GET only); no test reads the real repository or the network.

The founder's answer 2 of 1 December 2026 (issue 564): "retire: with a reason and evidence. Retiring one that
touches his rulings, a protected sentence, a promise or a wall path goes to his weekly docket. Consolidation [...]
retires the others"; and "needs a successor: journey work first".

  Docket   The law, wall 3: "the founder's ratified words are pinned by tests, and the pins and the texts they read
           are wall paths [...] On the console's panels the founder has ruled, every sentence is his." Main's word
           pins (class WALL-WORDS) read his sentences where they live: the console's panels (web/src/console/*.tsx,
           read by test_console_panel_sentences.py), the notice templates (packages/spine/notify/templates.py, read
           by test_notice_templates.py) and the prompts (packages/spine/understand/prompts.py, imported by
           test_prompts.py). Main's map classes those files PRODUCT and no ruling names them, so a Codex pull
           request that rewords his sentence there, proposed for retirement, is left off the docket: Consolidation
           retires it without him.
  Title    "throwaway" anywhere in a title proposes retirement, ahead of "needs a successor": a journey pull
           request that replaces a throwaway stub is proposed for retirement, not listed first for a successor.
"""
import os, sys, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import codex_ledger_test as T  # noqa: E402

# Fictional word pins, in the shapes main's own pins use to reach the live files (a folder and a file name; a file
# name as a string; a module import), at the paths main's map classes WALL-WORDS.
PINS = {"packages/spine/tests/test_console_panel_sentences.py":
        b"# THE PANELS' SENTENCES ARE HIS (fictional pin)\nimport pathlib\n"
        b"REPO = pathlib.Path(__file__).resolve().parents[3]\nCONSOLE = REPO / \"web\" / \"src\" / \"console\"\n"
        b"HOLDS = \"Holds.tsx\"\n",
        "packages/spine/tests/test_notice_templates.py":
        b"# The ratified notice templates (fictional pin)\nSTORE = \"templates.py\"\n",
        "packages/spine/tests/test_prompts.py":
        b"# The ratified prompts (fictional pin)\nfrom packages.spine.understand import prompts as P  # noqa: E402\n"}
HOMES = {"web/src/console/Holds.tsx": b"export const HOLD_LINE = \"A fictional ruled sentence.\";\n",
         "packages/spine/notify/templates.py": b"NOTICE = \"A fictional ratified notice.\"\n",
         "packages/spine/understand/prompts.py": b"PROMPT = \"A fictional ratified prompt.\"\n"}


class Docket(T.LedgerCase):
    def test_his_words_where_they_live_send_a_retirement_to_the_docket(self):
        """A Codex pull request that rewords one of his ratified sentences in the file a WALL-WORDS pin reads it
        from, proposed for retirement (every issue it names is closed), is on the docket."""
        base = self.land(self.root, {**PINS, **HOMES})
        self.gh.issues[7] = {"state": "closed"}
        cases = {}
        for n, path in enumerate(HOMES, 1301):
            cases[n] = path
            head = self.land(base, {path: HOMES[path].replace(b"A fictional", b"A reworded fictional")})
            self.gh.add_pull(n, head, f"codex/words-{n}", title="Reword one line", body="For #7.")
        rows = self.run_ledger(self.land(base, {"README.md": b"main moved on\n"}))
        for n, path in cases.items():
            with self.subTest(path):
                self.assertEqual(rows[n]["fate"], "retire (proposed)")
                self.assertTrue(rows[n]["docket"], f"{path}: retired off the docket, {rows[n]['docket_reasons']}")


class Title(T.LedgerCase):
    def test_a_title_that_only_mentions_throwaway_proposes_no_retirement(self):
        """The word names what the change removes or denies, not the change: no ground to retire it, and journey
        work stays first among those that need a successor."""
        titles = {1311: "Journey 3: replace the throwaway stub with the real mailbox",
                  1312: "Remove the throwaway cache from the appeal path",
                  1313: "Not a throwaway: the appeal receipt"}
        for n, title in titles.items():
            self.gh.add_pull(n, self.land(self.root, {"tools/a.py": f"a = {n}\n".encode()}), f"codex/t{n}", title=title)
        rows = self.run_ledger(self.land(self.root, {"README.md": b"main moved on\n"}))
        for n, title in titles.items():
            with self.subTest(title):
                self.assertEqual((rows[n]["fate"], rows[n]["retire_reasons"]), ("needs a successor", []))
        self.assertTrue(rows[1311]["journey"])


if __name__ == "__main__":
    unittest.main()
