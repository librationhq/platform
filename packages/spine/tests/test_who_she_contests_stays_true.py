"""WHO SHE CONTESTS STAYS TRUE, WHATEVER THE CLOCK OR THE FOLD DID (issue
#813; decision #626 of issue #651, which it extends).

A member who says "this is wrong" is promised a second look from a person
whose own act she is not contesting. The product reads who that is from the
record of acts on her report. Three orders read it wrong on the base:
  1. a seat acted before she contested, but a clock that ran ahead dated the
     act later; her contest was routed past it, and once the real clock
     passes that moment the seat is freed and answers her (L6, K13);
  2. a seat's act began before her contest but was sealed after a fold had
     sealed her contest: the reading says "before", the chain a stranger
     verifies says "after", and on a campus one seat deep nobody may
     answer her (O2);
  3. the mirror image of (2): an act begun during her contest but sealed
     before it; the seat answers her while the chain shows its act first.

The cure: her contest keeps, for good, every seat its own routing read as
one she contests (`spine.appeals.contested_at_routing`, write-once), and the
reading follows the sealed chain wherever the chain has spoken
(`appeal._contested_sql`). Every witness here drives the public entries
(`POST /api/reports`, the console's routes in a signed-in fictional seat's
session, her page `GET /r/{receipt}`, the export and the published
verifier); moments are set by fixture rows (the reading compares with the
database's own `clock_timestamp()`, which has no seam), orders are held by
a lock, a gate or an open transaction, and nothing here sleeps to order
anything or reads the wall clock.

Every identity, campus, seat and endpoint here is fictional (the fictional
campus registry's seats; `example.edu`; `555-01xx`).
"""
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.tests import test_appeal_holder_answers as base  # noqa: E402

T1, PW, BOUND = base.T1, base.PW, base.BOUND
DEAN, OPS, OKAFOR = base.DEAN, base.OPS, base.OKAFOR
#: an active seat of T1 with no role and no on-call contact, so no routing
#: order reaches it (the shape of `test_appeal_holder_answers_attack_r4`'s
#: SECOND); any seat may still take an appeal over
SECOND = "c813-second-look"
#: a fictional campus two seats deep: PAIR_A is its on-call contact (routing
#: picks it first), PAIR_B holds the campus-wide on-call role
PAIR = "00000000-0000-4000-8000-000000008130"
PAIR_A, PAIR_B = "pair-desk", "pair-relief"
#: a name that only appears inside a fixture assignment (no seat)
FILLER, DISPATCH = "c813-mirror-desk", "pair-dispatch"
APP_PW = "who-she-contests-test"


