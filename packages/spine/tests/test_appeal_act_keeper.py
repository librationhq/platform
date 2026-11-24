"""THE DATABASE DATES AN APPEAL ACT, AND THE ANSWER'S WAIT SEES EVERY WRITER
(issue #482 composed with #651; stage seven's attack, its sections 2, 6 and 8).

Under the Fold the application's login may not name `event_staging.created_at`
(0143), so the moment of a seat's answer or take-over, which #806 computes under
the appeal's lock, is set by a keeper in the database
(`spine.an_appeal_act_follows_its_appeal`, 0143). These witnesses hold the
keeper to its bounds AS THE APPLICATION'S REAL LOGIN, through the console's
routes where a route can reach it:

- K1  the login still cannot supply a moment of its own;
- K2  an answer is dated after every act of its appeal and never before the
      clock it was given under the lock;
- K3  a moment already ahead of the clock on her appeal is inherited by the
      take-over, never backdated past it;
- K4  another campus's rows that name the same appeal id drag nothing;
- K5  the keeper is the protected owner's, runs as its invoker on a pinned
      path, and fires ALWAYS.

And the answer's wait for older transactions (`appeal._settle`) refuses rather
than settle blind:

- S1  with activity tracking off for the application's login (an operator's
      role setting), a contested seat's answer is refused 503, never taken;
- S2  under a role set on the session (the reader the login may become), the
      wait refuses 503 rather than read nothing. No console route can open
      such a session (the socket's admission requires `current_user` to be
      the application), so S2 drives the store on an admitted socket.

Every identity, campus and seat is fictional (`example.edu`, the registry's
seats)."""
import json
import uuid

import psycopg

from packages.spine.tests import test_appeal_holder_answers as base
from packages.spine.tests.app_role_fixture import APP_DSN

T1, SOLO = base.T1, base.SOLO
OPS, DEAN, OKAFOR = base.OPS, base.DEAN, base.OKAFOR
KEEPER = "an_appeal_act_follows_its_appeal"


class KeeperBounds(base._Campus):

    def _moments(self, aid):
        return self._q(
            "SELECT literal, created_at FROM spine.event_staging WHERE "
            "tenant_id = %s AND payload->>'appeal_id' = %s "
            "ORDER BY created_at, staging_seq", T1, aid)

    def _clock(self):
        return self._q("SELECT clock_timestamp()")[0][0]

    def test_K1_the_application_s_login_cannot_supply_a_moment(self):
        from packages.spine.runtime_identity import open_app_connection
        app = open_app_connection(APP_DSN, T1)
        self.addCleanup(app.close)
        card = app.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                           "RETURNING card_id", (T1,)).fetchone()[0]
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            app.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload, created_at) VALUES (%s, %s, "
                "'appeal.answered', %s, now() - interval '1 day')",
                (T1, card, json.dumps({
                    "appeal_id": str(uuid.uuid4()),
                    "_actor": {"type": "human", "ref": OPS}})))

    def test_K2_an_answer_is_dated_after_its_appeal_and_never_before_its_clock(self):  # noqa: E501
        self._on_call(OPS)
        mine = self._report("k2-dated")
        aid = self._contest(mine)["appeal_id"]
        clock = self._clock()
        r = self._answer(OPS, aid)
        self.assertEqual(r.status_code, 200, r.text)
        moments = self._moments(aid)
        [(answered,)] = [(m,) for lit, m in moments
                         if lit == "appeal.answered"]
        self.assertGreaterEqual(answered, clock, "the answer was dated "
                                "before the clock it was given")
        self.assertEqual(moments[-1][0], "appeal.answered",
                         f"the answer is not the appeal's last act: "
                         f"{moments}")

    def test_K3_a_moment_ahead_on_her_appeal_is_inherited_never_backdated(self):  # noqa: E501
        self._on_call(OPS)
        mine = self._report("k3-ahead")
        aid = self._contest(mine)["appeal_id"]
        # FIXTURE: one row of her appeal dated a day ahead, as a clock that
        # ran ahead leaves it (0131's ceiling), by the owner
        self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload, created_at) VALUES (%s, %s, "
                "'report.stale_escalated', %s, now() + interval '1 day')",
                T1, mine["card_id"], json.dumps({
                    "kind": "appeal_unanswered", "appeal_id": aid,
                    "_actor": {"type": "system_job",
                               "ref": "escalation.sweep"}}))
        [(ahead,)] = self._q(
            "SELECT created_at FROM spine.event_staging WHERE tenant_id = %s "
            "AND payload->>'appeal_id' = %s AND literal = "
            "'report.stale_escalated'", T1, aid)
        self.assertEqual(self._take(DEAN, aid).status_code, 200)
        [(taken,)] = self._q(
            "SELECT created_at FROM spine.event_staging WHERE tenant_id = %s "
            "AND payload->>'appeal_id' = %s AND literal = 'appeal.routed' "
            "AND payload->'_actor'->>'type' = 'human'", T1, aid)
        self.assertGreaterEqual(taken, ahead, "the take-over was dated "
                                "before a moment her appeal already holds")

    def test_K4_another_campus_s_rows_naming_her_appeal_drag_nothing(self):
        self._on_call(OPS)
        mine = self._report("k4-campus")
        aid = self._contest(mine)["appeal_id"]
        # FIXTURE: on another fictional campus, a row naming HER appeal's id,
        # dated a week ahead, by the owner
        [(far_card,)] = self._q("INSERT INTO spine.cards (tenant_id) VALUES "
                                "(%s) RETURNING card_id", SOLO, tenant=SOLO)
        self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload, created_at) VALUES (%s, %s, "
                "'report.stale_escalated', %s, now() + interval '7 days')",
                SOLO, far_card, json.dumps({
                    "kind": "appeal_unanswered", "appeal_id": aid,
                    "_actor": {"type": "system_job",
                               "ref": "escalation.sweep"}}), tenant=SOLO)
        r = self._answer(OPS, aid)
        self.assertEqual(r.status_code, 200, r.text)
        [(answered, late)] = self._q(
            "SELECT created_at, created_at > clock_timestamp() + "
            "interval '1 minute' FROM spine.event_staging WHERE "
            "tenant_id = %s AND payload->>'appeal_id' = %s AND literal = "
            "'appeal.answered'", T1, aid)
        self.assertFalse(late, f"her answer was dragged to another campus's "
                         f"moment: {answered}")

    def test_K5_the_keeper_is_the_protected_owner_s_and_fires_always(self):
        [row] = self._q(
            "SELECT pg_get_userbyid(p.proowner), p.prosecdef, p.proconfig, "
            "t.tgenabled, t.tgtype FROM pg_trigger t JOIN pg_proc p ON "
            "p.oid = t.tgfoid WHERE t.tgrelid = 'spine.event_staging'"
            "::regclass AND t.tgname = %s", KEEPER)
        self.assertEqual(row, ("spine_protected_owner", False,
                               ["search_path=pg_catalog, pg_temp"], "A", 7),
                         "the keeper is not the protected owner's invoker "
                         "BEFORE ROW INSERT trigger on a pinned path, "
                         "enabled ALWAYS")


