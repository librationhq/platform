# Attack on issue 1041, round one (the first slice: a follow-up names the
# seat that holds it; delegated decision DD-001), on head 08ed1760.
#
# The product on this head keeps each rule below: the reviewer drove every
# one through the public entries and it held. What is attacked here is the
# WITNESS, `test_follow_up_names_a_human.py`, the change's only proof of
# them. Each test below applies one break of this change's own code in this
# process, shows on its own fictional campus that the break names the wrong
# seat, lets a shield seat hold, or writes a record that says what did not
# happen (the control), and then runs the witness module under that same
# break, the class that guards the rule (`GUARD`) first and the rest until it
# fails. A witness that stays green while the rule it guards is broken
# is the finding; each test fails until the witness goes red under its
# break (the shape of `test_ungoverned_seat_clock_attack_1001.py`).
#
# BLOCKING, who holds her follow-up (owed.py `_HOLDER`, `SEAT_HOLDS`):
#   1. the notice's owner ranks after the on-call contact;
#   2. the backup is read from any roster revision, not the current one;
#   3. a reassigned (closed) assignment still names its seat;
#   4. an acknowledged assignee is passed over;
#   5. a holder granted a shield role after naming keeps holding.
# BLOCKING, what the record and the lane say:
#   6. a window the fallback set is recorded as the policy's, with its id;
#   7. a beat that still finds nobody ends the `none` holding as `named`
#      and writes another, on every beat;
#   8. the row guard lets `from_holding` be re-pointed along with an end;
#   9. the lane lists one follow-up once per holding it ever had.
#
# Fictional campus only (example.edu, 201-555-01xx); every clock is the
# database's.
import contextlib
import glob
import inspect
import pathlib
import sys
import textwrap
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.console import dispatch_read, escalation_read  # noqa: E402
from packages.spine.notify import owed  # noqa: E402
from packages.spine.roles import SHIELD_SEATS  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_follow_up_names_a_human as witness  # noqa: E402

T = witness.T
APPROVER, COLLEAGUE, DISPATCHER = (witness.APPROVER, witness.COLLEAGUE,
                                   witness.DISPATCHER)
ONCALL, BACKUP = witness.ONCALL, witness.BACKUP
REPO = pathlib.Path(__file__).resolve().parents[3]


def _replaced(text, old, new):
    """`text` with its one `old` fragment replaced: a break that no longer
    applies is a loud error, never a silent pass."""
    if text.count(old) != 1:
        raise AssertionError(f"the break no longer applies: {old!r}")
    return text.replace(old, new)


def _holder_break(old, new):
    return mock.patch.object(owed, "_HOLDER",
                             _replaced(owed._HOLDER, old, new))


def _mutant(fn, old, new):
    """`fn` rebuilt from its own source with one fragment replaced, in a copy
    of its module's namespace: a break applied in this process only."""
    source = _replaced(textwrap.dedent(inspect.getsource(fn)), old, new)
    namespace = dict(vars(inspect.getmodule(fn)))
    exec(compile(source, inspect.getsourcefile(fn), "exec"), namespace)
    return namespace[fn.__name__]


_SHIELD_CLAUSE = " AND h.holder_ref NOT IN (" + SHIELD_SEATS + ")"


def _seat_holds_without_shield():
    """Every statement that serves or re-reads a holder, with
    `SEAT_HOLDS`'s shield clause dropped."""
    broken = _replaced(owed.SEAT_HOLDS, _SHIELD_CLAUSE, "")
    patches = []
    for module, name in ((owed, "_UNHELD"), (owed, "_LIVE"),
                         (escalation_read, "_OPEN"),
                         (dispatch_read, "_FOLLOW_UPS")):
        statement = getattr(module, name)
        if owed.SEAT_HOLDS not in statement:
            raise AssertionError(f"the break no longer applies: {name}")
        patches.append(mock.patch.object(
            module, name, statement.replace(owed.SEAT_HOLDS, broken)))
    return patches


def _guard_without_from_holding():
    """The migration's row guard with the `from_holding` comparison dropped,
    as a CREATE OR REPLACE (the migration file is found by its name, so a
    re-keyed number still finds it)."""
    [path] = glob.glob(str(REPO / "db" / "migrations"
                           / "*_a_follow_up_names_the_seat_that_holds_it.sql"))
    sql = pathlib.Path(path).read_text(encoding="utf-8")
    start = sql.index("CREATE FUNCTION spine.a_last_inch_holding_is_kept()")
    end = sql.index("END $$;", start) + len("END $$;")
    body = _replaced(sql[start:end], "CREATE FUNCTION", "CREATE OR REPLACE "
                     "FUNCTION")
    return _replaced(
        body,
        "       OR NEW.ack_deadline IS DISTINCT FROM OLD.ack_deadline\n"
        "       OR NEW.from_holding IS DISTINCT FROM OLD.from_holding THEN",
        "       OR NEW.ack_deadline IS DISTINCT FROM OLD.ack_deadline THEN")


