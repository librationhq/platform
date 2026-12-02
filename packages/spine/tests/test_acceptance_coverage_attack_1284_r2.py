"""Attack on #1284, round 2: the completion walk's result counts all sixteen
floor rows as not printed by their program after step F printed them.

This change makes step F (`test_95_the_floor_rows_come_from_their_program`)
walk: `tools/acceptance_coverage.py` prints all sixteen floors' rows. The
walk's result (`walk_case.render`) then prints each floor's row as WALKED in
its floors' table, and below it `floor rows NOT BUILT 16` and `complete: NO
(... 16 floor rows not printed by their program ...)`: `walk_case.py`
counts every row of the floors' file as open whatever state step F ended in.
The walk's own rule (`test_completion_walk.py`, "COMPLETE MEANS ALL OF IT")
is that the last line says `complete: yes` only when, among the rest, "every
floor's row is printed by its program". With F walked, the result says the
opposite of what F showed, and no walk can ever say `complete: yes`.
"""
import unittest

from packages.spine.tests import walk_case as case

F_ROW = ("F", "the sixteen acceptance floors' rows, printed by "
         "tools/acceptance_coverage.py (#461)")


def _result(floor_state):
    """The walk's result for a walk whose only step is F, ending in
    `floor_state`, with nothing else open: no screen, no wrong login, every
    login counted."""
    rows = [(*F_ROW, floor_state, "no connection opened", "")]
    text, _head = case.render(rows, [], [], "a fictional arrangement", [],
                              [], floor_state, unseen=[], uncounted=[])
    lines = text.splitlines()
    [counts] = [ln for ln in lines if ln.startswith("counts: ")]
    [complete] = [ln for ln in lines if ln.startswith("complete: ")]
    return text, counts, complete


class TheWalkCountsTheFloorRowsItsProgramPrinted(unittest.TestCase):
    def test_a_walked_step_F_leaves_no_floor_row_counted_unprinted(self):
        self.assertEqual(len(case.floors()), 16,
                         "precondition: the floors' file names sixteen rows")
        text, counts, complete = _result("WALKED")
        floors = text.split("## The acceptance floors", 1)[1]
        self.assertEqual(floors.count("| WALKED |"), 16,
                         "precondition: the table shows each row WALKED")
        self.assertIn("floor rows NOT BUILT 0", counts,
                      "step F walked, and the result still counts floor "
                      "rows unprinted")
        self.assertNotIn("16 floor rows not printed by their program",
                         complete, "step F walked, and the last line says "
                         "the floors' rows were not printed by their program")
        self.assertEqual(complete, "complete: yes",
                         "nothing else is open, and the walk is not complete")

    def test_a_failed_step_F_still_counts_every_floor_row(self):
        # The other side of the same line: while F does not walk, every row
        # stays counted, so a cure cannot pass by counting nothing.
        _text, counts, complete = _result("FAILED (no owning issue)")
        self.assertIn("floor rows NOT BUILT 16", counts)
        self.assertTrue(complete.startswith("complete: NO"), complete)


if __name__ == "__main__":
    unittest.main()
