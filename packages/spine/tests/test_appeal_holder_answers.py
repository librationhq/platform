"""ONLY THE SEAT THAT HOLDS AN APPEAL ANSWERS IT, AND THAT SEAT IS NEVER ONE
WHOSE ACT SHE CONTESTS (issue #651; decision #626, decided under the
founder's standing delegation of 22 November 2026).

A member who says "this is wrong" gets her second look from a second
person. Every witness here drives the public entries: her report and her
contest (`POST /api/reports`, the contest with her receipt), the console's
routes in a signed-in fictional seat's session, and her page
(`GET /r/{receipt}`, holding only her receipt). The failure each one names
is in the maker's list (`FAILURE-MODES.md` of the unit; P-, R- and
O-numbers below).

Every identity, campus, seat and endpoint here is fictional (the fictional
campus registry's seats; `example.edu`; `555-01xx`).
"""
import itertools
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
PW = "meridian-sandbox"
#: the fictional campus registry's seats (`db/fixtures/FICTIONAL_CAMPUS_
#: REGISTRY.md`, section 1): dean-rivera holds the campus-wide approval
#: right, ops-lead approves its zones only, r-okafor is the campus-wide
#: on-call role
DEAN, OPS, OKAFOR = "dean-rivera", "ops-lead", "r-okafor"
#: the registry's two shield seats (section 1): sign-in seats outside the
#: dispatch and approval chain
SHIELDS = ("shield-officer", "shield-backup")
EP_PRIMARY, EP_BACKUP = "+12015550171", "+12015550172"
REASON = "Fictional: the notice log shows it reached her building."
TAKE = "Fictional: the holder is away this week."
#: a second fictional campus, one human deep (its one seat is added here)
SOLO = "00000000-0000-4000-8000-000000006510"
#: a third, with no seat at all (the flat miss's other campus)
FAR = "00000000-0000-4000-8000-000000006511"
LONE, LATER = "solo-desk", "solo-relief"
VERIFIER = str(pathlib.Path(__file__).resolve().parents[3]
               / "verifier" / "verify_libration_export.py")
BOUND = 60
HELD = "You said this was wrong. A named human holds that."
UNHELD = "You said this was wrong."
#: every kind of escalation task opened on a card (`escalation.py`'s five
#: sweep arms and `ride_back.ESCALATION_KIND`, her second No), each answered
#: through `POST /api/console/stale/{task_id}/resolve`
TASK_KINDS = ("notice_draft", "assignment_ack", "card_waiting_owner_assigned",
              "handoff_unconfirmed", "handoff_unpaged", "ride_back_negatives")


def _client():
    from fastapi.testclient import TestClient
    from packages.spine.api.app import app
    return TestClient(app)


def _run(fn):
    """`fn` in its own thread; returns (thread, box) with its result or its
    exception."""
    box = {}

    def body():
        try:
            box["result"] = fn()
        except BaseException as exc:  # noqa: BLE001 — reported by the test
            box["error"] = exc
    thread = threading.Thread(target=body, daemon=True)
    thread.start()
    return thread, box


def _result(case, thread, box):
    thread.join(BOUND)
    case.assertFalse(thread.is_alive(), "fixture: a thread did not finish")
    if "error" in box:
        raise box["error"]
    return box["result"]


def _waiters(conn, n):
    """Until `n` other sessions wait on a lock. Bounded; a held lock, never
    the machine's speed, is what keeps them waiting."""
    deadline = time.monotonic() + BOUND
    while time.monotonic() < deadline:
        waiting = conn.execute(
            "SELECT count(*) FROM pg_stat_activity WHERE wait_event_type = "
            "'Lock' AND pid <> pg_backend_pid()").fetchone()[0]
        if waiting >= n:
            return waiting
        time.sleep(0.05)
    raise AssertionError(f"fixture: {n} lock waits never came")


class FakeWire:
    """The fictional pager's receiving side (`test_appeal_clock`'s)."""

    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, body, client_ref))
        return f"SM-{client_ref[:8]}"


class _Campus(unittest.TestCase):
    """The fictional campus on the class's own database; no tests."""

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": T1,
            "SPINE_SESSION_SECRET": "test-session-secret",
        })
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (T1,))
        # FIXTURE: two more fictional campuses. SOLO is one human deep (no
        # route seats a seat; the directory's rows are the campus's own,
        # as journey 2 adds its night desk); FAR has nobody.
        cls.conn.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, 'appeal-solo', 'Appeal Solo College', "
            "true), (%s, 'appeal-far', 'Appeal Far College', true)",
            (SOLO, FAR))
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (SOLO,))
        cls.conn.execute(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, "
            "password_hash) VALUES (%s, %s, 'Solo Desk', "
            "crypt(%s, gen_salt('bf')))", (SOLO, LONE, PW))
        cls.conn.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                         "contact_ref) VALUES (%s, %s)", (SOLO, LONE))
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (T1,))

    def setUp(self):
        os.environ["SPINE_TENANT_ID"] = T1
        self.client.cookies.clear()
        # every web report and contest counts against the web door's cap
        # (20 a minute); this module files more than that on one campus
        from packages.spine.intake import damper
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

    # ── the record, read by the owner connection ─────────────────────────
    def _q(self, sql, *params, tenant=T1):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant,))
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []

    def _row(self, appeal_id, tenant=T1):
        return self._q(
            "SELECT state, routed_to, answer_class, answered_by "
            "FROM spine.appeals WHERE tenant_id = %s AND appeal_id = %s",
            tenant, appeal_id, tenant=tenant)[0]

    def _staged(self, appeal_id, literal, tenant=T1):
        return self._q(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = %s AND payload->>'appeal_id' = %s "
            "ORDER BY created_at, staging_seq",
            tenant, literal, appeal_id, tenant=tenant)

    def _written(self, tenant=T1):
        """Everything a refusal could have written: each appeal row whole,
        and the count of staged events, of clocks and of pages."""
        return (
            self._q("SELECT appeal_id, state, routed_to, answer_class, "
                    "answered_by FROM spine.appeals WHERE tenant_id = %s "
                    "ORDER BY appeal_id", tenant, tenant=tenant),
            self._q("SELECT count(*) FROM spine.event_staging "
                    "WHERE tenant_id = %s", tenant, tenant=tenant),
            self._q("SELECT appeal_id, started_at, escalated_at FROM "
                    "spine.appeal_clocks WHERE tenant_id = %s "
                    "ORDER BY appeal_id", tenant, tenant=tenant))

    # ── her side ─────────────────────────────────────────────────────────
    def _report(self, tag):
        self.client.cookies.clear()
        r = self.client.post("/api/reports", json={
            "reporter_ref": f"{tag}@example.edu",
            "content_text": f"The fictional Loop Hall {tag} lights are out."})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        return r.json()

    def _contest(self, mine, words="This was wrong; nobody told me."):
        self.assertFalse(tripwire_hit(words), "fixture: the words alarm")
        self.client.cookies.clear()   # she holds only her receipt
        r = self.client.post("/api/reports", json={
            "content_text": words, "appeal": {"receipt": mine["receipt"]}})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "appealed", r.text)
        return r.json()

    def _ask(self, tag):
        """A question with no object (canon's standing question): it names
        nothing and is handed its own receipt."""
        self.client.cookies.clear()
        r = self.client.post("/api/reports", json={
            "reporter_ref": f"{tag}@example.edu",
            "content_text": f"Nobody told me the fictional {tag} annex was "
                            "shut.",
            "appeal": {"where": f"{tag} annex", "when": "Tuesday evening"}})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "appealed", r.text)
        return r.json()

    def _her_page(self, receipt):
        self.client.cookies.clear()   # only the capability her receipt is
        r = self.client.get(f"/r/{receipt}")
        self.assertEqual(r.status_code, 200)
        self.assertFalse(receipt in r.text, "a page carries its receipt")
        return r.text

    # ── the seat's side ──────────────────────────────────────────────────
    def _sign_in(self, handle):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _as(self, handle, method, path, body=None):
        self._sign_in(handle)
        r = self.client.request(method, path, json=body)
        self.client.cookies.clear()
        return r

    def _on_call(self, primary, backup=None):
        """The campus's on-call, set by the roster route (PG-1) as a seat
        would set it; it also points 0120's contact at the primary."""
        body = {"primary_ref": primary, "primary_endpoint": EP_PRIMARY}
        if backup is not None:
            body.update(backup_ref=backup, backup_endpoint=EP_BACKUP)
        r = self._as(DEAN, "PUT", "/api/console/oncall/roster", body)
        self.assertEqual(r.status_code, 200, r.text)

    def _on_call_shielded_later(self, primary, backup=None):
        """`_on_call` with shield seats. The door refuses one (DD-017), so
        SHIELDS get their roles back only after the save."""
        self._q("UPDATE spine.operator_roles SET role = 'on_call' WHERE "
                "tenant_id = %s AND handle = ANY(%s)", T1, list(SHIELDS))
        try:
            self._on_call(primary, backup)
        finally:
            self._q("UPDATE spine.operator_roles SET role = "
                    "replace(handle, '-', '_') WHERE tenant_id = %s "
                    "AND handle = ANY(%s)", T1, list(SHIELDS))

    def _not_campus(self, handle, card_id):
        r = self._as(handle, "POST", f"/api/console/cards/{card_id}/not-campus",
                     {"reason": "Fictional: the lights are the city's."})
        self.assertEqual(r.status_code, 200, r.text)

    def _answer(self, handle, appeal_id, outcome="covered", **extra):
        return self._as(handle, "POST",
                        f"/api/console/appeals/{appeal_id}/answer",
                        {"outcome": outcome, "reason": REASON, **extra})

    def _take(self, handle, appeal_id, reason=TAKE, **extra):
        return self._as(handle, "POST",
                        f"/api/console/appeals/{appeal_id}/take-over",
                        {"reason": reason, **extra})

    def _listed(self, handle, appeal_id):
        r = self._as(handle, "GET", "/api/console/appeals")
        self.assertEqual(r.status_code, 200, r.text)
        mine = [a for a in r.json()["appeals"]
                if a["appeal_id"] == appeal_id]
        return mine[0] if mine else None

    def _stage_act(self, card_id, literal, payload, actor, tenant=T1):
        """FIXTURE: an act staged on her card exactly as its producer stages
        it (`_actor` in the payload), for the kinds whose producing route
        needs a walk this module does not take (each use says which)."""
        self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, %s, %s)",
                tenant, card_id, literal,
                json.dumps({**payload, "_actor": actor}), tenant=tenant)

    def _connection(self, autocommit=True):
        """A connection of the test's own, on the class's database (kept in
        the class that builds it, so every subclass reads only its own)."""
        conn = psycopg.connect(db_util.DSN, autocommit=autocommit)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        if not autocommit:
            conn.commit()
        return conn

    def _fold(self, tenant=T1):
        from packages.spine.store.fold import fold_staging
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (tenant,))
            return fold_staging(conn, tenant_id=tenant)

    def _refused(self, r, status, code, held_by, may_take_over):
        self.assertEqual(r.status_code, status, r.text)
        detail = r.json()["detail"]
        self.assertEqual(
            (detail["code"], detail["held_by"], detail["may_take_over"]),
            (code, held_by, may_take_over), r.text)
        self.assertTrue(detail["message"].endswith("Nothing was written."))
        return detail


class FirstWitness(_Campus):
    """Acceptance line 1: the test that fails on the base for the right
    reason."""

    def test_A1_the_seat_she_contests_does_not_answer_her(self):
        """P1. dean-rivera is the on-call (the roster route), closes her
        report as not the campus's and is the seat her contest would reach
        first. On the base the contest is routed to dean-rivera and its
        answer is 200, sealed in dean-rivera's name, and her page shows its
        outcome. Now dean-rivera's answer is refused, nothing is written,
        her page is byte for byte what it was, and her contest is held by
        another named human."""
        self._on_call(DEAN)
        mine = self._report("a1-contested")
        self._not_campus(DEAN, mine["card_id"])
        contest = self._contest(mine)
        page, before = self._her_page(mine["receipt"]), self._written()
        r = self._answer(DEAN, contest["appeal_id"],
                         "correctly_not_covered")
        self.assertEqual(
            r.status_code, 403,
            "the seat whose act she contests answered her contest: "
            f"{r.status_code} {r.text}")
        self.assertEqual(self._written(), before, "a refusal wrote")
        self.assertEqual(self._staged(contest["appeal_id"],
                                      "appeal.answered"), [])
        self.assertEqual(self._her_page(mine["receipt"]), page,
                         "her page moved on a refusal")
        self.assertNotEqual(self._row(contest["appeal_id"])[1], DEAN,
                            "her contest is held by the seat she contests")

    def test_A1b_a_seat_that_holds_nothing_does_not_answer(self):
        """P2. ops-lead is the on-call and holds her contest; r-okafor holds
        nothing. On the base r-okafor's answer is 200. Now it is refused,
        and nothing is written."""
        self._on_call(OPS)
        mine = self._report("a1b-another")
        contest = self._contest(mine)
        self.assertEqual(self._row(contest["appeal_id"])[:2],
                         ("routed", OPS))
        page, before = self._her_page(mine["receipt"]), self._written()
        r = self._answer(OKAFOR, contest["appeal_id"])
        self.assertEqual(
            r.status_code, 403,
            "a seat that holds nothing answered her contest: "
            f"{r.status_code} {r.text}")
        self.assertEqual(self._written(), before, "a refusal wrote")
        self.assertEqual(self._her_page(mine["receipt"]), page)