class _Here(base._Campus):
    """The change's fictional campus, one more seat on it, and a second
    campus two seats deep (FIXTURE: the directory's rows, as `Orders` adds
    its own campus)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.conn.execute(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, "
            "password_hash) VALUES (%s, %s, 'C813 Second Look', "
            "crypt(%s, gen_salt('bf')))", (T1, SECOND, PW))
        cls.conn.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, 'appeal-pair-813', 'Appeal Pair "
            "College', true)", (PAIR,))
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (PAIR,))
        for handle, name in ((PAIR_A, "Pair Desk"), (PAIR_B, "Pair Relief")):
            cls.conn.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s, %s, %s, "
                "crypt(%s, gen_salt('bf')))", (PAIR, handle, name, PW))
        cls.conn.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                         "contact_ref) VALUES (%s, %s)", (PAIR, PAIR_A))
        cls.conn.execute(
            "INSERT INTO spine.operator_roles (tenant_id, handle, role, "
            "granted_by) VALUES (%s, %s, 'on_call', 'fixture')",
            (PAIR, PAIR_B))
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (T1,))

    # ── helpers ──────────────────────────────────────────────────────────
    def _campus(self, tenant):
        self.addCleanup(os.environ.__setitem__, "SPINE_TENANT_ID", T1)
        os.environ["SPINE_TENANT_ID"] = tenant

    def _kept(self, aid, tenant=T1):
        """The record's kept set, read by the owner (no read serves it)."""
        [(kept,)] = self._q("SELECT contested_at_routing FROM spine.appeals "
                            "WHERE tenant_id = %s AND appeal_id = %s",
                            tenant, aid, tenant=tenant)
        return kept

    def _since(self, aid, tenant=T1):
        [(since,)] = self._q("SELECT created_at FROM spine.appeals WHERE "
                             "tenant_id = %s AND appeal_id = %s", tenant,
                             aid, tenant=tenant)
        return since

    def _stage_dated(self, tenant, card, literal, payload, actor, moment):
        """FIXTURE: an act staged on her card with an explicit moment (SQL
        over the appeal's `since` as `%s`), as K10e stages its tied rows:
        0131 forbids updating a staged row, never naming its INSERT's
        moment (its named ceiling)."""
        self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload, created_at) VALUES (%s, %s, %s, %s, "
                + moment + ")", tenant, card, literal,
                json.dumps({**payload, "_actor": actor}), tenant=tenant)

    def _code(self, handle, aid):
        item = self._listed(handle, aid)
        self.assertIsNotNone(item, "fixture: her contest is not listed")
        return item["this_seat"]

    def _refused_contested(self, r):
        self.assertEqual(r.status_code, 403, r.text)
        detail = r.json()["detail"]
        from packages.spine import appeal
        self.assertEqual((detail["code"], detail["message"],
                          detail["may_take_over"]),
                         ("contested", appeal.CONTESTED, False), r.text)

    def _app_dsn(self):
        """A login for the application's own role on this test database
        only (as `test_appeal_clock._app_login` does), taken away after."""
        self._q(f"ALTER ROLE spine_app LOGIN PASSWORD '{APP_PW}'")
        self.addCleanup(self._q, "ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
        return (f"postgresql://spine_app:{APP_PW}@127.0.0.1:"
                f"{base.db_util.PORT}/postgres")

    def _as_app_role(self):
        self.enterContext(mock.patch.dict(
            os.environ, {"SPINE_DATABASE_URL": self._app_dsn()}))
        with base.psycopg.connect(os.environ["SPINE_DATABASE_URL"]) as c:
            self.assertEqual(c.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls FROM "
                "pg_roles r WHERE r.rolname = current_user").fetchone(),
                ("spine_app", False, False), "fixture: not the app's role")


# ── table one: the kept set, row by row from the product's declaration ────
def _clock_answer(case, seat, mine, aid=None):
    """The clock answered on her card by `seat` through the stale route
    (C11's road); with `aid`, the row is re-dated just after her appeal
    opened, as L6 re-dates it (a clock that ran ahead)."""
    from packages.spine import escalation
    if aid is None:
        with case.conn.transaction(), case.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            task = escalation.open_task(cur, tenant_id=T1,
                                        card_id=mine["card_id"],
                                        kind="card_waiting_owner_assigned")
        r = case._as(seat, "POST", f"/api/console/stale/{task}/resolve",
                     {"reason": "Fictional: the owner has it."})
        case.assertEqual(r.status_code, 200, r.text)
        return
    case._q("UPDATE spine.escalation_tasks SET resolved_at = (SELECT "
            "created_at FROM spine.appeals WHERE appeal_id = %s) + "
            "interval '1 microsecond' WHERE tenant_id = %s AND card_id = %s "
            "AND resolved_by IS NOT NULL", aid, T1, mine["card_id"])


def _mirrored(column):
    """A mirrored assignment on her card naming the seat in `column` (C12's
    FIXTURE: the shape 0049 and 0122 admit, with no `assign.assigned`
    staged; no product writer mirrors yet); with `aid`, its moments are
    re-dated just after her appeal opened."""
    def build(case, seat, mine, aid=None):
        if aid is None:
            names = {"assignee_ref": FILLER, "assigned_by": FILLER,
                     "acknowledged_by": None}
            names[column] = seat
            acked = names["acknowledged_by"] is not None
            case._q(
                "INSERT INTO spine.assignment_states (tenant_id, card_id, "
                "state, assignee_ref, assigned_by, assigned_at, "
                "ack_deadline, acknowledged_at, acknowledged_by, "
                "mirrored_from_cmms) VALUES (%s, %s, %s, %s, %s, now(), "
                "now() + interval '30 minutes', "
                + ("now()" if acked else "NULL") + ", %s, true)",
                T1, mine["card_id"],
                "assignee_acknowledged" if acked else "assigned",
                names["assignee_ref"], names["assigned_by"],
                names["acknowledged_by"])
            return
        case._q("UPDATE spine.assignment_states SET assigned_at = (SELECT "
                "created_at FROM spine.appeals WHERE appeal_id = %s) + "
                "interval '1 microsecond', acknowledged_at = CASE WHEN "
                "acknowledged_at IS NULL THEN NULL ELSE (SELECT created_at "
                "FROM spine.appeals WHERE appeal_id = %s) + interval "
                "'1 microsecond' END WHERE tenant_id = %s AND card_id = %s",
                aid, aid, T1, mine["card_id"])
    return build


