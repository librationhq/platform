"""Independent Reviewer V2 adversarial witness for PR #3064 R2 (head 724a86f1).

Fictional data only; standard library only; runs on Python 3.12 and Python 3.14.
Demonstrates three blocking bypasses of road/approval_status.py (read_record, name_of,
and CLI entry point returning exit 0 with state=success):
  1. [P0] CommonMark 2.5 vs HTML5 Windows-1252 numeric character reference differential
     in _decode_html_entities(): all 27 Windows-1252-remapped C1 control entities
     (&#128;..&#159; / &#x80;..&#x9f;, including &#x85; NEL) decode via html.unescape()
     to printable non-Cc glyphs instead of C1 Cc controls, bypassing APPROVAL:,
     duplicate header guards, and name_of().
  2. [P1] HTML-entity-encoded forbidden line breaks (&#x2028;, &#x2029;, &#13;, &#11;,
     &#12;, &#x85;) bypass _FORBIDDEN_BREAKS and duplicate header guards because
     _FORBIDDEN_BREAKS runs only before entity decoding and _strip_invisibles()
     collapses non-LF breaks to spaces.
  3. [P1] GitHub Flavored Markdown MathJax delimiters ($$...$$ and $`...`$) bypass the
     closed-positive syntax gate and all three views, letting a PR comment visibly
     render a second APPROVAL: REFUSED or duplicate header while CLI exits 0.
"""
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import approval_status  # noqa: E402

SHA = "a" * 40
MAIN_SHA = "b" * 40
TREE_SHA = "c" * 40

# The 27 C1 control code points remapped to printable Windows-1252 glyphs by
# Python's html.unescape() (HTML5 §13.2.5.73), whereas CommonMark §2.5 / cmark-gfm
# decodes them directly to raw UTF-8 C1 control characters (Unicode category Cc).
C1_WINDOWS_1252_REMAPPED = (
    0x80, 0x82, 0x83, 0x84, 0x85, 0x86, 0x87, 0x88, 0x89, 0x8A, 0x8B, 0x8C,
    0x8E, 0x91, 0x92, 0x93, 0x94, 0x95, 0x96, 0x97, 0x98, 0x99, 0x9A, 0x9B,
    0x9C, 0x9E, 0x9F,
)


def _sample_record(body="1. Fictional approval note.\n", **overrides):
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
        f"{body}"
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