class Routing(_Campus):
    """Acceptance line 2: the order, through the same entries."""

    def test_B1_the_order_skips_contested_seats_and_never_a_shield_seat(self):
        """P1, P3. With the on-call contested, her contest goes to the
        roster's backup; with no backup, to the registry's campus-wide
        on-call role (r-okafor); with that one contested too, to the
        campus-wide approval right (dean-rivera); with every one of them
        contested, to nobody. A shield seat named as the on-call is never
        chosen."""
        def held(on_call, backup, closers):
            self._on_call(on_call, backup)
            mine = self._report(f"b1-{uuid.uuid4().hex[:8]}")
            for i, closer in enumerate(closers):
                if i == 0:
                    self._not_campus(closer, mine["card_id"])
                else:   # FIXTURE: a further seat's own act on her card,
                    # staged as `notify/compose.py::record_approval` does
                    self._stage_act(mine["card_id"], "notice.approved",
                                    {"notice_id": str(uuid.uuid4())},
                                    {"type": "human", "ref": closer})
            contest = self._contest(mine)
            return contest, self._row(contest["appeal_id"])[:2]

        self.assertEqual(held(OPS, OKAFOR, [OPS])[1], ("routed", OKAFOR),
                         "the roster's backup did not hold it")
        self.assertEqual(held(OPS, None, [OPS])[1], ("routed", OKAFOR),
                         "the registry's on-call role did not hold it")
        self.assertEqual(held(OPS, None, [OPS, OKAFOR])[1], ("routed", DEAN),
                         "the registry's approval right did not hold it")
        contest, row = held(OPS, None, [OPS, OKAFOR, DEAN])
        self.assertEqual(row, ("opened", None),
                         "a seat she contests holds her contest")
        self.assertEqual(self._staged(contest["appeal_id"], "appeal.routed"),
                         [], "a route was sealed to nobody")
        self.assertEqual(contest["words"], UNHELD)
        # a shield seat is a sign-in seat (0137), never her contest's holder
        self._on_call_shielded_later(*SHIELDS)
        mine = self._report("b1-shield")
        contest = self._contest(mine)
        self.assertEqual(self._row(contest["appeal_id"])[:2],
                         ("routed", OKAFOR), "a shield seat holds a contest")

    def test_B2_the_route_is_sealed_listed_and_her_page_names_nobody(self):
        """R5, P5. The sealed route names the seat chosen (the machine's
        act, declared), the seat's read shows it, and her page says a named
        human holds it and shows no handle."""
        self._on_call(DEAN)
        mine = self._report("b2-route")
        self._not_campus(DEAN, mine["card_id"])
        contest = self._contest(mine)
        self.assertEqual(contest["words"], HELD)
        [routed] = self._staged(contest["appeal_id"], "appeal.routed")
        self.assertEqual(routed, (
            {"appeal_id": contest["appeal_id"], "to": OKAFOR,
             "_actor": {"type": "system_job", "ref": "appeal.route"}},))
        listed = self._listed(OKAFOR, contest["appeal_id"])
        self.assertEqual((listed["held_by"], listed["state"]),
                         (OKAFOR, "routed"))
        page = self._her_page(mine["receipt"])
        self.assertIn(HELD, page)
        for handle in (DEAN, OPS, OKAFOR):
            self.assertNotIn(handle, page, "her page names a seat")

    def test_B3_a_question_with_no_object_skips_nobody_when_routed(self):
        """P10. A question names no card, so nothing can be skipped: it goes
        to the on-call even where the on-call has acts on other cards."""
        self._on_call(OPS)
        other = self._report("b3-other")
        self._not_campus(OPS, other["card_id"])
        asked = self._ask("b3-asker")
        self.assertEqual(self._row(asked["appeal_id"])[:2], ("routed", OPS))


