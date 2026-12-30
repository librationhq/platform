"""A STOP OR A REVOCATION THAT ARRIVES WHILE A NOTICE IS BEING SENT, on the real database: the member's act is
committed on its own connection while `resume_send` is in the middle of the list. The person it belongs to is not
messaged; everyone else is. `test_stop_during_send.py` holds the witnesses that need no database.

Fictional data only (`example.edu`, `555-01xx`).
"""
import os
import pathlib
import sys
import threading
import time
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.api import app  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.send import resume_send, stop_email_by_link  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "stop-during-send-graph/v1"
SPACE = "space-stop-during-send"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)


class Wire:
    """A wire that is opened first, as the provider's is. `during(moment, position, act)` runs `act` once, at the
    `open` or the `send` of the person at that position in the list."""

    wire = "fake"

    def __init__(self):
        self.sent, self.opens, self.closes, self._acts = [], 0, 0, {}

    def during(self, moment, position, act):
        self._acts[(moment, position)] = act
        return self

    def _reach(self, moment, position):
        self._acts.pop((moment, position), lambda: None)()

    def open_send(self, *, endpoint, body, client_ref, subject=None):
        self.opens += 1
        position = self.opens
        self._reach("open", position)
        outer = self

        class Open:
            def send(self):
                outer.sent.append(endpoint)
                outer._reach("send", position)
                return f"FAKE-{client_ref}"

            def close(self):
                outer.closes += 1
        return Open()


