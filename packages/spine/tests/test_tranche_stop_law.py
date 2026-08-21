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

    def test_the_REPORT_ROW_HAS_ONE_HOME_and_this_runner_owns_no_SECOND(self):
        """**THE CURE'S OWN WIRING, WITNESSED (the cargo-3 door's
        non-blocking N1, 2026-08-21).** D-111 collapsed three copies of the
        INSERT that seats a case's report into ONE — `corpus_harness.
        seat_the_case` — because the copy `grade_live` did not have was the
        P0: a mind graded against a U1 prompt carrying no REPORT block at all.
        The claim the landing made is *"one home, so they cannot drift"*, and
        nothing held it: this runner could grow its private INSERT back
        tomorrow and every gate would stay green, which is exactly the state
        the P0 was found in.

        Source-shaped on purpose. The property is about WHERE the write lives,
        not about what a run returns, and a behavioural witness would need a
        provider, a key and money to say something this says for free.

        SABOTAGE (paste an `INSERT INTO spine.reports` back into
        `run_tranche.py`, or drop the `seat_the_case(` call for a local
        copy): one of the two assertions below goes RED naming which."""
        src = _SRC.read_text(encoding="utf-8")
        # `assertFalse` on the membership, not `assertNotIn`: the default
        # long message would print the whole runner into the failure.
        self.assertFalse(
            "INSERT INTO spine.reports" in src,
            "the tranche runner has grown its own INSERT for the row that "
            "carries the reporter's words. That is the second home D-111 "
            "collapsed, and two homes is two chances to omit the REPORT "
            "block — which is the P0 that landing was named for")
        self.assertTrue(
            "seat_the_case(" in src,
            "the tranche runner no longer calls `seat_the_case` — the one "
            "home is unreferenced, so either the seating moved somewhere "
            "this witness cannot see or the run seats nothing at all")

    def test_the_BY_PATH_LOAD_of_the_harness_stays_TRIPWIRE_FREE(self):
        """**WHY THE RUNNER LOADS THE HARNESS BY FILE, PINNED (the cargo-3
        door's non-blocking N2, 2026-08-21).** `run_tranche.py` reaches
        `seat_the_case` with `spec_from_file_location` rather than
        `import packages.spine.tests.corpus_harness`, and its comment gives
        the reason: importing the PACKAGE executes
        `packages/spine/tests/__init__.py`, which ARMS THE EGRESS TRIPWIRE —
        every non-loopback `socket.connect` refused — and this runner's whole
        job is to talk to the provider.

        That reasoning holds only while `corpus_harness.py` itself imports
        nothing from the tests package: one `from packages.spine.tests import
        db_util` added for convenience and the by-path load pulls the package
        in anyway, arming the tripwire the detour exists to avoid — and the
        failure would arrive as a refused socket in the middle of a paid run,
        which is the worst place to learn it.

        SABOTAGE (add any `from packages.spine.tests …` / `import
        packages.spine.tests …` to `corpus_harness.py`): RED here, naming the
        line, before a run is ever started."""
        harness = (pathlib.Path(__file__).resolve().parent
                   / "corpus_harness.py")
        offenders = [f"{n}: {line.strip()}"
                     for n, line in enumerate(
                         harness.read_text(encoding="utf-8").splitlines(), 1)
                     if line.lstrip().startswith(
                         ("import packages.spine.tests",
                          "from packages.spine.tests"))]
        self.assertEqual(
            offenders, [],
            "`corpus_harness.py` imports from the TESTS PACKAGE, so loading "
            "it by file path (which `evals/tranche/run_tranche.py` does "
            "precisely to avoid the package) executes "
            "`packages/spine/tests/__init__.py` and arms the egress "
            "tripwire — the paid run would then refuse its own provider "
            f"socket: {offenders}")


if __name__ == "__main__":
    unittest.main()