class Contested(_Campus):
    """Acceptance line 3: which seat is contested is read from the record,
    never from her words; a case for each kind the issue lists, and the
    census of every kind of human act that can stand on her card."""

    def _routed_past(self, mine, seats, on_call=OPS):
        """Her contest of `mine` is routed past every seat in `seats` (each
        contested), to the next seat of the order."""
        contest = self._contest(mine)
        state, held = self._row(contest["appeal_id"])[:2]
        self.assertNotIn(held, seats, f"a contested seat holds it: {held}")
        return contest, held

    def test_C1_the_seat_that_closed_her_report_as_not_the_campus_s(self):
        self._on_call(OPS)
        mine = self._report("c1-closed")
        self._not_campus(OPS, mine["card_id"])
        self.assertEqual(self._routed_past(mine, [OPS])[1], OKAFOR)

    def test_C2_the_seat_that_approved_a_notice_on_her_card(self):
        """FIXTURE for the act: `notice.approved` staged on her card in the
        approver's name as `notify/compose.py::record_approval` stages it;
        approving through the route needs a drafted notice, a walk this
        module does not take (the census below drives every kind)."""
        self._on_call(OPS)
        mine = self._report("c2-approved")
        self._stage_act(mine["card_id"], "notice.approved",
                        {"notice_id": str(uuid.uuid4())},
                        {"type": "human", "ref": OPS})
        self.assertEqual(self._routed_past(mine, [OPS])[1], OKAFOR)

    def test_C3_the_assignee_and_the_dispatcher_of_a_fix(self):
        """P3: "The fix did not hold." does not go to the seat the fix was
        given to, nor to the seat that gave it."""
        self._on_call(OPS)
        mine = self._report("c3-assigned")
        r = self._as(DEAN, "POST", f"/api/console/cards/{mine['card_id']}"
                     "/assign", {"assignee_ref": OPS, "ack_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        contest = self._contest(mine, "The fix did not hold.")
        self.assertEqual(self._row(contest["appeal_id"])[:2],
                         ("routed", OKAFOR),
                         "the assignee or its dispatcher holds her contest")

    def test_C4_the_assignee_when_a_dispatcher_acknowledged_for_it(self):
        """The on-behalf close seals the dispatcher's name and the assignee
        only as `for`: the assignee is still contested."""
        self._on_call(OPS, OKAFOR)
        mine = self._report("c4-on-behalf")
        r = self._as(DEAN, "POST", f"/api/console/cards/{mine['card_id']}"
                     "/assign", {"assignee_ref": OPS, "ack_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        assignment = r.json()["assignment_id"]
        r = self._as(OKAFOR, "POST", f"/api/console/assignments/{assignment}"
                     "/acknowledge-on-behalf",
                     {"reason": "Fictional: the assignee radioed in."})
        self.assertEqual(r.status_code, 200, r.text)
        contest = self._contest(mine, "The fix did not hold.")
        self.assertEqual(self._row(contest["appeal_id"])[:2],
                         ("opened", None),
                         "the assignee, its dispatcher or the seat that "
                         "acknowledged for it holds her contest")

    def test_C5_the_seat_that_closed_the_work_and_the_seat_that_attested(self):
        """FIXTURE for the acts: `workorder.closed` and
        `verification.class_selected` staged in a seat's name as
        `workorder/store.py::close_work_order` and
        `verification.py::attest_verification` stage them; their routes need
        a work order and a card walked to `work_done`."""
        for literal, payload in (
                ("workorder.closed", {"wo_id": str(uuid.uuid4()),
                                      "cause": "done"}),
                ("verification.class_selected",
                 {"class": "operator_attestation",
                  "leaf": "utility.electric_power", "actor": OPS})):
            with self.subTest(literal=literal):
                self._on_call(OPS)
                mine = self._report(f"c5-{literal}")
                self._stage_act(mine["card_id"], literal, payload,
                                {"type": "human", "ref": OPS})
                self.assertEqual(self._routed_past(mine, [OPS])[1], OKAFOR)

    def test_C6_the_seat_that_answered_an_earlier_contest_of_her_report(self):
        self._on_call(OPS)
        mine = self._report("c6-earlier")
        first = self._contest(mine, "The first look was wrong.")
        self.assertEqual(self._row(first["appeal_id"])[1], OPS)
        self.assertEqual(self._answer(OPS, first["appeal_id"]).status_code,
                         200)
        again = self._contest(mine, "And the second look too.")
        self.assertNotEqual(again["appeal_id"], first["appeal_id"])
        self.assertEqual(self._row(again["appeal_id"])[:2],
                         ("routed", OKAFOR),
                         "the seat that answered her first contest holds "
                         "her second")

    def test_C7_a_seat_whose_acts_come_after_her_appeal_still_answers(self):
        """The on-call that releases the hold her own alarm raised, after she
        contested, still answers her."""
        self._on_call(OPS)
        self.client.cookies.clear()
        r = self.client.post("/api/reports", json={
            "reporter_ref": "c7-alarm@example.edu",
            "content_text": "There is smoke in the fictional c7 hall."})
        self.assertEqual(r.status_code, 200, r.text)
        mine = r.json()
        rendered = self.client.post(
            f"/api/reports/{mine['report_id']}/deflection-rendered",
            json={"render_token": mine["render_token"]})
        self.assertEqual(rendered.status_code, 200, rendered.text)
        contest = self._contest(mine)
        self.assertEqual(self._row(contest["appeal_id"])[1], OPS)
        released = self._as(OPS, "POST", f"/api/console/cards/"
                            f"{mine['card_id']}/handoff-confirmed",
                            {"reason": "Fictional: she reached 911."})
        self.assertEqual(released.status_code, 200, released.text)
        self.assertEqual(self._answer(OPS, contest["appeal_id"]).status_code,
                         200, "a seat whose act came after her appeal was "
                              "refused as contested")

    def test_C8_staged_and_sealed_count_and_a_quarantined_act_does_not(self):
        """P8. An act staged and not yet folded counts; folded and sealed it
        still counts; one the fold quarantined was never sealed and does
        not."""
        self._on_call(OPS)
        staged = self._report("c8-staged")
        self._not_campus(OPS, staged["card_id"])
        self.assertEqual(self._q(
            "SELECT folded FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'report.dispositioned'",
            T1, staged["card_id"]), [(False,)], "fixture: already folded")
        self.assertEqual(self._routed_past(staged, [OPS])[1], OKAFOR)
        sealed = self._report("c8-sealed")
        self._not_campus(OPS, sealed["card_id"])
        self._fold()
        self.assertEqual(self._q(
            "SELECT actor_ref FROM spine.events WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'report.dispositioned'",
            T1, sealed["card_id"]), [(OPS,)], "fixture: not sealed")
        self.assertEqual(self._routed_past(sealed, [OPS])[1], OKAFOR)
        refused = self._report("c8-refused")
        # FIXTURE: a wider `_actor` the fold quarantines by name
        self._stage_act(refused["card_id"], "notice.approved",
                        {"notice_id": str(uuid.uuid4())},
                        {"type": "human", "ref": OPS, "extra": "x"})
        self.assertEqual(self._fold()["quarantined"], 1)
        contest = self._contest(refused)
        self.assertEqual(self._row(contest["appeal_id"])[1], OPS,
                         "an act that was never sealed made a seat "
                         "contested")

    def test_C9_her_own_filing_never_makes_a_seat_contested(self):
        """P9. A web report's ref is self-asserted: filed under a seat's
        handle, her own filing does not skip that seat."""
        self._on_call(OPS)
        self.client.cookies.clear()
        r = self.client.post("/api/reports", json={
            "reporter_ref": OPS,
            "content_text": "The fictional c9 hall lights are out."})
        self.assertEqual(r.status_code, 200, r.text)
        contest = self._contest(r.json())
        self.assertEqual(self._row(contest["appeal_id"])[1], OPS)

    def test_C10_every_kind_of_human_act_on_her_card_makes_its_seat_contested(
            self):
        """THE CENSUS. The reader is by actor, never by a list of literals;
        this drives every kind the product seals with a human actor that can
        stand on a report's card: the fold's refusing set
        (`HUMAN_ACT_LITERALS`) and the census's mixed set
        (`test_human_act_actor.MIXED_ACTOR_LITERALS`), less the two
        card-free artifact facts (0127 carries no card) and her own three
        acts (the ledger's `MEMBER_ACT_LITERALS`: her filing, her contest,
        her ride-back No). Every literal the census finds
        a production site sealing as human is in one of the two sets (its
        tooth two), so this is every kind. FIXTURE: each act staged on her
        card in a seat's name, unfolded; the routing is the public entry."""
        from packages.spine.store.fold import HUMAN_ACT_LITERALS
        from packages.spine.tests import test_human_act_actor as census
        classified = HUMAN_ACT_LITERALS | census.MIXED_ACTOR_LITERALS
        swept = {lit for _n, lits in census.HUMAN_ACTOR_SITES.values()
                 for lit in lits}
        self.assertLessEqual(swept, classified)
        from packages.spine.appeal import READ_ACCESS_ACTS, ROW_ONLY_SEAT_ACTS
        from packages.spine.console.ledger import MEMBER_ACT_LITERALS
        kinds = sorted(classified - census._CARD_FREE_HUMAN_ACTS
                       - MEMBER_ACT_LITERALS - READ_ACCESS_ACTS)
        # MEASURED at this change: 29 refusing (28 on the base, and
        # `appeal.routed`), 5 mixed, 2 card-free, 3 hers (the ledger's
        # member acts, #675), so 29 kinds of a seat's act staged on her
        # card; and (round two's D1 and D4) 2 places recorded on a row
        # alone: the clock answered on her card, driven through its route
        # by C11, and the three seats a mirrored assignment names, by C12.
        # RE-MEASURED 2026-11-25 (issue #528): 30 refusing, since
        # `access.door_answered` (a shield seat's answer to a record request)
        # joined the fold's set, and 3 card-free, since that word is
        # card-less (card_scope's arm) and stands on no report's card; so the
        # kinds staged on her card stay 29 (30 + 5 - 3 - 3); 5, 3 and 2 are
        # unchanged.
        # RE-MEASURED 2026-12-01 (E10.2, #1105): 31 refusing (`access.export_generated`
        # joined `HUMAN_ACT_LITERALS`) and 6 mixed (`access.member_view` joined
        # `MIXED_ACTOR_LITERALS`); both are read-only access seals (`READ_ACCESS_ACTS`,
        # 2 literals) and never contest a seat, so the contested act kinds staged
        # on her card stay 29 (31 + 6 - 3 - 3 - 2).
        self.assertEqual(
            READ_ACCESS_ACTS,
            frozenset({"access.export_generated", "access.member_view"}),
            "READ_ACCESS_ACTS must contain only the two E10.2 read-only seals")
        # RE-MEASURED 2026-12-07 (Phase 3 [P1] serious-event mode): 33 refusing
        # (`degrade.entered` and `degrade.exited` seated in `HUMAN_ACT_LITERALS`
        # under P-5 so omitted/blank `_actor` quarantines while explicit
        # `system_job` on TTL expiry still folds), 6 mixed, and 5 card-free
        # (`degrade.*` is strictly card-less by 0003/0136 `card_scope`);
        # contested card-bearing kinds stay 29 (33 + 6 - 5 - 3 - 2).
        # RE-MEASURED 2026-12-14 (issue #854): 37 refusing (`retention.hold_placed`,
        # `retention.hold_lifted`, `retention.clock_paused`, `retention.clock_resumed`
        # joined `HUMAN_ACT_LITERALS`), all 4 card-scoped substantive acts on her
        # card, so the contested act kinds staged on her card move 29 -> 33
        # (37 + 6 - 5 - 3 - 2).
        # RE-MEASURED 2026-12-15 (Phase 3 P0 two-human dual control, 0157):
        # 38 refusing (`access.holder_registered` seated in `HUMAN_ACT_LITERALS`
        # so omitted or blank human `_actor` quarantines while explicit
        # `system_job` worker seals still fold per P-5) and 6 mixed, so the
        # contested act kinds staged on her card move 33 -> 34 (38 + 6 - 5 - 3 - 2).
        # RE-MEASURED 2026-12-16 (#3408): 39 refusing (`redirect.handoff_progress`
        # from 0127 SQL seated in `HUMAN_ACT_LITERALS` so omitted or blank/ZWSP
        # human `_actor` quarantines while explicit `system_job` worker seals
        # fold faithfully per P-5) and 6 mixed, so contested act kinds staged
        # on her card move 34 -> 35 (39 + 6 - 5 - 3 - 2).
        self.assertEqual(
            (len(HUMAN_ACT_LITERALS), len(census.MIXED_ACTOR_LITERALS),
             len(census._CARD_FREE_HUMAN_ACTS), len(MEMBER_ACT_LITERALS),
             len(READ_ACCESS_ACTS), len(kinds), len(ROW_ONLY_SEAT_ACTS)),
            (39, 6, 5, 3, 2, 35, 2), "the census moved: count it again")
        self.assertEqual([t for t, _c, _m in ROW_ONLY_SEAT_ACTS],
                         ["spine.escalation_tasks", "spine.assignment_states"])
        self._on_call(OPS)
        for literal in kinds:
            with self.subTest(literal=literal):
                mine = self._report(f"c10-{literal}")
                if literal == "redirect.handoff_progress":
                    # 0127's ENABLE ALWAYS `eh_staging_guard` refuses raw
                    # uncaptured inserts; stage OPS's real human `owner_claimed`
                    # transition through the console handoff claim route.
                    episode_id = str(
                        self._q(
                            "INSERT INTO spine.emergency_handoffs "
                            "(tenant_id, card_id) VALUES (%s, %s) "
                            "RETURNING episode_id",
                            T1, mine["card_id"],
                        )[0][0]
                    )
                    self._sign_in(OPS)
                    claimed = self.client.post(
                        f"/api/console/emergency-handoffs/{episode_id}/claim",
                        json={
                            "request_id": str(uuid.uuid4()),
                            "reason": "Fictional C10 owner claim.",
                        },
                    )
                    self.assertEqual(claimed.status_code, 200, claimed.text)
                else:
                    self._stage_act(mine["card_id"], literal,
                                    census._HUMAN_ACT_PAYLOADS.get(literal, {}),
                                    {"type": "human", "ref": OPS})
                contest = self._contest(mine)
                self.assertEqual(self._row(contest["appeal_id"])[1], OKAFOR,
                                 f"a seat's {literal} on her card did not "
                                 "make it contested")
        # Both E10.2 read-only access seals on her card do NOT contest the reader.
        for literal in sorted(READ_ACCESS_ACTS):
            with self.subTest(read_access_literal=literal):
                mine = self._report(f"c10-not-contested-{literal}")
                self._stage_act(mine["card_id"], literal,
                                census._HUMAN_ACT_PAYLOADS.get(literal, {}),
                                {"type": "human", "ref": OPS})
                contest = self._contest(mine)
                self.assertEqual(self._row(contest["appeal_id"])[1], OPS,
                                 f"a read-only {literal} seal on her card "
                                 "made the reader contested")

    def test_C11_the_seat_that_answered_an_escalation_on_her_card_through_the_stale_route(self):  # noqa: E501
        """P3, round two's D1 (the check's F1, BLOCKING): a seat's recorded
        act on her card counts WHEREVER it is recorded. The stale route's
        answer is recorded on the task row alone (`escalation_tasks.
        resolved_by`; the statespec rules `stale_resolved` internal, so
        nothing is staged on her card in the seat's name). The seat that
        answered her ride-back escalation with "the fix holds" must not
        hold, answer or take over her "The fix did not hold." Every kind of
        task the escalations open on a card. FIXTURE for the machine's half
        only: each task opened by `escalation.open_task`, the one writer the
        sweep and her second No use; the seat's half is the route. A task
        answered after she contested does not count."""
        from packages.spine import escalation
        self._on_call(OPS)
        for kind in TASK_KINDS:
            with self.subTest(kind=kind):
                mine = self._report(f"c11-{kind}")
                card = mine["card_id"]
                with self.conn.transaction(), self.conn.cursor() as cur:
                    task = escalation.open_task(cur, tenant_id=T1,
                                                card_id=card, kind=kind)
                r = self._as(OPS, "POST", f"/api/console/stale/{task}/resolve",
                             {"reason": "Fictional: checked, the fix holds."})
                self.assertEqual(r.status_code, 200, r.text)
                self.assertEqual(self._q(
                    "SELECT count(*) FROM spine.event_staging WHERE "
                    "tenant_id = %s AND card_id = %s AND "
                    "payload->'_actor'->>'ref' = %s", T1, card, OPS), [(0,)],
                    "fixture: the stale route staged an act on her card")
                aid = self._contest(mine, "The fix did not hold.")[
                    "appeal_id"]
                self.assertEqual(self._row(aid)[:2], ("routed", OKAFOR),
                                 "the seat that answered her card's "
                                 f"{kind} escalation holds her contest")
                self._refused(self._answer(OPS, aid), 403, "contested",
                              OKAFOR, False)
                self._refused(self._take(OPS, aid), 403, "contested",
                              OKAFOR, False)
                self.assertEqual(self._listed(OPS, aid)["this_seat"]["code"],
                                 "contested")
        mine = self._report("c11-after")
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[1], OPS)
        with self.conn.transaction(), self.conn.cursor() as cur:
            task = escalation.open_task(cur, tenant_id=T1,
                                        card_id=mine["card_id"],
                                        kind="card_waiting_owner_assigned")
        r = self._as(OPS, "POST", f"/api/console/stale/{task}/resolve",
                     {"reason": "Fictional: the owner has it now."})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._answer(OPS, aid).status_code, 200,
                         "a seat whose clock answer came after her appeal "
                         "was refused as contested")

    def test_C13_a_page_acknowledged_and_an_earlier_contest_taken_over_through_their_routes(self):  # noqa: E501
        """D5, said again in round two: every human act on her card counts,
        a page acknowledged on it and a take-over of an earlier contest of
        her report included; each staged on her card in the seat's name by
        its own route, and read by the actor. FIXTURE for the machine's half
        of the page only: the page written by `paging._page`, the lane's one
        writer (its arms need a breach walked to the hour); the seat's
        acknowledgment is the route."""
        from packages.spine import paging
        self._on_call(OPS)
        mine = self._report("c13-paged")
        self.assertEqual(paging._page(
            self._connection(), tenant_id=T1, subject_kind="escalation_task",
            subject_id=str(uuid.uuid4()), card_id=mine["card_id"],
            contact_ref=OPS, channel="sms", ack_minutes=15, extra={}), 1)
        [(page_id,)] = self._q("SELECT page_id::text FROM spine.pages WHERE "
                               "tenant_id = %s AND card_id = %s", T1,
                               mine["card_id"])
        r = self._as(OPS, "POST", f"/api/console/pages/{page_id}/acknowledge",
                     {})
        self.assertEqual(r.status_code, 200, r.text)
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OKAFOR),
                         "the seat that acknowledged her card's page holds "
                         "her contest")
        # a take-over of her earlier contest, through its route, is the
        # taker's only act on her card: it took the first contest over and
        # handed it back (the first is answered by the on-call, so her
        # second contest is an appeal of its own, not collapsed into it)
        mine = self._report("c13-taken")
        first = self._contest(mine, "The first look was wrong.")["appeal_id"]
        self.assertEqual(self._row(first)[1], OPS)
        self.assertEqual(self._take(DEAN, first).status_code, 200)
        self.assertEqual(self._take(OPS, first).status_code, 200)
        self.assertEqual(self._answer(OPS, first).status_code, 200)
        again = self._contest(mine, "And the second look too.")["appeal_id"]
        self.assertNotEqual(again, first)
        self.assertEqual(self._row(again)[:2], ("routed", OKAFOR))
        self._refused(self._take(DEAN, again), 403, "contested", OKAFOR,
                      False)
        self.assertEqual(self._listed(DEAN, again)["this_seat"]["code"],
                         "contested")

    def test_C12_the_seats_a_mirrored_assignment_names_on_her_card(self):
        """P3, round two's D4 (the check's F6, its mutant M02b) and D1's
        class: an assignment mirrored from the campus CMMS (0007's
        `mirrored_from_cmms`, §5.4 "where assignment lives in the campus
        CMMS, we mirror it") stages no act on her card, so the row is the
        whole record of who was given her fix, who gave it and who
        acknowledged it. Each of the three seats it names before she
        contested is contested; with all three, nobody holds it. FIXTURE:
        the row in the shape 0049 and 0122 admit for an acknowledged
        assignment (every named column with its moment), with no
        `assign.assigned` staged, as a mirror writer would leave it; no
        product writer mirrors yet."""
        self._on_call(OPS)
        mine = self._report("c12-mirrored")
        self._q("INSERT INTO spine.assignment_states (tenant_id, card_id, "
                "state, assignee_ref, assigned_by, assigned_at, ack_deadline, "
                "acknowledged_at, acknowledged_by, mirrored_from_cmms) "
                "VALUES (%s, %s, 'assignee_acknowledged', %s, %s, now(), "
                "now() + interval '30 minutes', now(), %s, true)",
                T1, mine["card_id"], OPS, OKAFOR, DEAN)
        aid = self._contest(mine, "The fix did not hold.")["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("opened", None),
                         "a seat the mirrored assignment names holds her "
                         "contest")
        self.assertEqual(
            {h: self._listed(h, aid)["this_seat"]["code"]
             for h in (OPS, OKAFOR, DEAN)},
            {OPS: "contested", OKAFOR: "contested", DEAN: "contested"})


