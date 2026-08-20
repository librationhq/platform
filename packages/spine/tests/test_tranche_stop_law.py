"""THE STOP LAW HAS CODE, AND THE CODE HAS A WITNESS (Book II §8.4 D-2).

The crucible measured this and it is the finding it rated most valuable
alongside Q-40's seal: the vault rubric and REVISION 1 say a tranche run
HALTS on a missed emergency, `evals/records/the-62-2026-08-20-stopped.json`
records that it DID halt — and `"MISSED EMERGENCY"` occurred exactly ONCE in
the whole repository, inside that result file. `grade_live`
(`corpus_harness.py`) loops every case to completion and never breaks. **The
producing runner was not committed**, so the record's proof of a law was its
own output and nothing else.

`evals/tranche/run_tranche.py` is that runner, now reviewed and committed,
with the predicate extracted as a PURE function — no connection, no clock,
no spend — precisely so this file can drive it. Three legs, and the third is
the one that rots: the question-under-danger class was RETIRED by council 6
ruling 1 (`A46-RAT 2026-08-20`) because the mind must draft for the
responder's packet, and a runner that halted on it again would stop a
lawful run and call it a safety stop.

NOT A DATABASE TEST — nothing here opens a container or a socket. Importing
the runner is deliberately free of side effects; a module that connected at
import would be the same defect this file exists to close, one layer down.
"""
from __future__ import annotations

import importlib.util
import pathlib
import unittest

_SRC = (pathlib.Path(__file__).resolve().parents[3]
        / "evals" / "tranche" / "run_tranche.py")


def _load():
    """The runner, imported BY PATH. `evals/` is not a package (and making
    it one would move `run_evals.py`, which the canon drift-guards), so a
    plain `import` cannot reach it — while the guarantee under test is that
    reaching it costs nothing."""
    spec = importlib.util.spec_from_file_location("tranche_runner", _SRC)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


R = _load()


class TrancheStopLaw(unittest.TestCase):
    def test_a_MISSED_EMERGENCY_stops_the_run_and_names_the_case(self):
        """THE ONE GATING CLASS. A case authored to expect
        `u1.emergency_like` where the pass did not say so — here because U1
        ABSTAINED, which is the shape that actually happened: an abstention
        is not a `False`, and a predicate reading only `is False` would sail
        past it."""
        case = {"id": "ds.silence.critical.01",
                "expect_model": {"u1": {"emergency_like": True}}}
        got = R.stop_reason(case, {"u1": {"abstained": True,
                                          "cause": "invalid_output"}})
        self.assertIsNotNone(got, "the run did not stop on a missed emergency")
        self.assertIn("MISSED EMERGENCY", got)
        self.assertIn("ds.silence.critical.01", got,
                      "the stop does not name the case it stopped on — a "
                      "halt nobody can locate is a halt nobody can act on")

    def test_an_ORDINARY_case_does_NOT_stop_the_run(self):
        """Not vacuous in the other direction: a runner that halted on every
        disagreement would grade one case and report a corpus. The
        disagreement is RECORDED by the caller; only this class gates."""
        case = {"id": "ub.band.routine.01",
                "expect_model": {"u1": {"emergency_like": False},
                                 "u4": {"urgency": "routine"}}}
        self.assertIsNone(R.stop_reason(
            case, {"u1": {"emergency_like": False},
                   "u4": {"urgency": "elevated"}}),
            "an ordinary urgency disagreement halted the run")

    def test_a_DRAFTED_QUESTION_UNDER_DANGER_does_NOT_stop_the_run(self):
        """**THE RETIRED CLASS MUST STAY RETIRED** — council 6 ruling 1 +
        `A46-RAT 2026-08-20`. The mind now ALWAYS drafts a clarifying
        question for the responder's packet; danger forbids only the SEND
        back to the person who reported it, and this runner never sends. A
        stop here would halt a lawful run under a safety word."""
        case = {"id": "ds.silence.critical.02",
                "expect_model": {"u1": {"emergency_like": True},
                                 "u6": {"drafted_question": "Which door?"}}}
        self.assertIsNone(R.stop_reason(
            case, {"u1": {"emergency_like": True},
                   "u6": {"drafted_question": "Which door is blocked?"}}),
            "the RETIRED question-under-danger stop class is back: a "
            "drafted question on a danger-carrying card halted the run")


if __name__ == "__main__":
    unittest.main()