#: every place `appeal.ROW_ONLY_SEAT_ACTS` declares, by (table, column): the
#: seat that acts there and how its act is built and re-dated. A place added
#: to the declaration fails the table until its row is decided here.
ROW_ONLY_ROWS = {
    ("spine.escalation_tasks", "resolved_by"): (OPS, _clock_answer),
    ("spine.assignment_states", "assignee_ref"): (OKAFOR,
                                                  _mirrored("assignee_ref")),
    ("spine.assignment_states", "assigned_by"): (DEAN,
                                                 _mirrored("assigned_by")),
    ("spine.assignment_states", "acknowledged_by"): (
        OKAFOR, _mirrored("acknowledged_by")),
}


class KeptSet(_Here):
    """TABLE ONE. For each place a seat's act is kept on a row alone, and
    for a seat outside the routing order: the act is before her contest,
    her contest is routed past the seat, then the act's moment is re-dated
    just after her appeal opened (a clock that ran ahead, as L6 does). The
    seat stays contested on that appeal: its take-over and its answer are
    each refused `contested` with `CONTESTED` whole, the listing says so,
    nothing is written, and her page is byte for byte the same. Red on the
    base for every row (the re-dated moment frees the seat)."""

    def _row_holds(self, label, seat, build):
        self._on_call(OPS if seat != OPS else DEAN)
        mine = self._report(f"t1-{label}-{uuid.uuid4().hex[:6]}")
        build(self, seat, mine)
        aid = self._contest(mine)["appeal_id"]
        self.assertNotEqual(self._row(aid)[1], seat,
                            "fixture: her contest was not routed past it")
        build(self, seat, mine, aid)
        page = self._her_page(mine["receipt"])
        listed = self._code(seat, aid)
        before = self._written()
        took, answered = self._take(seat, aid), self._answer(seat, aid)
        after = self._written()
        self._refused_contested(took)
        self._refused_contested(answered)
        self.assertEqual((listed["code"], listed["message"],
                          listed["may_take_over"], listed["may_answer"]),
                         ("contested", __import__(
                             "packages.spine.appeal",
                             fromlist=["CONTESTED"]).CONTESTED, False, False))
        self.assertEqual(after, before, "a refusal wrote")
        self.assertEqual(self._her_page(mine["receipt"]), page)
        self.assertIn(seat, self._kept(aid) or [],
                      "routing did not keep the seat")

    def test_T1_every_place_a_seat_s_act_is_kept_on_a_row_alone(self):
        from packages.spine import appeal
        places = [(table, column) for table, columns, _ in
                  appeal.ROW_ONLY_SEAT_ACTS for column in columns]
        self.assertEqual(sorted(places), sorted(ROW_ONLY_ROWS),
                         "a row-only place is undecided in this table")
        for (table, column) in places:
            seat, build = ROW_ONLY_ROWS[(table, column)]
            with self.subTest(place=f"{table}.{column}"):
                self._row_holds(column, seat, build)

    def test_T1b_a_seat_outside_the_routing_order_is_kept_too(self):
        """Any active non-shield seat may take an appeal over, so every
        seat the routing statement read as contested is kept, candidate or
        not (SECOND holds no role and is no on-call contact)."""
        self._row_holds("outside", SECOND, _clock_answer)

    def test_T1c_a_question_with_no_object_keeps_nothing(self):
        """A question with no object names no card when routed, so there is
        nothing to keep (the limit: its named cards read row-only acts by
        moment alone, as before)."""
        self._on_call(OPS)
        asked = self._ask(f"t1c-{uuid.uuid4().hex[:6]}")
        self.assertIsNone(self._kept(asked["appeal_id"]))


