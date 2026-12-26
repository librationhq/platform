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

from packages.spine import worker
from packages.spine.statespec.model import Base
from packages.spine.tests import db_util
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
                    self._one_more(card)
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
                    self._one_more(card)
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


if __name__ == "__main__":
    unittest.main()
