"""ANYONE CAN ASK A NAMED HUMAN: the attack, round two (issue #528, slice 0).

Round two attacks the cures of round one. Each test drives a public entry
(her pages holding no cookie, the shield seats' console routes, the worker's
beat with the window passed in) into a state a person can reach. A clock
runs out by moving her request's start earlier through the owner
connection, the one direction the guard admits (the maker's own seam); no
test waits on the machine. A seat that has left is `active` false (0092),
through the maker's own `_leave`.

Every identity, campus, seat, word and number here is fictional. Failure
messages carry labels and counts, never a token or a salt.
"""
import json
import os
import pathlib
import sys
import threading
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import page_delivery, paging, record_requests  # noqa: E402
from packages.spine.console.dispatch_read import open_dispatch  # noqa: E402
from packages.spine.notify.freeze import set_freeze  # noqa: E402
from packages.spine.notify.provider import SendAmbiguous  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_ask_a_named_human as base  # noqa: E402

T1 = base.T1
T2 = base.T2
OFFICER, BACKUP = base.OFFICER, base.BACKUP
APPROVER, ONCALL_SEAT = base.APPROVER, base.ONCALL_SEAT
EP_ONCALL = base.EP_ONCALL
EP_BACKUP = "+12015550162"
AFTER_HOURS, BUSINESS = base.AFTER_HOURS, base.BUSINESS
WORDS = base.WORDS
RECORD_KINDS = ("record_request_unanswered", "record_request_flood")


def _record_pages(test):
    return test._q("SELECT count(*) FROM spine.pages WHERE tenant_id = %s "
                   "AND subject_kind = ANY(%s)", T1, list(RECORD_KINDS))[0][0]


# ── R2-1: the last shield seat leaves after an interim answer ──────────────
class InterimWithNoSeat(base._Door):

    def test_R2_1_an_interim_request_with_no_shield_seat_is_told_to_someone(self):  # noqa: E501
        """The officer answers her `proofing_needed`: her page tells her to
        call the campus safety office and give the number at the top of her
        page (A-1). Then both shield seats leave. Nobody on the campus can
        read or answer her request now (every other seat gets 403), and
        decision A says a request is never without a clock or a human who
        can answer it. Her request has neither: an interim request never
        escalates, and the page lane's no-shield-seat arm pages only a
        request with no answer of any kind (`r.interim_class IS NULL`), at
        any hour and after hours alike. She calls, gives her number, and
        nobody can find it; nobody is ever paged about it."""
        token, rid, _ = self._asked(f"{WORDS} (interim, then nobody)")
        self.assertEqual(self._answer(rid, "proofing_needed").status_code,
                         200)
        self._leave(OFFICER)
        self._leave(BACKUP)
        self._beat(BUSINESS, base.FakeWire())
        self._age(rid, 241)
        self._beat(AFTER_HOURS, base.FakeWire())
        paged = self._q(
            "SELECT count(*) FROM spine.pages WHERE tenant_id = %s AND "
            "subject_id = %s", T1, self._subject(rid))[0][0]
        self.assertEqual(
            (base._states(self._her(token)), paged >= 1), (["A-1"], True),
            "her page tells her to call and give her number, no active seat "
            "can read or answer her request, and nobody is paged for it on "
            "any beat, in business hours or after")


# ── R2-2: a closed flood releases one counted page per beat (issue #1522) ──
class ClosedFloodPages(base._Flooding):

    def test_R2_2_a_flood_closed_without_the_bulk_answer_pages_once_a_beat(self):  # noqa: E501
        """CURED (#1522, founder R12 A: one counted text per round). Anyone
        can open a flood episode; thirty questions are marked; a seat closes
        the episode without the bulk answer so each marked request keeps its
        own clock. Their clocks run out together, and on the first beat after
        hours the on-call receives ONE counted page stating all 30 waiting
        questions, not thirty separate texts; a second beat sends none."""
        asked = self._flood(51, "storm")
        [(opener,)] = self._q("SELECT request_id::text FROM "
                              "spine.record_requests WHERE tenant_id = %s "
                              "AND flood_opens", T1)
        marked = [rid for _t, rid, _ in asked[21:]]
        self.assertEqual(len(marked), 30)
        self._sign_in(BACKUP)
        r = self.client.post(
            f"/api/console/record-requests/floods/{opener}/end",
            json={"answer_all_not_a_record_request": False})
        self.client.cookies.clear()
        self.assertEqual(r.status_code, 200, r.text)
        for rid in marked:
            self._age(rid, 241)
        before = _record_pages(self)
        wire = base.FakeWire()
        self._beat(AFTER_HOURS, wire)
        sent = _record_pages(self) - before
        self.assertEqual(
            sent, 1, f"one beat after a flood's close paged the on-call {sent} "
                     f"times ({len(wire.sent)} texts on the fake wire)")
        [(page_id, item_count)] = self._q(
            "SELECT page_id::text, item_count FROM spine.pages "
            "WHERE tenant_id = %s AND subject_kind = 'record_request_unanswered' "
            "ORDER BY sent_at DESC, page_id DESC LIMIT 1", T1)
        self.assertEqual(item_count, 30)
        [(linked,)] = self._q(
            "SELECT count(*) FROM spine.record_request_page_items "
            "WHERE tenant_id = %s AND page_id = %s", T1, page_id)
        self.assertEqual(linked, 30)
        matched = [body for ep, body, _ref in wire.sent
                   if ep == EP_ONCALL and f"(ref {page_id})" in body]
        self.assertEqual(len(matched), 1)
        self.assertIn("30 questions are waiting", matched[0])
        self.assertIn("DRAFT", matched[0])
        self.assertNotIn("storm", matched[0])
        for rid in marked:
            self.assertNotIn(rid, matched[0])
            self.assertNotIn(record_requests.ref(rid), matched[0])
        again = base.FakeWire()
        self._beat(AFTER_HOURS, again)
        self.assertEqual(_record_pages(self) - before, 1)
        self.assertEqual(again.sent, [])


