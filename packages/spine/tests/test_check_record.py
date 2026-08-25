"""THE INSTRUMENT'S OWN WITNESS — `evals/check_record.py` runs RED-first on
every oracle, not only when a hand remembers to invoke it.

The instrument exists because eleven false zeros in one campaign were all
nulls that looked like findings.  An instrument trusted without a standing
witness would BE that defect: its rot-detection could silently decay and
every later census would inherit the decay.  This module is deliberately
thin — the self-test lives IN the instrument (`--self-test` plants eleven rots
in synthetic corpora and demands each surfaces in its OWN class); this
wrapper only guarantees discovery runs it, and that its temp-dir fixtures
never touch the real ledger (asserted below, not assumed).
"""
import contextlib
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import importlib.util as _ilu  # noqa: E402

_ROOT = Path(__file__).resolve().parents[3]
_spec = _ilu.spec_from_file_location(
    "evals_check_record", _ROOT / "evals" / "check_record.py")
check_record = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(check_record)


class TheInstrumentCatchesPlantedRot(unittest.TestCase):
    def test_all_eleven_rots_surface_in_their_own_class(self):
        """`--self-test` is the contract: moved line, renamed file, past-EOF,
        ambiguous bare name, the vault-cite non-rot, fabricated quotation, self-quotation forgery,
        pinned/unpinned discrimination — eleven plants, eleven catches, each in
        its OWN class (two collapsing into one is the hidden-second failure
        the crucible checker was written against)."""
        fixplan_before = (_ROOT / "fix_plan.md").stat().st_mtime_ns
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = check_record.self_test()
        out = buf.getvalue()
        self.assertEqual(rc, 0, f"the instrument's self-test failed:\n{out}")
        self.assertIn("ALL PASS", out)
        self.assertEqual(out.count("  pass  "), 11,
                         "the plant count moved — re-measure this pin AND "
                         "the docstring; a count that lives only in prose "
                         "is one nobody recomputes")
        # the fixtures are synthetic BY CONTRACT; prove the ledger untouched
        self.assertEqual((_ROOT / "fix_plan.md").stat().st_mtime_ns,
                         fixplan_before,
                         "the self-test touched the real ledger")

    def test_the_founding_law_is_load_bearing(self):
        """Every census row travels with its class letter and the report
        names the upper-bound caveat — the 103-vs-329 lesson, asserted
        rather than remembered."""
        rows = []
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rows = check_record.census(out=lambda *a: buf.write(" ".join(map(str, a)) + "\n"))
        text = buf.getvalue()
        self.assertEqual([r[0] for r in rows], list("ABCDEF"))
        self.assertIn("UPPER BOUND", text)
        self.assertIn("direction of error", text)


if __name__ == "__main__":
    unittest.main()
