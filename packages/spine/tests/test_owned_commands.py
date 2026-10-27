"""The owned command path, in process, on real PostgreSQL (`db_util`).

Witnesses W1-W14 of unit OC-1: the request digest, the claim under
concurrency, the writer's own compare-and-swap, the row's content, the six
operations against their legacy routes, the seat inside the transaction, the
subject model, the closed request models, the refusal map, strict input, a
failure at COMMIT, and the isolation level. `OwnedDb` (the builders) and
`seed` (the shared rows) are the fixture the HTTP and process modules import;
each test class builds its own database with `db_util.start_db()`, then seeds.
W37 and W38 are here too: a new command id on a body otherwise
identical acts anew; and stale-resolve on a task that is absent,
belongs to another campus or card, or has no card answers 404 with
no row, while the legacy route resolves the cardless task.
W40-W43 are here too: a second press of one command id waits for the
first press and returns its outcome, or answers outcome unknown, never
not done, and the lock bound comes back after that wait; a press that
fails before it holds its command and reads that no outcome is stored
answers outcome unknown; a read waits for the press in flight and then
returns its outcome; and a done row's `result["status"]` is the HTTP
status, which no projection overwrites.
W47, W48 and W50 are here too: a press that failed after its claim
answers what the command id holds (a twin's outcome, a mismatch, outcome
unknown when its connection died or a press of the id still waits for the
lock, 404 when the campus closed after its gate), never not done while a
twin of the id is queued; a read waits for a press that holds or awaits
its command (one on its seat row, one that asks while the read holds the
lock) and never answers None for it; and the read takes the shared form
of the command's lock.
"""
import dataclasses
import json
import os
import pathlib
import re
import sys
import threading
import time
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.api.session import (  # noqa: E402
    SESSION_COOKIE, WitnessedOperator, mint_token)
from packages.spine.api import console_api  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage import operator_commands as oc  # noqa: E402

TENANT = "00000000-0000-4000-8000-0000000006a1"   # synthetic: open
CLOSED = "00000000-0000-4000-8000-0000000006a2"   # not synthetic: closed
RIVAL = "00000000-0000-4000-8000-0000000006a3"    # synthetic, another campus
PW = "owned-sandbox-6648"
SEATS = {"ops-avery": TENANT, "ops-blake": TENANT, "ops-casey": CLOSED,
         "ops-rowan": RIVAL}

#: The legacy route of each operation: (path template, target field).
LEGACY = {
    "handoff-confirm": ("/api/console/cards/{card_id}/handoff-confirmed", None),
    "ratify": ("/api/console/cards/{card_id}/ratify", None),
    "not-campus": ("/api/console/cards/{card_id}/not-campus", None),
    "stale-resolve": ("/api/console/stale/{task_id}/resolve", "task_id"),
    "audience-discharge": (
        "/api/console/cards/{card_id}/audiences/{audience_idx}/discharge",
        "audience_idx"),
    "notice-resolve": ("/api/console/notices/{notice_id}/resolve",
                       "notice_id"),
}


def seed(cls):
    """The shared rows, written on the database the calling class has just
    built with `db_util.start_db()`: three tenants and four seats."""
    os.environ["SPINE_DATABASE_URL"] = db_util.DSN
    os.environ["SPINE_TENANT_ID"] = TENANT
    os.environ["SPINE_SESSION_SECRET"] = "owned-commands-test-secret"
    cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
    cls.ops = {}
    with cls.conn.cursor() as cur:
        for tid, slug, synthetic in (
                (TENANT, "owned-open", True),
                (CLOSED, "owned-closed", False),
                (RIVAL, "owned-rival", True)):
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, "
                "display_name, synthetic) VALUES (%s,%s,%s,%s)",
                (tid, slug, slug.replace("-", " ").title(), synthetic))
        for handle, tid in SEATS.items():
            cls.ops[handle] = cls.seat(handle, tid)
        cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                    (TENANT,))


def connect(tenant=TENANT):
    """A fresh autocommit connection whose session tenant is `tenant`."""
    c = psycopg.connect(db_util.DSN, autocommit=True)
    c.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
    return c