_START_DB = db_util.start_db


def _start_db_with_the_broken_guard():
    """`start_db`, then the broken guard installed on the fresh database, so
    every witness class runs on it."""
    _START_DB()
    with psycopg.connect(db_util.DSN, autocommit=True) as conn:
        conn.execute(_guard_without_from_holding())


class _GuardFailed(unittest.TestResult):
    """Ends the run at the first assertion that fails in the class `guard`.
    An error, or a red in any other class, ends nothing: all of it runs."""

    def __init__(self, guard):
        super().__init__()
        self.guard = guard

    def _seen(self, test):
        if type(test).__name__ == self.guard:
            self.stop()

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self._seen(test)

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        if err and issubclass(err[0], test.failureException):
            self._seen(test)


class _Attack(witness._Campus):
    """One campus per class; the witness module runs LAST in each test,
    because each of its classes builds its own database over this one."""

    LOGIN = "rev1041_r1"

    def _task_ids(self, notice):
        return sorted(t for (t,) in self._q(
            "SELECT task_id::text FROM spine.restore_reach_tasks WHERE "
            "tenant_id = %s AND notice_id = %s", (T, notice)))

    def assert_the_witness_goes_red(self, why, *breaks):
        # this class's own login is cluster state: drop it first, or the
        # witness's first database is a full rebuild
        type(self)._drop_login()
        with contextlib.ExitStack() as stack:
            for each in breaks:
                stack.enter_context(each)
            # the class that guards the broken rule runs first, every other one
            # after it until an assertion of the guard fails
            suite = unittest.TestSuite(sorted(
                unittest.TestLoader().loadTestsFromModule(witness),
                key=lambda each: all(type(t).__name__ != self.GUARD
                                     for t in each)))
            result = _GuardFailed(self.GUARD)
            suite.run(result)
        # the witness's last class dropped the database on its way out:
        # build one again, so this class's own cleanup runs on its own
        db_util.start_db()
        fixture = [str(t) for t, _ in result.errors
                   if not isinstance(t, unittest.TestCase)]
        self.assertEqual(fixture, [], "the witness's fixtures did not run, "
                         "so its colour under the break says nothing")
        self.assertGreater(result.testsRun, 0)
        red = [t.id() for t, _ in result.failures + result.errors
               if isinstance(t, unittest.TestCase)]
        self.assertTrue(red, f"the witness stayed GREEN under the break: "
                        f"{why}")


# ── who holds her follow-up ────────────────────────────────────────────────
class A1OwnerBeforeTheOnCall(_Attack):
    GUARD = "WhoHoldsItRungByRung"

    def test_a_follow_up_held_by_the_on_call_over_its_notices_owner_turns_the_witness_red(
            self):
        """BLOCKING. Fault: owed.py `_HOLDER` ranks the notice's owner (step
        1) before the on-call contact (step 2); the only witness of the
        owner step (`TheWithheldCorrectionIsHeldByItsAuthorizer`) sets no
        roster, so with the two steps swapped it stays green. On any campus
        whose pager roster is set, issue #560's harmed resident (her
        correction withheld by her STOP) would be held by the on-call seat,
        not by the seat that authorized her correction, and no test would
        say so."""
        self._seat(ONCALL, "Own On-Call")
        self.roster(APPROVER, ONCALL)
        app = self._app("rev1041-a1")
        card, notice, people = self.two_people(owner=DISPATCHER)
        brk = _holder_break("SELECT 1, 0, n.owner_ref",
                            "SELECT 2.5, 0, n.owner_ref")
        with brk:
            self.end_and_sweep(app)
        self.assertEqual({(e["held_by"], e["holder_basis"])
                          for e in self.owed(notice).values()},
                         {(ONCALL, "on_call_contact")},
                         "control: the break did not pass over the owner")
        app.close()
        self.assert_the_witness_goes_red(
            "the on-call contact held a follow-up whose notice is owned by "
            "an active console seat",
            _holder_break("SELECT 1, 0, n.owner_ref",
                          "SELECT 2.5, 0, n.owner_ref"))