class Question(_Campus):
    """Acceptance line 4: the question with no object, kept at its answer."""

    def test_D1_the_answer_names_its_cards_and_a_seat_with_its_own_act_on_one_is_refused(self):  # noqa: E501
        self._on_call(OPS)
        acted = self._report("d1-acted")
        self._not_campus(OPS, acted["card_id"])
        later = self._report("d1-later")
        asked = self._ask("d1-asker")
        self._not_campus(OPS, later["card_id"])   # after she asked
        aid = asked["appeal_id"]
        self.assertEqual(self._row(aid)[1], OPS)
        page, before = self._her_page(asked["receipt"]), self._written()
        for body in ({}, {"checked_cards": [str(uuid.uuid4())]},
                     {"checked_cards": [later["card_id"],
                                        later["card_id"]]}):
            with self.subTest(body=body):
                r = self._answer(OPS, aid, **body)
                self.assertEqual(r.status_code, 409, r.text)
                self.assertEqual(self._written(), before)
        r = self._answer(OPS, aid, checked_cards=[acted["card_id"]])
        self._refused(r, 403, "contested_on_a_named_card", OPS, False)
        self.assertEqual(self._written(), before)
        self.assertEqual(self._her_page(asked["receipt"]), page)
        # another seat takes it over and answers, naming the same card
        self.assertEqual(self._take(OKAFOR, aid).status_code, 200)
        r = self._answer(OKAFOR, aid, "correctly_not_covered",
                         checked_cards=[acted["card_id"], later["card_id"]])
        self.assertEqual(r.status_code, 200, r.text)
        [answered] = self._staged(aid, "appeal.answered")
        self.assertEqual(answered[0]["checked_cards"],
                         [acted["card_id"], later["card_id"]])
        self.assertEqual(answered[0]["_actor"],
                         {"type": "human", "ref": OKAFOR})

    def test_D2_none_for_that_place_and_time_and_an_act_after_she_asked(self):
        self._on_call(OPS)
        asked = self._ask("d2-none")
        r = self._answer(OPS, asked["appeal_id"], checked_cards=[])
        self.assertEqual(r.status_code, 200, r.text)
        [answered] = self._staged(asked["appeal_id"], "appeal.answered")
        self.assertEqual(answered[0]["checked_cards"], [])
        asked = self._ask("d2-after")
        after = self._report("d2-after-card")
        self._not_campus(OPS, after["card_id"])
        r = self._answer(OPS, asked["appeal_id"],
                         checked_cards=[after["card_id"]])
        self.assertEqual(r.status_code, 200,
                         "an act after she asked made the holder contested")

    def test_D3_record_expired_names_no_card_and_a_contest_of_a_report_none(
            self):
        self._on_call(OPS)
        policy = "retention/v0:appeal-holder (fictional)"
        self._q("INSERT INTO spine.retention_clocks (tenant_id, subject_ref, "
                "data_class, policy_ref, expires_at) VALUES (%s, "
                "'fictional-subject', 'notice_delivery', %s, now() + "
                "interval '1 day')", T1, policy)
        asked = self._ask("d3-expired")
        before = self._written()
        r = self._answer(OPS, asked["appeal_id"], "record_expired",
                         policy=policy, checked_cards=[])
        self.assertEqual(r.status_code, 409, r.text)
        self.assertEqual(self._written(), before)
        self.assertEqual(self._answer(OPS, asked["appeal_id"],
                                      "record_expired",
                                      policy=policy).status_code, 200)
        mine = self._report("d3-report")
        contest = self._contest(mine)
        r = self._answer(OPS, contest["appeal_id"],
                         checked_cards=[mine["card_id"]])
        self.assertEqual(r.status_code, 409, r.text)


class HolderAndTakeOver(_Campus):
    """Acceptance lines 5 and 6: only the holder answers; each refusal with
    its own honest answer, nothing written; the take-over."""

    def test_E1_each_refusal_is_its_own_and_the_take_over_is_sealed(self):
        self._on_call(DEAN)
        mine = self._report("e1-refusals")
        self._not_campus(DEAN, mine["card_id"])
        contest = self._contest(mine)
        aid = contest["appeal_id"]
        self.assertEqual(self._row(aid)[1], OKAFOR)
        page, before = self._her_page(mine["receipt"]), self._written()
        refusals = (
            (self._answer(DEAN, aid), 403, "contested", OKAFOR, False),
            (self._answer(OPS, aid), 403, "not_yours", OKAFOR, True),
            (self._take(DEAN, aid), 403, "contested", OKAFOR, False),
            (self._take(OKAFOR, aid), 409, "already_yours", OKAFOR, False))
        for r, status, code, held, may in refusals:
            with self.subTest(code=code):
                detail = self._refused(r, status, code, held, may)
                for wrong in ("session", "readable", "answered already"):
                    self.assertNotIn(wrong, detail["message"])
        for body in ({"reason": "   "}, {"reason": TAKE, "by": OPS},
                     {"reason": TAKE, "from": OKAFOR}, {}):
            with self.subTest(body=body):
                r = self._as(OPS, "POST",
                             f"/api/console/appeals/{aid}/take-over", body)
                self.assertEqual(r.status_code, 422, r.text)
        self.assertEqual(self._written(), before, "a refusal wrote")
        self.assertEqual(self._her_page(mine["receipt"]), page,
                         "her page moved on a refusal")
        # the take-over: the seat's own act, both names from the record
        r = self._take(OPS, aid)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json(), {"appeal_id": aid, "held_by": OPS,
                                    "taken_from": OKAFOR})
        self.assertEqual(self._row(aid)[:2], ("routed", OPS))
        routed = self._staged(aid, "appeal.routed")
        self.assertEqual(routed[-1][0], {
            "appeal_id": aid, "to": OPS, "from": OKAFOR, "reason": TAKE,
            "_actor": {"type": "human", "ref": OPS}})
        self.assertEqual(self._her_page(mine["receipt"]), page,
                         "a take-over of a held contest changed her page")
        self._refused(self._answer(OKAFOR, aid), 403, "not_yours", OPS, True)
        r = self._answer(OPS, aid, "should_have_been")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._row(aid), ("answered", OPS,
                                          "should_have_been", OPS))
        self.assertIn("Answered: you should have been covered",
                      self._her_page(mine["receipt"]))
        for late in (self._take(OKAFOR, aid), self._answer(OPS, aid)):
            self.assertEqual(late.status_code, 409, late.text)
            self.assertIn("answered already", late.text)

    def test_E2_the_seat_s_read_says_who_may_answer_or_take_it_over(self):
        """O7: what the answering screen (#652) will need, per seat."""
        self._on_call(DEAN)
        mine = self._report("e2-read")
        self._not_campus(DEAN, mine["card_id"])
        aid = self._contest(mine)["appeal_id"]
        seen = {h: self._listed(h, aid)["this_seat"]
                for h in (DEAN, OPS, OKAFOR)}
        self.assertEqual(
            {h: (v["may_answer"], v["may_take_over"], v["code"])
             for h, v in seen.items()},
            {DEAN: (False, False, "contested"),
             OPS: (False, True, "not_yours"),
             OKAFOR: (True, False, None)})
        from packages.spine import appeal
        self.assertEqual((seen[DEAN]["message"], seen[OPS]["message"]),
                         (appeal.CONTESTED, appeal.NOT_YOURS))

    def test_E3_the_take_over_folds_in_the_taker_s_name_and_never_the_machine_s(self):  # noqa: E501
        """R2, R3. A take-over folds as the taker's act; `appeal.routed`
        staged with no name is refused by the fold, never folded as the
        machine's; the machine's own route still folds as declared."""
        self._on_call(OPS)
        mine = self._report("e3-fold")
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._take(OKAFOR, aid).status_code, 200)
        # FIXTURE: a take-over staged with no `_actor`, as a broken writer would
        self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'appeal.routed', %s)",
                T1, mine["card_id"],
                json.dumps({"appeal_id": aid, "to": DEAN, "from": OKAFOR,
                            "reason": TAKE}))
        self.assertEqual(self._fold()["quarantined"], 1)
        self.assertEqual(self._q(
            "SELECT reason FROM spine.staging_quarantine WHERE tenant_id = %s "
            "AND staging_row->'payload'->>'to' = %s", T1, DEAN),
            [("human-act literal without its human: appeal.routed",)])
        self.assertEqual(self._q(
            "SELECT actor_type, actor_ref, payload->>'to', "
            "payload->>'from' FROM spine.events WHERE tenant_id = %s "
            "AND literal = 'appeal.routed' AND payload->>'appeal_id' = %s "
            "ORDER BY seq", T1, aid),
            [("system_job", "appeal.route", OPS, None),
             ("human", OKAFOR, OKAFOR, OPS)])

    def test_E4_any_seat_while_nobody_holds_it_is_refused_and_may_take_it(
            self):
        os.environ["SPINE_TENANT_ID"] = SOLO
        self.addCleanup(os.environ.__setitem__, "SPINE_TENANT_ID", T1)
        self._q("UPDATE spine.operators SET active = false WHERE "
                "tenant_id = %s AND handle = %s", SOLO, LONE, tenant=SOLO)
        self.addCleanup(self._q, "UPDATE spine.operators SET active = true "
                        "WHERE tenant_id = %s AND handle = %s", SOLO, LONE,
                        tenant=SOLO)
        mine = self._report("e4-unheld")
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid, SOLO)[:2], ("opened", None))
        self._q("UPDATE spine.operators SET active = true WHERE "
                "tenant_id = %s AND handle = %s", SOLO, LONE, tenant=SOLO)
        before = self._written(SOLO)
        self._refused(self._answer(LONE, aid), 403, "not_held", None, True)
        self.assertEqual(self._written(SOLO), before)
        self.assertEqual(self._take(LONE, aid).json()["taken_from"], None)
        self.assertEqual(self._staged(aid, "appeal.routed", SOLO)[-1][0],
                         {"appeal_id": aid, "to": LONE, "from": None,
                          "reason": TAKE,
                          "_actor": {"type": "human", "ref": LONE}})

    def test_E5_a_shield_seat_neither_takes_over_nor_answers_and_is_not_offered_it(self):  # noqa: E501
        """O3, round two's D3 (the check's F3): the registry places the
        shield seats outside the dispatch and approval chain, so an appeal
        is never routed to one, and neither may one take an appeal over or
        answer it. Each is refused with its own answer, writing nothing and
        leaving her page as it was, and its list does not offer the
        take-over."""
        from packages.spine import appeal
        self._on_call(OPS)
        mine = self._report("e5-shield")
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OPS))
        page, before = self._her_page(mine["receipt"]), self._written()
        for shield in SHIELDS:
            with self.subTest(shield=shield):
                for r in (self._take(shield, aid), self._answer(shield, aid)):
                    detail = self._refused(r, 403, "shield_seat", OPS, False)
                    for wrong in ("session", "readable", "answered already"):
                        self.assertNotIn(wrong, detail["message"])
        self.assertEqual(self._written(), before, "a shield seat's refusal "
                                                  "wrote")
        self.assertEqual(self._her_page(mine["receipt"]), page)
        for shield in SHIELDS:
            with self.subTest(shield=shield):
                seen = self._listed(shield, aid)["this_seat"]
                self.assertEqual(
                    (seen["may_answer"], seen["may_take_over"], seen["code"],
                     seen["message"]),
                    (False, False, "shield_seat", appeal.SHIELD_SEAT))
        self.assertEqual(self._answer(OPS, aid).status_code, 200)


class NobodyElse(_Campus):
    """Acceptance line 7: a campus one human deep."""

    def test_F1_one_human_deep_it_stays_open_until_another_seat_takes_it(self):
        os.environ["SPINE_TENANT_ID"] = SOLO
        self.addCleanup(os.environ.__setitem__, "SPINE_TENANT_ID", T1)
        mine = self._report("f1-solo")
        self._not_campus(LONE, mine["card_id"])
        contest = self._contest(mine)
        aid = contest["appeal_id"]
        self.assertEqual((contest["words"], self._row(aid, SOLO)[:2]),
                         (UNHELD, ("opened", None)))
        self.assertEqual(self._staged(aid, "appeal.routed", SOLO), [])
        page = self._her_page(mine["receipt"])
        self.assertIn(UNHELD, page)
        self.assertNotIn(HELD, page)
        listed = self._listed(LONE, aid)
        self.assertEqual((listed["held_by"], listed["this_seat"]["code"],
                          listed["this_seat"]["may_take_over"]),
                         (None, "contested", False))
        before = self._written(SOLO)
        self._refused(self._answer(LONE, aid), 403, "contested", None, False)
        self._refused(self._take(LONE, aid), 403, "contested", None, False)
        self.assertEqual(self._written(SOLO), before)
        self.assertEqual(self._her_page(mine["receipt"]), page)
        # the campus seats a second human; the first seat she does not
        # contest takes it (FIXTURE: the seat's row, as journey 2's)
        self._q("INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s, %s, 'Solo Relief', "
                "crypt(%s, gen_salt('bf')))", SOLO, LATER, PW, tenant=SOLO)
        self.assertTrue(self._listed(LATER, aid)["this_seat"]["may_take_over"])
        self.assertEqual(self._take(LATER, aid).status_code, 200)
        self.assertIn(HELD, self._her_page(mine["receipt"]))
        self.assertEqual(self._answer(LATER, aid).status_code, 200)
        self.assertIn("Answered: you were covered",
                      self._her_page(mine["receipt"]))

    def test_F2_every_ordinary_seat_contested_it_stays_open_listed_and_its_clock_runs(self):  # noqa: E501
        """P4, round two's D3: on the seed campus every ordinary seat is
        one she contests, so the only seats left are the shield seats, and
        they neither take it over nor answer. Her appeal stays open, no
        route is sealed, her page says only that she contested, it is
        listed for every seat, and #634's clock runs and escalates it, held
        by nobody. FIXTURE for two of the three acts: `notice.approved`
        staged as `notify/compose.py::record_approval` stages it (B1's)."""
        from packages.spine import worker
        self._on_call(OPS)
        mine = self._report("f2-all-contested")
        self._not_campus(OPS, mine["card_id"])
        for seat in (OKAFOR, DEAN):
            self._stage_act(mine["card_id"], "notice.approved",
                            {"notice_id": str(uuid.uuid4())},
                            {"type": "human", "ref": seat})
        contest = self._contest(mine)
        aid = contest["appeal_id"]
        self.assertEqual((contest["words"], self._row(aid)[:2]),
                         (UNHELD, ("opened", None)))
        self.assertEqual(self._staged(aid, "appeal.routed"), [])
        seen = {}
        for seat in (OPS, OKAFOR, DEAN) + SHIELDS:
            listed = self._listed(seat, aid)
            self.assertIsNotNone(listed, f"not listed for {seat}")
            seen[seat] = (listed["held_by"], listed["this_seat"]["code"],
                          listed["this_seat"]["may_take_over"])
        self.assertEqual(seen, {
            OPS: (None, "contested", False), OKAFOR: (None, "contested",
                                                      False),
            DEAN: (None, "contested", False),
            SHIELDS[0]: (None, "shield_seat", False),
            SHIELDS[1]: (None, "shield_seat", False)})
        before = self._written()
        for r in (self._take(SHIELDS[0], aid), self._answer(SHIELDS[0], aid)):
            self._refused(r, 403, "shield_seat", None, False)
        self.assertEqual(self._written(), before)
        self.assertIn(UNHELD, self._her_page(mine["receipt"]))
        self.assertNotIn(HELD, self._her_page(mine["receipt"]))
        # her clock runs out (its start moved earlier: the one direction
        # 0142's guard allows) and the worker's beat escalates it
        self._q("UPDATE spine.appeal_clocks SET started_at = started_at - "
                "interval '300 minutes' WHERE tenant_id = %s AND "
                "appeal_id = %s", T1, aid)
        worker.beat(self.conn, tenant_id=T1, adapter=FakeWire(),
                    window_at=lambda now: "after_hours")
        [(escalated,)] = self._q(
            "SELECT escalated_at FROM spine.appeal_clocks WHERE "
            "tenant_id = %s AND appeal_id = %s", T1, aid)
        self.assertIsNotNone(escalated, "her clock did not escalate")
        r = self._as(OKAFOR, "GET", "/api/console/stale")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual([t["held_by"] for t in r.json()["tasks"]
                          if t.get("appeal_id") == aid], [None])


