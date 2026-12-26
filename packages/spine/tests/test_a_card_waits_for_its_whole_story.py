"""A STEP THAT DECIDES ON A CARD FROM THE CHAIN WAITS FOR THE CARD'S WHOLE STORY.

A fold may stop before a card's newest events (`store/fold.py::FoldStopped`),
and a person may act between the fold and the step that reads it. The chain
then holds half of what happened to the card. Who decides on that half can
close a card over a proof its own confirmation is not in, or route a reading
that a named human has replaced.

HOW THE RULE CAN FAIL, each held here through `worker.beat`:
  W1  a step decides on a card whose own event still waits, or a new step is
      added that does. Every state of the statespec has a card here, and
      every table that names a card is compared, so a new step falls under
      the rule unless it is written into `READS_NO_CHAIN` with its reason.
  W2  the card is dropped instead of held: the pass does not name it, or the
      next pass does not finish what it would have done.
  W3  one card's waiting event holds another card.
  W4  what happens after the step looked, before it took the card's lock, is
      missed: a new event, or another worker's fold.
  W5  cards that wait fill the routing window, and those behind them starve.
  W6  while the chain stands, every pass exports and verifies the whole
      campus and then moves nothing.
  W7  a card is held by what no step reads of it: by those who open its page,
      messages on their way, a clock that rang. The more people it concerns,
      the longer it waits; and a confirmed card waits with its warning.
  W8  a new kind of event that is part of a card's story is not looked for.
  W9  the hold has the wrong name: a person is sent to look for a proof that
      is not missing, or not sent where one is.

Every campus, person and event is fictional; the authority is a local one.
"""
import json
import os
import shutil
import tempfile
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

import psycopg
from fastapi.testclient import TestClient

from packages.spine import worker
from packages.spine.api.app import app
from packages.spine.appeal import READ_ACCESS_ACTS
from packages.spine.statespec.model import CLOSED_LITERALS, REFINEMENT, Base
from packages.spine.store.fold import HOLDS_NO_CARD
from packages.spine.tests import db_util
from packages.spine.tests import test_attestation_source as attestation
from packages.spine.tests import test_terminal_organ as terminal
from packages.spine.tests.local_tsa import _generate_local_tsa
from packages.spine.tests.test_living_loop import FakeMail, FakeWire

NOW = datetime.now(timezone.utc)
HUMAN = {"type": "human", "ref": "fictional-dean"}

#: What a step may write on a card while an event of that card waits: the
#: tables, by the card's state here. Each of these steps reads the card's own
#: rows, which every act writes in one transaction with its event, and never
#: the chain. ANY OTHER CHANGE IS A DECISION ON HALF A STORY.
READS_NO_CHAIN = {
    "owned, no order yet": {"work_orders", "event_staging"},
    "nobody took it": {"cards", "escalation_tasks", "event_staging"},
}

#: EVERY KIND OF EVENT IS SORTED: here, or in the fold's `HOLDS_NO_CARD`. What
#: is here tells what happened to the card, so it is not closed without it: the
#: closing step seals "this is the proof of how it was handled" over these.
STORY = {
    "what was reported and what the system made of it": """
        report.received report.media_stored report.dispositioned
        quarantine.readmitted understand.step_completed understand.abstained
        understand.pipeline_completed understand.pipeline_degraded
        understand.card_landed""",
    "what a named human ratified, and where it went": """
        claim.ratified claim.reratified route.resolved route.exception
        assign.assigned assign.acknowledged assign.reassigned
        assign.acknowledged_on_behalf""",
    "the work": """
        workorder.drafted workorder.pushed workorder.linked
        workorder.status_changed workorder.closed workorder.sync_degraded
        workorder.conflict_detected""",
    "who is in harm's way, and what they were told": """
        impact.assessed impact.reassessed impact.expanded
        impact.danger_flagged notice.drafted notice.approved notice.withdrawn
        notice.rejected notice.dispatched notice.updated notice.corrected
        notice.expired notice.resolved notice.clarify_sent
        notice.addition_dispatched protect.obligation_discharged
        restore_reach.opened restore_reach.resolved correction.issued
        correction.reach_expired""",
    "the danger that goes to a person at once": """
        redirect.deflection_sealed redirect.contact_attempted
        redirect.handoff_confirmed redirect.handoff_progress""",
    "whether it was put right, and who disagreed": """
        verification.class_selected verification.ride_back_sent
        verification.sample_sent verification.confirmed
        verification.unobtainable verification.negative appeal.opened
        appeal.routed appeal.answered""",
    "the card's own moves": """
        card.merged card.reopened card.reterminalized card.proof_finalized""",
    "of the campus, never of a card (0136's `card_scope`), or staged by no "
    "one yet": """
        degrade.entered degrade.exited restore.performed anchor.superseded
        emergency_handoff.artifact_ratified emergency_handoff.artifact_revoked
        access.door_answered access.holder_registered access.export_superseded
        retention.exit_accounting
        delivery.suppressed_shadow delivery.reconciled_send
        delivery.post_gap_attested""",
}

