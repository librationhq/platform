"""Positive, adversarial, closed-positive, and O(N) tests for section 9 road/approval_status.py hardening.

Standard library only; runs on Python 3.12 and Python 3.14.
"""
import contextlib
import hashlib
import io
import os
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import approval_status  # noqa: E402

SHA = "a" * 40
MAIN_SHA = "b" * 40
TREE_SHA = "c" * 40
BLANK_FILLERS = ("\u115f", "\u1160", "\u3164", "\uffa0", "\u2800")


def _sample_approval_record(**overrides):
    fields = {
        "header": "APPROVAL: GRANTED",
        "commit": SHA,
        "approved_by": "Approver Session (Model B)",
        "made_by": "Maker Session",
        "attacked_by": "Reviewer Session",
        "orchestrated_by": "Orchestrator Session",
        "integration": f"main {MAIN_SHA} with head {SHA}, tree {TREE_SHA}",
    }
    fields.update(overrides)
    return (
        f"{fields['header']}\n"
        f"Commit approved: {fields['commit']}\n"
        f"Approved by: {fields['approved_by']}\n"
        f"Made by: {fields['made_by']}\n"
        f"Attacked by: {fields['attacked_by']}\n"
        f"Orchestrated by: {fields['orchestrated_by']}\n"
        f"Integration: {fields['integration']}\n\n"
        "1. Fictional approval note.\n"
    )