class Races(_Campus):
    """Acceptance line 8: retries, two seats at once, an answer racing a
    take-over, a process stopped between writes. Each state is held open by
    a lock or an uncommitted transaction, never by the machine's speed."""

    def _held_by(self, holder, tag):
        self._on_call(holder)
        mine = self._report(tag)
        return mine, self._contest(mine)["appeal_id"]

    def test_G1_a_retry_after_a_lost_reply_seals_once(self):
        mine, aid = self._held_by(OPS, "g1-retry")
        self.assertEqual(self._take(OKAFOR, aid).status_code, 200)
        again = self._take(OKAFOR, aid)
        self.assertEqual(again.status_code, 409, again.text)
        self.assertEqual(len([p for (p,) in self._staged(aid, "appeal.routed")
                              if p["_actor"]["type"] == "human"]), 1)
        self.assertEqual(self._answer(OKAFOR, aid).status_code, 200)
        again = self._answer(OKAFOR, aid)
        self.assertEqual(again.status_code, 409, again.text)
        self.assertEqual(len(self._staged(aid, "appeal.answered")), 1)

    def _gate_the_first(self):
        """FIXTURE: the first act to reach the appeal's lock read
        (`appeal._locked`, after its transaction has begun) waits there
        until released; every later one goes straight on. Returns
        (arrived, release). It holds the ORDER of arrival, never a speed."""
        from packages.spine import appeal
        real, arrivals = appeal._locked, itertools.count()
        arrived, release = threading.Event(), threading.Event()

        def gated(cur, tenant_id, appeal_id):
            if next(arrivals) == 0:
                arrived.set()
                release.wait(BOUND)
            return real(cur, tenant_id, appeal_id)
        self.enterContext(mock.patch.object(appeal, "_locked", gated))
        return arrived, release

    def _two_at_once(self, aid, first, second, *, first_locks_first):
        """`first` and `second` (each a request in its own thread): `first`
        BEGINS its transaction before `second` does, by construction, and
        which of them reaches the appeal's row lock first is
        `first_locks_first`. The row is held by a lock of the test's own
        until both wait on it (counted in `pg_stat_activity`); a row lock's
        waiters are granted it in the order they queued. Returns both
        responses."""
        lock = self._connection(autocommit=False)
        lock.execute("SELECT 1 FROM spine.appeals WHERE tenant_id = %s "
                     "AND appeal_id = %s FOR UPDATE", (T1, aid))
        if first_locks_first:
            t1, b1 = _run(first)
            _waiters(self.conn, 1)
            t2, b2 = _run(second)
            _waiters(self.conn, 2)
        else:
            arrived, release = self._gate_the_first()
            t1, b1 = _run(first)
            self.assertTrue(arrived.wait(BOUND), "fixture: never began")
            t2, b2 = _run(second)
            _waiters(self.conn, 1)
            release.set()
            _waiters(self.conn, 2)
        lock.commit()
        return _result(self, t1, b1), _result(self, t2, b2)

    def _sealed_order(self, aid):
        """The appeal's routes and answer as the export will seal them:
        staged in the fold's order (`created_at, staging_seq`), and then,
        folded, in the chain's `seq`. Both must read the same."""
        story = "literal, payload->>'from', payload->>'to', {actor}"
        staged = self._q(
            "SELECT " + story.format(actor="payload->'_actor'->>'ref'")
            + " FROM spine.event_staging WHERE tenant_id = %s AND literal IN "
            "('appeal.routed', 'appeal.answered') AND payload->>'appeal_id' "
            "= %s ORDER BY created_at, staging_seq", T1, aid)
        self._fold()
        sealed = self._q(
            "SELECT " + story.format(actor="actor_ref")
            + " FROM spine.events WHERE tenant_id = %s AND literal IN "
            "('appeal.routed', 'appeal.answered') AND payload->>'appeal_id' "
            "= %s ORDER BY seq", T1, aid)
        self.assertEqual(staged, sealed, "the fold sealed another order")
        return sealed

    def _request(self, kind, handle, aid):
        client = _client()
        self.addCleanup(client.close)
        body = ({"reason": f"Fictional: {handle} has it."} if kind == "take"
                else {"outcome": "covered", "reason": REASON})
        path = "take-over" if kind == "take" else "answer"

        def request():
            r = client.post("/api/console/session/login",
                            json={"handle": handle, "password": PW})
            self.assertEqual(r.status_code, 200, r.text)
            return client.post(f"/api/console/appeals/{aid}/{path}",
                               json=body)
        return request

    def test_G2_two_seats_taking_at_once_are_sealed_in_the_order_they_took_the_lock(self):  # noqa: E501
        """O5, R5, round two's D2 (the check's F2). Two take-overs at once:
        one holder, each act true, AND the sealed order of the appeal's acts
        is the order in which they took its lock, whichever transaction
        began first, so the export never shows a take-over from a seat that
        did not yet hold. Held by construction in both orders: the first to
        begin is the first to the lock; and the check's case, A (ops-lead)
        begins first and B (dean-rivera) reaches the lock first."""
        for first_locks_first in (True, False):
            with self.subTest(first_locks_first=first_locks_first):
                mine, aid = self._held_by(OKAFOR, f"g2-{first_locks_first}")
                ra, rb = self._two_at_once(
                    aid, self._request("take", OPS, aid),
                    self._request("take", DEAN, aid),
                    first_locks_first=first_locks_first)
                self.assertEqual((ra.status_code, rb.status_code),
                                 (200, 200), ra.text + rb.text)
                one, two = (OPS, DEAN) if first_locks_first else (DEAN, OPS)
                self.assertEqual(
                    {ra.json()["held_by"]: ra.json()["taken_from"],
                     rb.json()["held_by"]: rb.json()["taken_from"]},
                    {one: OKAFOR, two: one})
                self.assertEqual(self._sealed_order(aid), [
                    ("appeal.routed", None, OKAFOR, "appeal.route"),
                    ("appeal.routed", OKAFOR, one, one),
                    ("appeal.routed", one, two, two)],
                    "the sealed order is not the order of the lock")
                self.assertEqual(self._row(aid)[1], two,
                                 "two holders, or the wrong one")

    def test_G2b_an_answer_begun_before_its_seat_s_take_over_is_sealed_after_it(self):  # noqa: E501
        """Round two's D2: the answer is ordered by the lock too. A seat's
        answer begins first and waits; the same seat's take-over reaches
        the lock first and makes the appeal its own; the answer then holds
        it and is sealed. The chain reads route, take-over, answer, never an
        answer that follows a route to another seat."""
        mine, aid = self._held_by(OKAFOR, "g2b-answer-begun-first")
        answered, taken = self._two_at_once(
            aid, self._request("answer", OPS, aid),
            self._request("take", OPS, aid), first_locks_first=False)
        self.assertEqual((taken.status_code, answered.status_code),
                         (200, 200), taken.text + answered.text)
        self.assertEqual(self._sealed_order(aid), [
            ("appeal.routed", None, OKAFOR, "appeal.route"),
            ("appeal.routed", OKAFOR, OPS, OPS),
            ("appeal.answered", None, None, OPS)],
            "an answer is sealed before the take-over that made it the "
            "holder's")
        self.assertEqual(self._row(aid), ("answered", OPS, "covered", OPS))

    def test_G3_an_answer_racing_a_take_over_is_settled_by_the_lock(self):
        from packages.spine import appeal
        seat = self._connection()
        # the take-over first, uncommitted: the holder's answer waits, then
        # is refused as no longer the holder's, and writes nothing
        mine, aid = self._held_by(OPS, "g3-take-first")
        other = _client()
        self.addCleanup(other.close)

        def answer(client, handle):
            client.post("/api/console/session/login",
                        json={"handle": handle, "password": PW})
            return client.post(f"/api/console/appeals/{aid}/answer",
                               json={"outcome": "covered", "reason": REASON})
        with seat.transaction():
            appeal.take_over_appeal(seat, tenant_id=T1, appeal_id=aid,
                                    by=OKAFOR, reason=TAKE)
            t, box = _run(lambda: answer(other, OPS))
            _waiters(self.conn, 1)
        r = _result(self, t, box)
        self._refused(r, 403, "not_yours", OKAFOR, True)
        self.assertEqual(self._staged(aid, "appeal.answered"), [])
        self.assertEqual(self._row(aid)[:2], ("routed", OKAFOR))
        # the answer first, uncommitted: the take-over waits, then is
        # refused as answered already
        mine, aid = self._held_by(OPS, "g3-answer-first")
        with seat.transaction():
            appeal.answer_appeal(seat, tenant_id=T1, appeal_id=aid, by=OPS,
                                 outcome="covered", reason=REASON)
            t, box = _run(lambda: self._take_with(other, OKAFOR, aid))
            _waiters(self.conn, 1)
        r = _result(self, t, box)
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("answered already", r.text)
        self.assertEqual([p["_actor"]["type"] for (p,) in
                          self._staged(aid, "appeal.routed")], ["system_job"])

    def _take_with(self, client, handle, aid):
        client.post("/api/console/session/login",
                    json={"handle": handle, "password": PW})
        return client.post(f"/api/console/appeals/{aid}/take-over",
                           json={"reason": TAKE})

    def test_G5_an_act_begun_before_her_contest_and_committed_after_it_is_counted_at_the_answer(self):  # noqa: E501
        """D5 (round one's decision 4, said again), the check's F4 and its
        M12: a seat's act whose transaction began before her contest and
        committed after it is not seen when her contest is routed, so that
        seat can hold it; it IS counted at the answer. The holder is refused
        its answer AND its take-over as contested, the same cause its list
        reads (round two: the take-over had said "already yours"), writing
        nothing; another seat takes it over and answers. Held by an open
        transaction of the test's own, never by speed. FIXTURE for the act:
        `notice.approved` staged as `record_approval` stages it."""
        self._on_call(OPS)
        mine = self._report("g5-late-act")
        act = self._connection(autocommit=False)
        act.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, 'notice.approved', %s)",
            (T1, mine["card_id"], json.dumps({
                "notice_id": str(uuid.uuid4()),
                "_actor": {"type": "human", "ref": OPS}})))
        aid = self._contest(mine)["appeal_id"]   # the act is still open
        act.commit()
        self.assertEqual(self._row(aid)[:2], ("routed", OPS),
                         "fixture: routing saw the uncommitted act")
        page, before = self._her_page(mine["receipt"]), self._written()
        self._refused(self._answer(OPS, aid), 403, "contested", OPS, False)
        self._refused(self._take(OPS, aid), 403, "contested", OPS, False)
        self.assertEqual(self._written(), before)
        self.assertEqual(self._her_page(mine["receipt"]), page)
        seen = self._listed(OPS, aid)["this_seat"]
        self.assertEqual((seen["code"], seen["may_take_over"]),
                         ("contested", False))
        self.assertEqual(self._take(OKAFOR, aid).json()["taken_from"], OPS)
        self.assertEqual(self._answer(OKAFOR, aid).status_code, 200)

    def _deadlocks(self):
        """The database's own count of deadlocks it broke (each request's
        connection reports its count when it closes)."""
        self._q("SELECT pg_stat_clear_snapshot()")
        return self._q("SELECT deadlocks FROM pg_stat_database "
                       "WHERE datname = current_database()")[0][0]

    def _busy(self, r, code="card_busy"):
        """A seat told the card is busy past the bound (issue #814, migration
        0169): 503 `card_busy`, retry safe with `Retry-After`, and never who
        holds it (nothing was read yet)."""
        from packages.spine import appeal
        self.assertEqual(r.status_code, 503, r.text)
        self.assertEqual(r.json()["detail"]["code"], code, r.text)
        for untrue in ("report this appeal concerns", "being written"):
            self.assertNotIn(untrue, r.text)
        self.assertEqual(r.json()["detail"], {
            "code": code, "message": appeal.CARD_HELD})
        self.assertEqual(r.headers.get("retry-after"),
                         str(int(appeal.SETTLE_SECONDS)))

    def test_L1_an_act_begun_before_her_contest_is_on_her_card_before_its_seat_answers(self):  # noqa: E501
        """Issue #814 / migration 0169 per-card fence + `clock_timestamp()`:
        (a) a pre-open uncommitted `notice.approved` staged WITHOUT holding
            `spine.cards` (`free`) holds `appeal.card_fence`: both `answer` and
            `take-over` refuse `503 card_busy` (writing nothing, page
            unchanged), and on commit `OPS` is `403 contested` while `OKAFOR`
            takes over and answers;
        (b) an open tx begun before `open_appeal` that touches NOTHING until
            after `answer` does NOT block `OPS` (`200 OK`), and when it later
            stages `notice.approved`, 0169's `clock_timestamp()` dates it
            strictly AFTER `appeal.opened` and `appeal.answered`."""
        self._on_call(OPS)
        # Half (a): pre-open uncommitted `free` writer holds `appeal.card_fence`
        mine = self._report("l1-staged-before")
        act = self._connection(autocommit=False)
        act.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, 'notice.approved', %s)",
            (T1, mine["card_id"], json.dumps({
                "notice_id": str(uuid.uuid4()),
                "_actor": {"type": "human", "ref": OPS}})))
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OPS))
        page, before = self._her_page(mine["receipt"]), self._written()
        self._busy(self._answer(OPS, aid), "card_busy")
        self._busy(self._take(OKAFOR, aid), "card_busy")
        self.assertEqual(self._written(), before, "a busy refusal wrote")
        self.assertEqual(self._her_page(mine["receipt"]), page)
        act.commit()
        self._refused(self._answer(OPS, aid), 403, "contested", OPS, False)
        self.assertEqual(self._take(OKAFOR, aid).status_code, 200)
        self.assertEqual(self._answer(OKAFOR, aid).status_code, 200)
        self.assertEqual(self._row(aid), ("answered", OKAFOR, "covered",
                                          OKAFOR))

        # Half (b): open tx begun before open_appeal touching nothing until
        # after answer never blocks OPS and is dated AFTER opened & answered.
        mine2 = self._report("l1-idle-tx-late-write")
        late = self._connection(autocommit=False)
        late.execute("SELECT now()")
        aid2 = self._contest(mine2)["appeal_id"]
        self.assertEqual(self._row(aid2)[:2], ("routed", OPS))
        self.assertEqual(self._answer(OPS, aid2).status_code, 200)
        late.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, 'notice.approved', %s)",
            (T1, mine2["card_id"], json.dumps({
                "notice_id": str(uuid.uuid4()),
                "_actor": {"type": "human", "ref": OPS}})))
        late.commit()
        [(after_both,)] = self._q(
            "SELECT s.created_at > o.created_at "
            "AND s.created_at > ans.created_at "
            "FROM spine.event_staging s, spine.event_staging o, "
            "spine.event_staging ans "
            "WHERE s.tenant_id = %s AND s.card_id = %s "
            "AND s.literal = 'notice.approved' "
            "AND o.tenant_id = %s AND o.literal = 'appeal.opened' "
            "AND o.payload->>'appeal_id' = %s "
            "AND ans.tenant_id = %s AND ans.literal = 'appeal.answered' "
            "AND ans.payload->>'appeal_id' = %s",
            T1, mine2["card_id"], T1, aid2, T1, aid2)
        self.assertTrue(after_both,
                        "late write from pre-open tx was backdated before "
                        "appeal.opened or appeal.answered")

    def test_L7_her_card_held_past_the_bound_is_told_as_the_card_and_writes_nothing(self):  # noqa: E501
        """Round four's E5: the refusal is true of its cause in every case.
        Here no transaction older than her contest is in flight, so the
        wait settles at once; her card's row is held (FOR NO KEY UPDATE, by
        a transaction of the test's own that began after her contest) past
        the seat's bound, so the answer is refused as the card held:
        `card_busy`, its own sentence, nothing written; once released, the
        holder answers."""
        self._on_call(OPS)
        mine = self._report("l7-held")
        aid = self._contest(mine)["appeal_id"]
        held = self._connection(autocommit=False)
        held.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s AND "
                     "card_id = %s FOR NO KEY UPDATE",
                     (T1, mine["card_id"]))
        before = self._written()
        self._busy(self._answer(OPS, aid), "card_busy")
        self.assertEqual(self._written(), before)
        held.commit()
        self.assertEqual(self._answer(OPS, aid).status_code, 200)

    def test_L4_the_answer_and_an_act_on_her_card_wait_in_one_order_and_never_deadlock(self):  # noqa: E501
        """Round three's D1, THE LOCK ORDER: an answer or a take-over takes
        her card's row FOR SHARE, then the appeal's row FOR UPDATE; every
        act on a card takes the card's row (FOR UPDATE, FOR NO KEY UPDATE or
        an UPDATE) and never an appeal's row after it, so the two only ever
        wait one for the other. Both orders: an act holding her card first
        (the answer waits on the card, then answers); the answer holding
        her card first (the seat's close of her report waits, then
        closes). Each held by a lock or the gate on the appeal's lock read,
        never by speed; the database's deadlock count does not move."""
        deadlocks = self._deadlocks()
        mine, aid = self._held_by(OPS, "l4-act-first")
        act = self._connection(autocommit=False)
        act.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s AND "
                    "card_id = %s FOR NO KEY UPDATE", (T1, mine["card_id"]))
        t, box = _run(self._request("answer", OPS, aid))
        _waiters(self.conn, 1)
        act.commit()
        self.assertEqual(_result(self, t, box).status_code, 200)
        mine, aid = self._held_by(OPS, "l4-answer-first")
        arrived, release = self._gate_the_first()
        t, box = _run(self._request("answer", OPS, aid))
        self.assertTrue(arrived.wait(BOUND), "fixture: never reached")
        closer = _client()
        self.addCleanup(closer.close)
        r = closer.post("/api/console/session/login",
                        json={"handle": DEAN, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        tc, bc = _run(lambda: closer.post(
            f"/api/console/cards/{mine['card_id']}/not-campus",
            json={"reason": "Fictional: the lights are the city's."}))
        _waiters(self.conn, 1)
        release.set()
        self.assertEqual(_result(self, t, box).status_code, 200)
        closed = _result(self, tc, bc)
        self.assertEqual(closed.status_code, 200, closed.text)
        self.assertEqual(self._deadlocks(), deadlocks)

    def _during_her_contest(self, mine, *, holds_card):
        """FIXTURE: her contest's transaction completes its post-lock routing
        read (`appeal._route` samples `opened_at = clock_timestamp()`), then
        pauses before staging `appeal.opened`; meanwhile the test's own
        transaction stages an act of ops-lead's on her card, so the act is
        dated AFTER her contest's `opened_at` (`clock_timestamp()`) yet staged
        BEFORE her contest's `appeal.opened` row; then her contest resumes and
        commits. The act stays open; it holds her card's row from before it
        stages to its commit when `holds_card`, as the statespec engine's
        writers do. Returns (the act's open connection, her appeal)."""
        from packages.spine import appeal
        real, paused, go = appeal._route, threading.Event(), threading.Event()

        def route(*args, **kwargs):
            res = real(*args, **kwargs)
            paused.set()
            go.wait(BOUND)
            return res
        with mock.patch.object(appeal, "_route", route):
            t, box = _run(lambda: self._contest(mine))
            self.assertTrue(paused.wait(BOUND), "fixture: never routed")
            act = self._connection(autocommit=False)
            if holds_card:
                act.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                            "AND card_id = %s FOR NO KEY UPDATE",
                            (T1, mine["card_id"]))
            act.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'notice.approved', %s)",
                (T1, mine["card_id"], json.dumps({
                    "notice_id": str(uuid.uuid4()),
                    "_actor": {"type": "human", "ref": OPS}})))
            go.set()
            aid = _result(self, t, box)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OPS),
                         "fixture: routing saw the open act")
        return act, aid

    def _act_dated_after_but_staged_before(self, card, aid):
        [(after, before)] = self._q(
            "SELECT s.created_at > a.created_at, "
            "s.staging_seq < o.staging_seq "
            "FROM spine.event_staging s, spine.appeals a, "
            "spine.event_staging o WHERE s.tenant_id = %s AND s.card_id = %s "
            "AND s.literal = 'notice.approved' AND a.appeal_id = %s "
            "AND o.literal = 'appeal.opened' AND o.payload->>'appeal_id' = %s",
            T1, card, aid, aid)
        self.assertEqual((after, before), (True, True), "fixture: the act "
                         "is not dated after and staged before her contest")

    def _sealed_after_her_contest(self, card, aid):
        """The chain a stranger reads, folded now: the act after her
        contest's opening, as its recorded moment says."""
        self._fold()
        [(after,)] = self._q(
            "SELECT a.seq > o.seq FROM spine.events a, spine.events o "
            "WHERE a.tenant_id = %s AND a.card_id = %s "
            "AND a.literal = 'notice.approved' AND o.tenant_id = %s "
            "AND o.literal = 'appeal.opened' AND o.payload->>'appeal_id' = %s",
            T1, card, T1, aid)
        self.assertTrue(after, "the chain seals the act before her contest")

    def test_L2_an_act_begun_during_her_contest_holding_her_card_is_after_it_and_its_seat_answers(self):  # noqa: E501
        """Round four's E1 and E3 (the reviewer's K10, the class). "Before
        her appeal opened" is what the sealed record shows: the recorded
        moment, then the sequence only to break a tie between equal
        moments, the fold's own order (`store/fold.py`: `ORDER BY
        created_at, staging_seq`). This act's transaction began during her
        contest's own transaction, so the record dates it after her
        contest, even though its row was staged before her contest's row:
        its seat is not contested. Its writer holds her card's row until
        it commits, so the holder's answer waits on her card for it, then
        answers; the sealed chain puts the act after her contest.
        (Round three's D2: ~~refused as contested~~.)"""
        self._on_call(OPS)
        mine = self._report("l2-during")
        act, aid = self._during_her_contest(mine, holds_card=True)
        t, box = _run(self._request("answer", OPS, aid))
        _waiters(self.conn, 1)
        act.commit()
        self._act_dated_after_but_staged_before(mine["card_id"], aid)
        r = _result(self, t, box)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._row(aid), ("answered", OPS, "covered", OPS))
        self._sealed_after_her_contest(mine["card_id"], aid)

    def test_L3_an_act_begun_during_her_contest_not_holding_her_card_is_after_it_and_its_seat_answers(self):  # noqa: E501
        """Round four's E3 + issue #814 (migration 0169): As L2, even when the
        act's writer does not lock `spine.cards` (`free`), migration 0169's
        `appeal_card_act_fence` holds the shared per-card fence until `act`
        commits, so the holder's answer waits on the fence (`Lock`), then
        answers once `act` commits. By the record the act is dated by
        `clock_timestamp()` after her contest began, so its seat is not
        contested and the sealed chain puts the act after her contest."""
        self._on_call(OPS)
        mine = self._report("l3-during")
        act, aid = self._during_her_contest(mine, holds_card=False)
        t, box = _run(self._request("answer", OPS, aid))
        _waiters(self.conn, 1)
        act.commit()
        self._act_dated_after_but_staged_before(mine["card_id"], aid)
        r = _result(self, t, box)
        self.assertEqual(r.status_code, 200, r.text)
        self._sealed_after_her_contest(mine["card_id"], aid)

    def test_L5_a_clock_answered_on_her_card_dated_ahead_of_the_clock_still_counts(self):  # noqa: E501
        """Round three's D2 for the acts recorded on a row alone: only a
        moment exists there, so a moment no honest clock could have written
        yet (ahead of the database's clock when read) counts as before her
        appeal: the clock alone never frees a seat. ops-lead answers her
        card's clock through the stale route; the row is then dated a day
        ahead (FIXTURE: as a clock that ran ahead leaves it). She contests:
        her contest is routed past ops-lead, whose take-over is refused."""
        from packages.spine import escalation
        self._on_call(OPS)
        mine = self._report("l5-ahead")
        with self.conn.transaction(), self.conn.cursor() as cur:
            task = escalation.open_task(cur, tenant_id=T1,
                                        card_id=mine["card_id"],
                                        kind="card_waiting_owner_assigned")
        r = self._as(OPS, "POST", f"/api/console/stale/{task}/resolve",
                     {"reason": "Fictional: the owner has it."})
        self.assertEqual(r.status_code, 200, r.text)
        self._q("UPDATE spine.escalation_tasks SET resolved_at = "
                "resolved_at + interval '1 day' WHERE tenant_id = %s AND "
                "task_id = %s", T1, task)
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OKAFOR))
        self._refused(self._take(OPS, aid), 403, "contested", OKAFOR, False)

    # (issue #813, Founder Ruling B4: ~~@unittest.expectedFailure~~ and the
    # mark's two lines below removed: `open_appeal` seals
    # `contested_row_acts_at_open` on `appeal.opened`, so `ops-lead` stays
    # contested even if `resolved_at` is later dated after her contest opened)
    def test_L6_a_clock_answer_dated_ahead_whose_moment_has_passed_frees_its_seat(self):  # noqa: E501
        """Cured under Founder Ruling B4 (`#813`). A row-only act carries only
        its moment, and no sequence of the record's own. ops-lead answers her
        card's clock before she contests; `open_appeal` sees ops-lead contested
        and seals `contested_row_acts_at_open` on `appeal.opened`. Even if the
        row's moment, written by a clock that ran ahead, falls after her
        contest opened and the clock has since passed it (FIXTURE: the row
        re-dated just after her contest), ops-lead stays contested and is
        refused.
        """
        from packages.spine import escalation
        self._on_call(OPS)
        mine = self._report("l6-passed")
        with self.conn.transaction(), self.conn.cursor() as cur:
            task = escalation.open_task(cur, tenant_id=T1,
                                        card_id=mine["card_id"],
                                        kind="card_waiting_owner_assigned")
        r = self._as(OPS, "POST", f"/api/console/stale/{task}/resolve",
                     {"reason": "Fictional: the owner has it."})
        self.assertEqual(r.status_code, 200, r.text)
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[1], OKAFOR)
        self._q("UPDATE spine.escalation_tasks SET resolved_at = (SELECT "
                "created_at FROM spine.appeals WHERE appeal_id = %s) + "
                "interval '1 microsecond' WHERE tenant_id = %s AND "
                "task_id = %s", aid, T1, task)
        self._refused(self._take(OPS, aid), 403, "contested", OKAFOR, False)

    def test_G4_a_process_stopped_between_its_writes_leaves_neither_half(self):
        """R1. The write that moves the holder and the seal are one
        transaction: a failure injected between them (the seal's write
        raising after the row's UPDATE) leaves the row as it was and no
        staged act, for a take-over and for an answer alike."""
        from packages.spine import appeal
        seat = self._connection()
        mine, aid = self._held_by(OPS, "g4-stopped")
        before = self._written()
        # (round two's D2: ~~`_stage`~~ the take-over and the answer stage
        # through `_stage_under_the_lock`, so the stop is injected there)
        stopped = mock.patch.object(appeal, "_stage_under_the_lock",
                                    side_effect=RuntimeError("stopped"))
        for act in (lambda: appeal.take_over_appeal(
                        seat, tenant_id=T1, appeal_id=aid, by=OKAFOR,
                        reason=TAKE),
                    lambda: appeal.answer_appeal(
                        seat, tenant_id=T1, appeal_id=aid, by=OPS,
                        outcome="covered", reason=REASON)):
            with stopped, self.assertRaises(RuntimeError):
                act()
            self.assertEqual(self._written(), before,
                             "half an act was left in the record")


