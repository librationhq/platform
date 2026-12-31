"""PG-1's witnesses — a page row reaches the named on-call seat over the SMS
seam (a fake: A9), crash-safe, and every attempt is sealed as
`page.delivery_attempted` (`page_delivery.py`, `api/oncall_roster.py`).

Each witness names the failure it refuses. Every delivered leg asserts the
fake's record, the attempt row, and the staged seal's payload exactly, and,
after the fold, the sealed row in `spine.events` with its card (or NULL and
`scope: "system"` for a fold-quarantine page). The end-to-end verdict is
`test_page_delivery_journeys.py`; these are the named witnesses of the
written failure modes.

Fictional data only: `+1555…01xx` endpoints, fictional seat handles.
"""
import contextlib
import io
import json
import os
import pathlib
import sys
import unittest
import uuid
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import page_delivery  # noqa: E402
from packages.spine import worker  # noqa: E402
from packages.spine.escalation import sweep_stale  # noqa: E402
from packages.spine.notify.freeze import (  # noqa: E402
    send_frozen, set_freeze)
from packages.spine.notify.provider import (  # noqa: E402
    SendAmbiguous, SendRefused)
from packages.spine.paging import sweep_pages  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

A = db_util.TENANT                                  # synthetic (0001 seed)
B = "00000000-0000-4000-8000-0000000006b2"          # synthetic, minted here
D = "00000000-0000-4000-8000-0000000006d4"          # synthetic, no roster
C = "00000000-0000-4000-8000-0000000006c3"          # NOT synthetic
SEAT, OTHER_SEAT, PW = "dean-rivera", "ops-lead", "meridian-sandbox"
ONCALL, BACKUP = "pg1-oncall", "pg1-backup"
EP, EP_BACKUP, EP_B = "+12015550161", "+12015550162", "+12015550163"
AFTER_HOURS = lambda now: "after_hours"  # noqa: E731
ACTOR = {"type": "system_job", "ref": "page_delivery.beat"}


class Crash(BaseException):
    """The process dying between the send and the record."""


class FakeWire:
    """`sms.py`'s Protocol and nothing more (`test_living_loop.FakeWire`'s
    shape), recording every call, then refusing, losing or crashing."""

    wire = "fake"

    def __init__(self, refuse=(), ambiguous=False, crash=False):
        self.refuse = set(refuse)
        self.ambiguous = ambiguous
        self.crash = crash
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, body, client_ref))
        if endpoint in self.refuse:
            raise SendRefused("the carrier refused this number")
        if self.ambiguous:
            raise SendAmbiguous("the transport died after the bytes left")
        if self.crash:
            raise Crash()
        return f"SM-{client_ref[:8]}"


class CarrierWire(FakeWire):
    """A wire whose failure text names the endpoint, as a real carrier's
    client library would: a seam error, or a foreign exception."""

    def __init__(self, raises=None):
        super().__init__()
        self.raises = raises

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, body, client_ref))
        if self.raises is not None:
            raise self.raises(f"carrier rejected {endpoint}")
        return f"SM-{client_ref[:8]}"


class ThrowingWire(FakeWire):
    """A wire whose first send throws a switch elsewhere, as a seat at the
    console would while a pass runs, then returns."""

    def __init__(self, throw):
        super().__init__()
        self.throw = throw

    def send(self, *, endpoint, body, client_ref):
        ref = super().send(endpoint=endpoint, body=body, client_ref=client_ref)
        throw, self.throw = self.throw, None
        if throw is not None:
            throw()
        return ref


# L-R2-2: what counts as carrying a full endpoint. `endpoint_tail` (the
# last two characters) is the one permitted fragment, so it is no needle.
ENDPOINTS = (EP, EP_BACKUP, "555-0200", "oncall@example.edu")


def _needles(endpoint):
    digits = "".join(ch for ch in endpoint if ch.isdigit())
    return {n for n in (endpoint, digits, digits[-7:]) if n}


def _carried(text, endpoints=ENDPOINTS):
    return sorted({n for e in endpoints for n in _needles(e) if n in text})


def _tenant(cur, tenant, slug, synthetic):
    cur.execute(
        "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
        "VALUES (%s, %s, %s, %s) ON CONFLICT DO NOTHING",
        (tenant, slug, f"{slug} campus", synthetic))


def _session(tenant):
    conn = psycopg.connect(db_util.DSN, autocommit=True)
    conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
    return conn


def _breach_page(conn, tenant):
    """One page from the real sweep: a stuck card, its task, its page."""
    with conn.cursor() as cur:
        cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                    "(%s, 'received') RETURNING card_id", (tenant,))
        card = str(cur.fetchone()[0])
        cur.execute("UPDATE spine.cards SET created_at = now() - "
                    "interval '300 minutes' WHERE tenant_id = %s "
                    "AND card_id = %s", (tenant, card))
    sweep_stale(conn, tenant_id=tenant)
    sweep_pages(conn, tenant_id=tenant, window_at=AFTER_HOURS)
    with conn.cursor() as cur:
        cur.execute(
            "SELECT p.page_id::text, t.task_id::text FROM spine.pages p "
            "JOIN spine.escalation_tasks t ON t.tenant_id = p.tenant_id "
            "  AND t.task_id = p.subject_id "
            "WHERE p.tenant_id = %s AND t.tenant_id = %s AND t.card_id = %s",
            (tenant, tenant, card))
        page, task = cur.fetchone()
    return page, card, task


def _sign_in(client, handle):
    client.cookies.clear()
    r = client.post("/api/console/session/login",
                    json={"handle": handle, "password": PW})
    assert r.status_code == 200, r.text


def _ack_as(client, seat, page):
    """The acknowledgment route signed in as `seat`, SEAT signed in again
    after (#547: a page answers only to a seat it addressed)."""
    try:
        _sign_in(client, seat)
        return client.post(f"/api/console/pages/{page}/acknowledge",
                           json={})
    finally:
        _sign_in(client, SEAT)


def _operator(cur, tenant, handle):
    cur.execute("INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s, %s, %s, "
                "crypt(%s, gen_salt('bf')))",
                (tenant, handle, f"Seat {handle}", PW))