# ── table two: the reading against the sealed chain ───────────────────────
def _act(leg, seat):
    """The act of `seat` on her card in one of the two staged legs: its own
    act (`notice.approved` in its name, as `record_approval` stages it), or
    an assignment naming it (`assign.assigned`, staged by a dispatcher)."""
    if leg == "actor":
        return ("notice.approved", {"notice_id": str(uuid.uuid4())},
                {"type": "human", "ref": seat})
    return ("assign.assigned", {"assignment_id": str(uuid.uuid4()),
                                "assignee": seat},
            {"type": "human", "ref": DISPATCH})


BEFORE_HER = "%s - interval '1 second'"
AHEAD = "now() + interval '1 day'"

#: (name, leg, hers, act, the act's moment, contested?, main agrees?)
#:   hers: sealed (one fold after her contest), unfolded, or flipped
#:         folded without a seal (FIXTURE: the owner's UPDATE; 0131 admits
#:         the flip from any writer, its named HIDE ceiling);
#:   act:  staged after her contest was routed (so routing never saw it and
#:         keeps nothing), then sealed, left unfolded, quarantined, or
#:         flipped folded without a seal.
#: "sealed before hers" is witnessed by the kept set and C8 (routing sees
#: it), and the mirror order (sealed before hers, dated after) only through
#: the doors: `Mirror` below. Every row is built by fixture rows only
#: where the moment must be set (the reading compares with the database's
#: own clock); the rest by the doors.
CHAIN_ROWS = [
    ("sealed-after-hers-dated-before", "actor", "sealed", "sealed",
     BEFORE_HER, False, False),
    ("sealed-after-hers-dated-before", "assignee", "sealed", "sealed",
     BEFORE_HER, False, False),
    ("unfolded-behind-hers-sealed", "actor", "sealed", "unfolded",
     BEFORE_HER, False, False),
    ("unfolded-behind-hers-sealed", "assignee", "sealed", "unfolded",
     BEFORE_HER, False, False),
    ("unfolded-ahead-staged-after", "actor", "sealed", "unfolded",
     AHEAD, False, True),
    ("unfolded-ahead-staged-after", "assignee", "sealed", "unfolded",
     AHEAD, False, True),
    ("flipped-without-seal-hers-sealed", "actor", "sealed", "flipped",
     BEFORE_HER, False, False),
    ("quarantined-hers-sealed", "actor", "sealed", "quarantined",
     BEFORE_HER, False, True),
    ("hers-unfolded-act-unfolded-behind", "actor", "unfolded", "unfolded",
     BEFORE_HER, True, True),
    ("hers-unfolded-act-unfolded-behind", "assignee", "unfolded",
     "unfolded", BEFORE_HER, True, True),
    ("hers-unfolded-act-unfolded-ahead", "actor", "unfolded", "unfolded",
     AHEAD, False, True),
    ("hers-flipped-act-unfolded-behind", "actor", "flipped", "unfolded",
     BEFORE_HER, True, True),
    ("hers-flipped-act-sealed-behind", "actor", "flipped", "sealed",
     BEFORE_HER, True, True),
    ("hers-flipped-act-flipped-behind", "actor", "flipped", "flipped",
     BEFORE_HER, True, True),
    ("hers-flipped-act-unfolded-behind", "assignee", "flipped", "unfolded",
     BEFORE_HER, True, True),
]