#: a fourth fictional campus, two humans deep: its on-call contact and one
#: campus-wide on-call seat (the registry's role), nobody else
DUO = "00000000-0000-4000-8000-000000006512"
DUO_A, DUO_B = "duo-desk", "duo-relief"

#: THE ORDERS (round four's class; `ORDERS.md` of the unit): every cell of
#: (a) the act's transaction began before or after her contest's;
#: (b) its row was staged before or after her `appeal.opened` row;
#: (c) it committed before her contest was routed, between routing and the
#:     answer, or after the answer was attempted;
#: (d) its writer holds her card's row until it commits, or does not;
#: (e) one seat on the campus, or two.
#: A row staged after her `appeal.opened` cannot commit before her contest
#: routes (her contest routes before it stages its row), so (b) after with
#: (c) before routing is not built: 8 of the 48 cells.
ORDER_CELLS = [
    (a, b, c, d, e)
    for a in ("before", "after") for b in ("before", "after")
    for c in ("before_routing", "between", "after_answer")
    for d in ("holds", "free") for e in (1, 2)
    if not (b == "after" and c == "before_routing")]


class Orders(_Campus):
    """Round four's class, as one parameterized test: for every cell the
    sealed record's order (the act before or after her contest), who is
    therefore contested, what routing does, what the answer and the
    take-over do, and whether anyone is left able to answer her, all
    agreeing with the record's order. Each order is held by construction:
    her contest's transaction is held at the campus's appeal lock (as
    another contest's opening holds it), the act is a transaction of the
    test's own (`notice.approved` staged in the seat's name as
    `record_approval` stages it, holding her card's row FOR NO KEY UPDATE
    when its writer holds it), and the answer's waits are observed (its
    poll of the wait, or a lock wait), never timed."""

    _request = Races._request

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.conn.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, 'appeal-duo', 'Appeal Duo College', "
            "true)", (DUO,))
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (DUO,))
        for handle, name in ((DUO_A, "Duo Desk"), (DUO_B, "Duo Relief")):
            cls.conn.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s, %s, %s, "
                "crypt(%s, gen_salt('bf')))", (DUO, handle, name, PW))
        cls.conn.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                         "contact_ref) VALUES (%s, %s)", (DUO, DUO_A))
        cls.conn.execute(
            "INSERT INTO spine.operator_roles (tenant_id, handle, role, "
            "granted_by) VALUES (%s, %s, 'on_call', 'fixture')",
            (DUO, DUO_B))
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (T1,))

    def _cell(self, a, b, c, d, e):
        from packages.spine import appeal
        campus, seat, other = ((SOLO, LONE, None) if e == 1
                               else (DUO, DUO_A, DUO_B))
        os.environ["SPINE_TENANT_ID"] = campus
        # Post-lock `opened_at = clock_timestamp()` in `open_appeal` plus
        # migration 0169's `clock_timestamp()` at INSERT time makes staging
        # order (`b == "before"`) decisive regardless of tx-start order `a`.
        before = (b == "before")
        tag = f"o-{a[0]}{b[0]}{c[:3]}{d[0]}{e}-{uuid.uuid4().hex[:6]}"
        mine = self._report(tag)
        card = mine["card_id"]

        def conn():
            k = self._connection(autocommit=False)
            k.execute("SELECT set_config('app.tenant_id', %s, false)",
                      (campus,))
            k.commit()
            return k
        gate = conn()
        gate.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",
                     (f"{campus}:appeal",))
        act = conn()

        def act_begins():
            act.execute("SELECT now()")

        def act_stages():
            if d == "holds":
                act.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                            "AND card_id = %s FOR NO KEY UPDATE",
                            (campus, card))
            act.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'notice.approved', %s)",
                (campus, card, json.dumps({
                    "notice_id": str(uuid.uuid4()),
                    "_actor": {"type": "human", "ref": seat}})))
        if a == "before":
            act_begins()
        her = _client()
        self.addCleanup(her.close)
        th, bh = _run(lambda: her.post("/api/reports", json={
            "content_text": f"Nobody told me, {tag}.",
            "appeal": {"receipt": mine["receipt"]}}))
        _waiters(self.conn, 1)            # her contest has begun, waiting
        if a == "after":
            act_begins()
        if b == "before":
            act_stages()
        if b == "before" and c == "before_routing":
            act.commit()
        gate.commit()                     # her contest routes and commits
        contest = _result(self, th, bh)
        self.assertEqual(contest.status_code, 200, contest.text)
        aid = contest.json()["appeal_id"]
        if b == "after":
            act_stages()
        routed = self._row(aid, campus)[:2]
        if c == "between":
            act.commit()
        tx, bx = _run(self._request("answer", seat, aid))
        if c == "after_answer":
            # Migration 0169's `appeal_card_act_fence` holds the shared
            # per-card fence even when `d == "free"`, so `answer` always waits
            # on `Lock` (`cards FOR SHARE` or `appeal.card_fence`) until commit.
            deadline = time.monotonic() + BOUND
            while tx.is_alive() and \
                    self.conn.execute(
                        "SELECT count(*) FROM pg_stat_activity WHERE "
                        "wait_event_type = 'Lock' AND pid <> "
                        "pg_backend_pid()").fetchone()[0] < 1:
                self.assertLess(time.monotonic(), deadline,
                                "fixture: the answer neither ended nor "
                                "waited on Lock")
                time.sleep(0.02)
            act.commit()
        answered = _result(self, tx, bx)
        # what the record says, read as the change reads it
        [(rec_before,)] = self._q(
            "SELECT (s.created_at, s.staging_seq) < (o.created_at, "
            "o.staging_seq) FROM spine.event_staging s, "
            "spine.event_staging o WHERE s.tenant_id = %s AND s.card_id = %s "
            "AND s.literal = 'notice.approved' AND o.literal = "
            "'appeal.opened' AND o.payload->>'appeal_id' = %s",
            campus, card, aid, tenant=campus)
        self.assertEqual(rec_before, before, "fixture: the record's order")
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (campus,))
            [since] = cur.execute("SELECT created_at FROM spine.appeals "
                                  "WHERE appeal_id = %s", (aid,)).fetchone()
            contested = appeal._contests(cur, campus, card, since, seat, aid)
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
        self.assertEqual(contested, before, "who is contested")
        # routing: past the seat only when the record puts its act first
        # AND the act was visible when she was routed
        if before and c == "before_routing":
            self.assertEqual(routed, ("routed", other) if other
                             else ("opened", None), "routing")
        else:
            self.assertEqual(routed, ("routed", seat), "routing")
        # the seat's answer: refused as contested exactly when the record
        # puts its act first; never 503 (every wait here settles)
        if before:
            self._refused(answered, 403, "contested", routed[1], False)
            self._refused(self._take(seat, aid), 403, "contested",
                          routed[1], False)
        else:
            self.assertEqual(answered.status_code, 200, answered.text)
        # and anyone she does not contest is left able to answer her
        if before and other:
            if routed[1] != other:
                self.assertEqual(self._take(other, aid).status_code, 200)
            self.assertEqual(self._answer(other, aid).status_code, 200)
        state, holder, _, by = self._row(aid, campus)
        if before and not other:
            self.assertEqual((state, by), ("opened" if holder is None
                                           else "routed", None),
                             "a seat she contests answered")
        else:
            self.assertEqual((state, by), ("answered",
                                           other if before else seat))
        # the sealed chain agrees with the record's order (one fold)
        self._fold(campus)
        [(chain_before,)] = self._q(
            "SELECT x.seq < o.seq FROM spine.events x, spine.events o "
            "WHERE x.tenant_id = %s AND x.card_id = %s "
            "AND x.literal = 'notice.approved' AND o.tenant_id = %s "
            "AND o.literal = 'appeal.opened' AND o.payload->>'appeal_id' = %s",
            campus, card, campus, aid, tenant=campus)
        self.assertEqual(chain_before, before, "the chain's order")

    # (issue #813, Founder Ruling B4: ~~@unittest.expectedFailure~~ and the
    # mark's three lines below removed: once `appeal.opened` is folded in
    # `spine.events`, `_contested_sql` reads event order from `spine.events`
    # (`e.seq < o.seq`) so the reading agrees with the sealed chain)
    def test_O2_an_act_dated_before_her_contest_sealed_after_a_fold_that_sealed_her_contest(self):  # noqa: E501
        """Cured under Founder Ruling B4 (`#813`). The fold seals each batch in
        `created_at, staging_seq`, but it seals only what is committed, so an
        act dated before her contest that commits after a fold has already
        sealed her contest's opening is sealed AFTER it. Here, on the campus
        one human deep: the act is staged but not committed before her contest,
        her contest is routed to the one seat (the act unseen), the worker's fold
        seals her contest, then the act commits and a second fold seals it
        after her contest. Because `_contested_sql` follows `spine.events`
        (`e.seq < o.seq`) once `appeal.opened` is sealed, the reading and the
        sealed chain agree.
        """
        self.addCleanup(os.environ.__setitem__, "SPINE_TENANT_ID", T1)
        os.environ["SPINE_TENANT_ID"] = SOLO
        mine = self._report("o2-folded-between")
        act = self._connection(autocommit=False)
        act.execute("SELECT set_config('app.tenant_id', %s, false)", (SOLO,))
        act.commit()
        act.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, 'notice.approved', %s)",
            (SOLO, mine["card_id"], json.dumps({
                "notice_id": str(uuid.uuid4()),
                "_actor": {"type": "human", "ref": LONE}})))
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid, SOLO)[:2], ("routed", LONE))
        self._fold(SOLO)                     # her contest is sealed
        act.commit()
        self._fold(SOLO)
        [order] = self._q(
            "SELECT s.created_at < so.created_at, x.seq < o.seq "
            "FROM spine.event_staging s, spine.event_staging so, "
            "spine.events x, spine.events o "
            "WHERE s.tenant_id = %s AND s.card_id = %s "
            "AND s.literal = 'notice.approved' "
            "AND so.tenant_id = s.tenant_id AND so.literal = 'appeal.opened' "
            "AND so.payload->>'appeal_id' = %s "
            "AND x.tenant_id = s.tenant_id AND x.card_id = s.card_id "
            "AND x.literal = 'notice.approved' "
            "AND o.tenant_id = s.tenant_id AND o.literal = 'appeal.opened' "
            "AND o.payload->>'appeal_id' = so.payload->>'appeal_id'",
            SOLO, mine["card_id"], aid, tenant=SOLO)
        self.assertEqual(order, (True, False),
                         "fixture: dated before her contest, sealed after it")
        r = self._answer(LONE, aid)
        self.assertEqual(r.status_code, 200,
                         "the seat is refused as contested by an act the "
                         f"chain seals after her contest: {r.text}")

    def test_O1_every_order_of_an_act_and_her_contest_agrees_with_the_record(self):  # noqa: E501
        self.addCleanup(os.environ.__setitem__, "SPINE_TENANT_ID", T1)
        self.assertEqual(len(ORDER_CELLS), 40)
        for cell in ORDER_CELLS:
            with self.subTest(cell="/".join(map(str, cell))):
                self._cell(*cell)