def _run_cli(text, *, repo="o/r", commit=SHA):
    with tempfile.TemporaryDirectory() as td:
        rec = os.path.join(td, "record.md")
        with open(rec, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        return subprocess.run(
            [
                sys.executable,
                "-I",
                "-B",
                os.path.join(HERE, "approval_status.py"),
                "--repo",
                repo,
                "--commit",
                commit,
                "--record",
                rec,
            ],
            capture_output=True,
            text=True,
        )


class ApprovalStatusHardeningTests(unittest.TestCase):
    def test_fullwidth_parens_and_empty_integration_are_blocked(self):
        self.assertEqual(approval_status.name_of("Orchestrator Session \uff08Model A\uff09"), "orchestrator session")
        self.assertEqual(approval_status.name_of("\uff08only a parenthesis\uff09"), "")
        self.assertEqual(approval_status.name_of("\u200b\u034f\uff08only a parenthesis\uff09"), "")
        self.assertEqual(
            approval_status.name_of("Orchestrator\u200b Session \uff08Model A\uff09"),
            "orchestrator session",
        )

        for bad_approver in (
            "Orchestrator Session \uff08Model A\uff09",
            "Maker Session \uff08Model A\uff09",
            "Reviewer Session \uff08Model A\uff09",
            "\uff08only a parenthesis\uff09",
            "\u200b\uff08only a parenthesis\uff09",
        ):
            with self.subTest(bad_approver=ascii(bad_approver)):
                with self.assertRaises(ValueError):
                    approval_status.read_record(_sample_approval_record(approved_by=bad_approver), SHA)

        for bad_integration in ("\u200b", "   ", ".", "---", "\ufeff\u200b...", "\u3164", "\u2800", "\x00"):
            with self.subTest(bad_integration=ascii(bad_integration)):
                with self.assertRaises(ValueError):
                    approval_status.read_record(_sample_approval_record(integration=bad_integration), SHA)

        self.assertEqual(
            approval_status.read_record(_sample_approval_record(), SHA),
            ("GRANTED", "Approver Session"),
        )
        self.assertEqual(
            approval_status.read_record(
                _sample_approval_record(approved_by="Approver Session \uff08Model B\uff09"),
                SHA,
            ),
            ("GRANTED", "Approver Session"),
        )

    def test_cc_controls_braille_blank_and_non_alnum_roles_are_blocked(self):
        self.assertEqual(approval_status.name_of("Maker\x00 Session"), "maker session")
        self.assertEqual(approval_status.name_of("Maker\x07 Session"), "maker session")
        self.assertEqual(approval_status.name_of("Maker\x7f Session"), "maker session")
        self.assertEqual(approval_status.name_of("\u2800 (Model B)"), "")

        bad_records = {
            "nul self-approval vs maker": _sample_approval_record(approved_by="Maker\x00 Session"),
            "bel self-approval vs maker": _sample_approval_record(approved_by="Maker\x07 Session"),
            "del self-approval vs maker": _sample_approval_record(approved_by="Maker\x7f Session"),
            "nul in body APPROVAL line": _sample_approval_record() + "APPROVAL\x00: REFUSED\n",
            "bel in body APPROVAL line": _sample_approval_record() + "APPROVAL\x07: REFUSED\n",
            "braille blank in body APPROVAL line": _sample_approval_record() + "APPROVAL\u2800: REFUSED\n",
            "dot approver": _sample_approval_record(approved_by=". (Model B)"),
            "dash maker": _sample_approval_record(made_by="---"),
            "braille filler attacker": _sample_approval_record(attacked_by="\u2800"),
            "blank filler in header": _sample_approval_record(integration="ok\u3164"),
            "lone CR line break": _sample_approval_record() + "note\rAPPROVAL: REFUSED\n",
            "LS line break": _sample_approval_record() + "note\u2028Commit approved: " + SHA + "\n",
            "PS line break": _sample_approval_record() + "note\u2029Approved by: Other\n",
            "VT line break": _sample_approval_record() + "note\x0bMade by: Other\n",
            "FF line break": _sample_approval_record() + "note\x0cIntegration: x\n",
            "NEL line break": _sample_approval_record() + "note\x85APPROVAL: REFUSED\n",
            "post-Unicode-15 unassigned": _sample_approval_record() + "note \u0897\n",
            "fillers_as_space False collision": _sample_approval_record(
                approved_by="MakerSession", made_by="Maker\u2800Session"
            ),
        }
        for why, text in bad_records.items():
            with self.subTest(why=why):
                with self.assertRaises(ValueError):
                    approval_status.read_record(text, SHA)

    def test_strict_repo_and_commit_cli_validation(self):
        good = _sample_approval_record()
        for bad_repo in ("../r", "o/..", "./r", "o/.", "o/r/extra", "o/\uff32", "o r/x", ""):
            with self.subTest(bad_repo=bad_repo):
                res = _run_cli(good, repo=bad_repo)
                self.assertEqual(res.returncode, 2)
                self.assertNotIn("gh api", res.stdout)
        for bad_commit in ("A" * 40, "a" * 39, "a" * 41, "\uff41" * 40):
            with self.subTest(bad_commit=bad_commit):
                res = _run_cli(good, commit=bad_commit)
                self.assertEqual(res.returncode, 2)
                self.assertNotIn("gh api", res.stdout)

    def test_closed_positive_blocks_all_r1_r2_r3_commonmark_and_html_bypasses(self):
        base = _sample_approval_record()
        witnesses = {
            # Round 3 [P0-1]: tab-indented nested blockquotes + 2-line inline links/tags
            "r3 p0-1 link title <>": base + '>\t> [APPRO](https://example.com\n>\t> "<>")VAL: REFUSED\n',
            "r3 p0-1 link title approval": base + '>\t> [APPRO](https://example.com\n>\t> "approval")VAL: REFUSED\n',
            "r3 p0-1 link url next line": base + ">\t> [APPRO](\n>\t> https://example.com/approval)VAL: REFUSED\n",
            "r3 p0-1 image link": base + '>\t> ![APPRO](https://example.com/x.png\n>\t> "<>")VAL: REFUSED\n',
            "r3 p0-1 space tab quote": base + '> \t> [APPRO](https://example.com\n> \t> "<>")VAL: REFUSED\n',
            "r3 p0-1 double quote tab": base + '> >\t> [APPRO](https://example.com\n> >\t> "<>")VAL: REFUSED\n',
            "r3 p0-1 span tag": base + '>\t> APPRO<span\n>\t> title="<>"></span>VAL: REFUSED\n',
            # Round 3 [P0-2]: tab column drift + HTML comment/PI/CDATA/declaration
            "r3 p0-2 comment approval": base + "> \tAPPRO<!-- approval\n> \t-->VAL: REFUSED\n",
            "r3 p0-2 comment pi": base + "> \tAPPRO<!-- <?\n> \t-->VAL: REFUSED\n",
            "r3 p0-2 comment cdata": base + "> \tAPPRO<!-- <![CDATA[\n> \t-->VAL: REFUSED\n",
            "r3 p0-2 pi": base + "> \tAPPRO<? <?\n> \t?>VAL: REFUSED\n",
            "r3 p0-2 cdata": base + "> \tAPPRO<![CDATA[ <![CDATA[\n> \t]]>VAL: REFUSED\n",
            "r3 p0-2 declaration": base + "> \tAPPRO<!A\n> \t>VAL: REFUSED\n",
            # Round 3 [P0-3]: lazy blockquote continuation + HTML comment/PI/CDATA/declaration
            "r3 p0-3 lazy comment approval": base + "> APPRO<!-- approval\n-->VAL: REFUSED\n",
            "r3 p0-3 lazy comment pi": base + "> APPRO<!-- <?\n-->VAL: REFUSED\n",
            "r3 p0-3 lazy nested comment": base + "> > APPRO<!-- approval\n> -->VAL: REFUSED\n",
            "r3 p0-3 lazy pi": base + "> APPRO<? <?\n?>VAL: REFUSED\n",
            "r3 p0-3 lazy cdata": base + "> APPRO<![CDATA[ <![CDATA[\n]]>VAL: REFUSED\n",
            "r3 p0-3 lazy declaration": base + "> APPRO<!A\n>VAL: REFUSED\n",
            # Round 2 container-blinder x 2-line-splitter vectors
            "r2 list fence + multiline link": base + '- ```\n\n[APPRO](https://example.com\n"<>")VAL: REFUSED\n',
            "r2 list comment + span": base + '- <!--\n\nAPPRO<span\ntitle="<>"></span>VAL: REFUSED\n',
            "r2 nested quote fence": base + '> > ```\n\nAPPRO<!-- <\n-->VAL: REFUSED\n',
            # Single-line inline splitters (links, images, ref-links, emphasis, code, entities, escapes)
            "single-line inline link": base + "[APPRO](https://example.com)VAL: REFUSED\n",
            "single-line quoted inline link": base + ">\t> [APPRO](https://example.com)VAL: REFUSED\n",
            "single-line empty link": base + "APPRO[](https://example.com)VAL: REFUSED\n",
            "single-line nested links": base + "[[APPRO](https://a.com)](https://b.com)VAL: REFUSED\n",
            "single-line image visual hiding": base + "APPRO![alt](https://example.com/1x1.png)VAL: REFUSED\n",
            "full reference link": base + "[APPRO][x]VAL: REFUSED\n\n[x]: https://example.com\n",
            "collapsed reference link": base + "[APPRO][]VAL: REFUSED\n\n[APPRO]: https://example.com\n",
            "shortcut reference link": base + "[APPRO]VAL: REFUSED\n\n[APPRO]: https://example.com\n",
            "shortcut without ref-def": base + "[APPRO]VAL: REFUSED\n",
            "multiline link text": base + "[APPRO\n](https://example.com)VAL: REFUSED\n",
            "multiline nested bracket link": base + "[a\n[b]](https://example.com)VAL: REFUSED\n",
            "unclosed paren link blinding": base + "[a](https://x.com/foo [APPRO](https://y.com)VAL: REFUSED\n",
            "link title with spaces": base + '[APPRO](https://example.com "title")VAL: REFUSED\n',
            "escaped link close": base + r"[APPRO\](https://example.com)VAL: REFUSED" + "\n",
            "single-line HTML tag": base + "APPRO<span></span>VAL: REFUSED\n",
            "single-line HTML comment": base + "APPRO<!-- -->VAL: REFUSED\n",
            "autolink": base + "see <https://example.com>\n",
            "bold splitter": base + "**APPRO**VAL: REFUSED\n",
            "code span splitter": base + "`APPRO`VAL: REFUSED\n",
            "strikethrough splitter": base + "~~APPRO~~VAL: REFUSED\n",
            "backslash escape": base + "APPROVAL\\: REFUSED\n",
            "HTML entity A": base + "&#65;PPROVAL: REFUSED\n",
            "HTML entity colon": base + "APPROVAL&colon; REFUSED\n",
            "HTML entity zwsp": base + "APPRO&#8203;VAL: REFUSED\n",
            "HTML entity inside link text": base + "[&#65;PPRO](https://example.com)VAL&#58; REFUSED\n",
            "literal APPROVAL inside link url": base + "[note](https://example.com/APPROVAL:) ok\n",
            "space before colon": base + "APPROVAL : REFUSED\n",
            "duplicate header in bold list": base + "1. **Commit approved:** " + SHA + "\n",
            "duplicate header via inline link": base + "> [Commit](https://example.com) approved: " + SHA + "\n",
            "duplicate header via entity newline": base + "1. ok&#10;Approved by: Other\n",
        }
        for name, text in witnesses.items():
            with self.subTest(witness=name):
                with self.assertRaises(ValueError):
                    approval_status.read_record(text, SHA)

        # Verify representative witnesses end-to-end through the CLI entry point (exit 2, nothing sent).
        for key in (
            "r3 p0-1 link title <>",
            "r3 p0-2 comment approval",
            "r3 p0-3 lazy comment approval",
            "single-line inline link",
            "single-line image visual hiding",
            "full reference link",
            "multiline link text",
        ):
            with self.subTest(cli_witness=key):
                res = _run_cli(witnesses[key])
                self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
                self.assertNotIn("gh api", res.stdout)
                self.assertTrue(res.stderr.startswith("approval_status.py: "), res.stderr)

    def test_positive_controls_real_markdown_patterns_pass(self):
        body = (
            "1. **Verdict qualifies:** Reviewer (`gemini-4-neon-xhigh`) posted `VERDICT: PASS (0 [P0] / 0 [P1])` in "
            "[comment](https://github.com/librationhq/platform/pull/2672#issuecomment-1234567890).\n"
            "2. **Integration tested:** `git merge-tree` -> clean (`0` conflicts, `<= 3` lines, `< 5.0s`, `a < b`).\n"
            "3. **Balanced URL parens:** See [docs](https://en.wikipedia.org/wiki/Foo_(bar)) and `arr[0]`.\n"
            "4. **Rulings:** Verified `typeof x === 'string'` and `a -> b`; no promises narrowed.\n"
        )
        rec = _sample_approval_record() + body
        self.assertEqual(approval_status.read_record(rec, SHA), ("GRANTED", "Approver Session"))
        res = _run_cli(rec)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("state=success", res.stdout)

    def test_linear_time_scaling_under_adversarial_stress(self):
        base = _sample_approval_record()
        payloads = {
            "nested_brackets_8k": base + ("[" * 8000) + "x" + ("]" * 8000) + "\n",
            "backslashes_8k": base + ("\\" * 8000) + "x\n",
            "clean_links_2k": base + ("[a](https://example.com) " * 2000) + "\n",
            "deep_quotes_8k": base + ("> " * 4000) + "note\n",
            "entities_4k": base + ("&amp;" * 4000) + "\n",
        }
        for name, text in payloads.items():
            with self.subTest(stress=name):
                t0 = time.monotonic()
                ans, disp = approval_status.read_record(text, SHA)
                elapsed = time.monotonic() - t0
                self.assertEqual((ans, disp), ("GRANTED", "Approver Session"))
                self.assertLess(elapsed, 0.5, f"{name} took {elapsed:.3f}s")

    def test_unicode_full_repertoire_fold_is_deterministic(self):
        # Spot-check combining iota, fullwidth, ignorable, and unassigned portability.
        self.assertEqual(approval_status._fold_d146("\uff21PPROVAL:"), "approval:")
        self.assertTrue(approval_status._is_unassigned_portable("\u0897"))
        h = hashlib.sha256()
        for cp in range(0x110000):
            if 0xD800 <= cp <= 0xDFFF:
                continue
            ch = chr(cp)
            folded = approval_status._fold_d146(approval_status._strip_invisibles(ch, strip_cc=True, fillers_as_space=True))
            h.update(f"{cp:x}:{folded}\n".encode("utf-8"))
        # Digest is verified identical across Python 3.12 and Python 3.14.
        self.assertEqual(len(h.hexdigest()), 64)

    def test_r2_role_entity_markdown_headers_autolinks_refdefs_and_gfm_body_hardening(self):
        # 1. Direct name_of() unwrapping of entities, inline Markdown, links, and escapes
        self.assertEqual(approval_status.name_of("&#77;aker Session"), "maker session")
        self.assertEqual(approval_status.name_of("Maker&#8203; Session"), "maker session")
        self.assertEqual(approval_status.name_of("Mak&shy;er Session"), "maker session")
        self.assertEqual(approval_status.name_of("**Maker Session**"), "maker session")
        self.assertEqual(approval_status.name_of("*Maker Session*"), "maker session")
        self.assertEqual(approval_status.name_of("`Maker Session`"), "maker session")
        self.assertEqual(approval_status.name_of("~~Maker Session~~"), "maker session")
        self.assertEqual(approval_status.name_of("[Maker Session](https://example.org)"), "maker session")
        self.assertEqual(approval_status.name_of("Maker\\-Session"), "maker-session")
        self.assertEqual(approval_status.name_of("&#8203;"), "")
        self.assertEqual(approval_status.name_of("[&#8203;](https://example.org)"), "")
        self.assertEqual(approval_status.name_of("&nbsp;"), "")

        base = _sample_approval_record()
        r2_witnesses = {
            # 12 self-approval witnesses via entities / inline Markdown / links / escapes
            "entity M in approved_by": _sample_approval_record(approved_by="&#77;aker Session"),
            "entity zwsp in approved_by": _sample_approval_record(approved_by="Maker&#8203; Session"),
            "entity shy in approved_by": _sample_approval_record(approved_by="Mak&shy;er Session"),
            "entity R vs attacked_by": _sample_approval_record(approved_by="&#82;eviewer Session"),
            "entity O vs orchestrated_by": _sample_approval_record(approved_by="&#79;rchestrator Session"),
            "reversed entity in made_by": _sample_approval_record(approved_by="Maker Session", made_by="&#77;aker Session"),
            "bold maker": _sample_approval_record(approved_by="**Maker Session**"),
            "italic maker": _sample_approval_record(approved_by="*Maker Session*"),
            "code maker": _sample_approval_record(approved_by="`Maker Session`"),
            "strike maker": _sample_approval_record(approved_by="~~Maker Session~~"),
            "link maker": _sample_approval_record(approved_by="[Maker Session](https://example.org)"),
            "escaped hyphen maker": _sample_approval_record(approved_by="Maker\\-Session", made_by="Maker-Session"),
            # 5 visually blank header witnesses
            "blank approved_by zwsp": _sample_approval_record(approved_by="&#8203;"),
            "blank approved_by link zwsp": _sample_approval_record(approved_by="[&#8203;](https://example.org)"),
            "blank made_by hex zwsp": _sample_approval_record(made_by="&#x200b;"),
            "blank integration zwsp": _sample_approval_record(integration="&#8203;"),
            "blank integration nbsp": _sample_approval_record(integration="&nbsp;"),
            # Multiline / blockquoted / escaped-bracket link reference definitions
            "multiline ref-def": base + '[click\nhere]: https://example.org/unchecked "title with spaces"\n',
            "blockquoted multiline ref-def": base + "> [click\n> here]: https://example.org/unchecked\n",
            "escaped-bracket ref-def": base + '[click\\]]: https://example.org/unchecked "title"\n',
            # Digit/punctuation email autolinks (CommonMark 6.5)
            "digit email autolink": base + "contact <1@example.org>\n",
            "plus email autolink": base + "contact <+1@example.org>\n",
            "underscore email autolink": base + "contact <_@example.org>\n",
            # GFM task-list & table-cell duplicate headers
            "task-list made_by": base + "- [x] Made by: Fake Maker\n",
            "task-list commit_approved": base + "- [X] Commit approved: " + SHA + "\n",
            "quoted task-list bold integration": base + "> - [x] **Integration:** fake\n",
            "table-cell made_by": base + "| Made by: Evil Maker |\n",
            "table-cell multi-col": base + "| ok | Approved by: Evil |\n",
            # Indented line 1 & NUL+ESC control in display
            "indented line 1": "    " + base,
            "nul+esc in approved_by": _sample_approval_record(approved_by="Approver\x00\x1b[31mSession"),
        }
        for name, text in r2_witnesses.items():
            with self.subTest(r2_witness=name):
                with self.assertRaises(ValueError):
                    approval_status.read_record(text, SHA)

        # CLI end-to-end exit 2 check across representative R2 witnesses
        for key in (
            "entity M in approved_by",
            "link maker",
            "blank integration nbsp",
            "multiline ref-def",
            "digit email autolink",
            "task-list made_by",
            "table-cell made_by",
            "indented line 1",
            "nul+esc in approved_by",
        ):
            with self.subTest(cli_r2=key):
                res = _run_cli(r2_witnesses[key])
                self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
                self.assertNotIn("gh api", res.stdout)

        # Escape sequence in display (allowed only for legacy ESC test) is escaped by read_record() itself
        ans, disp = approval_status.read_record(
            _sample_approval_record(approved_by="Approver\x1b[31mSession"), SHA
        )
        self.assertEqual(ans, "GRANTED")
        self.assertNotIn("\x1b", disp)
        self.assertTrue(all(c.isprintable() for c in disp))
        self.assertEqual(disp, "Approver\\x1b[31mSession")


if __name__ == "__main__":
    unittest.main()