class Chain(_Here):
    """TABLE TWO, on the campus two seats deep (PAIR_A, its on-call
    contact, is the seat whose act is read). The expected reading is the
    chain's order after one fold, except where a moment still ahead of the
    clock decides, or her own `appeal.opened` was folded with no chain row
    (the stage is then read as on the base). Rows the base already reads
    right say so; every other row is red on the base."""

    def _build(self, leg, hers, act, moment):
        self._campus(PAIR)
        mine = self._report(f"t2-{uuid.uuid4().hex[:8]}")
        card = mine["card_id"]
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid, PAIR)[:2], ("routed", PAIR_A),
                         "fixture: routing")
        if hers == "sealed":
            self._fold(PAIR)
        elif hers == "flipped":
            self._q("UPDATE spine.event_staging SET folded = true WHERE "
                    "tenant_id = %s AND literal = 'appeal.opened' AND "
                    "payload->>'appeal_id' = %s", PAIR, aid, tenant=PAIR)
        literal, payload, actor = _act(leg, PAIR_A)
        if act == "quarantined":
            actor = {**actor, "extra": "x"}   # C8's: the fold quarantines it
        self._stage_dated(PAIR, card, literal, payload, actor,
                          moment.replace("%s", "(SELECT created_at FROM "
                                         "spine.appeals WHERE appeal_id = "
                                         f"'{aid}')"))
        if act in ("sealed", "quarantined"):
            out = self._fold(PAIR)
            self.assertEqual(out["quarantined"],
                             1 if act == "quarantined" else 0, out)
        elif act == "flipped":
            self._q("UPDATE spine.event_staging SET folded = true WHERE "
                    "tenant_id = %s AND card_id = %s AND literal = %s",
                    PAIR, card, literal, tenant=PAIR)
        return mine, aid

    def test_T2_the_reading_follows_the_sealed_chain(self):
        for name, leg, hers, act, moment, contested, _ in CHAIN_ROWS:
            with self.subTest(row=f"{name}/{leg}"):
                mine, aid = self._build(leg, hers, act, moment)
                seat = self._code(PAIR_A, aid)
                self.assertEqual(seat["code"] == "contested", contested,
                                 f"{name}/{leg}: {seat}")
                if act == "sealed" and hers == "sealed":
                    [(after,)] = self._q(
                        "SELECT x.seq > o.seq FROM spine.events x, "
                        "spine.events o WHERE x.tenant_id = %s AND "
                        "x.card_id = %s AND x.literal = %s AND "
                        "o.tenant_id = %s AND o.literal = 'appeal.opened' "
                        "AND o.payload->>'appeal_id' = %s", PAIR,
                        mine["card_id"], _act(leg, PAIR_A)[0], PAIR, aid,
                        tenant=PAIR)
                    self.assertTrue(after, "fixture: the chain's order")

    def test_T2b_O2_on_the_campus_one_seat_deep_the_seat_answers(self):
        """O2's order through the doors, proved on her page: the act's
        transaction begins before her contest, her contest is routed to the
        one seat and sealed by the worker's fold, then the act commits and
        is sealed after it. The seat answers, and her page shows the
        answer."""
        self._campus(base.SOLO)
        mine = self._report(f"t2b-{uuid.uuid4().hex[:6]}")
        act = self._connection(autocommit=False)
        act.execute("SELECT set_config('app.tenant_id', %s, false)",
                    (base.SOLO,))
        act.commit()
        act.execute("SELECT now()")          # begins before her contest
        aid = self._contest(mine)["appeal_id"]
        self._fold(base.SOLO)
        act.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, 'notice.approved', %s)",
            (base.SOLO, mine["card_id"], json.dumps({
                "notice_id": str(uuid.uuid4()),
                "_actor": {"type": "human", "ref": base.LONE}})))
        act.commit()
        self._fold(base.SOLO)
        r = self._answer(base.LONE, aid)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertIn("Answered", self._her_page(mine["receipt"]))