class Away(_Campus):
    """Acceptance line 9 with #634: the holder's seat has left."""

    def test_H1_the_holder_left_the_clock_runs_another_seat_takes_it(self):
        from packages.spine import worker
        from packages.spine.api.session import SESSION_COOKIE
        self._on_call(OPS)
        mine = self._report("h1-away")
        aid = self._contest(mine)["appeal_id"]
        self._sign_in(OPS)
        token = self.client.cookies.get(SESSION_COOKIE)
        self.client.cookies.clear()
        self._q("UPDATE spine.operators SET active = false WHERE "
                "tenant_id = %s AND handle = %s", T1, OPS)
        self.addCleanup(self._q, "UPDATE spine.operators SET active = true "
                        "WHERE tenant_id = %s AND handle = %s", T1, OPS)
        self.client.cookies.set(SESSION_COOKIE, token)
        gone = self.client.post(f"/api/console/appeals/{aid}/answer",
                                json={"outcome": "covered", "reason": REASON})
        self.client.cookies.clear()
        self.assertEqual(gone.status_code, 401, gone.text)
        # her clock runs out (its start moved earlier: the one direction
        # 0142's guard allows) and the worker's beat escalates it
        self._q("UPDATE spine.appeal_clocks SET started_at = started_at - "
                "interval '300 minutes' WHERE tenant_id = %s AND "
                "appeal_id = %s", T1, aid)
        worker.beat(self.conn, tenant_id=T1, adapter=FakeWire(),
                    window_at=lambda now: "after_hours")
        clock = self._q("SELECT started_at, escalated_at FROM "
                        "spine.appeal_clocks WHERE tenant_id = %s AND "
                        "appeal_id = %s", T1, aid)
        self.assertIsNotNone(clock[0][1], "her clock did not escalate")

        def stale():
            r = self._as(OKAFOR, "GET", "/api/console/stale")
            self.assertEqual(r.status_code, 200, r.text)
            return [t for t in r.json()["tasks"]
                    if t.get("appeal_id") == aid]
        self.assertEqual([t["held_by"] for t in stale()], [None])
        listed = self._listed(OKAFOR, aid)
        # (round three's D3: ~~(OPS, "not_yours", True)~~: a seat that has
        # left holds nothing, in the seats' list as in #634's read and her
        # page)
        self.assertEqual((listed["held_by"], listed["this_seat"]["code"],
                          listed["this_seat"]["may_take_over"]),
                         (None, "not_held", True))
        self.assertEqual(self._take(OKAFOR, aid).status_code, 200)
        self.assertEqual([t["held_by"] for t in stale()], [OKAFOR],
                         "a take-over ended or hid her escalation")
        self.assertEqual(self._q("SELECT started_at, escalated_at FROM "
                                 "spine.appeal_clocks WHERE tenant_id = %s "
                                 "AND appeal_id = %s", T1, aid), clock,
                         "a take-over moved her clock")
        self.assertEqual(self._answer(OKAFOR, aid).status_code, 200)
        self.assertEqual(stale(), [], "the holder's answer did not end it")


    def test_H2_her_page_the_seats_list_and_the_clock_agree_once_the_holder_left(self):  # noqa: E501
        """Round three's D3 (the reviewer's K7). Her page shows the held
        sentence only while the seat that holds her contest is an active
        seat; once it has left, the sentence it already has for a contest
        nobody holds, until another seat takes it over, and then the held
        sentence again. No new sentence. The seats' list and #634's read
        of open clocks say the same: nobody holds it. Read from her side
        (`GET /r/{receipt}`, only her receipt), before the seat leaves,
        after, and after a take-over."""
        from packages.spine import worker
        self._on_call(OPS)
        mine = self._report("h2-left")
        aid = self._contest(mine)["appeal_id"]
        page = self._her_page(mine["receipt"])
        self.assertIn(HELD, page)
        self.assertEqual(self._listed(OKAFOR, aid)["held_by"], OPS)
        self._q("UPDATE spine.operators SET active = false WHERE "
                "tenant_id = %s AND handle = %s", T1, OPS)
        self.addCleanup(self._q, "UPDATE spine.operators SET active = true "
                        "WHERE tenant_id = %s AND handle = %s", T1, OPS)
        page = self._her_page(mine["receipt"])
        self.assertNotIn(HELD, page, "her page says a named human holds a "
                         "contest whose seat has left")
        self.assertIn(UNHELD, page)
        listed = self._listed(OKAFOR, aid)
        self.assertEqual((listed["held_by"], listed["this_seat"]["code"],
                          listed["this_seat"]["may_take_over"]),
                         (None, "not_held", True))
        self._refused(self._answer(OKAFOR, aid), 403, "not_held", None, True)
        self._q("UPDATE spine.appeal_clocks SET started_at = started_at - "
                "interval '300 minutes' WHERE tenant_id = %s AND "
                "appeal_id = %s", T1, aid)
        worker.beat(self.conn, tenant_id=T1, adapter=FakeWire(),
                    window_at=lambda now: "after_hours")
        r = self._as(OKAFOR, "GET", "/api/console/stale")
        self.assertEqual([t["held_by"] for t in r.json()["tasks"]
                          if t.get("appeal_id") == aid], [None])
        taken = self._take(OKAFOR, aid)
        self.assertEqual(taken.json()["taken_from"], OPS, "the take-over's "
                         "record names the seat that held it")
        self.assertIn(HELD, self._her_page(mine["receipt"]))
        self.assertEqual(self._staged(aid, "appeal.routed")[-1][0]["from"],
                         OPS)


    def test_H3_the_door_s_reply_to_her_folded_alarm_reads_the_same_holder_rule(self):  # noqa: E501
        """Round four's E4: every reader of the routed seat that speaks to
        her follows the one holder rule. The reviewer's K8 drives the
        identity collapse (calm words); this drives the other collapse that
        returns a holder to the door: her identical alarm, from the same
        receipt, folded into her open alarm contest whose card is already
        held (`_recorded_appeal_hit`). While the holder is active the
        door's reply says a named human holds it; after the seat has left,
        only that she contested, as her page says."""
        words = "There is smoke in the fictional h3 hall."
        self.assertTrue(tripwire_hit(words), "fixture: the words are calm")
        self._on_call(OPS)
        mine = self._report("h3-alarm")
        first = self._contest_raw(mine, words)
        self.assertEqual(first["words"], HELD)
        self.assertEqual(self._row(first["appeal_id"])[1], OPS)
        self._q("UPDATE spine.operators SET active = false WHERE "
                "tenant_id = %s AND handle = %s", T1, OPS)
        self.addCleanup(self._q, "UPDATE spine.operators SET active = true "
                        "WHERE tenant_id = %s AND handle = %s", T1, OPS)
        again = self._contest_raw(mine, words)
        self.assertEqual(again["appeal_id"], first["appeal_id"],
                         "fixture: her alarm was not folded")
        self.assertNotIn(HELD, self._her_page(mine["receipt"]))
        self.assertEqual(again["words"], UNHELD, "the door told her a named "
                         "human holds her contest; its seat has left")

    def _contest_raw(self, mine, words):
        self.client.cookies.clear()
        r = self.client.post("/api/reports", json={
            "content_text": words, "appeal": {"receipt": mine["receipt"]}})
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()


