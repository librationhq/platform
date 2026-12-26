# Attack on issue 1041, the confirm round (the first slice: a follow-up names
# the seat that holds it; delegated decision DD-001), on head 7655ca45.
#
# Round one's nine breaks are cured: its module is green on this head,
# unedited. The product on this head keeps each rule below (B1 and B3 to B6
# drive it first, without the break, and assert it; B2 shares B1's state).
# What is attacked here, as in round one, is the WITNESS,
# `test_follow_up_names_a_human.py`, the change's only proof of these rules:
# each test applies one break of this change's own code in this process,
# shows on its own fictional campus that the break names the wrong seat,
# names nobody, records a basis that did not hold, moves her clock later or
# puts the person most at risk at the foot of the holder's lane (the
# control), then runs the witness module under that break, the class that
# guards the rule (`GUARD`) first and the rest until it fails. A witness
# that stays green while the rule it guards is broken is the finding; each
# test fails until the witness goes red under its break.
#
# BLOCKING, who holds her follow-up (owed.py `_HOLDER`):
#   B1. the campus-wide approver step dropped: nobody holds it while an
#       active, ordinary approver seat could;
#   B2. the approver recorded as the campus on-call seat;
#   B3. the notice's owner ranked before the card's live assignee.
# BLOCKING, the lane (dispatch_read.py `_FOLLOW_UPS`):
#   B4. the high-need follow-up listed last instead of first.
# BLOCKING, the clock and the window (owed.py `_INSERT`, `ack_window`):
#   B5. a third holding bound by the latest earlier deadline, not the
#       earliest: her clock moves later;
#   B6. the NULL-urgency fallback dropped: an unclassified notice's
#       follow-ups are never held.
#
# Fictional campus only (example.edu, 201-555-01xx); every clock is the
# database's.
import contextlib
import inspect
import pathlib
import sys
import textwrap
import unittest
from datetime import timedelta
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from psycopg.types.json import Jsonb  # noqa: E402

from packages.spine.console import dispatch_read  # noqa: E402
from packages.spine.notify import owed  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_follow_up_names_a_human as witness  # noqa: E402

T = witness.T
NOW = witness.NOW
APPROVER, COLLEAGUE, DISPATCHER = (witness.APPROVER, witness.COLLEAGUE,
                                   witness.DISPATCHER)
ONCALL = witness.ONCALL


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


APPROVER_AS_ON_CALL = ("ELSE 'campus_approver' END",
                       "ELSE 'campus_on_call' END")
OWNER_BEFORE_ASSIGNEE = ("UNION ALL SELECT 1, 0, n.owner_ref, 'notice_owner'",
                         "UNION ALL SELECT -1, 0, n.owner_ref, 'notice_owner'")
HIGH_NEED_LAST = ("ORDER BY t.high_need DESC, t.opened_at, t.task_id",
                  "ORDER BY t.high_need ASC, t.opened_at, t.task_id")


def _no_approver_step():
    # the break is spelled on the statement as Python builds it: the
    # campus-wide subquery is closed by "w) " right after the registry's text
    return _holder_break(") w) ", ") w WHERE w.rank = 0) ")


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

    LOGIN = "rev1041_r2"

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

    def held(self, notice):
        return {(e["held_by"], e["holder_basis"])
                for e in self.owed(notice).values()}

    def no_campus_on_call(self):
        """The campus's on-call grant holders leave, no pager roster is set:
        the first seat the order can reach is the campus-wide approver.
        Returns that approver's handle (the least by handle)."""
        for (h,) in self._q(
                "SELECT handle FROM spine.operator_roles WHERE tenant_id = %s "
                "AND zone IS NULL AND role = 'on_call'", (T,)):
            self.leave(h)
        self.assertEqual(self._q("SELECT count(*) FROM spine.oncall_contacts "
                                 "WHERE tenant_id = %s", (T,)), [(0,)],
                         "fixture: the campus has an on-call contact")
        approvers = {h for (h,) in self._q(
            "SELECT handle FROM spine.operator_roles WHERE tenant_id = %s "
            "AND zone IS NULL AND role = 'approver'", (T,))} & self.eligible()
        self.assertTrue(approvers, "fixture: no active, ordinary campus-wide "
                        "approver")
        return min(approvers)


