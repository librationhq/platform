"""The attack on #1214, round 2 (head 06385c65): one witness for tools/codex_ledger.py, failing on that head.
Run directly with Python: `python3 tools/codex_ledger_attack_1214_r2.py`.

It reuses the fixtures of tools/codex_ledger_test.py (small git repositories built in TMPDIR, main's road/ copied
from this tree, and a fake GitHub that answers GET only); no test reads the real repository or the network.

The founder's answer 2 of 1 December 2026 (issue 564): "Retiring one that touches his rulings, a protected
sentence, a promise or a wall path goes to his weekly docket. Consolidation [...] retires the others."

  Prose    The round-2 cure frees a retirement from the docket when every path it touches is of class TOOL or
           PROSE. But his rulings and his words are also kept in prose. On main, FORKS.md is "the founder-judgment
           ledger": "The founder decides every fork", with each ruling recorded beneath it as "Ruling (<date>,
           the founder, final)". Main's map classes it PROSE (`**/*.md`), and PRODUCT_RULINGS.md does not name it.
           And a word pin that reads its register through a path written as one string (`REPO / "a/b.md"`, the
           commonest spelling) is not seen by the pin reading, so a prose register of his sentences read that way
           is free too. A Codex pull request that rewords one of his rulings there, proposed for retirement,
           is left off the docket: Consolidation retires it without him.
"""
import os, sys, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import codex_ledger_test as T  # noqa: E402

FORKS = (b"# FORKS: the founder-judgment ledger (fictional)\n\n*The founder decides every fork. Rulings are recorded "
         b"beneath each fork.*\n\n## F-001: What the product is called: RULED 2026-07-20\n\n"
         b"**Ruling (2026-07-20, the founder, final).** (a): one fictional name, unadorned.\n")
PIN = "packages/spine/tests/test_prompts.py"
REGISTER = "exchange/SEATED_SENTENCES_FICTIONAL.md"
PIN_TEXT = (b"# The ratified prompts and seated sentences (fictional pin)\nimport pathlib\n"
            b"REPO = pathlib.Path(__file__).resolve().parents[3]\n"
            b"SEATED = REPO / \"exchange/SEATED_SENTENCES_FICTIONAL.md\"\n")
SEATED = b"# Seated sentences (fictional register)\n\n1. A fictional seated sentence.\n"


class Prose(T.LedgerCase):
    def test_a_retirement_that_rewords_his_ruling_or_a_pinned_sentence_in_prose_goes_to_the_docket(self):
        """A Codex pull request that rewords a ruling in his judgment ledger, or a sentence in a register his word
        pin reads, is proposed for retirement (every issue it names is closed) and is on the docket."""
        base = self.land(self.root, {"FORKS.md": FORKS, PIN: PIN_TEXT, REGISTER: SEATED})
        self.gh.issues[7] = {"state": "closed"}
        cases = {1401: ("FORKS.md", FORKS.replace(b"one fictional name", b"another fictional name")),
                 1402: (REGISTER, SEATED.replace(b"A fictional", b"A reworded fictional"))}
        for n, (path, data) in cases.items():
            self.gh.add_pull(n, self.land(base, {path: data}), f"codex/prose-{n}", title="Reword one line", body="For #7.")
        rows = self.run_ledger(self.land(base, {"README.md": b"main moved on\n"}))
        for n, (path, _data) in cases.items():
            with self.subTest(path):
                self.assertEqual(rows[n]["fate"], "retire (proposed)")
                self.assertTrue(rows[n]["docket"], f"{path}: retired off the docket, {rows[n]['docket_reasons']}")


if __name__ == "__main__":
    unittest.main()
