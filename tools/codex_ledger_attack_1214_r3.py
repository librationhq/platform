"""The attack on #1214, round 3 (head be49fb3c): one witness for tools/codex_ledger.py, failing on that head.
Run directly with Python: `python3 tools/codex_ledger_attack_1214_r3.py`.

It reuses the fixtures of tools/codex_ledger_test.py (small git repositories built in TMPDIR, main's road/ copied
from this tree, and a fake GitHub that answers GET only); no test reads the real repository or the network.

The founder's answer 2 of 1 December 2026 (issue 564): "Retiring one that touches his rulings, a protected
sentence, a promise or a wall path goes to his weekly docket. Consolidation [...] retires the others."

  Code     The round-3 cure frees a retirement whose paths are all a tool's code (class TOOL, no document). But a
           tool's code holds his rulings too. On main, crucible/check_census.py (TOOL: `crucible/check_*.py`) opens
           "WHY IT EXISTS (the founder's ruling, 2026-08-30 ...)" and quotes him: His ruling was "Build it — the
           three shapes."; crucible/boot.sh carries "the founder's ruled DEPTH ORDER". And a word pin that reads a
           tool's module in a spelling the tool does not read (importlib) is not caught by the retirement rule
           either, though the ledger's own header says "only the retirement rule catches it". A Codex pull
           request that rewords his ruling there, or his sentence in such a module, proposed for retirement, is
           left off the docket: Consolidation retires it without him.
"""
import os, sys, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import codex_ledger_test as T  # noqa: E402

CENSUS = "crucible/check_census.py"
CENSUS_TEXT = (b'"""check_census.py (fictional): a countable claim is derived or remembered.\n\n'
               b'WHY IT EXISTS (the founder\'s ruling, 2026-08-30): His ruling was "Build it, the three shapes."\n'
               b'"""\nSHAPES = ("footprint", "edges", "sites")\n')
PIN = "packages/spine/tests/test_prompts.py"
PIN_TEXT = (b"# The ratified prompts (fictional pin)\nimport importlib\n"
            b"WORDS = importlib.import_module(\"tools.\" + \"seated_words\")  # a spelling the ledger does not read\n")
WORDS = "tools/seated_words.py"
WORDS_TEXT = b'SEATED = ("A fictional seated sentence.",)\n'


class Code(T.LedgerCase):
    def test_a_retirement_that_rewords_his_ruling_or_a_pinned_sentence_in_a_tools_code_goes_to_the_docket(self):
        """A Codex pull request that rewords the ruling a tool's code records, or a sentence in a tool module a word
        pin imports through importlib, is proposed for retirement (every issue it names is closed) and is on the
        docket."""
        base = self.land(self.root, {CENSUS: CENSUS_TEXT, PIN: PIN_TEXT, WORDS: WORDS_TEXT})
        self.gh.issues[7] = {"state": "closed"}
        cases = {1501: (CENSUS, CENSUS_TEXT.replace(b"Build it, the three shapes.", b"Build two shapes.")),
                 1502: (WORDS, WORDS_TEXT.replace(b"A fictional", b"A reworded fictional"))}
        for n, (path, data) in cases.items():
            self.gh.add_pull(n, self.land(base, {path: data}), f"codex/code-{n}", title="Reword one line", body="For #7.")
        rows = self.run_ledger(self.land(base, {"README.md": b"main moved on\n"}))
        for n, (path, _data) in cases.items():
            with self.subTest(path):
                self.assertEqual(rows[n]["fate"], "retire (proposed)")
                self.assertTrue(rows[n]["docket"], f"{path}: retired off the docket, {rows[n]['docket_reasons']}")


if __name__ == "__main__":
    unittest.main()
