"""EX1 (#483), ATTACKED (round two, design A): when the clock a human set
ends a dispatch that never finished, the audience's slot is served at that
end and every signed person the record does not show reached must be carried
by a named human's follow-up. These cases drive that promise through the
product's own entries (the signed-in console, the worker's beat, the
member's notice page), with the worker connected as the application's
runtime role (`spine_app`, 0116).

ONE FINDING, OPEN, marked as an expected failure that names what it waits
for: a signed audience the record cannot read is closed over with nobody
tasked and nobody told. EVERY OTHER CASE PASSES on 168b465a and is a witness,
not a finding: each drives a failure mode the cure named and no test of the
change drives (the worker killed between the serve and the follow-ups, a
late answer and a named human's close inside that window; the discharge
racing the clock's end; two ends at once on a routed card; a correction
confessed on a card the clock served). The first is the only test that
fails when the last-inch derivation skips closed cards.

State is held by construction (a provider call that has not returned, a
backend terminated at a named point, a held card lock, rows), never by
speed. Fixtures are fictional (555-01xx, example.edu).
"""
import json
import os
import pathlib
import sys
import types
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import restore_reach  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.send import record_dlr  # noqa: E402
from packages.spine.notify.lifecycle import withdraw_notice  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T = db_util.TENANT
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
RELEASE = "dispatch-expiry-attack-r2-graph/v1"
NAMED = "dean-rivera"
SEAT = {"handle": NAMED, "password": "meridian-sandbox"}
OWNER = "ops-lead"
REASON = "dispatch_expired"
APP_LOGIN = "ex1r2_gate_a"
APP_PASSWORD = "ex1r2-fictional"


class Carrier:
    """The stand-in SMS carrier. `fates` maps an endpoint to `accept`, or a
    callable run INSIDE the provider call (the bytes handed over, the answer
    not yet back) before it accepts. `listed` is the provider's message
    list the reconciler reads, keyed by the client ref (the delivery id)."""
    wire = "fake"

    def __init__(self, fates):
        self.fates, self.sent, self.listed = fates, [], {}

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        fate = self.fates.get(endpoint, "accept")
        if callable(fate):
            fate()
        return f"SM-{client_ref[:12]}"

    def lookup(self, *, client_ref):
        return self.listed.get(client_ref)


class Mail:
    """Our own ESP: its id is `dispatched`, never reach."""
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, subject, body, client_ref):
        self.sent.append(endpoint)
        return f"SES-{client_ref[:12]}"

    def lookup(self, *, client_ref):
        return None


