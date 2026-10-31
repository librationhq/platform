"""test_t3_trail.py — the witness for `evals/t3_trail.py` over the real trail.

The failure modes, written before the verifier: the trail (3_Engineering.md:2248's
interim log, `exchange/T3_TRAIL.md`) stops being a chain when a past row is
edited, dropped, reordered or has a row inserted above it; when a row is
malformed; when its sequence has a gap; when a capture date runs backwards or
precedes its act; when a founder row carries neither a loop-record hash nor the
explicit null; when its bytes are not UTF-8; and when a row takes the shape
the landing checker's check 4 reads as a digest claim.

This module runs in the oracle, which checks out at default depth and cannot
see the base, so it judges the chain of the file in the tree it runs in, and
nothing relative to a base. The base-relative rule (the base's bytes a prefix
of the head's) belongs to the landing checker's check 6, and its witnesses are
the class TheTrailCheck. No database; no git.
"""
from __future__ import annotations

import importlib.util
import os
import pathlib
import sys
import unittest

REPO = pathlib.Path(__file__).resolve().parents[3]


def _load(rel: str, name: str):
    spec = importlib.util.spec_from_file_location(name, REPO / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


T3 = _load("evals/t3_trail.py", "_t3_trail_under_test")
REAL = (REPO / T3.PATH).read_bytes()


def _split(data: bytes) -> tuple[list[str], list[str]]:
    lines = data.decode("utf-8")[:-1].split("\n")
    i = lines.index(T3.SEPARATOR) + 1
    return lines[:i], lines[i:]


def _join(head: list[str], rows: list[str]) -> bytes:
    return ("\n".join(head + rows) + "\n").encode("utf-8")


def _chain(head: list[str], fields: list[tuple]) -> bytes:
    """A trail whose rows are re-chained, so only the defect under test is wrong."""
    rows, prev = [], T3.GENESIS_PREV
    for f in fields:
        line = T3.row(tuple(f[:8]) + (prev,))
        rows.append(line)
        prev = T3.row_hash(line)
    return _join(head, rows)


def _fields(line: str) -> list[str]:
    return line[2:-2].split(" | ")


class TheRealTrail(unittest.TestCase):

    def test_W1_the_chain_verifies_over_the_real_file(self):
        head, rows = _split(REAL)
        self.assertGreaterEqual(len(rows), 1)
        self.assertEqual(len(rows), T3.verify(REAL))

    def test_row_1_starts_from_the_stated_constant(self):
        _, rows = _split(REAL)
        self.assertEqual(T3.GENESIS_PREV, _fields(rows[0])[8])

    def test_W14_no_row_or_header_line_has_the_digest_claim_shape(self):
        """check 4 reads `+<64 hex>  <path>` as a claim; a trail line must never be one."""
        # Loading the checker sets GIT_LITERAL_PATHSPECS and dont_write_bytecode
        # on this process; put both back so no later test inherits them.
        saved = os.environ.get("GIT_LITERAL_PATHSPECS"), sys.dont_write_bytecode
        try:
            cl = _load("evals/check_landing.py", "_t3_check_landing")
        finally:
            if saved[0] is None:
                os.environ.pop("GIT_LITERAL_PATHSPECS", None)
            else:
                os.environ["GIT_LITERAL_PATHSPECS"] = saved[0]
            sys.dont_write_bytecode = saved[1]
        hits = [ln for ln in REAL.decode("utf-8").splitlines()
                if cl.DIGEST_CLAIM.match("+" + ln)]
        self.assertEqual([], hits)

    def test_every_founder_row_carries_a_hash_or_the_explicit_null(self):
        _, rows = _split(REAL)
        for line in rows:
            f = _fields(line)
            if f[3].lower().startswith("the founder"):
                self.assertTrue(f[7] == "null" or len(f[7]) == 64, line[:60])


class EachDefectIsRefused(unittest.TestCase):
    """Each sabotage below is applied to the real file in memory."""

    def setUp(self):
        self.head, self.rows = _split(REAL)
        self.assertGreaterEqual(len(self.rows), 3, "the sabotages need three rows")

    def refused(self, data: bytes, why: str):
        with self.assertRaises(T3.TrailError, msg=why) as ctx:
            T3.verify(data)
        return str(ctx.exception)

    def test_W2_editing_any_byte_of_a_past_row_is_refused(self):
        for i in range(len(self.rows) - 1):          # every row with a row after it
            rows = list(self.rows)
            f = _fields(rows[i])
            f[5] = f[5] + "."
            rows[i] = T3.row(f)
            self.refused(_join(self.head, rows), "row %d edited" % (i + 1))

    def test_W3_dropping_a_row_is_refused(self):
        for i in range(len(self.rows) - 1):
            self.refused(_join(self.head, self.rows[:i] + self.rows[i + 1:]),
                         "row %d dropped" % (i + 1))

    def test_W4_reordering_two_rows_is_refused(self):
        rows = list(self.rows)
        rows[0], rows[1] = rows[1], rows[0]
        self.refused(_join(self.head, rows), "rows 1 and 2 swapped")

    def test_W5_inserting_a_row_mid_file_is_refused(self):
        """Insert a copy of row 1 after it, renumber nothing: the sequence breaks."""
        rows = self.rows[:1] + self.rows[:1] + self.rows[1:]
        self.refused(_join(self.head, rows), "row inserted")

    def test_a_sequence_gap_is_refused_even_when_the_chain_is_rebuilt(self):
        f = [_fields(r) for r in self.rows]
        f[1][0] = "3"
        msg = self.refused(_chain(self.head, f), "gap")
        self.assertIn("sequence", msg)

    def test_a_capture_date_before_its_act_is_refused(self):
        f = [_fields(r) for r in self.rows]
        f[0][1], f[0][2] = "2026-10-31", "2026-10-30"
        f = [x[:1] + ["2026-10-31", "2026-10-31"] + x[3:] if i else x
             for i, x in enumerate(f)]
        msg = self.refused(_chain(self.head, f), "captured before act")
        self.assertIn("earlier than its act", msg)

    def test_a_capture_date_before_the_previous_rows_is_refused(self):
        f = [_fields(r) for r in self.rows]
        for x in f:
            x[1] = "2026-01-01"
        f[0][2], f[1][2] = "2026-10-31", "2026-10-30"
        msg = self.refused(_chain(self.head, f), "captured runs backwards")
        self.assertIn("earlier than row 1", msg)

    def test_a_founder_row_without_hash_or_null_is_refused(self):
        f = [_fields(r) for r in self.rows]
        f[0][3], f[0][7] = "the founder", "n/a"
        msg = self.refused(_chain(self.head, f), "founder row without null")
        self.assertIn("explicit null", msg)

    def test_malformed_rows_are_refused(self):
        for bad in ("| 1 | x |", "not a row", self.rows[0].replace(" | ", " |  ", 1),
                    self.rows[0][:-2] + " | extra |", self.rows[0].replace(" | ", " | | ", 1)):
            self.refused(_join(self.head, [bad] + self.rows[1:]), bad[:30])

    def test_an_impossible_date_is_refused(self):
        f = [_fields(r) for r in self.rows]
        f[0][1] = "2026-02-30"
        self.refused(_chain(self.head, f), "Feb 30")

    def test_undecodable_bytes_a_carriage_return_and_no_final_LF_are_refused(self):
        self.refused(REAL + b"\xff\n", "invalid UTF-8")
        # One bad byte inside the LAST row's act, where no later link sees it:
        # only the strict decode can refuse this one.
        fb = [x.encode("utf-8") for x in _fields(self.rows[-1])]
        fb[5] += b"\xff"
        last = b"| " + b" | ".join(fb) + b" |\n"
        self.refused(_join(self.head, self.rows[:-1]) + last, "bad byte in the last row")
        self.refused(REAL.replace(b"\n", b"\r\n", 1), "CR")
        self.refused(REAL[:-1], "no final LF")

    def test_the_separator_must_appear_exactly_once(self):
        self.refused(REAL.replace(T3.SEPARATOR.encode(), b"| x |", 1), "none")
        self.refused(REAL + T3.SEPARATOR.encode() + b"\n", "twice")

    def test_a_valid_appended_row_still_verifies(self):
        """The can-it-pass pair: the sabotages fail for their defect, not for any append."""
        f = _fields(self.rows[-1])
        line = T3.row([str(len(self.rows) + 1), f[2], f[2], "the founder", "6",
                       "a fictional act for this witness", "W/none", "null",
                       T3.row_hash(self.rows[-1])])
        self.assertEqual(len(self.rows) + 1, T3.verify(_join(self.head, self.rows + [line])))


if __name__ == "__main__":
    unittest.main()
