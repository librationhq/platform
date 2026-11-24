"""EX1 (#483), ATTACKED (round one): what the CARD says, and lets a human
seal, about an audience whose dispatch reached people and then expired.

Two defects, each driven through the product's own entries with the worker
connected as the application's runtime role (`spine_app`, 0116): a notice
approved by a signed-in fictional seat, the worker's real beat, the stand-in
carrier holding one recipient's message in flight while the expiry is brought
to the database's clock and a SECOND worker's lifecycle organ ends the
dispatch (`dispatch_expired`), with another recipient already accepted (at
the bar, sealed in the end's `reached_at_end`).

  (1) the case room's holds read hands the screen the same card as for a
      notice that never went out, so Holds.tsx prints "this campus has not
      told these people and has not said why not" with the discharge act
      beneath it;
  (2) the store seals that discharge — the un-served audience's permanent
      seal — over the audience the dispatch told.

State is held by construction (a provider call that has not returned, and
rows), never by speed. Fixtures are fictional (555-01xx, example.edu).
"""
import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.provider import (  # noqa: E402
    SendAmbiguous, SendRefused)
from packages.spine.tests import db_util  # noqa: E402

T = db_util.TENANT
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
RELEASE = "dispatch-expiry-attack-graph/v1"
SEAT = {"handle": "dean-rivera", "password": "meridian-sandbox"}
REASON = "dispatch_expired"
APP_LOGIN = "ex1att_gate_a"
APP_PASSWORD = "ex1att-fictional"


class Carrier:
    """The stand-in SMS carrier. `fates` maps an endpoint to what the wire
    does with it: `accept`, `refuse`, `ambiguous`, or a callable run INSIDE
    the provider call (the bytes handed over, the answer not yet back)
    before it accepts. `listed` is the provider's message list the
    reconciler reads."""
    wire = "fake"

    def __init__(self, fates):
        self.fates, self.sent, self.listed = fates, [], {}

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        fate = self.fates.get(endpoint, "accept")
        if fate == "refuse":
            raise SendRefused("the carrier refused this number")
        if fate == "ambiguous":
            raise SendAmbiguous("the transport died after the bytes left")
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