class StopDuringSendOnTheDatabase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.other = psycopg.connect(db_util.DSN, autocommit=True)
        for conn in (cls.conn, cls.other):
            conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        cls.other.execute("SET lock_timeout = '10s'")
        ontology = cls.conn.execute(
            "SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1").fetchone()[0]
        cls.conn.execute(
            "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) VALUES "
            "(%s, 'graph', 'founder (fixture)', '2026-09-02', 'the stop-during-send campus')", (RELEASE,))
        cls.conn.execute(
            "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
            "VALUES (%s, %s, %s, '{\"source\":\"synthetic fixture\",\"ingestion_run\":\"stop\"}')",
            (T1, RELEASE, ontology))
        cls.conn.execute(
            "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, node_id, node_type, label, "
            "epistemic_class, provenance) VALUES (%s, %s, %s, %s, 'space', 'Stop Hall', 'asserted_fact', "
            "'{\"source_document\":\"plan.pdf\"}')", (T1, RELEASE, ontology, SPACE))
        for i, ref in enumerate(("a", "b", "c")):
            cls.conn.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, valid_from, source, "
                "as_of, mirrored_at) VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                (T1, ref, SPACE, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        cls.other.close()
        db_util.stop_db()

    def setUp(self):
        # the real STOP writer opens its own connection from this; a STOP that had to wait would fail, not hang.
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN + "?options=-c%20lock_timeout%3D5s"})
        env.start()
        self.addCleanup(env.stop)

    _numbers = iter(range(10, 100))

    def _notice(self, *, channel="sms", urgency=None):
        """An approved notice, `dispatching`, one due row for each of a, b, c and z; z is there by her own
        declaration alone, and is last. Every call gives each of them a new address."""
        self.card = str(self.conn.execute(
            "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') RETURNING card_id", (T1,)).fetchone()[0])
        live = self.conn.execute(
            "SELECT dep_id FROM spine.declared_dependencies WHERE tenant_id = %s AND member_ref = 'z' "
            "AND revoked_at IS NULL", (T1,)).fetchone()
        self.dep = live[0] if live else self.conn.execute(
            "INSERT INTO spine.declared_dependencies (tenant_id, member_ref, target_ref, target_kind, relation, "
            "placed_at) VALUES (%s, 'z', %s, 'space', 'depends on it', %s) RETURNING dep_id",
            (T1, SPACE, NOW - timedelta(days=5))).fetchone()[0]
        self.at = {}
        for ref in ("a", "b", "c", "z"):
            n = next(self._numbers)
            self.at[ref] = "+1201" + f"55501{n}" if channel == "sms" else f"stop-{n}@example.edu"
            self.conn.execute(
                "UPDATE spine.member_contacts SET superseded_at = now() WHERE tenant_id = %s AND member_ref = %s "
                "AND superseded_at IS NULL", (T1, ref))
            self.conn.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, source, as_of, "
                "mirrored_at, opted_out) VALUES (%s, %s, %s, %s, 'sis.contacts', %s, %s, false)",
                (T1, ref, channel, self.at[ref], NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=self.card, entities=[SPACE],
                                   owner_ref="ops-lead", now=NOW, urgency=urgency)
        self.assertEqual(drafted["recipient_count"], 4, "the fixture did not reach all four people")
        self.notice = drafted["notice_id"]
        record_approval(self.conn, tenant_id=T1, notice_id=self.notice, approver_ref="dean-rivera",
                        reason="the outage affects Stop Hall")
        self.conn.execute(
            "UPDATE spine.notices SET state = 'dispatching', "
            "expiry = COALESCE(expiry, now() + interval '7 days') WHERE tenant_id = %s AND notice_id = %s",
            (T1, self.notice))
        self.row = {ref: str(self.conn.execute(
            "INSERT INTO spine.delivery_projections (tenant_id, notice_id, recipient_ref, channel, endpoint, "
            "state) VALUES (%s, %s, %s, %s, %s, 'queued') RETURNING delivery_id",
            (T1, self.notice, ref, channel, self.at[ref])).fetchone()[0]) for ref in self.at}

    def _send(self, wire, *, channel="sms"):
        seams = {"adapter": wire} if channel == "sms" else {"adapter": None, "email_adapter": wire}
        return resume_send(self.conn, tenant_id=T1, notice_id=self.notice, **seams)

    def _stop(self, ref):
        app._sms_consent(T1, self.at[ref], opted_out=True)

    def _revoke(self):
        self.other.execute("UPDATE spine.declared_dependencies SET revoked_at = now() WHERE dep_id = %s", (self.dep,))

    def _assert_withheld(self, ref, why, wire, out):
        self.assertEqual(wire.sent, [self.at[r] for r in sorted(self.at) if r != ref],
                         "the person who stopped was messaged, or another person was not")
        self.assertEqual(self.conn.execute(
            "SELECT state, detail, attempt_count FROM spine.delivery_projections WHERE delivery_id = %s",
            (self.row[ref],)).fetchone(), ("endpoint_suppressed", why, 0))
        seals = [p for p, in self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE literal = 'delivery.endpoint_suppressed' "
            "AND payload->>'notice_id' = %s", (self.notice,)).fetchall()]
        self.assertEqual([{k: p[k] for k in ("member_ref", "channel", "why", "delivery_id")} for p in seals],
                         [{"member_ref": ref, "channel": "email" if "@" in self.at[ref] else "sms", "why": why,
                           "delivery_id": self.row[ref]}])
        self.assertEqual((out["accepted"], out["withheld"]), (3, 1))
        self.assertEqual((wire.opens, wire.closes), (4, 4), "each opened wire is closed exactly once")

    def test_a_texted_STOP_while_an_EARLIER_person_is_being_sent_withholds_hers(self):
        self._notice()
        wire = Wire().during("send", 1, lambda: self._stop("c"))
        self._assert_withheld("c", "opted_out", wire, self._send(wire))

    def test_the_EMAIL_stop_link_does_the_same_for_her_email(self):
        self._notice(channel="email")

        def link():
            with self.other.transaction(), self.other.cursor() as cur:
                self.assertTrue(stop_email_by_link(cur, tenant_id=T1, delivery_id=self.row["c"], record=True))
        wire = Wire().during("send", 1, link)
        self._assert_withheld("c", "opted_out", wire, self._send(wire, channel="email"))

    def test_a_REVOCATION_withholds_hers_and_no_urgency_puts_her_back(self):
        for urgency in (None, "urgent"):
            with self.subTest(urgency=urgency):
                self._notice(urgency=urgency)
                wire = Wire().during("send", 1, self._revoke)
                self._assert_withheld("z", "declaration_revoked", wire, self._send(wire))

    def test_a_STOP_committed_while_her_move_WAITS_FOR_A_LOCK_withholds_hers(self):
        """The answer is read after the wait, from a snapshot that sees the STOP. The holder keeps her own row, the
        last lock the move takes."""
        self._notice()
        pid = self.conn.info.backend_pid
        failed = []

        def stop_then_let_go(holder):
            try:
                until = time.monotonic() + 30
                while not self.other.execute("SELECT cardinality(pg_blocking_pids(%s)) > 0", (pid,)).fetchone()[0]:
                    if time.monotonic() > until:
                        raise AssertionError("the move never waited for her row")
                    time.sleep(0.01)
                self._stop("c")
            except BaseException as exc:  # noqa: BLE001 — shown by the test's own thread
                failed.append(exc)
            finally:
                holder.rollback()
                holder.close()

        def hold():
            holder = psycopg.connect(db_util.DSN)
            holder.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            holder.execute("SELECT 1 FROM spine.delivery_projections WHERE delivery_id = %s FOR UPDATE",
                           (self.row["c"],))
            self.thread = threading.Thread(target=stop_then_let_go, args=(holder,))
            self.thread.start()
        wire = Wire().during("open", 3, hold)
        out = self._send(wire)
        self.thread.join(40)
        self.assertEqual(failed, [])
        self._assert_withheld("c", "opted_out", wire, out)

    def test_a_STOP_never_WAITS_for_the_move_or_for_a_send(self):
        """Her STOP commits while her row's own transaction is open, and while her message is at the wire. Both are
        too late for this message, which is the limit; neither waits for a lock."""
        for moment in ("moving", "sending"):
            with self.subTest(moment=moment):
                self._notice()
                wire, real = Wire(), send_mod._seal
                if moment == "sending":
                    wire.during("send", 3, lambda: self._stop("c"))

                def seal(cur, tenant_id, card_id, literal, payload):
                    if (moment, payload.get("delivery_id"), payload.get("to")) == ("moving", self.row["c"], "sending"):
                        self._stop("c")
                    return real(cur, tenant_id, card_id, literal, payload)
                with mock.patch.object(send_mod, "_seal", seal):
                    out = self._send(wire)
                self.assertEqual((out["accepted"], out["withheld"]), (4, 0))
                self.assertEqual(self.conn.execute(
                    "SELECT opted_out FROM spine.member_contacts WHERE tenant_id = %s AND member_ref = 'c' "
                    "AND superseded_at IS NULL", (T1,)).fetchone(), (True,))


if __name__ == "__main__":
    unittest.main()
