"""An approved notice that is not sent, and a record that stands, page the
on-call person once each (`packages/spine/waiting_alarm.py`), on a live
PostgreSQL 18 and as the shipped role `spine_app`.

Every notice is drafted and approved by the product's own acts, and every page
is asked of `worker.beat` unless a test says otherwise. Time is moved by ageing
the database's own stamps, never by waiting. Each test has a campus of its own.
Fictional data only (example.edu, 555-01xx).
"""
from __future__ import annotations

import contextlib
import itertools
import json
import pathlib
import re
import sys
import threading
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import page_delivery, paging, worker  # noqa: E402
from packages.spine.notify import compose, lifecycle  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.budget import SendBudget  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.freeze import set_freeze  # noqa: E402
from packages.spine.notify.provider import (  # noqa: E402
    SendAmbiguous, SendNotAttempted)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver  # noqa: E402

SEAT, ONCALL = "dean-rivera", "warden-kofi"
RELEASE = "waiting-alarm-campus/v1"
OFFICE = lambda _now: "business_hours"  # noqa: E731
NIGHT = lambda _now: "after_hours"  # noqa: E731
#: Two zones; the stop is first seen in office hours in one, at night in the other.
WHEN = (("Asia/Kolkata", (OFFICE, NIGHT)), ("America/Los_Angeles", (NIGHT, OFFICE)))


class Phones:
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM-wa-{client_ref[:8]}"


class Service:
    """A text service on a clock of its own, which is the beat's clock too. It
    `answers`, `hangs` (takes the text and gives no answer in 20 s) or is
    `away`. `pages`: each page it was given a text for, in order; `at`: when,
    in seconds of the beat."""
    wire = "fake"

    def __init__(self):
        self.now, self.began, self.does = 0.0, 0.0, "answers"
        self.pages, self.at = [], []

    def clock(self):
        return self.now

    def open_send(self, *, endpoint, body, client_ref):
        if self.does == "away":
            raise SendNotAttempted("nobody there")
        self._body = body
        return self

    def send(self):
        for page in re.findall(r"\(ref ([0-9a-f-]{36})\)", self._body):
            self.pages.append(page)
            self.at.append(self.now - self.began)
        if self.does == "answers":
            return f"SM-{uuid.uuid4().hex[:12]}"
        self.now += 20
        raise SendAmbiguous("no answer")

    def close(self):
        pass


class Killed(BaseException):
    """The worker's process ends here: nothing in the pass catches it."""


def _alarm():
    from packages.spine import waiting_alarm
    return waiting_alarm