class DispatchExpiryAttack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ)
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T
        os.environ["SPINE_SESSION_SECRET"] = "dispatch-expiry-attack-secret"
        cls.conn = cls._connect("ex1att-owner")
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (fixture)',"
                "'2026-08-10','the dispatch-expiry attack campus')",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"ex1att"}'))
            # THE APPLICATION'S RUNTIME ROLE, logging in as Gate A grants it
            # (0116: NOSUPERUSER NOBYPASSRLS). A login role that is a member
            # of spine_app and SETs it, so every privilege and policy is
            # spine_app's own.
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

    _n = 0

    def _hall(self):
        type(self)._n += 1
        node = f"space-ex1att-{self._n:03d}"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class,"
                " provenance) VALUES (%s,%s,%s,%s,'space',%s,'asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}')",
                (T, RELEASE, self.ontology, node, f"Attack Hall {self._n}"))
        return node, f"x{self._n:02d}"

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

    def _draft(self, node):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) "
                        "VALUES (%s,'triaged') RETURNING card_id::text", (T,))
            card = cur.fetchone()[0]
        d = assess_and_draft(self.conn, tenant_id=T, card_id=card,
                             entities=[node], owner_ref="ops-lead", now=NOW,
                             urgency="urgent")
        return card, str(d["notice_id"])

    def _sign_in(self):
        self.client.cookies.clear()
        self.addCleanup(self.client.cookies.clear)
        r = self.client.post("/api/console/session/login", json=SEAT)
        self.assertEqual(r.status_code, 200, r.text)

    def _escalations(self, notice):
        self._sign_in()
        r = self.client.get("/api/console/escalations")
        self.assertEqual(r.status_code, 200, r.text)
        return {e["member_ref"]: (e["reason"], e["notice_state"],
                                  e["task_id"])
                for e in r.json()["escalations"]
                if e["notice_id"] == notice}

    def _state(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE tenant_id=%s "
                        "AND notice_id=%s", (T, notice))
            return cur.fetchone()[0]

    def _legs(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_ref, channel, delivery_id::text, "
                        "state, receipt_ref FROM spine.delivery_projections "
                        "WHERE tenant_id=%s AND notice_id=%s", (T, notice))
            return {(r[0], r[1]): r[2:] for r in cur.fetchall()}

    def _seal(self, card, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "tenant_id=%s AND card_id=%s AND "
                        "literal='notice.expired' AND "
                        "payload->>'notice_id'=%s", (T, card, notice))
            return [p for (p,) in cur.fetchall()]

    def _beat(self, conn, carrier, mail):
        out = worker.beat(conn, tenant_id=T, adapter=carrier,
                          email_adapter=mail, now=NOW)
        for organ in ("lifecycle", "last_inch"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        return out

    def _expire_on_the_db_clock(self, notice, as_conn):
        """The injected clock: the notice's own expiry is brought to the
        database's clock, and a SECOND worker's lifecycle organ runs on its
        own connection, while the first worker's provider call is open."""
        def during():
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.notices SET expiry = "
                            "clock_timestamp() WHERE tenant_id = %s "
                            "AND notice_id = %s", (T, notice))
            out = worker._expire(as_conn, tenant_id=T)
            self.assertEqual(out.get("dispatch_expired"), 1, out)
        return during

    # ── fixtures for the narrower witnesses ───────────────────────────────
    def _expired_with_one_reached(self, conn):
        """Through the product's road: one person's SMS is ACCEPTED (at the
        bar) before the end, a second's is in the carrier's hands when the
        expiry reaches the database's clock and a second worker ends the
        dispatch. Returns (card, notice, reached_ref, in_flight_ref)."""
        node, tag = self._hall()
        reached, flying = f"{tag}-a-reached", f"{tag}-b-flying"
        self._member(node, reached, sms="+15550121")
        self._member(node, flying, sms="+15550122")
        card, notice = self._draft(node)
        self._sign_in()
        r = self.client.post(f"/api/console/notices/{notice}/approve",
                             json={"reason": "the outage affects the hall"})
        self.assertEqual(r.status_code, 200, r.text)
        carrier = Carrier({"+15550122": self._expire_on_the_db_clock(
            notice, self._app(f"ex1att-ender-{tag}"))})
        self._beat(conn, carrier, Mail())
        self.assertEqual(self._state(notice), "dispatch_expired")
        legs = self._legs(notice)
        (seal,) = self._seal(card, notice)
        self.assertEqual(seal["reached_at_end"], [legs[(reached, "sms")][0]])
        return card, notice, reached, flying

    def _holds(self, card):
        self._sign_in()
        r = self.client.get(f"/api/console/cards/{card}/holds")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    # ── the case room's holds, for an audience the dispatch DID tell ──────
    def test_the_holds_read_tells_an_expired_dispatch_from_one_never_sent(
            self):
        """Holds.tsx renders an `unserved` slot with no notice standing on
        it as *"obligation · a notice is still owed"* and *"this campus has
        not told these people and has not said why not"*, with `Hold to
        discharge the obligation` beneath it (`AudienceRow`, `live` false).
        Before #483 that shape meant exactly what it says: no notice on the
        slot ever went out (a draft withdrawn or rejected). Since #483 a
        DISPATCH that told people and then expired leaves its slot
        `unserved` with nothing standing — so the screen, a function of this
        read, must be handed something that tells the two apart, or it
        prints the same sentence over a card whose record proves a person
        on that slot was reached and says why the rest were not."""
        app = self._app("ex1att-holds-worker")
        told_card, _, _, _ = self._expired_with_one_reached(app)
        # the true case of the sentence: a notice drafted and withdrawn
        node, tag = self._hall()
        self._member(node, f"{tag}-never", sms="+15550123")
        never_card, never_notice = self._draft(node)
        from packages.spine.notify.lifecycle import withdraw_notice
        withdraw_notice(self.conn, tenant_id=T, notice_id=never_notice,
                        actor_ref="dean-rivera",
                        reason="drafted for the wrong hall")
        self.assertEqual(self._state(never_notice), "withdrawn")

        def shape(holds):
            # ids and clocks are not what the screen branches on
            out = {k: v for k, v in holds.items() if k != "card_id"}
            out["in_flight"] = [{"audience_idx": n["audience_idx"],
                                 "state": n["state"]}
                                for n in holds["in_flight"]]
            out["open_tasks"] = len(holds["open_tasks"])
            return out

        told, never = self._holds(told_card), self._holds(never_card)
        self.assertIn({"audience_idx": 0, "status": "unserved"},
                      told["unserved"])
        self.assertNotEqual(
            shape(told), shape(never),
            "the case room's holds read hands the screen the SAME card for "
            "a dispatch that reached a person before it expired as for a "
            "notice that never went out, so the operator reads 'this campus "
            "has not told these people and has not said why not' (with the "
            "discharge act beneath it) over people the record proves were "
            "told, and over an end whose seal says why the rest were not")

    def test_the_un_served_discharge_is_not_sealed_over_an_audience_its_dispatch_told(
            self):
        """`protect.py`'s own law: SERVED and DISCHARGED are two different
        facts, *"an operator whose notice genuinely reached people would
        have had to seal a DISCHARGE over it, which is a false record
        wearing a lawful word"*, and §5.9's G-1 as it quotes it: *"a
        DISPATCHED audience receives a `corrected` final update …; an
        UN-SERVED audience is discharged only by the ratifying human's
        per-audience seal"*. The seal is permanent. Before #483 a dispatched
        audience could not be `unserved` with nothing in flight (it ended
        served), so the CAS's two predicates were enough. `dispatch_expired`
        leaves a DISPATCHED audience `unserved` with nothing in flight, and
        the discharge — the only act the case room offers on it — lands."""
        app = self._app("ex1att-discharge-worker")
        card, notice, reached, flying = self._expired_with_one_reached(app)
        self._sign_in()
        r = self.client.post(
            f"/api/console/cards/{card}/audiences/0/discharge",
            json={"reason": "the campus never told them; the outage is over"})
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "tenant_id=%s AND card_id=%s AND "
                        "literal='protect.obligation_discharged'", (T, card))
            sealed = cur.fetchone()[0]
        self.assertEqual(
            (r.status_code == 200, sealed), (False, 0),
            "the un-served discharge was sealed, permanently, over an "
            "audience whose dispatch reached a person before it expired "
            f"(the end's own seal lists that person's delivery): {r.text}")


if __name__ == "__main__":
    unittest.main()