#: The states a control pass moves, and where to.
MOVES = {
    "ratified": "routing_exception",  # this campus has no owner to find
    "verified": "resolved",
    "at the proof gate": "resolved",
    "nobody answered": "closed_unverified",
    "correction done": "resolved",
    "turned away in error": "triaged",
}

#: Refuses, for the event a session names in `test.refuse`, with the SQLSTATE
#: it names there.
_TRIGGER = """
CREATE FUNCTION public.refuse_on_request() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER AS $$
DECLARE code text := NULLIF(current_setting('test.refuse', true), '')::jsonb
                     ->> (NEW.payload->>'mark');
BEGIN
    IF code IS NOT NULL THEN
        RAISE EXCEPTION USING ERRCODE = code, MESSAGE = 'a fictional refusal';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER refuse_on_request BEFORE INSERT ON spine.events
    FOR EACH ROW EXECUTE FUNCTION public.refuse_on_request();
"""


class ACardWaitsForItsWholeStory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute(_TRIGGER)
        tsa = tempfile.mkdtemp(prefix="libration-whole-story-tsa-")
        cls.addClassCleanup(shutil.rmtree, tsa, ignore_errors=True)
        _generate_local_tsa(tsa)
        cls.sign = staticmethod(
            worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})[0])
        cls.ca = Path(tsa, "ca.crt").read_bytes()
        # the closing step's own cards, seated as its tests seat them
        cls.seat = terminal.TheTerminalHolds()

    def setUp(self):
        self._new_campus()

    # ── the campus ───────────────────────────────────────────────────────
    def _new_campus(self):
        self.campus = str(uuid.uuid4())
        self.admin = self._session()
        self.admin.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s, %s, 'Fictional Whole Story Campus', true)",
            (self.campus, f"story-{self.campus[:8]}"))
        self.admin.execute(
            "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
            "VALUES (%s, 'fictional-on-call')", (self.campus,))
        self.admin.execute(
            "INSERT INTO spine.oncall_roster (tenant_id, revision, slot, "
            "seat_ref, endpoint, set_by) VALUES (%s, 1, 'primary', "
            "'fictional-on-call', '+12015550142', 'fictional-dean')",
            (self.campus,))
        release = f"fictional-graph/{self.campus[:8]}"  # no owner in it
        self.admin.execute(
            "INSERT INTO spine.releases (release_id, kind, ratified_by, "
            "ratified_at, note) VALUES (%s, 'graph', 'fictional-dean', "
            "'2026-08-01', 'fictional')", (release,))
        self.admin.execute(
            "INSERT INTO spine.graph_releases (tenant_id, release_id, "
            "ontology_release, compiled_from) VALUES (%s, %s, "
            "'synthetic-campus-ontology/v0', '{}')", (self.campus, release))
        self.conn = self._session()
        self.conn.execute("SET ROLE spine_app")  # the deployed worker's role

    def _session(self):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (self.campus,))
        return conn

    def _q(self, sql, *params):
        return self.admin.execute(sql, params).fetchall()

    def _stage(self, card, literal, **payload):
        self.admin.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, %s, %s)",
            (self.campus, card, literal, json.dumps(payload)))

    def _one_more(self, card):
        """An event that changes nothing about the card but its story."""
        self._stage(card, "understand.pipeline_completed", degraded=False,
                    _actor={"type": "ai_run", "ref": "understand.pipeline"})

    def _half_told(self, card):
        """One more event that the step which moves this card waits for: the
        routing step for a word on the claims, the closing step for any."""
        if self._base(card) == "triaged":
            self._ratify(card, "claim.reratified")
        else:
            self._one_more(card)

    def _card(self, base, resolve="none", protect="none", age=timedelta(0),
              prior=None):
        [(card,)] = self._q(
            "INSERT INTO spine.cards (tenant_id, base, resolve, protect, "
            "prior_terminal, created_at) VALUES (%s, %s, %s, %s, %s, %s) "
            "RETURNING card_id::text",
            self.campus, base, resolve, protect, prior, NOW - age)
        self._one_more(card)
        return card

    def _ratified(self, age=timedelta(0)):
        card = self._card("triaged", age=age)
        self._ratify(card)
        return card

    def _ratify(self, card, literal="claim.ratified", urgency="routine"):
        self._stage(card, literal, issue_class="access.entrance",
                    entities=["entr-fictional-west"], urgency=urgency,
                    safety_adjacent=False, _actor=HUMAN,
                    ratification_reason="Fictional: the door squeaks.")

    def _served(self, base, resolve):
        card = self._card(base, resolve, "protect_complete")
        self.admin.execute(
            "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, "
            "status) VALUES (%s, %s, 0, 'served')", (self.campus, card))
        return card

    def _nobody_answered(self):
        card = self._served("active", "work_done")
        [(report,)] = self._q(
            "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
            "reporter_ref, verification_tier, shield_level, content_text, "
            "provenance, intake_priority) VALUES (%s, %s, 'member_web', "
            "'fictional.reporter@example.edu', 'unverified', 'default', "
            "'fictional entrance issue', '{}', 'normal') "
            "RETURNING report_id", self.campus, card)
        [(approval,)] = self._q(
            "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
            "reason, rendering_hash, artifact) VALUES (%s, %s, "
            "'fictional-dean', 'fictional ride-back', '\\x00'::bytea, "
            "'{}'::jsonb) RETURNING approval_id", self.campus, card)
        self.admin.execute(
            "INSERT INTO spine.ride_back_asks (tenant_id, card_id, report_id, "
            "approval_id, leaf, channel, state, window_ends_at, created_at) "
            "VALUES (%s, %s, %s, %s, 'access.entrance', 'sms', 'lapsed', "
            "%s, %s)", (self.campus, card, report, approval,
                        NOW - timedelta(hours=1), NOW - timedelta(hours=74)))
        return card

    def _a_card_in_each_state(self):
        cards = {
            "ratified": self._ratified(),
            "verified": self._served("active", "verified_resolved"),
            "at the proof gate": self._served("resolved_pending_proof",
                                              "verified_resolved"),
            "nobody answered": self._nobody_answered(),
            "correction done": self.seat._reopened(self.admin, self.campus)[0],
            "turned away in error": self.seat._turned_away(self.admin,
                                                           self.campus),
            "owned, no order yet": self._card("active", "owner_assigned"),
            "nobody took it": self._card("routing_exception",
                                         age=timedelta(days=30)),
            **{base: self._card(base, *axes) for base, axes in {
                "received": (), "understanding": (), "triage_review": (),
                "resolved": ("verified_resolved", "protect_complete"),
                "closed_unverified": ("closed_unverified", "protect_complete"),
                "closed_not_campus": (), "merged": ()}.items()}}
        self.assertEqual({b for (b,) in self._q(
            "SELECT DISTINCT base FROM spine.cards WHERE tenant_id = %s",
            self.campus)}, {b.value for b in Base},
            "a state of the statespec has no card in this campus")
        # the story so far: folded and anchored by the chain step alone
        worker._seal(self.conn, tenant_id=self.campus, sign=self.sign,
                     trusted_ca_pem=self.ca)
        return cards

    def _rows(self, card):
        """Every row in the product's tables that names this card, but the
        chain's own copies of its events."""
        tables = [t for (t,) in self._q(
            "SELECT c.table_name FROM information_schema.columns c "
            "JOIN information_schema.tables t USING (table_schema, table_name)"
            " WHERE c.table_schema = 'spine' AND c.column_name = 'card_id' "
            "AND t.table_type = 'BASE TABLE' AND c.table_name NOT IN "
            "('events', 'card_merkle') ORDER BY 1")]
        self.assertIn("work_orders", tables)
        return {t: sorted(json.dumps(r, sort_keys=True) for (r,) in self._q(
            f"SELECT to_jsonb(x) - 'folded' FROM spine.{t} x "
            "WHERE x.card_id = %s", card)) for t in tables}

    def _changed(self, before, card):
        after = self._rows(card)
        return {t for t in after if after[t] != before[t]}

    def _base(self, card):
        return self._q("SELECT base FROM spine.cards WHERE card_id = %s",
                       card)[0][0]

    def _refuse(self, **codes):
        self.conn.execute("SELECT set_config('test.refuse', %s, false)",
                          (json.dumps(codes),))

    def _beat(self):
        with mock.patch.dict(os.environ,
                             SPINE_SESSION_SECRET="test-session-secret"):
            out = worker.beat(
                self.conn, tenant_id=self.campus, adapter=FakeWire(),
                email_adapter=FakeMail(), sign=self.sign,
                trusted_ca_pem=self.ca,
                window_at=lambda _now: "business_hours",
                claimant="fictional-story-worker")
        # One step has no seam here: understanding, which runs before the
        # fold, on reports.
        self.assertEqual({n for n, r in out.items() if type(r) is dict
                          and set(r) == {"unconfigured"}}, {"understanding"},
                         "a step did not run")
        return out

    @staticmethod
    def _held(out):
        return sorted({h["card_id"] for h in out["terminal"]["held"]}
                      | set(out["ratified"].get("held", ())))

    # ── W1, W2 · every step, a card in every state ───────────────────────
    def test_no_step_decides_on_a_card_whose_own_event_waits(self):
        for code in (None, "40P01", "42501"):  # a passing refusal, a release's
            with self.subTest(code=code):
                self._new_campus()
                cards = self._a_card_in_each_state()
                self._stage(str(uuid.uuid4()), "notice.drafted", mark="first")
                for card in cards.values():
                    self._half_told(card)
                before = {s: self._rows(c) for s, c in cards.items()}
                self._refuse(**({"first": code} if code else {}))
                with mock.patch.object(
                        worker, "verify_export_for_terminal_seal",
                        wraps=worker.verify_export_for_terminal_seal) as proof:
                    out = self._beat()
                self._refuse()
                self.assertEqual(proof.call_count, 0 if code else 1)  # W6
                changed = {s: self._changed(before[s], c)
                           for s, c in cards.items()}
                if code is None:
                    self.assertEqual(out["errors"], {})
                    self.assertEqual({s: t for s, t in changed.items()
                                      if s in READS_NO_CHAIN}, READS_NO_CHAIN)
                else:
                    self.assertEqual(set(out["errors"]), {"chain"}, out)
                    self.assertEqual(
                        {s: t for s, t in changed.items() if t},
                        READS_NO_CHAIN, "a step decided on half a story")
                    self.assertEqual(self._held(out),
                                     sorted(cards[s] for s in MOVES))
                    out = self._beat()
                    self.assertEqual(out["errors"], {})
                self.assertEqual({s: self._base(cards[s]) for s in MOVES},
                                 MOVES, out)
                self.assertEqual(self._held(out), [])

    # ── W3 · only the card itself ────────────────────────────────────────
    def test_a_card_whose_story_is_whole_never_waits_for_another(self):
        cards = self._a_card_in_each_state()
        self._stage(str(uuid.uuid4()), "notice.drafted", mark="first")
        self._one_more(cards["triage_review"])
        self._refuse(first="42501")
        out = self._beat()
        self.assertEqual({s: self._base(cards[s]) for s in MOVES}, MOVES, out)

    # ── W4 · what is staged after the look, before the lock ──────────────
    def _staged_during(self, name, cards):
        """Another session stages an event on each of the cards as the step
        calls `worker.<name>`, then the step goes on."""
        real, told = getattr(worker, name), []

        def staged_first(*args, **kwargs):
            if not told:
                told.extend(cards)
                for card in cards:
                    self._half_told(card)
            return real(*args, **kwargs)

        return mock.patch.object(worker, name, staged_first)

    def test_an_event_staged_after_the_look_holds_the_card_at_its_lock(self):
        for name, states in (
                ("_ratified_claims", ["ratified"]),
                ("_rest_belt", ["verified"]),
                ("verify_export_for_terminal_seal", [
                    "verified", "at the proof gate", "nobody answered",
                    "correction done", "turned away in error"])):
            with self.subTest(during=name):
                self._new_campus()
                cards = self._a_card_in_each_state()
                late = [cards[s] for s in states]
                before = {c: self._base(c) for c in late}
                if name.startswith("verify"):  # the rest is before the export
                    before[cards["verified"]] = "resolved_pending_proof"
                with self._staged_during(name, late):
                    out = self._beat()
                self.assertEqual(out["errors"], {})
                self.assertEqual({c: self._base(c) for c in late}, before)
                self.assertEqual(self._held(out), sorted(late))
                self.assertEqual(
                    {s: self._base(cards[s]) for s in MOVES
                     if s not in states},
                    {s: b for s, b in MOVES.items() if s not in states})
                self._beat()
                self.assertEqual({s: self._base(cards[s]) for s in MOVES},
                                 MOVES)

    def test_a_card_that_waited_at_the_look_never_closes_without_a_proof(self):
        """Every card at the gate waits, so nothing is exported. A second
        worker then folds and anchors what waited, before the first one takes
        the card's lock: the story is whole there, and no proof was made."""
        cards = self._a_card_in_each_state()
        gate = cards["at the proof gate"]
        self._stage(str(uuid.uuid4()), "notice.drafted", mark="first")
        for card in cards.values():
            self._one_more(card)
        self._refuse(first="40P01")
        real, second = worker._source_belt, self._session()

        def sealed_meanwhile(*args):
            worker._seal(second, tenant_id=self.campus, sign=self.sign,
                         trusted_ca_pem=self.ca)
            return real(*args)

        with mock.patch.object(worker, "_source_belt", sealed_meanwhile):
            out = self._beat()
        self.assertEqual(self._base(gate), "resolved_pending_proof")
        self.assertIn(gate, self._held(out))
        self._refuse()
        self._beat()
        self.assertEqual(self._base(gate), "resolved")

    def test_claims_that_a_second_worker_s_fold_replaced_are_not_routed(self):
        """A person ratifies a card again at one of three moments, and a
        second worker folds that before the card is locked: nothing waits
        there any more, and the chain says something else than was read."""
        for moment in ("while the card before it is routed",
                       "before its claims are read",
                       "after its claims were read"):
            with self.subTest(again=moment):
                self._new_campus()
                other = self._ratified(age=timedelta(minutes=1))
                card, second = self._ratified(), self._session()
                again, asked = [], []
                read, route = worker._ratified_claims, worker.route_card

                def a_person(now):
                    if now == moment and not again:
                        again.append(now)
                        self._ratify(card, "claim.reratified", "critical")

                def reading(*args, **kwargs):
                    if kwargs["card_id"] == card:
                        a_person("before its claims are read")
                    return read(*args, **kwargs)

                def routing(*args, **kwargs):
                    if kwargs["card_id"] == other:
                        a_person("while the card before it is routed")
                    else:
                        asked.append(kwargs["urgency"])
                        a_person("after its claims were read")
                        worker._seal(second, tenant_id=self.campus, sign=None)
                    return route(*args, **kwargs)

                with mock.patch.multiple(worker, _ratified_claims=reading,
                                         route_card=routing):
                    out = self._beat()
                    self.assertEqual(
                        (self._base(other), self._base(card)),
                        ("routing_exception", "triaged"), asked)
                    self.assertEqual(out["ratified"]["held"], [card])
                    self._beat()
                self.assertEqual(self._base(card), "routing_exception")
                self.assertEqual(asked[-1], "critical")

    # ── W5 · the routing window ──────────────────────────────────────────
    def test_cards_that_wait_do_not_fill_the_routing_window(self):
        waiting = [self._ratified(age=timedelta(minutes=30 - n))
                   for n in range(worker.RATIFIED_PER_BEAT)]
        young = self._ratified()
        fresh = self._card("triaged", age=timedelta(minutes=1))
        worker._seal(self.conn, tenant_id=self.campus, sign=None)
        self._stage(str(uuid.uuid4()), "notice.drafted", mark="first")
        for card in waiting:
            self._ratify(card, "claim.reratified", "critical")
        self._ratify(fresh)  # its first
        self._refuse(first="40P01")
        out = self._beat()
        self.assertEqual(self._base(young), "routing_exception", out)
        self.assertEqual({self._base(c) for c in (*waiting, fresh)},
                         {"triaged"})
        self.assertEqual(out["ratified"]["held"], [*waiting, fresh])

    # ── W7 · readers, messages, clocks, bookkeeping ──────────────────────
    def _a_live_notice(self, card, readers):
        """A notice out to so many people; the link of each."""
        self.admin.execute(
            "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, "
            "status) VALUES (%s, %s, 1, 'served')", (self.campus, card))
        [(approval,)] = self._q(
            "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
            "reason, rendering_hash, artifact) VALUES (%s, %s, "
            "'fictional-dean', 'the east wing must know', '\\x00'::bytea, "
            "'{}'::jsonb) RETURNING approval_id", self.campus, card)
        [(notice,)] = self._q(
            "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
            "state, owner_ref, approval_id, expiry) VALUES (%s, %s, 1, "
            "'notice_active', 'facilities-day', %s, now() + interval "
            "'2 days') RETURNING notice_id", self.campus, card, approval)
        return [f"/n/{token}" for (token,) in self._q(
            "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
            "recipient_ref, channel, state) SELECT %s, %s, "
            "'fictional-reader-' || n, 'sms', 'gateway_accepted' "
            "FROM generate_series(1, %s) n RETURNING page_token::text",
            self.campus, notice, readers)]

    def _a_pass_in_which(self, they_come, stands):
        """`they_come` after the fold; or before it, and the chain stands.
        The closing step folds once more behind the cards it moved, so then
        it names the standing chain as well, beside its own report."""
        step = worker._terminal

        def after_the_fold(*args, **kwargs):
            they_come()
            return step(*args, **kwargs)

        if not stands:
            with mock.patch.object(worker, "_terminal", after_the_fold):
                out = self._beat()
        else:
            self._stage(str(uuid.uuid4()), "notice.drafted", mark="first")
            they_come()
            self._refuse(first="40P01")
            out = self._beat()
        self.assertEqual(set(out["errors"]),
                         {"chain", "terminal"} if stands else set(),
                         out["errors"])
        return out

    def _waiting(self, card):
        return [w for (w,) in self._q(
            "SELECT literal FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND NOT folded ORDER BY literal",
            self.campus, card)]

    def test_fifty_people_who_open_its_page_hold_no_card(self):
        for stands in (False, True):
            with self.subTest(chain_stands=stands):
                self._new_campus()
                cards = self._a_card_in_each_state()
                read = [cards["ratified"], cards["verified"]]
                links = [link for card in read
                         for link in self._a_live_notice(card, 50)]

                def they_read():
                    with mock.patch.dict(
                            os.environ, SPINE_DATABASE_URL=db_util.DSN,
                            SPINE_TENANT_ID=self.campus):
                        self.assertEqual({TestClient(app).get(link).status_code
                                          for link in links}, {200})
                    # no card closes while its notice is out, read or not
                    self.admin.execute(
                        "UPDATE spine.notices SET state = 'notice_resolved' "
                        "WHERE card_id = ANY(%s::uuid[])", (read,))
                    for card in read:
                        self.assertEqual(self._waiting(card),
                                         ["delivery.page_fetched"] * 50)

                out = self._a_pass_in_which(they_read, stands)
                self.assertEqual([self._base(c) for c in read],
                                 ["routing_exception", "resolved"], out)
                self.assertEqual(self._held(out), [])
                if stands:  # and what they left waits still
                    self.assertEqual([self._waiting(c).count(
                        "delivery.page_fetched") for c in read], [50, 50])

    def test_what_a_step_does_not_read_holds_no_card(self):
        """Every kind that holds no card, on each card a step would move; on
        the confirmed one also what the system and the work order left."""
        kept = [w for w in CLOSED_LITERALS
                if w.startswith(("understand.", "workorder."))]
        for stands in (False, True):
            with self.subTest(chain_stands=stands):
                self._new_campus()
                cards = self._a_card_in_each_state()

                def they_come():
                    for state in MOVES:
                        kinds = [*HOLDS_NO_CARD,
                                 *(kept if state == "ratified" else ())]
                        for literal in kinds:
                            self._stage(cards[state], literal, _actor=HUMAN)
                        self.assertEqual(self._waiting(cards[state]),
                                         sorted(kinds))

                out = self._a_pass_in_which(they_come, stands)
                self.assertEqual(self._held(out), [])
                self.assertEqual({s: self._base(cards[s]) for s in MOVES},
                                 MOVES, out)