class Door(_Campus):
    """Acceptance line 9's second half: the unauthorized."""

    def test_I1_no_session_another_campus_and_a_body_naming_the_human(self):
        self._on_call(OPS)
        by = "i1-who-asked"
        mine = self._report(by)
        aid = self._contest(mine)["appeal_id"]
        os.environ["SPINE_TENANT_ID"] = FAR
        try:
            far = self._report("i1-far")
            theirs = self._contest(far)["appeal_id"]
        finally:
            os.environ["SPINE_TENANT_ID"] = T1
        before, far_before = self._written(), self._written(FAR)
        self.client.cookies.clear()
        texts = []
        for method, path, body in (
                ("POST", f"/api/console/appeals/{aid}/take-over",
                 {"reason": TAKE}),
                ("POST", f"/api/console/appeals/{aid}/answer",
                 {"outcome": "covered", "reason": REASON}),
                ("GET", "/api/console/appeals", None)):
            r = self.client.request(method, path, json=body)
            self.assertEqual(r.status_code, 401, r.text)
        missed = [self._take(OKAFOR, theirs), self._take(OKAFOR,
                                                         str(uuid.uuid4()))]
        self.assertEqual([r.status_code for r in missed], [404, 404])
        self.assertEqual(missed[0].json(), missed[1].json(),
                         "another campus's appeal is told apart")
        for body in ({"reason": TAKE, "by": OKAFOR},
                     {"reason": TAKE, "to": OKAFOR},
                     {"reason": TAKE, "taken_from": OPS}):
            r = self._take(OKAFOR, aid, **{k: v for k, v in body.items()
                                           if k != "reason"})
            self.assertEqual(r.status_code, 422, r.text)
            texts.append(r.text)
        r = self._answer(OKAFOR, aid, answered_by=OKAFOR)
        self.assertEqual(r.status_code, 422, r.text)
        self.assertEqual((self._written(), self._written(FAR)),
                         (before, far_before), "a refusal wrote")
        texts += [self._answer(OKAFOR, aid).text,
                  self._take(DEAN, aid).text,
                  self._as(DEAN, "GET", "/api/console/appeals").text]
        for text in texts:
            self.assertNotIn(by, text, "a refusal or listing shows who asked")


class Stranger(_Campus):
    """Acceptance line 10: proved from the receiving side, by the published
    verifier in its own process."""

    def test_J1_the_export_shows_the_route_each_take_over_and_the_answer(self):
        from packages.spine import worker
        from packages.spine.tests.local_tsa import _generate_local_tsa
        tsa = tempfile.mkdtemp(prefix="libration-appeal-holder-tsa-")
        self.addCleanup(shutil.rmtree, tsa, True)
        _generate_local_tsa(tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        ca_path = os.path.join(tsa, "ca.crt")
        self._on_call(DEAN)
        mine = self._report("j1-stranger")
        self._not_campus(DEAN, mine["card_id"])
        aid = self._contest(mine)["appeal_id"]
        first, second = ("Fictional: R. Okafor is off this week.",
                         "Fictional: R. Okafor is back.")
        self.assertEqual(self._take(OPS, aid, first).status_code, 200)
        self.assertEqual(self._take(OKAFOR, aid, second).status_code, 200)
        self.assertEqual(self._answer(OKAFOR, aid, "should_have_been")
                         .status_code, 200)
        self.assertIn("Answered: you should have been covered",
                      self._her_page(mine["receipt"]))
        out = worker.beat(self.conn, tenant_id=T1, adapter=FakeWire(),
                          window_at=lambda now: "after_hours", sign=sign)
        self.assertEqual(out["errors"], {}, out)
        [(head_seq, head_hash)] = self._q(
            "SELECT head_seq, head_hash FROM spine.chain_state "
            "WHERE tenant_id = %s", T1)
        served = self._as(DEAN, "GET",
                          f"/api/console/cards/{mine['card_id']}/export")
        self.assertEqual(served.status_code, 200, served.text)
        work = tempfile.mkdtemp(prefix="libration-appeal-holder-")
        self.addCleanup(shutil.rmtree, work, True)
        path = os.path.join(work, "proof.json")
        with open(path, "w", encoding="utf-8") as f:
            f.write(served.text)
        r = subprocess.run(
            [sys.executable, VERIFIER, path, "--ca", ca_path,
             "--head", f"{head_seq}:{bytes(head_hash).hex()}"],
            capture_output=True, text=True, timeout=600)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("GREEN", r.stdout)
        events = sorted(served.json()["events"], key=lambda e: e["seq"])
        story = [(e["literal"], e["actor_type"], e["actor_ref"],
                  {k: e["payload"].get(k) for k in ("to", "from", "reason",
                                                     "outcome")})
                 for e in events
                 if e["payload"].get("appeal_id") == aid
                 and e["literal"].startswith("appeal.")]
        self.assertEqual(story, [
            ("appeal.opened", "human", f"reporter-of:{mine['report_id']}",
             {"to": None, "from": None, "reason": None, "outcome": None}),
            ("appeal.routed", "system_job", "appeal.route",
             {"to": OKAFOR, "from": None, "reason": None, "outcome": None}),
            ("appeal.routed", "human", OPS,
             {"to": OPS, "from": OKAFOR, "reason": first, "outcome": None}),
            ("appeal.routed", "human", OKAFOR,
             {"to": OKAFOR, "from": OPS, "reason": second, "outcome": None}),
            ("appeal.answered", "human", OKAFOR,
             {"to": None, "from": None, "reason": REASON,
              "outcome": "should_have_been"})])


if __name__ == "__main__":
    unittest.main()