class Delivery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = A
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = _session(A)
        with cls.conn.cursor() as cur:
            _tenant(cur, B, "pg1-b", True)
            _tenant(cur, D, "pg1-d", True)
            # B's roster, written as the owner (the route serves A only).
            cur.execute("INSERT INTO spine.oncall_roster (tenant_id, "
                        "revision, slot, seat_ref, endpoint, set_by) VALUES "
                        "(%s, 1, 'primary', 'pg1-b-oncall', %s, 'fixture')",
                        (B, EP_B))
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                        "contact_ref) VALUES (%s, 'pg1-d-oncall')", (D,))
            # The paged primary of A (and B's roster primary) can be paged (#547, #3159).
            # The door saves active operators only (DD-017).
            for handle in (ONCALL, BACKUP, "desk-2026"):
                _operator(cur, A, handle)
            _operator(cur, B, "pg1-b-oncall")
        cls.client.cookies.clear()
        r = cls.client.post("/api/console/session/login",
                            json={"handle": SEAT, "password": PW})
        assert r.status_code == 200, r.text
        r = cls.client.put("/api/console/oncall/roster",
                           json={"primary_ref": ONCALL,
                                 "primary_endpoint": EP})
        assert r.status_code == 200, r.text

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        # A `submitting` row's lease runs on the wall clock, so a row another
        # test left would lapse into whichever pass came next and count there.
        # Declared here, it cannot. A declared try 1 owes a try 2, so this
        # passes until quiet, this campus's leftovers delivered, and each
        # witness counts only its own page. A switch left thrown would hold
        # the drain, so it is told, never waited out.
        self._lapse_submitting()
        for _ in range(4):  # declared, its owed try 2, then a quiet pass
            wire = FakeWire()
            out = self._pass(wire)
            self.assertNotIn("frozen", out, "a switch was left thrown")
            if not wire.sent and not out["unknown"]:
                return
        self.fail("the drain did not settle")

    def _lapse_submitting(self):
        """The owner's lapse, over every `submitting` row of the campus."""
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.page_delivery_attempts SET "
                        "lease_until = now() - interval '1 second' "
                        "WHERE tenant_id = %s AND state = 'submitting'", (A,))

    # ── reads ──────────────────────────────────────────────────────────
    def _pass(self, wire, conn=None, tenant=A):
        return page_delivery.beat(conn or self.conn, tenant_id=tenant,
                                  wire=wire)

    def _attempts(self, page):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT attempt_id::text, try_no, state, client_ref::text, "
                "wire, provider_ref, lease_token IS NULL "
                "FROM spine.page_delivery_attempts "
                "WHERE tenant_id = %s AND page_id = %s ORDER BY try_no",
                (A, page))
            return cur.fetchall()

    def _staged(self, attempt):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT card_id::text, payload FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'page.delivery_attempted' "
                "AND payload->>'attempt_id' = %s", (A, attempt))
            return cur.fetchall()

    def _sealed(self, attempt):
        fold_staging(self.conn, tenant_id=A)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT card_id::text, payload, actor_type, actor_ref "
                "FROM spine.events "
                "WHERE tenant_id = %s AND literal = 'page.delivery_attempted' "
                "AND payload->>'attempt_id' = %s", (A, attempt))
            return cur.fetchall()

    def _expect(self, attempt, page, outcome, try_no, card):
        p = {"page_id": page, "attempt_id": attempt, "slot": "primary",
             "seat_ref": ONCALL, "wire": "fake", "outcome": outcome,
             "try_no": try_no, "_actor": ACTOR}
        if card is None:
            p["scope"] = "system"
        return p

    def _assert_sealed(self, attempt, page, outcome, try_no, card):
        want = self._expect(attempt, page, outcome, try_no, card)
        self.assertEqual(self._staged(attempt), [(card, want)])
        # The fold lifts `_actor` into the event's actor columns.
        sealed = {k: v for k, v in want.items() if k != "_actor"}
        self.assertEqual(self._sealed(attempt),
                         [(card, sealed, "system_job", "page_delivery.beat")])

    def _body(self, page):
        return page_delivery.PAGE_BODY.format(page_id=page)

    # ── W1 ─────────────────────────────────────────────────────────────
    def test_w01_a_page_is_delivered_ONCE_and_CONTENT_MINIMAL(self):
        page, card, task = _breach_page(self.conn, A)
        wire = FakeWire()
        out = self._pass(wire)
        self.assertEqual(out, {"sent": 1, "accepted": 1, "refused": 0,
                               "unknown": 0, "escalated": 0, "manual": 0, "failed": {}})
        [(attempt, try_no, state, client_ref, name, ref, cleared)] = \
            self._attempts(page)
        self.assertEqual(wire.sent, [(EP, self._body(page), attempt)])
        body = wire.sent[0][1]
        for leak in (task, card, EP, ONCALL, "member_ref"):
            self.assertNotIn(leak, body)
        self.assertEqual((try_no, state, client_ref, name, ref, cleared),
                         (1, "accepted", attempt, "fake",
                          f"SM-{attempt[:8]}", True))
        self._assert_sealed(attempt, page, "accepted", 1, card)
        again = FakeWire()
        self.assertEqual(self._pass(again), {"sent": 0, "accepted": 0,
                                             "refused": 0, "unknown": 0, "escalated": 0, "manual": 0, "failed": {}})
        self.assertEqual(again.sent, [])

    # ── W2 ─────────────────────────────────────────────────────────────
    def test_w02_a_REFUSAL_is_never_dressed_as_delivered(self):
        page, card, _ = _breach_page(self.conn, A)
        wire = FakeWire(refuse={EP})
        self.assertEqual(self._pass(wire), {"sent": 1, "accepted": 0,
                                            "refused": 1, "unknown": 0, "escalated": 0, "manual": 0, "failed": {}})
        [(attempt, try_no, state, client_ref, _, ref, cleared)] = \
            self._attempts(page)
        self.assertEqual(wire.sent, [(EP, self._body(page), attempt)])
        self.assertEqual((try_no, state, client_ref, ref, cleared),
                         (1, "refused", attempt, None, True))
        self._assert_sealed(attempt, page, "refused", 1, card)
        later = FakeWire()
        self._pass(later)
        self.assertEqual(later.sent, [], "a refusal was re-sent")

    # ── W3 ─────────────────────────────────────────────────────────────
    def test_w03_a_LOST_send_is_re_sent_ONCE_never_twice(self):
        page, card, _ = _breach_page(self.conn, A)
        lost = FakeWire(ambiguous=True)
        self.assertEqual(self._pass(lost)["unknown"], 1)
        [(first, _, state, client_ref, _, ref, _)] = self._attempts(page)
        self.assertEqual((state, client_ref, ref), ("unknown", first, None))
        self._assert_sealed(first, page, "unknown", 1, card)
        again = FakeWire(ambiguous=True)
        self.assertEqual(self._pass(again)["unknown"], 1)
        self.assertEqual(again.sent, [(EP, self._body(page), first)],
                         "try 2 did not carry try 1's client_ref")
        [_, (second, try_no, state, client_ref, _, _, _)] = \
            self._attempts(page)
        self.assertEqual((try_no, state, client_ref), (2, "unknown", first))
        self._assert_sealed(second, page, "unknown", 2, card)
        for _ in range(3):
            quiet = FakeWire(ambiguous=True)
            self._pass(quiet)
            self.assertEqual(quiet.sent, [], "a third try was sent")
        self.assertEqual(len(self._attempts(page)), 2)

    # ── W4 ─────────────────────────────────────────────────────────────
    def test_w04_a_CRASH_between_send_and_record_loses_no_page(self):
        page, card, _ = _breach_page(self.conn, A)
        dying = FakeWire(crash=True)
        with self.assertRaises(Crash):
            self._pass(dying)
        self.assertEqual(len(dying.sent), 1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT attempt_id::text, state, lease_token "
                        "FROM spine.page_delivery_attempts WHERE "
                        "tenant_id = %s AND page_id = %s", (A, page))
            [(first, state, token)] = cur.fetchall()
        self.assertEqual(state, "submitting", "the intent was not durable")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.page_delivery_attempts SET "
                        "lease_until = now() - interval '1 second' "
                        "WHERE tenant_id = %s AND attempt_id = %s",
                        (A, first))
        quiet = FakeWire()
        self.assertEqual(self._pass(quiet), {"sent": 0, "accepted": 0,
                                             "refused": 0, "unknown": 1, "escalated": 0, "manual": 0, "failed": {}})
        self.assertEqual(quiet.sent, [])
        self._assert_sealed(first, page, "unknown", 1, card)
        resend = FakeWire()
        self.assertEqual(self._pass(resend)["accepted"], 1)
        self.assertEqual(resend.sent, [(EP, self._body(page), first)])
        [_, (second, try_no, state, client_ref, _, _, _)] = \
            self._attempts(page)
        self.assertEqual((try_no, state, client_ref), (2, "accepted", first))
        self._assert_sealed(second, page, "accepted", 2, card)
        late = page_delivery._settle(
            self.conn, tenant_id=A, attempt_id=first, lease_token=token,
            outcome="accepted", provider_ref="SM-late")
        self.assertIsNone(late, "a late result moved a declared attempt")
        self.assertEqual(len(self._staged(first)), 1)

    # ── W5 (the fictional half; the real campus is `Enclosure`) ────────
    def test_w05_a_NON_FICTION_endpoint_is_refused_and_writes_nothing(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.oncall_roster "
                        "WHERE tenant_id = %s", (A,))
            before = cur.fetchone()[0]
        for endpoint in ("555-0200", "oncall@example.edu"):
            r = self.client.put("/api/console/oncall/roster",
                                json={"primary_ref": ONCALL,
                                      "primary_endpoint": endpoint})
            self.assertEqual(r.status_code, 422, endpoint)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.oncall_roster "
                        "WHERE tenant_id = %s", (A,))
            self.assertEqual(cur.fetchone()[0], before)

    # ── W6 ─────────────────────────────────────────────────────────────
    def test_w06_ANOTHER_CAMPUS_is_never_paged(self):
        page, _, _ = _breach_page(self.conn, A)
        other = _session(B)
        self.addCleanup(other.close)
        wire = FakeWire()
        self._pass(wire, conn=other, tenant=B)
        self.assertEqual(wire.sent, [], "B's pass delivered A's page")
        self.assertEqual(self._attempts(page), [])
        with self.assertRaises(ValueError):
            self._pass(FakeWire(), conn=other, tenant=A)
        self.assertEqual(self._attempts(page), [])

    # ── W7 ─────────────────────────────────────────────────────────────
    def test_w07_an_ANSWER_stops_delivery(self):
        page, _, _ = _breach_page(self.conn, A)
        r = _ack_as(self.client, ONCALL, page)
        self.assertEqual(r.status_code, 200, r.text)
        wire = FakeWire()
        self._pass(wire)
        self.assertEqual(wire.sent, [], "an answered page was sent")
        self.assertEqual(self._attempts(page), [])
        page, _, _ = _breach_page(self.conn, A)
        self._pass(FakeWire(ambiguous=True))
        r = _ack_as(self.client, ONCALL, page)
        self.assertEqual(r.status_code, 200, r.text)
        after = FakeWire()
        self._pass(after)
        self.assertEqual(after.sent, [], "an answered page got try 2")
        self.assertEqual(len(self._attempts(page)), 1)

    # ── W8 ─────────────────────────────────────────────────────────────
    def test_w08_ROSTER_HISTORY_is_never_rewritten(self):
        app = _session(A)
        self.addCleanup(app.close)
        app.execute("SET ROLE spine_app")
        update = ("UPDATE spine.oncall_roster SET seat_ref = 'pg1-x' "
                  "WHERE tenant_id = %s")
        delete = "DELETE FROM spine.oncall_roster WHERE tenant_id = %s"
        # spine_app holds UPDATE (0116's default privileges), so the house
        # refusal function is what stops it; it holds no DELETE, so the
        # privilege stops that first, and the owner's DELETE (which the
        # privilege does not stop) meets the same trigger.
        for conn, sql in ((app, update), (self.conn, delete)):
            with self.assertRaises(psycopg.errors.RaiseException) as caught:
                conn.execute(sql, (A,))
            self.assertIn("forbid_release_mutation",
                          caught.exception.diag.context or "")
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            app.execute(delete, (A,))
        r = self.client.put("/api/console/oncall/roster",
                            json={"primary_ref": ONCALL,
                                  "primary_endpoint": EP})
        self.assertEqual(r.status_code, 200, r.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT DISTINCT revision FROM spine.oncall_roster "
                        "WHERE tenant_id = %s ORDER BY revision", (A,))
            revisions = [n for (n,) in cur.fetchall()]
        self.assertEqual(revisions, list(range(1, r.json()["revision"] + 1)))
        self.assertGreaterEqual(len(revisions), 2)

    # ── W9 ─────────────────────────────────────────────────────────────
    def test_w09_the_CONNECTION_CONTRACT_refuses_a_callers_transaction(self):
        page, _, _ = _breach_page(self.conn, A)
        wire = FakeWire()
        with self.assertRaises(RuntimeError):
            with self.conn.transaction():
                self._pass(wire)
        self.assertEqual(wire.sent, [])
        self.assertEqual(self._attempts(page), [])

    # ── W10 ────────────────────────────────────────────────────────────
    def test_w10_NOTHING_CHANGES_without_a_roster(self):
        other = _session(D)
        self.addCleanup(other.close)
        _breach_page(other, D)
        wire = FakeWire()
        self.assertEqual(self._pass(wire, conn=other, tenant=D),
                         {"unconfigured": "oncall_roster"})
        self.assertEqual(wire.sent, [])
        page, _, _ = _breach_page(self.conn, A)
        self.assertEqual(self._pass(None),
                         {"unconfigured": "adapter (the SMS seam)"})
        self.assertEqual(self._attempts(page), [])

    # ── W11 ────────────────────────────────────────────────────────────
    def test_w11_the_ROSTER_ROUTE_is_gated_validated_and_masked(self):
        good = {"primary_ref": ONCALL, "primary_endpoint": EP,
                "backup_ref": BACKUP, "backup_endpoint": EP_BACKUP}
        jar = dict(self.client.cookies)
        self.client.cookies.clear()
        self.assertEqual(self.client.get(
            "/api/console/oncall/roster").status_code, 401)
        self.assertEqual(self.client.put(
            "/api/console/oncall/roster", json=good).status_code, 401)
        for k, v in jar.items():
            self.client.cookies.set(k, v)
        for bad in ({**good, "set_by": OTHER_SEAT},
                    {"primary_ref": ONCALL, "primary_endpoint": EP,
                     "backup_ref": BACKUP},
                    {**good, "backup_ref": ONCALL}):
            r = self.client.put("/api/console/oncall/roster", json=bad)
            self.assertEqual(r.status_code, 422, bad)
        r = self.client.put("/api/console/oncall/roster", json=good)
        self.assertEqual(r.status_code, 200, r.text)
        n = r.json()["revision"]
        shape = {"revision": n,
                 "primary": {"seat_ref": ONCALL, "endpoint_tail": EP[-2:]},
                 "backup": {"seat_ref": BACKUP,
                            "endpoint_tail": EP_BACKUP[-2:]}}
        self.assertEqual(r.json(), shape)
        with self.conn.cursor() as cur:
            cur.execute("SELECT DISTINCT set_by FROM spine.oncall_roster "
                        "WHERE tenant_id = %s AND revision = %s", (A, n))
            self.assertEqual(cur.fetchall(), [(SEAT,)])
            cur.execute("SELECT contact_ref FROM spine.oncall_contacts "
                        "WHERE tenant_id = %s", (A,))
            self.assertEqual(cur.fetchone()[0], ONCALL)
        got = self.client.get("/api/console/oncall/roster")
        self.assertEqual(got.json(), shape)
        for endpoint in (EP, EP_BACKUP):
            self.assertNotIn(endpoint, got.text)
            self.assertNotIn(endpoint, r.text)

    # ── W12 ────────────────────────────────────────────────────────────
    def test_w12_a_CARD_FREE_seal_folds_with_scope(self):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.staging_quarantine (tenant_id, "
                "staging_row, reason) VALUES (%s, %s, 'witness: a seal the "
                "fold refused') RETURNING quarantine_id",
                (A, json.dumps({"literal": "claim.ratified"})))
            qid = str(cur.fetchone()[0])
        sweep_pages(self.conn, tenant_id=A, window_at=AFTER_HOURS)
        with self.conn.cursor() as cur:
            cur.execute("SELECT page_id::text, card_id FROM spine.pages "
                        "WHERE tenant_id = %s AND subject_id = %s", (A, qid))
            [(page, card)] = cur.fetchall()
        self.assertIsNone(card)
        wire = FakeWire()
        self.assertEqual(self._pass(wire)["accepted"], 1)
        [(attempt, *_)] = self._attempts(page)
        self.assertEqual(wire.sent, [(EP, self._body(page), attempt)])
        self._assert_sealed(attempt, page, "accepted", 1, None)

    # ── W13 ────────────────────────────────────────────────────────────
    def test_w13_the_REGISTRY_ROW_says_who_ratified_it(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT namespace, note FROM spine.event_literals "
                        "WHERE literal = 'page.delivery_attempted'")
            [(namespace, note)] = cur.fetchall()
        self.assertEqual(namespace, "page")
        self.assertIn("substitute founder", note)
        self.assertIn("A41", note)
        self.assertNotIn("founder RATIFIED", note)

    # ── W14 ────────────────────────────────────────────────────────────
    def _masked(self, node):
        """At any depth: no `endpoint` key, and a seat is exactly its ref
        and its tail."""
        if isinstance(node, dict):
            self.assertNotIn("endpoint", node)
            if {"seat_ref", "endpoint_tail"} & set(node):
                self.assertEqual(set(node), {"seat_ref", "endpoint_tail"})
            for value in node.values():
                self._masked(value)
        elif isinstance(node, list):
            for value in node:
                self._masked(value)

    def _roster_and_contacts(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.oncall_roster "
                        "WHERE tenant_id = %s", (A,))
            roster = cur.fetchone()[0]
            cur.execute("SELECT count(*), max(contact_ref) FROM "
                        "spine.oncall_contacts WHERE tenant_id = %s", (A,))
            return (roster, *cur.fetchone())

    def test_w14_NO_RESPONSE_and_NO_LOG_LINE_carries_a_FULL_ENDPOINT(self):
        # The scan bites on each needle and passes a seat alone (L-R2-2).
        for endpoint in ENDPOINTS:
            for needle in _needles(endpoint):
                self.assertIn(needle, _carried(f"<{needle}>", [endpoint]))
        self.assertEqual(_carried(json.dumps(
            {"seat_ref": ONCALL, "endpoint_tail": EP[-2:]})), [])
        route = "/api/console/oncall/roster"
        good = {"primary_ref": ONCALL, "primary_endpoint": EP,
                "backup_ref": BACKUP, "backup_endpoint": EP_BACKUP}
        stdout, stderr = io.StringIO(), io.StringIO()
        with self.assertLogs(level="DEBUG") as logs, \
                contextlib.redirect_stdout(stdout), \
                contextlib.redirect_stderr(stderr):
            # (a) the roster route
            jar = dict(self.client.cookies)
            self.client.cookies.clear()
            answers = [self.client.get(route),
                       self.client.put(route, json=good)]
            self.assertEqual([r.status_code for r in answers], [401, 401])
            for k, v in jar.items():
                self.client.cookies.set(k, v)
            for bad in ({**good, "set_by": OTHER_SEAT},
                        {"primary_ref": ONCALL, "primary_endpoint": EP,
                         "backup_ref": BACKUP},
                        {**good, "backup_ref": ONCALL},
                        {"primary_ref": ONCALL,
                         "primary_endpoint": "555-0200"},
                        {"primary_ref": ONCALL,
                         "primary_endpoint": "oncall@example.edu"}):
                answers.append(self.client.put(route, json=bad))
                self.assertEqual(answers[-1].status_code, 422, bad)
            before = self._roster_and_contacts()
            answers.append(self.client.put(route, json={
                "primary_ref": ONCALL + "\n",
                "primary_endpoint": EP_BACKUP}))
            self.assertEqual(answers[-1].status_code, 422,
                             "a seat ref ending in a newline")
            self.assertEqual(self._roster_and_contacts(), before)
            answers.append(self.client.put(route, json=good))
            self.assertEqual(answers[-1].status_code, 200, answers[-1].text)
            answers.append(self.client.get(route))
            self.assertEqual(answers[-1].status_code, 200, answers[-1].text)
            for r in answers:
                self.assertEqual(_carried(r.text), [], r.text)
                self._masked(r.json())

            # (b) delivery through the worker's own organ, then (c)
            def beat(raises):
                page, _, _ = _breach_page(self.conn, A)
                wire = CarrierWire(raises)
                out = worker.beat(self.conn, tenant_id=A, adapter=wire)
                worker._log_beat(out)
                self.assertTrue(wire.sent, "the wire was never driven")
                self.assertEqual(_carried(json.dumps(out, default=str)), [],
                                 (out, logs.output[-1:]))
                return page, out

            page, out = beat(None)
            self.assertGreaterEqual(out["page_delivery"]["accepted"], 1)
            for r in (self.client.get("/api/console/dispatch"),
                      _ack_as(self.client, ONCALL, page)):
                self.assertEqual(r.status_code, 200, r.text)
                self.assertEqual(_carried(r.text), [], r.text)
            self.assertGreaterEqual(
                beat(SendRefused)[1]["page_delivery"]["refused"], 1)
            self.assertGreaterEqual(
                beat(SendAmbiguous)[1]["page_delivery"]["unknown"], 1)
            _, out = beat(RuntimeError)
            self.assertTrue(out["errors"]["page_delivery"]
                            .startswith("RuntimeError"), out)
        self.assertTrue(any(line.startswith(
            "INFO:packages.spine.worker:beat:") for line in logs.output),
            logs.output)
        for text in ("\n".join(logs.output), stdout.getvalue(),
                     stderr.getvalue()):
            self.assertEqual(_carried(text), [], text)

    # ── W15 ────────────────────────────────────────────────────────────
    def test_w15_a_SEAT_REF_that_REACHES_a_PERSON_is_refused_and_writes_nothing(self):
        # A seat ref is echoed, copied into the contact row and sealed, so
        # it is never a way to reach a person: not an endpoint, its digits,
        # a phone shape, an address or a dialling URI, and never five or
        # more digits. Four digits still name a seat (the control).
        self.maxDiff = None  # the red shows every leg
        route = "/api/console/oncall/roster"
        good = {"primary_ref": ONCALL, "primary_endpoint": EP,
                "backup_ref": BACKUP, "backup_endpoint": EP_BACKUP}
        legs = [("primary_ref", ref, {"primary_ref": ref,
                                      "primary_endpoint": EP})
                for ref in (EP, "15550161", "555-0200",
                            "oncall@example.edu", "tel:0161", "15550")]
        legs.append(("backup_ref", EP_BACKUP,
                     {**good, "backup_ref": EP_BACKUP}))
        before = self._roster_and_contacts()
        got = {}
        for field, ref, body in legs:
            r = self.client.put(route, json=body)
            got[f"{field}={ref}"] = (r.status_code, _carried(r.text, [ref]),
                                     _carried(r.text))
        after = self._roster_and_contacts()
        control = self.client.put(route,
                                  json={**good, "primary_ref": "desk-2026"})
        got["control primary_ref=desk-2026"] = control.status_code
        restore = self.client.put(route, json=good)
        want = {f"{field}={ref}": (422, [], []) for field, ref, _ in legs}
        want["control primary_ref=desk-2026"] = 200
        self.assertEqual(got, want)
        self.assertEqual(after, before, "a refused seat ref wrote a row")
        self.assertEqual(restore.status_code, 200, restore.text)

    # ── the send freeze: a page is a send, so either switch holds it ───
    def _throw(self, tenant=A):
        """Throw a switch (`tenant=None` is the platform's) and owe its lift,
        or the next test's drain holds."""
        self.addCleanup(self._lift, tenant)
        set_freeze(self.conn, actor_ref=SEAT, reason="pg1 witness",
                   frozen=True, tenant_id=tenant)

    def _lift(self, tenant=A):
        # `set_freeze` is an act and refuses a no-move: read, then lift.
        with self.conn.cursor() as cur:
            platform, campus = send_frozen(cur, tenant or A)
        if platform if tenant is None else campus:
            set_freeze(self.conn, actor_ref=SEAT, reason="pg1 witness lifts",
                       frozen=False, tenant_id=tenant)

    def _delivery_seals(self, page):
        """`page.delivery_attempted` for this page, staged or folded."""
        fold_staging(self.conn, tenant_id=A)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT (SELECT count(*) FROM spine.event_staging s "
                "  WHERE s.tenant_id = %s "
                "    AND s.literal = 'page.delivery_attempted' "
                "    AND s.payload->>'page_id' = %s) + "
                "(SELECT count(*) FROM spine.events e "
                "  WHERE e.tenant_id = %s "
                "    AND e.literal = 'page.delivery_attempted' "
                "    AND e.payload->>'page_id' = %s)", (A, page, A, page))
            return cur.fetchone()[0]

    def _page_record(self, page):
        """The page row whole (its ack clock with it) and its `page.sent`
        seal, folded: what a freeze must leave as it was."""
        fold_staging(self.conn, tenant_id=A)
        with self.conn.cursor() as cur:
            cur.execute("SELECT to_jsonb(p) FROM spine.pages p "
                        "WHERE p.tenant_id = %s AND p.page_id = %s", (A, page))
            row = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM spine.events "
                        "WHERE tenant_id = %s AND literal = 'page.sent' "
                        "AND payload->>'page_id' = %s", (A, page))
            return row, cur.fetchone()[0]

    def _two_pages_held(self, named, *switches):
        pages = [_breach_page(self.conn, A)[0] for _ in range(2)]
        before = [self._page_record(page) for page in pages]
        self.assertEqual([seals for _, seals in before], [1, 1])
        for tenant in switches:
            self._throw(tenant)
        wire = FakeWire()
        out = self._pass(wire)
        self.assertEqual(wire.sent, [], "a page went out under the switch")
        self.assertEqual(out, {"sent": 0, "accepted": 0, "refused": 0,
                               "unknown": 0, "escalated": 0, "manual": 0, "failed": {}, "frozen": named, "held": 2})
        for page, was in zip(pages, before):
            self.assertEqual(self._attempts(page), [], "a hold wrote a row")
            self.assertEqual(self._delivery_seals(page), 0)
            self.assertEqual(self._page_record(page), was)

    # ── W16 ────────────────────────────────────────────────────────────
    def test_w16_the_CAMPUS_switch_holds_a_page_before_any_row(self):
        self._two_pages_held("campus", A)

    # ── W17 ────────────────────────────────────────────────────────────
    def test_w17_the_PLATFORM_switch_holds_a_page_before_any_row(self):
        self._two_pages_held("platform", None)

    # ── W18 ────────────────────────────────────────────────────────────
    def test_w18_BOTH_switches_hold_and_the_PLATFORM_is_named(self):
        self._two_pages_held("platform", A, None)

    # ── W19 ────────────────────────────────────────────────────────────
    def test_w19_ANOTHER_CAMPUS_with_NO_SWITCH_ROW_reads_open(self):
        page, _, _ = _breach_page(self.conn, A)
        self._throw(A)
        wire = FakeWire()
        self._pass(wire)
        self.assertEqual(wire.sent, [], "A's page went out under A's switch")
        self.assertEqual(self._attempts(page), [])
        other = _session(B)
        self.addCleanup(other.close)
        with other.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.tenant_send_freeze "
                        "WHERE tenant_id = %s", (B,))
            self.assertEqual(cur.fetchone()[0], 0, "B must have no switch row")
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                        "contact_ref) VALUES (%s, 'pg1-b-oncall') "
                        "ON CONFLICT DO NOTHING", (B,))
        theirs, _, _ = _breach_page(other, B)
        wire = FakeWire()
        self.assertEqual(self._pass(wire, conn=other, tenant=B),
                         {"sent": 1, "accepted": 1, "refused": 0,
                          "unknown": 0, "escalated": 0, "manual": 0, "failed": {}})
        self.assertEqual([(e, b) for e, b, _ in wire.sent],
                         [(EP_B, self._body(theirs))])

    # ── W20 ────────────────────────────────────────────────────────────
    def _platform_row_absent(self):
        """0083 refuses this delete, so the owner stages it (the form at
        `test_rls_probe.py`), and every switch trigger goes back ALWAYS:
        `ENABLE TRIGGER USER` alone would leave them ORIGIN."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT to_jsonb(p) FROM spine.send_policy p "
                        "WHERE p.policy_key = 'global_send_freeze'")
            row = cur.fetchone()[0]
            triggers = ("SELECT tgname, tgenabled FROM pg_trigger WHERE "
                        "tgrelid = 'spine.send_policy'::regclass "
                        "AND NOT tgisinternal ORDER BY tgname")
            cur.execute(triggers)
            before = cur.fetchall()
            self.assertTrue(before)

            def restore():
                with self.conn.cursor() as back:
                    back.execute(
                        "INSERT INTO spine.send_policy SELECT * FROM "
                        "jsonb_populate_record(NULL::spine.send_policy, %s)",
                        (json.dumps(row),))
                    back.execute("ALTER TABLE spine.send_policy "
                                 "ENABLE TRIGGER USER")
                    for name, mode in before:
                        if mode == "A":
                            back.execute("ALTER TABLE spine.send_policy "
                                         f'ENABLE ALWAYS TRIGGER "{name}"')
                    back.execute(triggers)
                    self.assertEqual(back.fetchall(), before)
                    back.execute("SELECT to_jsonb(p) FROM spine.send_policy p"
                                 " WHERE p.policy_key = 'global_send_freeze'")
                    self.assertEqual(back.fetchone()[0], row)

            cur.execute("ALTER TABLE spine.send_policy DISABLE TRIGGER USER")
            self.addCleanup(restore)
            cur.execute("DELETE FROM spine.send_policy "
                        "WHERE policy_key = 'global_send_freeze'")
            self.assertEqual(cur.rowcount, 1)

    def test_w20_a_MISSING_PLATFORM_ROW_reads_frozen(self):
        page, _, _ = _breach_page(self.conn, A)
        self._platform_row_absent()
        wire = FakeWire()
        out = self._pass(wire)
        self.assertEqual(wire.sent, [], "a missing platform row let it go")
        self.assertEqual(out, {"sent": 0, "accepted": 0, "refused": 0,
                               "unknown": 0, "escalated": 0, "manual": 0, "failed": {}, "frozen": "platform", "held": 1})
        self.assertEqual(self._attempts(page), [])

    # ── W21 ────────────────────────────────────────────────────────────
    def test_w21_a_switch_with_NOTHING_DUE_is_still_named(self):
        quiet = {"sent": 0, "accepted": 0, "refused": 0, "unknown": 0, "escalated": 0, "manual": 0, "failed": {}}
        self._throw(A)
        wire = FakeWire()
        self.assertEqual(self._pass(wire),
                         {**quiet, "frozen": "campus", "held": 0})
        self._throw(None)
        self.assertEqual(self._pass(wire),
                         {**quiet, "frozen": "platform", "held": 0})
        self.assertEqual(wire.sent, [])

    # ── W22, with a late return settling under the switch ─────────────
    def _thrown_mid_pass(self, tenant, named):
        pages = dict(_breach_page(self.conn, A)[:2] for _ in range(2))
        second = _session(A)
        self.addCleanup(second.close)
        self.addCleanup(self._lift, tenant)
        wire = ThrowingWire(lambda: set_freeze(
            second, actor_ref=SEAT, reason="pg1 witness, mid-pass",
            frozen=True, tenant_id=tenant))
        out = self._pass(wire)
        self.assertEqual(len(wire.sent), 1, "the next page was not stopped")
        self.assertEqual(out, {"sent": 1, "accepted": 1, "refused": 0,
                               "unknown": 0, "escalated": 0, "manual": 0, "failed": {}, "frozen": named, "held": 1})
        [went] = [p for p in pages if wire.sent[0][1] == self._body(p)]
        [held] = [p for p in pages if p != went]
        # The send returned with the switch already thrown: it settles.
        [(attempt, try_no, state, client_ref, _, ref, cleared)] = \
            self._attempts(went)
        self.assertEqual((try_no, state, client_ref, ref, cleared),
                         (1, "accepted", attempt, f"SM-{attempt[:8]}", True))
        self._assert_sealed(attempt, went, "accepted", 1, pages[went])
        self.assertEqual(self._attempts(held), [], "a hold wrote a row")
        self.assertEqual(self._delivery_seals(held), 0)

    def test_w22_a_CAMPUS_throw_MID_PASS_stops_the_next_page(self):
        self._thrown_mid_pass(A, "campus")

    def test_w22b_a_PLATFORM_throw_MID_PASS_stops_the_next_page(self):
        self._thrown_mid_pass(None, "platform")

    # ── W23 ────────────────────────────────────────────────────────────
    def test_w23_a_LAPSED_LEASE_is_declared_under_the_switch_and_not_re_sent(
            self):
        page, card, _ = _breach_page(self.conn, A)
        with self.assertRaises(Crash):
            self._pass(FakeWire(crash=True))
        self._throw(A)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.page_delivery_attempts SET "
                        "lease_until = now() - interval '1 second' "
                        "WHERE tenant_id = %s AND page_id = %s", (A, page))
        first, later = FakeWire(), FakeWire()
        declared = self._pass(first)
        then = self._pass(later)
        self.assertEqual((first.sent, later.sent), ([], []),
                         "a try 2 went out under the switch")
        [(attempt, try_no, state, *_)] = self._attempts(page)
        self.assertEqual((try_no, state), (1, "unknown"))
        self._assert_sealed(attempt, page, "unknown", 1, card)
        self.assertEqual(declared, {"sent": 0, "accepted": 0, "refused": 0,
                                    "unknown": 1, "escalated": 0, "manual": 0, "failed": {}, "frozen": "campus",
                                    "held": 0})
        self.assertEqual(then, {"sent": 0, "accepted": 0, "refused": 0,
                                "unknown": 0, "escalated": 0, "manual": 0, "failed": {}, "frozen": "campus", "held": 1})

    # ── W24 ────────────────────────────────────────────────────────────
    def test_w24_the_LIFT_sends_what_was_held_ONCE_and_no_answered_page(self):
        one, two, answered = (_breach_page(self.conn, A)[0] for _ in range(3))
        self._throw(A)
        under = FakeWire()
        out = self._pass(under)
        self.assertEqual(under.sent, [], "a page went out under the switch")
        self.assertEqual(out["held"], 3)
        r = _ack_as(self.client, ONCALL, answered)
        self.assertEqual(r.status_code, 200, r.text)
        self._lift(A)
        wire = FakeWire()
        self.assertEqual(self._pass(wire), {"sent": 2, "accepted": 2,
                                            "refused": 0, "unknown": 0, "escalated": 0, "manual": 0, "failed": {}})
        want = []
        for page in (one, two):
            [(attempt, try_no, state, client_ref, *_)] = self._attempts(page)
            self.assertEqual((try_no, state, client_ref),
                             (1, "accepted", attempt))
            want.append((EP, self._body(page), attempt))
        self.assertCountEqual(wire.sent, want)
        self.assertEqual(self._attempts(answered), [], "an answered page went")
        again = FakeWire()
        self._pass(again)
        self.assertEqual(again.sent, [], "a held page went twice")

    # ── W25 ────────────────────────────────────────────────────────────
    def test_w25_an_OWED_TRY_2_waits_for_the_LIFT_then_goes_once(self):
        page, _, _ = _breach_page(self.conn, A)
        self._pass(FakeWire(ambiguous=True))
        [(first, _, state, *_)] = self._attempts(page)
        self.assertEqual(state, "unknown")
        self._throw(A)
        under = FakeWire()
        out = self._pass(under)
        self.assertEqual(under.sent, [], "a try 2 went out under the switch")
        self.assertEqual(out, {"sent": 0, "accepted": 0, "refused": 0,
                               "unknown": 0, "escalated": 0, "manual": 0, "failed": {}, "frozen": "campus", "held": 1})
        self.assertEqual(len(self._attempts(page)), 1, "a hold wrote a row")
        self._lift(A)
        wire = FakeWire()
        self.assertEqual(self._pass(wire), {"sent": 1, "accepted": 1,
                                            "refused": 0, "unknown": 0, "escalated": 0, "manual": 0, "failed": {}})
        self.assertEqual(wire.sent, [(EP, self._body(page), first)])
        [_, (_, try_no, state, client_ref, *_)] = self._attempts(page)
        self.assertEqual((try_no, state, client_ref), (2, "accepted", first))
        third = FakeWire()
        self._pass(third)
        self.assertEqual(third.sent, [], "a third try was sent")

    # ── W26 ────────────────────────────────────────────────────────────
    def _tries(self, page):
        return [(try_no, state) for _, try_no, state, *_ in self._attempts(page)]

    def test_w26_a_TRY_2_LEFT_by_another_test_never_lapses_into_a_later_pass(
            self):
        page, _, _ = _breach_page(self.conn, A)
        self._pass(FakeWire(ambiguous=True))
        with self.assertRaises(RuntimeError):
            self._pass(CarrierWire(RuntimeError))
        self.assertEqual(self._tries(page), [(1, "unknown"), (2, "submitting")])
        self.setUp()  # the next test's start
        self._lapse_submitting()
        self._thrown_mid_pass(None, "platform")
        self.assertEqual(self._tries(page), [(1, "unknown"), (2, "unknown")])

    # ── W27 ────────────────────────────────────────────────────────────
    def test_w27_a_TRY_1_ALREADY_LAPSED_owes_the_next_test_nothing(self):
        page, _, _ = _breach_page(self.conn, A)
        with self.assertRaises(Crash):
            self._pass(FakeWire(crash=True))
        self.assertEqual(self._tries(page), [(1, "submitting")])
        self._lapse_submitting()
        self.setUp()  # the next test's start
        self._two_pages_held("campus", A)
        self.assertEqual(self._tries(page), [(1, "unknown"), (2, "accepted")])

    # ── W28 ────────────────────────────────────────────────────────────
    def test_w28_a_SWITCH_LEFT_THROWN_is_told_at_the_next_start(self):
        self._throw(A)
        with self.assertRaises(self.failureException):
            self.setUp()  # the next test's start


class Enclosure(unittest.TestCase):
    """W5: a campus that is not fictional is never given a pager."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = C
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = _session(C)
        with cls.conn.cursor() as cur:
            _tenant(cur, C, "pg1-c", False)
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s, 'pg1-c-desk', "
                "'PG1 Desk', crypt(%s, gen_salt('bf')))", (C, PW))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _count(self, table):
        with self.conn.cursor() as cur:
            cur.execute(f"SELECT count(*) FROM spine.{table} "
                        "WHERE tenant_id = %s", (C,))
            return cur.fetchone()[0]

    def test_w05_a_REAL_campus_gets_no_roster_and_no_delivery(self):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": "pg1-c-desk", "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        r = self.client.put("/api/console/oncall/roster",
                            json={"primary_ref": "pg1-c-oncall",
                                  "primary_endpoint": EP})
        self.assertEqual(r.status_code, 409, r.text)
        self.assertEqual(r.json()["detail"]["code"], "ROSTER_FICTIONAL_ONLY")
        self.assertEqual(self._count("oncall_roster"), 0)
        self.assertEqual(self._count("oncall_contacts"), 0)
        # A roster written behind the route's back is still never used.
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                        "contact_ref) VALUES (%s, 'pg1-c-oncall')", (C,))
            cur.execute("INSERT INTO spine.oncall_roster (tenant_id, "
                        "revision, slot, seat_ref, endpoint, set_by) VALUES "
                        "(%s, 1, 'primary', 'pg1-c-oncall', %s, 'owner')",
                        (C, EP))
        _breach_page(self.conn, C)
        wire = FakeWire()
        self.assertEqual(page_delivery.beat(self.conn, tenant_id=C,
                                            wire=wire),
                         {"enclosure": "not_fictional"})
        self.assertEqual(wire.sent, [])
        self.assertEqual(self._count("page_delivery_attempts"), 0)

    def test_w14b_the_REFUSAL_on_a_REAL_campus_carries_NO_ENDPOINT(self):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": "pg1-c-desk", "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        stdout, stderr = io.StringIO(), io.StringIO()
        with self.assertLogs(level="DEBUG") as logs, \
                contextlib.redirect_stdout(stdout), \
                contextlib.redirect_stderr(stderr):
            r = self.client.put("/api/console/oncall/roster",
                                json={"primary_ref": "pg1-c-oncall",
                                      "primary_endpoint": EP,
                                      "backup_ref": "pg1-c-backup",
                                      "backup_endpoint": EP_BACKUP})
        self.assertEqual(r.status_code, 409, r.text)
        self.assertEqual(r.json()["detail"]["code"], "ROSTER_FICTIONAL_ONLY")
        for text in (r.text, "\n".join(logs.output), stdout.getvalue(),
                     stderr.getvalue()):
            self.assertEqual(_carried(text), [], text)