class WaitingAlarm(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        cls.ontology = cls.admin.execute(
            "SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' "
            "LIMIT 1").fetchone()[0]
        cls.admin.execute(
            "INSERT INTO spine.releases (release_id, kind, ratified_by, "
            "ratified_at, note) VALUES (%s, 'graph', 'founder (fictional)', "
            "'2026-11-24', 'the waiting-alarm campus')", (RELEASE,))
        cls._phone = itertools.cycle(range(100, 200))   # 555-01xx

    # ── the campus ───────────────────────────────────────────────────────
    def setUp(self):
        self.t = self._campus()

    def _campus(self, zone="America/New_York", contact=True):
        t = str(uuid.uuid4())
        self.admin.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
        self.admin.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic, timezone) VALUES (%s, %s, 'Waiting College', true, %s)",
            (t, "waiting-" + t[:13], zone))
        self.admin.execute(
            "INSERT INTO spine.graph_releases (tenant_id, release_id, "
            "ontology_release, compiled_from) VALUES (%s, %s, %s, %s)",
            (t, RELEASE, self.ontology,
             '{"source":"synthetic fixture","ingestion_run":"wa"}'))
        seed_approver(self.admin, t, SEAT)
        seed_approver(self.admin, t, ONCALL)
        if contact:
            self._contact(t)
        return t

    def _contact(self, t):
        self.admin.execute(
            "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
            "VALUES (%s, %s)", (t, ONCALL))

    def _worker(self, t=None, zone="UTC"):
        """A worker's connection: autocommit, `spine_app`, one campus."""
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false), "
                     "set_config('TimeZone', %s, false)", (t or self.t, zone))
        conn.execute("SET ROLE spine_app")
        return conn

    def _drafted(self, urgency="urgent", people=1, t=None, email=False):
        t, now = t or self.t, datetime.now(timezone.utc)
        tag = uuid.uuid4().hex[:8].translate(
            str.maketrans("0123456789", "ghijklmnop"))
        self.admin.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
        self.admin.execute(
            "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
            "ontology_release, node_id, node_type, label, epistemic_class, "
            "provenance) VALUES (%s, %s, %s, %s, 'space', 'Waiting Hall', "
            "'asserted_fact', '{\"source_document\":\"plan.pdf\"}')",
            (t, RELEASE, self.ontology, f"space-{tag}"))
        card = str(self.admin.execute(
            "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
            "RETURNING card_id", (t,)).fetchone()[0])
        for i in range(people):
            ref = f"wa-{tag}-{chr(97 + i)}"
            self.admin.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                (t, ref, f"space-{tag}", now - timedelta(days=30),
                 now - timedelta(hours=1), now))
            ways = [("sms", f"+1201555{next(self._phone):04d}")]
            if email:
                ways.append(("email", f"{ref}@example.edu"))
            for channel, endpoint in ways:
                self.admin.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                    "channel, endpoint, source, as_of, mirrored_at) VALUES "
                    "(%s, %s, %s, %s, 'sis.contacts', %s, %s)",
                    (t, ref, channel, endpoint, now - timedelta(hours=1), now))
        out = assess_and_draft(self.admin, tenant_id=t, card_id=card,
                               entities=[f"space-{tag}"], owner_ref=SEAT,
                               now=now, urgency=urgency)
        self.assertEqual(out["recipient_count"], people)
        return str(out["notice_id"]), card

    def _approved(self, urgency="urgent", minutes=6, t=None, **how):
        """A notice a person approved `minutes` ago."""
        notice, card = self._drafted(urgency, t=t, **how)
        self._approve(notice, t=t, minutes=minutes)
        return notice, card

    def _approve(self, notice, t=None, minutes=6):
        with self._worker(t) as conn:
            approval = record_approval(
                conn, tenant_id=t or self.t, notice_id=notice,
                approver_ref=SEAT, reason="the outage affects this hall")
        self._set("approvals", "approved_at", minutes, "approval_id", approval)

    # ── time and hostile rows, by the superuser ─────────────────────────
    @contextlib.contextmanager
    def _unguarded(self, *tables):
        """The tables' own guards off for one transaction, and back as they
        were: what a clock or a hand did to a row, no product act can."""
        with self.admin.transaction():
            was = [(table, name, mode) for table in tables
                   for name, mode in self.admin.execute(
                       "SELECT tgname, tgenabled FROM pg_trigger WHERE "
                       "tgrelid = %s::regclass AND NOT tgisinternal",
                       (f"spine.{table}",)).fetchall()]
            for table, name, _mode in was:
                self.admin.execute(
                    f"ALTER TABLE spine.{table} DISABLE TRIGGER {name}")
            yield
            self.admin.execute("SET CONSTRAINTS ALL IMMEDIATE")
            for table, name, mode in was:
                self.assertIn(mode, ("A", "O"))
                self.admin.execute(
                    f"ALTER TABLE spine.{table} ENABLE "
                    f"{'ALWAYS ' if mode == 'A' else ''}TRIGGER {name}")

    def _set(self, table, column, minutes, key, value):
        """`column` to so many minutes ago, or to the timestamp given."""
        when = minutes if isinstance(minutes, str) else f"{-minutes} minutes"
        how = "%s::timestamptz" if when.endswith("infinity") else (
            "now() + %s::interval")
        with self._unguarded(table):
            n = self.admin.execute(
                f"UPDATE spine.{table} SET {column} = {how} "
                f"WHERE {key}::text = %s", (when, str(value))).rowcount
        self.assertGreater(n, 0)

    def _staged(self, minutes, t=None, card=None):
        """One harmless staged event, `minutes` old, on a card or on none."""
        return str(self.admin.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload, created_at) VALUES (%s, %s, 'page.sent', %s, "
            "now() - make_interval(mins => %s)) RETURNING staging_id",
            (t or self.t, card, json.dumps({
                **({} if card else {"scope": "system"}),
                "page_id": str(uuid.uuid4()),
                "subject_kind": "observer_silent",
                "_actor": {"type": "system_job", "ref": "test"}}),
             minutes)).fetchone()[0])

    @contextlib.contextmanager
    def _refused(self, table, when, sqlstate="53100"):
        """The database refuses a write to `table` with `sqlstate` when `when`
        is true of the new row."""
        name = "wa_" + uuid.uuid4().hex[:8]
        self.admin.execute(
            f"CREATE FUNCTION spine.{name}() RETURNS trigger LANGUAGE plpgsql "
            f"AS $$ BEGIN IF {when} THEN RAISE EXCEPTION USING ERRCODE = "
            f"'{sqlstate}', MESSAGE = 'refused by the test'; END IF; "
            "RETURN NEW; END $$")
        self.admin.execute(
            f"CREATE TRIGGER {name} BEFORE INSERT OR UPDATE ON spine.{table} "
            f"FOR EACH ROW EXECUTE FUNCTION spine.{name}()")
        try:
            yield
        finally:
            self.admin.execute(f"DROP TRIGGER {name} ON spine.{table}")
            self.admin.execute(f"DROP FUNCTION spine.{name}()")

    def _stopped(self, t=None):
        """A chain that takes nothing in: its head cannot move."""
        return self._refused("chain_state", "NEW.head_seq > 0 AND "
                             f"NEW.tenant_id = '{t or self.t}'")

    # ── what the campus sees ─────────────────────────────────────────────
    def _beats(self, n=1, conn=None, t=None, hours=NIGHT, **seams):
        conn = conn or self._worker(t)
        start = datetime.now(timezone.utc)
        return [worker.beat(conn, tenant_id=t or self.t, window_at=hours,
                            now=start + timedelta(seconds=30 * i), **seams)
                for i in range(n)]

    def _pages(self, t=None):
        """Every page of the campus, whatever its kind: (kind, card, the
        notice its seal names or `record`)."""
        return self.admin.execute(
            "SELECT p.subject_kind, p.card_id::text, "
            "  COALESCE(s.payload->>'notice_id', s.payload->>'waiting') "
            "FROM spine.pages p LEFT JOIN spine.event_staging s "
            "  ON s.tenant_id = p.tenant_id AND s.literal = 'page.sent' "
            "  AND s.payload->>'page_id' = p.page_id::text "
            "WHERE p.tenant_id = %s ORDER BY p.sent_at, p.page_id",
            (t or self.t,)).fetchall()

    def _only(self, notice, card, t=None):
        self.assertEqual(self._pages(t), [("harm_risk_notify", card, notice)])

    # ── 1 · red on main ──────────────────────────────────────────────────
    def test_each_stop_pages_once_in_fifty_passes(self):
        """A notice approved and never armed (no channel is configured), one
        whose claim has run out, and a chain that takes nothing in."""
        for zone, hours in WHEN:
            t = self._campus(zone)
            never, its_card = self._approved(t=t)
            lost, lost_card = self._approved(t=t, people=6)
            self._claimed(lost, t)
            self._staged(6, t)
            conn = self._worker(t, zone)
            with self._stopped(t):
                for window in hours:
                    self._beats(25, conn, t, window)
            pages = self._pages(t)
            for stop in ((never, its_card), (lost, lost_card),
                         ("record", None)):
                with self.subTest(zone=zone, first=hours[0](None),
                                  stop=stop[0]):
                    self.assertEqual(
                        [(kind, card) for kind, card, what in pages
                         if what == stop[0]], [("harm_risk_notify", stop[1])])
            self.assertEqual(len(pages), 3)

    def _claimed(self, notice, t=None):
        self.admin.execute(
            "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
            "payload_ref, claimed_epoch, state, claimant, claimed_at, "
            "lease_expires_at) VALUES (%s, 'notice.dispatch', %s, '{}', "
            "'claimed', 'a worker that is gone', now() - interval '61 minutes',"
            " now() - interval '1 hour')",
            (t or self.t, json.dumps({"notice_id": notice})))

    def test_a_lost_claim_pages_on_a_campus_that_sends(self):
        notice, card = self._approved(people=6)
        self._claimed(notice)
        self._beats(3, adapter=Phones())
        self._only(notice, card)

    def test_one_event_the_database_refuses_is_never_silent_while_it_stands(
            self):
        """SQLSTATE 53100 for this event only, on every pass; it belongs to no
        card, or to one. A fold that leaves the event where it is stands, and
        pages once at any hour. A fold that files it and goes on does not
        stand: its own page, outside office hours only, is the quarantine's."""
        for hours in (OFFICE, NIGHT):
            for on_a_card in (False, True):
                with self.subTest(hours=hours(None), on_a_card=on_a_card):
                    t = self._campus()
                    card = self._drafted(t=t)[1] if on_a_card else None
                    self._beats(1, t=t, hours=hours)
                    event = self._staged(0, t, card)
                    with self._refused("events", "NEW.payload->>'page_id' = "
                                       f"'{self._page_id(event)}'"):
                        self._beats(1, t=t, hours=hours)
                        self._set("event_staging", "created_at", 6,
                                  "staging_id", event)
                        self._staged(0, t)
                        self._beats(8, t=t, hours=hours)
                    filed = self.admin.execute(
                        "SELECT folded FROM spine.event_staging "
                        "WHERE staging_id = %s", (event,)).fetchone()[0]
                    self.assertEqual(
                        [kind for kind, _c, _w in self._pages(t)],
                        (["fold_quarantine"] if hours is NIGHT else [])
                        if filed else ["harm_risk_notify"])

    def _page_id(self, staging_id):
        return self.admin.execute(
            "SELECT payload->>'page_id' FROM spine.event_staging "
            "WHERE staging_id = %s", (staging_id,)).fetchone()[0]

    # ── 2 · what else is a notice that has not started ───────────────────
    def test_a_person_whose_text_was_never_tried_pages_though_others_have_it(
            self):
        """Sent to two; the third's row still waits, and no attempt was made."""
        notice, card = self._approved(people=3, minutes=0)
        self._beats(adapter=Phones())
        self.assertEqual(self._pages(), [])
        self._waits_again(notice, "sms", 6, people=1)
        self._beats(3)
        self._only(notice, card)

    def _waits_again(self, notice, channel, minutes, people=None, state="queued",
                     deferred=None):
        """Rows as they are before any attempt, `minutes` old. The email row
        is added here: this campus sends texts only."""
        with self._unguarded("delivery_projections"):
            if channel == "email":
                self.admin.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, endpoint, state) "
                    "SELECT tenant_id, notice_id, recipient_ref, 'email', "
                    "  recipient_ref || '@example.edu', 'queued' "
                    "FROM spine.delivery_projections d WHERE notice_id = %s "
                    "  AND channel = 'sms' AND NOT EXISTS (SELECT 1 FROM "
                    "    spine.delivery_projections e WHERE e.notice_id = "
                    "    d.notice_id AND e.channel = 'email')", (notice,))
            changed = self.admin.execute(
                "UPDATE spine.delivery_projections SET state = %s, "
                "attempt_count = 0, receipt_ref = NULL, accepted_at = NULL, "
                "created_at = now() - make_interval(mins => %s), "
                "deferred_until = now() + make_interval(mins => %s) "
                "WHERE delivery_id IN (SELECT delivery_id FROM "
                "  spine.delivery_projections WHERE notice_id = %s "
                "  AND channel = %s ORDER BY recipient_ref LIMIT %s)",
                (state, minutes, deferred, notice, channel, people)).rowcount
        self.assertGreater(changed, 0)

    def test_her_second_channel_waiting_behind_a_text_is_silent(self):
        notice, _card = self._approved(people=1, minutes=0, email=True)
        self._beats(adapter=Phones())
        self._waits_again(notice, "email", 30)
        self._beats(3)
        self.assertEqual(self._pages(), [])

    def test_her_only_open_channel_waiting_pages_and_a_later_one_does_not(self):
        """Her number is suppressed, her email waits: she has nothing yet. An
        email that is not due is not late."""
        notice, card = self._approved(people=1, minutes=0, email=True)
        self._beats(adapter=Phones())
        self._waits_again(notice, "sms", 30, state="endpoint_suppressed")
        self._waits_again(notice, "email", 30, deferred=20)
        self._beats(3)
        self.assertEqual(self._pages(), [])
        self._waits_again(notice, "email", 30, deferred=-6)
        self._beats(3)
        self._only(notice, card)

    def test_a_text_that_failed_is_no_start_while_her_email_waits(self):
        """The carrier refused her number for good; nothing else has left."""
        notice, card = self._approved(people=1, minutes=0, email=True)
        self._beats(adapter=Phones())
        self._waits_again(notice, "email", 30)
        self._beats(3)
        self.assertEqual(self._pages(), [])
        with self._unguarded("delivery_projections"):
            self.admin.execute("UPDATE spine.delivery_projections SET "
                               "state = 'failed' WHERE notice_id = %s "
                               "AND channel = 'sms'", (notice,))
        self._beats(3)
        self._only(notice, card)

    def test_a_text_sent_back_for_a_second_try_has_started(self):
        notice, _card = self._approved(people=1, minutes=0)
        self._beats(adapter=Phones())
        self._waits_again(notice, "sms", 30)
        with self._unguarded("delivery_projections"):
            self.admin.execute("UPDATE spine.delivery_projections SET "
                               "attempt_count = 1 WHERE notice_id = %s",
                               (notice,))
        self._beats(3)
        self.assertEqual(self._pages(), [])

    def test_a_notice_refused_at_the_limit_of_people_pages(self):
        """Signed, and refused at the door on every pass: its own audience is
        over the limit, or it is over it together with what the campus sent in
        the last 24 hours. The limit is 2 people here, not 150."""
        with self._limit(2):
            for sent_before, people in ((0, 3), (2, 1)):
                with self.subTest(sent_before=sent_before, people=people):
                    t, phones = self._campus(), Phones()
                    if sent_before:
                        self._approved(t=t, minutes=0, people=sent_before)
                        self._beats(t=t, adapter=phones)
                    notice, card = self._approved(t=t, minutes=0, people=people)
                    self._beats(2, t=t, adapter=phones)
                    self.assertEqual(self._named(notice, t), [])
                    state, approval = self.admin.execute(
                        "SELECT state, approval_id FROM spine.notices "
                        "WHERE notice_id = %s", (notice,)).fetchone()
                    self.assertEqual(state, "approved")
                    self._set("approvals", "approved_at", 6, "approval_id",
                              approval)
                    self._beats(5, t=t, adapter=phones)
                    self.assertEqual(self._named(notice, t),
                                     [("harm_risk_notify", card)])
                    self.assertEqual(len(phones.sent), sent_before)

    def _named(self, notice, t):
        return [(kind, card) for kind, card, what in self._pages(t)
                if what == notice]

    @contextlib.contextmanager
    def _limit(self, people):
        def put(n):
            with self._unguarded("send_policy"):
                self.admin.execute(
                    "UPDATE spine.send_policy SET value = jsonb_set(value, "
                    "'{cap}', to_jsonb(%s::int)) WHERE policy_key = "
                    "'blast_radius_cap'", (n,))
        was = self.admin.execute(
            "SELECT (value->>'cap')::int FROM spine.send_policy WHERE "
            "policy_key = 'blast_radius_cap'").fetchone()[0]
        put(people)
        try:
            yield
        finally:
            put(was)

    def test_no_urgency_counts_as_urgent_and_critical_pages(self):
        for urgency in (None, "critical"):
            with self.subTest(urgency=urgency):
                t = self._campus()
                notice, card = self._approved(urgency, t=t)
                self._beats(2, t=t)
                self._only(notice, card, t)

    def test_the_page_reaches_the_phone(self):
        t, phones, phone = self._campus(), Phones(), "+12015550199"
        self.admin.execute(
            "INSERT INTO spine.oncall_roster (tenant_id, revision, slot, "
            "seat_ref, endpoint, set_by) VALUES (%s, 1, 'primary', %s, %s, "
            "'fixture')", (t, ONCALL, phone))
        notice, _card = self._approved(t=t)
        self._claimed(notice, t)
        self._staged(6, t)
        with self._stopped(t):
            self._beats(3, t=t, adapter=phones)
        self.assertEqual(phones.sent.count(phone), 2)

    # ── 3 · silent ───────────────────────────────────────────────────────
    def test_a_fresh_approval_a_routine_one_and_a_draft_are_silent(self):
        self._approved(minutes=4)
        self._approved("routine", minutes=60)
        self._approved("elevated", minutes=60)
        self._drafted()
        self._beats(3)
        self.assertEqual(self._pages(), [])

    def test_a_notice_that_ended_is_silent(self):
        withdrawn, _ = self._approved()
        lifecycle.withdraw_from_approved_notice(
            self._worker(), tenant_id=self.t, notice_id=withdrawn,
            actor_ref=SEAT, reason="the power is back on")
        rejected, _ = self._drafted()
        lifecycle.reject_notice(
            self._worker(), tenant_id=self.t, notice_id=rejected,
            actor_ref=SEAT, reason="the wrong hall")
        sent, _ = self._approved(minutes=0)
        self._beats(adapter=Phones())
        self._waits_again(sent, "sms", 30)
        lifecycle.resolve_notice(
            self._worker(), tenant_id=self.t, notice_id=sent, actor_ref=SEAT,
            reason="the power is back on")
        self._beats(3)
        self.assertEqual(self._pages(), [])
        self.assertEqual(self._open_clocks(), 0)

    def _open_clocks(self, t=None):
        return self.admin.execute(
            "SELECT count(*) FROM spine.harm_risk_episodes WHERE tenant_id = %s "
            "AND resolved_at IS NULL", (t or self.t,)).fetchone()[0]

    def test_a_card_cannot_close_over_an_approved_notice(self):
        """Why `waiting_alarm` does not read the card's state."""
        _notice, card = self._approved()
        with self.assertRaises(psycopg.errors.CheckViolation):
            with self._worker() as conn:
                conn.execute("UPDATE spine.cards SET base = "
                             "'closed_unverified' WHERE card_id = %s", (card,))

    def test_a_freeze_is_silent_and_for_five_minutes_after_it(self):
        for scope in (True, False):
            with self.subTest(campus=scope):
                t = self._campus()
                notice, card = self._approved(t=t, minutes=60)
                self._freeze(True, t if scope else None)
                try:
                    self._beats(3, t=t)
                    self.assertEqual(self._pages(t), [], "under the freeze")
                finally:
                    self._freeze(False, t if scope else None)
                self._beats(3, t=t)
                self.assertEqual(self._pages(t), [], "just after the freeze")
                self._lifted(4, t if scope else None)
                self._beats(3, t=t)
                self.assertEqual(self._pages(t), [], "4 minutes after")
                self._lifted(6, t if scope else None)
                self._beats(3, t=t)
                self._only(notice, card, t)

    def test_a_missing_freeze_switch_is_a_freeze(self):
        """The older alarm rings for the switch itself, and names no notice."""
        notice, card = self._approved()
        with self._unguarded("send_policy"):
            switch = self.admin.execute(
                "DELETE FROM spine.send_policy p WHERE policy_key = "
                "'global_send_freeze' RETURNING to_jsonb(p)").fetchone()[0]
        try:
            self._beats(2)
            self.assertEqual(self._named(notice, self.t), [])
        finally:
            with self._unguarded("send_policy"):
                self.admin.execute(
                    "INSERT INTO spine.send_policy SELECT * FROM "
                    "jsonb_populate_record(NULL::spine.send_policy, %s)",
                    (json.dumps(switch),))
        self._beats(2)
        self.assertEqual(self._named(notice, self.t),
                         [("harm_risk_notify", card)])

    def _freeze(self, frozen, t):
        set_freeze(self.admin, actor_ref=SEAT, reason="a drill",
                   frozen=frozen, tenant_id=t)

    def _lifted(self, minutes, t):
        if t is None:
            self._set("send_policy", "updated_at", minutes, "policy_key",
                      "global_send_freeze")
        else:
            self._set("tenant_send_freeze", "updated_at", minutes, "tenant_id",
                      t)

    def test_a_correction_nobody_has_armed_waits_by_rule(self):
        notice, card = self._drafted()
        with self._unguarded("notices"):
            self.admin.execute("UPDATE spine.notices SET harm_correction = true "
                               "WHERE notice_id = %s", (notice,))
            approval = self.admin.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref,"
                " reason, rendering_hash, artifact, approved_at) VALUES "
                "(%s, %s, %s, 'we told the wrong hall', 'x', '{}', "
                "now() - interval '1 hour') RETURNING approval_id",
                (self.t, card, SEAT)).fetchone()[0]
            self.admin.execute(
                "UPDATE spine.notices SET state = 'approved', approval_id = %s "
                "WHERE notice_id = %s", (approval, notice))
        with self._worker() as conn, conn.cursor() as cur:
            _alarm().watch(cur, tenant_id=self.t, notice_ids=[notice])
        self._beats(3)
        self.assertEqual(self._pages(), [])
        with self._unguarded("notices"):   # armed by a person, then lost
            self.admin.execute("UPDATE spine.notices SET expiry = now() + "
                               "interval '1 day' WHERE notice_id = %s",
                               (notice,))
        self._claimed(notice)
        self._beats(3)
        self._only(notice, card)

    def test_a_chain_that_moves_is_silent(self):
        self._staged(4)
        with self._stopped():
            self._beats(3)
        self.assertEqual(self._pages(), [])
        self._beats(3)
        self.assertEqual(self._pages(), [])

    # ── 4 · one page for one stop, and a second for a second ─────────────
    def test_a_notice_approved_again_is_a_new_stop(self):
        notice, card = self._approved()
        self._beats(3)
        self._only(notice, card)
        with self._unguarded("notices"):   # `reassess_notice`'s own move
            self.admin.execute(
                "UPDATE spine.notices SET state = 'pending_approval', "
                "approval_id = NULL WHERE notice_id = %s", (notice,))
        self._approve(notice)
        self._beats(3)
        self.assertEqual(self._pages(),
                         [("harm_risk_notify", card, notice)] * 2)

    def test_a_freeze_does_not_make_one_stop_two(self):
        notice, card = self._approved()
        self._beats(2)
        self._freeze(True, self.t)
        self._beats(2)
        self._freeze(False, self.t)
        self._beats(2)
        self._lifted(6, self.t)
        self._beats(2)
        self._only(notice, card)

    def test_a_person_who_joins_later_and_waits_is_a_new_stop(self):
        notice, card = self._approved(people=2)
        self._beats(2)
        self._only(notice, card)
        self._beats(2, adapter=Phones())
        self.assertEqual(self.admin.execute(
            "SELECT state FROM spine.notices WHERE notice_id = %s",
            (notice,)).fetchone()[0], "notice_active")
        self._waits_again(notice, "sms", 6, people=1)
        self._beats(3)
        self.assertEqual(self._pages(),
                         [("harm_risk_notify", card, notice)] * 2)

    def test_a_chain_that_stops_twice_pages_twice(self):
        for stop in (1, 2):
            self._staged(6)
            with self._stopped():
                self._beats(5)
            self.assertEqual(self._pages(),
                             [("harm_risk_notify", None, "record")] * stop)
            self._beats(2)
            self.assertEqual(self._open_clocks(), 0)

    def test_the_next_event_of_a_standing_chain_is_the_same_stop(self):
        """The oldest is given up, and the one behind it waits as long."""
        first = self._staged(9)
        self._staged(6)
        with self._stopped():
            self._beats(3)
            with self._unguarded("event_staging"):
                self.admin.execute("UPDATE spine.event_staging SET folded = "
                                   "true WHERE staging_id = %s", (first,))
            self._beats(3)
        self.assertEqual(self._pages(), [("harm_risk_notify", None, "record")])

    def test_an_event_stamped_a_day_ahead_is_one_stop_not_many(self):
        """No fold takes it for a day. Fresh events that come and go beside it
        neither end the stop nor begin another. A chain that stands beside it
        is another, and one that stands again after it moved a third."""
        self._staged(-60 * 24)
        for _ in range(4):
            self._beats()
            self._staged(0)
            self._beats()
        self.assertEqual(self._pages(), [("harm_risk_notify", None, "record")])
        for stops in (2, 3):
            with self._stopped():
                self._staged(6)
                self._beats(10)
            self.assertEqual(self._pages(),
                             [("harm_risk_notify", None, "record")] * stops)
            self._beats(2)

    def test_a_chain_that_moved_and_stands_again_is_told_again(self):
        """No look in between has found the chain in order."""
        for stops in (1, 2, 3):
            self._staged(6)
            with self._stopped():
                self._beats(5)
                self.assertEqual(
                    self._pages(),
                    [("harm_risk_notify", None, "record")] * stops)
            worker.fold_staging(self._worker(), tenant_id=self.t)

    def test_a_stop_whose_events_were_filed_is_over(self):
        """Nothing entered the chain, and nothing waits any more."""
        for minutes in (6, -60 * 24):
            with self.subTest(minutes=minutes):
                t = self._campus()
                with self._stopped(t):
                    for stops in (1, 2):
                        self._staged(minutes, t)
                        self._beats(3, t=t)
                        self.assertEqual(
                            self._pages(t),
                            [("harm_risk_notify", None, "record")] * stops)
                        with self._unguarded("event_staging"):
                            self.admin.execute(
                                "UPDATE spine.event_staging SET folded = true "
                                "WHERE tenant_id = %s", (t,))
                        self._beats(1, t=t)

    def test_two_workers_on_a_slow_chain_do_not_ring_each_time(self):
        """Each fold takes in an event of 6 minutes, after both have looked."""
        one, two = self._worker(), self._worker()
        for pages, looks in ((1, (one, two)),) * 4 + ((2, (one, two, one)),):
            self._staged(6)
            for conn in looks:
                _alarm().record_stands(conn, tenant_id=self.t)
            self.assertEqual(len(self._record_pages()), pages)
            worker.fold_staging(one, tenant_id=self.t)

    def _record_pages(self):
        return [page for page in self._pages() if page[2] == "record"]

    def _waiting_events(self):
        return self.admin.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND folded = false", (self.t,)).fetchone()[0]

    def test_a_stop_is_told_beside_one_event_stamped_ahead(self):
        self._staged(-60 * 24)
        self._beats(3)
        self.assertEqual(len(self._record_pages()), 1)
        self._staged(0)
        self._beats(2)
        self.assertEqual(self._waiting_events(), 1,
                         "the chain moves: only the odd stamp waits")
        with self._stopped():
            self._staged(6)
            self._beats(10)
            self.assertEqual(len(self._record_pages()), 2,
                             "the chain stopped for good and nobody was told")

    def test_a_stop_is_told_after_a_clock_that_jumped_for_one_act(self):
        notice, _card = self._drafted()
        conn = self._worker()
        try:
            db_util.step_clock(86400, conn, self.admin)
            lifecycle.reject_notice(conn, tenant_id=self.t, notice_id=notice,
                                    actor_ref=SEAT, reason="the wrong hall")
        finally:
            db_util.reset_clock(conn, self.admin)
        self._beats(3)
        self.assertEqual(len(self._record_pages()), 1)
        with self._stopped():
            self._staged(6)
            self._beats(10)
            self.assertEqual(len(self._record_pages()), 2)

    def test_a_stop_is_told_after_passes_slower_than_five_minutes(self):
        """Every pass finds an event of 6 minutes and folds it: the chain moves
        on every pass."""
        for _ in range(4):
            self._staged(6)
            self._beats(1)
            self.assertEqual(self._waiting_events(), 0,
                             "the chain took everything in")
        with self._stopped():
            self._staged(6)
            self._beats(10)
            self.assertEqual(len(self._record_pages()), 2)

    # ── 5 · not silenced by another alarm, and silencing none ────────────
    def test_each_notice_has_a_page_of_its_own(self):
        """Beside the older alarm's one page, and also when it comes later."""
        first = [self._approved()[0] for _ in range(3)]
        for notice in first:
            self._claimed(notice)
        self._beats(5)
        self.assertEqual(sorted(w for _k, _c, w in self._pages() if w),
                         sorted(first))
        self.assertEqual(len(self._pages()), 4)
        later, _ = self._approved()
        self._beats(5)
        self.assertEqual(sorted(w for _k, _c, w in self._pages() if w),
                         sorted([*first, later]))
        self.assertEqual(len(self._pages()), 5)

    def test_five_of_these_pages_leave_the_older_alarm_its_own(self):
        for _ in range(5):
            self._claimed(self._approved()[0])
        with mock.patch.object(worker, "_page_lane", return_value={}):
            self._beats()
        self.assertEqual(len(self._pages()), 5)
        self._beats()
        self.assertEqual(len([w for _k, _c, w in self._pages() if w is None]),
                         1, "the older alarm was held back by these pages")

    def _storm(self, t):
        """A thousand urgent notices, approved 7 minutes ago and longer."""
        _notice, card = self._drafted(t=t)
        with self._unguarded("approvals", "notices"):
            self.admin.execute(
                "WITH a AS (INSERT INTO spine.approvals (tenant_id, card_id, "
                "  approver_ref, reason, rendering_hash, artifact, approved_at)"
                "  SELECT %(t)s, %(c)s, 'dean-rivera', 'a storm', 'x', '{}', "
                "    now() - make_interval(mins => 6 + i) "
                "  FROM generate_series(1, 1000) i RETURNING approval_id) "
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
                "  state, owner_ref, approval_id, urgency) "
                "SELECT %(t)s, %(c)s, 0, 'approved', 'dean-rivera', "
                "  approval_id, 'urgent' FROM a", {"t": t, "c": card})
        with self._worker(t) as conn, conn.cursor() as cur:
            ids = [str(n) for (n,) in cur.execute(
                "SELECT notice_id FROM spine.notices WHERE tenant_id = %s "
                "AND state = 'approved'", (t,)).fetchall()]
            _alarm().watch(cur, tenant_id=t, notice_ids=ids)

    def test_a_thousand_at_once_are_five_pages_and_none_is_held_for_long(self):
        self._storm(self.t)
        critical, _ = self._approved("critical")
        conn = self._worker()
        alarm = _alarm().notice_not_sent
        self.assertEqual(alarm(conn, tenant_id=self.t),
                         {"paged": 5, "held": 996})
        self.assertIn(critical, [w for _k, _c, w in self._pages()])
        self.assertEqual(self.admin.execute(
            "SELECT DISTINCT payload->>'count' FROM spine.event_staging WHERE "
            "tenant_id = %s AND literal = 'page.sent'",
            (self.t,)).fetchall(), [("1001",)])
        for _ in range(10):
            self.assertEqual(alarm(conn, tenant_id=self.t), {"held": 996})
        self.assertEqual(len(self._pages()), 5)
        later, _ = self._approved("critical")
        self.assertEqual(alarm(conn, tenant_id=self.t),
                         {"paged": 1, "held": 996})
        self.assertEqual(self._pages()[-1][2], later)
        self._opened(-29)
        self.assertEqual(alarm(conn, tenant_id=self.t), {"held": 996})
        self._opened(-2)     # 31 minutes; the six that rang still stand
        for left in (991, 986, 981):
            self.assertEqual(alarm(conn, tenant_id=self.t),
                             {"paged": 5, "held": left})
        self.assertEqual(len({w for _k, _c, w in self._pages()}), 21)

    def _opened(self, minutes):
        """The clocks that have not rung started so much earlier."""
        with self._unguarded("harm_risk_episodes"):
            self.admin.execute(
                "UPDATE spine.harm_risk_episodes SET opened_at = opened_at + "
                "make_interval(mins => %s) WHERE tenant_id = %s "
                "AND paged_at IS NULL", (minutes, self.t))

    def _later(self, t, minutes):
        """The pages were written so many minutes earlier."""
        with self._unguarded("harm_risk_episodes"):
            self.admin.execute(
                "UPDATE spine.harm_risk_episodes "
                "SET paged_at = paged_at - make_interval(mins => %(m)s), "
                "    opened_at = opened_at - make_interval(mins => %(m)s) "
                "WHERE tenant_id = %(t)s AND paged_at IS NOT NULL",
                {"m": minutes, "t": t})

    def test_a_critical_notice_behind_five_urgent_ones_pages(self):
        """The campus is over its limit of people: each is refused."""
        with self._limit(2):
            t, phones = self._campus(), Phones()
            first = [self._approved(t=t, people=3)[0] for _ in range(5)]
            self._beats(2, t=t, adapter=phones)
            self.assertEqual(sorted(w for _k, _c, w in self._pages(t) if w),
                             sorted(first))
            critical, card = self._approved("critical", t=t, people=3)
            self._beats(1, t=t, adapter=phones)
            self.assertEqual(self._named(critical, t),
                             [("harm_risk_notify", card)])
            self._beats(9, t=t, adapter=phones)
            self._later(t, 55)
            self._beats(2, t=t, adapter=phones)
            late = self._named(critical, t)
            self._later(t, 6)
            self._beats(2, t=t, adapter=phones)
            self.assertEqual(late, [("harm_risk_notify", card)],
                             "an hour in which nobody is told")

    def test_stops_that_are_over_hold_nothing_back(self):
        for urgency in ("critical", "urgent"):
            with self.subTest(urgency=urgency):
                t, phones = self._campus(), Phones()
                for _ in range(5):
                    self._approved(t=t)
                self._beats(1, t=t)
                self.assertEqual(len(self._pages(t)), 5)
                self._beats(2, t=t, adapter=phones)
                left = self.admin.execute(
                    "SELECT count(*) FROM spine.notices WHERE tenant_id = %s "
                    "AND state = 'approved'", (t,)).fetchone()[0]
                self.assertEqual((left, len(phones.sent)), (0, 5),
                                 "all five went out")
                sixth, card = self._approved(urgency, t=t)
                self._claimed(sixth, t)
                self._beats(10, t=t, adapter=phones)
                self.assertEqual(self._named(sixth, t),
                                 [("harm_risk_notify", card)])

    def test_what_the_sixth_urgent_notice_waits(self):
        """Six urgent notices stand together (over the limit of people); then
        five critical ones come."""
        with self._limit(2):
            t, phones = self._campus(), Phones()
            six = [self._approved(t=t, people=3)[0] for _ in range(6)]
            self._beats(2, t=t, adapter=phones)
            left = [n for n in six if not self._named(n, t)]
            self.assertEqual(len(left), 1)
            told = {}
            for minutes, step in ((55, 55), (59, 4), (61, 2), (116, 55),
                                  (123, 7)):
                self._later(t, step)
                if minutes == 61:
                    for _ in range(5):
                        self._approved("critical", t=t, people=3)
                self._beats(1, t=t, adapter=phones)
                told[minutes] = bool(self._named(left[0], t))
            self.assertTrue(told[55], "an hour and more in which nobody is told")

    # ── 5b · on the telephone, after every other page of the pass ────────
    def _phoned(self, notices=5):
        """A campus with a primary and a backup, so many late notices, and the
        service that carries its texts."""
        t, self.service = self._campus(), Service()
        self.conn = self._worker(t)
        for slot, seat, phone in (("primary", ONCALL, "+12015550199"),
                                  ("backup", SEAT, "+12015550198")):
            self.admin.execute(
                "INSERT INTO spine.oncall_roster (tenant_id, revision, slot, "
                "seat_ref, endpoint, set_by) VALUES (%s, 1, %s, %s, %s, "
                "'fixture')", (t, slot, seat, phone))
        for _ in range(notices):
            self._approved(t=t)
        return t

    def _texted(self, t, does, lane=None):
        """One beat; the service `does` this. What each page it was given a text
        for is about. `lane` stands in for the page lane, which works between
        the two passes of page delivery; it may end the beat."""
        service, before = self.service, len(self.service.pages)
        service.does, service.now = does, service.now + 30
        service.began = service.now
        with mock.patch.object(worker, "_page_lane",
                               lane or worker._page_lane):
            try:
                out = worker.beat(
                    self.conn, tenant_id=t, window_at=OFFICE, adapter=service,
                    send_budget=SendBudget(30, clock=service.clock),
                    member_code_budget=SendBudget(5, clock=service.clock))
            except (Killed, psycopg.OperationalError):
                self.assertIsNotNone(lane)
                self.conn = self._worker(t)
            else:   # `_stopped` refuses the chain
                self.assertLessEqual(set(out["errors"]), {"chain"})
        return self._about(t, service.pages[before:])

    def _about(self, t, pages):
        """`late` for a page of these clocks, for any other its card, or its
        subject if it has none."""
        about = {str(page): "late" if late else str(card)
                 for page, late, card in self.admin.execute(
                     "SELECT p.page_id, COALESCE(starts_with(e.dedup_key, "
                     "'waiting:'), false), COALESCE(p.card_id, p.subject_id) "
                     "FROM spine.pages p LEFT JOIN spine.harm_risk_episodes e "
                     "ON e.tenant_id = p.tenant_id AND e.page_id = p.page_id "
                     "WHERE p.tenant_id = %s", (t,)).fetchall()}
        return [about[page] for page in pages]

    def _emergency(self, t):
        """A report the first gate took for an emergency; the next beat pages."""
        self.admin.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
        card = str(self.admin.execute(
            "INSERT INTO spine.cards (tenant_id, base, overlay) VALUES "
            "(%s, 'received', 'contact_attempted') RETURNING card_id",
            (t,)).fetchone()[0])
        self.admin.execute(
            "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
            "verification_tier, content_text, provenance, intake_priority) "
            "VALUES (%s, %s, 'member_web', 'unverified', 'smoke in the hall', "
            "'{}', 'tripwire_lexicon')", (t, card))
        return card

    def _older_alarm(self, t):
        """A page of the older alarm, of the same kind as these."""
        with self.admin.transaction():
            episode = str(self.admin.execute(
                "INSERT INTO spine.harm_risk_episodes (tenant_id, signal_class,"
                " signal_kind, dedup_key, opened_at, last_observed_at, "
                " resolved_at) VALUES (%s, 'notify', "
                "'notify_dead_letter_surge', %s, now(), now(), now()) "
                "RETURNING episode_id", (t, uuid.uuid4().hex)).fetchone()[0])
            paging._page(self.admin, tenant_id=t, subject_id=episode,
                         subject_kind="harm_risk_notify", card_id=None,
                         contact_ref=ONCALL, channel="sms", ack_minutes=15,
                         extra={})
        return episode

    def _unanswered(self, pages):
        """The time to answer these is over."""
        for page in pages:
            self._set("pages", "ack_deadline", 1, "page_id", page)

    def test_five_pages_and_a_service_that_hangs_never_hold_an_emergency(self):
        t = self._phoned()
        self.assertEqual(self._texted(t, "hangs"), ["late"])
        card = self._emergency(t)
        self.assertEqual(self._texted(t, "hangs"), [card])
        self.assertEqual(self._texted(t, "hangs"), [card])
        # One try is all a beat has. These still get both of theirs, after the
        # two of the page by which the older alarm tells of the hanging texts.
        after = [self._texted(t, "hangs") for _ in range(12)]
        self.assertLessEqual(max(map(len, after)), 1)
        self.assertEqual(sum(after, []).count("late"), 9)

    def test_their_second_try_waits_for_an_emergency(self):
        t = self._phoned()
        self.assertEqual(self._texted(t, "hangs"), ["late"])
        card = self._emergency(t)
        self.assertEqual(self._texted(t, "answers"), [card] + ["late"] * 5)

    def test_their_texts_to_the_backup_wait_for_an_emergency(self):
        t = self._phoned()
        self.assertEqual(self._texted(t, "answers"), ["late"] * 5)
        self._unanswered(self.service.pages)
        self.assertEqual(self._texted(t, "away"), [])
        card = self._emergency(t)
        self.assertEqual(self._texted(t, "answers"), [card] + ["late"] * 5)

    def test_after_an_outage_an_emergency_goes_first(self):
        """Also when the notices have left by then: the clocks are over."""
        for over in (False, True):
            with self.subTest(over=over):
                t = self._phoned()
                self.assertEqual(self._texted(t, "away"), [])
                card = self._emergency(t)
                self.assertEqual(self._texted(t, "away"), [])
                if over:
                    self.admin.execute(
                        "UPDATE spine.harm_risk_episodes SET resolved_at = "
                        "now() WHERE tenant_id = %s", (t,))
                self.assertEqual(self._texted(t, "answers"),
                                 [card] + ["late"] * 5)

    def test_after_a_freeze_an_emergency_goes_first(self):
        t = self._phoned()
        self._staged(6, t)
        with self._stopped(t):
            for _ in range(3):
                self.assertEqual(self._texted(t, "away"), [])
            self._freeze(True, t)
            card = self._emergency(t)
            self.assertEqual(self._texted(t, "answers"), [])
            self._freeze(False, t)
            self.assertEqual(self._texted(t, "answers"),
                             [card] + ["late"] * 6)

    def test_every_other_page_keeps_its_place_and_these_still_leave(self):
        """A second try, a text to the backup and a first text are due for a
        page of each alarm: the older one's go in main's order, though they are
        of the same kind and younger, and these after them in the same beat."""
        t = self._phoned(1)
        self.assertEqual(self._texted(t, "answers"), ["late"])
        backup = self._older_alarm(t)
        self.assertEqual(self._texted(t, "answers"), [backup])
        answered = self.service.pages[:]
        self._approved(t=t)
        self.assertEqual(self._texted(t, "hangs"), ["late"])
        again = self._older_alarm(t)
        self.assertEqual(self._texted(t, "hangs"), [again])
        self._unanswered(answered)
        self._approved(t=t)
        self.assertEqual(self._texted(t, "away"), [])
        first = self._older_alarm(t)
        self.assertEqual(self._texted(t, "answers"),
                         [again, backup, first] + ["late"] * 3)

    def _mid_beat(self, notices, owed):
        """A worker whose beats end, so many late notices, and a page of the
        older alarm that is written in mid-beat while the service hangs. When
        in the beat that page is texted: it alone, one try is all there is."""
        t = self._phoned(0)
        self.assertEqual(self._texted(t, "answers"), [])
        for _ in range(notices):
            self._approved(t=t)
        if owed == "a second try":
            self._texted(t, "hangs")
        if owed == "a text to the backup":
            self._texted(t, "answers")
            self._unanswered(self.service.pages)
            self._texted(t, "away")
        written = []

        def lane(*_args, **_seams):
            written.append(self._older_alarm(t))
            return {}

        self.assertEqual(self._texted(t, "hangs", lane), written)
        return self.service.at[-1]

    def test_a_page_written_in_mid_beat_is_texted_as_without_this_alarm(self):
        for notices in (1, 5):
            for owed in ("a first text", "a second try",
                         "a text to the backup"):
                with self.subTest(notices=notices, owed=owed):
                    rung = self._mid_beat(notices, owed)
                    with mock.patch.object(worker, "_waiting_too_long"):
                        self.assertEqual(self._mid_beat(notices, owed), rung)

    def test_a_worker_that_never_ends_a_beat_still_texts_these(self):
        """It dies, or loses its database, between the two passes of every beat:
        from its first beat on, or after one that ended."""
        def dies(*_args, **_seams):
            raise Killed

        def loses_its_database(*_args, **_seams):
            self.admin.execute("SELECT pg_terminate_backend(%s)",
                               (self.conn.info.backend_pid,))
            self.conn.execute("SELECT 1")

        for ends in (dies, loses_its_database):
            for healthy in (False, True):
                with self.subTest(ends=ends.__name__, healthy=healthy):
                    t = self._phoned(0)
                    if healthy:
                        self.assertEqual(self._texted(t, "answers"), [])
                    for _ in range(5):
                        self._approved(t=t)
                    if healthy:   # a beat like any other until it broke
                        self.assertEqual(self._texted(t, "answers", ends), [])
                    self.assertEqual(self._texted(t, "answers", ends),
                                     ["late"] * 5)

    def test_a_call_outside_a_beat_texts_these(self):
        for call in (page_delivery.beat, page_delivery.deliver_due):
            with self.subTest(call=call.__name__):
                t = self._phoned()
                self.assertEqual(self._texted(t, "away"), [])
                self.service.does = "answers"
                call(self.conn, tenant_id=t, wire=self.service)
                self.assertEqual(self._about(t, self.service.pages),
                                 ["late"] * 5)

    # ── 6 · workers ──────────────────────────────────────────────────────
    def test_two_workers_at_once_page_once(self):
        notices = [self._approved()[0] for _ in range(4)]
        self._staged(6)
        gate, errors = threading.Barrier(2), []

        def work(conn):
            try:
                for _ in range(25):
                    gate.wait(30)
                    for ask in (_alarm().record_stands,
                                _alarm().notice_not_sent):
                        ask(conn, tenant_id=self.t)
            except BaseException as exc:  # noqa: BLE001 — told below
                errors.append(exc)
                gate.abort()

        threads = [threading.Thread(target=work, args=(self._worker(),))
                   for _ in range(2)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(60)
        self.assertEqual(errors, [])
        self.assertEqual(sorted(w for _k, _c, w in self._pages()),
                         sorted([*notices, "record"]))

    def test_a_worker_that_dies_between_the_look_and_the_page(self):
        """Before the page is written, and after it but before the memory of
        it: the next worker pages, once, and nothing half done is left."""
        notice, card = self._approved()
        real = paging._page
        for written in (False, True):
            conn = self._worker()

            def dies(c, **kw):
                if written:
                    real(c, **kw)
                conn.close()
                raise Killed()

            with mock.patch.object(paging, "_page", dies):
                with self.assertRaises(BaseException):
                    self._beats(conn=conn)
            self.assertTrue(conn.closed)
            self.assertEqual(self._pages(), [])
        self._beats(3)
        self._only(notice, card)

    def test_a_stop_that_ends_between_the_look_and_the_page_is_silent(self):
        self._approved()
        ring = _alarm()._ring

        def ended(conn, **how):
            with self._unguarded("harm_risk_episodes"):
                self.admin.execute(
                    "UPDATE spine.harm_risk_episodes SET resolved_at = now() "
                    "WHERE episode_id = %s", (how["episode_id"],))
            return ring(conn, **how)

        with mock.patch.object(_alarm(), "_ring", ended):
            _alarm().notice_not_sent(self._worker(), tenant_id=self.t)
        self.assertEqual(self._pages(), [])

    @contextlib.contextmanager
    def _between(self, question, act):
        """The first worker has read `question`; now another does `act` to its
        end; then the first goes on with what it read."""
        real, once = psycopg.Cursor.execute, [act]

        def execute(cur, query, params=None, **kw):
            answer = real(cur, query, params, **kw)
            if query == question and once:
                once.pop()()
            return answer

        with mock.patch.object(psycopg.Cursor, "execute", execute):
            yield
        self.assertEqual(once, [], "the question was never asked")

    def test_a_late_worker_closes_no_clock_it_has_not_read(self):
        """It read that everybody has started. Meanwhile another worker closed
        that clock, a person waits anew, and her stop has rung on the next one.
        RED if clocks are closed by their key: the same stop rings again."""
        notice, card = self._approved(people=2)
        self._beats()
        self._only(notice, card)
        self._beats(adapter=Phones())
        other = self._worker()

        def a_second_stop():
            _alarm().notice_not_sent(other, tenant_id=self.t)
            self._waits_again(notice, "sms", 6, people=1)
            self.assertEqual(_alarm().notice_not_sent(
                other, tenant_id=self.t), {"paged": 1})

        with self._between(_alarm()._NOTICES, a_second_stop):
            _alarm().notice_not_sent(self._worker(), tenant_id=self.t)
        self._beats(3)
        self.assertEqual(self._pages(),
                         [("harm_risk_notify", card, notice)] * 2)

    def _look(self, conn=None):
        return _alarm().record_stands(conn or self._worker(), tenant_id=self.t)

    def _file_them(self):
        """Nothing waits any more, and nothing entered the chain."""
        with self._unguarded("event_staging"):
            self.admin.execute("UPDATE spine.event_staging SET folded = true "
                               "WHERE tenant_id = %s", (self.t,))

    def test_a_late_worker_closes_no_newer_clock_of_the_record(self):
        """It read where the chain was. Meanwhile the chain moved and stopped
        again, and that stop has rung. RED if a clock is closed by its key."""
        self._staged(6)
        other = self._worker()

        def the_next_stop():
            worker.fold_staging(other, tenant_id=self.t)
            self._staged(6)
            self.assertEqual(self._look(other), {"paged": 1})

        with self._between(_alarm()._RECORD, the_next_stop):
            self._look()
        with self._stopped():
            self._beats(10)
        self.assertEqual(len(self._record_pages()), 1)

    def test_a_late_worker_opens_no_clock_for_a_stop_that_is_over(self):
        """It read that the chain stands, which has rung. Meanwhile the chain
        took everything in, and another worker closed the clock. RED if the
        first opens a new one: the stop that is over rings a second time."""
        self._staged(6)
        self.assertEqual(self._look(), {"paged": 1})
        other = self._worker()

        def it_is_over():
            worker.fold_staging(other, tenant_id=self.t)
            self._look(other)
            self.assertEqual(self._open_clocks(), 0)

        with self._between(_alarm()._RECORD, it_is_over):
            self._look()
        self.assertEqual(len(self._record_pages()), 1)

    def test_a_late_worker_opens_no_clock_for_a_stop_another_has_rung(self):
        """The same, but nobody had rung yet when it read: the other worker
        rang the stop, saw its end and closed the clock. RED if the first opens
        one on what it read by then: the stop rings a second time. A stop that
        began since is another one and rings, once: RED if its clock says where
        the chain was when the first worker read."""
        def taken_in():
            worker.fold_staging(self._worker(), tenant_id=self.t)

        for minutes, it_ends, begins, pages in (
                (6, taken_in, False, 1), (-60 * 24, self._file_them, False, 1),
                (6, taken_in, True, 2)):
            with self.subTest(minutes=minutes, another_begins=begins):
                self.t = self._campus()
                self._staged(minutes)
                other = self._worker()

                def rung_and_over():
                    self.assertEqual(self._look(other), {"paged": 1})
                    it_ends()
                    self._look(other)
                    self.assertEqual(self._open_clocks(), 0)
                    if begins:
                        self._staged(6)

                with self._between(_alarm()._RECORD, rung_and_over):
                    self._look()
                self.assertEqual(len(self._record_pages()), pages)
                with self._stopped():
                    self._beats(5)
                self.assertEqual(len(self._record_pages()), pages)

    def test_a_late_worker_closes_no_clock_another_found_standing(self):
        """A clock that has not rung, and nothing waits. Then a stop begins,
        two looks of another worker find it, and it rings on this clock. RED if
        the first worker closes it all the same: the stop rings again."""
        self._staged(6)
        self._look()
        worker.fold_staging(self._worker(), tenant_id=self.t)
        self._staged(6)
        self.assertEqual(self._look(), {}, "the chain has moved: not at once")
        self._file_them()
        other = self._worker()

        def a_stop_begins():
            self._staged(6)
            self.assertEqual([self._look(other) for _ in range(2)],
                             [{}, {"paged": 1}])

        with self._between(_alarm()._RECORD, a_stop_begins):
            self._look()
        with self._stopped():
            self._beats(5)
        self.assertEqual(len(self._record_pages()), 2)

    def test_a_callers_open_transaction_keeps_its_own_limits(self):
        """Both questions set limits for their own transaction. RED if they
        stay behind in one that the caller has open; an idle connection may be
        of either kind."""
        notice, card = self._approved()
        self._staged(6)
        conn = self._worker()

        def limits():
            return [conn.execute("SHOW " + name).fetchone()[0] for name in (
                "statement_timeout", "lock_timeout", "enable_sort")]

        asks = (_alarm().notice_not_sent, _alarm().record_stands)
        for ask in asks:
            with self.subTest(ask.__name__), conn.transaction():
                before = limits()
                with self.assertRaises(RuntimeError):
                    ask(conn, tenant_id=self.t)
                self.assertEqual(limits(), before)
        self.assertEqual(self._pages(), [])
        conn.autocommit = False
        for ask in asks:
            ask(conn, tenant_id=self.t)
            self.assertEqual(conn.info.transaction_status,
                             psycopg.pq.TransactionStatus.IDLE)
        self.assertCountEqual(self._pages(), [
            ("harm_risk_notify", card, notice),
            ("harm_risk_notify", None, "record")])

    def test_a_worker_told_to_stop_asks_no_further_question(self):
        self._approved()
        self._staged(6)
        with mock.patch.object(worker, "_stop_requested",
                               side_effect=[False, True]):
            worker._waiting_too_long(self._worker(), tenant_id=self.t,
                                     out={"errors": {}})
        self.assertEqual(self._pages(), [("harm_risk_notify", None, "record")])

    def test_the_page_is_there_when_a_later_step_kills_the_worker(self):
        notice, card = self._approved()
        self._staged(6)

        def dies(*_a, **_kw):
            raise Killed()

        for step in ("_expire", "_dispatch", "_sweep", "_seal"):
            with self.subTest(step=step):
                with mock.patch.object(worker, step, dies):
                    with self.assertRaises(Killed):
                        self._beats(adapter=Phones())
                self.assertCountEqual(
                    self._pages(), [("harm_risk_notify", card, notice),
                                    ("harm_risk_notify", None, "record")])

    # ── 7 · odd clocks, no contact, a database that hangs ────────────────
    def test_a_stamp_from_the_future_does_not_silence(self):
        notice, card = self._approved(minutes=-60 * 24)
        self._freeze(True, self.t)
        self._freeze(False, self.t)
        for lifted in ("infinity", -60 * 24 * 365):
            self._lifted(lifted, self.t)
        self._beats(2)
        self._only(notice, card)

    def test_pages_stamped_a_year_ahead_hold_nothing_back(self):
        for _ in range(5):
            self._approved()
        self._beats()
        self.assertEqual(len(self._pages()), 5)
        with self._unguarded("harm_risk_episodes"):
            self.admin.execute(
                "UPDATE spine.harm_risk_episodes SET paged_at = paged_at + "
                "interval '1 year' WHERE tenant_id = %s", (self.t,))
        self._approved()
        self._beats()
        self.assertEqual(len(self._pages()), 6)

    def test_no_contact_is_said_in_the_log_and_pages_when_one_is_set(self):
        t = self._campus(contact=False)
        notice, card = self._approved(t=t)
        self._staged(6, t)
        with self._stopped(t):
            for out in self._beats(3, t=t):
                for alarm in ("record_stands", "notice_not_sent"):
                    self.assertEqual(out[alarm], {
                        "unpaged": 1, "unconfigured": "oncall_contact"})
                    self.assertNotIn(alarm, out["errors"])
                with self.assertLogs(worker.log, "INFO") as said:
                    worker._log_beat(out)
                self.assertIn('"notice_not_sent": {"unpaged": 1',
                              said.output[0])
            self.assertEqual(self._pages(t), [])
            self._contact(t)
            self._beats(3, t=t)
        self.assertCountEqual(self._pages(t), [
            ("harm_risk_notify", card, notice),
            ("harm_risk_notify", None, "record")])

    def test_a_database_that_hangs_in_the_question_costs_it_its_turn(self):
        """The question ends by its own limit, the pass goes on and names it,
        the sibling alarm still asks, and no open stop is closed by it."""
        notice, card = self._approved()
        self._staged(6)
        self._beats()
        self.assertEqual(len(self._pages()), 2)
        clocks = self._open_clocks()
        with mock.patch.object(_alarm(), "_NOTICES", "SELECT pg_sleep(12)"):
            out = self._beats()[0]
        self.assertIn("QueryCanceled", out["errors"]["notice_not_sent"])
        self.assertNotIn("record_stands", out["errors"])
        self.assertIn("chain", out)
        self.assertEqual(self._open_clocks(), clocks - 1,
                         "only the record's stop had ended")
        self._beats()
        self.assertEqual(len(self._pages()), 2)

    def test_an_error_in_the_first_question_does_not_cost_the_second(self):
        notice, card = self._approved()
        with mock.patch.object(_alarm(), "_RECORD", "SELECT 1/0"):
            out = self._beats()[0]
        self.assertIn("DivisionByZero", out["errors"]["record_stands"])
        self._only(notice, card)

    def test_a_card_somebody_holds_does_not_hold_the_page(self):
        """What keeps the notice from leaving may be a lock on its card."""
        notice, card = self._approved()
        self.addCleanup(self.admin.execute, "SELECT 1")
        with psycopg.connect(db_util.DSN) as other:
            other.execute("SELECT 1 FROM spine.cards WHERE card_id = %s "
                          "FOR UPDATE", (card,))
            _alarm().notice_not_sent(self._worker(), tenant_id=self.t)
            self.assertEqual(self._pages(),
                             [("harm_risk_notify", None, notice)])

    # ── 8 · the clock is always set, and what the question costs ─────────
    def test_an_approval_and_its_clock_stand_or_fall_together(self):
        notice, _card = self._drafted()
        with self._refused("harm_risk_episodes", "true"):
            with self.assertRaises(psycopg.errors.DiskFull):
                self._approve(notice)
        self.assertEqual(self.admin.execute(
            "SELECT state, approval_id FROM spine.notices "
            "WHERE notice_id = %s", (notice,)).fetchone(), ("draft", None))

    def test_a_notice_from_before_the_alarm_pages_once(self):
        """A worker's start gives it its clock; a second start changes nothing."""
        with mock.patch.object(compose, "watch", lambda *a, **k: None):
            old, card = self._approved("critical", minutes=60)
            self._approved("routine", minutes=60)
        self._beats(50)
        self._only(old, card)
        _alarm()._LOOKED.clear()
        self._beats(3)
        self._only(old, card)
        self.assertEqual(self._open_clocks(), 1)

    def test_an_approval_waits_for_nothing_the_alarm_holds(self):
        notice, _ = self._drafted()
        self._approved()
        with psycopg.connect(db_util.DSN) as other:
            other.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (self.t,))
            other.execute("SELECT 1 FROM spine.harm_risk_episodes "
                          "WHERE tenant_id = %s FOR UPDATE", (self.t,))
            other.execute("SELECT pg_advisory_xact_lock(hashtextextended("
                          "'waiting_alarm:' || %s, 0))", (self.t,))
            other.execute("LOCK TABLE spine.harm_risk_episodes "
                          "IN SHARE UPDATE EXCLUSIVE MODE")
            conn = self._worker()
            conn.execute("SET lock_timeout = '2s'")
            record_approval(conn, tenant_id=self.t, notice_id=notice,
                            approver_ref=SEAT,
                            reason="the outage affects this hall")
        self.assertEqual(self._open_clocks(), 2)

    def test_one_act_alone_approves_a_notice(self):
        """A second writer of `approved` would have to start the clock too."""
        spine = pathlib.Path(worker.__file__).parent
        writers = [path.name for path in spine.rglob("*.py")
                   if "tests" not in path.parts
                   for _ in re.findall(
                       r"UPDATE spine\.notices SET state = 'approved'",
                       path.read_text(encoding="utf-8"))]
        self.assertEqual(writers, ["compose.py"])

    def test_the_question_does_not_grow_with_the_history(self):
        """The same open work on a history, and on four times that history,
        while another campus has a thousand notices open: a pass with nothing
        new, and one that writes a page."""
        self._storm(self._campus())
        self._approved()
        for _ in range(7):
            self._approved(minutes=0, people=3)
        self._beats(adapter=Phones())
        conn = self._worker()

        def passes():
            nothing_new = self._cost(conn)
            notice, _card = self._approved()
            pages = len(self._pages())
            one_page = self._cost(conn)
            self.assertEqual(len(self._pages()), pages + 1)
            lifecycle.withdraw_from_approved_notice(
                conn, tenant_id=self.t, notice_id=notice, actor_ref=SEAT,
                reason="the power is back on")
            return nothing_new + one_page

        # Nobody else looks at the tables while this test counts. A look by
        # autovacuum between two measurements changes what is read: the planner
        # learns that a small table is small and reads it whole, or a statement
        # loads the definition of its table again.
        for table, in self.admin.execute(
                "SELECT tablename FROM pg_tables "
                "WHERE schemaname = 'spine'").fetchall():
            self.admin.execute(f"ALTER TABLE spine.{table} "
                               "SET (autovacuum_enabled = false)")
        # Each card has its report, as on a campus. Were the history's the only
        # ones, all on one card, the planner would expect as many on any card
        # and read them all.
        self.admin.execute(
            "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
            "  verification_tier, content_text, provenance, intake_priority) "
            "SELECT tenant_id, card_id, 'member_web', 'unverified', "
            "  'the hall is dark', '{}', 'normal' FROM spine.cards "
            "WHERE tenant_id = %s", (self.t,))
        self._history(1000)
        passes()    # the first of each kind also reads the catalogue
        before = passes()
        self._history(3000)
        passes()
        after = passes()
        self.assertEqual(len(before), len(after))
        # 3,000 notices more, and nine open ones, each looked up in three
        # indexes. One row or page for each lookup is allowed: an index gets a
        # level deeper, or the planner finds a clock among the open ones.
        for (sql, *was), (_sql, *now) in zip(before, after):
            for a, b in zip(was, now):   # rows, then pages
                self.assertLessEqual(abs(a - b), 9 * 3,
                                     f"{was} to {now}: {sql}")

    def _history(self, n, card=None):
        """`n` finished notices, each with its clock, its rows, its event, a
        report and the page it rang, answered; they rang one a minute, the last
        an hour ago. (With no pages of its own it would be measured on the few
        that other tests left: so small a table is read whole or by its key, as
        its size falls.) They hang on `card`, or on some card with a notice."""
        card = card or self.admin.execute(
            "SELECT card_id FROM spine.notices WHERE tenant_id = %s LIMIT 1",
            (self.t,)).fetchone()[0]
        with self._unguarded("approvals", "notices", "delivery_projections",
                             "harm_risk_episodes", "event_staging", "outbox"):
            self.admin.execute(
                "WITH a AS (INSERT INTO spine.approvals (tenant_id, card_id, "
                "  approver_ref, reason, rendering_hash, artifact) "
                "  SELECT %(t)s, %(c)s, 'dean-rivera', 'done', 'x', '{}' "
                "  FROM generate_series(1, %(n)s) RETURNING approval_id), "
                "n AS (INSERT INTO spine.notices (tenant_id, card_id, "
                "  audience_idx, state, owner_ref, approval_id, urgency, expiry)"
                "  SELECT %(t)s, %(c)s, 0, 'notice_resolved', 'dean-rivera', "
                "    approval_id, 'urgent', now() FROM a "
                "  RETURNING notice_id, approval_id), "
                "d AS (INSERT INTO spine.delivery_projections (tenant_id, "
                "  notice_id, recipient_ref, channel, state) "
                "  SELECT %(t)s, notice_id, 'wa-' || i, 'sms', 'dispatched' "
                "  FROM n, generate_series(1, 5) i), "
                "o AS (INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "  payload_ref, state) SELECT %(t)s, 'notice.dispatch', "
                "  jsonb_build_object('notice_id', notice_id), 'executed' "
                "  FROM n), "
                "s AS (INSERT INTO spine.event_staging (tenant_id, literal, "
                "  payload, folded) SELECT %(t)s, 'page.sent', '{}', true "
                "  FROM n), "
                "r AS (INSERT INTO spine.reports (tenant_id, card_id, "
                "  source_channel, verification_tier, content_text, "
                "  provenance, intake_priority) SELECT %(t)s, %(c)s, "
                "  'member_web', 'unverified', 'the hall is dark', '{}', "
                "  'normal' FROM n), "
                "k AS (SELECT notice_id, approval_id, gen_random_uuid() AS "
                "  episode_id, gen_random_uuid() AS page_id, now() - "
                "  make_interval(mins => 60 + (row_number() OVER ())::int) AS "
                "  rang FROM n), "
                "p AS (INSERT INTO spine.pages (tenant_id, page_id, "
                "  subject_kind, subject_id, card_id, contact_ref, channel, "
                "  sent_at, ack_deadline, acked_at, acked_by) "
                "  SELECT %(t)s, page_id, 'harm_risk_notify', episode_id, "
                "  %(c)s, 'warden-kofi', 'sms', rang, rang + interval "
                "  '30 minutes', rang + interval '1 minute', 'warden-kofi' "
                "  FROM k) "
                "INSERT INTO spine.harm_risk_episodes (tenant_id, signal_class,"
                "  signal_kind, dedup_key, opened_at, last_observed_at, "
                "  resolved_at, episode_id, page_id, paged_at) "
                "SELECT %(t)s, 'notify', 'notify_dead_letter_surge', "
                "  'waiting:notice:' || notice_id || ':' || approval_id, "
                "  rang - interval '5 minutes', rang, rang + interval "
                "  '5 minutes', episode_id, page_id, rang FROM k",
                {"t": self.t, "c": card, "n": n})
        for table in ("approvals", "notices", "delivery_projections", "outbox",
                      "harm_risk_episodes", "event_staging", "reports",
                      "pages"):
            self.admin.execute(f"VACUUM ANALYZE spine.{table}")

    def _cost(self, conn):
        """(statement, rows its scans visited, pages it touched) for each
        statement of both alarms."""
        real, seen = psycopg.Cursor.execute, []

        def rows(node):
            own = node["Actual Loops"] * (
                node["Actual Rows"] + node.get("Rows Removed by Filter", 0)
                + node.get("Rows Removed by Index Recheck", 0)
            ) if "Scan" in node["Node Type"] else 0
            return own + sum(rows(n) for n in node.get("Plans", ()))

        def execute(cur, query, params=None, **kw):
            if "spine." in query and "current_tenant" not in query and (
                    not query.startswith(("LOCK", "INSERT INTO spine.pages"))):
                with cur.connection.transaction(force_rollback=True):
                    probe = cur.connection.cursor()
                    real(probe, "EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) "
                         + query, params)
                    plan = probe.fetchone()[0][0]["Plan"]
                seen.append((query, rows(plan), plan["Shared Hit Blocks"]
                             + plan["Shared Read Blocks"]))
            return real(cur, query, params, **kw)

        with mock.patch.object(psycopg.Cursor, "execute", execute):
            for ask in (_alarm().record_stands, _alarm().notice_not_sent):
                ask(conn, tenant_id=self.t)
        return seen


if __name__ == "__main__":
    unittest.main()