class A2TheCurrentRostersBackup(_Attack):
    GUARD = "AnOldRostersBackupIsNotNamed"

    def test_a_backup_taken_off_the_roster_holding_it_turns_the_witness_red(
            self):
        """BLOCKING. Fault: owed.py `_HOLDER` reads the backup "at the
        roster's current revision"; every witness sets the roster once, so
        reading the backup from ANY revision stays green. A seat taken off
        the pager rota (a newer roster with no backup, or another one)
        would hold the follow-up of a person nobody reached, while the
        campus's own on-call seat is passed over."""
        self._seat(ONCALL, "Own On-Call")
        self._seat(BACKUP, "Own Backup")
        self.roster(APPROVER, ONCALL, BACKUP)
        self.roster(APPROVER, ONCALL)        # the current roster: no backup
        self.leave(ONCALL)
        app = self._app("rev1041-a2")
        card, notice, people = self.two_people()
        brk = ("  AND b.revision = (SELECT max(m.revision)",
               "  AND b.revision >= (SELECT min(m.revision)")
        with _holder_break(*brk):
            self.end_and_sweep(app)
        self.assertEqual({(e["held_by"], e["holder_basis"])
                          for e in self.owed(notice).values()},
                         {(BACKUP, "on_call_backup")},
                         "control: the break did not name the old backup")
        app.close()
        self.assert_the_witness_goes_red(
            "a backup the current roster does not name held the follow-up",
            _holder_break(*brk))