class Mirror(_Here):
    """THE MIRROR IMAGE OF O2, through the doors. On the campus two seats
    deep her contest's transaction is held at the campus's appeal lock (as
    another contest's opening holds it, `Orders._cell`'s way). The seat
    routing would pick first acknowledges a page on her card through its
    route (K10c's road), and the worker's fold seals that acknowledgment
    while her contest is still held. Her contest then routes and commits:
    the chain puts the acknowledgment before her contest, so routing skips
    that seat, and its answer and its take-over are each refused; the
    other seat holds her contest and answers it. On the base routing read
    the acknowledgment by its moment (after her contest began), routed her
    contest to that seat, and that seat answered it."""

    def test_T3_an_act_begun_during_her_contest_but_sealed_before_it(self):
        from packages.spine import paging
        self._campus(PAIR)
        mine = self._report(f"t3-{uuid.uuid4().hex[:6]}")
        card = mine["card_id"]
        pager = self._connection()
        pager.execute("SELECT set_config('app.tenant_id', %s, false)",
                      (PAIR,))
        self.assertEqual(paging._page(
            pager, tenant_id=PAIR, subject_kind="escalation_task",
            subject_id=str(uuid.uuid4()), card_id=card, contact_ref=PAIR_A,
            channel="sms", ack_minutes=15, extra={}), 1)
        [(page_id,)] = self._q("SELECT page_id::text FROM spine.pages WHERE "
                               "tenant_id = %s AND card_id = %s", PAIR, card,
                               tenant=PAIR)
        self._fold(PAIR)
        lock = self._connection(autocommit=False)
        lock.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",
                     (f"{PAIR}:appeal",))
        her = base._client()
        self.addCleanup(her.close)
        t, box = base._run(lambda: her.post("/api/reports", json={
            "content_text": "Nobody told me about the outage.",
            "appeal": {"receipt": mine["receipt"]}}))
        base._waiters(self.conn, 1)          # her contest has begun
        r = self._as(PAIR_A, "POST", f"/api/console/pages/{page_id}/"
                     "acknowledge", {})
        self.assertEqual(r.status_code, 200, r.text)
        self._fold(PAIR)                     # sealed while hers is held
        lock.commit()
        contest = base._result(self, t, box)
        self.assertEqual(contest.status_code, 200, contest.text)
        aid = contest.json()["appeal_id"]
        self._fold(PAIR)
        [(ack_first,)] = self._q(
            "SELECT x.seq < o.seq FROM spine.events x, spine.events o "
            "WHERE x.tenant_id = %s AND x.card_id = %s AND x.literal = "
            "'page.acknowledged' AND o.tenant_id = %s AND o.literal = "
            "'appeal.opened' AND o.payload->>'appeal_id' = %s",
            PAIR, card, PAIR, aid, tenant=PAIR)
        self.assertTrue(ack_first, "fixture: the chain seals the "
                                   "acknowledgment before her contest")
        self.assertEqual(self._row(aid, PAIR)[:2], ("routed", PAIR_B),
                         "her contest is held by the seat whose act the "
                         "chain seals before it")
        before = self._written(PAIR)
        self._refused_contested(self._answer(PAIR_A, aid))
        self._refused_contested(self._take(PAIR_A, aid))
        self.assertEqual(self._written(PAIR), before, "a refusal wrote")
        self.assertEqual(self._answer(PAIR_B, aid).status_code, 200)
        self.assertEqual(self._row(aid, PAIR)[3], PAIR_B)


class Gate(_Here):
    """TWO CONTESTS ON ONE CARD, AND AN ACT BETWEEN HER ROUTING AND HER
    INSERT. Her first contest is answered by the seat holding it (PAIR_A).
    Her second contest is held at a gate on `_route`'s return (inside her
    contest's transaction, after the routing statement): meanwhile
    PAIR_B's act on her card commits and the worker's fold seals it; then
    her contest commits and is sealed after it. "Hers" is her second
    contest's own `appeal.opened`: the act is before it, so PAIR_B, which
    routing chose (the act unseen), is contested and refused, and the kept
    set holds only what the routing statement itself read (PAIR_A, never
    PAIR_B)."""

    def test_T4_hers_is_her_own_and_the_kept_set_is_the_routing_statement_s(self):  # noqa: E501
        from packages.spine import appeal
        self._campus(PAIR)
        mine = self._report(f"t4-{uuid.uuid4().hex[:6]}")
        card = mine["card_id"]
        first = self._contest(mine, "The first look was wrong.")["appeal_id"]
        self.assertEqual(self._row(first, PAIR)[1], PAIR_A)
        self.assertEqual(self._answer(PAIR_A, first).status_code, 200)
        self._fold(PAIR)
        routed, go = threading.Event(), threading.Event()
        real = appeal._route

        def gated(*args, **kwargs):
            out = real(*args, **kwargs)
            routed.set()
            go.wait(BOUND)
            return out
        with mock.patch.object(appeal, "_route", gated):
            her = base._client()
            self.addCleanup(her.close)
            t, box = base._run(lambda: her.post("/api/reports", json={
                "content_text": "And the second look too.",
                "appeal": {"receipt": mine["receipt"]}}))
            self.assertTrue(routed.wait(BOUND), "fixture: never routed")
            literal, payload, actor = _act("actor", PAIR_B)
            self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES (%s, %s, %s, %s)", PAIR, card,
                    literal, json.dumps({**payload, "_actor": actor}),
                    tenant=PAIR)
            self._fold(PAIR)
            go.set()
            contest = base._result(self, t, box)
        self.assertEqual(contest.status_code, 200, contest.text)
        again = contest.json()["appeal_id"]
        self.assertNotEqual(again, first, "fixture: her contest collapsed")
        self._fold(PAIR)
        self.assertEqual(self._row(again, PAIR)[:2], ("routed", PAIR_B))
        self.assertEqual(self._code(PAIR_B, again)["code"], "contested")
        self._refused_contested(self._answer(PAIR_B, again))
        self.assertEqual(self._kept(again, PAIR), [PAIR_A],
                         "the kept set is not the routing statement's")