class ApprovalStatusAttack3064V2Tests(unittest.TestCase):
    def test_c1_numeric_entities_do_not_bypass_approval_headers_or_name_of(self):
        # Negative controls: valid record passes; adjacent non-Windows-1252 C1 entity (0x81) is rejected.
        clean = _sample_record()
        self.assertEqual(approval_status.read_record(clean, SHA), ("GRANTED", "Approver Session"))
        ctrl_cli = _run_cli(clean)
        self.assertEqual(ctrl_cli.returncode, 0, ctrl_cli.stderr)
        self.assertIn("state=success", ctrl_cli.stdout)
        with self.assertRaises(ValueError):
            approval_status.read_record(_sample_record("APPRO&#129;VAL: REFUSED\n"), SHA)
        self.assertEqual(approval_status.name_of("Maker&#129; Session"), "maker session")

        # Attack 1a: All 27 Windows-1252-remapped C1 control numeric entities (dec & hex) must be refused.
        for cp in C1_WINDOWS_1252_REMAPPED:
            for entity in (f"&#{cp};", f"&#x{cp:x};"):
                rec = _sample_record(f"APPRO{entity}VAL: REFUSED\n")
                with self.subTest(vector=f"APPRO{entity}VAL"):
                    with self.assertRaises(ValueError):
                        approval_status.read_record(rec, SHA)

        # Attack 1b: Colon-split APPROVAL and all 6 duplicate headers prefixed/split by &#x80; must be refused.
        header_vectors = {
            "colon split &#x80;": "APPROVAL&#x80;: REFUSED\n",
            "NEL &#x85; split": "APPRO&#x85;VAL: REFUSED\n",
            "prefixed Commit approved": f"&#x80;Commit approved: {SHA}\n",
            "prefixed Approved by": "&#x80;Approved by: Fake Approver\n",
            "prefixed Made by": "&#x80;Made by: Fake Maker\n",
            "split Made by": "Ma&#x80;de by: Fake Maker\n",
            "prefixed Attacked by": "&#x80;Attacked by: Fake Reviewer\n",
            "prefixed Orchestrated by": "&#x80;Orchestrated by: Fake Orchestrator\n",
            "prefixed Integration": "&#x80;Integration: fake integration\n",
        }
        for label, body in header_vectors.items():
            with self.subTest(header_vector=label):
                with self.assertRaises(ValueError):
                    approval_status.read_record(_sample_record(body), SHA)

        # Attack 1c: End-to-end CLI must exit 2 and print no gh api call.
        for label, body in (
            ("dec_128", "APPRO&#128;VAL: REFUSED\n"),
            ("hex_80", "APPRO&#x80;VAL: REFUSED\n"),
            ("hex_85_NEL", "APPRO&#x85;VAL: REFUSED\n"),
            ("dup_made_by_80", "&#x80;Made by: Fake Maker\n"),
        ):
            with self.subTest(cli_vector=label):
                res = _run_cli(_sample_record(body))
                self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
                self.assertNotIn("gh api", res.stdout)

        # Attack 1d: Public name_of() must strip C1 control entities per CommonMark §2.5, not remap to € / ….
        self.assertEqual(approval_status.name_of("Maker&#128; Session"), "maker session")
        self.assertEqual(approval_status.name_of("Maker&#x80; Session"), "maker session")
        self.assertEqual(approval_status.name_of("Maker&#x85; Session"), "maker session")

    def test_entity_encoded_forbidden_line_breaks_do_not_bypass_duplicate_headers(self):
        # Negative controls: clean record passes; raw forbidden breaks and &#10; are rejected.
        self.assertEqual(approval_status.read_record(_sample_record(), SHA), ("GRANTED", "Approver Session"))
        for ctrl in (
            "1. ok\u2028Commit approved: " + SHA + "\n",
            "1. ok\u2029Approved by: Fake\n",
            "1. ok&#10;Approved by: Fake\n",
        ):
            with self.assertRaises(ValueError):
                approval_status.read_record(_sample_record(ctrl), SHA)

        # Attack 2: HTML-entity-encoded forbidden line breaks before duplicate headers must be refused.
        vectors = {
            "entity LS U+2028": f"1. ok&#x2028;Commit approved: {SHA}\n",
            "entity PS U+2029": "1. ok&#x2029;Approved by: Fake Approver\n",
            "entity CR U+000D": "1. ok&#13;Made by: Fake Maker\n",
            "entity VT U+000B": "1. ok&#11;Made by: Fake Maker\n",
            "entity FF U+000C": "1. ok&#12;Integration: fake integration\n",
            "entity NEL U+0085": "1. ok&#x85;Approved by: Fake Approver\n",
        }
        for label, body in vectors.items():
            rec = _sample_record(body)
            with self.subTest(entity_break=label):
                with self.assertRaises(ValueError):
                    approval_status.read_record(rec, SHA)
                res = _run_cli(rec)
                self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
                self.assertNotIn("gh api", res.stdout)

    def test_gfm_math_delimiters_do_not_smuggle_second_approval_or_duplicate_header(self):
        # Negative controls: plain currency prose with single $ passes; literal APPROVAL: REFUSED is rejected.
        plain_currency = _sample_record("1. Verified fictional cost cap stays below $50 per month.\n")
        self.assertEqual(approval_status.read_record(plain_currency, SHA), ("GRANTED", "Approver Session"))
        self.assertEqual(_run_cli(plain_currency).returncode, 0)
        with self.assertRaises(ValueError):
            approval_status.read_record(_sample_record("APPROVAL: REFUSED\n"), SHA)

        # Attack 3: GitHub PR comment MathJax delimiters ($$...$$ and $`...`$) visibly render
        # APPROVAL: REFUSED or duplicate headers on GitHub while bypassing the closed-positive gate.
        math_vectors = {
            "inline backtick empty math splitter": "APPRO$`{}`$VAL: REFUSED\n",
            "inline backtick latex text": "$`\\text{APPRO}\\text{VAL: REFUSED}`$\n",
            "display math block APPROVAL": "$$\n\\text{APPRO}\\text{VAL: REFUSED}\n$$\n",
            "display math block duplicate Made by": "$$\n\\text{Made by: Fake Maker}\n$$\n",
        }
        for label, body in math_vectors.items():
            rec = _sample_record(body)
            with self.subTest(gfm_math=label):
                with self.assertRaises(ValueError):
                    approval_status.read_record(rec, SHA)
                res = _run_cli(rec)
                self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
                self.assertNotIn("gh api", res.stdout)


if __name__ == "__main__":
    unittest.main()
