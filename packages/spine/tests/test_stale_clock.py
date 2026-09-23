"""E5.3 FLOOR 4's ENGINE — the clock over waiting. RED-FIRST.

**THE HOLE THESE WITNESS** (the reckoning's H1, Movement 2 of THE
THIRTEENTH COUNCIL): floor 4's operative clause — *"approval delay cannot
become a quiet veto: guidance blocked beyond the policy SLA forces a
visible, logged escalation"* — had no engine. `spine.escalation_tasks`
had ZERO writers and readers since 0003; `spine.cards.stale_pending` had
never once been true, so the terminal-blocking law it carries had never
once fired. A gas-leak card drafted at 2:14 AM with the approver asleep
sat in `draft` forever, and no one was told that no one was told.

AN ISOLATED CAMPUS (the house law): this file sweeps, folds and beats.
"""
import json
import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.escalation import (  # noqa: E402
    resolve_stale_task, sweep_stale)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.worker import beat  # noqa: E402

# …ec — minted HERE, claimed nowhere else (a door caught the first
# cut squatting …e2, test_console_notices' own campus).
TENANT = "00000000-0000-4000-8000-0000000000ec"
SEAT = "dean-okonkwo"
PW = "meridian-sandbox"


class StaleClock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = TENANT
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'stale-clock','Stale Clock College',"
                "true) ON CONFLICT DO NOTHING", (TENANT,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (TENANT,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES "
                "(%s,%s,'Dean Okonkwo',crypt(%s,gen_salt('bf'))) "
                "ON CONFLICT DO NOTHING", (TENANT, SEAT, PW))
            # VALIDATE-AT-ASSIGN (0122, the 4AM council): the seat the
            # `_assigned` fixture hands work to must be a witnessed
            # operators row now.
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES "
                "(%s,'seat-locksmith-day','Locksmith Day',"
                "crypt(%s,gen_salt('bf'))) ON CONFLICT DO NOTHING",
                (TENANT, PW))
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    # ── fixtures ──────────────────────────────────────────────────────
    def _card(self, base="active", age_minutes=0):
        with self.conn.cursor() as cur:
            if base == "active":
                cur.execute(
                    "INSERT INTO spine.cards (tenant_id, base, resolve, "
                    "protect) VALUES (%s,'active','owner_assigned',"
                    "'impact_assessing') RETURNING card_id", (TENANT,))
            else:
                cur.execute(
                    "INSERT INTO spine.cards (tenant_id, base) VALUES "
                    "(%s,%s) RETURNING card_id", (TENANT, base))
            card = str(cur.fetchone()[0])
            if age_minutes:
                cur.execute(
                    "UPDATE spine.cards SET created_at = now() - "
                    "make_interval(mins => %s) WHERE tenant_id = %s AND "
                    "card_id = %s", (age_minutes, TENANT, card))
        return card

    def _draft(self, card, *, urgency=None, age_minutes=0):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, "
                "audience_idx) VALUES (%s,%s,0) ON CONFLICT DO NOTHING",
                (TENANT, card))
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, "
                "audience_idx, owner_ref, urgency) VALUES (%s,%s,0,"
                "'ops-lead',%s) RETURNING notice_id", (TENANT, card, urgency))
            notice = str(cur.fetchone()[0])
            if age_minutes:
                cur.execute(
                    "UPDATE spine.notices SET created_at = now() - "
                    "make_interval(mins => %s) WHERE tenant_id = %s AND "
                    "notice_id = %s", (age_minutes, TENANT, notice))
        return notice

    def _tasks(self, card):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT kind, resolved_at IS NULL FROM "
                "spine.escalation_tasks WHERE tenant_id = %s AND "
                "card_id = %s ORDER BY kind", (TENANT, card))
            return cur.fetchall()

    def _stale(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT stale_pending FROM spine.cards WHERE "
                        "tenant_id = %s AND card_id = %s", (TENANT, card))
            return cur.fetchone()[0]

    def _staged(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT literal, payload FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (TENANT, card))
            return cur.fetchall()

    def _sweep(self):
        return sweep_stale(self.conn, tenant_id=TENANT)

    def _task_id(self, card, kind):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT task_id FROM spine.escalation_tasks WHERE "
                "tenant_id = %s AND card_id = %s AND kind = %s AND "
                "resolved_at IS NULL", (TENANT, card, kind))
            return str(cur.fetchone()[0])

    def _sign_in(self):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": SEAT, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    # ── THE FLOOR, FIRED FOR THE FIRST TIME ───────────────────────────
    def test_a_draft_older_than_its_clock_FORCES_a_visible_escalation(self):
        """**FLOOR 4's OPERATIVE CLAUSE, ALIVE.** The 2:14 AM gas leak: a
        drafted notice nobody approves. Before this engine, forever;
        now the clock notices, the task opens, the seal lands, and the
        card cannot quietly close."""
        card = self._card()
        self._draft(card, urgency="urgent", age_minutes=45)  # clock: 30
        out = self._sweep()
        self.assertGreaterEqual(out["notice_tasks"], 1, out)
        self.assertIn(("notice_draft", True), self._tasks(card))
        self.assertTrue(self._stale(card),
                        "the axis did not move — an open escalation that "
                        "blocks nothing is a log line, not a floor")
        staged = self._staged(card)
        self.assertEqual([lit for lit, _ in staged],
                         ["notice.stale_escalated"],
                         f"the seal is wrong or missing: {staged}")
        self.assertEqual(staged[0][1]["_actor"]["type"], "system_job",
                         "the clock is the MACHINE noticing silence — a "
                         "human actor here would claim an act nobody took")

    def test_an_UNCLASSIFIED_draft_gets_the_URGENT_clock(self):
        """0075's NULL means unclassified; the direction of error on an
        unknown band is toward the person waiting — the TIGHT clock."""
        card = self._card()
        self._draft(card, urgency=None, age_minutes=45)  # 30 < 45 < 240
        self._sweep()
        self.assertIn(("notice_draft", True), self._tasks(card))

    def test_a_PENDING_APPROVAL_notice_is_the_SAME_clock(self):
        """**A DOOR CAUGHT THE FIRST CUT SWEEPING `draft` ALONE.** D-081
        ruled the two states one class ("byte-identical… both are
        DRAFT-side"), and the floor's ratified clause — "an approval
        sitting past the campus SLA" — is `pending_approval` literally.
        An undisclosed narrowing of a floor's own clause is the refusal
        class; the cure was one word, witnessed here."""
        card = self._card()
        notice = self._draft(card, urgency="urgent", age_minutes=45)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = "
                        "'pending_approval' WHERE tenant_id = %s AND "
                        "notice_id = %s", (TENANT, notice))
        self._sweep()
        self.assertIn(("notice_draft", True), self._tasks(card))
        self.assertTrue(self._stale(card))

    def test_a_ROUTINE_draft_inside_its_clock_is_NOT_escalated(self):
        """The same 45 minutes that escalates an urgent draft is inside
        the routine clock (240) — the floor is a clock, not a tripwire."""
        card = self._card()
        self._draft(card, urgency="routine", age_minutes=45)
        self._sweep()
        self.assertEqual(self._tasks(card), [])
        self.assertFalse(self._stale(card))

    def test_the_sweep_is_IDEMPOTENT_across_beats(self):
        """An open task means the campus was already told; telling it
        again every beat buries the telling that mattered."""
        card = self._card()
        self._draft(card, urgency="critical", age_minutes=60)
        first = self._sweep()
        second = self._sweep()
        self.assertGreaterEqual(first["notice_tasks"], 1)
        self.assertEqual(
            [k for k, _open in self._tasks(card)], ["notice_draft"],
            "a second sweep duplicated the task")
        self.assertEqual(second["notice_tasks"], 0,
                         "the second sweep re-opened an open clock")
        self.assertEqual(len(self._staged(card)), 1,
                         "the second sweep re-sealed an open clock")

    def test_a_WAITING_card_nobody_moves_is_escalated(self):
        card = self._card(base="triage_review", age_minutes=300)  # 240
        self._sweep()
        self.assertIn(("card_waiting_triage_review", True),
                      self._tasks(card))
        self.assertTrue(self._stale(card))
        staged = self._staged(card)
        self.assertEqual([lit for lit, _ in staged],
                         ["report.stale_escalated"])

    # ── R-1 (the residue arc): the STRAND is retried and timed ────────
    def test_a_STRANDED_card_is_PICKED_by_the_beats_queue(self):
        """**V-M07's still-open half, closed (R-1, 2026-08-28 — the
        cause REWRITTEN per the door's B1: the dirty prompt was
        F-11-cured into triage_review; what rests in `understanding` is
        the CRASH-strand).** `_pending_cards` selected `received` alone,
        so a crash-stranded card sat off the floor queue forever.
        RED-first: pre-change the card is ABSENT from the pick list.
        Scope, named: this witnesses the QUEUE's membership; the pass
        machinery a picked card then rides is witnessed piece-wise in
        test_pipeline (enter-from-understanding, the re-run leg) — not
        re-driven here."""
        from packages.spine.worker import _pending_cards
        card = self._card(base="understanding")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "reporter_ref, source_channel, verification_tier, "
                "content_text, provenance, intake_priority) VALUES "
                "(%s, %s, 'member-str@example.edu', 'member_web', "
                "'unverified', 'the hallway light is out', '{}', "
                "'normal')",
                (TENANT, card))
        picked = _pending_cards(self.conn, tenant_id=TENANT, limit=50)
        self.assertIn(card, [c for c, _ in picked],
                      "a stranded card is invisible to the beat — the "
                      "strand is permanent again")

    def test_a_STRANDED_card_past_the_clock_ESCALATES(self):
        """The crash-strand nobody recovers — §5.7's repeatedly-failing
        class — dead-letters VISIBLY through floor 4's wall: escalated,
        blocking, resolved only by a named human. RED-first: pre-change
        'understanding' was not among the waiting bases and the sweep
        saw nothing."""
        card = self._card(base="understanding", age_minutes=300)
        self._sweep()
        self.assertIn(("card_waiting_understanding", True),
                      self._tasks(card))
        self.assertTrue(self._stale(card))

    def test_R1s_LIMBO_a_stuck_triaged_card_ESCALATES(self):
        """**THE 4AM COUNCIL'S R-1 RULING (2026-08-29): "(a) the
        waiting-clock arm."** The limbo R-1's own door named — a
        narrow-recovered card in unratified-`triaged`, counted by organ
        6, worked by nothing, timed by no clock — joins floor 4's sweep:
        stuck past the ratified 240, a human is told, and the card
        cannot quietly terminal until a named human answers. RED-first:
        pre-change `triaged` was not among the waiting bases."""
        card = self._card(base="triaged", age_minutes=300)
        self._sweep()
        self.assertIn(("card_waiting_triaged", True), self._tasks(card))
        self.assertTrue(self._stale(card))
        fresh = self._card(base="triaged", age_minutes=5)
        self._sweep()
        self.assertNotIn(("card_waiting_triaged", True),
                         self._tasks(fresh),
                         "a card the beat just recovered escalated "
                         "instantly — the clock, not the base, is the law")

    def test_the_SEAL_ADVANCE_gap_takes_the_RULED_narrow_path(self):
        """**walk.py's own law, executed (the R-1 door's B2).** A crash
        between the pipeline's completed seal and the orchestrator's
        advance leaves the card in `understanding` with the event
        staged; walk's residual rules the recovery is
        `_advance_to_triaged` ALONE — a re-run mints the forbidden
        SECOND completed event. RED against the naive retry: the card
        advances to `triaged` with NO second staging row and NO ai_runs
        growth."""
        from packages.spine.worker import _recover_sealed_strand
        card = self._card(base="understanding")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, "
                "'understand.pipeline_completed', %s)",
                (TENANT, card,
                 '{"degraded": false, "_actor": '
                 '{"type": "ai_run", "ref": "understand.pipeline"}}'))
        took = _recover_sealed_strand(self.conn, tenant_id=TENANT,
                                      card_id=card)
        self.assertTrue(took, "the sealed strand was not recognized")
        with self.conn.cursor() as cur:
            cur.execute("SELECT base FROM spine.cards WHERE tenant_id=%s "
                        "AND card_id=%s", (TENANT, card))
            self.assertEqual(cur.fetchone()[0], "triaged",
                             "the ruled narrow advance did not move it")
            cur.execute(
                "SELECT count(*) FROM spine.event_staging WHERE "
                "tenant_id=%s AND card_id=%s AND "
                "literal='understand.pipeline_completed'", (TENANT, card))
            self.assertEqual(cur.fetchone()[0], 1,
                             "a SECOND completed event was minted — the "
                             "exact duplicate walk.py forbids")
            cur.execute("SELECT count(*) FROM spine.ai_runs WHERE "
                        "tenant_id=%s AND card_id=%s", (TENANT, card))
            self.assertEqual(cur.fetchone()[0], 0,
                             "the recovery re-spent provider calls")

    def test_a_PRE_SEAL_strand_is_NOT_narrow_recovered(self):
        """The discriminator's other leg: no completed event ⇒ not the
        gap ⇒ the full re-run is lawful (nothing sealed to duplicate)
        and `_recover_sealed_strand` must decline."""
        from packages.spine.worker import _recover_sealed_strand
        card = self._card(base="understanding")
        self.assertFalse(
            _recover_sealed_strand(self.conn, tenant_id=TENANT,
                                   card_id=card),
            "a pre-seal strand was narrow-advanced past the pass it "
            "still needs")
        with self.conn.cursor() as cur:
            cur.execute("SELECT base FROM spine.cards WHERE tenant_id=%s "
                        "AND card_id=%s", (TENANT, card))
            self.assertEqual(cur.fetchone()[0], "understanding")

    # ── R-2: the ASSIGNMENT-ACK clock (the third arm) ─────────────────
    def _assigned(self, minutes_overdue=0, acked=False):
        from datetime import timedelta, timezone, datetime as dt
        card = self._card(base="active")
        now = dt.now(timezone.utc)
        deadline = now - timedelta(minutes=minutes_overdue)
        from packages.spine.assign.store import assign_card, acknowledge
        assign_card(self.conn, tenant_id=TENANT, card_id=card,
                    assignee_ref="seat-locksmith-day",
                    assigned_by="dispatch.rivera",
                    ack_deadline=deadline,
                    now=now - timedelta(minutes=minutes_overdue + 1))
        if acked:
            acknowledge(self.conn, tenant_id=TENANT, card_id=card,
                        now=now)
        return card

    def test_an_UNACKED_assignment_past_its_deadline_ESCALATES(self):
        """**Q-18's original clause, MEASURED AT LAST (R-2).** The sweep
        performs ②'s ruled `assign_stale`: the task, the ratified
        literal, the wall — clocked by the row's OWN ack_deadline, the
        number a named human set. RED-first: pre-R-2 the arm did not
        exist and the sweep returned no ack_tasks key."""
        card = self._assigned(minutes_overdue=30)
        out = self._sweep()
        self.assertEqual(out.get("ack_tasks"), 1,
                         "the overdue ack was not escalated")
        self.assertIn(("assignment_ack", True), self._tasks(card))
        self.assertTrue(self._stale(card))
        staged = [lit for lit, _ in self._staged(card)]
        self.assertIn("assign.stale_escalated", staged,
                      "②'s ruled literal did not seal")

    def test_an_ACKED_assignment_is_NOT_swept(self):
        card = self._assigned(minutes_overdue=30, acked=True)
        out = self._sweep()
        self.assertEqual(out.get("ack_tasks", 0), 0,
                         "an acknowledged assignment escalated — the "
                         "clock ran past the ack that stopped it")
        self.assertEqual(self._tasks(card), [])

    # ── RULING 74 (2026-09-24): the ROUTED card nobody ASSIGNS — arm 4 ──
    def _sealed_route(self, card, *, ack_deadline=None):
        """Hand-stage the `route.resolved` seal `route_card` leaves — with
        the sealed `ack_deadline` (the machine path) or without one (the
        shape a human's `manual_route` seals). The same fixture class as
        `_card`'s own hand-INSERT: this campus carries no graph."""
        payload = {"owner_ref": "seat-locksmith-day",
                   "_actor": {"type": "system_job", "ref": "route.resolve"}}
        if ack_deadline is not None:
            payload["ack_deadline"] = ack_deadline.isoformat()
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'route.resolved', %s)",
                (TENANT, card, json.dumps(payload)))

    def _routed_payloads(self, card):
        return [p for lit, p in self._staged(card)
                if lit == "report.stale_escalated"]

    def test_a_ROUTED_card_nobody_ASSIGNS_escalates_on_its_SEALED_ack_deadline(
            self):
        """**Founder ruling 74 (2026-09-24): the clock of a routed card
        nobody assigns is the `ack_deadline` `route_card` seals in
        `route.resolved`** — that sealed value's first reader. RED-first:
        pre-arm `(active, owner_assigned)` sat on no clock at all."""
        now = datetime.now(timezone.utc)
        overdue = self._card(base="active")
        self._sealed_route(overdue, ack_deadline=now - timedelta(minutes=30))
        fresh = self._card(base="active")
        self._sealed_route(fresh, ack_deadline=now + timedelta(minutes=30))
        out = self._sweep()
        self.assertEqual(out.get("routed_tasks"), 1, out)
        self.assertIn(("card_waiting_owner_assigned", True),
                      self._tasks(overdue))
        self.assertTrue(self._stale(overdue))
        self.assertEqual(self._tasks(fresh), [],
                         "a card INSIDE its sealed deadline escalated — "
                         "the clock, not the tuple, is the law")
        [payload] = self._routed_payloads(overdue)
        self.assertEqual(payload["clock"], "ack_deadline", payload)
        self.assertEqual(datetime.fromisoformat(payload["deadline"]),
                         now - timedelta(minutes=30),
                         "the payload's deadline is not the sealed value")
        self.assertEqual(payload["card_id"], overdue)
        self.assertEqual(payload["_actor"]["type"], "system_job")
        self.assertNotIn("clock_minutes", payload,
                         "a sealed clock ran and the payload claims the "
                         "240-minute row")

    def test_an_OVERRIDE_routed_card_falls_to_the_RATIFIED_240_minute_row(self):
        """Ruling 74's second clause: a human's override seals
        `route.resolved` with NO deadline (`route/apply.py::override`), so
        the card falls to 0115's ratified `waiting_card_escalation` row by
        BIRTH age (W14-4: no re-zero) — and the payload says which."""
        from packages.spine.route.apply import override
        old = self._card(base="routing_exception", age_minutes=300)
        young = self._card(base="routing_exception", age_minutes=5)
        for card in (old, young):
            override(self.conn, tenant_id=TENANT, card_id=card,
                     owner_ref="seat-locksmith-day", actor_ref=SEAT,
                     reason="placed by hand during the drill")
            with self.conn.cursor() as cur:
                cur.execute("SELECT base, resolve FROM spine.cards WHERE "
                            "tenant_id = %s AND card_id = %s", (TENANT, card))
                self.assertEqual(cur.fetchone(), ("active", "owner_assigned"))
        out = self._sweep()
        self.assertEqual(out["routed_tasks"], 1, out)
        self.assertIn(("card_waiting_owner_assigned", True), self._tasks(old))
        self.assertTrue(self._stale(old))
        self.assertEqual(self._tasks(young), [],
                         "a card inside the 240-minute row escalated")
        [payload] = self._routed_payloads(old)
        self.assertEqual(payload["clock"], "waiting_card_escalation", payload)
        self.assertEqual(payload["clock_minutes"], 240)
        self.assertEqual(payload["card_id"], old)
        self.assertEqual(
            datetime.fromisoformat(payload["deadline"]),
            datetime.fromisoformat(payload["card_created_at"])
            + timedelta(minutes=240),
            "the row's deadline is not birth age plus the ratified number")

    def test_a_FUTURE_sealed_deadline_keeps_an_OLD_card_off_the_row(self):
        """Door 4426's A4(a): the sealed clock REPLACES the 240-minute row;
        the two are never OR-ed. A card 300 minutes old — past the row —
        whose sealed deadline is still ahead is NOT escalated: the row is
        the clock only of a card that carries no seal."""
        card = self._card(base="active", age_minutes=300)
        self._sealed_route(card, ack_deadline=datetime.now(timezone.utc)
                           + timedelta(minutes=30))
        self._sweep()
        self.assertEqual(self._tasks(card), [],
                         "the row fired over a sealed deadline still ahead "
                         "— the two clocks were OR-ed, not chosen")
        self.assertFalse(self._stale(card))

    def test_an_ASSIGNED_card_is_the_ACK_arms_and_never_the_routed_clocks(self):
        """`resolve = 'owner_assigned'` plus NOT EXISTS an open assignment:
        an assigned-but-unacked card stays on the ack arm alone, an
        acknowledged one on neither — with a sealed deadline long past on
        both, so the routed arm had every reason but the law to fire."""
        past = datetime.now(timezone.utc) - timedelta(hours=2)
        assigned = self._assigned(minutes_overdue=0)
        self._sealed_route(assigned, ack_deadline=past)
        acked = self._assigned(minutes_overdue=0, acked=True)
        self._sealed_route(acked, ack_deadline=past)
        self._sweep()
        self.assertNotIn("card_waiting_owner_assigned",
                         [k for k, _open in self._tasks(assigned)],
                         "an ASSIGNED card was clocked by the routed arm")
        self.assertEqual(self._tasks(acked), [])

    def test_the_routed_clock_is_IDEMPOTENT_across_beats(self):
        card = self._card(base="active")
        self._sealed_route(card, ack_deadline=datetime.now(timezone.utc)
                           - timedelta(minutes=1))
        first = self._sweep()
        second = self._sweep()
        self.assertEqual(first["routed_tasks"], 1)
        self.assertEqual(second["routed_tasks"], 0,
                         "the second sweep re-opened an open clock")
        self.assertEqual([k for k, _open in self._tasks(card)],
                         ["card_waiting_owner_assigned"],
                         "a second sweep duplicated the task")
        self.assertEqual(len(self._routed_payloads(card)), 1,
                         "the second sweep re-sealed an open clock")

    # ── THE WALL: stale_pending BLOCKS terminals, at the STORE ────────
    def test_an_OPEN_escalation_BLOCKS_closing_the_card_as_a_409(self):
        """**0115's `stale_blocks_terminals`, FIRED FOR THE FIRST TIME
        EVER.** The statespec always said an open escalation blocks every
        terminal; no store law enforced it and no writer had ever set the
        bit. A stale card refuses `not-campus` until a named human
        answers the clock — then closes cleanly."""
        card = self._card(base="triage_review", age_minutes=300)
        self._sweep()
        self.assertTrue(self._stale(card))
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/not-campus",
                             json={"reason": "the city's road, not ours"})
        self.assertEqual(r.status_code, 409, r.text[:400])
        self.assertIn("escalation", r.json()["detail"],
                      "the refusal did not say WHY in floor 4's own terms")
        # a named human answers the clock — NOW the card may close
        task = self._task_id(card, "card_waiting_triage_review")
        resolve_stale_task(self.conn, tenant_id=TENANT, task_id=task,
                           actor_ref=SEAT,
                           reason="triaged by hand during the drill")
        r2 = self.client.post(f"/api/console/cards/{card}/not-campus",
                              json={"reason": "the city's road, not ours"})
        self.assertEqual(r2.status_code, 200, r2.text[:400])

    # ── THE ANSWER: a named human, a reason, the last-task rule ───────
    def test_resolution_is_NAMED_and_REASONED_and_clears_on_the_LAST_task(
            self):
        """Two open clocks are two debts; paying one does not pay the
        other. And the answer is recorded — resolver + note, all-or-none
        with the timestamp (0115's CHECK)."""
        card = self._card(base="routing_exception", age_minutes=300)
        self._draft(card, urgency="urgent", age_minutes=60)
        # the draft clock needs base=active; this card is routing_exception,
        # so only the CARD clock opens here — open the second kind by hand
        # through the sweep on an active sibling is a different card. Use
        # two kinds on THIS card: the waiting task (sweep) + a hand-opened
        # second kind through the same idempotent writer.
        self._sweep()
        from packages.spine.escalation import _open
        _open(self.conn, tenant_id=TENANT, card_id=card,
              kind="notice_draft", literal="notice.stale_escalated",
              payload={"probe": True})
        kinds = [k for k, o in self._tasks(card) if o]
        self.assertEqual(sorted(kinds),
                         ["card_waiting_routing_exception", "notice_draft"])
        self.assertTrue(self._stale(card))
        t1 = self._task_id(card, "card_waiting_routing_exception")
        resolve_stale_task(self.conn, tenant_id=TENANT, task_id=t1,
                           actor_ref=SEAT, reason="routed by hand")
        self.assertTrue(self._stale(card),
                        "one answered clock cleared BOTH debts")
        t2 = self._task_id(card, "notice_draft")
        resolve_stale_task(self.conn, tenant_id=TENANT, task_id=t2,
                           actor_ref=SEAT, reason="approved by hand")
        self.assertFalse(self._stale(card),
                         "the last answered clock did not clear the axis")
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT resolved_by, resolution_note FROM "
                "spine.escalation_tasks WHERE tenant_id = %s AND "
                "task_id = %s", (TENANT, t1))
            by, note = cur.fetchone()
        self.assertEqual(by, SEAT)
        self.assertEqual(note, "routed by hand")

    def test_an_answer_with_no_NAME_or_no_REASON_or_no_TASK_is_refused(self):
        card = self._card(base="triage_review", age_minutes=300)
        self._sweep()
        task = self._task_id(card, "card_waiting_triage_review")
        with self.assertRaises(ValueError):
            resolve_stale_task(self.conn, tenant_id=TENANT, task_id=task,
                               actor_ref=" ", reason="x")
        with self.assertRaises(ValueError):
            resolve_stale_task(self.conn, tenant_id=TENANT, task_id=task,
                               actor_ref=SEAT, reason="  ")
        resolve_stale_task(self.conn, tenant_id=TENANT, task_id=task,
                           actor_ref=SEAT, reason="answered")
        with self.assertRaises(ValueError):  # already answered
            resolve_stale_task(self.conn, tenant_id=TENANT, task_id=task,
                               actor_ref=SEAT, reason="again")

    # ── THE SURFACE ───────────────────────────────────────────────────
    def test_the_stale_read_is_GATED_and_lists_the_open_clocks(self):
        card = self._card(base="received", age_minutes=300)
        self._sweep()
        self.client.cookies.clear()
        r = self.client.get("/api/console/stale")
        self.assertEqual(r.status_code, 401, r.text[:300])
        self._sign_in()
        r = self.client.get("/api/console/stale")
        self.assertEqual(r.status_code, 200, r.text[:300])
        kinds = {t["kind"] for t in r.json()["tasks"]}
        self.assertIn("card_waiting_received", kinds)
        ages = [t["age_minutes"] for t in r.json()["tasks"]]
        self.assertTrue(all(a >= 0 for a in ages))

    # ── THE ORGAN ─────────────────────────────────────────────────────
    def test_the_beat_carries_the_clock(self):
        """Organ 7 runs on every beat with no seam — 0115 seeds its two
        policy rows, so the clock is configured from migration zero."""
        out = beat(self.conn, tenant_id=TENANT)
        self.assertIn("stale", out)
        self.assertNotIn("stale", out["errors"],
                         f"the clock organ raised: {out['errors']}")
        self.assertIn("notice_tasks", out["stale"])
        self.assertIn("routed_tasks", out["stale"])
        # organ 9 (2026-09-24) rides the same bare beat: no seam, our
        # own store is the port, and it must not raise on this campus.
        self.assertIn("workorder", out)
        self.assertNotIn("workorder", out["errors"],
                         f"the work-order organ raised: {out['errors']}")


if __name__ == "__main__":
    unittest.main()