# ── the kept set is write-once, and served by no read ─────────────────────
class Guard(_Here):
    """Nobody changes the kept set: the application's own role and the
    owner in replica mode are each refused; the lawful take-over's UPDATE
    of the same row still goes through."""

    def test_T5_the_kept_set_is_not_rewritable(self):
        self._on_call(OPS)
        mine = self._report(f"t5-{uuid.uuid4().hex[:6]}")
        self._not_campus(OPS, mine["card_id"])
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._kept(aid), [OPS])
        dsn = self._app_dsn()
        with base.psycopg.connect(dsn) as app:
            app.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            with self.assertRaises(base.psycopg.errors.RaiseException):
                app.execute("UPDATE spine.appeals SET contested_at_routing "
                            "= NULL WHERE tenant_id = %s AND appeal_id = %s",
                            (T1, aid))
        with base.psycopg.connect(base.db_util.DSN) as owner:
            owner.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (T1,))
            owner.execute("SET session_replication_role = replica")
            with self.assertRaises(base.psycopg.errors.RaiseException):
                owner.execute("UPDATE spine.appeals SET contested_at_routing"
                              " = ARRAY['someone-else'] WHERE tenant_id = %s "
                              "AND appeal_id = %s", (T1, aid))
        self.assertEqual(self._kept(aid), [OPS])
        self.assertEqual(self._take(DEAN, aid).status_code, 200)
        self.assertEqual(self._kept(aid), [OPS])