# ── who holds her follow-up ────────────────────────────────────────────────
class B1NobodyHoldsItWhileAnApproverCould(_Attack):
    GUARD = "WhoHoldsItRungByRung"

    def test_a_follow_up_left_unheld_while_an_approver_could_hold_it_turns_the_witness_red(
            self):
        """BLOCKING. Fault: owed.py `_HOLDER` step 4 reaches the campus-wide
        approver grant after the on-call grant (statement 2(e); the claim's
        "then the campus-wide on-call and approver seats"). No witness ever
        leaves the campus without an on-call seat while an approver is
        there, so a resolver that never reaches the approver stays green.
        On a campus whose on-call seat has left and whose pager roster is
        not set, every person the platform failed to reach would be listed
        as "no seat can be named" while an active approver who can sign in
        and act is never named."""
        approver = self.no_campus_on_call()
        app = self._app("rev1041r2-b1")
        card, notice, people = self.two_people()
        self.end_and_sweep(app)
        self.assertEqual(self.held(notice), {(approver, "campus_approver")},
                         "the head no longer names the campus approver")
        card, notice, people = self.two_people()
        with _no_approver_step():
            self.end_and_sweep(app)
        self.assertEqual(self.held(notice), {(None, None)},
                         "control: the break still named a seat")
        app.close()
        self.assert_the_witness_goes_red(
            "nobody held the follow-ups while an active approver could",
            _no_approver_step())


class B2TheApproverIsNotRecordedAsOnCall(_Attack):
    GUARD = "WhoHoldsItRungByRung"

    def test_an_approver_recorded_as_the_campus_on_call_turns_the_witness_red(
            self):
        """BLOCKING. Fault: owed.py `_HOLDER` records why the seat holds it
        (`basis`, on the guarded row, in the opening seal and on the
        escalations read): `campus_approver` for the approval grant. No
        witness reaches the approver, so recording it as `campus_on_call`
        stays green. The record of who held her follow-up, and why, would
        say the seat held the campus's on-call duty when it held only the
        approval right."""
        approver = self.no_campus_on_call()
        app = self._app("rev1041r2-b2")
        card, notice, people = self.two_people()
        brk = _holder_break(*APPROVER_AS_ON_CALL)
        with brk:
            self.end_and_sweep(app)
        self.assertEqual(self.held(notice), {(approver, "campus_on_call")},
                         "control: the break did not mislabel the approver")
        app.close()
        self.assert_the_witness_goes_red(
            "an approver seat was recorded as the campus on-call",
            _holder_break(*APPROVER_AS_ON_CALL))