if __name__ == "__main__":
    unittest.main()

# ══ PG-2: nobody answers ══════════════════════════════════════════════════
# W16-W25: at the primary's deadline the roster's named backup is paged over
# the same fake wire; when no backup is named, or the backup's deadline
# passes, the manual path is asked for and a witnessed seat records it.
from datetime import datetime, timedelta  # noqa: E402

from packages.spine.api import console_api  # noqa: E402
from packages.spine.api.console_api import _FLAT_MISS_PAGE  # noqa: E402
from packages.spine.api import oncall_roster  # noqa: E402
from packages.spine.paging import acknowledge_page  # noqa: E402
from packages.spine.statespec import model  # noqa: E402

BACKUP_2, EP_BACKUP_2 = "pg2-backup-2", "+12015550164"
B_BACKUP, EP_B_BACKUP = "pg2-b-backup", "+12015550165"
E = "00000000-0000-4000-8000-0000000006e5"          # synthetic, minted in W53
PG2_ENDPOINTS = ENDPOINTS + (EP_B, EP_BACKUP_2, EP_B_BACKUP)
ROSTER = "/api/console/oncall/roster"
MANUAL = "/api/console/pages/manual-required"
WITH_BACKUP = {"primary_ref": ONCALL, "primary_endpoint": EP,
               "backup_ref": BACKUP, "backup_endpoint": EP_BACKUP}
NO_BACKUP = {"primary_ref": ONCALL, "primary_endpoint": EP}
#: A seat whose handle differs from the primary's only in letter case.
ONCALL_CASED = ONCALL.upper()
WORD = "page.manual_fallback_recorded"
QUIET = {"sent": 0, "accepted": 0, "refused": 0, "unknown": 0,
         "escalated": 0, "manual": 0, "failed": {}}
GATE = {"unconfigured": "adapter (the SMS seam)"}

import re  # noqa: E402
import threading  # noqa: E402
import time  # noqa: E402

from packages.spine import pii  # noqa: E402

#: The forms the product writes: a uuid in its canonical lower-hex text,
#: and a timestamp as Python's `isoformat()` writes it in a seal and as
#: PostgreSQL's JSON renders `timestamptz` in a row.
UUID_TEXT = re.compile(
    r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
STAMP_TEXT = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"(?:[.][0-9]{1,6})?[+-][0-9]{2}:[0-9]{2}")


def _fallback(page):
    return f"/api/console/pages/{page}/manual-fallback"


def _spellings(endpoint):
    """PG-1's needles, the digits alone, and every spelling of the number
    that `pii.FICTIONAL_LOCAL_PHONE` and `pii.ALLOWED_PHONE` admit: the
    seven digits with `-`, `.`, a space or nothing after the third, after
    no prefix, a `+1` (bare or with a separator), a `1` with a separator,
    or both. An address is its own needle."""
    if "@" in endpoint:
        return {endpoint}
    digits = "".join(ch for ch in endpoint if ch.isdigit())
    local = [digits[-7:-4] + sep + digits[-4:] for sep in ("-", ".", " ", "")]
    prefixes = [a + b for a in ("", "+1", "+1 ", "+1.", "+1-")
                for b in ("", "1 ", "1.", "1-")]
    return (_needles(endpoint) | {digits}
            | {p + n for p in prefixes for n in local})


def _spelled(text):
    return sorted({n for e in PG2_ENDPOINTS for n in _spellings(e)
                   if n in text})


def _refuse_number(token):
    raise AssertionError(
        f"a number of {len(token)} characters is not exact integer text")


def _record(text):
    """A row or seal read with every number taken by its exact integer
    text: `json` hands a number with a fraction or an exponent to
    `parse_float`, and a non-finite constant to `parse_constant`, and both
    are refused, so no digit is parsed away and no `1.0` reads as `1`."""
    # ponytail: a JSON `true` still compares equal to `1` after this
    # parse; an object_hook that checks each value's type is the upgrade
    # if a row ever carries a boolean beside these integers.
    return json.loads(text, parse_float=_refuse_number,
                      parse_constant=_refuse_number)


def _colliding_attempt():
    # The suffix comes from this module's fictional fixture. It lies inside
    # the final UUID group, with hex letters immediately on either side.
    return uuid.UUID(f"aaaaaaaa-aaaa-4aaa-8aaa-aa{EP_BACKUP[-7:]}aaa")


class _PagingUUIDs:
    """Observe the paging allocator before either its intent or seal is written."""

    def __init__(self):
        self.issued = set()
        self.next_id = None

    def uuid4(self):
        value = self.next_id or uuid.uuid4()
        self.next_id = None
        self.issued.add(str(value))
        return value

    def intents(self, rows):
        return {attempt: (page, slot, number) for attempt, page, slot, number in rows
                if attempt in self.issued}


def _seal_for_endpoint_scan(literal, text, attempts):
    if literal != "page.delivery_attempted":
        return text
    record = _record(text)
    if not isinstance(record, dict):
        return text
    identifier = record.get("attempt_id")
    identity = (record.get("page_id"), record.get("slot"), record.get("try_no"))
    if (not isinstance(identifier, str) or not UUID_TEXT.fullmatch(identifier)
            or uuid.UUID(identifier).version != 4 or type(identity[2]) is not int or attempts.get(identifier) != identity):
        return text
    # event_staging.payload::text is PostgreSQL jsonb's canonical rendering.
    # Credit exactly its attempt_id field. A second occurrence anywhere,
    # or a different rendering, leaves every byte under the original scan.
    token = f'"attempt_id": "{identifier}"'
    if text.count(identifier) != 1 or token not in text:
        return text
    return text.replace(token, '"attempt_id": "<verified attempt>"', 1)


def _endpoint_hits(raw, fixture_text):
    # The general PII guard still sees the complete original text.
    return (bool(_carried(fixture_text, PG2_ENDPOINTS)), bool(_spelled(fixture_text)),
            pii.addresses_a_person(raw))


class PagingPrivacyWitness(unittest.TestCase):
    def test_only_the_independently_known_attempt_in_its_own_seal_is_credited(self):
        source = _PagingUUIDs()
        source.next_id = _colliding_attempt()
        attempt = str(source.uuid4())
        unknown = "bbbbbbbb" + attempt[8:]
        attempts = source.intents([(attempt, A, "backup", 2), (unknown, B, "primary", 1)])
        event = {"page_id": A, "slot": "backup", "try_no": 2,
                 "attempt_id": attempt, "seat_ref": BACKUP}
        literal = "page.delivery_attempted"

        def hits(record, known=attempts, word=literal):
            raw = json.dumps(record)
            return _endpoint_hits(raw, _seal_for_endpoint_scan(word, raw, known))

        self.assertEqual(hits(event), (False, False, False))
        # The same event and same genuine ID, with an address exposed in an
        # ordinary field. Both the fixture needles and the PII backstop bite.
        self.assertEqual(hits({**event, "seat_ref": EP_BACKUP}), (True, True, True))
        self.assertEqual(hits({**event, "unknown_field": EP_BACKUP}), (True, True, True))
        for label, record, known, word in (
            ("missing intent", event, {}, literal),
            ("intent without allocation", {**event, "page_id": B, "slot": "primary",
                                          "try_no": 1, "attempt_id": unknown}, attempts, literal),
            ("wrong page", {**event, "page_id": B}, attempts, literal),
            ("wrong try", {**event, "try_no": 1}, attempts, literal),
            ("wrong slot", {**event, "slot": "primary"}, attempts, literal),
            ("wrong literal", event, attempts, WORD),
            ("malformed identifier", {**event, "attempt_id": attempt + "x"}, attempts, literal),
            ("duplicate in ordinary text", {**event, "seat_ref": attempt}, attempts, literal),
        ):
            with self.subTest(control=label):
                self.assertEqual(hits(record, known, word)[:2], (True, True))