class DispatchExpiryAttackR2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ)
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T
        os.environ["SPINE_SESSION_SECRET"] = "dispatch-expiry-attack-r2-secret"
        cls.conn = cls._connect("ex1r2-owner")
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (fixture)',"
                "'2026-08-10','the dispatch-expiry round-two attack campus')",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"ex1r2"}'))
            # THE APPLICATION'S RUNTIME ROLE (0116: NOSUPERUSER NOBYPASSRLS),
            # through a login that is a member of it and SETs it.
            cur.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")
            cur.execute(f"CREATE ROLE {APP_LOGIN} LOGIN PASSWORD "
                        f"'{APP_PASSWORD}' NOSUPERUSER NOBYPASSRLS")
            cur.execute(f"GRANT spine_app TO {APP_LOGIN}")
        cls.addClassCleanup(cls._drop_login)
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)

    @classmethod
    def _drop_login(cls):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute("SELECT pg_terminate_backend(pid) FROM "
                      "pg_stat_activity WHERE usename = %s", (APP_LOGIN,))
            c.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")

    @staticmethod
    def _connect(name):
        conn = psycopg.connect(db_util.DSN, autocommit=True,
                               application_name=name)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
        return conn

    def _app(self, name):
        """A connection as the product's runtime role (worker `_connect`'s
        shape: autocommit, the tenant GUC set at connect)."""
        dsn = db_util.DSN.replace("postgres:test@",
                                  f"{APP_LOGIN}:{APP_PASSWORD}@")
        conn = psycopg.connect(dsn, autocommit=True, application_name=name)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
            cur.execute("SELECT current_user, "
                        "(SELECT rolsuper OR rolbypassrls FROM pg_roles "
                        " WHERE rolname = current_user)")
            who, privileged = cur.fetchone()
        assert (who, privileged) == ("spine_app", False), (who, privileged)
        return conn

    def _kill(self, conn):
        """The process dies: its backend is terminated from outside, and
        the connection notices on its next statement."""
        with conn.cursor() as cur:
            cur.execute("SELECT pg_backend_pid()")
            pid = cur.fetchone()[0]
        with self.conn.cursor() as cur:
            cur.execute("SELECT pg_terminate_backend(%s)", (pid,))

    _n = 0

    # ── fixtures ─────────────────────────────────────────────────────────
    def _hall(self):
        type(self)._n += 1
        node = f"space-ex1r2-{self._n:03d}"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class,"
                " provenance) VALUES (%s,%s,%s,%s,'space',%s,'asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}')",
                (T, RELEASE, self.ontology, node, f"Round Two Hall {self._n}"))
        return node, f"r{self._n:02d}"

    def _member(self, node, ref, sms=None, email=None):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at)"
                " VALUES (%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
                (T, ref, node, NOW - timedelta(days=30),
                 NOW - timedelta(hours=1), NOW))
            for channel, endpoint in (("sms", sms), ("email", email)):
                if endpoint:
                    cur.execute(
                        "INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at, opted_out) VALUES (%s,%s,%s,%s,"
                        "'sis.contacts',%s,%s,false)",
                        (T, ref, channel, endpoint,
                         NOW - timedelta(hours=1), NOW))

    def _card(self, shape=("triaged", "none", "none")):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base, resolve, "
                        "protect) VALUES (%s,%s,%s,%s) RETURNING "
                        "card_id::text", (T, *shape))
            return cur.fetchone()[0]

    def _draft(self, node, card):
        d = assess_and_draft(self.conn, tenant_id=T, card_id=card,
                             entities=[node], owner_ref=OWNER, now=NOW,
                             urgency="urgent")
        return str(d["notice_id"])

    def _state(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE tenant_id=%s "
                        "AND notice_id=%s", (T, notice))
            return cur.fetchone()[0]

    def _slots(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT status FROM spine.audiences WHERE "
                        "tenant_id=%s AND card_id=%s ORDER BY audience_idx",
                        (T, card))
            return [r[0] for r in cur.fetchall()]

    def _base(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT base FROM spine.cards WHERE tenant_id=%s "
                        "AND card_id=%s", (T, card))
            return cur.fetchone()[0]

    def _legs(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_ref, channel, delivery_id::text, "
                        "state, page_token::text "
                        "FROM spine.delivery_projections "
                        "WHERE tenant_id=%s AND notice_id=%s", (T, notice))
            return {(r[0], r[1]): r[2:] for r in cur.fetchall()}

    def _seal(self, card, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "tenant_id=%s AND card_id=%s AND "
                        "literal='notice.expired' AND "
                        "payload->>'notice_id'=%s", (T, card, notice))
            return [p for (p,) in cur.fetchall()]

    def _tasks(self, notice):
        """Every task row and every `restore_reach.opened` seal on `notice`,
        per person: `{member_ref: (tasks, seals)}`."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT member_ref, count(*) FROM "
                        "spine.restore_reach_tasks WHERE tenant_id=%s AND "
                        "notice_id=%s GROUP BY member_ref", (T, notice))
            tasks = dict(cur.fetchall())
            cur.execute("SELECT payload->>'member_ref', count(*) FROM "
                        "spine.event_staging WHERE tenant_id=%s AND "
                        "literal='restore_reach.opened' AND "
                        "payload->>'notice_id'=%s GROUP BY 1", (T, notice))
            seals = dict(cur.fetchall())
        return {m: (tasks.get(m, 0), seals.get(m, 0))
                for m in set(tasks) | set(seals)}

    # ── the routes, signed in ────────────────────────────────────────────
    def _sign_in(self):
        self.client.cookies.clear()
        self.addCleanup(self.client.cookies.clear)
        r = self.client.post("/api/console/session/login", json=SEAT)
        self.assertEqual(r.status_code, 200, r.text)

    def _get(self, path):
        self._sign_in()
        r = self.client.get(path)
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _follow_up(self, notice):
        return {e["member_ref"]: (e["reason"], e["notice_state"],
                                  e["notice_owner_ref"])
                for e in self._get("/api/console/escalations")["escalations"]
                if e["notice_id"] == notice}

    def _page(self, token):
        r = self.client.get(f"/n/{token}")
        self.assertEqual(r.status_code, 200, r.text)
        return r.text

    # ── (1) the window between the serve and the follow-ups ──────────────
    def test_a_worker_killed_between_the_serve_and_the_follow_ups_tasks_each_unreached_person_once(
            self):
        """Design A serves the slot in the lifecycle organ's transaction and
        opens the per-person follow-ups in the later `last_inch` organ, on
        the same beat. Kill the worker exactly there, let a named human
        close the card and a late provider answer land in the window, kill
        the restarted worker again after its FIRST follow-up committed, and
        restart once more: every signed person the end did not show reached
        must be tasked, each exactly once, with one seal each, and the
        person the end proved reached never.

        The road: a hall of six, as the runtime role. `a`'s SMS is
        accepted; the worker dies inside `b`'s provider call (the bytes
        left, the answer never recorded), so `b`'s row stays `sending`,
        `c`'s SMS, `e`'s mail and both of `f`'s legs stay `queued`, and `d`
        has no contact. The notice's own clock then reaches the database's
        clock."""
        node, tag = self._hall()
        a, b, c, d, e, f = (f"{tag}-a-reached", f"{tag}-b-crash",
                            f"{tag}-c-queued", f"{tag}-d-nocontact",
                            f"{tag}-e-mail", f"{tag}-f-both")
        self._member(node, a, sms="+12015550161")
        self._member(node, b, sms="+12015550162")
        self._member(node, c, sms="+12015550163")
        self._member(node, d)
        self._member(node, e, email=f"{tag}-e@example.edu")
        self._member(node, f, sms="+12015550165", email=f"{tag}-f@example.edu")
        card = self._card()
        notice = self._draft(node, card)
        self._sign_in()
        digest = next(
            n["rendering_hash"]
            for n in self.client.get(
                f"/api/console/cards/{card}/notices").json()["notices"]
            if n["notice_id"] == notice
        )
        r = self.client.post(f"/api/console/notices/{notice}/approve",
                             json={"reason": "the outage affects the hall",
                                   "rendering_hash": digest})
        self.assertEqual(r.status_code, 200, r.text)

        # beat 1: the worker dies inside b's provider call
        w1 = self._app("ex1r2-w1")
        carrier = Carrier({"+12015550162": lambda: self._kill(w1)})
        with self.assertRaises(psycopg.OperationalError):
            worker.beat(w1, tenant_id=T, adapter=carrier,
                        email_adapter=Mail(), now=NOW)
        legs = self._legs(notice)
        self.assertEqual(self._state(notice), "dispatching")
        # (composed on #512, EX1's maker, round 5: the provider's accept of
        # a's text is `dispatched`; the carrier's report, entering at the
        # store as SMS-1 has no carrier door, is what puts it AT the bar)
        self.assertEqual({k: legs[k][1] for k in ((a, "sms"), (b, "sms"),
                                                  (c, "sms"), (e, "email"))},
                         {(a, "sms"): "dispatched",
                          (b, "sms"): "sending", (c, "sms"): "queued",
                          (e, "email"): "queued"})
        self._carrier_delivered(notice, a)
        legs = self._legs(notice)
        self.assertEqual(legs[(a, "sms")][1], "gateway_accepted")
        # the member's page while the dispatch is still in force
        self.assertIn("This notice is valid until",
                      self._page(legs[(a, "sms")][2]))

        # the notice's own clock reaches the database's clock
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET expiry = clock_timestamp() "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (T, notice))
        # the member's page after the clock, before any sweep ended it
        self.assertIn("This notice has expired",
                      self._page(legs[(a, "sms")][2]))

        # beat 2: the lifecycle organ ends and serves; the worker dies at
        # the door of the follow-ups
        w2 = self._app("ex1r2-w2")
        real_open = worker.open_restore_reach_tasks

        def die_first(conn, **kw):
            self._kill(conn)
            conn.execute("SELECT 1")  # the connection notices its death
            return real_open(conn, **kw)

        with mock.patch.object(worker, "open_restore_reach_tasks", die_first):
            with self.assertRaises(psycopg.OperationalError):
                worker.beat(w2, tenant_id=T, adapter=carrier,
                            email_adapter=Mail(), now=NOW)
        self.assertEqual(self._state(notice), "dispatch_expired")
        self.assertEqual(self._slots(card), ["served"])
        (seal,) = self._seal(card, notice)
        self.assertEqual(seal["reached_at_end"], [legs[(a, "sms")][0]])
        self.assertEqual(self._tasks(notice), {},
                         "the window was not built: tasks already exist")

        # THE WINDOW: served, nobody tasked yet
        self.assertEqual(self._follow_up(notice), {})
        holds = self._get(f"/api/console/cards/{card}/holds")
        self.assertEqual((holds["unserved"], holds["in_flight"]), ([], []))
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/audiences/0/discharge",
                             json={"reason": "the campus never told them"})
        self.assertEqual(r.status_code, 409, r.text)
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/not-campus",
                             json={"reason": "a contractor's line, not ours"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._base(card), "closed_not_campus")
        self.assertIn("This notice has expired", self._page(legs[(b, "sms")][2]))

        # beat 3: later (the send clock past the stuck-row window), the
        # carrier's list now holds b's send: a late answer. The worker dies
        # again, after its FIRST follow-up committed.
        later = datetime.now(timezone.utc) + timedelta(minutes=5)
        carrier.listed[legs[(b, "sms")][0]] = "SM-late-b"
        w3 = self._app("ex1r2-w3")
        calls = []

        def dumps_then_die(obj, *args, **kw):
            # count this notice's follow-up seals only: the sweep is the
            # campus's, and other notices on it may open theirs first
            if isinstance(obj, dict) and obj.get("notice_id") == notice:
                calls.append(obj)
                if len(calls) == 2:
                    self._kill(w3)
            return json.dumps(obj, *args, **kw)

        fake_json = types.SimpleNamespace(dumps=dumps_then_die,
                                          loads=json.loads)
        with mock.patch.object(restore_reach, "json", fake_json):
            with self.assertRaises(psycopg.OperationalError):
                worker.beat(w3, tenant_id=T, adapter=carrier,
                            email_adapter=Mail(), now=NOW, send_clock=later)
        # (#512: the provider's list is the provider's word, `dispatched`)
        self.assertEqual(self._legs(notice)[(b, "sms")][1], "dispatched",
                         "the late answer did not land")
        first = self._tasks(notice)
        self.assertEqual(list(first.values()), [(1, 1)], first)

        # beat 4 and beat 5: the restarted worker, twice
        w4 = self._app("ex1r2-w4")
        for _ in range(2):
            out = worker.beat(w4, tenant_id=T, adapter=carrier,
                              email_adapter=Mail(), now=NOW, send_clock=later)
            self.assertNotIn("last_inch", out["errors"], out["errors"])
        owed = {b, c, d, e, f}
        self.assertEqual(self._tasks(notice), {m: (1, 1) for m in owed},
                         "a person the end did not show reached was tasked "
                         "other than exactly once, or the reached one was")
        self.assertEqual(self._follow_up(notice),
                         {m: (REASON, "dispatch_expired", OWNER) for m in owed})
        self.assertEqual(self._state(notice), "dispatch_expired")
        self.assertIn("This notice has expired", self._page(legs[(b, "sms")][2]))

    # ── (6) a correction and its confession on a card the clock served ────
    def _carrier_delivered(self, notice, ref):
        """(Composed on #512, EX1's maker, round 5.) The carrier's report
        that `ref`'s text on `notice` was delivered: since ruling 161 only
        this earns `gateway_accepted`. It enters at the store, as SMS-1's own
        witnesses say, because SMS-1 has no carrier door."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT receipt_ref FROM spine.delivery_projections "
                        "WHERE tenant_id=%s AND notice_id=%s AND "
                        "recipient_ref=%s AND channel='sms'",
                        (T, notice, ref))
            (receipt,) = cur.fetchone()
        record_dlr(self.conn, tenant_id=T, provider_ref=receipt,
                   status="delivered", channel="sms")

    def _end_mid_flight(self, notice, ender, delivered=()):
        """The injected clock: the notice's own expiry is brought to the
        database's clock and a SECOND worker's lifecycle organ ends the
        dispatch while the first worker's provider call is open. (Round 5:
        first the carrier reports each ref in `delivered` delivered.)"""
        def during():
            for ref in delivered:
                self._carrier_delivered(notice, ref)
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.notices SET expiry = "
                            "clock_timestamp() WHERE tenant_id = %s "
                            "AND notice_id = %s", (T, notice))
            out = worker._expire(ender, tenant_id=T)
            self.assertEqual(out.get("dispatch_expired"), 1, out)
        return during

    def test_a_correction_confessed_on_a_live_card_whose_dispatch_the_clock_ended_keeps_every_person_carried(
            self):
        """Design A lets a live card whose dispatch the clock ended complete
        its protect track at the end. A named human then corrects that
        notice's guidance and confesses it through the console: the
        confession seats a fresh owed slot, and its own dispatch is ended by
        its own clock mid-flight. Both ends serve their own slot; every
        person each end did not show reached is a follow-up on THAT notice,
        once; the person each end proved reached is not; nothing is left
        owed or in flight; and the member's page says each notice expired."""
        from packages.spine.store.fold import fold_staging
        node, tag = self._hall()
        a, b, c = f"{tag}-a", f"{tag}-b", f"{tag}-c"
        self._member(node, a, sms="+12015550171")
        self._member(node, b, sms="+12015550172")
        self._member(node, c, sms="+12015550173")
        card = self._card(("active", "owner_assigned", "impact_assessing"))
        notice = self._draft(node, card)
        self._sign_in()
        digest = next(
            n["rendering_hash"]
            for n in self.client.get(
                f"/api/console/cards/{card}/notices").json()["notices"]
            if n["notice_id"] == notice
        )
        r = self.client.post(f"/api/console/notices/{notice}/approve",
                             json={"reason": "the stair is closed",
                                   "rendering_hash": digest})
        self.assertEqual(r.status_code, 200, r.text)
        w = self._app("ex1r2-live-worker")
        out = worker.beat(w, tenant_id=T, now=NOW, email_adapter=Mail(),
                          adapter=Carrier({"+12015550172": self._end_mid_flight(
                              notice, self._app("ex1r2-live-ender-1"),
                              delivered=[a])}))
        self.assertNotIn("last_inch", out["errors"], out["errors"])
        self.assertEqual(self._state(notice), "dispatch_expired")
        with self.conn.cursor() as cur:
            cur.execute("SELECT protect FROM spine.cards WHERE tenant_id=%s "
                        "AND card_id=%s", (T, card))
            self.assertEqual(cur.fetchone()[0], "protect_complete")
        self.assertEqual(self._slots(card), ["served"])
        self.assertEqual(set(self._follow_up(notice)), {b, c})

        fold_staging(self.conn, tenant_id=T)
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id::text FROM spine.events WHERE "
                        "tenant_id=%s AND card_id=%s AND "
                        "literal='notice.approved' ORDER BY seq LIMIT 1",
                        (T, card))
            approved_event = cur.fetchone()[0]
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/corrections", json={
            "reason": "the guidance named the closed stair as the way out",
            "corrects_event_id": approved_event,
            "corrects_notice_id": notice,
            "harmed_recipients": sorted([a, b, c])})
        self.assertEqual(r.status_code, 200, r.text)
        fold_staging(self.conn, tenant_id=T)
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id::text FROM spine.events WHERE "
                        "tenant_id=%s AND card_id=%s AND "
                        "literal='correction.issued' ORDER BY seq DESC "
                        "LIMIT 1", (T, card))
            correction = cur.fetchone()[0]
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/confessions", json={
            "correction_event_id": correction,
            "expiry": (datetime.now(timezone.utc)
                       + timedelta(days=2)).isoformat()})
        self.assertEqual(r.status_code, 200, r.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT notice_id::text FROM spine.notices WHERE "
                        "tenant_id=%s AND card_id=%s AND harm_correction",
                        (T, card))
            (confession,) = [n for (n,) in cur.fetchall()]
        self.assertEqual(self._slots(card), ["served", "unserved"])

        out = worker.beat(w, tenant_id=T, now=NOW, email_adapter=Mail(),
                          adapter=Carrier({"+12015550172": self._end_mid_flight(
                              confession, self._app("ex1r2-live-ender-2"),
                              delivered=[a])}))
        self.assertNotIn("last_inch", out["errors"], out["errors"])
        worker.beat(w, tenant_id=T, now=NOW, email_adapter=Mail(),
                    adapter=Carrier({}))
        self.assertEqual(self._state(confession), "dispatch_expired")
        self.assertEqual(self._slots(card), ["served", "served"])
        with self.conn.cursor() as cur:
            cur.execute("SELECT protect FROM spine.cards WHERE tenant_id=%s "
                        "AND card_id=%s", (T, card))
            self.assertEqual(cur.fetchone()[0], "protect_complete")
        holds = self._get(f"/api/console/cards/{card}/holds")
        self.assertEqual((holds["unserved"], holds["in_flight"]), ([], []))
        self.assertEqual(self._tasks(notice), {b: (1, 1), c: (1, 1)})
        self.assertEqual(self._tasks(confession), {b: (1, 1), c: (1, 1)})
        seen ={m: (v[0], v[1]) for m, v in
                self._follow_up(confession).items()}
        self.assertEqual(seen, {b: (REASON, "dispatch_expired"),
                                c: (REASON, "dispatch_expired")})
        legs = self._legs(confession)
        self.assertEqual(legs[(a, "sms")][1], "gateway_accepted")
        self.assertIn("This notice has expired", self._page(legs[(a, "sms")][2]))


    # ── (4) two ends at once on a routed card: one serve, one completion ──
    def _waits(self, name):
        import time
        deadline = time.monotonic() + 10
        with self._connect("ex1r2-observer") as obs:
            while time.monotonic() < deadline:
                with obs.cursor() as cur:
                    cur.execute("SELECT pg_stat_clear_snapshot()")
                    cur.execute("SELECT count(*) FROM pg_stat_activity WHERE "
                                "application_name = %s AND "
                                "wait_event_type = 'Lock'", (name,))
                    if cur.fetchone()[0] == 1:
                        return True
                time.sleep(0.02)
        return False

    def test_two_workers_end_one_dispatch_on_a_routed_card_and_it_serves_and_completes_once(
            self):
        """Design A newly reaches the slot serve and the protect completion
        on the clock's end of a dispatch. Two workers' lifecycle organs read
        the same due dispatch while the card's lock is held, then race for
        it: one ends it, serving the slot and completing the routed card's
        track, the other finds it ended and is no error; one seal, one
        withdrawal, and the people are tasked once."""
        from concurrent.futures import ThreadPoolExecutor
        node, tag = self._hall()
        p, q = f"{tag}-p-queued", f"{tag}-q-sending"
        self._member(node, p, sms="+12015550191")
        self._member(node, q, sms="+12015550192")
        card = self._card(("active", "owner_assigned", "impact_assessing"))
        notice = self._draft(node, card)
        record_approval(self.conn, tenant_id=T, notice_id=notice,
                        approver_ref=NAMED, reason="the stair is closed")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'dispatching', "
                        "expiry = clock_timestamp() WHERE tenant_id = %s "
                        "AND notice_id = %s", (T, notice))
            for ref, phone, state in ((p, "+12015550191", "queued"),
                                      (q, "+12015550192", "sending")):
                cur.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, endpoint, state) "
                    "VALUES (%s,%s,%s,'sms',%s,%s)",
                    (T, notice, ref, phone, state))
            cur.execute("SELECT protect FROM spine.cards WHERE tenant_id=%s "
                        "AND card_id=%s", (T, card))
            self.assertEqual(cur.fetchone()[0], "guiding")
        one, two = self._app("ex1r2-end-1"), self._app("ex1r2-end-2")
        with ThreadPoolExecutor(max_workers=2) as pool:
            with self.conn.transaction(), self.conn.cursor() as cur:
                cur.execute("SELECT 1 FROM spine.cards WHERE tenant_id=%s "
                            "AND card_id=%s FOR NO KEY UPDATE", (T, card))
                f1 = pool.submit(worker._expire, one, tenant_id=T)
                self.assertTrue(self._waits("ex1r2-end-1"))
                f2 = pool.submit(worker._expire, two, tenant_id=T)
                self.assertTrue(self._waits("ex1r2-end-2"))
            outs = [f1.result(timeout=30), f2.result(timeout=30)]
        self.assertEqual(sorted(o.get("dispatch_expired", 0) for o in outs),
                         [0, 1], outs)
        for o in outs:
            self.assertNotIn("expiry_refused", o, outs)
        self.assertEqual(self._state(notice), "dispatch_expired")
        self.assertEqual(self._slots(card), ["served"])
        with self.conn.cursor() as cur:
            cur.execute("SELECT protect FROM spine.cards WHERE tenant_id=%s "
                        "AND card_id=%s", (T, card))
            self.assertEqual(cur.fetchone()[0], "protect_complete")
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "tenant_id=%s AND card_id=%s AND literal="
                        "'delivery.endpoint_suppressed'", (T, card))
            self.assertEqual(cur.fetchone()[0], 1)
        self.assertEqual(len(self._seal(card, notice)), 1)
        worker._sweep(one, tenant_id=T, now=NOW)
        worker._sweep(two, tenant_id=T, now=NOW)
        self.assertEqual(self._tasks(notice), {p: (1, 1), q: (1, 1)})

    # ── (5) the discharge racing the clock's end ──────────────────────────
    def _lock_waiters(self):
        with self._connect("ex1r2-observer-2") as obs:
            with obs.cursor() as cur:
                cur.execute("SELECT count(*) FROM pg_stat_activity WHERE "
                            "datname = current_database() AND "
                            "wait_event_type = 'Lock'")
                return cur.fetchone()[0]

    def _until_waiters(self, n):
        import time
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            if self._lock_waiters() == n:
                return True
            time.sleep(0.02)
        return False

    def test_a_discharge_racing_the_clocks_end_is_refused_in_either_order(
            self):
        """The operator presses the discharge on the card whose dispatch the
        clock is ending. Both acts wait on the card's lock, in each order.
        Whichever goes first, the discharge is refused (in flight before the
        end, already served after it), nothing deadlocks, the slot ends
        served and no discharge is sealed."""
        from concurrent.futures import ThreadPoolExecutor
        for order in ("end_first", "discharge_first"):
            with self.subTest(order=order):
                node, tag = self._hall()
                ref = f"{tag}-race"
                self._member(node, ref, sms="+12015550193")
                card = self._card()
                notice = self._draft(node, card)
                record_approval(self.conn, tenant_id=T, notice_id=notice,
                                approver_ref=NAMED, reason="the stair")
                with self.conn.cursor() as cur:
                    cur.execute("UPDATE spine.notices SET state = "
                                "'dispatching', expiry = clock_timestamp() "
                                "WHERE tenant_id = %s AND notice_id = %s",
                                (T, notice))
                    cur.execute(
                        "INSERT INTO spine.delivery_projections (tenant_id, "
                        "notice_id, recipient_ref, channel, endpoint, state) "
                        "VALUES (%s,%s,%s,'sms','+12015550193','queued')",
                        (T, notice, ref))
                ender = self._app(f"ex1r2-race-{order}")
                self._sign_in()

                def end():
                    return worker._expire(ender, tenant_id=T)

                def discharge():
                    return self.client.post(
                        f"/api/console/cards/{card}/audiences/0/discharge",
                        json={"reason": "the campus never told them"})

                acts = (end, discharge) if order == "end_first" else (
                    discharge, end)
                self.assertEqual(self._lock_waiters(), 0)
                with ThreadPoolExecutor(max_workers=2) as pool:
                    with self.conn.transaction(), self.conn.cursor() as cur:
                        cur.execute("SELECT 1 FROM spine.cards WHERE "
                                    "tenant_id=%s AND card_id=%s FOR NO KEY "
                                    "UPDATE", (T, card))
                        f1 = pool.submit(acts[0])
                        self.assertTrue(self._until_waiters(1))
                        f2 = pool.submit(acts[1])
                        self.assertTrue(self._until_waiters(2))
                    results = [f1.result(timeout=30), f2.result(timeout=30)]
                ended = [x for x in results if isinstance(x, dict)][0]
                (pressed,) = [x for x in results if not isinstance(x, dict)]
                self.assertEqual(ended.get("dispatch_expired"), 1, ended)
                self.assertEqual(pressed.status_code, 409, pressed.text)
                self.assertEqual(self._state(notice), "dispatch_expired")
                self.assertEqual(self._slots(card), ["served"])
                with self.conn.cursor() as cur:
                    cur.execute("SELECT count(*) FROM spine.event_staging "
                                "WHERE tenant_id=%s AND card_id=%s AND "
                                "literal='protect.obligation_discharged'",
                                (T, card))
                    self.assertEqual(cur.fetchone()[0], 0)


    # ── (2) a signed audience the record cannot read ─────────────────────
    @unittest.expectedFailure
    def test_an_unreadable_signed_audience_is_not_closed_over_with_nobody_tasked_and_nobody_told(
            self):
        """When the clock ends a dispatch whose signed audience the record
        cannot read, design A serves the slot at the end, the last-inch
        sweep opens no task (it counts `signed_audience_unreadable` in the
        beat's own return and in one log line only), no signed-in console
        read names the notice, and a named human can close the card. Every
        signed person is then carried by nobody and no operator is told.
        Built by rows, because no product writer seals an unreadable
        pointer: the condition is a record this repository did not write,
        which is why this is OPEN and not blocking.
        EXPECTED_FAILURE: #844, a clock-ended dispatch whose signed audience cannot be read is named to a signed-in operator (a person-grain or notice-grain row on the console) or holds its card, so nobody is closed over unseen
        EXPECTED_FAILURE_PATH: packages/spine/notify/lifecycle.py
        EXPECTED_FAILURE_PATH: packages/spine/notify/restore_reach.py
        EXPECTED_FAILURE_PATH: packages/spine/console/holds.py
        EXPECTED_FAILURE_PATH: packages/spine/console/escalation_read.py
        """
        node, tag = self._hall()
        signed = f"{tag}-signed"
        self._member(node, signed, sms="+12015550164")
        card = self._card()
        draft = self._draft(node, card)
        withdraw_notice(self.conn, tenant_id=T, notice_id=draft,
                        actor_ref=NAMED, reason="superseded by the send below")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, "
                "approver_ref, reason, rendering_hash, artifact) VALUES "
                "(%s,%s,%s,'the outage affects the hall',%s,%s::jsonb) "
                "RETURNING approval_id",
                (T, card, NAMED, b"\x00",
                 json.dumps({"snapshot_id": "ex1r2-not-a-snapshot"})))
            approval = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
                "state, owner_ref, approval_id, expiry) VALUES "
                "(%s,%s,0,'dispatching',%s,%s,clock_timestamp()) "
                "RETURNING notice_id::text", (T, card, OWNER, approval))
            notice = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state) VALUES "
                "(%s,%s,%s,'sms','+12015550164','sending')",
                (T, notice, signed))
        w = self._app("ex1r2-unreadable")
        out = worker.beat(w, tenant_id=T, adapter=Carrier({}),
                          email_adapter=Mail(), now=NOW)
        self.assertEqual(self._state(notice), "dispatch_expired")
        self.assertEqual(self._slots(card), ["served"])
        self.assertEqual(out["last_inch"].get("unreadable_notices"), 1, out)

        told = bool(self._follow_up(notice))
        holds = self._get(f"/api/console/cards/{card}/holds")
        named = notice in json.dumps(holds)
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/not-campus",
                             json={"reason": "a contractor's line, not ours"})
        closed = r.status_code == 200
        self.assertTrue(
            told or named or not closed,
            "a dispatch the clock ended over a signed audience the record "
            "cannot read: its slot was served, nobody was tasked, no "
            "console read names the notice, and a named human closed the "
            f"card over them (escalations: {told}, holds: {named}, "
            f"not-campus: {r.status_code})")


if __name__ == "__main__":
    unittest.main()
