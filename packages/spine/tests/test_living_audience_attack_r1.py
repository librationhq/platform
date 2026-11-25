"""Attack, round one, on #930 (Part B of #886; #874): W4 and W5, judged on
products that break a promise the race's timing does not touch, and on a
second worker that never waits.

Each test runs one of `test_living_audience`'s own witnesses exactly as
unittest runs it (its class fixture, its database, its cleanups), with the
product or the runner changed IN-PROCESS only, through module names the
witness itself patches or calls, and reads the witness's verdict. No
product file changes. Fictional data only: the witnessed module's own
fictional campus.
"""
import inspect
import json
import textwrap
import threading
import types
import unittest
from unittest import mock

from packages.spine.api import console_api
from packages.spine.notify import living_audience
from packages.spine.tests import test_living_audience as witnessed

W4 = "test_b_TWO_WORKERS_record_one_delta_ONCE"
W5 = "test_c_a_NAMED_HUMANS_ANSWER_is_not_REFUSED_the_MACHINE_YIELDS"


class TooSlowToDemonstrate(Exception):
    """This runner did not bring about the state the demonstration needs,
    so this run proves nothing either way. An ERROR, never a pass."""


def _verdict(name):
    """Run one witness of `LivingAudienceEdges` as unittest runs it; return
    `("ok", "")`, `("fail", traceback)` or `("error", traceback)`."""
    result = unittest.TestResult()
    unittest.TestSuite([witnessed.LivingAudienceEdges(name)]).run(result)
    if result.failures:
        return "fail", result.failures[0][1]
    if result.errors:
        return "error", result.errors[0][1]
    return "ok", ""


def _off_main():
    return threading.current_thread() is not threading.main_thread()


def _next_beat_skips_a_yielded_notice():
    """`_observe` as a product would run it if a notice whose record step
    yielded were skipped by the next pass: the delta is never recorded and
    no park opens for it (B6). Returns the wrapper."""
    real, yielded = living_audience._observe, set()

    def observe(conn, *, tenant_id, notice_id, now):
        if notice_id in yielded:
            yielded.discard(notice_id)
            return "unchanged"
        try:
            return real(conn, tenant_id=tenant_id, notice_id=notice_id,
                        now=now)
        except Exception as exc:
            if type(exc).__name__ == "LockNotAvailable":
                yielded.add(notice_id)
            raise
    return observe


def _seals_despite_losing():
    """`observe_standing_notices` as a product would run it if a notice
    whose record step yielded were sealed anyway (B5)."""
    real = living_audience.observe_standing_notices

    def observe(conn, *, tenant_id, now):
        out = real(conn, tenant_id=tenant_id, now=now)
        for error in (out.get("errors") or []):
            with conn.cursor() as cur:
                cur.execute("SELECT card_id FROM spine.notices WHERE "
                            "tenant_id=%s AND notice_id=%s",
                            (tenant_id, error["notice_id"]))
                [card_id] = cur.fetchone()
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES (%s,%s,'impact.reassessed',%s)",
                    (tenant_id, card_id, json.dumps({
                        "notice_id": error["notice_id"], "approval_id": None,
                        "classification": "parked",
                        "delta": {"added": 0, "dropped": 0},
                        "approved_count": 0, "observed_count": 0,
                        "cause": "sealed although the record step yielded",
                        "task_id": None,
                        "_actor": dict(living_audience.ACTOR)})))
        return out
    return observe


