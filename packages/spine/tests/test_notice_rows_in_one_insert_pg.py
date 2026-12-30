"""A notice's delivery rows go in with ONE statement, and they are the rows a
statement a row wrote.

Nobody's text leaves before the mint commits, so the first person used to wait
for one statement per person and channel of the whole audience: 300 for 150
people. The count below fails if that comes back.

Fictional data only.
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify import send  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T = db_util.TENANT
RELEASE = "one-insert-graph/v1"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
TZ = "America/Los_Angeles"
MINT = "INSERT INTO spine.delivery_projections"
HELD = ("staggered 15 min behind the primary channel (the ratified cascade "
        "window, slate G)")


class _Cursor(psycopg.Cursor):
    def execute(self, query, params=None, **kwargs):
        self.connection.sent.append(query)
        return super().execute(query, params, **kwargs)

    def executemany(self, query, params_seq, **kwargs):
        params_seq = list(params_seq)
        self.connection.sent.extend([query] * len(params_seq))
        return super().executemany(query, params_seq, **kwargs)


class _Wire:
    wire = "fake"

    def __init__(self, conn):
        self.conn, self.told, self.asked_before = conn, [], None

    def send(self, *, endpoint, body, client_ref, subject=None):
        if self.asked_before is None:
            self.asked_before = len(self.conn.sent)
        self.told.append(endpoint)
        return f"SM-{client_ref[:8]}"


class NoticeRowsInOneInsert(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True,
                                   cursor_factory=_Cursor)
        cls.conn.sent = []
        cls.phone = 0
        run = cls.conn.execute
        run("SELECT set_config('app.tenant_id',%s,false)", (T,))
        cls.ontology = run("SELECT release_id FROM spine.ontology_types "
                           "WHERE kind='edge' LIMIT 1").fetchone()[0]
        run("INSERT INTO spine.releases (release_id, kind, ratified_by, "
            "ratified_at, note) VALUES (%s,'graph','founder (fixture)',"
            "'2026-08-06','one insert')", (RELEASE,))
        run("INSERT INTO spine.graph_releases (tenant_id, release_id, "
            "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
            (T, RELEASE, cls.ontology,
             '{"source":"synthetic fixture","ingestion_run":"one"}'))
        run("UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
            (TZ, T))
        # quiet hours that do not cover the present moment
        local = datetime.now(timezone.utc).astimezone(ZoneInfo(TZ))
        run("UPDATE spine.send_policy SET value = %s "
            "WHERE policy_key = 'quiet_hours'",
            (json.dumps({"start": f"{local + timedelta(hours=3):%H:%M}",
                         "end": f"{local + timedelta(hours=4):%H:%M}"}),))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    # -- the audience --------------------------------------------------------

    def _number(self):
        type(self).phone += 1
        return (f"+1{201 + self.phone // 100}555"
                f"{100 + self.phone % 100:04d}")

    def _notice(self, name, people, *, urgency):
        """`people`: (ref, phone or None, address or None, channels opted out
        of, declared). Returns (notice, outbox item)."""
        run, hall, before = self.conn.execute, f"hall-{name}", NOW - timedelta(
            hours=1)
        run("INSERT INTO spine.graph_nodes (tenant_id, release_id, "
            "ontology_release, node_id, node_type, label, epistemic_class, "
            "provenance) VALUES (%s,%s,%s,%s,'space',%s,'asserted_fact',"
            "'{\"source_document\":\"plan.pdf\"}')",
            (T, RELEASE, self.ontology, hall, f"Hall {name}"))
        for ref, phone, address, out, declared in people:
            if declared:
                run("INSERT INTO spine.declared_dependencies (tenant_id, "
                    "member_ref, target_ref, target_kind, relation, placed_at) "
                    "VALUES (%s,%s,%s,'space','depends on it',%s)",
                    (T, ref, hall, NOW - timedelta(days=5)))
            else:
                run("INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (T, ref, hall, NOW - timedelta(days=30), before, NOW))
            for channel, endpoint in (("sms", phone), ("email", address)):
                if endpoint is not None:
                    run("INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at, opted_out) VALUES (%s,%s,%s,%s,"
                        "'sis.contacts',%s,%s,%s)",
                        (T, ref, channel, endpoint, before, NOW,
                         channel in out))
        card = run("INSERT INTO spine.cards (tenant_id, base) VALUES "
                   "(%s,'triaged') RETURNING card_id", (T,)).fetchone()[0]
        drafted = assess_and_draft(
            self.conn, tenant_id=T, card_id=str(card), entities=[hall],
            owner_ref="ops-lead", now=NOW, urgency=urgency)
        self.assertEqual(drafted["recipient_count"], len(people))
        notice = drafted["notice_id"]
        record_approval(self.conn, tenant_id=T, notice_id=notice,
                        approver_ref="dean-rivera", reason=f"Hall {name}")
        item = run("INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                   "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                   "RETURNING outbox_id",
                   (T, json.dumps({"notice_id": notice}))).fetchone()[0]
        return notice, str(item)

    def _send(self, item):
        text, mail = _Wire(self.conn), _Wire(self.conn)
        self.conn.sent.clear()
        out = send.run_send(self.conn, tenant_id=T, outbox_id=item,
                            claimant="w-one", adapter=text, email_adapter=mail)
        return out, text, mail

    def _mints(self):
        return sum(q.startswith(MINT) for q in self.conn.sent)

    def _rows(self, notice):
        return self.conn.execute(
            "SELECT recipient_ref, channel, endpoint, state, detail, "
            "deferred_until - created_at, updated_at = created_at FROM "
            "spine.delivery_projections WHERE tenant_id = %s AND "
            "notice_id = %s ORDER BY recipient_ref COLLATE \"C\", "
            "channel DESC", (T, notice)).fetchall()

    def _withheld_seals(self, notice):
        return self.conn.execute(
            "SELECT payload->>'member_ref', payload->>'channel', "
            "payload->>'why' FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'delivery.endpoint_suppressed' AND "
            "payload->>'notice_id' = %s ORDER BY staging_seq",
            (T, notice)).fetchall()

    # -- the tests -----------------------------------------------------------

    def test_30_people_wait_for_as_many_statements_as_3(self):
        before = []
        for name, size in (("a", 3), ("b", 30), ("c", 3)):
            _, item = self._notice(f"count-{name}", [
                (f"c{name}-{i:02d}", self._number(),
                 f"c{name}-{i:02d}@example.edu", (), False)
                for i in range(size)], urgency="urgent")
            out, text, mail = self._send(item)
            self.assertEqual(out["accepted"], 2 * size)
            self.assertEqual((len(text.told), len(mail.told)), (size, size))
            self.assertEqual(self._mints(), 1,
                             "the mint sends a statement a row again: the "
                             "first person waits for everybody's")
            before.append(min(text.asked_before, mail.asked_before))
        # the reach limit reads every notice that went out before, so each
        # waits a little longer than the last: by the same step, whatever
        # its size
        self.assertEqual(before[1] - before[0], before[2] - before[1], before)

    def test_each_person_has_the_row_they_are_owed_on_each_channel(self):
        both, no_phone, stopped, odd = (self._number() for _ in range(4))
        strange, address = 'o-{a,"b"}\\NULL', '"{x,\\y}"@example.edu'
        notice, item = self._notice("owed", [
            ("o-both", both, "o-both@example.edu", (), False),
            ("o-gone", no_phone, "o-gone@example.edu", (), True),
            ("o-mail", None, "o-mail@example.edu", (), False),
            ("o-none", None, None, (), False),
            ("o-stop", stopped, "o-stop@example.edu", ("sms",), False),
            (strange, odd, address, (), False)], urgency="routine")
        self.conn.execute(
            "UPDATE spine.declared_dependencies SET revoked_at = now() "
            "WHERE tenant_id = %s AND member_ref = 'o-gone'", (T,))
        nothing = {"accepted": 0, "failed": 0, "ambiguous": 0,
                   "unroutable": 0, "withheld": 0}
        with mock.patch.object(send, "_drive_queued", return_value=nothing):
            out, _, _ = self._send(item)
        late = timedelta(minutes=15)
        gone = "endpoint_suppressed"
        want = {
            "o-both": [("sms", both, "queued", None, None),
                       ("email", "o-both@example.edu", "queued", HELD, late)],
            # no text can reach her, so her e-mail does not wait for one
            "o-mail": [("sms", None, gone, "no_endpoint", None),
                       ("email", "o-mail@example.edu", "queued", None, None)],
            "o-none": [("sms", None, gone, "no_endpoint", None),
                       ("email", None, gone, "no_endpoint", None)],
            "o-stop": [("sms", stopped, gone, "opted_out", None),
                       ("email", "o-stop@example.edu", "queued", None, None)],
            strange: [("sms", odd, "queued", None, None),
                      ("email", address, "queued", HELD, late)],
            "o-gone": [("sms", None, gone, "declaration_revoked", None),
                       ("email", None, gone, "declaration_revoked", None)]}
        self.assertEqual(self._mints(), 1)
        self.assertEqual(self._rows(notice), [
            (ref, *leg, True) for ref in sorted(want) for leg in want[ref]])
        # one seal a withheld row, person by person, the withdrawn last
        self.assertEqual(self._withheld_seals(notice), [
            ("o-mail", "sms", "no_endpoint"),
            ("o-none", "sms", "no_endpoint"),
            ("o-none", "email", "no_endpoint"),
            ("o-stop", "sms", "opted_out"),
            ("o-gone", "sms", "declaration_revoked"),
            ("o-gone", "email", "declaration_revoked")])
        self.assertEqual((out["suppressed"], out["withdrawn"],
                          out["deferred"]), (2, 1, 2))
        ids = self.conn.execute(
            "SELECT count(DISTINCT delivery_id), count(DISTINCT page_token) "
            "FROM spine.delivery_projections WHERE notice_id = %s",
            (notice,)).fetchone()
        self.assertEqual(ids, (12, 12), "two people share an id or a page")

    def test_a_row_that_does_not_wait_names_no_reason_for_a_wait(self):
        """An unplaced urgency goes out at once, and the plan says why. That
        sentence is the decision's; a row's detail is its wait's alone."""
        notice, item = self._notice("unplaced", [
            ("u-1", self._number(), "u-1@example.edu", (), False)],
            urgency=None)
        nothing = {"accepted": 0, "failed": 0, "ambiguous": 0,
                   "unroutable": 0, "withheld": 0}
        with mock.patch.object(send, "_drive_queued", return_value=nothing):
            self._send(item)
        text, mail = self._rows(notice)
        self.assertEqual(text[3:6], ("queued", None, None))
        self.assertEqual(mail[3], "queued")
        self.assertRegex(mail[4], "^urgency unclassified")
        self.assertEqual(mail[5], timedelta(minutes=15))

    def test_one_refused_row_undoes_the_whole_mint(self):
        notice, item = self._notice("refused", [
            (f"r-{i}", self._number() if i else None, f"r-{i}@example.edu",
             (), False) for i in range(5)], urgency="urgent")
        self.conn.execute(
            "ALTER TABLE spine.delivery_projections ADD CONSTRAINT not_her "
            "CHECK (recipient_ref <> 'r-2') NOT VALID")
        try:
            with self.assertRaisesRegex(psycopg.errors.CheckViolation,
                                        "not_her"):
                self._send(item)
        finally:
            self.conn.execute("ALTER TABLE spine.delivery_projections "
                              "DROP CONSTRAINT not_her")
        self.assertEqual(self._rows(notice), [])
        self.assertEqual(self._withheld_seals(notice), [])
        self.assertEqual(self.conn.execute(
            "SELECT n.state, o.state FROM spine.notices n, spine.outbox o "
            "WHERE n.notice_id = %s AND o.outbox_id = %s",
            (notice, item)).fetchone(), ("approved", "pending"))
        # and the same item goes out once the cause is gone
        out, text, mail = self._send(item)
        self.assertEqual((len(text.told), len(mail.told)), (4, 5))
        self.assertEqual(out["accepted"], 9)

    def test_a_row_that_is_there_already_is_refused_not_passed_over(self):
        notice, item = self._notice("there", [
            (f"t-{i}", self._number(), None, (), False) for i in range(3)],
            urgency="urgent")
        self.conn.execute(
            "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
            "recipient_ref, channel, endpoint, state) VALUES "
            "(%s,%s,'t-1','sms',%s,'queued')", (T, notice, self._number()))
        with self.assertRaises(psycopg.errors.UniqueViolation):
            self._send(item)
        self.assertEqual([r[0] for r in self._rows(notice)], ["t-1"])

    def test_when_nobody_can_be_told_the_record_still_says_so(self):
        notice, item = self._notice("silent", [
            (f"s-{i}", self._number(), None, ("sms",), False)
            for i in range(3)], urgency="routine")
        out, text, mail = self._send(item)
        self.assertEqual((text.told, mail.told, out["suppressed"]),
                         ([], [], 3))
        self.assertEqual(self._mints(), 1)
        self.assertEqual(
            [(r[0], r[1], r[3], r[4]) for r in self._rows(notice)],
            [(f"s-{i}", channel, "endpoint_suppressed", why)
             for i in range(3) for channel, why in
             (("sms", "opted_out"), ("email", "no_endpoint"))])
        self.assertEqual(len(self._withheld_seals(notice)), 6)


if __name__ == "__main__":
    unittest.main()