class Escalation(unittest.TestCase):
    """PG-2's witnesses. Every leg drives the real sweep, the real organ,
    the real routes and the real fold; a deadline is moved into the past
    as the database owner (the test connection), never by sleeping."""

    @classmethod
    def setUpClass(cls):
        cls.paging_ids = _PagingUUIDs()
        cls.enterClassContext(patch.object(page_delivery, "uuid", cls.paging_ids))
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = A
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = _session(A)
        with cls.conn.cursor() as cur:
            _tenant(cur, B, "pg2-b", True)
            # B's roster with a backup, written as the owner (the route
            # serves A only).
            for slot, seat, endpoint in (("primary", "pg2-b-oncall", EP_B),
                                         ("backup", B_BACKUP, EP_B_BACKUP)):
                cur.execute(
                    "INSERT INTO spine.oncall_roster (tenant_id, revision, "
                    "slot, seat_ref, endpoint, set_by) VALUES "
                    "(%s, 1, %s, %s, %s, 'fixture')", (B, slot, seat, endpoint))
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                        "contact_ref) VALUES (%s, 'pg2-b-oncall')", (B,))
            # The paged seats of A and B (#547, #3159): the primary, the
            # backups, and a seat whose handle differs only in letter case.
            for tenant_seed, handle in (
                (A, ONCALL), (A, BACKUP), (A, BACKUP_2), (A, ONCALL_CASED),
                (B, "pg2-b-oncall"), (B, B_BACKUP),
            ):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash) VALUES (%s, %s, %s, "
                    "crypt(%s, gen_salt('bf')))",
                    (tenant_seed, handle, f"Seat {handle}", PW))
        cls._login(SEAT)

    @classmethod
    def _login(cls, handle):
        cls.client.cookies.clear()
        r = cls.client.post("/api/console/session/login",
                            json={"handle": handle, "password": PW})
        assert r.status_code == 200, r.text

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        # Every earlier leg's open pages answered through the store's own
        # act, so each witness sees only its own pages move.
        for tenant in (A, B):
            conn = _session(tenant)
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT page_id::text FROM spine.pages "
                                "WHERE tenant_id = %s AND acked_at IS NULL",
                                (tenant,))
                    leftovers = [p for (p,) in cur.fetchall()]
                for page in leftovers:
                    acknowledge_page(conn, tenant_id=tenant, page_id=page,
                                     actor_ref="pg2-desk")
            finally:
                conn.close()

    # ── helpers ────────────────────────────────────────────────────────
    def _beat(self, wire, conn=None, tenant=A):
        return page_delivery.beat(conn or self.conn, tenant_id=tenant,
                                  wire=wire)

    def _roster(self, body):
        r = self.client.put(ROSTER, json=body)
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()["revision"]

    def _overdue(self, conn=None, tenant=A, wire=None):
        """A page from the real sweep, delivered to the primary by one
        beat, then its deadline moved into the past as the owner and the
        real sweep run, which seals it stale."""
        conn = conn or self.conn
        page, card, _ = _breach_page(conn, tenant)
        self.assertEqual(
            self._beat(wire or FakeWire(), conn, tenant)["accepted"], 1)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.pages SET ack_deadline = now() - "
                        "interval '1 minute' WHERE tenant_id = %s "
                        "AND page_id = %s", (tenant, page))
        sweep_pages(conn, tenant_id=tenant, window_at=AFTER_HOURS)
        return page, card

    def _stale_cascade(self, page, tenant=A):
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging "
                        "WHERE tenant_id = %s "
                        "AND literal = 'page.stale_escalated' "
                        "AND payload->>'page_id' = %s", (tenant, page))
            [(payload,)] = cur.fetchall()
        return payload["cascade"]

    def _escalation(self, page, tenant=A):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT sealed_cascade, roster_revision, phase, escalated_at, "
                "backup_deadline, manual_required_at, ack_minutes, "
                "ack_policy_version FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s", (tenant, page))
            return cur.fetchall()

    def _tries(self, page, slot="backup"):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT attempt_id::text, try_no, state, client_ref::text, "
                "roster_revision FROM spine.page_delivery_attempts "
                "WHERE tenant_id = %s AND page_id = %s AND slot = %s "
                "ORDER BY try_no", (A, page, slot))
            return cur.fetchall()

    def _seal(self, literal, key, value):
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id::text, payload FROM "
                        "spine.event_staging WHERE tenant_id = %s "
                        "AND literal = %s AND payload->>%s = %s",
                        (A, literal, key, value))
            return cur.fetchall()

    def _backdate_backup(self, page, tenant=A):
        # The backup's clock moved as the owner: both stamps together, so
        # the row's own deadline CHECK still holds.
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.page_deliveries SET escalated_at = "
                "escalated_at - interval '2 hours', backup_deadline = "
                "backup_deadline - interval '2 hours' WHERE tenant_id = %s "
                "AND page_id = %s", (tenant, page))
            self.assertEqual(cur.rowcount, 1)

    def _counts(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT (SELECT count(*) FROM "
                        "spine.page_manual_fallbacks), (SELECT count(*) FROM "
                        "spine.event_staging WHERE literal = %s), "
                        "(SELECT count(*) FROM spine.page_deliveries)",
                        (WORD,))
            return cur.fetchone()

    def _listed(self):
        r = self.client.get(MANUAL)
        self.assertEqual(r.status_code, 200, r.text)
        return [p["page_id"] for p in r.json()["pages"]]

    def _dispatch_manual_at(self, page):
        r = self.client.get("/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        return next(p["manual_required_at"] for p in r.json()["pages"]
                    if p["page_id"] == page)

    def _manual(self, roster=NO_BACKUP):
        """A page that reached `manual_required` with no backup named."""
        self._roster(roster)
        page, card = self._overdue()
        self.assertEqual(self._beat(FakeWire())["manual"], 1)
        return page, card

    # ── W16 ────────────────────────────────────────────────────────────
    def test_w16_the_BACKUP_is_paged_ONCE_at_the_primarys_deadline(self):
        revision = self._roster(WITH_BACKUP)
        page, card = self._overdue()
        self.assertEqual(self._stale_cascade(page), "backup")
        wire = FakeWire()
        out = self._beat(wire)
        [(attempt, try_no, state, client_ref, bound)] = self._tries(page)
        self.assertEqual(wire.sent, [(EP_BACKUP, page_delivery.BACKUP_BODY
                                      .format(page_id=page), attempt)])
        self.assertEqual(out, {**QUIET, "sent": 1, "accepted": 1,
                               "escalated": 1})
        self.assertEqual((try_no, state, client_ref, bound),
                         (1, "accepted", attempt, revision))
        self.assertEqual(
            self._seal("page.delivery_attempted", "attempt_id", attempt),
            [(card, {"page_id": page, "attempt_id": attempt,
                     "slot": "backup", "seat_ref": BACKUP, "wire": "fake",
                     "outcome": "accepted", "try_no": 1, "_actor": ACTOR})])
        [(cascade, row_rev, phase, at, deadline, manual_at, minutes,
          version)] = self._escalation(page)
        self.assertEqual((cascade, row_rev, phase, manual_at, minutes,
                          version), ("backup", revision, "backup", None, 30,
                                     1))
        self.assertEqual(deadline - at, timedelta(minutes=30))
        quiet = FakeWire()
        self.assertEqual(self._beat(quiet), QUIET)
        self.assertEqual(quiet.sent, [])
        # A lost backup send: one re-send, same client_ref, a later pass.
        lost_page, _ = self._overdue()
        lost = FakeWire(ambiguous=True)
        self.assertEqual(self._beat(lost)["unknown"], 1)
        [(first, *_)] = self._tries(lost_page)
        self.assertEqual([s[0] for s in lost.sent], [EP_BACKUP])
        again = FakeWire(ambiguous=True)
        self._beat(again)
        self.assertEqual(again.sent, [(EP_BACKUP, page_delivery.BACKUP_BODY
                                       .format(page_id=lost_page), first)])
        for _ in range(2):
            silent = FakeWire(ambiguous=True)
            self._beat(silent)
            self.assertEqual(silent.sent, [], "a third backup try was sent")
        self.assertEqual([t[1] for t in self._tries(lost_page)], [1, 2])

    def test_wz16_the_BACKUP_deadline_reads_ITS_OWN_clock_row(self):
        # W16's deadline leg, last in its class: the backup clock moved to
        # version 2 (45 minutes) as the owner, the primary's staying 30, so
        # a step that read the primary's clock row is told apart. The key
        # is send_policy's whole primary key (0067), so a new version is
        # the same row.
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.send_policy SET value = '{\"minutes\": 45}', "
                "version = 2 WHERE policy_key = 'oncall_backup_ack'")
            self.assertEqual(cur.rowcount, 1)
        self._roster(WITH_BACKUP)
        page, _ = self._overdue()
        self._beat(FakeWire())
        [(_, _, phase, at, deadline, _, minutes, version)] = \
            self._escalation(page)
        self.assertEqual((phase, minutes, version, deadline - at),
                         ("backup", 45, 2, timedelta(minutes=45)))

    # ── W17 ────────────────────────────────────────────────────────────
    def test_w17_with_NO_BACKUP_the_seal_says_so_and_the_MANUAL_PATH_is_asked_at_once(self):  # noqa: E501
        self._roster(NO_BACKUP)
        page, _ = self._overdue()
        self.assertEqual(self._stale_cascade(page), "none_configured")
        wire = FakeWire()
        self.assertEqual(self._beat(wire), {**QUIET, "manual": 1})
        self.assertEqual(wire.sent, [])
        self.assertEqual(self._tries(page), [])
        [(cascade, row_rev, phase, at, deadline, manual_at, minutes,
          version)] = self._escalation(page)
        self.assertEqual((cascade, row_rev, phase, deadline, minutes,
                          version, manual_at),
                         ("none_configured", None, "manual_required", None,
                          None, None, at))
        self.assertIn(page, self._listed())

    # ── W18 ────────────────────────────────────────────────────────────
    def test_w18_the_MANUAL_PATH_is_listed_and_RECORDED_ONCE_by_the_WITNESSED_seat(self):  # noqa: E501
        self._roster(WITH_BACKUP)
        page, card = self._overdue()
        self._beat(FakeWire())
        self._backdate_backup(page)
        self.assertEqual(self._beat(FakeWire()), {**QUIET, "manual": 1})
        r = self.client.get(MANUAL)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(set(r.json()), {"pages", "prompt"})
        self.assertEqual(r.json()["prompt"],
                         oncall_roster.MANUAL_PATH_PROMPT)
        [item] = [p for p in r.json()["pages"] if p["page_id"] == page]
        self.assertEqual(set(item), {"page_id", "subject_kind",
                                     "escalated_at", "manual_required_at",
                                     "cascade", "item_count"})
        self.assertEqual((item["subject_kind"], item["cascade"],
                          item["item_count"]),
                         ("escalation_task", "backup", None))
        r = self.client.post(_fallback(page), json={"outcome": "attempted"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json(), {"page_id": page, "outcome": "attempted",
                                    "recorded_by": SEAT})
        with self.conn.cursor() as cur:
            cur.execute("SELECT actor_ref, outcome, reached_ref FROM "
                        "spine.page_manual_fallbacks WHERE tenant_id = %s "
                        "AND page_id = %s", (A, page))
            self.assertEqual(cur.fetchall(), [(SEAT, "attempted", None)])
        human = {"type": "human", "ref": SEAT}
        self.assertEqual(self._seal(WORD, "page_id", page),
                         [(card, {"page_id": page, "outcome": "attempted",
                                  "_actor": human})])
        fold_staging(self.conn, tenant_id=A)
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id::text, payload, actor_type, "
                        "actor_ref FROM spine.events WHERE tenant_id = %s "
                        "AND literal = %s AND payload->>'page_id' = %s",
                        (A, WORD, page))
            self.assertEqual(cur.fetchall(), [
                (card, {"page_id": page, "outcome": "attempted"}, "human",
                 SEAT)])
        self.assertNotIn(page, self._listed())

        # The refusals, each writing nothing.
        backup_phase, _ = self._overdue()       # roster still has a backup
        self._beat(FakeWire())
        answered, _ = self._manual()
        self.assertEqual(
            _ack_as(self.client, ONCALL, answered).status_code, 200)
        reached, reached_card = self._manual()
        other = _session(B)
        self.addCleanup(other.close)
        b_page, _, _ = _breach_page(other, B)
        before = self._counts()
        got = {}
        for name, target, body in (
                ("second", page, {"outcome": "attempted"}),
                ("actor", reached, {"outcome": "attempted",
                                    "actor": OTHER_SEAT}),
                ("recorded_by", reached, {"outcome": "attempted",
                                          "recorded_by": OTHER_SEAT}),
                ("outcome", reached, {"outcome": "phoned"}),
                ("reached-bare", reached, {"outcome": "reached"}),
                ("ref-attempted", reached, {"outcome": "attempted",
                                            "reached_ref": "desk-2026"}),
                ("ref-endpoint", reached, {"outcome": "reached",
                                           "reached_ref": EP}),
                ("ref-address", reached, {"outcome": "reached",
                                          "reached_ref":
                                          "oncall@example.edu"}),
                ("unknown", "00000000-0000-4000-8000-0000000006ee",
                 {"outcome": "attempted"}),
                ("campus-b", b_page, {"outcome": "attempted"}),
                ("backup-phase", backup_phase, {"outcome": "attempted"}),
                ("answered", answered, {"outcome": "attempted"})):
            r = self.client.post(_fallback(target), json=body)
            got[name] = (r.status_code, _carried(r.text, PG2_ENDPOINTS))
            if name in ("unknown", "campus-b"):
                self.assertEqual(r.json(), {"detail": _FLAT_MISS_PAGE})
        jar = dict(self.client.cookies)
        self.client.cookies.clear()
        got["no-session"] = (self.client.post(
            _fallback(reached), json={"outcome": "attempted"}).status_code,
            [])
        for k, v in jar.items():
            self.client.cookies.set(k, v)
        self.assertEqual(got, {
            "second": (409, []), "actor": (422, []),
            "recorded_by": (422, []), "outcome": (422, []),
            "reached-bare": (422, []), "ref-attempted": (422, []),
            "ref-endpoint": (422, []), "ref-address": (422, []),
            "unknown": (404, []), "campus-b": (404, []),
            "backup-phase": (409, []), "answered": (409, []),
            "no-session": (401, [])})
        self.assertEqual(self._counts(), before, "a refusal wrote a row")
        r = self.client.post(_fallback(reached), json={
            "outcome": "reached", "reached_ref": "desk-2026"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json(), {"page_id": reached, "outcome": "reached",
                                    "recorded_by": SEAT,
                                    "reached_ref": "desk-2026"})
        self.assertEqual(self._seal(WORD, "page_id", reached),
                         [(reached_card, {"page_id": reached,
                                          "outcome": "reached",
                                          "reached_ref": "desk-2026",
                                          "_actor": human})])

    # ── W19 ────────────────────────────────────────────────────────────
    def test_w19_an_ANSWER_at_the_backup_phase_stops_EVERYTHING(self):
        self._roster(WITH_BACKUP)
        page, _ = self._overdue()
        lost = FakeWire(ambiguous=True)
        self._beat(lost)
        self.assertEqual([s[0] for s in lost.sent], [EP_BACKUP])
        r = _ack_as(self.client, BACKUP, page)
        self.assertEqual(r.json(), {"page_id": page,
                                    "acknowledged_by": BACKUP})
        quiet = FakeWire()
        self.assertEqual(self._beat(quiet), QUIET)
        self.assertEqual(quiet.sent, [], "an answered backup page re-sent")
        self._backdate_backup(page)
        self.assertEqual(self._beat(FakeWire()), QUIET)
        [(_, _, phase, *_)] = self._escalation(page)
        self.assertEqual(phase, "backup")
        self.assertNotIn(page, self._listed())
        self.assertEqual(self.client.post(_fallback(page), json={
            "outcome": "attempted"}).status_code, 409)
        # By reading: the machine never writes the ack's table.
        for module in (page_delivery, oncall_roster):
            text = pathlib.Path(module.__file__).read_text(encoding="utf-8")
            self.assertNotRegex(text, r"(UPDATE|INSERT INTO) spine\.pages\b")

    # ── W19b ───────────────────────────────────────────────────────────
    def test_w19b_an_ANSWER_before_the_backups_FIRST_TRY_sends_NOTHING(self):
        # Two guards stand in series: the backup's first-try selection
        # reads `acked_at`, and so does `_attempt`'s intent INSERT. Each
        # masks the other, so this leg is red only when both are gone.
        self._roster(WITH_BACKUP)
        page, _ = self._overdue()
        self.assertEqual(self._beat(None), {**GATE, "escalated": 1,
                                            "manual": 0, "failed": {}})
        self.assertEqual(self._escalation(page)[0][2], "backup")
        self.assertEqual(self._tries(page), [])
        # The escalation alone addresses the backup: no try was sent.
        r = _ack_as(self.client, BACKUP, page)
        self.assertEqual(r.json(), {"page_id": page,
                                    "acknowledged_by": BACKUP})
        wire = FakeWire()
        self.assertEqual(self._beat(wire), QUIET)
        self.assertEqual(wire.sent, [], "an answered page's backup was sent")
        self.assertEqual(self._tries(page), [])

    # ── W20 ────────────────────────────────────────────────────────────
    def test_w20_ONE_escalation_per_page(self):
        self._roster(WITH_BACKUP)
        page, _ = self._overdue()
        sweep_pages(self.conn, tenant_id=A, window_at=AFTER_HOURS)
        other = _session(A)
        self.addCleanup(other.close)
        wires = [FakeWire() for _ in range(4)]
        outs = [self._beat(wires[0]), self._beat(wires[1]),
                self._beat(wires[2], conn=other), self._beat(wires[3])]
        self.assertEqual(len(self._escalation(page)), 1)
        self.assertEqual([t[1] for t in self._tries(page)], [1])
        self.assertEqual([s[0] for w in wires for s in w.sent], [EP_BACKUP])
        self.assertEqual([o["failed"] for o in outs], [{}] * 4)
        self.assertEqual(sum(o["escalated"] for o in outs), 1)

    # ── W20b ───────────────────────────────────────────────────────────
    def _race(self, page, held):
        """A second session holds an open transaction in which the
        product's own `_escalate_one` inserted this page's escalation row;
        `escalate_due` then runs on a first session in a thread, and only
        once that session's backend waits on a lock (read as the owner
        from `pg_stat_activity`) does the second session commit."""
        holder = psycopg.connect(db_util.DSN)
        self.addCleanup(holder.close)
        holder.execute("SELECT set_config('app.tenant_id', %s, false)", (A,))
        holder.commit()
        with holder.cursor() as cur:
            self.assertEqual(page_delivery._escalate_one(cur, A, page), held)
        first = _session(A)
        self.addCleanup(first.close)
        pid, got = first.info.backend_pid, {}

        def run():
            try:
                got["out"] = page_delivery.escalate_due(first, tenant_id=A)
            except BaseException as exc:  # reported below, never lost
                got["exc"] = exc

        thread = threading.Thread(target=run)
        thread.start()
        try:
            give_up, waited = time.monotonic() + 15, None
            while waited != "Lock" and time.monotonic() < give_up:
                with self.conn.cursor() as cur:
                    cur.execute("SELECT wait_event_type FROM "
                                "pg_stat_activity WHERE pid = %s", (pid,))
                    [(waited,)] = cur.fetchall()
            self.assertEqual(waited, "Lock",
                             "escalate_due never waited on the held row")
        finally:
            holder.commit()
            thread.join(15)
        self.assertFalse(thread.is_alive())
        self.assertNotIn("exc", got)
        return got["out"]

    def test_w20b_a_RACE_on_the_escalation_INSERT_escalates_ONCE(self):
        # (a) a page sealed `backup`, the backup named.
        self._roster(WITH_BACKUP)
        page, _ = self._overdue()
        self.assertEqual(self._race(page, "escalated"), QUIET)
        self.assertEqual([r[2] for r in self._escalation(page)], ["backup"])
        wire = FakeWire()
        self.assertEqual(self._beat(wire), {**QUIET, "sent": 1,
                                            "accepted": 1})
        [(attempt, *_)] = self._tries(page)
        self.assertEqual(wire.sent, [(EP_BACKUP, page_delivery.BACKUP_BODY
                                      .format(page_id=page), attempt)])
        acknowledge_page(self.conn, tenant_id=A, page_id=page,
                         actor_ref="pg2-desk")
        # (b) a page sealed `none_configured`.
        self._roster(NO_BACKUP)
        page, _ = self._overdue()
        self.assertEqual(self._stale_cascade(page), "none_configured")
        self.assertEqual(self._race(page, "manual"), QUIET)
        self.assertEqual([r[2] for r in self._escalation(page)],
                         ["manual_required"])

    # ── W21 ────────────────────────────────────────────────────────────
    def test_w21_ANOTHER_CAMPUS_backup_is_never_paged_nor_listed(self):
        self._roster(WITH_BACKUP)
        other = _session(B)
        self.addCleanup(other.close)
        b_page, _ = self._overdue(other, B)
        b_wire = FakeWire()
        self._beat(b_wire, other, B)               # B escalates its own
        self.assertEqual([s[0] for s in b_wire.sent], [EP_B_BACKUP])
        self._backdate_backup(b_page, B)
        self.assertEqual(self._beat(FakeWire(), other, B)["manual"], 1)
        page, _ = self._overdue()
        wire = FakeWire()
        self._beat(wire)
        self.assertEqual([s[0] for s in wire.sent], [EP_BACKUP])
        self.assertNotIn(b_page, self._listed())
        r = self.client.post(_fallback(b_page), json={"outcome": "attempted"})
        self.assertEqual((r.status_code, r.json()),
                         (404, {"detail": _FLAT_MISS_PAGE}))
        # Each store step refuses a session set to another campus.
        due, _ = self._overdue()
        with self.assertRaises(ValueError):
            page_delivery.escalate_due(other, tenant_id=A)
        self.assertEqual(self._escalation(due), [])
        self._beat(FakeWire())
        self._backdate_backup(due)
        self._beat(FakeWire())
        before = self._counts()
        with self.assertRaises(ValueError):
            page_delivery.record_manual_fallback(
                other, tenant_id=A, page_id=due, actor_ref=SEAT,
                outcome="attempted")
        self.assertEqual(self._counts(), before)

    # ── W22 ────────────────────────────────────────────────────────────
    def test_w22_the_SEAL_decides_WHETHER_and_the_CURRENT_roster_decides_WHO(self):  # noqa: E501
        # (a) sealed with no backup named, then a backup named: manual.
        self._roster(NO_BACKUP)
        page, _ = self._overdue()
        self.assertEqual(self._stale_cascade(page), "none_configured")
        self._roster(WITH_BACKUP)
        wire = FakeWire()
        self.assertEqual(self._beat(wire), {**QUIET, "manual": 1})
        self.assertEqual(wire.sent, [])
        self.assertEqual(self._escalation(page)[0][2], "manual_required")
        # (b) sealed with a backup, then another backup named: the newest.
        page, _ = self._overdue()
        self.assertEqual(self._stale_cascade(page), "backup")
        newest = self._roster({**WITH_BACKUP, "backup_ref": BACKUP_2,
                               "backup_endpoint": EP_BACKUP_2})
        wire = FakeWire()
        self._beat(wire)
        [(attempt, _, _, _, bound)] = self._tries(page)
        self.assertEqual(wire.sent, [(EP_BACKUP_2, page_delivery.BACKUP_BODY
                                      .format(page_id=page), attempt)])
        self.assertEqual((bound, self._escalation(page)[0][1]),
                         (newest, newest))
        # (c) sealed with a backup, then the backup removed: manual.
        self._roster(WITH_BACKUP)
        page, _ = self._overdue()
        self.assertEqual(self._stale_cascade(page), "backup")
        self._roster(NO_BACKUP)
        wire = FakeWire()
        self.assertEqual(self._beat(wire), {**QUIET, "manual": 1})
        self.assertEqual((wire.sent, self._tries(page)), ([], []))
        self.assertEqual(self._escalation(page)[0][:3],
                         ("backup", None, "manual_required"))

    # ── W23 ────────────────────────────────────────────────────────────
    def test_w23_the_HUMAN_WORD_is_registered_honestly_and_never_sealed_with_an_OMITTED_or_BLANK_human(self):  # noqa: E501
        with self.conn.cursor() as cur:
            cur.execute("SELECT namespace, note FROM spine.event_literals "
                        "WHERE literal = %s", (WORD,))
            [(namespace, note)] = cur.fetchall()
        self.assertEqual(namespace, "page")
        self.assertIn("build owner's engineering choice", note)
        self.assertIn("A56/ruling 327", note)
        self.assertIn("A64/ruling 374", note)
        self.assertIn("no substitute-founder settlement is claimed", note)
        self.assertNotIn("A41", note)
        self.assertNotIn("the substitute founder settled", note)
        self.assertNotIn("founder RATIFIED", note)
        self.assertIn(WORD, model.CLOSED_LITERALS)
        # A staging of the word that names no human is quarantined, not
        # sealed: no actor at all, or a human with a blank ref (the fold's
        # human-act law, store/fold.py). A DECLARED machine actor is
        # sealed faithfully there, by design. For this word, the census
        # pins `page_delivery.py` as its one producing site
        # (test_human_act_actor.py:289, its fixture :440-444), which
        # stages the witnessed seat typed `human` (page_delivery.py:407,
        # pinned by W18); no production code reads the seal to act, and
        # the manual path's record is its row in spine.page_manual_fallbacks
        # (`actor_ref` NOT NULL), written in the same transaction.
        _, card = self._manual()
        marker = "00000000-0000-4000-8000-0000000006f1"
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.staging_quarantine "
                        "WHERE tenant_id = %s", (A,))
            quarantined = cur.fetchone()[0]
            for actor in ({}, {"_actor": {"type": "human", "ref": " "}}):
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES (%s, %s, %s, %s)",
                    (A, card, WORD, json.dumps({
                        "page_id": marker, "outcome": "attempted",
                        **actor})))
        fold_staging(self.conn, tenant_id=A)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.staging_quarantine "
                        "WHERE tenant_id = %s", (A,))
            self.assertEqual(cur.fetchone()[0], quarantined + 2)
            cur.execute("SELECT count(*) FROM spine.events WHERE "
                        "tenant_id = %s AND payload->>'page_id' = %s",
                        (A, marker))
            self.assertEqual(cur.fetchone()[0], 0)
        # One of those quarantines' own page (no card) records and folds
        # system-scoped.
        self.setUp()
        sweep_pages(self.conn, tenant_id=A, window_at=AFTER_HOURS)
        with self.conn.cursor() as cur:
            cur.execute("SELECT page_id::text, card_id FROM spine.pages "
                        "WHERE tenant_id = %s AND acked_at IS NULL "
                        "AND subject_kind = 'fold_quarantine' "
                        "ORDER BY sent_at, page_id", (A,))
            [(page, nocard), (spare, _)] = cur.fetchall()
        acknowledge_page(self.conn, tenant_id=A, page_id=spare,
                         actor_ref="pg2-desk")
        self.assertIsNone(nocard)
        self._beat(FakeWire())
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.pages SET ack_deadline = now() - "
                        "interval '1 minute' WHERE tenant_id = %s "
                        "AND page_id = %s", (A, page))
        sweep_pages(self.conn, tenant_id=A, window_at=AFTER_HOURS)
        self._beat(FakeWire())
        r = self.client.post(_fallback(page), json={"outcome": "unreachable"})
        self.assertEqual(r.status_code, 200, r.text)
        fold_staging(self.conn, tenant_id=A)
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id, payload, actor_type, actor_ref "
                        "FROM spine.events WHERE tenant_id = %s "
                        "AND literal = %s AND payload->>'page_id' = %s",
                        (A, WORD, page))
            self.assertEqual(cur.fetchall(), [
                (None, {"page_id": page, "outcome": "unreachable",
                        "scope": "system"}, "human", SEAT)])

    # ── W24 ────────────────────────────────────────────────────────────
    def test_w24_NO_ENDPOINT_in_any_new_RESPONSE_BODY_SEAL_ROW_or_LOG_LINE(self):  # noqa: E501
        # The claim, in four parts. (1) The wire: every body the fake
        # wires recorded is scanned, and the backup's is pinned whole, so
        # that scan is never empty. (2) Every spelling: each number's
        # spellings (`_spellings`) and the address are needles over every
        # text. Only the exact, independently verified attempt_id in its
        # own seal can credit coincidental digits; pii.addresses_a_person
        # still examines every raw text. (3) Fields: this leg's own escalation row and
        # manual-path record are pinned whole here, key sets included;
        # its own seals are pinned whole except their uuid- and
        # stamp-class keys, which `fixed()` checks for form and then drops
        # (W16 pins the backup seal's whole key set); every other row and
        # seal read here, from earlier legs, holds each of its
        # deterministic fields to the class's own closed set of values
        # below; every uuid and timestamp is checked as raw text against
        # the form the product writes; and every number in a row or seal
        # read here is read by its exact integer text (`_record`), a
        # fraction or an exponent being refused, so no digit is parsed
        # away. (4) The scope: a covert encoding inside a value that
        # already passes (3), such as digits that a random uuid happens to
        # contain, is outside it. So is all this leg never reads: tenant
        # B's seals, the copies the fold writes to `spine.events`, the
        # export, and the refusal bodies (W18 scans the 404 and 409 bodies
        # with PG-1's needles and reads only the 401's status).
        for endpoint in PG2_ENDPOINTS:
            for needle in _needles(endpoint):
                self.assertIn(needle, _carried(f"<{needle}>", [endpoint]))
            for spelling in _spellings(endpoint):
                self.assertIn(spelling, _spelled(f"<{spelling}>"))
        for refused in ('{"n": 1.0}', '{"n": 1E0}'):
            with self.assertRaises(AssertionError):
                _record(refused)
        self.assertEqual(_record('{"n": 1}'), {"n": 1})
        texts = [page_delivery.BACKUP_BODY.format(page_id=A),
                 oncall_roster.MANUAL_PATH_PROMPT]
        wires = [FakeWire(), FakeWire(), FakeWire()]
        stdout, stderr = io.StringIO(), io.StringIO()
        with self.assertLogs(level="DEBUG") as logs, \
                contextlib.redirect_stdout(stdout), \
                contextlib.redirect_stderr(stderr):
            answers = [self.client.put(ROSTER, json=WITH_BACKUP)]
            collision = _colliding_attempt()
            self.paging_ids.next_id = collision
            page, _ = self._overdue(wire=wires[0])
            outs = []
            for wire in wires[1:]:
                outs.append(worker.beat(self.conn, tenant_id=A,
                                        adapter=wire))
                worker._log_beat(outs[-1])
                if len(outs) == 1:
                    self._backdate_backup(page)
            self.assertEqual(outs[-1]["page_delivery"]["manual"], 1, outs)
            answers.append(self.client.get(MANUAL))
            for body in ({"outcome": "reached", "reached_ref": EP_BACKUP},
                         {"outcome": "reached", "reached_ref": EP_BACKUP_2},
                         {"outcome": "attempted"}):
                answers.append(self.client.post(_fallback(page), json=body))
            self.assertEqual([r.status_code for r in answers],
                             [200, 200, 422, 422, 200])
            answers.append(self.client.get(MANUAL))
        texts += [r.text for r in answers]
        texts += [json.dumps(o, default=str) for o in outs]
        texts += ["\n".join(logs.output), stdout.getvalue(),
                  stderr.getvalue()]
        with self.conn.cursor() as cur:
            # The class shares the tenant's staging history. An intent from
            # an earlier method is admissible on the same evidence as ours:
            # the observed allocator issued its UUID and this tenant's attempt
            # table independently binds it to the exact page, slot and try.
            cur.execute("SELECT attempt_id::text, page_id::text, slot, try_no "
                        "FROM spine.page_delivery_attempts WHERE tenant_id = %s", (A,))
            attempts = self.paging_ids.intents(cur.fetchall())
            for table in ("page_deliveries", "page_manual_fallbacks"):
                cur.execute(f"SELECT t::text FROM spine.{table} t")
                texts += [t for (t,) in cur.fetchall()]
            cur.execute("SELECT literal, payload::text FROM "
                        "spine.event_staging WHERE tenant_id = %s "
                        "AND literal IN (%s, %s, %s)",
                        (A, WORD, "page.delivery_attempted",
                         "page.stale_escalated"))
            seals = cur.fetchall()
            rows = {}
            for table in ("page_deliveries", "page_manual_fallbacks"):
                cur.execute(f"SELECT row_to_json(t)::text FROM spine.{table} t")
                rows[table] = [t for (t,) in cur.fetchall()]
        # (1) the wire.
        self.assertEqual([s[:2] for s in wires[1].sent], [
            (EP_BACKUP, page_delivery.BACKUP_BODY.format(page_id=page))])
        texts += [body for w in wires for (_, body, _) in w.sent]
        texts += [t for ts in rows.values() for t in ts]
        # (2) every spelling, and the backstop. Report the kind of finding;
        # never echo a contact or its container in a failed assertion.
        clear = (False, False, False)
        self.assertEqual(attempts.get(str(collision)), (page, "primary", 1))
        for text in texts:
            self.assertEqual(_endpoint_hits(text, text), clear)
        credited = 0
        for literal, text in seals:
            scan = _seal_for_endpoint_scan(literal, text, attempts)
            self.assertEqual(_endpoint_hits(text, scan), clear, literal)
            if scan != text and str(collision) in text:
                credited += 1
        self.assertEqual(credited, 1, "expected the fixture's coincidental UUID in its seal")
        # (3) fields.
        revision = answers[0].json()["revision"]
        sweep = {"type": "system_job", "ref": "paging.sweep"}
        human = {"type": "human", "ref": SEAT}
        closed = {
            "sealed_cascade": {"backup", "none_configured"},
            "cascade": {"backup", "none_configured"},
            "roster_revision": {None, *range(1, 100)},
            "backup_slot": {None, "backup"},
            "phase": {"backup", "manual_required"},
            "ack_minutes": {None, 30, 45}, "ack_policy_version": {None, 1, 2},
            "actor_ref": {SEAT}, "reached_ref": {None, "desk-2026"},
            "outcome": {"attempted", "reached", "unreachable", "accepted",
                        "refused", "unknown"},
            "subject_kind": {"escalation_task", "fold_quarantine"},
            "slot": {"primary", "backup"}, "wire": {"fake"},
            "seat_ref": {ONCALL, BACKUP, BACKUP_2}, "try_no": {1, 2},
            "scope": {"system"}}
        actors = [ACTOR, sweep, human, {"type": "human", "ref": " "}]
        uuids = {"tenant_id", "page_id", "action_id", "subject_id",
                 "attempt_id"}
        stamps = {"escalated_at", "backup_deadline", "manual_required_at",
                  "recorded_at", "ack_deadline"}

        def fixed(record):
            for key, value in record.items():
                if key in uuids:
                    self.assertTrue(UUID_TEXT.fullmatch(value), key)
                elif key in stamps:
                    self.assertTrue(value is None
                                    or STAMP_TEXT.fullmatch(value), key)
                elif key == "_actor":
                    self.assertIn(value, actors)
                else:
                    self.assertIn(value, closed[key], key)
            return {k: v for k, v in record.items()
                    if k not in uuids - {"page_id", "tenant_id"}
                    and k not in stamps}

        own = []
        for literal, text in seals:
            record = fixed(_record(text))
            if record["page_id"] == page:
                own.append((literal, record))
        self.assertEqual(sorted(own, key=json.dumps), sorted([
            ("page.stale_escalated", {"page_id": page, "cascade": "backup",
                                      "subject_kind": "escalation_task",
                                      "_actor": sweep}),
            ("page.delivery_attempted", {
                "page_id": page, "slot": "primary", "seat_ref": ONCALL,
                "wire": "fake", "outcome": "accepted", "try_no": 1,
                "_actor": ACTOR}),
            ("page.delivery_attempted", {
                "page_id": page, "slot": "backup", "seat_ref": BACKUP,
                "wire": "fake", "outcome": "accepted", "try_no": 1,
                "_actor": ACTOR}),
            (WORD, {"page_id": page, "outcome": "attempted",
                    "_actor": human})], key=json.dumps))
        for table, whole, varying in (
                ("page_deliveries", {
                    "tenant_id": A, "page_id": page,
                    "sealed_cascade": "backup", "roster_revision": revision,
                    "backup_slot": "backup", "phase": "manual_required",
                    "ack_minutes": 30, "ack_policy_version": 1},
                 {"escalated_at", "backup_deadline", "manual_required_at"}),
                ("page_manual_fallbacks", {
                    "tenant_id": A, "page_id": page, "actor_ref": SEAT,
                    "outcome": "attempted", "reached_ref": None},
                 {"action_id", "recorded_at"})):
            records = [_record(t) for t in rows[table]]
            self.assertEqual({frozenset(r) for r in records},
                             {frozenset(whole) | varying}, table)
            mine = [f for f in map(fixed, records) if f["page_id"] == page]
            self.assertEqual(mine, [whole], table)

    # ── W25 ────────────────────────────────────────────────────────────
    def test_w25_one_pages_REFUSAL_does_not_stop_the_others_ESCALATION(self):
        self._roster(WITH_BACKUP)
        pages = [_breach_page(self.conn, A)[0] for _ in range(2)]
        self.assertEqual(self._beat(FakeWire())["accepted"], 2)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.pages SET ack_deadline = now() - "
                        "interval '1 minute' WHERE tenant_id = %s "
                        "AND page_id = ANY(%s::uuid[])", (A, pages))
        sweep_pages(self.conn, tenant_id=A, window_at=AFTER_HOURS)
        with self.conn.cursor() as cur:
            # The refused page is the one the step meets first.
            cur.execute("SELECT page_id::text FROM spine.pages "
                        "WHERE tenant_id = %s AND page_id = ANY(%s::uuid[]) "
                        "ORDER BY stale_sealed_at, page_id", (A, pages))
            first, second = [p for (p,) in cur.fetchall()]
            cur.execute(
                "CREATE FUNCTION spine.pg2_w25_refuse() RETURNS trigger "
                "LANGUAGE plpgsql AS $$ BEGIN IF NEW.page_id = '" + first +
                "'::uuid THEN RAISE EXCEPTION 'W25 refuses this page'; "
                "END IF; RETURN NEW; END $$")
            cur.execute("CREATE TRIGGER pg2_w25 BEFORE INSERT ON "
                        "spine.page_deliveries FOR EACH ROW EXECUTE "
                        "FUNCTION spine.pg2_w25_refuse()")
        try:
            out = self._beat(FakeWire())
        finally:
            with self.conn.cursor() as cur:
                cur.execute("DROP TRIGGER pg2_w25 ON spine.page_deliveries")
                cur.execute("DROP FUNCTION spine.pg2_w25_refuse()")
        self.assertEqual((out["escalated"], out["failed"]),
                         (1, {"RaiseException": 1}))
        self.assertEqual(self._escalation(first), [])
        self.assertEqual(self._escalation(second)[0][2], "backup")
        self.assertEqual(self._beat(FakeWire())["escalated"], 1)
        self.assertEqual(self._escalation(first)[0][2], "backup")

    # ── W26 ────────────────────────────────────────────────────────────
    def test_w26_a_beat_WITHOUT_the_SMS_seam_says_what_it_MOVED(self):
        # Three beats through the worker's own organ call with no SMS
        # adapter, each handed to the worker's own beat log.
        self._roster(WITH_BACKUP)
        page, _ = self._overdue()
        moved = [{**GATE, "escalated": 1, "manual": 0, "failed": {}},
                 {**GATE, "escalated": 0, "manual": 1, "failed": {}}]
        for expected in moved:
            out = worker.beat(self.conn, tenant_id=A, adapter=None)
            self.assertEqual(out["page_delivery"], expected, out)
            with self.assertLogs(worker.log, "INFO") as logs:
                worker._log_beat(out)
            [line] = logs.output
            logged = json.loads(line.split("beat: ", 1)[1])
            self.assertEqual(logged["page_delivery"], expected, line)
            if expected["escalated"]:
                self._backdate_backup(page)
        self.assertIn(page, self._listed())
        out = worker.beat(self.conn, tenant_id=A, adapter=None)
        self.assertEqual(out["page_delivery"], GATE, out)
        # Another organ's report (`emergency_handoff`: a dict of zeros, not
        # empty) makes the worker log this beat anyway, so only page
        # delivery's absence from the line is asserted.
        with self.assertLogs(worker.log, "INFO") as logs:
            worker._log_beat(out)
        [line] = logs.output
        self.assertNotIn("page_delivery",
                         json.loads(line.split("beat: ", 1)[1]), line)

    # ── W27 ────────────────────────────────────────────────────────────
    def test_w27_a_page_with_NO_SINGLE_stale_seal_is_COUNTED_never_skipped(self):  # noqa: E501
        """A stale stamp with no seal staged: a state no production writer
        makes (each writer stages the seal in the stamp's own transaction),
        written here as the owner to witness the guard. The page's subject
        kind is not `emergency_handoff`, so neither of 0127's page guards
        applies to it."""
        self._roster(NO_BACKUP)
        page, _, _ = _breach_page(self.conn, A)
        self.assertEqual(self._beat(FakeWire())["accepted"], 1)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.pages SET ack_deadline = now() - "
                        "interval '1 minute', stale_sealed_at = now() "
                        "WHERE tenant_id = %s AND page_id = %s", (A, page))
            self.assertEqual(cur.rowcount, 1)
        self.assertEqual(self._seal("page.stale_escalated", "page_id", page),
                         [])
        counted = {"stale_seal_not_single": 1}
        for _ in range(2):
            wire = FakeWire()
            self.assertEqual(self._beat(wire), {**QUIET, "failed": counted})
            self.assertEqual(wire.sent, [])
            self.assertEqual(self._escalation(page), [])
            self.assertNotIn(page, self._listed())
        self.assertEqual(self._beat(None), {**GATE, "escalated": 0,
                                            "manual": 0, "failed": counted})

    # ── W28-W30: races, held open in W20b's form ───────────────────────
    def _held(self, act, **kwargs):
        """A second session whose transaction is already open when the
        product's own `act` runs on it, so the act's transaction is a
        savepoint and its row locks and rows stay uncommitted."""
        holder = psycopg.connect(db_util.DSN)
        self.addCleanup(holder.close)
        holder.execute("SELECT set_config('app.tenant_id', %s, false)", (A,))
        holder.commit()
        holder.execute("SELECT 1")
        act(holder, tenant_id=A, **kwargs)
        return holder

    def _contend(self, holder, post):
        """`post` runs in a thread; the holder commits once another backend
        waits on a lock in the record's locked read or its INSERT (read as
        the owner from `pg_stat_activity`), or after a bounded poll. Returns
        what the thread answered or raised, and whether the wait was seen:
        the caller asserts behaviour first and the wait last."""
        got, seen = {}, False

        def run():
            try:
                got["r"] = post()
            except BaseException as exc:  # asserted on below, never lost
                got["exc"] = exc

        thread = threading.Thread(target=run)
        thread.start()
        try:
            give_up = time.monotonic() + 15
            while not seen and time.monotonic() < give_up:
                with self.conn.cursor() as cur:
                    cur.execute(
                        "SELECT count(*) FROM pg_stat_activity "
                        "WHERE pid <> %s AND pid <> pg_backend_pid() "
                        "  AND wait_event_type = 'Lock' "
                        "  AND (query LIKE %s OR query LIKE %s OR "
                        "query LIKE %s OR query LIKE %s)",
                        (holder.info.backend_pid, "%FOR UPDATE OF d, p%",
                         "%INSERT INTO spine.page_manual_fallbacks%",
                         "%SELECT acked_at, stale_sealed_at FROM spine.pages%",
                         "%UPDATE spine.pages SET acked_at%"))
                    seen = cur.fetchone()[0] > 0
        finally:
            holder.commit()
            thread.join(15)
        self.assertFalse(thread.is_alive())
        return got, seen

    def _waiting_page(self):
        """A page in `manual_required` after its backup's deadline (W18's
        form)."""
        self._roster(WITH_BACKUP)
        page, card = self._overdue()
        self._beat(FakeWire())
        self._backdate_backup(page)
        self.assertEqual(self._beat(FakeWire()), {**QUIET, "manual": 1})
        return page, card

    def _records(self, page):
        with self.conn.cursor() as cur:
            cur.execute("SELECT actor_ref, outcome FROM "
                        "spine.page_manual_fallbacks WHERE tenant_id = %s "
                        "AND page_id = %s", (A, page))
            return cur.fetchall()

    # ── W28 ────────────────────────────────────────────────────────────
    def test_w28_two_RECORDS_racing_on_one_page_leave_ONE_record_and_the_loser_gets_409(self):  # noqa: E501
        # The first record is held uncommitted while a second, by another
        # seat, waits on the page's row lock. When the first commits, the
        # second's own read was taken before that record existed, so only
        # the one-record key can tell it the page is recorded. The route
        # maps `ManualFallbackRefused` and no other exception, so the 409
        # here is also the act's own refusal, never a key error let out.
        page, card = self._waiting_page()
        holder = self._held(page_delivery.record_manual_fallback,
                            page_id=page, actor_ref=SEAT,
                            outcome="attempted")
        self._login(OTHER_SEAT)
        try:
            got, seen = self._contend(holder, lambda: self.client.post(
                _fallback(page), json={"outcome": "attempted"}))
        finally:
            self._login(SEAT)
        self.assertIsNone(got.get("exc"), "the route let an exception out")
        self.assertEqual(
            (got["r"].status_code, got["r"].json()),
            (409, {"detail": oncall_roster.MANUAL_FALLBACK_NOT_WAITING}))
        self.assertEqual(self._records(page), [(SEAT, "attempted")])
        self.assertEqual(self._seal(WORD, "page_id", page), [
            (card, {"page_id": page, "outcome": "attempted",
                    "_actor": {"type": "human", "ref": SEAT}})])
        self.assertNotIn(page, self._listed())
        self.assertTrue(seen, "the second record never waited on a lock")

    # ── W29 ────────────────────────────────────────────────────────────
    def test_w29_an_ANSWER_racing_a_RECORD_wins_and_the_record_is_REFUSED(self):  # noqa: E501
        # The acknowledgement is held uncommitted while the record waits
        # on the page's row lock; the lock is what makes the record read
        # the page again, answered, once the acknowledgement commits.
        page, _ = self._waiting_page()
        holder = self._held(acknowledge_page, page_id=page,
                            actor_ref=OTHER_SEAT)
        got, seen = self._contend(holder, lambda: self.client.post(
            _fallback(page), json={"outcome": "attempted"}))
        self.assertIsNone(got.get("exc"), "the route let an exception out")
        self.assertEqual(
            (got["r"].status_code, got["r"].json()),
            (409, {"detail": oncall_roster.MANUAL_FALLBACK_NOT_WAITING}))
        self.assertEqual(self._records(page), [])
        self.assertEqual(self._seal(WORD, "page_id", page), [])
        with self.conn.cursor() as cur:
            cur.execute("SELECT acked_by FROM spine.pages WHERE "
                        "tenant_id = %s AND page_id = %s", (A, page))
            self.assertEqual(cur.fetchall(), [(OTHER_SEAT,)])
        self.assertNotIn(page, self._listed())
        self.assertTrue(seen, "the record never waited on a lock")

    # ── W30 ────────────────────────────────────────────────────────────
    def test_w30_an_ANSWER_between_a_pages_SELECTION_and_its_INTENT_sends_it_NOTHING(self):  # noqa: E501
        # The backup's first-try selection reads both pages unanswered;
        # the first send answers the other page through the console, so
        # only `_attempt`'s intent INSERT stands between that page and a
        # send. W19b's answer comes before the selection; this one after.
        test = self

        class AnsweringWire(FakeWire):
            """Answers, during its first send, the page that send is not
            for, as the named backup, through the console route."""

            answered = None

            def send(self, *, endpoint, body, client_ref):
                if not self.sent:
                    [other] = [p for p in pages if p not in body]
                    r = _ack_as(test.client, BACKUP, other)
                    self.answered = (other, r.status_code, r.json())
                return super().send(endpoint=endpoint, body=body,
                                    client_ref=client_ref)

        self._roster(WITH_BACKUP)
        pages = [_breach_page(self.conn, A)[0] for _ in range(2)]
        self.assertEqual(self._beat(FakeWire())["accepted"], 2)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.pages SET ack_deadline = now() - "
                        "interval '1 minute' WHERE tenant_id = %s "
                        "AND page_id = ANY(%s::uuid[])", (A, pages))
        sweep_pages(self.conn, tenant_id=A, window_at=AFTER_HOURS)
        self.assertEqual(self._beat(None), {**GATE, "escalated": 2,
                                            "manual": 0, "failed": {}})
        self.assertEqual([self._escalation(p)[0][2] for p in pages],
                         ["backup", "backup"])
        wire = AnsweringWire()
        out = self._beat(wire)
        [sent] = [p for p in pages if p in wire.sent[0][1]]
        [other] = [p for p in pages if p != sent]
        self.assertEqual(wire.answered, (other, 200, {
            "page_id": other, "acknowledged_by": BACKUP}))
        self.assertEqual(
            [s[:2] for s in wire.sent],
            [(EP_BACKUP, page_delivery.BACKUP_BODY.format(page_id=sent))],
            "an answered page's backup was sent")
        self.assertEqual(self._tries(other), [])
        self.assertEqual(out, {**QUIET, "sent": 1, "accepted": 1})
        quiet = FakeWire()
        self.assertEqual(self._beat(quiet), QUIET)
        self.assertEqual(quiet.sent, [])

    # ── W31-W33: write-time fences their own selections mask ──────────
    # The escalation and deadline steps select their pages first, then
    # write each page in its own transaction behind the same filters. Run
    # serially, the selection already leaves out every page the write's
    # fence would refuse, so only a second worker's step or an answer
    # arriving between the two shows the fence. Each witness holds that
    # order in W20b's form: a product act held uncommitted, a second act
    # waiting on a lock, polled by its backend pid.
    def _held_step(self, step):
        """`_held`, keeping what the held step answered."""
        kept = {}
        holder = self._held(lambda conn, **kw: kept.update(
            out=step(conn, **kw)))
        return holder, kept["out"]

    def _escalate_held(self, page):
        """The product's `_escalate_one` on `page`, held uncommitted."""
        def act(conn, tenant_id):
            with conn.cursor() as cur:
                return page_delivery._escalate_one(cur, tenant_id, page)
        return self._held_step(act)

    def _wait_then_commit(self, holder, step, between=None):
        """`step` runs on a fresh session in a thread. Once that session's
        backend waits on a lock, or after a 15-second poll of its pid as
        the owner (no sleep), `between` runs and then the holder commits.
        Returns what the thread answered or raised, and whether the wait
        was seen: the caller asserts behaviour first and the wait last."""
        # ponytail: `_race`'s 15-second bound; raise it if a slow host
        # ever misses a real wait.
        session = _session(A)
        self.addCleanup(session.close)
        pid, got, waited = session.info.backend_pid, {}, None

        def run():
            try:
                got["out"] = step(session, tenant_id=A)
            except BaseException as exc:  # asserted on below, never lost
                got["exc"] = exc

        thread = threading.Thread(target=run)
        thread.start()
        try:
            give_up = time.monotonic() + 15
            while waited != "Lock" and time.monotonic() < give_up:
                with self.conn.cursor() as cur:
                    cur.execute("SELECT wait_event_type FROM "
                                "pg_stat_activity WHERE pid = %s", (pid,))
                    [(waited,)] = cur.fetchall()
            if between is not None:
                between()
        finally:
            holder.commit()
            thread.join(15)
        self.assertFalse(thread.is_alive())
        return got, waited == "Lock"

    def _stamp_seen_by(self, conn, page):
        return conn.execute(
            "SELECT manual_required_at FROM spine.page_deliveries "
            "WHERE tenant_id = %s AND page_id = %s", (A, page)).fetchone()[0]

    def _two_stale(self, roster):
        """Two pages from the real sweep delivered to the primary in one
        beat, both deadlines moved into the past as the owner and one real
        sweep run (W30's setup); returned in `escalate_due`'s selection
        order, read from the database."""
        self._roster(roster)
        pages = [_breach_page(self.conn, A)[0] for _ in range(2)]
        self.assertEqual(self._beat(FakeWire())["accepted"], 2)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.pages SET ack_deadline = now() - "
                        "interval '1 minute' WHERE tenant_id = %s "
                        "AND page_id = ANY(%s::uuid[])", (A, pages))
        sweep_pages(self.conn, tenant_id=A, window_at=AFTER_HOURS)
        with self.conn.cursor() as cur:
            cur.execute("SELECT page_id::text FROM spine.pages "
                        "WHERE tenant_id = %s AND page_id = ANY(%s::uuid[]) "
                        "  AND stale_sealed_at IS NOT NULL "
                        "ORDER BY stale_sealed_at, page_id", (A, pages))
            ordered = [p for (p,) in cur.fetchall()]
        self.assertEqual(sorted(ordered), sorted(pages))
        return ordered

    def _by_backup_deadline(self, pages, due_only):
        """`pages` in `expire_backups`'s selection order, read as the
        owner; with `due_only`, only those whose backup deadline passed."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT page_id::text FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = ANY(%s::uuid[]) "
                "  AND (NOT %s OR backup_deadline < now()) "
                "ORDER BY backup_deadline, page_id", (A, pages, due_only))
            return [p for (p,) in cur.fetchall()]

    # ── W31 ────────────────────────────────────────────────────────────
    def test_w31_two_DEADLINE_steps_racing_on_one_page_move_it_ONCE_and_keep_its_STAMP(self):  # noqa: E501
        # Two workers' deadline steps on one page: the first holds its
        # move uncommitted; the second, started after it, waits on a lock.
        # Once the first commits, the page is still past its deadline and
        # unanswered, so the second's UPDATE is refused only by its phase
        # fence; without it the page moves again under a later stamp.
        self._roster(WITH_BACKUP)
        page, _ = self._overdue()
        self._beat(FakeWire())
        self.assertEqual([r[2] for r in self._escalation(page)], ["backup"])
        self._backdate_backup(page)
        holder, held = self._held_step(page_delivery.expire_backups)
        self.assertEqual(held, {**QUIET, "manual": 1})
        stamp = self._stamp_seen_by(holder, page)  # its own, uncommitted
        self.assertIsNotNone(stamp)
        got, seen = self._wait_then_commit(holder,
                                           page_delivery.expire_backups)
        self.assertNotIn("exc", got)
        self.assertEqual([(r[2], r[5]) for r in self._escalation(page)],
                         [("manual_required", stamp)],
                         "the page was moved again")
        self.assertEqual(self._listed().count(page), 1)
        self.assertEqual(got["out"], QUIET)
        self.assertTrue(seen, "the second deadline step never waited")

    # ── W32 ────────────────────────────────────────────────────────────
    def test_w32_an_ANSWER_between_the_deadline_steps_SELECTION_and_its_UPDATE_moves_NOTHING(self):  # noqa: E501
        # The second deadline step's selection reads two pages due and
        # unanswered; its UPDATE of the first waits on a lock while the
        # first step holds that page's move, and meanwhile an operator
        # answers the other. In the other's own transaction the page is
        # in `backup` and past its deadline, so only the UPDATE's answer
        # fence keeps that answered page out of `manual_required`.
        pages = self._two_stale(WITH_BACKUP)
        self.assertEqual(self._beat(None), {**GATE, "escalated": 2,
                                            "manual": 0, "failed": {}})
        first, other = self._by_backup_deadline(pages, due_only=False)
        self._backdate_backup(first)
        holder, held = self._held_step(page_delivery.expire_backups)
        self.assertEqual(held, {**QUIET, "manual": 1})
        stamp = self._stamp_seen_by(holder, first)
        self.assertIsNotNone(stamp)
        self._backdate_backup(other)
        self.assertEqual(self._by_backup_deadline(pages, due_only=True),
                         [first, other])
        got, seen = self._wait_then_commit(
            holder, page_delivery.expire_backups,
            between=lambda: acknowledge_page(
                self.conn, tenant_id=A, page_id=other,
                actor_ref=OTHER_SEAT))
        self.assertNotIn("exc", got)
        self.assertEqual([(r[2], r[5]) for r in self._escalation(other)],
                         [("backup", None)], "an answered page was moved")
        self.assertNotIn(other, self._listed())
        self.assertEqual([(r[2], r[5]) for r in self._escalation(first)],
                         [("manual_required", stamp)],
                         "the held page was moved again")
        self.assertEqual(got["out"], QUIET)
        self.assertTrue(seen, "the second deadline step never waited")

    # ── W33 ────────────────────────────────────────────────────────────
    def test_w33_an_ANSWER_between_the_escalations_SELECTION_and_its_INSERT_escalates_NOTHING(self):  # noqa: E501
        # `escalate_due` selects two stale pages; its INSERT for the first
        # waits on a lock while another worker holds that page's
        # escalation INSERT uncommitted, and meanwhile an operator answers
        # the other. In the other's own transaction nothing else refuses
        # it, so only the INSERT's answer fence keeps that answered page
        # from an escalation row.
        # (a) both sealed `backup`, the backup named.
        first, other = self._two_stale(WITH_BACKUP)
        self.assertEqual([self._stale_cascade(p) for p in (first, other)],
                         ["backup", "backup"])
        holder, held = self._escalate_held(first)
        self.assertEqual(held, "escalated")
        got, seen = self._wait_then_commit(
            holder, page_delivery.escalate_due,
            between=lambda: acknowledge_page(
                self.conn, tenant_id=A, page_id=other,
                actor_ref=OTHER_SEAT))
        self.assertNotIn("exc", got)
        self.assertEqual(self._escalation(other), [],
                         "an answered page was escalated")
        self.assertEqual([r[2] for r in self._escalation(first)], ["backup"])
        self.assertEqual(got["out"], QUIET)
        wire = FakeWire()
        self.assertEqual(self._beat(wire), {**QUIET, "sent": 1,
                                            "accepted": 1})
        [(attempt, *_)] = self._tries(first)
        self.assertEqual(wire.sent, [(EP_BACKUP, page_delivery.BACKUP_BODY
                                      .format(page_id=first), attempt)])
        self.assertEqual(self._tries(other), [])
        self.assertTrue(seen, "escalate_due never waited on a lock")
        acknowledge_page(self.conn, tenant_id=A, page_id=first,
                         actor_ref="pg2-desk")
        # (b) both sealed `none_configured`.
        first, other = self._two_stale(NO_BACKUP)
        self.assertEqual([self._stale_cascade(p) for p in (first, other)],
                         ["none_configured", "none_configured"])
        holder, held = self._escalate_held(first)
        self.assertEqual(held, "manual")
        got, seen = self._wait_then_commit(
            holder, page_delivery.escalate_due,
            between=lambda: acknowledge_page(
                self.conn, tenant_id=A, page_id=other,
                actor_ref=OTHER_SEAT))
        self.assertNotIn("exc", got)
        self.assertEqual(self._escalation(other), [],
                         "an answered page was escalated")
        self.assertEqual([r[2] for r in self._escalation(first)],
                         ["manual_required"])
        self.assertEqual(got["out"], QUIET)
        self.assertTrue(seen, "escalate_due never waited on a lock")

    # ── W34: the one-try arbiter its delivery selections mask ──────────
    # `_attempt`'s intent INSERT carries the one-try arbiter
    # (page_delivery.py:538) on every delivery path, the backup's first try
    # and its re-send among them. Each selection leaves out a page that
    # already has the try it would write (the backup's first try:
    # page_delivery.py:481-483), so in a serial run the arbiter never meets
    # a conflicting row; a second worker's pass whose selection ran before
    # the first pass's intent committed does (page_delivery.py:24-27).
    # ── W34 ────────────────────────────────────────────────────────────
    def test_w34_two_delivery_PASSES_racing_on_the_BACKUPS_first_try_page_it_ONCE_and_the_loser_is_QUIET(self):  # noqa: E501
        # Two delivery passes on one page in `backup` with no backup try.
        # The first holds its intent, its send and its result uncommitted,
        # a wider window than the product's own, whose intent commits
        # before its send (page_delivery.py:528-543). The second, on a
        # fresh session, still selects the page, so its intent INSERT
        # meets the held row on the one-try key and waits. Once the first
        # commits the page is still unanswered, so only the arbiter's DO
        # NOTHING keeps the second pass quiet: it sends nothing, raises
        # nothing and seals nothing.
        self._roster(WITH_BACKUP)
        page, _ = self._overdue()
        self.assertEqual(self._beat(None), {**GATE, "escalated": 1,
                                            "manual": 0, "failed": {}})
        self.assertEqual(self._escalation(page)[0][2], "backup")
        self.assertEqual(self._tries(page), [])
        first, second = FakeWire(), FakeWire()
        holder, held = self._held_step(
            lambda conn, tenant_id: page_delivery.deliver_due(
                conn, tenant_id=tenant_id, wire=first))
        self.assertEqual(held, {**QUIET, "sent": 1, "accepted": 1})
        self.assertEqual(
            [s[:2] for s in first.sent],
            [(EP_BACKUP, page_delivery.BACKUP_BODY.format(page_id=page))])
        got, seen = self._wait_then_commit(
            holder, lambda conn, tenant_id: page_delivery.deliver_due(
                conn, tenant_id=tenant_id, wire=second))
        self.assertNotIn("exc", got)
        self.assertEqual(got["out"], QUIET)
        self.assertEqual(second.sent, [], "a second backup message was sent")
        [(attempt, try_no, state, client_ref, _)] = self._tries(page)
        self.assertEqual((try_no, state, client_ref),
                         (1, "accepted", first.sent[0][2]))
        seals = [s for _, s in self._seal("page.delivery_attempted",
                                          "page_id", page)
                 if s["slot"] == "backup"]
        self.assertEqual(
            [(s["attempt_id"], s["outcome"], s["try_no"]) for s in seals],
            [(attempt, "accepted", 1)])
        self.assertEqual(self._escalation(page)[0][2], "backup")
        self.assertTrue(
            seen, "the second delivery pass never waited on the one-try key")

    # ── W35: the one-try arbiter with the conflicting try in each state ──
    # W34's holder keeps its result uncommitted, so the conflicting try is
    # already `accepted` when the losing pass's arbiter decides. The
    # product's own intent commits before its send
    # (page_delivery.py:528-543), so a losing pass can decide against a try
    # still `submitting`, and the arbiter (page_delivery.py:538) could be
    # changed on the conflicting row's state, slot or try. W35a-f hold one
    # point each: the state on the backup's try 1 (a, b, c; W34 holds
    # `accepted`) and `submitting` on the backup's try 2 (d) and on the
    # primary's two tries (e, f). Each holder keeps its intent uncommitted
    # until the second pass's wait is seen, so the arbiter decides against
    # the row as committed: in a crash leg `submitting`, the state the
    # product's window leaves at that point. No leg holds a second INSERT
    # that arrives after the commit without waiting; by reading that is the
    # same decision on the same committed row, and it is not measured.
    # ponytail: one column at a time; a change keyed on two at once
    # (`state = 'unknown' AND slot = 'primary'`) is not witnessed. The full
    # 16-point table (state by slot by try) is the upgrade.
    def _backup_due(self):
        """A page the wireless beat escalated, with no backup try yet."""
        self._roster(WITH_BACKUP)
        page, _ = self._overdue()
        self.assertEqual(self._beat(None), {**GATE, "escalated": 1,
                                            "manual": 0, "failed": {}})
        self.assertEqual(self._tries(page), [])
        return page

    def _lose_the_one_try(self, page, slot, try_no, wire, held, state):
        """`wire`'s pass holds `try_no` of `slot` uncommitted, answering
        `held` (None if its wire crashes) and leaving the row in `state`;
        a second pass meets that row on the one-try key and stays quiet."""
        before = [(1, "unknown")] if try_no == 2 else []
        tried = self._tries(page, slot)
        self.assertEqual([t[1:3] for t in tried], before)

        def first(conn, tenant_id):
            if not wire.crash:
                return page_delivery.deliver_due(conn, tenant_id=tenant_id,
                                                 wire=wire)
            with self.assertRaises(Crash):
                page_delivery.deliver_due(conn, tenant_id=tenant_id,
                                          wire=wire)

        holder, answer = self._held_step(first)
        self.assertEqual(answer, held)
        endpoint, body = ((EP_BACKUP, page_delivery.BACKUP_BODY)
                          if slot == "backup"
                          else (EP, page_delivery.PAGE_BODY))
        self.assertEqual([s[:2] for s in wire.sent],
                         [(endpoint, body.format(page_id=page))])
        second = FakeWire()
        got, seen = self._wait_then_commit(
            holder, lambda conn, tenant_id: page_delivery.deliver_due(
                conn, tenant_id=tenant_id, wire=second))
        try:
            self.assertNotIn("exc", got)
            self.assertEqual(got["out"], QUIET, "the losing pass sent to "
                             f"{[s[0] for s in second.sent]}")
            self.assertEqual(second.sent, [],
                             "a second message was sent for this try")
            rows = self._tries(page, slot)
            expected = before + [(try_no, state)]
            self.assertEqual([r[1:3] for r in rows], expected)
            self.assertEqual(rows[-1][3], wire.sent[0][2])
            self.assertEqual(wire.sent[0][2],
                             tried[0][0] if tried else rows[-1][0])
            self.assertEqual(
                sorted((s["try_no"], s["outcome"]) for _, s in self._seal(
                    "page.delivery_attempted", "page_id", page)
                    if s["slot"] == slot),
                [e for e in expected if e[1] != "submitting"])
            if slot == "backup":
                self.assertEqual(self._escalation(page)[0][2], "backup")
            self.assertTrue(
                seen, "the second delivery pass never waited on a lock")
        finally:
            if state == "submitting":
                self._first_worker_settles(page, slot, try_no)

    def _first_worker_settles(self, page, slot, try_no):
        # The first worker's own result, arriving late. Left `submitting`,
        # a later test's step 5 would declare this try past its lease
        # (page_delivery.py:428-430, whose selection names no page) and
        # break that test's exact count at a time set by the host's speed.
        with self.conn.cursor() as cur:
            cur.execute("SELECT attempt_id::text, lease_token "
                        "FROM spine.page_delivery_attempts WHERE "
                        "tenant_id = %s AND page_id = %s AND slot = %s "
                        "AND try_no = %s", (A, page, slot, try_no))
            [(attempt, token)] = cur.fetchall()
        self.assertIsNotNone(page_delivery._settle(
            self.conn, tenant_id=A, attempt_id=attempt, lease_token=token,
            outcome="accepted", provider_ref=f"SM-{attempt[:8]}"),
            "the losing pass took the first worker's lease")

    def test_w35a_a_LOSING_pass_is_QUIET_while_the_BACKUPS_first_try_is_IN_FLIGHT(self):  # noqa: E501
        self._lose_the_one_try(self._backup_due(), "backup", 1,
                               FakeWire(crash=True), None, "submitting")

    def test_w35b_a_LOSING_pass_is_QUIET_when_the_BACKUPS_first_try_went_UNKNOWN(self):  # noqa: E501
        self._lose_the_one_try(self._backup_due(), "backup", 1,
                               FakeWire(ambiguous=True),
                               {**QUIET, "sent": 1, "unknown": 1}, "unknown")

    def test_w35c_a_LOSING_pass_is_QUIET_when_the_BACKUPS_first_try_was_REFUSED(self):  # noqa: E501
        self._lose_the_one_try(self._backup_due(), "backup", 1,
                               FakeWire(refuse={EP_BACKUP}),
                               {**QUIET, "sent": 1, "refused": 1}, "refused")

    def test_w35d_a_LOSING_pass_is_QUIET_while_the_BACKUPS_try_2_is_IN_FLIGHT(self):  # noqa: E501
        page = self._backup_due()
        self.assertEqual(self._beat(FakeWire(ambiguous=True))["unknown"], 1)
        self._lose_the_one_try(page, "backup", 2, FakeWire(crash=True), None,
                               "submitting")

    def test_w35e_a_LOSING_pass_is_QUIET_while_the_PRIMARYS_first_try_is_IN_FLIGHT(self):  # noqa: E501
        self._roster(WITH_BACKUP)
        page, _, _ = _breach_page(self.conn, A)
        self._lose_the_one_try(page, "primary", 1, FakeWire(crash=True), None,
                               "submitting")

    def test_w35f_a_LOSING_pass_is_QUIET_while_the_PRIMARYS_try_2_is_IN_FLIGHT(self):  # noqa: E501
        self._roster(WITH_BACKUP)
        page, _, _ = _breach_page(self.conn, A)
        self.assertEqual(self._beat(FakeWire(ambiguous=True))["unknown"], 1)
        self._lose_the_one_try(page, "primary", 2, FakeWire(crash=True), None,
                               "submitting")

    # ── W36: a primary try left undecided, across the backup's phase ────
    # The re-send step's selection and `touched` decide when a page whose
    # primary try went `unknown` reaches the backup's first try
    # (page_delivery.py:454-456, :460-462, :488-490). W36a and W36b drive
    # one through the product's own beats: one send per page per pass, the
    # primary's try 2 before the backup's try 1, the backup paged once.
    # W36c and W36d hold the backup and primary selection filters on a
    # page that beat without a wire. The intent has its own phase fence;
    # W38 and W39 exercise the concurrent admission order.
    def _swept_past_the_deadline(self, page):
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.pages SET ack_deadline = now() - "
                        "interval '1 minute' WHERE tenant_id = %s "
                        "AND page_id = %s", (A, page))
        sweep_pages(self.conn, tenant_id=A, window_at=AFTER_HOURS)
        self.assertEqual(self._stale_cascade(page), "backup")

    def _one_pass(self, answer, sends, why):
        """One beat: what it sent by endpoint and body, then its answer.
        Returns each send's `client_ref`."""
        wire = FakeWire()
        out = self._beat(wire)
        self.assertEqual([s[:2] for s in wire.sent], sends, why)
        out.pop("late_seconds", None)  # the late round's, by the real clock
        self.assertEqual(out, answer)
        return [s[2] for s in wire.sent]

    def _try_2_then_the_backup(self, page, first, moved):
        """The primary's try 2 alone, then the backup's try 1 alone, then
        quiet, with the rows and the seals that say so."""
        self.assertEqual(self._one_pass(
            {**QUIET, **moved, "sent": 1, "accepted": 1},
            [(EP, page_delivery.PAGE_BODY.format(page_id=page))],
            "one send per page per pass: the primary's try 2 goes alone"),
            [first])
        self.assertEqual(self._tries(page), [])
        self.assertEqual(self._escalation(page)[0][2], "backup")
        sent = self._one_pass(
            {**QUIET, "sent": 1, "accepted": 1},
            [(EP_BACKUP, page_delivery.BACKUP_BODY.format(page_id=page))],
            "the backup was never paged for this page")
        [(backup, *_)] = self._tries(page)
        self.assertEqual(sent, [backup])
        self._one_pass(QUIET, [], "a quiet beat sent")
        self.assertEqual([t[1:3] for t in self._tries(page, "primary")],
                         [(1, "unknown"), (2, "accepted")])
        self.assertEqual([t[1:3] for t in self._tries(page)],
                         [(1, "accepted")])
        self.assertEqual(
            sorted((s["slot"], s["try_no"], s["outcome"]) for _, s in
                   self._seal("page.delivery_attempted", "page_id", page)),
            [("backup", 1, "accepted"), ("primary", 1, "unknown"),
             ("primary", 2, "accepted")])

    def test_w36a_a_primary_send_left_UNKNOWN_reaches_the_BACKUP_one_send_per_PASS(self):  # noqa: E501
        self._roster(WITH_BACKUP)
        page, _, _ = _breach_page(self.conn, A)
        lost = FakeWire(ambiguous=True)
        self.assertEqual(self._beat(lost), {**QUIET, "sent": 1, "unknown": 1})
        self.assertEqual([s[0] for s in lost.sent], [EP])
        [(first, *_)] = self._tries(page, "primary")
        self._swept_past_the_deadline(page)
        self._try_2_then_the_backup(page, first, {"escalated": 1})
        self._one_pass(QUIET, [], "a quiet beat sent")
        self._backdate_backup(page)
        self._one_pass({**QUIET, "manual": 1}, [],
                       "the backup's deadline sent a message")
        self.assertEqual(self._escalation(page)[0][2], "manual_required")
        self.assertIn(page, self._listed())

    def test_w36b_a_primary_send_that_CRASHED_reaches_the_BACKUP_one_send_per_PASS(self):  # noqa: E501
        self._roster(WITH_BACKUP)
        page, _, _ = _breach_page(self.conn, A)
        dying = FakeWire(crash=True)
        with self.assertRaises(Crash):
            self._beat(dying)
        self.assertEqual([s[0] for s in dying.sent], [EP])
        [(first, _, state, *_)] = self._tries(page, "primary")
        self.assertEqual(state, "submitting")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.page_delivery_attempts SET "
                        "lease_until = now() - interval '1 second' "
                        "WHERE tenant_id = %s AND attempt_id = %s",
                        (A, first))
        self._swept_past_the_deadline(page)
        self._one_pass({**QUIET, "escalated": 1, "unknown": 1}, [],
                       "one send per page per pass: a page goes unsent in "
                       "the pass that declared its try")
        self._try_2_then_the_backup(page, first, {})

    def test_w36c_a_page_WIRELESS_beats_moved_to_MANUAL_still_pages_the_BACKUP(self):  # noqa: E501
        page = self._backup_due()
        [(cascade, revision, phase, _, deadline, _, _, _)] = self._escalation(page)
        self.assertEqual((cascade, phase), ("backup", "backup"))
        self._backdate_backup(page)
        self.assertEqual(self._beat(None), {**GATE, "escalated": 0,
                                            "manual": 1, "failed": {}})
        self.assertIn(page, self._listed(), "manual work was lost")
        self.assertEqual(self._escalation(page)[0][4],
                         deadline - timedelta(hours=2))
        self._one_pass({**QUIET, "sent": 1, "accepted": 1},
                       [(EP_BACKUP, page_delivery.BACKUP_BODY.format(
                           page_id=page))],
                       "the late adapter did not deliver the bound backup")
        self.assertEqual([t[1:3] for t in self._tries(page)], [(1, "accepted")])
        self.assertEqual(self._tries(page)[0][4], revision)
        self.assertIn(page, self._listed(),
                      "a late backup erased the unrecorded manual obligation")
        self.assertIsNotNone(self._dispatch_manual_at(page))
        self._one_pass(QUIET, [], "a late backup was sent twice")

    def test_w36d_a_page_whose_FIRST_try_went_to_the_BACKUP_pages_the_PRIMARY_once_beside_them(self):  # noqa: E501
        # Until #502 was decided on 26 November 2026 this test held the
        # opposite: the primary, never tried while the campus had no wire,
        # was not paged once the backup was.
        self._roster(WITH_BACKUP)
        page, _, _ = _breach_page(self.conn, A)
        self._swept_past_the_deadline(page)
        self.assertEqual(self._beat(None), {**GATE, "escalated": 1,
                                            "manual": 0, "failed": {}})
        self._one_pass(
            {**QUIET, "sent": 2, "accepted": 2},
            [(EP_BACKUP, page_delivery.BACKUP_BODY.format(page_id=page)),
             (EP, page_delivery.PAGE_BODY.format(page_id=page))],
            "the backup's first try, then the primary's beside it")
        self._one_pass(QUIET, [], "somebody was paged twice")
        self.assertEqual([t[1:3] for t in self._tries(page, "primary")],
                         [(1, "accepted")])

    def test_w37_a_BACKUP_FIRST_TRY_is_HELD_by_the_CAMPUS_SWITCH_until_lift(self):
        self._roster(WITH_BACKUP)
        page, _ = self._overdue()
        set_freeze(self.conn, actor_ref=SEAT, reason="pg2 held backup witness",
                   frozen=True, tenant_id=A)
        self.addCleanup(Delivery._lift, self, A)
        held = FakeWire()
        out = self._beat(held)
        self.assertEqual(held.sent, [])
        self.assertEqual(out, {**QUIET, "escalated": 1,
                               "frozen": "campus", "held": 1})
        self.assertEqual(self._tries(page), [])
        set_freeze(self.conn, actor_ref=SEAT, reason="pg2 lift backup witness",
                   frozen=False, tenant_id=A)
        released = FakeWire()
        self.assertEqual(self._beat(released),
                         {**QUIET, "sent": 1, "accepted": 1})
        self.assertEqual([e for e, _, _ in released.sent], [EP_BACKUP])

    def test_w37b_FREEZE_across_BACKUP_deadline_keeps_manual_and_bound_send(self):
        revision = self._roster(WITH_BACKUP)
        page, _ = self._overdue()
        set_freeze(self.conn, actor_ref=SEAT, reason="pg2 deadline hold",
                   frozen=True, tenant_id=A)
        self.addCleanup(Delivery._lift, self, A)
        held = FakeWire()
        self.assertEqual(self._beat(held),
                         {**QUIET, "escalated": 1,
                          "frozen": "campus", "held": 1})
        self.assertEqual(held.sent, [])
        self.assertEqual(self._tries(page), [])
        [(cascade, bound, phase, _, _, _, _, _)] = self._escalation(page)
        self.assertEqual((cascade, bound, phase),
                         ("backup", revision, "backup"))
        self._backdate_backup(page)
        deadline = self._escalation(page)[0][4]
        self.assertEqual(self._beat(held),
                         {**QUIET, "manual": 1,
                          "frozen": "campus", "held": 1})
        self.assertEqual(held.sent, [])
        self.assertEqual(self._tries(page), [])
        self.assertIn(page, self._listed())
        self.assertIsNotNone(self._dispatch_manual_at(page))
        manual_at = self._escalation(page)[0][5]
        self.assertIsNotNone(manual_at)
        recorded = self.client.post(_fallback(page),
                                    json={"outcome": "attempted"})
        self.assertEqual(recorded.status_code, 200, recorded.text)
        self.assertEqual(self._records(page), [(SEAT, "attempted")])
        self.assertNotIn(page, self._listed())
        self.assertIsNone(self._dispatch_manual_at(page))
        with self.conn.cursor() as cur:
            cur.execute("SELECT acked_at FROM spine.pages WHERE tenant_id = %s "
                        "AND page_id = %s", (A, page))
            self.assertIsNone(cur.fetchone()[0])
        set_freeze(self.conn, actor_ref=SEAT, reason="pg2 deadline lift",
                   frozen=False, tenant_id=A)
        released = FakeWire()
        self.assertEqual(self._beat(released),
                         {**QUIET, "sent": 1, "accepted": 1})
        self.assertEqual([e for e, _, _ in released.sent], [EP_BACKUP])
        self.assertEqual([t[1:3] for t in self._tries(page)], [(1, "accepted")])
        self.assertEqual(self._records(page), [(SEAT, "attempted")])
        self.assertEqual(self._escalation(page)[0][2], "manual_required")
        self.assertEqual((self._escalation(page)[0][4],
                          self._escalation(page)[0][5]),
                         (deadline, manual_at),
                         "late backup moved the human deadline or stamp")
        self.assertEqual(len(self._seal(WORD, "page_id", page)), 1)
        [sent] = [payload for _, payload in self._seal(
            "page.delivery_attempted", "page_id", page)
            if payload["slot"] == "backup"]
        self.assertEqual((sent["slot"], sent["try_no"], sent["outcome"]),
                         ("backup", 1, "accepted"))
        self.assertIsNone(self._dispatch_manual_at(page))
        self.assertEqual(self._beat(FakeWire()), QUIET)

    def test_w37c_ACK_during_FREEZE_suppresses_late_BACKUP_admission(self):
        self._roster(WITH_BACKUP)
        page, _ = self._overdue()
        set_freeze(self.conn, actor_ref=SEAT, reason="pg2 ack hold",
                   frozen=True, tenant_id=A)
        self.addCleanup(Delivery._lift, self, A)
        self.assertEqual(self._beat(FakeWire())["held"], 1)
        self._backdate_backup(page)
        self.assertEqual(self._beat(FakeWire())["manual"], 1)
        acknowledge_page(self.conn, tenant_id=A, page_id=page,
                         actor_ref=SEAT)
        set_freeze(self.conn, actor_ref=SEAT, reason="pg2 ack lift",
                   frozen=False, tenant_id=A)
        wire = FakeWire()
        self.assertEqual(self._beat(wire), QUIET)
        self.assertEqual(wire.sent, [])
        self.assertEqual(self._tries(page), [])

    def test_w37d_UNKNOWN_backup_try_survives_manual_once_only(self):
        self._roster(WITH_BACKUP)
        page, _ = self._overdue()
        self.assertEqual(self._beat(FakeWire(ambiguous=True)),
                         {**QUIET, "escalated": 1,
                          "sent": 1, "unknown": 1})
        [(first, try_no, state, _, _)] = self._tries(page)
        self.assertEqual((try_no, state), (1, "unknown"))
        set_freeze(self.conn, actor_ref=SEAT, reason="pg2 retry hold",
                   frozen=True, tenant_id=A)
        self.addCleanup(Delivery._lift, self, A)
        self._backdate_backup(page)
        held = FakeWire()
        self.assertEqual(self._beat(held),
                         {**QUIET, "manual": 1,
                          "frozen": "campus", "held": 1})
        self.assertEqual(held.sent, [])
        self.assertEqual([t[1:3] for t in self._tries(page)],
                         [(1, "unknown")])
        set_freeze(self.conn, actor_ref=SEAT, reason="pg2 retry lift",
                   frozen=False, tenant_id=A)
        wire = FakeWire()
        self.assertEqual(self._beat(wire),
                         {**QUIET, "sent": 1, "accepted": 1})
        self.assertEqual([c for _, _, c in wire.sent], [first])
        self.assertEqual([t[1:3] for t in self._tries(page)],
                         [(1, "unknown"), (2, "accepted")])
        self.assertIn(page, self._listed())
        self.assertEqual(self._beat(FakeWire()), QUIET)

    def test_w37e_finished_backup_try_one_has_no_late_extra_try(self):
        for outcome, wire in (("accepted", FakeWire()),
                              ("refused", FakeWire(refuse={EP_BACKUP}))):
            with self.subTest(outcome=outcome):
                self._roster(WITH_BACKUP)
                page, _ = self._overdue()
                self.assertEqual(self._beat(wire)[outcome], 1)
                self._backdate_backup(page)
                later = FakeWire()
                self.assertEqual(self._beat(later), {**QUIET, "manual": 1})
                self.assertEqual(later.sent, [])
                self.assertEqual([t[1:3] for t in self._tries(page)],
                                 [(1, outcome)])

    def test_w37f_REACHED_manual_claim_is_not_ACK_or_backup_cancellation(self):
        page = self._backup_due()
        self._backdate_backup(page)
        self.assertEqual(self._beat(None)["manual"], 1)
        recorded = self.client.post(
            _fallback(page),
            json={"outcome": "reached", "reached_ref": "fictional-desk-2026"})
        self.assertEqual(recorded.status_code, 200, recorded.text)
        self.assertEqual(self._records(page), [(SEAT, "reached")])
        self.assertIsNone(self._dispatch_manual_at(page))
        with self.conn.cursor() as cur:
            cur.execute("SELECT acked_at FROM spine.pages WHERE tenant_id = %s "
                        "AND page_id = %s", (A, page))
            self.assertIsNone(cur.fetchone()[0])
        wire = FakeWire()
        self.assertEqual(self._beat(wire),
                         {**QUIET, "sent": 1, "accepted": 1})
        self.assertEqual([e for e, _, _ in wire.sent], [EP_BACKUP])
        self.assertEqual([t[1:3] for t in self._tries(page)], [(1, "accepted")])
        self.assertEqual(self._records(page), [(SEAT, "reached")])

    def test_w38_BACKUP_INTENT_waits_for_a_concurrent_MANUAL_TRANSITION(self):
        self._roster(WITH_BACKUP)
        page, _ = self._overdue()
        self.assertEqual(self._beat(None)["escalated"], 1)
        self._backdate_backup(page)
        holder, moved = self._held_step(page_delivery.expire_backups)
        self.assertEqual(moved, {**QUIET, "manual": 1})
        self.assertIsNotNone(self._stamp_seen_by(holder, page))
        wire = FakeWire()
        got, waited = self._wait_then_commit(
            holder, lambda conn, tenant_id: page_delivery.deliver_due(
                conn, tenant_id=tenant_id, wire=wire))
        self.assertTrue(waited, "backup admission did not wait for the phase")
        self.assertNotIn("exc", got)
        self.assertEqual(got["out"], {**QUIET, "sent": 1, "accepted": 1})
        self.assertEqual([e for e, _, _ in wire.sent], [EP_BACKUP])
        self.assertEqual([t[1:3] for t in self._tries(page)], [(1, "accepted")])
        self.assertEqual(self._escalation(page)[0][2], "manual_required")

    def test_w38b_BACKUP_INTENT_commits_before_MANUAL_transition(self):
        self._roster(WITH_BACKUP)
        page, _ = self._overdue()
        self.assertEqual(self._beat(None)["escalated"], 1)
        self._backdate_backup(page)
        other = _session(A)
        self.addCleanup(other.close)

        def expire_in_flight():
            self.assertEqual(page_delivery.expire_backups(other, tenant_id=A),
                             {**QUIET, "manual": 1})
        wire = ThrowingWire(expire_in_flight)
        self.assertEqual(page_delivery.deliver_due(
            self.conn, tenant_id=A, wire=wire),
            {**QUIET, "sent": 1, "accepted": 1})
        self.assertEqual([e for e, _, _ in wire.sent], [EP_BACKUP])
        self.assertEqual([t[1:3] for t in self._tries(page)], [(1, "accepted")])
        self.assertEqual(self._escalation(page)[0][2], "manual_required")
        self.assertEqual(self._beat(FakeWire()), QUIET)

    def test_w39_PRIMARY_FIRST_INTENT_waits_for_concurrent_ESCALATION(self):
        self._roster(WITH_BACKUP)
        page, _, _ = _breach_page(self.conn, A)
        self._swept_past_the_deadline(page)
        holder, moved = self._escalate_held(page)
        self.assertEqual(moved, "escalated")
        wire = FakeWire()
        got, waited = self._wait_then_commit(
            holder, lambda conn, tenant_id: page_delivery.deliver_due(
                conn, tenant_id=tenant_id, wire=wire))
        self.assertTrue(waited, "primary admission did not wait for escalation")
        self.assertNotIn("exc", got)
        # The intent finds the page bound to the backup by then. It was
        # refused until #502 was decided on 26 November 2026; the primary was
        # never tried, so it stands beside the backup's, which is next.
        self.assertEqual(got["out"], {**QUIET, "sent": 1, "accepted": 1})
        self.assertEqual([e for e, _, _ in wire.sent], [EP])
        self.assertEqual(self._escalation(page)[0][2], "backup")
        self._one_pass({**QUIET, "sent": 1, "accepted": 1},
                       [(EP_BACKUP, page_delivery.BACKUP_BODY.format(
                           page_id=page))], "the backup's first try")
        self._one_pass(QUIET, [], "somebody was paged twice")

    def test_w40_MISSED_BEAT_shows_and_records_manual_due_at_its_deadline(self):
        self._roster(WITH_BACKUP)
        page, _ = self._overdue()
        self.assertEqual(self._beat(None)["escalated"], 1)
        self._backdate_backup(page)
        [(_, _, phase, _, deadline, manual_at, _, _)] = self._escalation(page)
        self.assertEqual((phase, manual_at), ("backup", None),
                         "the test must read an overdue row before any beat")
        dispatch_at = self._dispatch_manual_at(page)
        self.assertIsNotNone(dispatch_at)
        self.assertEqual(datetime.fromisoformat(dispatch_at), deadline)
        listing = self.client.get(MANUAL)
        self.assertEqual(listing.status_code, 200, listing.text)
        [owed] = [p for p in listing.json()["pages"] if p["page_id"] == page]
        listed_at = owed["manual_required_at"]
        self.assertIsNotNone(listed_at)
        self.assertEqual(datetime.fromisoformat(listed_at), deadline)
        self.assertEqual(self._records(page), [])

        recorded = self.client.post(_fallback(page),
                                    json={"outcome": "attempted"})
        self.assertEqual(recorded.status_code, 200, recorded.text)
        [(_, _, phase, _, _, manual_at, _, _)] = self._escalation(page)
        self.assertEqual((phase, manual_at), ("manual_required", deadline))
        self.assertEqual(self._records(page), [(SEAT, "attempted")])
        self.assertEqual(self.client.post(
            _fallback(page), json={"outcome": "attempted"}).status_code, 409)
        self.assertNotIn(page, self._listed())
        self.assertIsNone(self._dispatch_manual_at(page))
        with self.conn.cursor() as cur:
            cur.execute("SELECT acked_at FROM spine.pages WHERE tenant_id = %s "
                        "AND page_id = %s", (A, page))
            self.assertIsNone(cur.fetchone()[0], "manual claim is not ACK")
        wire = FakeWire()
        self.assertEqual(self._beat(wire),
                         {**QUIET, "sent": 1, "accepted": 1})
        self.assertEqual([endpoint for endpoint, _, _ in wire.sent],
                         [EP_BACKUP], "the DRAFT bound backup debt was erased")
        self.assertEqual(self._records(page), [(SEAT, "attempted")])

    def test_w41_not_due_and_ACKED_backup_have_no_manual_action(self):
        self._roster(WITH_BACKUP)
        page, _ = self._overdue()
        self.assertEqual(self._beat(None)["escalated"], 1)
        self.assertNotIn(page, self._listed())
        self.assertIsNone(self._dispatch_manual_at(page))
        self.assertEqual(self.client.post(
            _fallback(page), json={"outcome": "attempted"}).status_code, 409)
        self._backdate_backup(page)
        # The primary, paged first, still answers after the escalation.
        ack = _ack_as(self.client, ONCALL, page)
        self.assertEqual(ack.status_code, 200, ack.text)
        self.assertNotIn(page, self._listed())
        self.assertEqual(self.client.post(
            _fallback(page), json={"outcome": "attempted"}).status_code, 409)
        self.assertEqual(self._records(page), [])
        self.assertEqual(self._escalation(page)[0][2], "backup")

    def test_w42_late_BEAT_stamps_the_stored_backup_deadline(self):
        self._roster(WITH_BACKUP)
        page, _ = self._overdue()
        self.assertEqual(self._beat(None)["escalated"], 1)
        self._backdate_backup(page)
        deadline = self._escalation(page)[0][4]
        self.assertEqual(self._beat(None)["manual"], 1)
        [(_, _, phase, _, kept_deadline, manual_at, _, _)] = \
            self._escalation(page)
        self.assertEqual((phase, kept_deadline, manual_at),
                         ("manual_required", deadline, deadline))
        self.assertEqual(self._beat(None), GATE)

    def test_w43_BEAT_and_prebeat_POST_serialize_both_orders(self):
        self._roster(WITH_BACKUP)
        beat_first, _ = self._overdue()
        self.assertEqual(self._beat(None)["escalated"], 1)
        self._backdate_backup(beat_first)
        holder, moved = self._held_step(page_delivery.expire_backups)
        self.assertEqual(moved["manual"], 1)
        got, waited = self._contend(holder, lambda: self.client.post(
            _fallback(beat_first), json={"outcome": "attempted"}))
        self.assertTrue(waited, "POST did not wait for the beat's page lock")
        self.assertNotIn("exc", got)
        self.assertEqual(got["r"].status_code, 200, got["r"].text)
        self.assertEqual(self._records(beat_first), [(SEAT, "attempted")])
        acknowledge_page(self.conn, tenant_id=A, page_id=beat_first,
                         actor_ref=SEAT)

        post_first, _ = self._overdue()
        self.assertEqual(self._beat(None)["escalated"], 1)
        self._backdate_backup(post_first)
        deadline = self._escalation(post_first)[0][4]
        try:
            holder = self._held(page_delivery.record_manual_fallback,
                                page_id=post_first, actor_ref=SEAT,
                                outcome="attempted")
        except page_delivery.ManualFallbackRefused as exc:
            self.fail(f"prebeat POST refused an already due action: {exc}")
        got, waited = self._wait_then_commit(holder,
                                               page_delivery.expire_backups)
        self.assertTrue(waited, "beat did not wait for the POST's page lock")
        self.assertNotIn("exc", got)
        self.assertEqual(got["out"], QUIET,
                         "a second manual transition was counted")
        self.assertEqual(self._escalation(beat_first)[0][5],
                         self._escalation(beat_first)[0][4])
        self.assertEqual(self._escalation(post_first)[0][5], deadline)
        self.assertEqual(self._records(post_first), [(SEAT, "attempted")])

    def test_w44_ACK_wins_a_prebeat_POST_under_the_page_lock(self):
        self._roster(WITH_BACKUP)
        page, _ = self._overdue()
        self.assertEqual(self._beat(None)["escalated"], 1)
        self._backdate_backup(page)
        holder = self._held(acknowledge_page, page_id=page,
                            actor_ref=OTHER_SEAT)
        got, waited = self._contend(holder, lambda: self.client.post(
            _fallback(page), json={"outcome": "attempted"}))
        self.assertTrue(waited, "POST did not wait for the ACK's page lock")
        self.assertNotIn("exc", got)
        self.assertEqual(got["r"].status_code, 409, got["r"].text)
        self.assertEqual(self._records(page), [])
        self.assertNotIn(page, self._listed())
        self.assertEqual(self._escalation(page)[0][2], "backup")

    def test_w45_POST_waiting_on_page_lock_crosses_the_DB_deadline(self):
        self._roster(WITH_BACKUP)
        page, _ = self._overdue()
        self.assertEqual(self._beat(None)["escalated"], 1)
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.page_deliveries d SET "
                "escalated_at = t.due - d.ack_minutes * interval '1 minute', "
                "backup_deadline = t.due "
                "FROM (SELECT clock_timestamp() + interval '10 seconds' "
                "AS due) t WHERE d.tenant_id = %s AND d.page_id = %s "
                "RETURNING backup_deadline", (A, page))
            [(deadline,)] = cur.fetchall()
        holder = psycopg.connect(db_util.DSN)
        self.addCleanup(holder.close)
        holder.execute("SELECT set_config('app.tenant_id', %s, false)", (A,))
        holder.commit()
        holder.execute("SELECT 1 FROM spine.pages WHERE tenant_id = %s "
                       "AND page_id = %s FOR UPDATE", (A, page))
        with self.conn.cursor() as cur:
            cur.execute("SELECT clock_timestamp()")
            self.assertLess(cur.fetchone()[0], deadline)
        got = {}

        def post():
            try:
                got["response"] = self.client.post(
                    _fallback(page), json={"outcome": "attempted"})
            except BaseException as exc:
                got["error"] = exc

        thread = threading.Thread(target=post)
        thread.start()
        waited_at = transaction_started = None
        try:
            give_up = time.monotonic() + 15
            while waited_at is None and time.monotonic() < give_up:
                with self.conn.cursor() as cur:
                    cur.execute(
                        "SELECT xact_start, clock_timestamp() FROM "
                        "pg_stat_activity WHERE pid <> %s "
                        "AND pid <> pg_backend_pid() "
                        "AND wait_event_type = 'Lock' AND query LIKE %s",
                        (holder.info.backend_pid,
                         "%SELECT acked_at, stale_sealed_at FROM spine.pages%"))
                    row = cur.fetchone()
                if row is not None:
                    transaction_started, waited_at = row
            self.assertIsNotNone(waited_at, "POST never waited on page lock")
            self.assertLess(transaction_started, deadline,
                            "POST did not start before the deadline")
            self.assertLess(waited_at, deadline,
                            "POST was not blocked before the deadline")
            give_up = time.monotonic() + 15
            while time.monotonic() < give_up:
                with self.conn.cursor() as cur:
                    cur.execute("SELECT clock_timestamp()")
                    released_at = cur.fetchone()[0]
                if released_at >= deadline:
                    break
                time.sleep(0.01)
            self.assertGreaterEqual(released_at, deadline,
                                    "database deadline did not pass")
        finally:
            holder.commit()
            thread.join(15)
        self.assertFalse(thread.is_alive())
        self.assertNotIn("error", got)
        self.assertEqual(got["response"].status_code, 200,
                         got["response"].text)
        self.assertEqual(self._escalation(page)[0][5], deadline)
        self.assertEqual(self._records(page), [(SEAT, "attempted")])

    # ── W46-W48: two acknowledgements of one page (#547) ──────────────
    def _ack(self, page):
        return self.client.post(f"/api/console/pages/{page}/acknowledge",
                                json={})

    def _answered(self, page):
        """The seat the page row names, and the card and actor of every
        staged `page.acknowledged` for the page."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT acked_by FROM spine.pages WHERE "
                        "tenant_id = %s AND page_id = %s", (A, page))
            [(by,)] = cur.fetchall()
        return by, [(card, payload["_actor"]) for card, payload
                    in self._seal("page.acknowledged", "page_id", page)]

    def _store_refusal(self, page):
        """The store's own sentence for this answered page, asked of the
        store itself (a refused acknowledgement writes nothing)."""
        with self.assertRaises(ValueError) as refused:
            acknowledge_page(self.conn, tenant_id=A, page_id=page,
                             actor_ref="pg2-desk")
        return str(refused.exception)

    def _dispatched(self):
        r = self.client.get("/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        return [p["page_id"] for p in r.json()["pages"]]

    def _racing_ack(self, seat):
        """A page paged to the primary and then to the backup (try 1 on
        the page's own record), the primary's acknowledgement held
        uncommitted, and `seat`'s POST waiting on the page's row lock."""
        self._roster(WITH_BACKUP)
        page, card = self._overdue()
        self._beat(FakeWire())
        self.assertEqual([t[1] for t in self._tries(page)], [1])
        holder = self._held(acknowledge_page, page_id=page,
                            actor_ref=ONCALL)
        self._login(seat)
        try:
            got, seen = self._contend(holder, lambda: self._ack(page))
        finally:
            self._login(SEAT)
        self.assertIsNone(got.get("exc"), "the route let an exception out")
        self.assertEqual(got["r"].status_code, 409, got["r"].text)
        return page, card, got["r"].json()["detail"], seen

    # ── W46 ────────────────────────────────────────────────────────────
    def test_w46_two_SEATS_acknowledging_AT_ONCE_commit_ONE_act_and_the_other_hears_the_STORES_sentence(self):  # noqa: E501
        # The primary's acknowledgement is held uncommitted while the paged
        # backup's waits on the page's row lock; when the first commits,
        # the store's conditional write finds the page answered.
        page, card, detail, seen = self._racing_ack(BACKUP)
        self.assertEqual(self._answered(page),
                         (ONCALL, [(card, {"type": "human", "ref": ONCALL})]))
        self.assertIn("already acknowledged", detail)
        self.assertEqual(detail, self._store_refusal(page))
        self.assertNotIn(page, self._dispatched())
        self.assertTrue(seen, "the second acknowledgement never waited")

    # ── W47 ────────────────────────────────────────────────────────────
    def test_w47_ONE_SEAT_acknowledging_TWICE_at_once_commits_ONE_act_and_is_told_it_was_HERS(self):  # noqa: E501
        # A retry after a lost reply, or a double press: the seat's own
        # second acknowledgement waits on her first, and is told that the
        # act recorded is hers, never only that the page is answered.
        page, card, detail, seen = self._racing_ack(ONCALL)
        self.assertEqual(self._answered(page),
                         (ONCALL, [(card, {"type": "human", "ref": ONCALL})]))
        self.assertNotEqual(detail, self._store_refusal(page),
                            "the seat was not told the act was its own")
        self.assertEqual(detail,
                         console_api.PAGE_ALREADY_ACKNOWLEDGED_BY_THIS_SEAT)
        self.assertNotIn(page, self._dispatched())
        self.assertTrue(seen, "the second acknowledgement never waited")

    # ── W48 ────────────────────────────────────────────────────────────
    def test_w48_ONLY_the_seat_that_ACTED_is_told_it_was_its_own_never_a_CASE_VARIANT_or_ANOTHER_seat(self):  # noqa: E501
        self._roster(WITH_BACKUP)
        page, card = self._overdue()
        self._beat(FakeWire())          # the backup is paged, so addressed
        one = (ONCALL, [(card, {"type": "human", "ref": ONCALL})])
        answers = {}
        try:
            for seat in (ONCALL, ONCALL, ONCALL_CASED, BACKUP):
                self._login(seat)
                r = self._ack(page)
                answers.setdefault(seat, []).append(
                    (r.status_code, r.json()))
                self.assertEqual(self._answered(page), one)
        finally:
            self._login(SEAT)
        store = {"detail": self._store_refusal(page)}
        self.assertEqual(answers[ONCALL][0],
                         (200, {"page_id": page, "acknowledged_by": ONCALL}))
        self.assertNotEqual(answers[ONCALL][1], (409, store),
                            "the seat was not told the act was its own")
        self.assertEqual(answers[ONCALL][1], (409, {
            "detail": console_api.PAGE_ALREADY_ACKNOWLEDGED_BY_THIS_SEAT}))
        self.assertEqual(len(answers[ONCALL]), 2)
        # A case variant of the primary was never paged: refused before
        # the store is asked (#547).
        self.assertEqual([a[0] for a in answers[ONCALL_CASED]], [403])
        self.assertEqual(answers[ONCALL_CASED], [(403, {
            "detail": console_api.PAGE_NOT_ADDRESSED_TO_THIS_SEAT})])
        self.assertEqual(answers[BACKUP], [(409, store)])
        self.assertEqual(self._answered(page), one)

    # ── W49-W51: a page answers only to a seat it addressed (#547) ─────
    def _lane_entry(self, page):
        r = self.client.get("/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        return [p for p in r.json()["pages"] if p["page_id"] == page]

    def _refused_as(self, seat, page):
        """`seat` asks; the answer must be the addressee refusal, naming
        no one, with nothing written for the page."""
        before = self._answered(page)
        r = _ack_as(self.client, seat, page)
        self.assertEqual(r.status_code, 403, (seat, r.text))
        self.assertEqual((r.status_code, r.json()), (403, {
            "detail": console_api.PAGE_NOT_ADDRESSED_TO_THIS_SEAT}), seat)
        for name in (ONCALL, BACKUP, OTHER_SEAT, SEAT, ONCALL_CASED):
            self.assertNotIn(name, r.text, "the refusal names a seat")
        self.assertEqual(self._answered(page), before, "a refusal wrote")

    # ── W49 ────────────────────────────────────────────────────────────
    def test_w49_a_seat_the_page_never_ADDRESSED_is_REFUSED_writes_NOTHING_and_the_page_goes_on_ESCALATING(self):  # noqa: E501
        self._roster(WITH_BACKUP)
        page, card, _ = _breach_page(self.conn, A)
        self.assertEqual(self._beat(FakeWire())["accepted"], 1)
        self.assertEqual([t[1:3] for t in self._tries(page, "primary")],
                         [(1, "accepted")])
        lane = self._lane_entry(page)
        self.assertEqual(len(lane), 1)
        # Signed in, never paged: another seat, the seat that set the
        # roster, and a case variant of the primary's handle.
        for seat in (OTHER_SEAT, SEAT, ONCALL_CASED):
            self._refused_as(seat, page)
        self.assertEqual(self._answered(page), (None, []))
        self.assertEqual(self._lane_entry(page), lane,
                         "a refusal moved the page on the dispatch read")
        # Nobody answered: the primary's clock runs out and the backup is
        # paged, as with no refusal at all.
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.pages SET ack_deadline = now() - "
                        "interval '1 minute' WHERE tenant_id = %s "
                        "AND page_id = %s", (A, page))
        sweep_pages(self.conn, tenant_id=A, window_at=AFTER_HOURS)
        wire = FakeWire()
        self.assertEqual(self._beat(wire), {**QUIET, "sent": 1,
                                            "accepted": 1, "escalated": 1})
        self.assertEqual([s[0] for s in wire.sent], [EP_BACKUP])
        self._refused_as(OTHER_SEAT, page)
        # The primary, paged first, still answers after the escalation.
        r = _ack_as(self.client, ONCALL, page)
        self.assertEqual((r.status_code, r.json()),
                         (200, {"page_id": page, "acknowledged_by": ONCALL}))
        self.assertEqual(self._answered(page),
                         (ONCALL, [(card, {"type": "human", "ref": ONCALL})]))
        self.assertEqual(self._lane_entry(page), [])

    # ── W50 ────────────────────────────────────────────────────────────
    def test_w50_the_BACKUP_is_addressed_only_once_ESCALATED_then_answers(self):  # noqa: E501
        self._roster(WITH_BACKUP)
        page, card = self._overdue()
        self.assertEqual(self._escalation(page), [])
        self._refused_as(BACKUP, page)
        wire = FakeWire()
        self.assertEqual(self._beat(wire)["escalated"], 1)
        self.assertEqual([s[0] for s in wire.sent], [EP_BACKUP])
        r = _ack_as(self.client, BACKUP, page)
        self.assertEqual((r.status_code, r.json()),
                         (200, {"page_id": page, "acknowledged_by": BACKUP}))
        self.assertEqual(self._answered(page),
                         (BACKUP, [(card, {"type": "human", "ref": BACKUP})]))

    # ── W51 ────────────────────────────────────────────────────────────
    def test_w51_a_LATER_roster_never_addresses_an_EARLIER_page(self):
        self._roster(WITH_BACKUP)
        page, _ = self._overdue()
        self.assertEqual(self._beat(FakeWire()),
                         {**QUIET, "sent": 1, "accepted": 1, "escalated": 1})
        # The roster changes after the page was sent and escalated: its
        # new seats were never paged for this page.
        self._roster({"primary_ref": BACKUP, "primary_endpoint": EP_BACKUP,
                      "backup_ref": ONCALL_CASED,
                      "backup_endpoint": EP_BACKUP_2})
        self._refused_as(ONCALL_CASED, page)
        fresh, _, _ = _breach_page(self.conn, A)
        self.assertEqual(self._beat(FakeWire())["accepted"], 1)
        self._refused_as(ONCALL, fresh)
        r = _ack_as(self.client, BACKUP, page)
        self.assertEqual((r.status_code, r.json()),
                         (200, {"page_id": page, "acknowledged_by": BACKUP}))
        r = _ack_as(self.client, BACKUP, fresh)
        self.assertEqual((r.status_code, r.json()),
                         (200, {"page_id": fresh, "acknowledged_by": BACKUP}))

    # ── W52 (found by the kill table) ──────────────────────────────────
    def test_w52_a_page_DELIVERED_after_a_roster_change_answers_to_the_seat_it_REACHED(self):  # noqa: E501
        # The page row names the primary of its hour; the delivery goes to
        # the primary of the roster current at the beat. The seat the try
        # went to is addressed though the row never named it.
        self._roster(NO_BACKUP)
        page, card, _ = _breach_page(self.conn, A)
        self._roster({"primary_ref": BACKUP, "primary_endpoint": EP_BACKUP})
        wire = FakeWire()
        self.assertEqual(self._beat(wire)["accepted"], 1)
        self.assertEqual([s[0] for s in wire.sent], [EP_BACKUP])
        r = _ack_as(self.client, BACKUP, page)
        self.assertEqual((r.status_code, r.json()),
                         (200, {"page_id": page, "acknowledged_by": BACKUP}))
        self.assertEqual(self._answered(page),
                         (BACKUP, [(card, {"type": "human", "ref": BACKUP})]))

    # ── W53 (found by the kill table) ──────────────────────────────────
    def test_w53_ANOTHER_campus_roster_at_the_SAME_revision_addresses_nothing_here(self):  # noqa: E501
        revision = self._roster(WITH_BACKUP)
        page, _ = self._overdue()
        self.assertEqual(self._beat(None)["escalated"], 1)
        self.assertEqual(self._escalation(page)[0][1], revision)
        # Another campus, written as the owner, whose roster at the same
        # revision names a seat that is also a seat of this campus.
        with self.conn.cursor() as cur:
            _tenant(cur, E, "pg2-e", True)
            for slot in ("primary", "backup"):
                cur.execute(
                    "INSERT INTO spine.oncall_roster (tenant_id, revision, "
                    "slot, seat_ref, endpoint, set_by) VALUES "
                    "(%s, %s, %s, %s, %s, 'fixture')",
                    (E, revision, slot, OTHER_SEAT, EP_BACKUP_2))
        self._refused_as(OTHER_SEAT, page)


if __name__ == "__main__":
    unittest.main()
