"""EX1 (#483), design A (the founder's decision of 2026-11-24): A DISPATCH
THE CLOCK ENDS SERVES ITS AUDIENCE, AND EVERY PERSON IT DID NOT REACH IS
CARRIED BY A NAMED HUMAN'S LAST INCH. Read from the receiving side: the
operator's signed-in console and the member's own page.

*"The obligation to the audience ends with the notice, as it does today when
any notice expires, and every person the record does not show reached is
carried by a named human's last inch."* The audience's slot ends `served` at
that end, exactly as when a notice expires after its dispatch finished; each
signed person not shown reached at the end gets a follow-up under
`dispatch_expired`; people whose queued messages were withdrawn at the end
are tasked too.

Failure modes, named before these tests and the code were written
(`ex1/r4/FAILURE-MODES.md` in the session's scratch carries the table):
  (F1) the case room still offers a told audience as never told (the
       reviewer's finding 1);
  (F2) the discharge seals "never owed" over a told audience (finding 2),
       in the worst case too, when nobody was reached;
  (F3) the slot serves but a person not shown reached is not carried:
       no row, a queued row withdrawn at the end, a row in flight;
  (F4) a card is left that no person and no clock can move, or a routed
       card's protect track stays `guiding` with every obligation met;
  (F5) the serve re-spells a slot a named human DISCHARGED;
  (F7) the end's seal says `served` (false, or misread as reach);
  (F8) a live card's confession that the clock ends leaves its fresh slot
       owed;
  (F11) the operator cannot tell, person by person, an attempted send from
       a reach the end proved, nor who owes each follow-up.

The worker connects as the application's runtime role (`spine_app`, 0116),
logging in as Gate A grants it, as the reviewer's own witnesses do. State is
held by construction (rows, or a provider call that has not returned), never
by speed. Fixtures are fictional (555-01xx, example.edu).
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
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.confession import (  # noqa: E402
    compose_and_approve_confession, mint_correction_audience)
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.lifecycle import withdraw_notice  # noqa: E402
from packages.spine.notify.send import record_dlr  # noqa: E402
from packages.spine.notify.provider import (  # noqa: E402
    SendAmbiguous, SendRefused)
from packages.spine.tests import db_util  # noqa: E402

T = db_util.TENANT
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
RELEASE = "dispatch-expiry-serves-graph/v1"
NAMED = "dean-rivera"
SEAT = {"handle": NAMED, "password": "meridian-sandbox"}
OWNER = "ops-lead"
REASON = "dispatch_expired"
APP_LOGIN = "ex1srv_gate_a"
APP_PASSWORD = "ex1srv-fictional"
#: 0003's routed shape, as `test_lifecycle.py` seats it: drafting moves its
#: protect track to `guiding`
ROUTED = ("active", "owner_assigned", "impact_assessing")


class Carrier:
    """The stand-in SMS carrier (the reviewer's): `fates` maps an endpoint
    to `accept`, `refuse`, `ambiguous`, or a callable run INSIDE the
    provider call (the bytes handed over, the answer not yet back)."""
    wire = "fake"

    def __init__(self, fates):
        self.fates, self.sent = fates, []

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
        return None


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


class DispatchExpiryServes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ)
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T
        os.environ["SPINE_SESSION_SECRET"] = "dispatch-expiry-serves-secret"
        cls.conn = cls._connect("ex1srv-owner")
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (fixture)',"
                "'2026-08-10','the dispatch-expiry serving campus')",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"ex1srv"}'))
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

    _n = 0

    # ── fixtures ─────────────────────────────────────────────────────────
    def _hall(self):
        type(self)._n += 1
        node = f"space-ex1srv-{self._n:03d}"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class,"
                " provenance) VALUES (%s,%s,%s,%s,'space',%s,'asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}')",
                (T, RELEASE, self.ontology, node, f"Serving Hall {self._n}"))
        return node, f"s{self._n:02d}"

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

    def _due_dispatching(self, node, card, rows=()):
        """A notice over `node` approved by a named human, then DISPATCHING
        with its own expiry at the database's clock (due), carrying the
        delivery rows `rows` = [(ref, channel, endpoint, state)]: the state
        a dispatch the clock overtook is in, by construction."""
        notice = self._draft(node, card)
        record_approval(self.conn, tenant_id=T, notice_id=notice,
                        approver_ref=NAMED,
                        reason="the outage affects Serving Hall")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'dispatching', "
                        "expiry = clock_timestamp() WHERE tenant_id = %s "
                        "AND notice_id = %s", (T, notice))
            for ref, channel, endpoint, state, *detail in rows:
                cur.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, endpoint, state, "
                    "detail) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                    (T, notice, ref, channel, endpoint, state,
                     detail[0] if detail else None))
        return notice

    def _end_and_sweep(self, conn):
        """The beat's two organs, as the runtime role: the clock a human set
        ends the dispatch, then the last inch is derived."""
        ended = worker._expire(conn, tenant_id=T)
        self.assertGreaterEqual(ended.get("dispatch_expired", 0), 1, ended)
        self.assertNotIn("expiry_refused", ended, ended)
        swept = worker._sweep(conn, tenant_id=T, now=NOW)
        self.assertNotIn("unreadable_notices", swept, swept)
        return ended

    def _state(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE tenant_id=%s "
                        "AND notice_id=%s", (T, notice))
            return cur.fetchone()[0]

    def _track(self, card):
        """The card's protect track and its slots, in order (a table read,
        beside the routes, never instead of them)."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT protect FROM spine.cards WHERE tenant_id=%s "
                        "AND card_id=%s", (T, card))
            protect = cur.fetchone()[0]
            cur.execute("SELECT status FROM spine.audiences WHERE "
                        "tenant_id=%s AND card_id=%s ORDER BY audience_idx",
                        (T, card))
            return protect, [r[0] for r in cur.fetchall()]

    def _seal(self, card, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "tenant_id=%s AND card_id=%s AND "
                        "literal='notice.expired' AND "
                        "payload->>'notice_id'=%s", (T, card, notice))
            (seal,) = [p for (p,) in cur.fetchall()]
        return seal

    def _discharges(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "tenant_id=%s AND card_id=%s AND "
                        "literal='protect.obligation_discharged'", (T, card))
            return cur.fetchone()[0]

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

    def _holds(self, card):
        return self._get(f"/api/console/cards/{card}/holds")

    def _disposition(self, card):
        return self._get(f"/api/console/cards/{card}/late-disposition")

    def _follow_up(self, notice):
        """`{member_ref: (reason, notice_state, owner, harm, task_id)}`:
        the open last inch on `notice`, as the signed-in seat reads it."""
        return {e["member_ref"]: (e["reason"], e["notice_state"],
                                  e["notice_owner_ref"],
                                  e["notice_harm_correction"], e["task_id"])
                for e in self._get("/api/console/escalations")["escalations"]
                if e["notice_id"] == notice}

    def _carrier_delivered(self, notice, ref):
        """The carrier's report that `ref`'s text on `notice` was
        delivered. Since #512 (ruling 161) only this earns `gateway_accepted`,
        the rung that counts as reached; the provider's accept is
        `dispatched`. SMS-1 has no carrier door, so the report enters at the
        store (`record_dlr(channel="sms")`), as SMS-1's own witnesses do."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT receipt_ref FROM spine.delivery_projections "
                        "WHERE tenant_id=%s AND notice_id=%s AND "
                        "recipient_ref=%s AND channel='sms'",
                        (T, notice, ref))
            (receipt,) = cur.fetchone()
        record_dlr(self.conn, tenant_id=T, provider_ref=receipt,
                   status="delivered", channel="sms")

    def _expire_mid_flight(self, notice, as_conn, delivered=()):
        """The injected clock (the reviewer's): the notice's own expiry is
        brought to the database's clock and a SECOND worker's lifecycle
        organ ends the dispatch while this provider call is open. First the
        carrier reports `delivered` for each ref already sent, so those
        people are AT the bar when the clock ends the dispatch."""
        def during():
            for ref in delivered:
                self._carrier_delivered(notice, ref)
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.notices SET expiry = "
                            "clock_timestamp() WHERE tenant_id = %s "
                            "AND notice_id = %s", (T, notice))
            out = worker._expire(as_conn, tenant_id=T)
            self.assertEqual(out.get("dispatch_expired"), 1, out)
        return during

    def _beat(self, conn, carrier, mail):
        out = worker.beat(conn, tenant_id=T, adapter=carrier,
                          email_adapter=mail, now=NOW)
        for organ in ("lifecycle", "last_inch"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        return out

    def _approved_through_the_route(self, node):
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
        return card, notice

    # ── (F1) the case room ───────────────────────────────────────────────
    def test_a_told_audience_is_not_offered_as_never_told_and_a_never_told_one_still_is(
            self):
        """The reviewer's finding 1, as its claim: the case room's holds
        read must tell a dispatch that reached a person before its clock
        ended it from a notice that never went out. Through the whole road:
        one person's SMS is accepted and the carrier reports it delivered
        (since #512 that report, not the accept, is reach), a second's is in
        the carrier's hands when the clock ends the dispatch. The told card
        carries NO owed
        audience and nothing in flight (Holds.tsx then has no row to print
        "this campus has not told these people" on, and no discharge to
        offer); the never-told card, a draft withdrawn, still carries its
        owed slot, which is that sentence's true case."""
        app = self._app("ex1srv-f1-worker")
        node, tag = self._hall()
        reached, flying = f"{tag}-a-reached", f"{tag}-b-flying"
        self._member(node, reached, sms="+12015550141")
        self._member(node, flying, sms="+12015550142")
        told, notice = self._approved_through_the_route(node)
        self._beat(app, Carrier({"+12015550142": self._expire_mid_flight(
            notice, self._app("ex1srv-f1-ender"), delivered=[reached])}),
            Mail())
        self.assertEqual(self._state(notice), "dispatch_expired")
        self.assertEqual(len(self._seal(told, notice)["reached_at_end"]), 1)

        node2, tag2 = self._hall()
        self._member(node2, f"{tag2}-never", sms="+12015550143")
        never = self._card()
        never_notice = self._draft(node2, never)
        withdraw_notice(self.conn, tenant_id=T, notice_id=never_notice,
                        actor_ref=NAMED, reason="drafted for the wrong hall")

        holds = self._holds(told)
        self.assertEqual((holds["unserved"], holds["in_flight"]), ([], []),
                         "the case room offers an audience the dispatch "
                         "told as one this campus never told (F1)")
        self.assertEqual(self._holds(never)["unserved"],
                         [{"audience_idx": 0, "status": "unserved"}],
                         "a notice that never went out no longer holds its "
                         "audience owed")
        (slot,) = self._disposition(told)["audiences"]
        self.assertEqual((slot["status"], slot["dispatch_class"]),
                         ("served", "lifecycle_dispatched"))
        # the people the end did not show reached are carried, by name
        self.assertEqual({m: v[:3] for m, v in
                          self._follow_up(notice).items()},
                         {flying: (REASON, "dispatch_expired", OWNER)})

    # ── (F2, F3, F7) nobody reached ──────────────────────────────────────
    def test_nobody_reached_still_serves_the_slot_tasks_every_signed_person_and_refuses_the_discharge(
            self):
        """The worst case design A must hold: nobody was reached at the
        end. One person's SMS was still queued (withdrawn at the end, never
        sent), one's was in the carrier's hands (`sending`), one had no row
        minted at all. The slot serves; every one of the three is a named
        human's last inch under `dispatch_expired`; the discharge — "never
        told, no longer owed" — is refused and nothing is sealed; and the
        end's own seal says what is known (from, to, the clock, the reach it
        proved: none, the rows it withdrew) and nothing it is not (`served`
        is not a word the seal carries)."""
        app = self._app("ex1srv-f2-worker")
        node, tag = self._hall()
        queued, sending, norow = (f"{tag}-a-queued", f"{tag}-b-sending",
                                  f"{tag}-c-norow")
        self._member(node, queued, sms="+12015550144")
        self._member(node, sending, sms="+12015550145")
        self._member(node, norow, email=f"{tag}-c@example.edu")
        card = self._card()
        notice = self._due_dispatching(node, card, rows=[
            (queued, "sms", "+12015550144", "queued"),
            (sending, "sms", "+12015550145", "sending")])
        self._end_and_sweep(app)
        self.assertEqual(self._state(notice), "dispatch_expired")

        self.assertEqual({m: v[:3] for m, v in
                          self._follow_up(notice).items()},
                         {queued: (REASON, "dispatch_expired", OWNER),
                          sending: (REASON, "dispatch_expired", OWNER),
                          norow: (REASON, "dispatch_expired", OWNER)},
                         "a signed person the end did not show reached is "
                         "carried by nobody (F3)")
        holds = self._holds(card)
        self.assertEqual((holds["unserved"], holds["in_flight"]), ([], []))
        self._sign_in()
        r = self.client.post(
            f"/api/console/cards/{card}/audiences/0/discharge",
            json={"reason": "the campus never told them; the outage is over"})
        self.assertEqual((r.status_code, self._discharges(card)), (409, 0),
                         "the discharge sealed 'never told' over an audience "
                         f"a dispatch was sent to (F2): {r.text}")
        self.assertIn("already 'served'", r.json()["detail"])
        (slot,) = self._disposition(card)["audiences"]
        self.assertEqual((slot["status"], slot["discharged_by"]),
                         ("served", None))

        seal = self._seal(card, notice)
        self.assertNotIn("served", seal,
                         "the end's seal carries `served` (F7)")
        self.assertEqual(
            {k: seal[k] for k in ("from_state", "to_state",
                                  "reached_at_end", "held_rows_withdrawn")},
            {"from_state": "dispatching", "to_state": "dispatch_expired",
             "reached_at_end": [], "held_rows_withdrawn": 1})
        self.assertIn("expiry", seal)

    # ── (F4) nothing is left that no person and no clock can move ────────
    def test_a_card_the_clock_ended_can_be_moved_by_a_named_human_and_a_guiding_track_completes(
            self):
        """A triaged card whose only notice the clock ended mid-dispatch is
        not held: a named operator's own exit (`not-campus`) is admitted
        through the console, where an owed slot would refuse it with
        nothing able to serve or discharge that slot. And a routed card
        whose protect track is `guiding` completes it at the end, in the
        same act, as `expired` does."""
        app = self._app("ex1srv-f4-worker")
        node, tag = self._hall()
        self._member(node, f"{tag}-a", sms="+12015550146")
        triaged = self._card()
        self._due_dispatching(node, triaged, rows=[
            (f"{tag}-a", "sms", "+12015550146", "sending")])
        node2, tag2 = self._hall()
        self._member(node2, f"{tag2}-a", sms="+12015550147")
        routed = self._card(ROUTED)
        notice2 = self._due_dispatching(node2, routed)
        self.assertEqual(self._track(routed), ("guiding", ["unserved"]))
        self._end_and_sweep(app)

        self._sign_in()
        r = self.client.post(f"/api/console/cards/{triaged}/not-campus",
                             json={"reason": "a contractor's line, not ours"})
        self.assertEqual(r.status_code, 200,
                         "a named human cannot move a card whose dispatch "
                         f"the clock ended (F4): {r.text}")
        self.assertEqual(self._state(notice2), "dispatch_expired")
        self.assertEqual(self._track(routed), ("protect_complete", ["served"]),
                         "the end served the routed card's only slot and its "
                         "track stayed `guiding` (F4)")
        holds = self._holds(routed)
        self.assertEqual((holds["unserved"], holds["in_flight"]), ([], []))

    # ── (F5) a discharge is a named human's, and stays so ────────────────
    def test_a_discharged_slot_is_never_respelled_served_by_the_clock(self):
        """No product act discharges a slot whose notice is in flight
        (`protect.py`'s CAS) or approves one toward a discharged slot
        (`record_approval`), so this state is built by rows: a dispatching
        notice on a slot a named human discharged. When the clock ends the
        dispatch, the slot stays `discharged`, under that human's name: the
        serve moves only an `unserved` slot (F5)."""
        app = self._app("ex1srv-f5-worker")
        node, tag = self._hall()
        self._member(node, f"{tag}-a", sms="+12015550148")
        card = self._card()
        self._due_dispatching(node, card)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.audiences SET status = 'discharged', "
                        "discharge_reason = 'the hall was empty all week', "
                        "discharged_by = %s WHERE tenant_id = %s AND "
                        "card_id = %s AND audience_idx = 0", (NAMED, T, card))
        self._end_and_sweep(app)
        (slot,) = self._disposition(card)["audiences"]
        self.assertEqual((slot["status"], slot["discharged_by"],
                          slot["discharge_reason_recorded"]),
                         ("discharged", NAMED, True),
                         "the clock re-spelled a named human's discharge as "
                         "a machine's serve (F5)")

    # ── (F8) a live card's confession ────────────────────────────────────
    def _witnessed_selector(self):
        """#736: the seat that selected the confession's window, sealed in
        its approval (`test_confession_told_first`'s own helper)."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT operator_id::text FROM spine.operators "
                "WHERE tenant_id = %s AND handle = %s", (T, NAMED))
            return {"operator_id": cur.fetchone()[0], "handle": NAMED}

    def test_a_live_confession_that_the_clock_ends_serves_its_fresh_slot_and_tasks_the_harmed(
            self):
        """On a LIVE card a confession seats a fresh owed slot and puts a
        completed track back to `guiding` (`audience_added`). When the
        confession's own clock ends its dispatch, that slot serves and the
        track completes again, as a confession that finished and expired
        does; the harmed person is a named human's last inch, marked as a
        harm correction on the seat."""
        app = self._app("ex1srv-f8-worker")
        node, tag = self._hall()
        harmed = f"{tag}-harmed"
        self._member(node, harmed, sms="+12015550149")
        card = self._card(ROUTED)
        notice = self._draft(node, card)
        record_approval(self.conn, tenant_id=T, notice_id=notice,
                        approver_ref=NAMED,
                        reason="the outage affects Serving Hall")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'dispatching', "
                        "expiry = now() + interval '7 days' WHERE "
                        "tenant_id = %s AND notice_id = %s", (T, notice))
            cur.execute("UPDATE spine.notices SET state = 'notice_active' "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (T, notice))
        self._sign_in()
        r = self.client.post(f"/api/console/notices/{notice}/resolve",
                             json={"reason": "the lifts are back"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._track(card), ("protect_complete", ["served"]))
        snapshot = mint_correction_audience(
            self.conn, tenant_id=T, card_id=card,
            corrected_notice_id=notice, harmed_recipients=[harmed])
        confession = compose_and_approve_confession(
            self.conn, tenant_id=T, card_id=card,
            confession_snapshot_id=snapshot, approver_ref=NAMED,
            reason="the notice sent residents toward the closed stair",
            # #736: the seat that selected the window, sealed with it
            authorizer=self._witnessed_selector(),
            expiry=datetime.now(timezone.utc) + timedelta(days=2))
        self.assertEqual(self._track(card), ("guiding", ["served", "unserved"]))
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'dispatching', "
                        "expiry = clock_timestamp() WHERE tenant_id = %s "
                        "AND notice_id = %s", (T, confession))
        self._end_and_sweep(app)
        self.assertEqual(self._state(str(confession)), "dispatch_expired")
        self.assertEqual(self._track(card),
                         ("protect_complete", ["served", "served"]),
                         "the confession's fresh slot stayed owed after its "
                         "clock ended it (F8)")
        holds = self._holds(card)
        self.assertEqual((holds["unserved"], holds["in_flight"]), ([], []))
        # the confession's accountable owner is the human who approved it
        # (`compose_and_approve_confession`), not the first notice's
        self.assertEqual({m: v[:4] for m, v in
                          self._follow_up(str(confession)).items()},
                         {harmed: (REASON, "dispatch_expired", NAMED, True)})

    # ── (F11) the goal's own question ────────────────────────────────────
    def test_the_operator_tells_an_attempt_from_a_reach_person_by_person_and_sees_who_owes_each(
            self):
        """When a notice's own clock ends its dispatch, can the operator
        tell an attempted send from a confirmed reach, person by person, and
        see who owes each follow-up? Through the whole road, as the
        runtime role: the carrier accepts one SMS and reports it delivered
        before the end (at the bar, sealed as the end's reach; since #512 the
        report, not the accept, earns it), refuses one, answers one
        ambiguously, and holds one in its hands while the clock ends the
        dispatch; one person's mail reaches only our own ESP; one person has
        no contact. The provider's late accept of the text in flight lands
        (`dispatched`), then the carrier's late "delivered" for it
        (`gateway_accepted`). On the signed-in seat: every person the end
        did not show reached is listed, under `dispatch_expired` (whose
        approved sentence says the record does not confirm reach), with the
        notice's accountable owner; the reached person is not; the card's
        ladder shows the attempted rungs, none of them claiming a read; the
        member's own page says the notice has expired; and a named human's
        walk takes that person off the seat, recorded under their name."""
        app = self._app("ex1srv-f11-worker")
        node, tag = self._hall()
        people = {
            "reached": (f"{tag}-a-reached", "+12015550150"),
            "refused": (f"{tag}-b-refused", "+12015550151"),
            "ambiguous": (f"{tag}-c-ambiguous", "+12015550152"),
            "flying": (f"{tag}-d-flying", "+12015550153"),
        }
        for ref, phone in people.values():
            self._member(node, ref, sms=phone)
        mail_ref, nobody = f"{tag}-e-mail", f"{tag}-f-nocontact"
        self._member(node, mail_ref, email=f"{tag}-e@example.edu")
        self._member(node, nobody)
        card, notice = self._approved_through_the_route(node)
        carrier = Carrier({
            people["refused"][1]: "refuse",
            people["ambiguous"][1]: "ambiguous",
            people["flying"][1]: self._expire_mid_flight(
                notice, self._app("ex1srv-f11-ender"),
                delivered=[people["reached"][0]])})
        self._beat(app, carrier, Mail())
        self.assertEqual(self._state(notice), "dispatch_expired")
        # the provider's answer to the bytes in flight at the end lands
        # late, at `dispatched` (#512), and then the carrier's late report
        def flying_row():
            with self.conn.cursor() as cur:
                cur.execute("SELECT state FROM spine.delivery_projections "
                            "WHERE tenant_id=%s AND notice_id=%s AND "
                            "recipient_ref=%s AND channel='sms'",
                            (T, notice, people["flying"][0]))
                return cur.fetchone()[0]
        self.assertEqual(flying_row(), "dispatched",
                         "the late accept was not recorded")
        self._carrier_delivered(notice, people["flying"][0])
        self.assertEqual(flying_row(), "gateway_accepted",
                         "the late carrier report was not recorded")
        worker._sweep(app, tenant_id=T, now=NOW)

        owed = self._follow_up(notice)
        not_reached = {people[k][0] for k in ("refused", "ambiguous",
                                              "flying")} | {mail_ref, nobody}
        self.assertEqual({m: v[:3] for m, v in owed.items()},
                         {m: (REASON, "dispatch_expired", OWNER)
                          for m in not_reached},
                         "person by person, the seat does not show who the "
                         "end proved reached and who is owed, or who owns it")
        self.assertNotIn(people["reached"][0], owed)
        (shown,) = [n for n in self._get(
            f"/api/console/cards/{card}/notices")["notices"]
            if n["notice_id"] == notice]
        self.assertEqual((shown["state"], shown["owner_ref"]),
                         ("dispatch_expired", OWNER))
        rungs = {(d["channel"], d["state"]): (d["count"], d["honesty"],
                                              d["claims_read"])
                 for d in shown["deliveries"]}
        self.assertEqual(rungs[("sms", "gateway_accepted")],
                         (2, "presumed", False))
        self.assertEqual(rungs[("sms", "failed")], (1, "did_not_go", False))
        self.assertFalse(any(c for _, _, c in rungs.values()),
                         "a rung claims a read")
        with self.conn.cursor() as cur:
            cur.execute("SELECT page_token FROM spine.delivery_projections "
                        "WHERE tenant_id=%s AND notice_id=%s AND "
                        "recipient_ref=%s AND channel='email'",
                        (T, notice, mail_ref))
            token = cur.fetchone()[0]
        page = self.client.get(f"/n/{token}")
        self.assertEqual(page.status_code, 200, page.text)
        self.assertIn("This notice has expired.", page.text)

        task = owed[people["flying"][0]][4]
        self._sign_in()
        r = self.client.post(f"/api/console/escalations/{task}/resolve",
                             json={"reason": "called the resident; they had "
                                             "the message"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertNotIn(people["flying"][0], self._follow_up(notice))
        walked = [t for t in self._disposition(card)["last_inch"]
                  if t["task_id"] == task]
        self.assertEqual([(t["resolved_by"], t["evidence"]) for t in walked],
                         [(NAMED, "human_claim")])


    # ── (W11) a text in flight under ruling 161 when the clock ends it ────
    def _tasks(self, notice):
        """`{member_ref: (task rows, restore_reach.opened seals, reasons)}`
        on `notice`: the record's own count of follow-ups, beside the
        signed seat's list."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT member_ref, count(*), "
                        "array_agg(DISTINCT reason) FROM "
                        "spine.restore_reach_tasks WHERE tenant_id=%s AND "
                        "notice_id=%s GROUP BY member_ref", (T, notice))
            tasks = {m: (n, sorted(r)) for m, n, r in cur.fetchall()}
            cur.execute("SELECT payload->>'member_ref', count(*) FROM "
                        "spine.event_staging WHERE tenant_id=%s AND "
                        "literal='restore_reach.opened' AND "
                        "payload->>'notice_id'=%s GROUP BY 1", (T, notice))
            seals = dict(cur.fetchall())
        return {m: (tasks.get(m, (0, []))[0], seals.get(m, 0),
                    tasks.get(m, (0, []))[1])
                for m in set(tasks) | set(seals)}

    def test_w11_a_text_the_provider_took_and_no_carrier_reported_is_owed_once_at_the_clocks_end(
            self):
        """W11 (#483 composed on #512). Under ruling 161 a provider's accept
        is `dispatched` and only the carrier's "delivered" counts as
        reached. Her text is taken by the provider and no carrier reports
        it; the clock ends the dispatch while a neighbour's text is in the
        provider's hands. Then the carrier's "delivered" for HER text lands,
        after the end and before the follow-ups are derived. She is not in
        the end's sealed reach; she is a `dispatch_expired` follow-up on the
        signed seat with the notice's owner, exactly once (one task row, one
        `restore_reach.opened` seal, across two sweeps); the late report is
        recorded (`gateway_accepted`) and releases nobody; the notice stays
        `dispatch_expired`, its slot `served`, and her own page says it has
        expired. The carrier's report enters at the store: SMS-1 has no
        carrier door."""
        app = self._app("ex1srv-w11-worker")
        node, tag = self._hall()
        her, flying = f"{tag}-a-taken", f"{tag}-b-flying"
        self._member(node, her, sms="+12015550160",
                     email=f"{tag}-a@example.edu")
        self._member(node, flying, sms="+12015550161")
        card, notice = self._approved_through_the_route(node)
        clock = self._expire_mid_flight(notice, self._app("ex1srv-w11-ender"))

        def during():
            # her text is with the provider, `dispatched`, no report
            with self.conn.cursor() as cur:
                cur.execute("SELECT state FROM spine.delivery_projections "
                            "WHERE tenant_id=%s AND notice_id=%s AND "
                            "recipient_ref=%s AND channel='sms'",
                            (T, notice, her))
                self.assertEqual(cur.fetchone()[0], "dispatched")
            clock()
            # after the end: the carrier says her text was delivered
            self._carrier_delivered(notice, her)
        self._beat(app, Carrier({"+12015550161": during}), Mail())
        self.assertEqual(self._state(notice), "dispatch_expired")
        legs = {}
        with self.conn.cursor() as cur:
            cur.execute("SELECT channel, delivery_id::text, state FROM "
                        "spine.delivery_projections WHERE tenant_id=%s AND "
                        "notice_id=%s AND recipient_ref=%s", (T, notice, her))
            legs = {c: (d, st) for c, d, st in cur.fetchall()}
        self.assertEqual(legs["sms"][1], "gateway_accepted",
                         "the carrier's late report was not recorded")
        seal = self._seal(card, notice)
        self.assertNotIn(legs["sms"][0], seal["reached_at_end"],
                         "a text the provider took and no carrier reported "
                         "was sealed as reached at the end")
        self.assertEqual(seal["reached_at_end"], [])
        worker._sweep(app, tenant_id=T, now=NOW)
        self.assertEqual({m: v[:3] for m, v in
                          self._follow_up(notice).items()},
                         {her: (REASON, "dispatch_expired", OWNER),
                          flying: (REASON, "dispatch_expired", OWNER)},
                         "the late report released her, or she is not on "
                         "the seat with the notice's owner")
        self.assertEqual(self._tasks(notice)[her], (1, 1, [REASON]),
                         "she is not followed up exactly once")
        self.assertEqual(self._track(card)[1], ["served"])
        self.assertEqual(self._state(notice), "dispatch_expired")
        with self.conn.cursor() as cur:
            cur.execute("SELECT page_token FROM spine.delivery_projections "
                        "WHERE tenant_id=%s AND notice_id=%s AND "
                        "recipient_ref=%s AND channel='email'",
                        (T, notice, her))
            token = cur.fetchone()[0]
        page = self.client.get(f"/n/{token}")
        self.assertEqual(page.status_code, 200, page.text)
        self.assertIn("This notice has expired.", page.text)

    # ── (C2) three rules read one clock-ended person: tasked once ────────
    def test_each_person_at_a_clocks_end_is_followed_up_once_whatever_her_legs_say(
            self):
        """Three rules in `restore_reach.py` read a person on a notice the
        clock ended mid-dispatch: EX1's (every signed person the end did
        not prove reached is a `dispatch_expired` follow-up), #871's (a leg
        her notice's end withdrew, ": never sent", is not live and opens no
        task by itself) and SMS-1's (a sibling cancelled because the carrier
        said "delivered first", and then failed, is a closed leg). Built by
        rows, the shapes the three rules read: `failed-sms` has a refused
        text (a closed leg, which alone would task her `channel_failed`) and
        a queued mail the end withdraws; `cancelled` has a text the carrier
        reported delivered and then failed and the mail it cancelled;
        `withdrawn` has only a queued mail the end withdraws. Each is
        followed up exactly once, under `dispatch_expired`, on the signed
        seat and in the record."""
        app = self._app("ex1srv-once-worker")
        node, tag = self._hall()
        failed, cancelled, withdrawn = (f"{tag}-a-failed-sms",
                                        f"{tag}-b-cancelled",
                                        f"{tag}-c-withdrawn")
        self._member(node, failed, sms="+12015550162",
                     email=f"{tag}-a@example.edu")
        self._member(node, cancelled, sms="+12015550163",
                     email=f"{tag}-b@example.edu")
        self._member(node, withdrawn, email=f"{tag}-c@example.edu")
        card = self._card()
        notice = self._due_dispatching(node, card, rows=[
            (failed, "sms", "+12015550162", "failed"),
            (failed, "email", f"{tag}-a@example.edu", "queued"),
            (cancelled, "sms", "+12015550163", "failed"),
            (cancelled, "email", f"{tag}-b@example.edu",
             "endpoint_suppressed", "cancelled: sms delivered first"),
            (withdrawn, "email", f"{tag}-c@example.edu", "queued")])
        self._end_and_sweep(app)
        worker._sweep(app, tenant_id=T, now=NOW)
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_ref, detail FROM "
                        "spine.delivery_projections WHERE tenant_id=%s AND "
                        "notice_id=%s AND channel='email' AND "
                        "recipient_ref IN (%s,%s)",
                        (T, notice, failed, withdrawn))
            for ref, detail in cur.fetchall():
                self.assertIn(": never sent", detail or "",
                              f"{ref}'s mail was not withdrawn by the end")
        self.assertEqual({m: v[:3] for m, v in
                          self._follow_up(notice).items()},
                         {m: (REASON, "dispatch_expired", OWNER)
                          for m in (failed, cancelled, withdrawn)})
        self.assertEqual(self._tasks(notice),
                         {m: (1, 1, [REASON])
                          for m in (failed, cancelled, withdrawn)},
                         "a person at the clock's end was followed up other "
                         "than exactly once, or under another reason")