class OwnedDb(unittest.TestCase):
    """Shared fixture: the seat and subject builders over the rows `seed`
    writes. It builds no database and carries no test."""

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    @classmethod
    def seat(cls, handle, tenant=TENANT):
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s,%s,%s,"
                "crypt(%s,gen_salt('bf'))) RETURNING operator_id",
                (tenant, handle, handle.replace("-", " ").title(), PW))
            operator_id = str(cur.fetchone()[0])
        return WitnessedOperator(operator_id=operator_id, handle=handle,
                                 display_name=handle.title(),
                                 tenant_id=tenant, campus="campus")

    # ── subjects ─────────────────────────────────────────────────────────
    def card(self, base="triage_review", overlay="none", tenant=TENANT):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (tenant,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base, overlay) "
                        "VALUES (%s,%s,%s) RETURNING card_id",
                        (tenant, base, overlay))
            return str(cur.fetchone()[0])

    def task(self, card, tenant=TENANT, resolved=False):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (tenant,))
            if resolved:
                cur.execute(
                    "INSERT INTO spine.escalation_tasks (tenant_id, card_id, "
                    "kind, resolved_at, resolved_by, resolution_note) VALUES "
                    "(%s,%s,'waiting_card',now(),'ops-earlier','answered') "
                    "RETURNING task_id", (tenant, card))
                return str(cur.fetchone()[0])
            cur.execute("INSERT INTO spine.escalation_tasks (tenant_id, "
                        "card_id, kind) VALUES (%s,%s,'waiting_card') "
                        "RETURNING task_id", (tenant, card))
            task = str(cur.fetchone()[0])
            cur.execute("UPDATE spine.cards SET stale_pending = true WHERE "
                        "tenant_id = %s AND card_id = %s", (tenant, card))
            return task

    def audience(self, card, idx=0, tenant=TENANT):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (tenant,))
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx) VALUES (%s,%s,%s)",
                        (tenant, card, idx))
        return idx

    def notice(self, card, idx=0, tenant=TENANT, state="notice_active"):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (tenant,))
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, "
                "approver_ref, reason, rendering_hash, artifact) VALUES "
                "(%s,%s,'ops-avery','the wing is dark','\\x00'::bytea,"
                "'{}'::jsonb) RETURNING approval_id", (tenant, card))
            approval = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
                "state, owner_ref, approval_id, expiry) VALUES "
                "(%s,%s,%s,%s,'facilities-day',%s,now() + interval '2 days') "
                "RETURNING notice_id", (tenant, card, idx, state, approval))
            return str(cur.fetchone()[0])

    def scenario(self, operation, *, refused=False, reason=None,
                 tenant=TENANT):
        """A fresh subject on which `operation` is done (or, with
        `refused`, refused by its writer), and the owned body for it."""
        reason = reason or f"owned {operation} reason"
        body = {"command_id": str(uuid.uuid4()), "reason": reason}
        if operation == "handoff-confirm":
            card = self.card("triaged", "none" if refused
                             else "contact_attempted", tenant=tenant)
        elif operation == "ratify":
            card = self.card("received" if refused else "triage_review",
                             tenant=tenant)
            body.update(issue_class="access.egress_blocked",
                        entity_ref="space-north-1", urgency="urgent",
                        safety_adjacent=True)
        elif operation == "not-campus":
            card = self.card("triage_review",
                             "engaged" if refused else "none", tenant=tenant)
        elif operation == "stale-resolve":
            card = self.card("triaged", tenant=tenant)
            body["task_id"] = self.task(card, tenant=tenant,
                                        resolved=refused)
        elif operation == "audience-discharge":
            card = self.card("active", tenant=tenant)
            body["audience_idx"] = self.audience(card, tenant=tenant)
            if refused:
                self.notice(card, tenant=tenant)
        elif operation == "notice-resolve":
            card = self.card("active", tenant=tenant)
            self.audience(card, tenant=tenant)
            body["notice_id"] = self.notice(
                card, tenant=tenant,
                state="approved" if refused else "notice_active")
        else:
            raise AssertionError(operation)
        body["card_id"] = card
        return body

    # ── acting ───────────────────────────────────────────────────────────
    def open_conn(self, tenant=TENANT):
        return connect(tenant)

    def submit(self, operation, body, handle="ops-avery", tenant=TENANT,
               operator=None):
        request = oc.parse(operation, json.dumps(body).encode())
        with self.open_conn(tenant) as c:
            return oc.submit(c, tenant_id=tenant,
                             operator=operator or self.ops[handle],
                             request=request)

    def client(self, handle="ops-avery"):
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        op = self.ops[handle]
        c = TestClient(app)
        c.cookies.set(SESSION_COOKIE, mint_token(op.operator_id,
                                                 op.tenant_id))
        return c

    def legacy(self, client, operation, body):
        template, target = LEGACY[operation]
        path = template.format(**body)
        payload = {k: v for k, v in body.items()
                   if k not in ("command_id", "card_id", target)}
        return client.post(path, json=payload)

    # ── reading back ─────────────────────────────────────────────────────
    def commands(self, tenant=TENANT, command_id=None):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT command_id, operator_id, operation, subject_kind, "
                "card_id, target, state, result, row_to_json(c)::text "
                "FROM spine.operator_commands c WHERE c.tenant_id = %s "
                "AND (%s::uuid IS NULL OR c.command_id = %s::uuid) "
                "ORDER BY decided_at", (tenant, command_id, command_id))
            return cur.fetchall()

    def staged(self, card, tenant=TENANT):
        with self.conn.cursor() as cur:
            cur.execute("SELECT literal, payload FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "ORDER BY staging_seq", (tenant, card))
            return cur.fetchall()

    def writer_rows(self, body, tenant=TENANT):
        """Every row a legacy writer touches for this subject, with the
        subject's own ids replaced so twin subjects compare equal."""
        card = body["card_id"]
        ids = {str(v): f"<{k}>" for k, v in body.items()
               if k in ("card_id", "notice_id", "task_id")}

        def norm(value):
            text = json.dumps(value, sort_keys=True, default=str)
            for raw, name in ids.items():
                text = text.replace(raw, name)
            return re.sub(r"\d{4}-\d\d-\d\dT[0-9:.+-]+", "<ts>", text)

        with self.conn.cursor() as cur:
            cur.execute("SELECT base, resolve, protect, overlay, "
                        "stale_pending FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s", (tenant, card))
            card_row = cur.fetchone()
            cur.execute("SELECT audience_idx, status, discharge_reason, "
                        "discharged_by FROM spine.audiences WHERE "
                        "tenant_id = %s AND card_id = %s ORDER BY 1",
                        (tenant, card))
            audiences = cur.fetchall()
            cur.execute("SELECT state FROM spine.notices WHERE tenant_id = %s "
                        "AND card_id = %s ORDER BY 1", (tenant, card))
            notices = cur.fetchall()
            cur.execute("SELECT resolved_at IS NOT NULL, resolved_by, "
                        "resolution_note FROM spine.escalation_tasks WHERE "
                        "tenant_id = %s AND card_id = %s ORDER BY 1",
                        (tenant, card))
            tasks = cur.fetchall()
        return norm({"card": card_row, "audiences": audiences,
                     "notices": notices, "tasks": tasks,
                     "staged": self.staged(card, tenant)})


def _replace(name, **changes):
    """Swaps one registered operation for a test copy; returns a restorer."""
    original = oc._DISPATCH[name]
    oc._DISPATCH[name] = dataclasses.replace(original, **changes)

    def restore():
        oc._DISPATCH[name] = original
    return restore


def _slowed_ratify(*sleeps):
    """The race witnesses' latency injection on the real path: ratify's own
    writer, preceded by one `pg_sleep` statement per entry, each well under
    `oc.STATEMENT_TIMEOUT` and taking no lock. Returns a restorer."""
    real = oc._DISPATCH["ratify"].write

    def slow(conn, **kw):
        for seconds in sleeps:
            conn.execute("SELECT pg_sleep(%s)", (seconds,))
        return real(conn, **kw)
    return _replace("ratify", write=slow)


def _in_flight(side, budget=10.0):
    """Polls `pg_stat_activity` on `side` until another backend runs
    `pg_sleep`: the slowed press, holding its command."""
    deadline = time.monotonic() + budget
    while time.monotonic() < deadline:
        row = side.execute(
            "SELECT pid FROM pg_stat_activity WHERE state = 'active' "
            "AND query LIKE 'SELECT pg_sleep(%' "
            "AND pid <> pg_backend_pid()").fetchone()
        if row:
            return row[0]
        time.sleep(0.005)
    raise AssertionError("the slowed press never reached its sleep")


def _started(fn):
    """Runs `fn` on its own thread; returns the thread and a dict that
    receives `value` or `error`."""
    box = {}

    def run():
        try:
            box["value"] = fn()
        except Exception as exc:  # recorded, then asserted on
            box["error"] = exc
    thread = threading.Thread(target=run)
    thread.start()
    return thread, box


def _join(test, *threads, bound=30):
    for thread in threads:
        thread.join(bound)
        test.assertFalse(thread.is_alive(), "a press outlived its bound")


#: One backend's request for a command's advisory lock, not yet granted,
#: by mode: a press asks `ExclusiveLock`, a read `ShareLock`.
_LOCK_ASKED = ("SELECT pid FROM pg_locks WHERE pid = %s AND "
               "locktype = 'advisory' AND mode = %s AND NOT granted")
#: One backend waiting on a row or a relation, not on an advisory lock.
_ROW_WAIT = ("SELECT pid FROM pg_locks WHERE pid = %s AND "
             "locktype <> 'advisory' AND NOT granted")
#: One backend running `pg_sleep`.
_SLEEPING = ("SELECT pid FROM pg_stat_activity WHERE pid = %s AND "
             "state = 'active' AND query LIKE 'SELECT pg_sleep(%%'")
#: One backend waiting on the seat row (`_SEAT_SELECT ... FOR SHARE OF o`).
_SEAT_WAIT = ("SELECT pid FROM pg_stat_activity WHERE pid = %s AND "
              "wait_event_type = 'Lock' AND query LIKE '%%FOR SHARE OF o%%'")


def _until(side, sql, params=None, *, unless=None, budget=5.0):
    """Polls `sql` on `side` until it returns a row, and returns that row.
    With `unless` (a thread), returns None once that thread has ended
    without the row seen."""
    deadline = time.monotonic() + budget
    while time.monotonic() < deadline:
        row = side.execute(sql, params).fetchone()
        if row:
            return row
        if unless is not None and not unless.is_alive():
            return None
        time.sleep(0.002)
    raise AssertionError(f"never seen in the database: {sql} {params}")


def _release(side):
    """Ends `side`'s open transaction, if it has one, and closes it."""
    if not side.closed and side.info.transaction_status != \
            psycopg.pq.TransactionStatus.IDLE:
        side.execute("ROLLBACK")
    side.close()


class OwnedCommands(OwnedDb):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        seed(cls)

    def test_request_hash_equivalent_escapes_equal_real_difference_mismatch(
            self):
        """W1: an escaped spelling of the same request replays; a real
        difference under the same command id is refused, writing nothing."""
        body = self.scenario("notice-resolve", reason="café lights back")
        first = self.submit("notice-resolve", body)
        escaped = json.dumps(body, ensure_ascii=True).encode()
        self.assertIn(b"\\u00e9", escaped)
        with self.open_conn() as c:
            again = oc.submit(c, tenant_id=TENANT,
                              operator=self.ops["ops-avery"],
                              request=oc.parse("notice-resolve", escaped))
        self.assertEqual(first, again)
        changed = dict(body, reason="café lights back.")
        with self.assertRaises(oc.BindingMismatch):
            self.submit("notice-resolve", changed)
        self.assertEqual(len(self.commands(command_id=body["command_id"])), 1)
        self.assertEqual(
            [r[0] for r in self.staged(body["card_id"])].count(
                "notice.resolved"), 1)

    def test_two_concurrent_same_command_id_one_effect(self):
        """W2: two submissions of one command id, at once, on ratify (whose
        second act is lawful, a re-ratification): one seal, one answer."""
        body = self.scenario("ratify")
        barrier = threading.Barrier(2)
        answers = []

        def press():
            request = oc.parse("ratify", json.dumps(body).encode())
            with self.open_conn() as c:
                barrier.wait()
                try:
                    answers.append(oc.submit(
                        c, tenant_id=TENANT, operator=self.ops["ops-avery"],
                        request=request))
                except Exception as exc:  # recorded, then asserted on
                    answers.append(exc)
        threads = [threading.Thread(target=press) for _ in range(2)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(30)
        self.assertEqual(len(answers), 2, answers)
        self.assertTrue(all(isinstance(a, oc.Outcome) for a in answers),
                        answers)
        self.assertEqual(answers[0], answers[1])
        literals = [r[0] for r in self.staged(body["card_id"])]
        self.assertEqual(literals.count("claim.ratified"), 1, literals)
        self.assertEqual(literals.count("claim.reratified"), 0, literals)

    def test_two_concurrent_different_ids_same_card_writer_cas_decides(self):
        """W3: two command ids resolving one notice at once: the writer's
        compare-and-swap decides, one done and one refused."""
        body = self.scenario("notice-resolve")
        barrier = threading.Barrier(2)
        answers = []

        def press():
            mine = dict(body, command_id=str(uuid.uuid4()))
            request = oc.parse("notice-resolve", json.dumps(mine).encode())
            with self.open_conn() as c:
                barrier.wait()
                answers.append(oc.submit(c, tenant_id=TENANT,
                                         operator=self.ops["ops-avery"],
                                         request=request))
        threads = [threading.Thread(target=press) for _ in range(2)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(30)
        self.assertEqual(sorted(a.state for a in answers),
                         ["done", "refused"], answers)
        refused = next(a for a in answers if a.state == "refused")
        self.assertEqual(refused.result["status"], 409)
        self.assertEqual(
            [r[0] for r in self.staged(body["card_id"])].count(
                "notice.resolved"), 1)

    def test_command_row_carries_no_shreddable_content(self):
        """W4: no reason enters a command row, done or refused; and a
        `bound` that drops a field makes the digest independent of it."""
        for operation in sorted(oc._DISPATCH):
            for refused in (False, True):
                mark = f"Zq6648-{operation}-{int(refused)}-shred"
                body = self.scenario(operation, refused=refused, reason=mark)
                got = self.submit(operation, body)
                self.assertEqual(got.state,
                                 "refused" if refused else "done",
                                 (operation, got))
                rows = self.commands(command_id=body["command_id"])
                self.assertEqual(len(rows), 1)
                self.assertNotIn(mark, rows[0][8], (operation, refused))
        op = oc._DISPATCH["ratify"]
        dropping = dataclasses.replace(op, bound=lambda d: {
            k: v for k, v in d.items() if k != "reason"})
        body = self.scenario("ratify")
        a = oc.parse("ratify", json.dumps(body).encode())
        b = oc.parse("ratify", json.dumps(dict(body, reason="other words"))
                     .encode())
        self.assertEqual(oc.request_digest(dropping, a),
                         oc.request_digest(dropping, b))
        self.assertNotEqual(oc.request_digest(op, a),
                            oc.request_digest(op, b))

    def test_each_operation_writes_exactly_the_legacy_writer_rows(self):
        """W5: each operation through `submit()` and through its legacy route
        on twin subjects: the same writer rows, and on a refusal the same
        sentence. The driven set is the whole dispatch table."""
        client = self.client()
        driven = set()
        for operation in sorted(LEGACY):
            for refused in (False, True):
                owned = self.scenario(operation, refused=refused)
                twin = self.scenario(operation, refused=refused)
                got = self.submit(operation, owned)
                r = self.legacy(client, operation, twin)
                self.assertEqual(r.status_code, 409 if refused else 200,
                                 (operation, r.text))
                self.assertEqual(self.writer_rows(owned),
                                 self.writer_rows(twin), operation)
                if refused:
                    self.assertEqual(got.state, "refused")
                    self.assertEqual(got.result["status"], 409)

                    def plain(text, body):
                        for k in ("card_id", "notice_id", "task_id"):
                            if k in body:
                                text = text.replace(body[k], f"<{k}>")
                        return text
                    self.assertEqual(plain(got.result["detail"], owned),
                                     plain(r.json()["detail"], twin),
                                     operation)
                else:
                    self.assertEqual(got.state, "done")
            driven.add(operation)
        self.assertEqual(driven, set(oc._DISPATCH))

    def test_disabled_seat_refused_inside_the_command_transaction(self):
        """W6: a seat disabled after the guard read it cannot act: 401 from
        inside the transaction, no row, no effect."""
        op = self.seat(f"ops-w6-{uuid.uuid4().hex[:6]}")
        body = self.scenario("ratify")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.operators SET active = false WHERE "
                        "tenant_id = %s AND operator_id = %s",
                        (TENANT, op.operator_id))
        from fastapi import HTTPException
        with self.assertRaises(HTTPException) as caught:
            self.submit("ratify", body, operator=op)
        self.assertEqual(caught.exception.status_code, 401)
        self.assertEqual(self.commands(command_id=body["command_id"]), [])
        self.assertEqual(self.staged(body["card_id"]), [])

    def test_seat_row_share_locked_until_commit(self):
        """W7: while the command runs, the seat row cannot be disabled."""
        op = self.seat(f"ops-w7-{uuid.uuid4().hex[:6]}")
        body = self.scenario("ratify")
        seen = []
        real = oc._DISPATCH["ratify"].write

        def probing(conn, **kw):
            with psycopg.connect(db_util.DSN, autocommit=True) as side:
                side.execute("SET lock_timeout = '200ms'")
                try:
                    side.execute("UPDATE spine.operators SET active = false "
                                 "WHERE tenant_id = %s AND operator_id = %s",
                                 (TENANT, op.operator_id))
                    seen.append("updated")
                except psycopg.errors.LockNotAvailable:
                    seen.append("locked")
            return real(conn, **kw)
        restore = _replace("ratify", write=probing)
        try:
            got = self.submit("ratify", body, operator=op)
        finally:
            restore()
        self.assertEqual(seen, ["locked"])
        self.assertEqual(got.state, "done")

    def test_target_on_another_card_refused_no_effect(self):
        """W8: a target that is not on the named card is a flat miss with no
        row and no effect; a written row names the target's own card."""
        from fastapi import HTTPException
        body = self.scenario("notice-resolve")
        other = self.card("active")
        with self.assertRaises(HTTPException) as caught:
            self.submit("notice-resolve", dict(body, card_id=other))
        self.assertEqual((caught.exception.status_code,
                          caught.exception.detail),
                         (404, console_api._FLAT_MISS_NOTICE))
        self.assertEqual(self.commands(command_id=body["command_id"]), [])
        self.assertNotIn("notice.resolved",
                         [r[0] for r in self.staged(body["card_id"])])
        # the subject_kind arm
        self.submit("notice-resolve", body)
        row = self.commands(command_id=body["command_id"])[0]
        self.assertEqual((row[3], str(row[4]), row[5]),
                         ("notice", body["card_id"], body["notice_id"]))
        stale = self.scenario("stale-resolve")
        self.submit("stale-resolve", stale)
        row = self.commands(command_id=stale["command_id"])[0]
        self.assertEqual((row[3], str(row[4]), row[5]),
                         ("escalation-task", stale["card_id"],
                          stale["task_id"]))

    def test_subject_kind_and_card_agree(self):
        """W9 (C-1): a `card` row needs a card; a `campus` row has neither
        card nor target; a notice row may name a target without a card."""
        op = self.ops["ops-avery"]

        def insert(kind, card, target):
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.operator_commands (tenant_id, "
                    "command_id, operator_id, operation, subject_kind, "
                    "card_id, target, request_sha256, state, result) VALUES "
                    "(%s,%s,%s,'ratify',%s,%s,%s,%s,'done','{}')",
                    (TENANT, str(uuid.uuid4()), op.operator_id, kind, card,
                     target, "0" * 64))
        with self.assertRaises(psycopg.errors.CheckViolation):
            insert("card", None, None)
        with self.assertRaises(psycopg.errors.CheckViolation):
            insert("card", None, "a-target-without-its-card")
        with self.assertRaises(psycopg.errors.CheckViolation):
            insert("campus", self.card(), None)
        with self.assertRaises(psycopg.errors.CheckViolation):
            insert("campus", None, "x")
        insert("campus", None, None)
        insert("notice", None, str(uuid.uuid4()))
        insert("card", self.card(), None)

    def test_closed_models_per_operation(self):
        """W10: every operation's model is its legacy model plus the ids,
        and refuses an unknown field."""
        legacy = {"handoff-confirm": console_api.HandoffIn,
                  "ratify": console_api.RatifyIn,
                  "not-campus": console_api.DispositionIn,
                  "stale-resolve": console_api.StaleResolveIn,
                  "audience-discharge": console_api.DischargeIn,
                  "notice-resolve": console_api.ResolveNoticeIn}
        self.assertEqual(set(legacy), set(oc._DISPATCH))
        for name, op in oc._DISPATCH.items():
            self.assertTrue(issubclass(op.model, legacy[name]), name)
            self.assertEqual(op.model.model_config.get("extra"), "forbid")
            self.assertTrue({"command_id", "card_id"}
                            <= set(op.model.model_fields), name)
            body = self.scenario(name)
            with self.assertRaises(oc.InvalidInput):
                oc.parse(name, json.dumps(dict(body, extra=1)).encode())
            oc.parse(name, json.dumps(body).encode())

    def test_refusal_stored_and_replayed_unexpected_error_rolls_back_whole(
            self):
        """W11: a declared refusal is stored and replayed byte for byte; an
        undeclared exception from inside the writer leaves nothing."""
        body = self.scenario("ratify", refused=True)
        first = self.submit("ratify", body)
        self.assertEqual(first.state, "refused")
        again = self.submit("ratify", body)
        self.assertEqual(json.dumps(dataclasses.asdict(first)),
                         json.dumps(dataclasses.asdict(again)))
        live = self.scenario("ratify")
        real = oc._DISPATCH["ratify"].write

        def breaking(conn, **kw):
            real(conn, **kw)
            raise RuntimeError("an undeclared failure after the write")
        restore = _replace("ratify", write=breaking)
        try:
            with self.assertRaises(oc.NotDone) as caught:
                self.submit("ratify", live)
        finally:
            restore()
        self.assertIsInstance(caught.exception.__cause__, RuntimeError)
        self.assertEqual(self.commands(command_id=live["command_id"]), [])
        self.assertEqual(self.staged(live["card_id"]), [])
        with self.conn.cursor() as cur:
            cur.execute("SELECT base FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s", (TENANT, live["card_id"]))
            self.assertEqual(cur.fetchone()[0], "triage_review")

    def test_duplicate_keys_and_coercion_refused_422(self):
        """W12: duplicate keys and every coerced type are invalid input."""
        body = self.scenario("audience-discharge")
        good = json.dumps(body)
        oc.parse("audience-discharge", good.encode())
        dup = good[:-1] + ', "reason": "a second reason"}'
        bad = [dup.encode(),
               json.dumps(dict(body, audience_idx="0")).encode(),
               json.dumps(dict(body, audience_idx=0.0)).encode(),
               json.dumps(dict(body, command_id=7)).encode(),
               b"not json", b"\xff"]
        rat = self.scenario("ratify")
        bad.append(json.dumps(dict(rat, safety_adjacent="true")).encode())
        for raw in bad:
            op = "ratify" if b"safety_adjacent" in raw else \
                "audience-discharge"
            with self.assertRaises(oc.InvalidInput, msg=raw):
                oc.parse(op, raw)

    def test_deferred_failure_at_commit_leaves_no_row_no_effect(self):
        """W13: a failure raised at COMMIT leaves neither the effect nor the
        outcome row, and the answer is not done."""
        body = self.scenario("ratify")
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    "CREATE FUNCTION public.w13_refuse() RETURNS trigger "
                    "LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION "
                    "'w13 refuses at commit'; END $$")
                cur.execute(
                    "CREATE CONSTRAINT TRIGGER w13_at_commit AFTER INSERT ON "
                    "spine.operator_commands DEFERRABLE INITIALLY DEFERRED "
                    "FOR EACH ROW EXECUTE FUNCTION public.w13_refuse()")
            with self.assertRaises(oc.NotDone) as caught:
                self.submit("ratify", body)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("DROP TRIGGER IF EXISTS w13_at_commit ON "
                            "spine.operator_commands")
                cur.execute("DROP FUNCTION IF EXISTS public.w13_refuse()")
        self.assertIsInstance(caught.exception.__cause__,
                              psycopg.errors.RaiseException)
        self.assertEqual(self.commands(command_id=body["command_id"]), [])
        self.assertEqual(self.staged(body["card_id"]), [])

    def test_submit_runs_read_committed_under_serializable_default(self):
        """W14: the writer runs READ COMMITTED even when the connection's
        default is SERIALIZABLE; and a connection already inside a
        transaction is refused."""
        body = self.scenario("ratify")
        seen = []
        real = oc._DISPATCH["ratify"].write

        def probing(conn, **kw):
            seen.append(conn.execute("SHOW transaction_isolation")
                        .fetchone()[0])
            return real(conn, **kw)
        restore = _replace("ratify", write=probing)
        try:
            request = oc.parse("ratify", json.dumps(body).encode())
            with self.open_conn() as c:
                c.execute("SET default_transaction_isolation = 'serializable'")
                got = oc.submit(c, tenant_id=TENANT,
                                operator=self.ops["ops-avery"],
                                request=request)
        finally:
            restore()
        self.assertEqual(seen, ["read committed"])
        self.assertEqual(got.state, "done")
        with self.open_conn() as c:
            c.execute("BEGIN")
            with self.assertRaises(ValueError):
                oc.submit(c, tenant_id=TENANT,
                          operator=self.ops["ops-avery"],
                          request=oc.parse("ratify", json.dumps(
                              self.scenario("ratify")).encode()))

    def test_new_command_id_same_body_is_a_new_act(self):
        """W37: a new command id on a body otherwise identical to a done
        ratify acts anew (a second ratification is lawful): its own answer
        and row, and the writer seals `claim.reratified` beside the first
        `claim.ratified`. The first command's replay returns its stored
        outcome and seals nothing more."""
        first = self.scenario("ratify")
        done = self.submit("ratify", first)
        self.assertEqual(done.state, "done")
        second = dict(first, command_id=str(uuid.uuid4()))
        anew = self.submit("ratify", second)
        self.assertEqual((anew.state, anew.command_id),
                         ("done", second["command_id"]))
        rows = [r for r in self.commands() if str(r[4]) == first["card_id"]]
        self.assertEqual(sorted(str(r[0]) for r in rows),
                         sorted([first["command_id"], second["command_id"]]))
        literals = [r[0] for r in self.staged(first["card_id"])]
        self.assertEqual((literals.count("claim.ratified"),
                          literals.count("claim.reratified")), (1, 1),
                         literals)
        self.assertEqual(self.submit("ratify", first), done)
        self.assertEqual([r[0] for r in self.staged(first["card_id"])],
                         literals)

    def test_stale_task_absent_foreign_other_card_or_cardless_is_404_no_row(
            self):
        """W38: stale-resolve on a task that does not exist, belongs to
        another campus (the body naming that campus's own card), belongs to
        another card than the body's, or has no card: each arm answers 404
        `oc.UNAVAILABLE`, writes no command row in either campus, leaves its
        task as it was and stages nothing. Then the legacy route resolves
        the cardless task, which the owned path refused."""
        from fastapi import HTTPException
        rival_card = self.card("triaged", tenant=RIVAL)
        foreign = self.task(rival_card, tenant=RIVAL)
        card = self.card("triaged")
        other = self.card("triaged")
        on_other = self.task(other)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (TENANT,))
            cur.execute("INSERT INTO spine.escalation_tasks (tenant_id, "
                        "card_id, kind) VALUES (%s,NULL,'waiting_card') "
                        "RETURNING task_id", (TENANT,))
            cardless = str(cur.fetchone()[0])
        arms = {"absent": (str(uuid.uuid4()), card, TENANT),
                "foreign": (foreign, rival_card, RIVAL),
                "other card": (on_other, card, TENANT),
                "cardless": (cardless, card, TENANT)}

        def resolved(task_id, tenant):
            """None when the task is absent, else whether it is resolved."""
            with self.conn.cursor() as cur:
                cur.execute("SELECT resolved_at IS NOT NULL FROM "
                            "spine.escalation_tasks WHERE tenant_id = %s "
                            "AND task_id = %s", (tenant, task_id))
                row = cur.fetchone()
            return None if row is None else row[0]
        for name, (task_id, card_id, home) in arms.items():
            with self.subTest(arm=name):
                body = {"command_id": str(uuid.uuid4()), "card_id": card_id,
                        "task_id": task_id, "reason": f"owned stale {name}"}
                with self.assertRaises(HTTPException) as caught:
                    self.submit("stale-resolve", body)
                self.assertEqual((caught.exception.status_code,
                                  caught.exception.detail),
                                 (404, oc.UNAVAILABLE))
                for tenant in (TENANT, RIVAL):
                    self.assertEqual(self.commands(
                        tenant=tenant, command_id=body["command_id"]), [])
                self.assertEqual(resolved(task_id, home),
                                 None if name == "absent" else False)
                for c, tenant in ((card, TENANT), (other, TENANT),
                                  (rival_card, RIVAL)):
                    self.assertEqual(self.staged(c, tenant=tenant), [])
        r = self.legacy(self.client(), "stale-resolve",
                        {"task_id": cardless, "reason": "legacy resolves"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertIs(resolved(cardless, TENANT), True)

    def _ratify(self, conn, body):
        return oc.submit(conn, tenant_id=TENANT,
                         operator=self.ops["ops-avery"],
                         request=oc.parse("ratify",
                                          json.dumps(body).encode()))

    def _read(self, conn, body):
        return oc.outcome(conn, tenant_id=TENANT,
                          operator_id=self.ops["ops-avery"].operator_id,
                          command_id=body["command_id"])

    def _one_seal(self, body):
        self.assertEqual(len(self.commands(command_id=body["command_id"])), 1)
        literals = [r[0] for r in self.staged(body["card_id"])]
        self.assertEqual((literals.count("claim.ratified"),
                          literals.count("claim.reratified")), (1, 0),
                         literals)

    def test_same_command_waiter_replays_or_answers_unknown_never_not_done(
            self):
        """W40: a second press of one command id waits for the first press
        and replays its outcome, or answers outcome unknown; never not
        done. (a) The first press holds its command past
        `oc.LOCK_TIMEOUT`: the twin returns the first's outcome. (b) It
        holds it past `oc.STATEMENT_TIMEOUT`: the twin and a read made
        meanwhile raise `oc.OutcomeUnknown`; afterwards the read and a
        replay return the one outcome. (c) After that wait the lock bound
        is `oc.LOCK_TIMEOUT` again: a writer's wait on a held card fails
        as `LockNotAvailable`, not done. One seal throughout."""
        with self.subTest(arm="a"):
            body = self.scenario("ratify")
            conns = [connect() for _ in range(3)]
            restore = _slowed_ratify(1.0)
            try:
                t1, first = _started(lambda: self._ratify(conns[0], body))
                _in_flight(conns[2])
                t2, second = _started(lambda: self._ratify(conns[1], body))
                _join(self, t1, t2)
            finally:
                restore()
                for c in conns:
                    c.close()
            self.assertIsInstance(first.get("value"), oc.Outcome, first)
            self.assertEqual(second.get("value"), first["value"], second)
            self._one_seal(body)
        with self.subTest(arm="b"):
            body = self.scenario("ratify")
            conns = [connect() for _ in range(4)]
            restore = _slowed_ratify(1.2, 1.2, 1.2)
            try:
                t1, first = _started(lambda: self._ratify(conns[0], body))
                _in_flight(conns[3])
                t2, second = _started(lambda: self._ratify(conns[1], body))
                t3, read = _started(lambda: self._read(conns[2], body))
                _join(self, t1, t2, t3)
            finally:
                restore()
                for c in conns:
                    c.close()
            for box in (second, read):
                self.assertIsInstance(box.get("error"), oc.OutcomeUnknown,
                                      box)
                self.assertIsInstance(
                    box["error"].__cause__,
                    (psycopg.errors.LockNotAvailable,
                     psycopg.errors.QueryCanceled))
            self.assertEqual(first.get("value").state, "done", first)
            with connect() as c:
                self.assertEqual(self._read(c, body), first["value"])
            self.assertEqual(self.submit("ratify", body), first["value"])
            self._one_seal(body)
        with self.subTest(arm="c"):
            body = self.scenario("ratify")
            side = connect()
            try:
                side.execute("BEGIN")
                side.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                             "AND card_id = %s FOR UPDATE",
                             (TENANT, body["card_id"]))
                with self.assertRaises(oc.NotDone) as caught:
                    self.submit("ratify", body)
            finally:
                side.execute("ROLLBACK")
                side.close()
            self.assertIsInstance(caught.exception.__cause__,
                                  psycopg.errors.LockNotAvailable)
            self.assertEqual(self.commands(command_id=body["command_id"]), [])
            self.assertEqual(self.staged(body["card_id"]), [])

    def test_failure_before_the_command_row_is_read_is_outcome_unknown(self):
        """W41: a press that fails before it holds its command and has read
        that no outcome is stored cannot know that the command is not done:
        (a) the retry of a done ratify that times out on its seat row,
        which a side connection holds, and (b) a press the session-tenant
        guard refuses each raise `oc.OutcomeUnknown`, never `oc.NotDone`,
        and write nothing; after the release the retry replays."""
        with self.subTest(arm="a"):
            op = self.seat(f"ops-w41-{uuid.uuid4().hex[:6]}")
            body = self.scenario("ratify")
            done = self.submit("ratify", body, operator=op)
            side = connect()
            try:
                side.execute("BEGIN")
                side.execute("SELECT 1 FROM spine.operators WHERE "
                             "tenant_id = %s AND operator_id = %s FOR UPDATE",
                             (TENANT, op.operator_id))
                with self.assertRaises(oc.OutcomeUnknown) as caught:
                    self.submit("ratify", body, operator=op)
            finally:
                side.execute("ROLLBACK")
                side.close()
            self.assertIsInstance(caught.exception.__cause__,
                                  psycopg.errors.LockNotAvailable)
            self._one_seal(body)
            self.assertEqual(self.submit("ratify", body, operator=op), done)
            self._one_seal(body)
        with self.subTest(arm="b"):
            body = self.scenario("ratify")
            with connect(RIVAL) as c:
                with self.assertRaises(oc.OutcomeUnknown) as caught:
                    self._ratify(c, body)
            self.assertIsInstance(caught.exception.__cause__, ValueError)
            self.assertEqual(self.commands(command_id=body["command_id"]), [])
            self.assertEqual(self.staged(body["card_id"]), [])

    def test_outcome_waits_for_the_press_in_flight_then_reads_it(self):
        """W42: a read of a command id whose press is in flight waits for
        that press and then returns its outcome, never None: on (i) a
        connection with the server's default isolation and (ii) one whose
        default is SERIALIZABLE (W14's method)."""
        body = self.scenario("ratify")
        conns = [connect() for _ in range(4)]
        conns[2].execute("SET default_transaction_isolation = 'serializable'")
        restore = _slowed_ratify(1.0)
        try:
            t1, first = _started(lambda: self._ratify(conns[0], body))
            _in_flight(conns[3])
            reads = {name: _started(lambda c=c: self._read(c, body))
                     for name, c in (("default", conns[1]),
                                     ("serializable", conns[2]))}
            _join(self, t1, *(t for t, _ in reads.values()))
        finally:
            restore()
            for c in conns:
                c.close()
        self.assertIsInstance(first.get("value"), oc.Outcome, first)
        for name, (_, box) in reads.items():
            with self.subTest(isolation=name):
                self.assertEqual(box.get("value"), first["value"], box)
        self._one_seal(body)

    def test_done_row_result_status_is_the_http_status(self):
        """W43: a done row's stored `result["status"]` is 200 for each of
        the six operations, and a projection cannot overwrite it;
        audience-discharge keeps the audience's status under
        `audience_status`, and its POST, replay and GET bodies carry the
        one stored `result`."""
        for operation in sorted(oc._DISPATCH):
            with self.subTest(operation=operation):
                body = self.scenario(operation)
                self.submit(operation, body)
                (row,) = self.commands(command_id=body["command_id"])
                self.assertEqual(row[7]["status"], 200, row[7])
        with self.subTest(operation="audience-discharge", over="routes"):
            body = self.scenario("audience-discharge")
            client = self.client()
            path = "/api/console/commands/audience-discharge"
            answers = [client.post(path, content=json.dumps(body).encode())
                       for _ in range(2)]
            answers.append(client.get(
                f"/api/console/commands/{body['command_id']}"))
            with self.conn.cursor() as cur:
                cur.execute("SELECT status FROM spine.audiences WHERE "
                            "tenant_id = %s AND card_id = %s AND "
                            "audience_idx = %s", (TENANT, body["card_id"],
                                                  body["audience_idx"]))
                status = cur.fetchone()[0]
            (row,) = self.commands(command_id=body["command_id"])
            self.assertEqual(row[7], {"card_id": body["card_id"],
                                      "audience_idx": body["audience_idx"],
                                      "audience_status": status,
                                      "status": 200})
            for answer in answers:
                self.assertEqual((answer.status_code,
                                  answer.json()["result"]), (200, row[7]))
        with self.subTest(projection="naming status"):
            body = self.scenario("ratify")
            restore = _replace("ratify", result=lambda written: {
                "status": "a projection's word"})
            try:
                got = self.submit("ratify", body)
            finally:
                restore()
            self.assertEqual(got.result["status"], 200, got.result)

    def _held(self, sql, params):
        """A side connection inside a transaction that holds `sql`'s lock."""
        side = connect()
        side.execute("BEGIN")
        side.execute(sql, params)
        return side

    def _settle(self, side, threads, conns):
        """Releases `side`, joins every started thread, closes `conns`."""
        _release(side)
        for thread in threads:
            thread.join(30)
        for c in conns:
            c.close()

    def test_a_press_that_failed_after_its_claim_answers_what_the_command_id_holds(self):  # noqa: E501
        """W47: a press that claimed its command and then failed answers
        what the command id holds once no press of it holds or awaits its
        lock, never not done while a twin of the id is queued. (a) Its
        writer waits past `oc.LOCK_TIMEOUT` on a held card while a twin
        waits for the command; the twin commits: the first press returns
        the twin's outcome. (b) The twin carries another request: the
        first press raises `oc.BindingMismatch`. (c) Its backend is
        terminated: `oc.OutcomeUnknown`. (d) The campus closed after its
        gate: `oc.CommandUnavailable`. (e) A third press asks for the lock
        while the first press's re-read waits behind the second: the first
        press raises `oc.OutcomeUnknown`. Each exception carries the press's
        own failure as its cause; one seal throughout."""
        card_lock = ("SELECT 1 FROM spine.cards WHERE tenant_id = %s AND "
                     "card_id = %s FOR UPDATE")
        for arm in ("a", "b"):
            with self.subTest(arm=arm):
                body = self.scenario("ratify")
                twin = body if arm == "a" else dict(
                    body, reason="w47 another request, one command id")
                a, b, watch = connect(), connect(), connect()
                pa, pb = a.info.backend_pid, b.info.backend_pid
                side = self._held(card_lock, (TENANT, body["card_id"]))
                threads = []
                try:
                    ta, first = _started(lambda: self._ratify(a, body))
                    threads.append(ta)
                    _until(watch, _ROW_WAIT, (pa,))
                    tb, second = _started(lambda: self._ratify(b, twin))
                    threads.append(tb)
                    _until(watch, _LOCK_ASKED, (pb, "ExclusiveLock"))
                    _until(watch, _ROW_WAIT, (pb,))
                    side.execute("ROLLBACK")
                    _join(self, ta, tb)
                finally:
                    self._settle(side, threads, (a, b, watch))
                self.assertIsInstance(second.get("value"), oc.Outcome, second)
                self.assertEqual(second["value"].state, "done")
                if arm == "a":
                    self.assertEqual(first.get("value"), second["value"],
                                     first)
                else:
                    self.assertIsInstance(first.get("error"),
                                          oc.BindingMismatch, first)
                    self.assertIsInstance(first["error"].__cause__,
                                          psycopg.errors.LockNotAvailable)
                    (row,) = self.commands(command_id=body["command_id"])
                    self.assertEqual(
                        json.loads(row[8])["request_sha256"],
                        oc.request_digest(oc._DISPATCH["ratify"], oc.parse(
                            "ratify", json.dumps(twin).encode())))
                self._one_seal(body)
        with self.subTest(arm="c"):
            body = self.scenario("ratify")
            a, killer = connect(), connect()
            pa = a.info.backend_pid
            side = self._held(card_lock, (TENANT, body["card_id"]))
            threads = []
            try:
                ta, first = _started(lambda: self._ratify(a, body))
                threads.append(ta)
                _until(killer, "SELECT pid FROM pg_stat_activity WHERE "
                       "pid = %s AND wait_event_type = 'Lock'", (pa,))
                self.assertTrue(killer.execute(
                    "SELECT pg_terminate_backend(%s)", (pa,)).fetchone()[0])
                _join(self, ta)
            finally:
                self._settle(side, threads, (a, killer))
            self.assertIsInstance(first.get("error"), oc.OutcomeUnknown,
                                  first)
            self.assertIsInstance(first["error"].__cause__,
                                  psycopg.OperationalError)
            self.assertEqual(self.commands(command_id=body["command_id"]), [])
            self.assertEqual(self.staged(body["card_id"]), [])
        with self.subTest(arm="d"):
            body = self.scenario("ratify")
            flag = ("UPDATE spine.tenants SET synthetic = %s "
                    "WHERE tenant_id = %s")

            def closing(conn, **kw):
                with connect() as other:
                    other.execute(flag, (False, TENANT))
                raise RuntimeError("w47 the campus closed after the gate")
            restore = _replace("ratify", write=closing)
            try:
                with self.assertRaises(oc.CommandUnavailable) as caught:
                    self.submit("ratify", body)
            finally:
                restore()
                self.conn.execute(flag, (True, TENANT))
            self.assertIs(self.conn.execute(
                "SELECT synthetic FROM spine.tenants WHERE tenant_id = %s",
                (TENANT,)).fetchone()[0], True)
            self.assertIsInstance(caught.exception.__cause__, RuntimeError)
            self.assertEqual(self.commands(command_id=body["command_id"]), [])
            self.assertEqual(self.staged(body["card_id"]), [])
        with self.subTest(arm="e"):
            body = self.scenario("ratify")
            real = oc._DISPATCH["ratify"].write
            calls, counting = [], threading.Lock()

            def ordered(conn, **kw):
                with counting:
                    calls.append(None)
                    n = len(calls)
                if n == 1:
                    conn.execute("SELECT pg_sleep(0.3)")
                    raise RuntimeError("w47 press A fails")
                if n == 2:
                    conn.execute("SELECT pg_sleep(1.0)")
                    raise RuntimeError("w47 press B fails")
                return real(conn, **kw)
            a, b, c, watch = connect(), connect(), connect(), connect()
            pa, pb, pc = (x.info.backend_pid for x in (a, b, c))
            restore = _replace("ratify", write=ordered)
            threads = []
            side = connect()
            try:
                ta, first = _started(lambda: self._ratify(a, body))
                threads.append(ta)
                _until(watch, _SLEEPING, (pa,))
                tb, second = _started(lambda: self._ratify(b, body))
                threads.append(tb)
                _until(watch, _LOCK_ASKED, (pb, "ExclusiveLock"))
                _until(watch, _SLEEPING, (pb,))
                _until(watch, _LOCK_ASKED, (pa, "ShareLock"), unless=ta)
                tc, third = _started(lambda: self._ratify(c, body))
                threads.append(tc)
                _until(watch, _LOCK_ASKED, (pc, "ExclusiveLock"))
                _join(self, ta, tb, tc)
            finally:
                restore()
                self._settle(side, threads, (a, b, c, watch))
            self.assertIsInstance(first.get("error"), oc.OutcomeUnknown,
                                  first)
            self.assertEqual(str(first["error"].__cause__),
                             "w47 press A fails")
            self.assertIsInstance(third.get("value"), oc.Outcome, third)
            self.assertEqual(third["value"].state, "done")
            self.assertEqual(second.get("value"), third["value"], second)
            self._one_seal(body)

    def test_a_read_sees_every_press_that_holds_or_awaits_its_command(self):
        """W48: `oc.outcome` never answers None for a command id while a
        press of it holds or awaits its lock. (a) A press waits on its seat
        row, which a side holds: the read waits for that press and returns
        its outcome. (b) A press asks for its lock while the read holds the
        shared form (the read held at its row read by a side's ACCESS
        EXCLUSIVE lock on the command table): the read raises
        `oc.OutcomeUnknown`, and the press is done. One seal each."""
        with self.subTest(arm="a"):
            op = self.seat(f"ops-w48-{uuid.uuid4().hex[:6]}")
            body = self.scenario("ratify")
            press, reader, watch = connect(), connect(), connect()
            pp, pr = press.info.backend_pid, reader.info.backend_pid
            side = self._held("SELECT 1 FROM spine.operators WHERE "
                              "tenant_id = %s AND operator_id = %s "
                              "FOR UPDATE", (TENANT, op.operator_id))
            request = oc.parse("ratify", json.dumps(body).encode())
            threads = []
            try:
                tp, pressed = _started(lambda: oc.submit(
                    press, tenant_id=TENANT, operator=op, request=request))
                threads.append(tp)
                _until(watch, _SEAT_WAIT, (pp,))
                tr, read = _started(lambda: oc.outcome(
                    reader, tenant_id=TENANT, operator_id=op.operator_id,
                    command_id=body["command_id"]))
                threads.append(tr)
                _until(watch, _LOCK_ASKED, (pr, "ShareLock"), unless=tr)
                side.execute("ROLLBACK")
                _join(self, tp, tr)
            finally:
                self._settle(side, threads, (press, reader, watch))
            self.assertIsInstance(pressed.get("value"), oc.Outcome, pressed)
            self.assertEqual(read.get("value"), pressed["value"], read)
            self._one_seal(body)
        with self.subTest(arm="b"):
            body = self.scenario("ratify")
            press, reader, watch = connect(), connect(), connect()
            pp, pr = press.info.backend_pid, reader.info.backend_pid
            side = self._held("LOCK TABLE spine.operator_commands IN ACCESS "
                              "EXCLUSIVE MODE", None)
            threads = []
            try:
                tr, read = _started(lambda: self._read(reader, body))
                threads.append(tr)
                _until(watch, _ROW_WAIT, (pr,))
                tp, pressed = _started(lambda: self._ratify(press, body))
                threads.append(tp)
                _until(watch, _LOCK_ASKED, (pp, "ExclusiveLock"))
                side.execute("ROLLBACK")
                _join(self, tr, tp)
            finally:
                self._settle(side, threads, (press, reader, watch))
            self.assertIsInstance(read.get("error"), oc.OutcomeUnknown, read)
            self.assertIsInstance(pressed.get("value"), oc.Outcome, pressed)
            self.assertEqual(pressed["value"].state, "done")
            with connect() as c:
                self.assertEqual(self._read(c, body), pressed["value"])
            self._one_seal(body)

    def test_outcome_takes_the_shared_form_of_the_command_lock(self):
        """W50: a read of a command id whose shared lock another reader
        holds does not wait: `oc.outcome` returns None well inside
        `oc.LOCK_TIMEOUT`, because the read takes the shared form."""
        body = self.scenario("ratify")
        key = f"operator-command:{TENANT}:{body['command_id']}"
        side = self._held("SELECT pg_advisory_xact_lock_shared(hashtext(%s))",
                          (key,))
        try:
            with connect() as c:
                t0 = time.monotonic()
                try:
                    got = self._read(c, body)
                except oc.OutcomeUnknown as exc:
                    got = exc
                took = time.monotonic() - t0
        finally:
            _release(side)
        self.assertIsNone(got)
        self.assertLess(took, 0.25)


if __name__ == "__main__":
    unittest.main()