class B3TheAssigneeOutranksTheOwner(_Attack):
    GUARD = "WhoHoldsItRungByRung"

    def assigned(self):
        """A hall, two people with a queued text each, a card a dispatcher
        assigns to a colleague through the assign route, and a notice on
        it whose owner is itself a console seat (a correction's shape: its
        owner is the seat that authorized it)."""
        node, tag = self.hall()
        rows = []
        for i in (0, 1):
            ref, phone = f"own-{tag}-{i}", witness._phone(40 + 2 * self._n + i)
            self.member(node, ref, sms=phone)
            rows.append((ref, "sms", phone, "queued"))
        card = self.card()
        r = self.client(DISPATCHER).post(
            f"/api/console/cards/{card}/assign",
            json={"assignee_ref": COLLEAGUE, "ack_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        return self.dispatching(node, card, rows, owner=DISPATCHER)

    def test_the_owner_held_over_the_seat_working_the_card_turns_the_witness_red(
            self):
        """BLOCKING. Fault: owed.py `_HOLDER` ranks the card's live assignee
        (step 0) before the notice's owner when that owner is a console
        seat (step 1). The owner step's only witness (issue #560's
        correction) has no assignee, and the assignee's witnesses have a
        duty seat for owner, so ranking the owner first stays green. A
        correction issued on a card a colleague is working would be held by
        the seat that authorized it, and the seat working the card would
        never see the harmed resident's follow-up as theirs."""
        self._seat(ONCALL, "Own On-Call")
        self.roster(APPROVER, ONCALL)
        app = self._app("rev1041r2-b3")
        notice = self.assigned()
        self.end_and_sweep(app)
        self.assertEqual(self.held(notice), {(COLLEAGUE, "card_assignee")},
                         "the head no longer names the card's assignee")
        notice = self.assigned()
        with _holder_break(*OWNER_BEFORE_ASSIGNEE):
            self.end_and_sweep(app)
        self.assertEqual(self.held(notice), {(DISPATCHER, "notice_owner")},
                         "control: the break did not pass over the assignee")
        app.close()
        self.assert_the_witness_goes_red(
            "the notice's owner held it over the card's live assignee",
            _holder_break(*OWNER_BEFORE_ASSIGNEE))


# ── the lane ───────────────────────────────────────────────────────────────
class B4TheMostAtRiskComeFirstOnTheLane(_Attack):
    GUARD = "TheLaneOrdersByEveryKey"

    def test_a_high_need_follow_up_listed_last_turns_the_witness_red(self):
        """BLOCKING. Fault: dispatch_read.py `_FOLLOW_UPS` orders the lane
        high need first (statement 10; the description's "high need
        first"). The witness checks the lane's order only over follow-ups
        none of which is high need, so listing high need LAST stays green.
        The resident who depends on the hall (declared, sealed in the
        notice's snapshot) would sit at the foot of the holder's lane,
        below every ordinary follow-up opened before or beside hers."""
        self._seat(ONCALL, "Own On-Call")
        self.roster(APPROVER, ONCALL)
        app = self._app("rev1041r2-b4")
        node, tag = self.hall()
        plain, dependant = f"own-{tag}-plain", f"own-{tag}-dependant"
        phones = {plain: witness._phone(30 + 2 * self._n),
                  dependant: witness._phone(31 + 2 * self._n)}
        self.member(node, plain, sms=phones[plain])
        self._q("INSERT INTO spine.declared_dependencies (tenant_id, "
                "member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s,%s,%s,'space','depends on it',%s)",
                (T, dependant, node, NOW - timedelta(days=5)))
        self._q("INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, opted_out, source, as_of, mirrored_at) "
                "VALUES (%s,%s,'sms',%s,false,'sis.contacts',%s,%s)",
                (T, dependant, phones[dependant], NOW - timedelta(hours=1),
                 NOW))
        card = self.card()
        notice = self.dispatching(node, card, [
            (ref, "sms", phones[ref], "queued") for ref in (plain, dependant)])
        self.end_and_sweep(app)
        owed_rows = self.owed(notice)
        self.assertEqual({m: e["high_need"] for m, e in owed_rows.items()},
                         {plain: False, dependant: True},
                         "fixture: one high-need and one ordinary follow-up")
        tasks = {m: e["task_id"] for m, e in owed_rows.items()}

        def order():
            listed = list(self.lane(ONCALL))
            return [m for t in listed for m, k in tasks.items() if k == t]

        self.assertEqual(order(), [dependant, plain],
                         "the head no longer lists high need first")
        with mock.patch.object(dispatch_read, "_FOLLOW_UPS", _replaced(
                dispatch_read._FOLLOW_UPS, *HIGH_NEED_LAST)):
            self.assertEqual(order(), [plain, dependant],
                             "control: the break did not list her last")
        app.close()
        self.assert_the_witness_goes_red(
            "the high-need follow-up was listed last on the holder's lane",
            mock.patch.object(dispatch_read, "_FOLLOW_UPS", _replaced(
                dispatch_read._FOLLOW_UPS, *HIGH_NEED_LAST)))


# ── the clock ──────────────────────────────────────────────────────────────
class B5TheClockNeverMovesLater(_Attack):
    GUARD = "HerClockAcrossHoldings"

    DESK, POLICY = "seat-zz-rev1041r2-desk", "policy-zz-rev1041r2-desk"

    def ratify(self, n, minutes):
        """A graph release ratified `n` days after 4 August (so each later
        one is the release in force from then on) in which the desk is
        governed by a policy naming `minutes`
        (`test_follow_up_names_a_human.plant`'s shape, one id per release)."""
        planted = f"meridian-ridge-graph/v1-{self.DESK}-{n}"
        prov = Jsonb({"source_document": "rev1041 r2 fixture"})
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','rev1041 r2 fixture',"
                "%s,'a planted policy')", (planted, f"2026-08-{4 + n:02d}"))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,'{}')",
                (T, planted, self.ontology))
            for node, kind, attrs in (
                    (self.DESK, "duty_seat", {}),
                    (self.POLICY, "escalation_policy",
                     {"ack_minutes": minutes, "sla_minutes": {}})):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance, attrs) VALUES "
                    "(%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s)",
                    (T, planted, self.ontology, node, kind, node, prov,
                     Jsonb(attrs)))
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs) VALUES (%s,%s,%s,"
                "'governed_by',%s,%s,'asserted_fact',%s,%s)",
                (T, planted, self.ontology, self.DESK, self.POLICY, prov,
                 Jsonb({})))

    def deadlines(self, notice):
        """`[[ack_deadline of each holding, oldest first]]` per follow-up,
        and each follow-up's opening."""
        out = []
        for e in self.owed(notice).values():
            out.append((witness._at(e["opened_at"]),
                        [h["ack_deadline"]
                         for h in self.holdings(e["task_id"])]))
        return out

    def test_a_third_holding_given_the_first_holdings_later_deadline_turns_the_witness_red(
            self):
        """BLOCKING. Fault: owed.py `_INSERT` bounds a later holding's
        deadline by the earliest deadline of EVERY earlier holding
        (statement 5; the description's "every earlier holding's
        deadline"; "a later naming never extends the clock"). The witness
        never builds more than two holdings, so bounding it by the latest
        of them (`max`) stays green. Here the campus's policy for the desk
        names a long window, then a short one, then the long one again
        while her follow-up is open (a configuration that changes in an
        episode), and the holder leaves twice: on this head the third
        holding keeps the second's deadline; under the break it is given
        the first's, hours later, and the clock the next slice pages by
        would wait hours past the deadline she was already owed."""
        self._seat(ONCALL, "Own On-Call")
        self._seat(witness.BACKUP, "Own Backup")
        self.roster(APPROVER, ONCALL, witness.BACKUP)
        app = self._app("rev1041r2-b5")
        head = self.two_people(owner=self.DESK, urgency="routine")[1]
        broken = self.two_people(owner=self.DESK, urgency="routine")[1]
        self.ratify(1, {"routine": 240})
        self.end_and_sweep(app)
        self.ratify(2, {"routine": 10})
        self.leave(ONCALL)
        self.beat(app)
        self.ratify(3, {"routine": 240})
        self.leave(witness.BACKUP)
        brk = ("(SELECT min(p.ack_deadline) FROM spine.last_inch_holders p",
               "(SELECT max(p.ack_deadline) FROM spine.last_inch_holders p")
        with mock.patch.object(owed, "_INSERT", _replaced(owed._INSERT,
                                                          *brk)):
            owed.hold_unheld(app, tenant_id=T, notice_id=broken)
        self.beat(app)
        for opened, (d1, d2, d3) in self.deadlines(head):
            self.assertEqual((d1 - opened, d2 - opened),
                             (timedelta(minutes=240), timedelta(minutes=10)),
                             "fixture: the window did not shrink")
            self.assertEqual(d3, d2, "the head moved the clock later")
        for opened, (d1, d2, d3) in self.deadlines(broken):
            self.assertEqual(d2 - opened, timedelta(minutes=10))
            self.assertGreater(d3, d2,
                               "control: the break did not move it later")
        app.close()
        self.assert_the_witness_goes_red(
            "a third holding was given a later deadline than the second's",
            mock.patch.object(owed, "_INSERT", _replaced(owed._INSERT,
                                                         *brk)))


