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
from packages.spine.tests.app_role_fixture import install_app_login

A = db_util.TENANT                                  # synthetic (0001 seed)
B = "00000000-0000-4000-8000-0000000006b2"          # synthetic, minted here
D = "00000000-0000-4000-8000-0000000006d4"          # synthetic, no roster
C = "00000000-0000-4000-8000-0000000006c3"          # NOT synthetic
SEAT, OTHER_SEAT, PW = "dean-rivera", "ops-lead", "meridian-sandbox"
ONCALL, BACKUP = "pg1-oncall", "pg1-backup"
EP, EP_BACKUP, EP_B = "+15550161", "+15550162", "+15550163"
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


class Delivery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = install_app_login(cls)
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
                               "unknown": 0})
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
                                             "refused": 0, "unknown": 0})
        self.assertEqual(again.sent, [])

    # ── W2 ─────────────────────────────────────────────────────────────
    def test_w02_a_REFUSAL_is_never_dressed_as_delivered(self):
        page, card, _ = _breach_page(self.conn, A)
        wire = FakeWire(refuse={EP})
        self.assertEqual(self._pass(wire), {"sent": 1, "accepted": 0,
                                            "refused": 1, "unknown": 0})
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
                                             "refused": 0, "unknown": 1})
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
        r = self.client.post(f"/api/console/pages/{page}/acknowledge",
                             json={})
        self.assertEqual(r.status_code, 200, r.text)
        wire = FakeWire()
        self._pass(wire)
        self.assertEqual(wire.sent, [], "an answered page was sent")
        self.assertEqual(self._attempts(page), [])
        page, _, _ = _breach_page(self.conn, A)
        self._pass(FakeWire(ambiguous=True))
        r = self.client.post(f"/api/console/pages/{page}/acknowledge",
                             json={})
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
                out = worker.beat(self.conn, fold_conn=self.conn, tenant_id=A, adapter=wire)
                worker._log_beat(out)
                self.assertTrue(wire.sent, "the wire was never driven")
                self.assertEqual(_carried(json.dumps(out, default=str)), [],
                                 (out, logs.output[-1:]))
                return page, out

            page, out = beat(None)
            self.assertGreaterEqual(out["page_delivery"]["accepted"], 1)
            for r in (self.client.get("/api/console/dispatch"),
                      self.client.post(
                          f"/api/console/pages/{page}/acknowledge",
                          json={})):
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
                               "unknown": 0, "frozen": named, "held": 2})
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
                          "unknown": 0})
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
                               "unknown": 0, "frozen": "platform", "held": 1})
        self.assertEqual(self._attempts(page), [])

    # ── W21 ────────────────────────────────────────────────────────────
    def test_w21_a_switch_with_NOTHING_DUE_is_still_named(self):
        quiet = {"sent": 0, "accepted": 0, "refused": 0, "unknown": 0}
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
                               "unknown": 0, "frozen": named, "held": 1})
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
                                    "unknown": 1, "frozen": "campus",
                                    "held": 0})
        self.assertEqual(then, {"sent": 0, "accepted": 0, "refused": 0,
                                "unknown": 0, "frozen": "campus", "held": 1})

    # ── W24 ────────────────────────────────────────────────────────────
    def test_w24_the_LIFT_sends_what_was_held_ONCE_and_no_answered_page(self):
        one, two, answered = (_breach_page(self.conn, A)[0] for _ in range(3))
        self._throw(A)
        under = FakeWire()
        out = self._pass(under)
        self.assertEqual(under.sent, [], "a page went out under the switch")
        self.assertEqual(out["held"], 3)
        r = self.client.post(f"/api/console/pages/{answered}/acknowledge",
                             json={})
        self.assertEqual(r.status_code, 200, r.text)
        self._lift(A)
        wire = FakeWire()
        self.assertEqual(self._pass(wire), {"sent": 2, "accepted": 2,
                                            "refused": 0, "unknown": 0})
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
                               "unknown": 0, "frozen": "campus", "held": 1})
        self.assertEqual(len(self._attempts(page)), 1, "a hold wrote a row")
        self._lift(A)
        wire = FakeWire()
        self.assertEqual(self._pass(wire), {"sent": 1, "accepted": 1,
                                            "refused": 0, "unknown": 0})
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
        os.environ["SPINE_DATABASE_URL"] = install_app_login(cls)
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