class AnExcuseNeverHidesADefectItCouldJudge(unittest.TestCase):

    def test_a_a_RECORD_STEP_of_300_ms_does_not_hide_a_NEXT_BEAT_that_SKIPS(
            self):
        """BLOCKING. W5 raises `RunnerTooSlow` when the organ's park write
        began to wait more than `W5_MARGIN_MS` after the human, "whatever
        the human got", BEFORE it asserts the promises the race's timing
        does not touch: the attempt that yielded left no seal, the next
        beat records the second delta, the parks are [answered, open].
        Here the product spends 300 ms in its park write before the INSERT
        (inside the product's own named ceiling: 300 + 250 < 1000 ms, so the
        machine still yields and the human IS answered) and its next beat
        skips the notice whose record step yielded (B6): no park opens for a
        second over-guard delta, and no named person is asked. Main's W5
        FAILs it at "the next beat did not record the second delta"; this
        head ends it "cannot judge"."""
        real_open = living_audience.open_task

        def slower(cur, **kwargs):            # the product's own 300 ms
            if _off_main():
                cur.execute("SELECT pg_sleep(0.3)")
            return real_open(cur, **kwargs)

        with mock.patch.object(living_audience, "open_task", slower), \
                mock.patch.object(living_audience, "_observe",
                                  _next_beat_skips_a_yielded_notice()):
            kind, text = _verdict(W5)
        if ("500 != 200" in text or "'human': (500" in text
                or (kind == "fail" and "DeadlockDetected" in text)):
            raise TooSlowToDemonstrate(
                f"a deadlock check decided this run, so this runner added "
                f"more than the product's 450 ms of slack: {kind} {text}")
        self.assertEqual(
            kind, "fail",
            "a next beat that never records a yielded delta was not W5's "
            f"product FAIL:\n{text}")
        self.assertIn("the next beat did not record the second delta", text)

    def test_b_a_YIELD_with_NO_WAIT_does_not_hide_a_SEAL_left_behind(self):
        """BLOCKING. W5 raises `RunnerTooSlow` when the organ yielded on a
        lock wait the watcher never read, before the same timing-free
        assertions. Here the product's park write first takes the open park
        `FOR UPDATE NOWAIT`, so it yields at once with no wait (correct by
        the promise: the human is answered), and it seals the attempt that
        yielded (B5): a sealed `impact.reassessed` for an observation that
        was never recorded. Main's W5 FAILs it at "the attempt that yielded
        left a seal"; this head ends it "cannot judge"."""
        real_open = living_audience.open_task

        def nowait(cur, **kwargs):
            cur.execute(
                "SELECT 1 FROM spine.escalation_tasks WHERE tenant_id=%s "
                "AND card_id=%s AND kind=%s AND resolved_at IS NULL "
                "FOR UPDATE NOWAIT",
                (kwargs["tenant_id"], kwargs["card_id"], kwargs["kind"]))
            return real_open(cur, **kwargs)

        with mock.patch.object(living_audience, "open_task", nowait), \
                mock.patch.object(living_audience,
                                  "observe_standing_notices",
                                  _seals_despite_losing()):
            kind, text = _verdict(W5)
        self.assertEqual(
            kind, "fail",
            "a seal left by an attempt that yielded was not W5's product "
            f"FAIL:\n{text}")
        self.assertIn("the attempt that yielded left a seal", text)

    @unittest.expectedFailure
    def test_c_W4_catches_a_ONCE_GUARD_READ_BEFORE_A_LOCK_TAKEN_NOWAIT(self):
        """OPEN, under a condition nobody has said we support: a record step
        that takes the card NOWAIT (the product waits up to its 250 ms lock
        timeout). W4 needs a pass of worker 1 that waited behind worker 0
        and then went on; a worker that never waits gives none, and the run
        ends "cannot judge". Here the card is taken NOWAIT and the
        once-only guard reads the stored digest BEFORE the lock (G4): worker
        1 reads before worker 0 commits and, the moment the card is free,
        records the delta a second time. Main's W4 passes this product; this
        head ends it "cannot judge". A pass of worker 1 whose reads run while
        worker 0 is held and whose lock is taken only after worker 0's pass
        has ended records twice with or without a wait, so W4 would FAIL it.
        EXPECTED_FAILURE: #874, W4 gives a once-only guard read before the lock its FAIL even when the second worker never waits (a pass whose reads run while the first is held and whose lock follows the first's commit)
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_living_audience.py
        EXPECTED_FAILURE_PATH: packages/spine/notify/locking.py
        """
        source = textwrap.dedent(inspect.getsource(living_audience._observe))
        moves = (
            ("    # THE RECORD: one short transaction",
             "    with conn.cursor() as early_cur:\n"
             "        early_cur.execute(\n"
             "            \"SELECT living_delta_digest, living_delta_parked \"\n"
             "            \"FROM spine.notices WHERE tenant_id = %s AND \"\n"
             "            \"notice_id = %s\", (tenant_id, notice_id))\n"
             "        early = early_cur.fetchone()\n"
             "    # THE RECORD: one short transaction"),
            ("        stored, handled = cur.fetchone()\n",
             "        cur.fetchone()\n        stored, handled = early\n"))
        for old, new in moves:
            if source.count(old) != 1:
                raise RuntimeError(f"the product's record step no longer "
                                   f"reads as this attack expects: {old!r}")
            source = source.replace(old, new)
        space = dict(vars(living_audience))
        exec(compile(source, living_audience.__file__, "exec"), space)
        built = space["_observe"]
        read_early = types.FunctionType(built.__code__, vars(living_audience),
                                        built.__name__)
        read_early.__kwdefaults__ = built.__kwdefaults__
        real_lock = living_audience.lock_notice_parent

        def nowait(cur, **kwargs):            # the card taken NOWAIT
            cur.execute(
                "SELECT 1 FROM spine.cards WHERE tenant_id = %s AND card_id "
                "= (SELECT card_id FROM spine.notices WHERE tenant_id = %s "
                "AND notice_id = %s) FOR NO KEY UPDATE NOWAIT",
                (kwargs["tenant_id"], kwargs["tenant_id"],
                 kwargs["notice_id"]))
            return real_lock(cur, **kwargs)

        with mock.patch.object(living_audience, "_observe", read_early), \
                mock.patch.object(living_audience, "lock_notice_parent",
                                  nowait):
            kind, text = _verdict(W4)
        self.assertIn("recorded one delta twice", text,
                      f"W4 did not FAIL a once-only guard read before a lock "
                      f"taken NOWAIT: {kind} {text}")

    def test_d_the_ATTACK_TESTS_accept_EITHER_product_FAIL_of_a_machine_that_does_not_yield(
            self):
        """BLOCKING, and the fault is the reviewer's own (#886's round two
        and round three attack modules, carried here unmarked). Two of those
        tests build a machine that does not yield (a 5 s lock timeout on the
        park write, set in `open_task` or by a trigger) and demand that W5
        FAIL at "a named person's answer did not get 200". When the two
        sessions deadlock, PostgreSQL refuses whichever backend's own check
        runs first: usually the human's, but on a loaded runner (seen here at
        a load average of 42) the organ's, and then the human gets 200 and
        W5 FAILs, rightly, at "LockNotAvailable not found ... DeadlockDetected".
        Those two tests then fail on a correct tree. Here the human's own
        check is made the later one (the console's sessions carry a 3 s
        `deadlock_timeout`), so the organ is always the victim: both tests
        must still pass, because W5 still names the product."""
        from packages.spine.tests import test_speed_proof_attack_r2 as r2
        from packages.spine.tests import test_speed_proof_attack_r3 as r3
        cases = [
            r2.BrokenProductIsNamedAsTheProducts(
                "test_a_a_MACHINE_that_does_NOT_YIELD_at_its_park_write_is_"
                "W5s_FAIL"),
            r3.TheExcusesReadingsAtTheirStatement(
                "test_b_a_LOCK_TIMEOUT_set_by_a_TRIGGER_on_the_park_write")]
        real_dsn = console_api._dsn
        broken = {}
        with mock.patch.object(
                console_api, "_dsn",
                lambda: real_dsn() + "?options=-c%20deadlock_timeout%3D3s"):
            for case in cases:
                result = unittest.TestResult()
                case.run(result)
                if result.failures or result.errors:
                    broken[case.id()] = (result.failures + result.errors)[0][1]
        self.assertEqual(
            sorted(broken), [],
            "an attack test failed although W5 FAILed the machine that does "
            f"not yield (the organ, not the human, was refused):\n{broken}")

if __name__ == "__main__":
    unittest.main()