class B6AnUnclassifiedNoticeGetsTheFallbackWindow(_Attack):
    GUARD = "EveryUrgencyAndNoneGetsItsWindow"

    def test_an_unclassified_notice_whose_naming_fails_turns_the_witness_red(
            self):
        """BLOCKING. Fault: owed.py `ack_window` gives a notice with NULL
        urgency (0075: a notice may be unclassified) the fallback window
        (statement 4; the description's "A NULL urgency ... gives the
        fallback with source `ungoverned`"). Every witness's notice carries
        an urgency, so dropping that guard stays green, and an unclassified
        notice owned by a graph seat with a policy then fails its naming on
        `URGENCY_ORDER.index(None)`: each of its follow-ups opens with no
        holding and every later beat fails again, so the people it did not
        reach are listed as "no seat can be named" for as long as it is
        open while the on-call seat could hold them."""
        self._seat(ONCALL, "Own On-Call")
        self.roster(APPROVER, ONCALL)
        app = self._app("rev1041r2-b6")
        fallback = owed._FALLBACK_MINUTES
        notice = self.two_people(urgency=None)[1]
        self.assertEqual(self._q(
            "SELECT urgency FROM spine.notices WHERE tenant_id = %s AND "
            "notice_id = %s", (T, notice)), [(None,)],
            "fixture: the notice is classified")
        self.end_and_sweep(app)
        self.assertEqual(self.held(notice), {(ONCALL, "on_call_contact")},
                         "the head no longer holds an unclassified notice's "
                         "follow-ups")
        for e in self.owed(notice).values():
            [h] = self.holdings(e["task_id"])
            self.assertEqual((h["ack_window_minutes"], h["window_source"],
                              h["window_policy"]),
                             (fallback, "ungoverned", None))
        notice = self.two_people(urgency=None)[1]
        brk = ("if urgency not in URGENCY_ORDER or owner_ref is None:",
               "if owner_ref is None:")
        with mock.patch.object(owed, "ack_window",
                               _mutant(owed.ack_window, *brk)), \
                self.assertLogs("packages.spine.notify", "WARNING"):
            self.end_and_sweep(app)
            self.beat(app)
        self.assertEqual({(e["held_by"], e["holding_id"])
                          for e in self.owed(notice).values()}, {(None, None)},
                         "control: the break still named a seat")
        app.close()
        self.assert_the_witness_goes_red(
            "an unclassified notice's follow-ups were never held",
            mock.patch.object(owed, "ack_window",
                              _mutant(owed.ack_window, *brk)))


if __name__ == "__main__":
    unittest.main()