# ── R2-3: with no shield seat, the on-call gets one counted page per beat ──
class NoSeatPages(base._Door):

    def test_R2_3_with_no_shield_seat_the_on_call_is_paged_once_a_beat(self):  # noqa: E501
        """CURED (#1522, founder R12 A: one counted text per round). Ten
        questions wait unanswered when the last shield seat leaves; beat 1
        creates ONE counted page of 10. Five more questions arrive; beat 2
        ignores the already-batched 10 and creates ONE counted page of 5.
        Beat 3 creates none."""
        first_ten = [self._asked(f"{WORDS} (waiting {i})")[1]
                     for i in range(10)]
        self._leave(OFFICER)
        self._leave(BACKUP)
        before = _record_pages(self)
        wire1 = base.FakeWire()
        self._beat(BUSINESS, wire1)
        first = _record_pages(self) - before
        next_five = [
            self._asked(f"Fictional question from nobody, number {i}.")[1]
            for i in range(5)]
        wire2 = base.FakeWire()
        self._beat(BUSINESS, wire2)
        second = _record_pages(self) - before - first
        wire3 = base.FakeWire()
        self._beat(BUSINESS, wire3)
        third = _record_pages(self) - before - first - second
        self.assertEqual(
            (first, second, third), (1, 1, 0),
            f"with no shield seat the on-call was paged {first}, {second}, "
            f"{third} times across three beats")
        rows = self._q(
            "SELECT page_id::text, item_count FROM spine.pages "
            "WHERE tenant_id = %s AND subject_kind = 'record_request_unanswered' "
            "ORDER BY sent_at ASC, page_id ASC", T1)
        self.assertEqual([c for _pid, c in rows], [10, 5])
        p1, p2 = rows[0][0], rows[1][0]
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.record_request_page_items "
                    "WHERE tenant_id = %s AND page_id = %s", T1, p1), [(10,)])
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.record_request_page_items "
                    "WHERE tenant_id = %s AND page_id = %s", T1, p2), [(5,)])
        self.assertEqual(
            {s for (s,) in self._q(
                "SELECT subject_id::text FROM spine.record_request_page_items "
                "WHERE tenant_id = %s AND page_id = %s", T1, p1)},
            {self._subject(r) for r in first_ten})
        self.assertEqual(
            {s for (s,) in self._q(
                "SELECT subject_id::text FROM spine.record_request_page_items "
                "WHERE tenant_id = %s AND page_id = %s", T1, p2)},
            {self._subject(r) for r in next_five})
        self.assertEqual(len(wire1.sent), 1)
        self.assertIn("10 questions are waiting", wire1.sent[0][1])
        self.assertIn("DRAFT", wire1.sent[0][1])
        self.assertEqual(len(wire2.sent), 1)
        self.assertIn("5 questions are waiting", wire2.sent[0][1])
        self.assertIn("DRAFT", wire2.sent[0][1])
        self.assertEqual(wire3.sent, [])


class _AmbiguousWire:
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, body, client_ref))
        raise SendAmbiguous("simulated timeout")