class SettleRefusesBlind(base._Campus):

    def test_S1_with_activity_untracked_a_contested_seat_is_refused_503(self):
        # FIXTURE: an operator turns activity tracking off for the
        # application's role; every session it opens from here on, the
        # act's and the console's, starts with it off
        self._q("ALTER ROLE spine_app SET track_activities = off")
        self.addCleanup(self._q, "ALTER ROLE spine_app RESET "
                                 "track_activities")
        self._on_call(OPS)
        mine = self._report("s1-untracked")
        # an act of OPS on her card, its transaction begun before her
        # contest and committed after the answer is tried (the free cell of
        # the order table): the wait is all that can hold the answer
        act = self._connection(autocommit=False)
        act.execute("SELECT now()")
        aid = self._contest(mine)["appeal_id"]
        self.assertEqual(self._row(aid)[:2], ("routed", OPS))
        before = self._written()
        r = self._answer(OPS, aid)
        self.assertEqual(r.status_code, 503, "the answer settled while its "
                         "wait could see no other transaction: " + r.text)
        self.assertEqual(r.json()["detail"]["code"], "record_unsettled")
        self.assertEqual(self._written(), before, "a refusal wrote")
        act.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, 'notice.approved', %s)",
            (T1, mine["card_id"], json.dumps({
                "notice_id": str(uuid.uuid4()),
                "_actor": {"type": "human", "ref": OPS}})))
        act.commit()
        self._q("ALTER ROLE spine_app RESET track_activities")
        self._refused(self._answer(OPS, aid), 403, "contested", OPS, False)
        self.assertEqual(self._row(aid)[2:], (None, None),
                         "the seat she contests answered her contest")

    def test_S2_under_a_role_set_on_the_session_the_wait_refuses(self):
        from packages.spine import appeal
        from packages.spine.runtime_identity import open_app_connection
        self._on_call(OPS)
        mine = self._report("s2-role-set")
        aid = self._contest(mine)["appeal_id"]
        before = self._written()
        seat = open_app_connection(APP_DSN, T1)
        self.addCleanup(seat.close)
        seat.execute("SET ROLE spine_console_reader")
        with self.assertRaises(appeal.CardBusy) as refused:
            appeal.answer_appeal(seat, tenant_id=T1, appeal_id=aid, by=OPS,
                                 outcome="covered", reason=base.REASON)
        self.assertEqual(refused.exception.code, "record_unsettled")
        self.assertEqual(self._written(), before, "a refusal wrote")