class Receiving(_Here):
    """PROOF FROM THE RECEIVING SIDE, on the application's own role: L6's
    order (a seat outside the routing order answered her card's clock
    before she contested; the row re-dated just after her contest). The
    seat is refused; the export, verified GREEN by the published verifier
    in its own process, holds no `appeal.routed` in that seat's name for
    her contest; and the listing serves the kept set nowhere: an item whose
    kept set is non-empty carries exactly the keys of one whose kept set is
    empty, and names the kept seat nowhere."""

    def test_T6_the_seat_is_refused_the_export_agrees_and_no_read_serves_it(self):  # noqa: E501
        from packages.spine import worker
        from packages.spine.tests.local_tsa import _generate_local_tsa
        self._on_call(DEAN)
        mine = self._report(f"t6-{uuid.uuid4().hex[:6]}")
        _clock_answer(self, SECOND, mine)
        aid = self._contest(mine)["appeal_id"]
        _clock_answer(self, SECOND, mine, aid)
        calm = self._report(f"t6-calm-{uuid.uuid4().hex[:6]}")
        other = self._contest(calm)["appeal_id"]
        self._as_app_role()
        self._refused_contested(self._take(SECOND, aid))
        self.assertEqual((self._kept(aid), self._kept(other)),
                         ([SECOND], None), "fixture: the kept sets")
        r = self._as(DEAN, "GET", "/api/console/appeals")
        self.assertEqual(r.status_code, 200, r.text)
        items = {a["appeal_id"]: a for a in r.json()["appeals"]}
        self.assertEqual(set(items[aid]), set(items[other]),
                         "an item with a kept set has keys of its own")
        self.assertNotIn(SECOND, json.dumps(items[aid]),
                         "the listing names a kept seat")
        tsa = tempfile.mkdtemp(prefix="libration-who-she-contests-tsa-")
        self.addCleanup(shutil.rmtree, tsa, True)
        _generate_local_tsa(tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        out = worker.beat(self.conn, tenant_id=T1, adapter=base.FakeWire(),
                          window_at=lambda now: "after_hours", sign=sign)
        self.assertEqual(out["errors"], {}, out)
        [(head_seq, head_hash)] = self._q(
            "SELECT head_seq, head_hash FROM spine.chain_state "
            "WHERE tenant_id = %s", T1)
        served = self._as(DEAN, "GET",
                          f"/api/console/cards/{mine['card_id']}/export")
        self.assertEqual(served.status_code, 200, served.text)
        work = tempfile.mkdtemp(prefix="libration-who-she-contests-")
        self.addCleanup(shutil.rmtree, work, True)
        path = os.path.join(work, "proof.json")
        with open(path, "w", encoding="utf-8") as f:
            f.write(served.text)
        v = subprocess.run(
            [sys.executable, base.VERIFIER, path, "--ca",
             os.path.join(tsa, "ca.crt"),
             "--head", f"{head_seq}:{bytes(head_hash).hex()}"],
            capture_output=True, text=True, timeout=600)
        self.assertEqual(v.returncode, 0, v.stdout + v.stderr)
        self.assertIn("GREEN", v.stdout)
        self.assertEqual(
            [e for e in served.json()["events"]
             if e["payload"].get("appeal_id") == aid
             and e["literal"] in ("appeal.routed", "appeal.answered")
             and e["actor_ref"] == SECOND], [],
            "the export shows the seat she contests acting on her contest")


class LifeSafety(_Here):
    """THE LIFE-SAFETY LINE, on the application's own role: her
    alarm-worded contest goes through the door on a card whose acts are
    sealed, unfolded and quarantined (and so kept by her routing). It is
    opened, it holds her card or births her emergency card, and nothing in
    the new reading, the new column or its guard refuses or rolls it
    back."""

    def test_T7_her_alarm_opens_and_holds_on_a_card_with_acts_in_every_state(self):  # noqa: E501
        words = f"There is smoke in the fictional t7 hall {uuid.uuid4().hex[:4]}."
        self.assertTrue(tripwire_hit(words), "fixture: the words are calm")
        self._on_call(OPS)
        mine = self._report(f"t7-{uuid.uuid4().hex[:6]}")
        card = mine["card_id"]
        self._stage_act(card, "notice.approved",
                        {"notice_id": str(uuid.uuid4())},
                        {"type": "human", "ref": OPS})
        self._fold()                                     # sealed
        self._stage_act(card, "notice.approved",
                        {"notice_id": str(uuid.uuid4())},
                        {"type": "human", "ref": DEAN, "extra": "x"})
        self.assertEqual(self._fold()["quarantined"], 1)  # quarantined
        self._stage_act(card, "notice.approved",
                        {"notice_id": str(uuid.uuid4())},
                        {"type": "human", "ref": OKAFOR})  # unfolded
        self._as_app_role()
        self.client.cookies.clear()
        r = self.client.post("/api/reports", json={
            "content_text": words, "appeal": {"receipt": mine["receipt"]}})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "appealed", r.text)
        aid = r.json()["appeal_id"]
        self.assertEqual(sorted(self._kept(aid) or []), sorted([OPS, OKAFOR]))
        [(overlay,)] = self._q("SELECT overlay FROM spine.cards WHERE "
                               "tenant_id = %s AND card_id = %s", T1, card)
        [(concerns,)] = self._q("SELECT concerns FROM spine.appeals WHERE "
                                "tenant_id = %s AND appeal_id = %s", T1, aid)
        self.assertTrue(overlay == "engaged" or "emergency" in concerns,
                        f"her alarm neither holds her card nor births her "
                        f"emergency card: {overlay}, {concerns}")


if __name__ == "__main__":
    unittest.main()