# ── R12 A adversarial proofs: ack isolation, backup/retry counts, RLS, races
class CountedRecordPages(base._Door):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        base._open(cls, started=True)

    def _set_roster_with_backup(self):
        self._sign_in(APPROVER)
        r = self.client.put(
            "/api/console/oncall/roster",
            json={"primary_ref": ONCALL_SEAT, "primary_endpoint": EP_ONCALL,
                  "backup_ref": APPROVER, "backup_endpoint": EP_BACKUP})
        self.client.cookies.clear()
        self.assertEqual(r.status_code, 200, r.text)

    def test_ack_stops_only_the_counted_pages_escalation_while_questions_stay_open(self):  # noqa: E501
        """R12 A ack isolation: acknowledging the counted page stops ONLY
        that page's escalation (no stale seal, no backup text, no manual
        fallback); every individual record request keeps its own clock and
        stays open for the shield seats."""
        self._set_roster_with_backup()
        rids = [self._asked(f"{WORDS} (ack-iso-{i})")[1] for i in range(6)]
        for rid in rids:
            self._age(rid, 241)
        wire = base.FakeWire()
        self._beat(AFTER_HOURS, wire)
        [(page_id, item_count)] = self._q(
            "SELECT page_id::text, item_count FROM spine.pages "
            "WHERE tenant_id = %s AND subject_kind = 'record_request_unanswered' "
            "  AND acked_at IS NULL "
            "ORDER BY sent_at DESC, page_id DESC LIMIT 1", T1)
        self.assertEqual(item_count, 6)
        self.assertEqual(
            len([b for ep, b, _ in wire.sent
                 if ep == EP_ONCALL and f"(ref {page_id})" in b]), 1)
        paging.acknowledge_page(
            self.conn, tenant_id=T1, page_id=page_id, actor_ref=ONCALL_SEAT)
        self._q(
            "UPDATE spine.pages SET ack_deadline = now() - interval '5 mins' "
            "WHERE tenant_id = %s AND page_id = %s", T1, page_id)
        after_ack = base.FakeWire()
        self._beat(AFTER_HOURS, after_ack)
        self.assertEqual(
            self._q("SELECT acked_by, stale_sealed_at FROM spine.pages "
                    "WHERE tenant_id = %s AND page_id = %s", T1, page_id),
            [(ONCALL_SEAT, None)])
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.page_deliveries "
                    "WHERE tenant_id = %s AND page_id = %s", T1, page_id),
            [(0,)])
        self.assertEqual(
            [s for s in after_ack.sent if page_id in s[1]], [])
        # Every individual request stays open and answerable on its own clock.
        open_rows = self._q(
            "SELECT request_id::text, final_class, interim_class "
            "FROM spine.record_requests "
            "WHERE tenant_id = %s AND request_id = ANY(%s::uuid[])", T1, rids)
        self.assertEqual(len(open_rows), 6)
        for _rid, final_cls, interim_cls in open_rows:
            self.assertIsNone(final_cls)
            self.assertIsNone(interim_cls)
        listed_ids = {i["request_id"] for i in self._list(BACKUP)["requests"]}
        self.assertTrue(set(rids) <= listed_ids)
        for rid in rids:
            self.assertEqual(
                self._answer(rid, "not_proved", BACKUP).status_code, 200)

    def test_backup_escalation_and_retry_carry_the_exact_count_with_zero_pii(self):  # noqa: E501
        """An ambiguous try 1, its try 2 retry, and an unacknowledged backup
        escalation ALL carry the exact durable count from `spine.pages`, in
        one text each, with DRAFT wording and zero PII (no question words, no
        request UUIDs, no 8-hex refs, no salts)."""
        self._set_roster_with_backup()
        marker = "fictional-secret-phrase-z9q"
        rids = [self._asked(f"{WORDS} ({marker}-{i})")[1] for i in range(4)]
        for rid in rids:
            self._age(rid, 241)
        salts = dict(self._salts())
        ambig = _AmbiguousWire()
        self._beat(AFTER_HOURS, ambig)
        [(page_id, item_count)] = self._q(
            "SELECT page_id::text, item_count FROM spine.pages "
            "WHERE tenant_id = %s AND subject_kind = 'record_request_unanswered' "
            "  AND acked_at IS NULL "
            "ORDER BY sent_at DESC, page_id DESC LIMIT 1", T1)
        self.assertEqual(item_count, 4)
        try1 = [b for ep, b, _ in ambig.sent
                if ep == EP_ONCALL and f"(ref {page_id})" in b]
        self.assertEqual(
            try1,
            [page_delivery.RECORD_REQUEST_COUNTED_BODY.format(
                count_phrase="4 questions are", page_id=page_id)])
        self.assertIn("DRAFT", try1[0])

        # Try 2 retry reads durable item_count and carries the exact count.
        retry_wire = base.FakeWire()
        self._beat(AFTER_HOURS, retry_wire)
        try2 = [b for ep, b, _ in retry_wire.sent
                if ep == EP_ONCALL and f"(ref {page_id})" in b]
        self.assertEqual(try2, try1)

        # Stale escalation sends ONE counted backup text to backup seat.
        self._q(
            "UPDATE spine.pages SET ack_deadline = now() - interval '5 mins' "
            "WHERE tenant_id = %s AND page_id = %s", T1, page_id)
        backup_wire = base.FakeWire()
        self._beat(AFTER_HOURS, backup_wire)
        backup_texts = [b for ep, b, _ in backup_wire.sent
                        if ep == EP_BACKUP and f"(ref {page_id})" in b]
        self.assertEqual(
            backup_texts,
            [page_delivery.RECORD_REQUEST_COUNTED_BACKUP_BODY.format(
                count_phrase="4 questions have", page_id=page_id)])
        self.assertIn("DRAFT", backup_texts[0])

        # Zero PII across primary, retry, and backup texts.
        all_bodies = "\n".join(try1 + try2 + backup_texts)
        self.assertNotIn(marker, all_bodies)
        self.assertNotIn(WORDS, all_bodies)
        for rid in rids:
            self.assertNotIn(rid, all_bodies)
            self.assertNotIn(uuid.UUID(rid).hex, all_bodies)
            self.assertNotIn(record_requests.ref(rid), all_bodies)
            salt = salts[rid]
            if salt:
                self.assertNotIn(salt.hex(), all_bodies)
        # Clean up open requests & page so sibling tests in this class start clean.
        paging.acknowledge_page(
            self.conn, tenant_id=T1, page_id=page_id, actor_ref=APPROVER)
        for rid in rids:
            self.assertEqual(
                self._answer(rid, "not_proved", BACKUP).status_code, 200)

    def test_tenant_isolation_and_append_only_membership_guard(self):
        """Campus T2's questions never mix into T1's counted page; RLS hides
        T1's membership rows from T2 under `spine_app`; and the append-only
        guard refuses UPDATE, DELETE, TRUNCATE, and non-record-request page
        links even under `session_replication_role = replica`."""
        t1_rids = [self._asked(f"{WORDS} (iso-t1-{i})")[1] for i in range(3)]
        for rid in t1_rids:
            self._age(rid, 241)

        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'ask-r12-two', 'Ask R12 Two College', "
                "true) ON CONFLICT DO NOTHING", (T2,))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref, "
                "channel) VALUES (%s, 't2-oncall', 'seam') "
                "ON CONFLICT DO NOTHING", (T2,))
        os.environ["SPINE_TENANT_ID"] = T2
        try:
            t2_rids = []
            for i in range(2):
                _, rid = record_requests.file_request(
                    self.conn, tenant_id=T2,
                    words=f"{WORDS} (iso-t2-{i})", tripwire=False)
                t2_rids.append(rid)
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T2,))
                cur.execute(
                    "UPDATE spine.record_requests "
                    "SET created_at = created_at - interval '241 mins' "
                    "WHERE tenant_id = %s AND request_id = ANY(%s::uuid[])",
                    (T2, t2_rids))
            record_requests.sweep(self.conn, tenant_id=T2)
        finally:
            os.environ["SPINE_TENANT_ID"] = T1
            self.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                              (T1,))

        wire1 = base.FakeWire()
        self._beat(AFTER_HOURS, wire1)
        [(t1_page, t1_count)] = self._q(
            "SELECT page_id::text, item_count FROM spine.pages "
            "WHERE tenant_id = %s AND subject_kind = 'record_request_unanswered' "
            "  AND acked_at IS NULL "
            "ORDER BY sent_at DESC, page_id DESC LIMIT 1", T1)
        self.assertEqual(t1_count, 3)

        # Under spine_app with tenant T2, T1's page items are invisible (RLS).
        with psycopg.connect(db_util.DSN) as app:
            with app.cursor() as cur:
                cur.execute("SET LOCAL ROLE spine_app")
                cur.execute("SELECT set_config('app.tenant_id', %s, true)",
                            (T2,))
                cur.execute(
                    "SELECT count(*) FROM spine.record_request_page_items")
                self.assertEqual(cur.fetchone()[0], 0)
            app.rollback()

        # T2 sweeps independently and gets its own counted page of 2.
        try:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T2,))
            t2_out = paging.sweep_pages(
                self.conn, tenant_id=T2, window_at=AFTER_HOURS)
            self.assertEqual(t2_out["pages_sent"], 1)
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T2,))
                cur.execute(
                    "SELECT item_count FROM spine.pages "
                    "WHERE tenant_id = %s "
                    "  AND subject_kind = 'record_request_unanswered'",
                    (T2,))
                self.assertEqual(cur.fetchall(), [(2,)])
        finally:
            self.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                              (T1,))

        # Guard refuses UPDATE, DELETE, TRUNCATE, and wrong subject_kind page
        # links under both normal mode and session_replication_role = replica.
        for replica in (False, True):
            for sql, params in (
                ("UPDATE spine.record_request_page_items SET page_id = page_id "
                 "WHERE tenant_id = %s AND page_id = %s", (T1, t1_page)),
                ("DELETE FROM spine.record_request_page_items "
                 "WHERE tenant_id = %s AND page_id = %s", (T1, t1_page)),
                ("TRUNCATE spine.record_request_page_items", ()),
            ):
                with psycopg.connect(db_util.DSN) as c:
                    with c.cursor() as cur:
                        cur.execute(
                            "SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))
                        if replica:
                            cur.execute("SET session_replication_role = replica")
                        with self.assertRaises(psycopg.errors.CheckViolation):
                            cur.execute(sql, params)
                    c.rollback()

        # Inserting a membership item pointing to a non-record-request page
        # or to a legacy record_request_unanswered page with item_count IS NULL
        # is refused.
        with psycopg.connect(db_util.DSN) as c:
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))
                cur.execute(
                    "INSERT INTO spine.pages (tenant_id, subject_kind, "
                    "subject_id, card_id, contact_ref, channel, ack_deadline) "
                    "VALUES (%s, 'fold_quarantine', %s, NULL, %s, 'seam', "
                    "now() + interval '30 mins') RETURNING page_id",
                    (T1, str(uuid.uuid4()), ONCALL_SEAT))
                (other_page,) = cur.fetchone()
                with self.assertRaises(psycopg.errors.CheckViolation):
                    cur.execute(
                        "INSERT INTO spine.record_request_page_items "
                        "(tenant_id, page_id, subject_id) VALUES (%s, %s, %s)",
                        (T1, other_page, str(uuid.uuid4())))
            c.rollback()
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))
                cur.execute(
                    "INSERT INTO spine.pages (tenant_id, subject_kind, "
                    "subject_id, card_id, contact_ref, channel, ack_deadline) "
                    "VALUES (%s, 'record_request_unanswered', %s, NULL, %s, "
                    "'seam', now() + interval '30 mins') RETURNING page_id",
                    (T1, str(uuid.uuid4()), ONCALL_SEAT))
                (legacy_page,) = cur.fetchone()
                with self.assertRaises(psycopg.errors.CheckViolation):
                    cur.execute(
                        "INSERT INTO spine.record_request_page_items "
                        "(tenant_id, page_id, subject_id) VALUES (%s, %s, %s)",
                        (T1, legacy_page, str(uuid.uuid4())))
            c.rollback()

        paging.acknowledge_page(
            self.conn, tenant_id=T1, page_id=t1_page, actor_ref=ONCALL_SEAT)
        for rid in t1_rids:
            self.assertEqual(
                self._answer(rid, "not_proved", BACKUP).status_code, 200)

    def test_concurrent_beats_write_one_counted_page_with_no_double_paging(self):  # noqa: E501
        """Two concurrent workers sweeping the same 8 due record requests on
        separate connections produce strictly ONE counted page with count 8
        and zero double-paged requests."""
        rids = [self._asked(f"{WORDS} (concurrent-{i})")[1] for i in range(8)]
        for rid in rids:
            self._age(rid, 241)
        record_requests.sweep(self.conn, tenant_id=T1)
        before = _record_pages(self)
        barrier = threading.Barrier(2)
        results = []
        errors = []

        def worker_sweep():
            c = psycopg.connect(db_util.DSN, autocommit=True)
            try:
                with c.cursor() as cur:
                    cur.execute(
                        "SELECT set_config('app.tenant_id', %s, false)", (T1,))
                barrier.wait(timeout=10)
                results.append(
                    paging.sweep_pages(c, tenant_id=T1, window_at=AFTER_HOURS))
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)
            finally:
                c.close()

        threads = [threading.Thread(target=worker_sweep) for _ in range(2)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=30)
        self.assertEqual(errors, [])
        self.assertEqual(len(results), 2)
        self.assertEqual(sum(r["pages_sent"] for r in results), 1)
        self.assertEqual(_record_pages(self) - before, 1)
        [(page_id, item_count)] = self._q(
            "SELECT page_id::text, item_count FROM spine.pages "
            "WHERE tenant_id = %s AND subject_kind = 'record_request_unanswered' "
            "  AND acked_at IS NULL "
            "ORDER BY sent_at DESC, page_id DESC LIMIT 1", T1)
        self.assertEqual(item_count, 8)
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.record_request_page_items "
                    "WHERE tenant_id = %s AND page_id = %s", T1, page_id),
            [(8,)])
        paging.acknowledge_page(
            self.conn, tenant_id=T1, page_id=page_id, actor_ref=ONCALL_SEAT)
        for rid in rids:
            self.assertEqual(
                self._answer(rid, "not_proved", BACKUP).status_code, 200)

    def test_F2_post_scrub_unlinkability_and_immutability(self):
        """F2 (0147 post-scrub unlinkability): `spine.record_request_page_items`
        carries ONLY HMAC commitments (`subject_id`), zero `request_id` column.
        After answering, aging past retention, and running `record_requests.sweep()`
        so `seal_salt IS NULL`, no column or UUID in `record_request_page_items`
        matches `request_id`, and UPDATE/DELETE/TRUNCATE remain refused
        (SQLSTATE 23514) in both normal and replica modes."""
        _, rid, _ = self._asked(f"{WORDS} (post-scrub-unlink)")
        self._age(rid, 241)
        wire = base.FakeWire()
        self._beat(AFTER_HOURS, wire)
        [(page_id,)] = self._q(
            "SELECT page_id::text FROM spine.pages "
            "WHERE tenant_id = %s AND subject_kind = 'record_request_unanswered' "
            "  AND acked_at IS NULL "
            "ORDER BY sent_at DESC, page_id DESC LIMIT 1", T1)
        self.assertEqual(
            self._answer(rid, "not_proved", BACKUP).status_code, 200)
        self._q(
            "UPDATE spine.record_requests "
            "SET created_at = created_at - interval '40 days', "
            "    final_at = final_at - interval '31 days' "
            "WHERE tenant_id = %s AND request_id = %s", T1, rid)
        sweep_out = record_requests.sweep(self.conn, tenant_id=T1)
        self.assertGreaterEqual(sweep_out["scrubbed"], 1)
        self.assertEqual(
            self._q("SELECT seal_salt IS NULL FROM spine.record_requests "
                    "WHERE tenant_id = %s AND request_id = %s", T1, rid),
            [(True,)])

        # (a) No `request_id` column exists on `spine.record_request_page_items`.
        cols = {c for (c,) in self._q(
            "SELECT column_name FROM information_schema.columns "
            "WHERE table_schema = 'spine' "
            "  AND table_name = 'record_request_page_items'")}
        self.assertNotIn("request_id", cols)
        self.assertEqual(cols, {"tenant_id", "page_id", "subject_id",
                                "created_at"})

        # (b) No UUID stored in `record_request_page_items` matches `rid`.
        stored_uuids = {
            val for row in self._q(
                "SELECT tenant_id::text, page_id::text, subject_id::text "
                "FROM spine.record_request_page_items WHERE tenant_id = %s",
                T1)
            for val in row}
        self.assertNotIn(rid, stored_uuids)

        # (c) UPDATE/DELETE/TRUNCATE still refused (SQLSTATE 23514) even in
        # replica mode after scrub.
        for replica in (False, True):
            for sql, params in (
                ("UPDATE spine.record_request_page_items SET page_id = page_id "
                 "WHERE tenant_id = %s AND page_id = %s", (T1, page_id)),
                ("DELETE FROM spine.record_request_page_items "
                 "WHERE tenant_id = %s AND page_id = %s", (T1, page_id)),
                ("TRUNCATE spine.record_request_page_items", ()),
            ):
                with psycopg.connect(db_util.DSN) as c:
                    with c.cursor() as cur:
                        cur.execute(
                            "SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))
                        if replica:
                            cur.execute(
                                "SET session_replication_role = replica")
                        with self.assertRaises(
                                psycopg.errors.CheckViolation) as cm:
                            cur.execute(sql, params)
                        self.assertEqual(cm.exception.sqlstate, "23514")
                    c.rollback()
        paging.acknowledge_page(
            self.conn, tenant_id=T1, page_id=page_id, actor_ref=ONCALL_SEAT)

    def test_F3_live_send_time_count_and_0153_schema_constraints(self):
        """F3 (DEFECT-3-LIVE + 0153 constraints):
        (1) Freeze sends -> sweep 4 due questions -> answer all 4 -> lift
            freeze -> deliver_due sends 0 texts (`wire.sent == []`).
        (2) Freeze sends -> sweep 4 due questions -> answer 2 -> lift freeze ->
            deliver_due texts '2 questions are waiting' (not 4).
        (3) 0153 rejects item_count on non-record_request_unanswered pages and
            refuses UPDATE spine.pages SET item_count = ... (normal & replica)."""
        # Scenario 1: all 4 answered during send freeze -> 0 texts sent.
        set_freeze(self.conn, actor_ref=APPROVER,
                   reason="F3 witness freeze 1", frozen=True, tenant_id=T1)
        try:
            rids_all = [self._asked(f"{WORDS} (f3-all-{i})")[1]
                        for i in range(4)]
            for rid in rids_all:
                self._age(rid, 241)
            held_wire = base.FakeWire()
            self._beat(AFTER_HOURS, held_wire)
            self.assertEqual(held_wire.sent, [])
            [(page_all, count_all)] = self._q(
                "SELECT page_id::text, item_count FROM spine.pages "
                "WHERE tenant_id = %s "
                "  AND subject_kind = 'record_request_unanswered' "
                "  AND acked_at IS NULL "
                "ORDER BY sent_at DESC, page_id DESC LIMIT 1", T1)
            self.assertEqual(count_all, 4)
            for rid in rids_all:
                self.assertEqual(
                    self._answer(rid, "not_proved", BACKUP).status_code, 200)
        finally:
            set_freeze(self.conn, actor_ref=APPROVER,
                       reason="F3 witness lift 1", frozen=False, tenant_id=T1)
        after_all_wire = base.FakeWire()
        out_all = page_delivery.deliver_due(
            self.conn, tenant_id=T1, wire=after_all_wire)
        self.assertEqual(after_all_wire.sent, [])
        self.assertEqual(out_all["sent"], 0)
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.page_delivery_attempts "
                    "WHERE tenant_id = %s AND page_id = %s", T1, page_all),
            [(0,)])
        paging.acknowledge_page(
            self.conn, tenant_id=T1, page_id=page_all, actor_ref=ONCALL_SEAT)

        # Scenario 2: 2 of 4 answered during send freeze -> texts "2 questions are waiting".
        set_freeze(self.conn, actor_ref=APPROVER,
                   reason="F3 witness freeze 2", frozen=True, tenant_id=T1)
        try:
            rids_half = [self._asked(f"{WORDS} (f3-half-{i})")[1]
                         for i in range(4)]
            for rid in rids_half:
                self._age(rid, 241)
            held_wire2 = base.FakeWire()
            self._beat(AFTER_HOURS, held_wire2)
            self.assertEqual(held_wire2.sent, [])
            [(page_half, count_half)] = self._q(
                "SELECT page_id::text, item_count FROM spine.pages "
                "WHERE tenant_id = %s "
                "  AND subject_kind = 'record_request_unanswered' "
                "  AND acked_at IS NULL "
                "ORDER BY sent_at DESC, page_id DESC LIMIT 1", T1)
            self.assertEqual(count_half, 4)
            for rid in rids_half[:2]:
                self.assertEqual(
                    self._answer(rid, "not_proved", BACKUP).status_code, 200)
        finally:
            set_freeze(self.conn, actor_ref=APPROVER,
                       reason="F3 witness lift 2", frozen=False, tenant_id=T1)
        after_half_wire = base.FakeWire()
        out_half = page_delivery.deliver_due(
            self.conn, tenant_id=T1, wire=after_half_wire)
        self.assertEqual(out_half["sent"], 1)
        self.assertEqual(len(after_half_wire.sent), 1)
        self.assertIn("2 questions are waiting", after_half_wire.sent[0][1])
        self.assertNotIn("4 questions", after_half_wire.sent[0][1])

        # Scenario 3: 0153 schema constraints on spine.pages.item_count.
        with psycopg.connect(db_util.DSN) as c:
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))
                with self.assertRaises(psycopg.errors.CheckViolation):
                    cur.execute(
                        "INSERT INTO spine.pages (tenant_id, subject_kind, "
                        "subject_id, card_id, contact_ref, channel, "
                        "ack_deadline, item_count) VALUES (%s, "
                        "'fold_quarantine', %s, NULL, %s, 'seam', "
                        "now() + interval '30 mins', 2)",
                        (T1, str(uuid.uuid4()), ONCALL_SEAT))
            c.rollback()

        for replica in (False, True):
            with psycopg.connect(db_util.DSN) as c:
                with c.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                                (T1,))
                    if replica:
                        cur.execute("SET session_replication_role = replica")
                    with self.assertRaises(
                            psycopg.errors.CheckViolation) as cm:
                        cur.execute(
                            "UPDATE spine.pages SET item_count = 99 "
                            "WHERE tenant_id = %s AND page_id = %s",
                            (T1, page_half))
                    self.assertEqual(cm.exception.sqlstate, "23514")
                c.rollback()

        paging.acknowledge_page(
            self.conn, tenant_id=T1, page_id=page_half, actor_ref=ONCALL_SEAT)
        for rid in rids_half[2:]:
            self.assertEqual(
                self._answer(rid, "not_proved", BACKUP).status_code, 200)

    def test_F1_dispatch_and_manual_required_lists_carry_item_count(self):
        """F1 (founder R12 A): both `open_dispatch()` (and GET /api/console/dispatch)
        AND `GET /api/console/pages/manual-required` return `item_count == 3`
        for a 3-question counted page and `None` for non-counted pages."""
        # Set primary-only roster so overdue pages move straight to manual_required.
        self._sign_in(APPROVER)
        r = self.client.put(
            "/api/console/oncall/roster",
            json={"primary_ref": ONCALL_SEAT, "primary_endpoint": EP_ONCALL})
        self.client.cookies.clear()
        self.assertEqual(r.status_code, 200, r.text)

        rids = [self._asked(f"{WORDS} (f1-list-{i})")[1] for i in range(3)]
        for rid in rids:
            self._age(rid, 241)
        # Also create one non-counted fold_quarantine page.
        [(other_page,)] = self._q(
            "INSERT INTO spine.pages (tenant_id, subject_kind, subject_id, "
            "card_id, contact_ref, channel, ack_deadline) "
            "VALUES (%s, 'fold_quarantine', %s, NULL, %s, 'seam', "
            "now() + interval '30 mins') RETURNING page_id::text",
            T1, str(uuid.uuid4()), ONCALL_SEAT)

        self._beat(AFTER_HOURS, base.FakeWire())
        [(counted_page,)] = self._q(
            "SELECT page_id::text FROM spine.pages "
            "WHERE tenant_id = %s AND subject_kind = 'record_request_unanswered' "
            "  AND acked_at IS NULL "
            "ORDER BY sent_at DESC, page_id DESC LIMIT 1", T1)

        # Direct open_dispatch() read
        dispatch_model = open_dispatch(self.conn, tenant_id=T1)
        by_id = {p.page_id: p for p in dispatch_model.pages}
        self.assertEqual(by_id[counted_page].item_count, 3)
        self.assertIsNone(by_id[other_page].item_count)

        # HTTP GET /api/console/dispatch
        self._sign_in(APPROVER)
        disp_resp = self.client.get("/api/console/dispatch")
        self.assertEqual(disp_resp.status_code, 200, disp_resp.text)
        http_by_id = {p["page_id"]: p for p in disp_resp.json()["pages"]}
        self.assertEqual(http_by_id[counted_page]["item_count"], 3)
        self.assertIsNone(http_by_id[other_page]["item_count"])

        # Advance both pages past ack_deadline -> stale seal -> manual_required
        self._q(
            "UPDATE spine.pages SET ack_deadline = now() - interval '5 mins' "
            "WHERE tenant_id = %s AND page_id = ANY(%s::uuid[])",
            T1, [counted_page, other_page])
        self._beat(AFTER_HOURS, base.FakeWire())

        # HTTP GET /api/console/pages/manual-required
        manual_resp = self.client.get("/api/console/pages/manual-required")
        self.client.cookies.clear()
        self.assertEqual(manual_resp.status_code, 200, manual_resp.text)
        manual_by_id = {p["page_id"]: p for p in manual_resp.json()["pages"]}
        self.assertEqual(manual_by_id[counted_page]["item_count"], 3)
        self.assertIsNone(manual_by_id[other_page]["item_count"])

        for pid in (counted_page, other_page):
            paging.acknowledge_page(
                self.conn, tenant_id=T1, page_id=pid, actor_ref=ONCALL_SEAT)
        for rid in rids:
            self.assertEqual(
                self._answer(rid, "not_proved", BACKUP).status_code, 200)

    def test_F4_spine_app_role_sweep_delivery_rls_and_immutability(self):
        """F4 (runtime role `spine_app` coverage):
        - `paging.sweep_pages` and `page_delivery.deliver_due` run cleanly as
          `spine_app`, writing `spine.pages` & `spine.record_request_page_items`
          and firing 0153's ENABLE ALWAYS triggers;
        - Direct INSERT into `spine.record_request_page_items` as `spine_app`
          for a foreign campus is refused by RLS;
        - UPDATE and DELETE as `spine_app` are refused."""
        rids = [self._asked(f"{WORDS} (f4-app-{i})")[1] for i in range(3)]
        for rid in rids:
            self._age(rid, 241)
        record_requests.sweep(self.conn, tenant_id=T1)

        wire = base.FakeWire()
        with psycopg.connect(db_util.DSN, autocommit=True) as app_conn:
            with app_conn.cursor() as cur:
                cur.execute("SET ROLE spine_app")
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))
            sweep_res = paging.sweep_pages(
                app_conn, tenant_id=T1, window_at=AFTER_HOURS)
            self.assertEqual(sweep_res["pages_sent"], 1)
            deliv_res = page_delivery.deliver_due(
                app_conn, tenant_id=T1, wire=wire)
            self.assertEqual(deliv_res["sent"], 1)
            self.assertEqual(deliv_res["accepted"], 1)

        [(page_id, item_count)] = self._q(
            "SELECT page_id::text, item_count FROM spine.pages "
            "WHERE tenant_id = %s AND subject_kind = 'record_request_unanswered' "
            "  AND acked_at IS NULL "
            "ORDER BY sent_at DESC, page_id DESC LIMIT 1", T1)
        self.assertEqual(item_count, 3)
        self.assertEqual(len(wire.sent), 1)
        self.assertIn("3 questions are waiting", wire.sent[0][1])

        # Under SET LOCAL ROLE spine_app with tenant T2, direct INSERT targeting
        # foreign campus T1 is refused by RLS (InsufficientPrivilege).
        with psycopg.connect(db_util.DSN) as c:
            with c.cursor() as cur:
                cur.execute("SET LOCAL ROLE spine_app")
                cur.execute("SELECT set_config('app.tenant_id', %s, true)",
                            (T2,))
                with self.assertRaises((psycopg.errors.InsufficientPrivilege,
                                        psycopg.errors.CheckViolation)):
                    cur.execute(
                        "INSERT INTO spine.record_request_page_items "
                        "(tenant_id, page_id, subject_id) VALUES (%s, %s, %s)",
                        (T1, page_id, str(uuid.uuid4())))
            c.rollback()

        # Under SET LOCAL ROLE spine_app on own campus T1, UPDATE and DELETE
        # on record_request_page_items are refused.
        for sql in (
            "UPDATE spine.record_request_page_items SET page_id = page_id "
            "WHERE tenant_id = %s AND page_id = %s",
            "DELETE FROM spine.record_request_page_items "
            "WHERE tenant_id = %s AND page_id = %s",
        ):
            with psycopg.connect(db_util.DSN) as c:
                with c.cursor() as cur:
                    cur.execute("SET LOCAL ROLE spine_app")
                    cur.execute("SELECT set_config('app.tenant_id', %s, true)",
                                (T1,))
                    with self.assertRaises((psycopg.errors.CheckViolation,
                                            psycopg.errors.InsufficientPrivilege)):
                        cur.execute(sql, (T1, page_id))
                c.rollback()

        paging.acknowledge_page(
            self.conn, tenant_id=T1, page_id=page_id, actor_ref=ONCALL_SEAT)
        for rid in rids:
            self.assertEqual(
                self._answer(rid, "not_proved", BACKUP).status_code, 200)


if __name__ == "__main__":
    unittest.main()