class EveryKindOfEventIsSorted(unittest.TestCase):
    # ── W8 ───────────────────────────────────────────────────────────────
    def test_a_new_literal_is_sorted_before_it_can_be_staged(self):
        """`CLOSED_LITERALS` mirrors the schema's own table, which refuses
        any other word (`test_assignment_words.py`)."""
        story = [word for words in STORY.values() for word in words.split()]
        self.assertEqual(
            sorted([*story, *HOLDS_NO_CARD]), sorted(CLOSED_LITERALS),
            "each kind of event is in STORY or in HOLDS_NO_CARD, once. Until "
            "it is sorted a new one holds its card")

    def test_of_the_card_s_own_moves_only_a_clock_holds_nothing(self):
        moves = {word for words in REFINEMENT.values() for word in words}
        self.assertEqual(moves & set(HOLDS_NO_CARD), {
            "report.stale_escalated", "assign.stale_escalated",
            "notice.stale_escalated"})
        self.assertLessEqual(READ_ACCESS_ACTS, set(HOLDS_NO_CARD))


class TheHoldHasItsRightName(attestation.AttestationExport,
                             unittest.TestCase):
    # ── W9 (a selection still staged: `test_attestation_source.py`) ──────
    def test_a_sealed_selection_only_waits_and_is_not_called_unproved(self):
        for base in ("active", "resolved_pending_proof"):
            with self.subTest(base=base):
                card, _ = self._route()
                self._post_attestation(card)
                self._export(card)  # its selection is sealed, its source proved
                self._complete_protect(card)
                self.fixture._q(
                    "UPDATE spine.cards SET base = %s WHERE card_id = %s",
                    base, card)
                self.fixture._q(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES (%s, %s, 'workorder.closed', "
                    "%s)", attestation.fixtures.T, card,
                    json.dumps({"_actor": HUMAN}))
                report = self._finish()
                self.assertEqual(report["resolved"], 0)
                self.assertEqual(
                    [(h["card_id"], h["layer"]) for h in report["held"]],
                    [(card, "unfolded")])
                self._export(card)
                self.assertEqual(self._finish()["resolved"], 1)


if __name__ == "__main__":
    unittest.main()