class A3AReassignedSeat(_Attack):
    GUARD = "TheSeatWorkingTheCardHoldsIt"

    def test_a_seat_reassigned_off_the_card_holding_it_turns_the_witness_red(
            self):
        """BLOCKING. Fault: owed.py `_HOLDER` admits an assignment in
        `assigned` or `assignee_acknowledged` only; no witness reassigns a
        card, so admitting a `reassigned` (closed) row stays green. The
        seat a dispatcher took the work off ("off shift") would hold the
        follow-up of the person in harm's way, ahead of the seat now
        assigned."""
        self._seat(ONCALL, "Own On-Call")
        self.roster(APPROVER, ONCALL)
        app = self._app("rev1041-a3")
        node, tag = self.hall()
        ref, phone = f"own-{tag}-a", "+12015550185"
        self.member(node, ref, sms=phone)
        card = self.card()
        first, second = sorted((APPROVER, COLLEAGUE))
        r = self.client(DISPATCHER).post(
            f"/api/console/cards/{card}/assign",
            json={"assignee_ref": first, "ack_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        r = self.client(DISPATCHER).post(
            f"/api/console/assignments/{r.json()['assignment_id']}/reassign",
            json={"assignee_ref": second, "ack_minutes": 30,
                  "reason": "the first seat is off shift"})
        self.assertEqual(r.status_code, 200, r.text)
        notice = self.dispatching(node, card, [(ref, "sms", phone, "queued")])
        brk = ("a.state IN ('assigned', 'assignee_acknowledged')",
               "a.state IN ('assigned', 'assignee_acknowledged', "
               "'reassigned')")
        with _holder_break(*brk):
            self.end_and_sweep(app)
        e = self.owed(notice)[ref]
        self.assertEqual((e["held_by"], e["holder_basis"]),
                         (first, "card_assignee"),
                         "control: the break did not name the seat the work "
                         "was taken off")
        app.close()
        self.assert_the_witness_goes_red(
            "the seat reassigned off the card held its follow-up",
            _holder_break(*brk))


class A4AnAcknowledgedAssignee(_Attack):
    GUARD = "TheSeatWorkingTheCardHoldsIt"

    def test_the_seat_working_the_card_passed_over_turns_the_witness_red(
            self):
        """BLOCKING. Fault: owed.py `_HOLDER` names an assignee in
        `assignee_acknowledged`; the witness's assignee never acknowledges,
        so dropping that state stays green. The seat who acknowledged and is
        working the card would be passed over for the on-call seat."""
        self._seat(ONCALL, "Own On-Call")
        self.roster(APPROVER, ONCALL)
        app = self._app("rev1041-a4")
        node, tag = self.hall()
        ref, phone = f"own-{tag}-a", "+12015550184"
        self.member(node, ref, sms=phone)
        card = self.card()
        r = self.client(DISPATCHER).post(
            f"/api/console/cards/{card}/assign",
            json={"assignee_ref": COLLEAGUE, "ack_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        r = self.client(COLLEAGUE).post(
            f"/api/console/assignments/{r.json()['assignment_id']}"
            "/acknowledge", json={})
        self.assertEqual(r.status_code, 200, r.text)
        notice = self.dispatching(node, card, [(ref, "sms", phone, "queued")])
        brk = ("a.state IN ('assigned', 'assignee_acknowledged')",
               "a.state IN ('assigned')")
        with _holder_break(*brk):
            self.end_and_sweep(app)
        e = self.owed(notice)[ref]
        self.assertEqual((e["held_by"], e["holder_basis"]),
                         (ONCALL, "on_call_contact"),
                         "control: the break did not pass over the assignee")
        app.close()
        self.assert_the_witness_goes_red(
            "the acknowledged assignee was passed over", _holder_break(*brk))


class A5AHolderTurnedShield(_Attack):
    GUARD = "AHolderTurnedShieldStopsHolding"

    def test_a_holder_granted_a_shield_role_still_holding_turns_the_witness_red(
            self):
        """BLOCKING. Fault: `owed.SEAT_HOLDS` ends a holding whose seat "is
        now a shield seat" (statements 7 and 9); every witness names a seat
        that stays outside the shield, so dropping that clause from both
        reads and the later naming stays green. A seat granted a shield
        role after it was named (ruling 140: outside the dispatch chain)
        would keep holding the follow-up, and no later beat would name
        another."""
        self._seat(ONCALL, "Own On-Call")
        self._seat(BACKUP, "Own Backup")
        self.roster(APPROVER, ONCALL, BACKUP)
        app = self._app("rev1041-a5")
        card, notice, people = self.two_people()
        self.end_and_sweep(app)
        # the campus's one shield-backup grant moves to her (an owner
        # write, as a seat leaving is one)
        self._q("UPDATE spine.operator_roles SET handle = %s WHERE "
                "tenant_id = %s AND role = 'shield_backup'", (ONCALL, T))
        with contextlib.ExitStack() as stack:
            for each in _seat_holds_without_shield():
                stack.enter_context(each)
            self.beat(app)
            held = {e["held_by"] for e in self.owed(notice).values()}
        self.assertEqual(held, {ONCALL},
                         "control: the break did not keep the shield seat")
        app.close()
        self.assert_the_witness_goes_red(
            "a seat now in the shield kept holding",
            *_seat_holds_without_shield())


# ── what the record and the lane say ───────────────────────────────────────
class A6AFallbackWindowCreditedToThePolicy(_Attack):
    GUARD = "AWindowTheFallbackSetIsNotThePolicys"

    DESK, POLICY = "seat-zz-rev1041-desk", "policy-zz-rev1041-urgent"

    def test_a_fallback_window_recorded_as_the_policys_turns_the_witness_red(
            self):
        """BLOCKING. Fault: owed.py `ack_window` records `window_source =
        'policy'` and the policy's id only when the minimum came from a
        number the policy named (statement 4); no witness reads the source
        of a fallback window under a policy, so recording every governed
        window as the policy's stays green. The guarded row and the seal
        would credit the campus's policy with a window it never set (on the
        fictional graph, every class's 5 minutes)."""
        self._seat(ONCALL, "Own On-Call")
        self.roster(APPROVER, ONCALL)
        app = self._app("rev1041-a6")
        card, notice, people = self.two_people(owner=self.DESK,
                                               urgency="urgent")
        self.plant(self.DESK, self.POLICY, {"urgent": 15})
        brk = ("    if window in named:", "    if policy is not None:")
        with mock.patch.object(owed, "ack_window",
                               _mutant(owed.ack_window, *brk)):
            self.end_and_sweep(app)
        for task in self._task_ids(notice):
            [h] = self.holdings(task)
            self.assertEqual((h["window_source"], h["window_policy"]),
                             ("policy", self.POLICY),
                             "control: the break did not credit the policy")
            self.assertNotIn(h["ack_window_minutes"], (15,),
                             "control: the policy named this window")
        app.close()
        self.assert_the_witness_goes_red(
            "a window the fallback set was recorded as the policy's",
            mock.patch.object(owed, "ack_window",
                              _mutant(owed.ack_window, *brk)))


class A7StillNobodyWritesNothing(_Attack):
    GUARD = "NobodyCanBeNamedThenSomeoneCan"

    def test_a_named_end_with_nobody_named_on_every_beat_turns_the_witness_red(
            self):
        """BLOCKING. Fault: owed.py `hold_unheld` writes nothing when the
        resolver still gives nobody over a live `none` holding (statement
        7); no witness runs a second beat while nobody can be named, so
        dropping that rule stays green. Every beat would end the holding as
        `named` (a seat named, when none was) and write another `none` row:
        the record says what did not happen, and grows by one row per
        unheld follow-up per beat."""
        app = self._app("rev1041-a7")
        card, notice, people = self.two_people()
        for (h,) in self._q(
                "SELECT handle FROM spine.operator_roles WHERE tenant_id = %s "
                "AND zone IS NULL AND role IN ('on_call','approver')", (T,)):
            self.leave(h)
        brk = ("                if holder is None and live_basis == \"none\":",
               "                if False:")
        with mock.patch.object(owed, "hold_unheld",
                               _mutant(owed.hold_unheld, *brk)):
            self.end_and_sweep(app)
            self.beat(app)
        for task in self._task_ids(notice):
            hs = self.holdings(task)
            self.assertGreaterEqual(len(hs), 2, "control: nothing was written")
            self.assertEqual(hs[0]["ended_reason"], "named")
            self.assertEqual({h["holder_ref"] for h in hs}, {None},
                             "control: a seat was named after all")
        app.close()
        self.assert_the_witness_goes_red(
            "a beat that still found nobody ended the holding `named`",
            mock.patch.object(owed, "hold_unheld",
                              _mutant(owed.hold_unheld, *brk)))


class A8TheChainIsKept(_Attack):
    GUARD = "TheHoldingIsKept"

    def test_a_holding_re_pointed_to_another_predecessor_turns_the_witness_red(
            self):
        """BLOCKING. Fault: the migration's row guard admits an UPDATE that
        only ends or acknowledges a holding, "every other column unchanged";
        the witness (`TheHoldingIsKept`) carries only the deadline along with an
        end, so a guard that lets `from_holding` change with the end stays
        green. The application could end a holding and rewrite which
        holding it replaced in the same statement, so the record of who held
        her follow-up before whom says what did not happen."""
        self._seat(ONCALL, "Own On-Call")
        self.roster(APPROVER, ONCALL)
        app = self._app("rev1041-a8")
        card, notice, people = self.two_people()
        self.end_and_sweep(app)
        first, second = self._task_ids(notice)
        [a], [b] = self.holdings(first), self.holdings(second)
        self._q(_guard_without_from_holding())
        app.execute("UPDATE spine.last_inch_holders SET ended_at = now(), "
                    "ended_reason = 'named', from_holding = %s "
                    "WHERE holding_id = %s", (b["holding_id"],
                                              a["holding_id"]))
        [a] = self.holdings(first)
        self.assertEqual(a["from_holding"], b["holding_id"],
                         "control: the break did not admit the rewrite")
        app.close()
        self.assert_the_witness_goes_red(
            "the application re-pointed a holding's predecessor",
            mock.patch.object(db_util, "start_db",
                              _start_db_with_the_broken_guard))


class A9TheLaneListsEachFollowUpOnce(_Attack):
    GUARD = "AHolderWhoLeavesStopsHolding"

    def test_a_follow_up_listed_once_per_holding_turns_the_witness_red(self):
        """BLOCKING. Fault: dispatch_read.py `_FOLLOW_UPS` joins the LIVE
        holding only; the witness keys the lane by task id, so a join over
        every holding (one entry per holding the follow-up ever had) stays
        green. After a holder leaves and the next seat is named, the lane
        would show the same follow-up twice, once as "no seat can be named"
        and once as held: a line on the screen untrue of the state."""
        self._seat(ONCALL, "Own On-Call")
        self._seat(BACKUP, "Own Backup")
        self.roster(APPROVER, ONCALL, BACKUP)
        app = self._app("rev1041-a9")
        card, notice, people = self.two_people()
        self.end_and_sweep(app)
        self.leave(ONCALL)
        self.beat(app)
        brk = ("      AND h.ended_at IS NULL\n", "")
        with mock.patch.object(dispatch_read, "_FOLLOW_UPS", _replaced(
                dispatch_read._FOLLOW_UPS, *brk)):
            listed = [f for f in self.get("/api/console/dispatch", BACKUP)
                      ["follow_ups"] if f["notice_id"] == notice]
        tasks = self._task_ids(notice)
        self.assertEqual(sorted(f["task_id"] for f in listed),
                         sorted(tasks * 2),
                         "control: the break did not list each twice")
        self.assertEqual({f["held_by"] for f in listed}, {None, BACKUP})
        app.close()
        self.assert_the_witness_goes_red(
            "the lane listed each follow-up once per holding",
            mock.patch.object(dispatch_read, "_FOLLOW_UPS", _replaced(
                dispatch_read._FOLLOW_UPS, *brk)))


if __name__ == "__main__":
    unittest.main()