class TheModelAndTheStoreServeOnTheSameEnds(unittest.TestCase):
    """(F9) The statespec and the store must agree on which notice ends
    serve an audience. `test_statespec`'s table guard catches a model change
    left ungenerated; a model edge reverted AND regenerated would describe a
    machine that leaves the slot owed while the store serves it, and
    nothing else compares the two. No database: the store's half is
    `lifecycle._ACTS` and `_SERVES`, read as data."""

    def test_every_notice_end_serves_in_the_model_exactly_when_the_store_serves(
            self):
        from packages.spine.notify.lifecycle import _ACTS, _SERVES
        from packages.spine.statespec.model import (
            Aud, Base, CardState, Notice, NoticeObj, Protect, Resolve,
            actions)
        seen = {}
        for literal, from_states, to_state, _, _ in _ACTS.values():
            for start in from_states:
                before = CardState(
                    base=Base.ACTIVE, resolve=Resolve.OWNER_ASSIGNED,
                    protect=Protect.GUIDING, audiences=(Aud.UNSERVED,),
                    notices=(NoticeObj(Notice(start), 0),))
                for act in actions():
                    if not act.guard(before):
                        continue
                    after = act.effect(before)
                    if after.notices[0].state is not Notice(to_state):
                        continue
                    seen[(start, to_state)] = after.audiences[0]
        self.assertIn(("dispatching", "dispatch_expired"), seen,
                      "the model has no edge for the clock's end of a "
                      "dispatch")
        for (start, end), slot in sorted(seen.items()):
            self.assertEqual(
                slot is Aud.SERVED, end in _SERVES,
                f"{start} -> {end}: the model leaves the slot {slot.value} "
                f"and the store {'serves' if end in _SERVES else 'does not serve'} "
                "it (F9)")


if __name__ == "__main__":
    unittest.main()
