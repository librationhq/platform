"""A FOLLOW-UP NAMES THE SEAT THAT HOLDS IT (issues #1041 and #560, first
slice; delegated decision DD-001).

When the platform fails to reach a person, the worker opens a follow-up
(`spine.restore_reach_tasks`) and a human must reach her another way. Before
this slice no follow-up named a human: the escalations read named only the
notice's owner, which on a routed notice is a duty seat of the campus graph
nobody can sign in as. DD-001: each follow-up names one console seat that can
sign in, resolved from whoever holds the owning duty at that moment, with the
on-call seat as the fallback, and that seat finds it on its own lane.

Ways it can fail, each named before the code and each witnessed below:
  (1) nobody is named: a routed notice's follow-ups name only the rota;
  (2) a person holds the duty (the card's assignee) and the rota is named;
  (3) an assignee left stuck on a closed card is named, or the seat the
      work was reassigned off, or an acknowledged assignee is passed over;
  (4) issue #560: the harmed resident whose correction her STOP withheld is
      held by nobody who can act, or by the on-call over her correction's
      authorizer;
  (5) nobody can be named, and the follow-up is dropped or stays unnamed
      after a seat can be named, or the clock is extended by the naming, or
      a beat that still finds nobody rewrites the record;
  (6) two beats at once write two holdings or two opening seals;
  (7) a holder who leaves (or turns shield) keeps holding, or the next
      naming extends the clock, or no seat is named on a beat that finds
      nobody unreached, or the lane lists the follow-up once per holding;
  (8) a shield seat, another campus's seat, or a backup the current roster
      does not name is named;
  (9) a more urgent notice gets a longer window, or the record credits the
      policy with a window the fallback set;
  (11) the record is not append-only (its deadline or its predecessor
       rewritten), or not the campus's own.
(10, the lane's words, left this change with the lane's rendering.)

The three families, each one table at the foot of this module (a rung, a
class or a key added to the code later fails its table):
  (12) who holds her follow-up: a rung of the ladder is skipped, recorded
       under another rung's basis, or outranked by a later rung;
  (13) her clock and her window: a later holding is due later than one she
       was already owed, or a class (or no class at all) gets a window or a
       source other than the policy's rule gives it;
  (14) the lane: a key it orders by is dropped or turned round.

Public entries: `POST /api/reports`, the worker's beat on the application's
own role (`spine_app`, 0116) with the tree's stand-in carrier and mail wires,
sign-in at `/api/console/session/login`, the console's assign, roster,
correction, confession, escalations and dispatch routes, and
`/webhooks/sms/inbound`. Clocks are the database's; races are held by a lock
the test holds and observed in `pg_stat_activity`. A seat leaving is an
owner write of `active = false` (`test_ask_a_named_human_attack_r1`'s
precedent). Every name, number and address is fictional (`example.edu`,
201-555-01xx).
"""
import json
import os
import pathlib
import re
import shutil
import sys
import tempfile
import threading
import time
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.types.json import Jsonb  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify import restore_reach  # noqa: E402
from packages.spine.route import resolve as route_resolve  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver  # noqa: E402
from packages.spine.tests import walk_case as case  # noqa: E402
from packages.spine.understand.health_store import DbProviderHealth  # noqa: E402
from packages.spine.window import assemble_window  # noqa: E402

T = db_util.TENANT
OTHER = "00000000-0000-4000-8000-0000000000d4"
#: The campus's domain clock (the sweep's own fixture date).
NOW = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)
CAMPUS_TZ = "America/Los_Angeles"
PASSWORD = "meridian-sandbox"           # 0092's seeded fictional seats
APPROVER, COLLEAGUE, DISPATCHER = "dean-rivera", "r-okafor", "ops-lead"
ONCALL, BACKUP = "own-oncall", "own-backup"
#: A routed notice's owner shape: a duty seat of the fictional graph (0032),
#: which no console seat holds.
DUTY = "seat-access-coordinator"
PAGER, BACKUP_PAGER = "+12015550191", "+12015550192"
URGENCIES = ("routine", "elevated", "urgent", "critical")
BOUND = 60


def _phone(n):
    """A dialable fictional number, 201-555-01xx, built at run time (the
    tree's phone law reads literals; this module holds only whole ones)."""
    return "+1" + "201" + "555" + f"{100 + n % 100:04d}"


def _daytime(moment):
    """The campus window seam (`window.assemble_window`'s shape) held at
    business hours, so no send waits on the hour the test runs
    (`test_sms_accept_is_dispatched`'s `_DAYTIME`)."""
    return "business_hours"


def _at(value):
    return datetime.fromisoformat(value) if isinstance(value, str) else value


class _WorkerDied(BaseException):
    """The worker process dying with a send in the carrier's hands: not an
    `Exception`, so no organ's catch takes it (the sweep trace's own)."""


class _Wire:
    """A stand-in carrier or mail wire that accepts everything."""
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, client_ref, body, subject=None):
        self.sent.append(endpoint)
        return f"SM-{client_ref[:12]}"

    def lookup(self, *, client_ref):
        return None


class _Campus(unittest.TestCase):
    """One fresh campus per class (db_util: one clone per class), the
    application's runtime role through a login of the class's own, and the
    console's routes through the app."""

    LOGIN = "own1041_login"

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ)
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T
        os.environ["SPINE_SESSION_SECRET"] = "follow-up-names-a-human-secret"
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True,
                                   application_name="own1041-owner")
        cls.addClassCleanup(cls.conn.close)
        cls.login = f"{cls.LOGIN}_{cls.__name__.lower()}"[:60]
        cls.login_password = "own1041-fictional"
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
            cur.execute(
                "SELECT release_id, ontology_release FROM graph.releases "
                "WHERE tenant_id = %s "
                "ORDER BY ratified_at DESC, release_id DESC LIMIT 1", (T,))
            cls.release, cls.ontology = cur.fetchone()
            cur.execute(f"DROP ROLE IF EXISTS {cls.login}")
            cur.execute(f"CREATE ROLE {cls.login} LOGIN PASSWORD "
                        f"'{cls.login_password}' NOSUPERUSER NOBYPASSRLS")
            cur.execute(f"GRANT spine_app TO {cls.login}")
        cls.addClassCleanup(cls._drop_login)
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.app, cls.TestClient = app, TestClient
        cls.clients = {}

    @classmethod
    def _drop_login(cls):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute("SELECT pg_terminate_backend(pid) FROM "
                      "pg_stat_activity WHERE usename = %s", (cls.login,))
            c.execute(f"DROP ROLE IF EXISTS {cls.login}")

    # ── connections ─────────────────────────────────────────────────────
    @classmethod
    def _app_dsn(cls):
        return db_util.DSN.replace(
            "postgres:test@", f"{cls.login}:{cls.login_password}@")

    @staticmethod
    def _login(dsn=None, **kw):
        """A raw connection (the owner's when no `dsn` is given). Every
        subclass's database is built by `setUpClass` above, which each
        subclass inherits; its connections are opened here, beside that
        build, where `test_suite_integrity` reads the two together."""
        return psycopg.connect(db_util.DSN if dsn is None else dsn, **kw)

    def _app(self, name, *, cleanup=True):
        """A connection as the product's runtime role (`worker._connect`'s
        shape: autocommit, the tenant GUC set at connect), proven to be
        `spine_app` and unprivileged."""
        conn = psycopg.connect(self._app_dsn(), autocommit=True,
                               application_name=name)
        if cleanup:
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

    def _q(self, sql, args=()):
        with self.conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall() if cur.description else None

    # ── seats, seen from their own browsers ─────────────────────────────
    @classmethod
    def _seat(cls, handle, name):
        """SEATED (no product door makes a seat): a console seat."""
        with cls.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.operators (tenant_id, handle, "
                        "display_name, password_hash) VALUES (%s, %s, %s, "
                        "crypt(%s, gen_salt('bf')))",
                        (T, handle, name, PASSWORD))

    def client(self, handle):
        if handle not in self.clients:
            browser = self.TestClient(self.app)
            type(self).addClassCleanup(browser.close)
            r = browser.post("/api/console/session/login",
                             json={"handle": handle, "password": PASSWORD})
            self.assertEqual(r.status_code, 200, r.text)
            self.clients[handle] = browser
        return self.clients[handle]

    def get(self, path, handle=APPROVER):
        r = self.client(handle).get(path)
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def owed(self, notice, handle=APPROVER):
        """The open follow-ups on `notice`, as a signed-in seat reads the
        escalations: `{member_ref: row}`."""
        return {e["member_ref"]: e
                for e in self.get("/api/console/escalations",
                                  handle)["escalations"]
                if e["notice_id"] == notice}

    def lane(self, handle):
        """`{task_id: entry}` of the follow-ups on `handle`'s dispatch lane,
        each listed once: a follow-up is one line on the lane however many
        holdings it has had."""
        listed = self.get("/api/console/dispatch", handle)["follow_ups"]
        tasks = [f["task_id"] for f in listed]
        self.assertEqual(len(tasks), len(set(tasks)),
                         "the lane lists one follow-up more than once")
        return {f["task_id"]: f for f in listed}

    def roster(self, by, primary, backup=None):
        body = {"primary_ref": primary, "primary_endpoint": PAGER}
        if backup:
            body.update(backup_ref=backup, backup_endpoint=BACKUP_PAGER)
        r = self.client(by).put("/api/console/oncall/roster", json=body)
        self.assertEqual(r.status_code, 200, r.text)

    def leave(self, handle):
        """A seat leaving: the directory's own owner write (0092: disabled,
        never deleted)."""
        self._q("UPDATE spine.operators SET active = false WHERE "
                "tenant_id = %s AND handle = %s", (T, handle))

    # ── the record, beside the screens ──────────────────────────────────
    def eligible(self):
        """The campus's active seats that are not shield seats."""
        return {h for (h,) in self._q(
            "SELECT o.handle FROM spine.operators o WHERE o.tenant_id = %s "
            "AND o.active AND o.handle NOT IN (SELECT r.handle FROM "
            "spine.operator_roles r WHERE r.tenant_id = %s AND r.role IN "
            "('shield_officer','shield_backup'))", (T, T))}

    def holdings(self, task):
        """Every holding of `task`, oldest first, as dicts."""
        cols = ("holding_id", "holder_ref", "basis", "assigned_at",
                "ack_window_minutes", "window_source", "window_policy",
                "ack_deadline", "ended_at", "ended_reason", "from_holding")
        return [dict(zip(cols, r)) for r in self._q(
            "SELECT holding_id::text, holder_ref, basis, assigned_at, "
            "ack_window_minutes, window_source, window_policy, ack_deadline, "
            "ended_at, ended_reason, from_holding::text "
            "FROM spine.last_inch_holders WHERE tenant_id = %s "
            "AND task_id = %s ORDER BY assigned_at, ended_at NULLS LAST",
            (T, task))]

    def opened_seals(self, notice):
        """`{task_id: [payload]}` of `restore_reach.opened` on `notice`."""
        out = {}
        for (p,) in self._q(
                "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
                "AND literal = 'restore_reach.opened' "
                "AND payload->>'notice_id' = %s", (T, notice)):
            out.setdefault(p["task_id"], []).append(p)
        return out

    def window_of(self, owner, urgency):
        """The window the routing policy gives `owner` at `urgency`, computed
        here from the graph in force: for each class up to `urgency`, the
        policy's named number or routing's fallback; the least of them."""
        fallback = int(route_resolve._UNGOVERNED_ACK.total_seconds() // 60)
        rel = self._q("SELECT release_id FROM graph.releases WHERE "
                      "tenant_id = %s ORDER BY ratified_at DESC, "
                      "release_id DESC LIMIT 1", (T,))[0][0]
        attrs = self._q(
            "SELECT n.attrs FROM graph.edges e JOIN graph.nodes n ON "
            "n.release_id = e.release_id AND n.node_id = e.dst_node WHERE "
            "e.release_id = %s AND e.src_node = %s AND e.edge_type = "
            "'governed_by' ORDER BY e.dst_node LIMIT 1", (rel, owner))
        named = (attrs[0][0] or {}).get("ack_minutes") or {} if attrs else {}
        return min(named.get(u, fallback)
                   for u in URGENCIES[:URGENCIES.index(urgency) + 1])

    # ── a hall, its people, a notice whose dispatch the clock ends ──────
    _n = 0

    def hall(self):
        type(self)._n += 1
        node = f"space-own1041-{self._n:03d}"
        self._q("INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,%s,'space',%s,"
                "'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (T, self.release, self.ontology, node,
                 f"Holding Hall {self._n}"))
        return node, f"h{self._n:02d}"

    def member(self, node, ref, sms=None, email=None):
        self._q("INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at)"
                " VALUES (%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
                (T, ref, node, NOW - timedelta(days=30),
                 NOW - timedelta(hours=1), NOW))
        for channel, endpoint in (("sms", sms), ("email", email)):
            if endpoint:
                self._q("INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at, opted_out) VALUES (%s,%s,%s,%s,"
                        "'sis.contacts',%s,%s,false)",
                        (T, ref, channel, endpoint,
                         NOW - timedelta(hours=1), NOW))

    def card(self):
        return self._q("INSERT INTO spine.cards (tenant_id, base, resolve, "
                       "protect) VALUES (%s,'triaged','none','none') "
                       "RETURNING card_id::text", (T,))[0][0]

    def dispatching(self, node, card, rows, owner=DUTY, urgency="urgent"):
        """A notice over `node` owned by `owner`, approved by a named human,
        then DISPATCHING with its own expiry at the database's clock, with
        the delivery rows `rows` = [(ref, channel, endpoint, state)]
        (`test_dispatch_expiry_serves`'s fixture)."""
        d = assess_and_draft(self.conn, tenant_id=T, card_id=card,
                             entities=[node], owner_ref=owner, now=NOW,
                             urgency=urgency)
        notice = str(d["notice_id"])
        record_approval(self.conn, tenant_id=T, notice_id=notice,
                        approver_ref=APPROVER,
                        reason="the outage affects the hall")
        self._q("UPDATE spine.notices SET state = 'dispatching', "
                "expiry = clock_timestamp() WHERE tenant_id = %s "
                "AND notice_id = %s", (T, notice))
        for ref, channel, endpoint, state in rows:
            self._q("INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, endpoint, state) "
                    "VALUES (%s,%s,%s,%s,%s,%s)",
                    (T, notice, ref, channel, endpoint, state))
        return notice

    def end_and_sweep(self, conn):
        ended = worker._expire(conn, tenant_id=T)
        self.assertGreaterEqual(ended.get("dispatch_expired", 0), 1, ended)
        swept = worker._sweep(conn, tenant_id=T, now=NOW)
        self.assertNotIn("unreadable_notices", swept, swept)
        return swept

    def beat(self, conn):
        """A beat with nothing newly unreached, on the application's role."""
        out = worker.beat(conn, tenant_id=T, adapter=_Wire(),
                          email_adapter=_Wire(), now=NOW)
        self.assertNotIn("last_inch", out["errors"], out["errors"])
        return out

    def plant(self, desk, policy, minutes, ratified="2026-08-05", n=None):
        """A graph release ratified after the one in force (the release in
        force from then on), in which `desk` is governed by `policy` naming
        `minutes` (`test_ungoverned_seat_clock_attack_1001`'s planting).
        `n` gives each of several releases its own id."""
        planted = f"meridian-ridge-graph/v1-{desk}" + (f"-{n}" if n else "")
        prov = Jsonb({"source_document": "own1041 fixture"})
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','own1041 fixture',"
                "%s,'a planted policy')", (planted, ratified))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,'{}')",
                (T, planted, self.ontology))
            for node, kind, attrs in (
                    (desk, "duty_seat", {}),
                    (policy, "escalation_policy",
                     {"ack_minutes": minutes, "sla_minutes": {}})):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance, attrs) VALUES "
                    "(%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s)",
                    (T, planted, self.ontology, node, kind, node, prov,
                     Jsonb(attrs)))
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs) VALUES (%s,%s,%s,"
                "'governed_by',%s,%s,'asserted_fact',%s,%s)",
                (T, planted, self.ontology, desk, policy, prov, Jsonb({})))

    def two_people(self, tag_rows=("a", "b"), owner=DUTY, urgency="urgent"):
        """A hall, two people with a queued text each, a card and its notice
        (owned by the duty seat unless `owner` says otherwise): the shape a
        dispatch the clock ended is in."""
        node, tag = self.hall()
        rows = []
        for i, t in enumerate(tag_rows):
            ref = f"own-{tag}-{t}"
            phone = _phone(self._n * 2 + i)
            self.member(node, ref, sms=phone)
            rows.append((ref, "sms", phone, "queued"))
        card = self.card()
        return card, self.dispatching(node, card, rows, owner=owner,
                                      urgency=urgency), [r[0] for r in rows]


# ── (1) and (2): the real road ─────────────────────────────────────────────
class _Road(_Campus):
    """The sweep trace's road (issue #1041's BREAK 2): a member reports
    through the public door; the worker's beat understands and routes the
    report with a scripted model and drafts a notice, its owner the routed
    duty seat (nothing planted); a named approver approves through the
    console; inside the carrier's call for one text the notice's own clock
    reaches its end and the worker dies; a new worker ends the dispatch
    `dispatch_expired` and opens the follow-ups. The on-call herself set
    the roster in her own session. `ASSIGN`: a dispatcher assigns the card
    to that seat through the assign route before the dispatch."""

    ASSIGN = None
    PEOPLE = {"own-a-mail": (None, "own-a@example.edu"),
              "own-b-text": ("+12015550193", None),
              "own-c-flight": ("+12015550194", None),
              "own-d-queued": ("+12015550195", None)}
    FLIGHT = "+12015550194"

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        for handle, name in ((ONCALL, "Own On-Call"),
                             (BACKUP, "Own Backup")):
            cls._seat(handle, name)
        with cls.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET timezone = %s WHERE "
                        "tenant_id = %s", (CAMPUS_TZ, T))
            for ref, (sms, email) in cls.PEOPLE.items():
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'role',%s,'sis.roles',"
                    "%s,%s)", (T, ref, case.OPENER, NOW - timedelta(days=30),
                               NOW - timedelta(hours=1), NOW))
                for channel, endpoint in (("sms", sms), ("email", email)):
                    if endpoint:
                        cur.execute(
                            "INSERT INTO spine.member_contacts (tenant_id, "
                            "member_ref, channel, endpoint, source, as_of, "
                            "mirrored_at) VALUES (%s,%s,%s,%s,'sis.contacts',"
                            "%s,%s)", (T, ref, channel, endpoint,
                                       NOW - timedelta(hours=1), NOW))
        lists = tempfile.mkdtemp(prefix="own1041-wires-")
        cls.addClassCleanup(shutil.rmtree, lists, True)
        cls.carrier = case.Carrier(os.path.join(lists, "carrier.jsonl"))
        cls.mail = case.Mail(os.path.join(lists, "mail.jsonl"))
        road = cls("_road")
        road._road()

    def _road(self):
        """The road, once per class (its steps are asserted where they can
        fail; what each test reads is what it left)."""
        self.roster(ONCALL, ONCALL, BACKUP)
        machine = self._app("own1041-worker-1", cleanup=False)
        window, why = assemble_window(machine, tenant_id=T)
        self.assertIsNone(why, why)
        member = self.TestClient(self.app)
        type(self).addClassCleanup(member.close)
        r = member.post("/api/reports", json={
            "reporter_ref": "own-reporter@example.edu",
            "content_text": "The Aspen west door opener will not open the "
                            "door for a wheelchair."})
        self.assertEqual(r.status_code, 200, r.text)
        card = r.json()["card_id"]
        out = worker.beat(machine, tenant_id=T, adapter=self.carrier,
                          email_adapter=self.mail,
                          understanding=self._mind(window), window_at=window,
                          now=NOW, send_clock=self._db_now())
        self.assertEqual(out["understanding"]["drafted"], 1, out)
        [n] = self.get(f"/api/console/cards/{card}/notices")["notices"]
        notice = n["notice_id"]
        if self.ASSIGN:
            r = self.client(DISPATCHER).post(
                f"/api/console/cards/{card}/assign",
                json={"assignee_ref": self.ASSIGN, "ack_minutes": 30})
            self.assertEqual(r.status_code, 200, r.text)
        r = self.client(APPROVER).post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "the people who use this entrance must be told",
                  "rendering_hash": n["rendering_hash"]})
        self.assertEqual(r.status_code, 200, r.text)

        def in_the_carriers_hands():
            self._q("UPDATE spine.notices SET expiry = clock_timestamp() "
                    "WHERE tenant_id = %s AND notice_id = %s", (T, notice))
            raise _WorkerDied("the worker process dies here")

        self.carrier.hold[self.FLIGHT] = in_the_carriers_hands
        with self.assertRaises(_WorkerDied):
            worker.beat(machine, tenant_id=T, adapter=self.carrier,
                        email_adapter=self.mail, now=NOW,
                        send_clock=self._db_now())
        machine.close()                      # the process is gone
        again = self._app("own1041-worker-2", cleanup=False)
        type(self).addClassCleanup(again.close)
        out = worker.beat(again, tenant_id=T, adapter=self.carrier,
                          email_adapter=self.mail, now=NOW,
                          send_clock=self._db_now() + timedelta(minutes=2))
        for organ in ("lifecycle", "last_inch"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        self.assertEqual(out["lifecycle"].get("dispatch_expired"), 1, out)
        type(self).card_id, type(self).notice = card, notice
        type(self).urgency = self._q(
            "SELECT urgency FROM spine.notices WHERE tenant_id = %s AND "
            "notice_id = %s", (T, notice))[0][0]

    def _db_now(self):
        return self._q("SELECT now()")[0][0]

    def _mind(self, window):
        """The scripted model (the sweep trace's): the report is the
        opener's access problem."""
        release = self.release
        app_dsn = self._app_dsn()

        def call(step, prompt, on_progress):
            base = {"rationale": "because", "confidence": 0.9}
            return {
                "u1": {**base, "campus_relevant": True,
                       "emergency_like": False, "person_implicating": False},
                "u2": {**base, "leaf": "access.entrance"},
                "u3": {**base, "graph_release_ref": release,
                       "candidates": [{"entity_ref": case.OPENER, "rank": 1,
                                       "score": 0.95}]},
                "u4": {**base, "urgency": "elevated",
                       "safety_adjacent": False, "person_implicating": False},
                "u6": {**base},
                "u7": {**base, "issue_description": "a door opener that "
                                                    "does not open"},
                "u8": {**base},
            }[step]

        def health_conn():
            c = type(self)._login(app_dsn, autocommit=True)
            c.execute("SET ROLE spine_app")
            return c

        return worker.Understanding(
            call=call,
            prompts_for=lambda conn, card_id, step, so_far, **_kw:
                f"prompt for {step}",
            model_for=lambda step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0",
            window_at=window,
            health=DbProviderHealth(health_conn))

    def _the_road_left_the_gap_open(self, owed):
        """The precondition that makes this the gap: every follow-up is on a
        notice whose owner no console seat holds (the routed duty seat)."""
        seats = {h for (h,) in self._q(
            "SELECT handle FROM spine.operators WHERE tenant_id = %s", (T,))}
        self.assertEqual(set(owed), set(self.PEOPLE),
                         "the road did not leave every person owed")
        for e in owed.values():
            self.assertNotIn(e["notice_owner_ref"], seats,
                             "the notice's owner is a seat: the road no "
                             "longer shows the gap")

    def _expected_holder(self):
        raise NotImplementedError

    def _each_follow_up_is_held_and_listed(self):
        owed = self.owed(self.notice)
        self._the_road_left_the_gap_open(owed)
        holder, basis = self._expected_holder()
        window = self.window_of(owed[next(iter(owed))]["notice_owner_ref"],
                                self.urgency)
        eligible = self.eligible()
        seals = self.opened_seals(self.notice)
        private = [v for pair in self.PEOPLE.values() for v in pair if v]
        private += [PAGER, BACKUP_PAGER]
        for member, e in owed.items():
            with self.subTest(member=member):
                self.assertIn(e["held_by"], eligible,
                              "the follow-up names no seat that can sign in")
                self.assertEqual((e["held_by"], e["holder_basis"]),
                                 (holder, basis))
                self.assertEqual(_at(e["ack_due"]) - _at(e["opened_at"]),
                                 timedelta(minutes=window))
                [seal] = seals[e["task_id"]]
                self.assertEqual(
                    (seal["holder"], seal["basis"],
                     seal["ack_window_minutes"], _at(seal["ack_deadline"])),
                    (e["held_by"], e["holder_basis"], window,
                     _at(e["ack_due"])))
                text = json.dumps(seal)
                for key in seal:
                    self.assertNotRegex(key, "endpoint|phone|email")
                for value in private:
                    self.assertNotIn(value, text, "the seal carries a contact")
        lane = self.lane(holder)
        for e in owed.values():
            self.assertIn(e["task_id"], lane,
                          "the holder's own lane does not list it")
            self.assertEqual(lane[e["task_id"]]["held_by"], holder)
        # the lane's order: high need first, then the longest open, then
        # the task id (the property, over whatever the road opened)
        listed = [t for t in lane if t in {e["task_id"]
                                           for e in owed.values()}]
        self.assertEqual(listed, [e["task_id"] for e in sorted(
            owed.values(), key=lambda e: (not e["high_need"],
                                          _at(e["opened_at"]),
                                          e["task_id"]))])


class FollowUpsOfAnExpiredDispatchAreHeld(_Road):
    """(1) The gap: nobody planted; the on-call contact holds each."""

    def _expected_holder(self):
        (contact,) = self._q("SELECT contact_ref FROM spine.oncall_contacts "
                             "WHERE tenant_id = %s", (T,))[0]
        return contact, "on_call_contact"

    def test_each_follow_up_of_an_expired_dispatch_is_held_by_a_seat_that_can_sign_in(
            self):
        self._each_follow_up_is_held_and_listed()


class FollowUpsOnAnAssignedCardAreTheAssignees(_Road):
    """(2) The duty holder is a person: the card's assignee holds each."""

    ASSIGN = COLLEAGUE

    def _expected_holder(self):
        return self.ASSIGN, "card_assignee"

    def test_each_follow_up_on_an_assigned_card_is_held_by_its_assignee(self):
        self._each_follow_up_is_held_and_listed()


# ── (3) a stale assignee ───────────────────────────────────────────────────
class AStaleAssigneeIsNotNamed(_Campus):

    def test_an_assignee_stuck_on_a_closed_card_is_not_named(self):
        """The card is assigned, then closed by a named human, leaving its
        assignment stuck in `assigned`; then a follow-up opens on it. The
        assignee is not named; the next seat in the order (the notice's
        owner is the duty seat, so the on-call contact) is."""
        self._seat(ONCALL, "Own On-Call")
        self.roster(APPROVER, ONCALL)
        app = self._app("own1041-stale")
        node, tag = self.hall()
        ref, phone = f"own-{tag}-a", "+12015550196"
        self.member(node, ref, sms=phone)
        card = self.card()
        r = self.client(DISPATCHER).post(
            f"/api/console/cards/{card}/assign",
            json={"assignee_ref": COLLEAGUE, "ack_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        notice = self.dispatching(node, card, [(ref, "sms", phone, "queued")])
        ended = worker._expire(app, tenant_id=T)
        self.assertEqual(ended.get("dispatch_expired"), 1, ended)
        r = self.client(APPROVER).post(
            f"/api/console/cards/{card}/not-campus",
            json={"reason": "a contractor's line, not ours"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._q(
            "SELECT state FROM spine.assignment_states WHERE tenant_id = %s "
            "AND card_id = %s", (T, card)), [("assigned",)],
            "fixture: the assignment is not left stuck on the closed card")
        worker._sweep(app, tenant_id=T, now=NOW)
        e = self.owed(notice)[ref]
        self.assertNotEqual(e["held_by"], COLLEAGUE,
                            "the assignee of a closed card was named")
        self.assertEqual((e["held_by"], e["holder_basis"]),
                         (ONCALL, "on_call_contact"))


class TheSeatWorkingTheCardHoldsIt(_Campus):

    def test_the_seat_now_on_the_card_holds_it_reassigned_or_acknowledged(
            self):
        """Two cards, an on-call contact on the campus. The first card is
        assigned to one seat and then reassigned to another (the first seat
        is off shift); the second is assigned and its assignee acknowledges.
        Each card's follow-up is held by the seat now on the card: never the
        seat the work was taken off (sorted first, so an order by handle
        would pick her), and never the on-call over the acknowledged
        assignee."""
        self._seat(ONCALL, "Own On-Call")
        self.roster(APPROVER, ONCALL)
        app = self._app("own1041-on-the-card")
        off, on = sorted((APPROVER, COLLEAGUE))
        cards = {}
        for which in ("reassigned", "acknowledged"):
            node, tag = self.hall()
            ref, phone = f"own-{tag}-{which}", _phone(80 + self._n)
            self.member(node, ref, sms=phone)
            card = self.card()
            first = off if which == "reassigned" else COLLEAGUE
            r = self.client(DISPATCHER).post(
                f"/api/console/cards/{card}/assign",
                json={"assignee_ref": first, "ack_minutes": 30})
            self.assertEqual(r.status_code, 200, r.text)
            assignment = r.json()["assignment_id"]
            if which == "reassigned":
                r = self.client(DISPATCHER).post(
                    f"/api/console/assignments/{assignment}/reassign",
                    json={"assignee_ref": on, "ack_minutes": 30,
                          "reason": "the first seat is off shift"})
                want = on
            else:
                r = self.client(COLLEAGUE).post(
                    f"/api/console/assignments/{assignment}/acknowledge",
                    json={})
                want = COLLEAGUE
            self.assertEqual(r.status_code, 200, r.text)
            cards[which] = (self.dispatching(
                node, card, [(ref, "sms", phone, "queued")]), ref, want)
        states = {s for (s,) in self._q(
            "SELECT state FROM spine.assignment_states WHERE tenant_id = %s",
            (T,))}
        self.assertTrue({"reassigned", "assignee_acknowledged"} <= states,
                        f"fixture: the assignments are not in the states "
                        f"this test is about: {states}")
        self.end_and_sweep(app)
        for which, (notice, ref, want) in cards.items():
            with self.subTest(card=which):
                e = self.owed(notice)[ref]
                self.assertEqual((e["held_by"], e["holder_basis"]),
                                 (want, "card_assignee"))
                self.assertIn(e["task_id"], self.lane(want))


# ── (4) issue #560 ─────────────────────────────────────────────────────────
class TheWithheldCorrectionIsHeldByItsAuthorizer(_Campus):

    AUTHORIZER = "own-confession-approver"

    def test_the_harmed_resident_whose_STOP_withheld_her_correction_is_held(
            self):
        """She texts STOP through the carrier's inbound door; a named approver
        issues the correction and authorizes its confession through the console
        (the confession's approver, and so its owner, is the correction's own
        human); the beat sends it, her text is withheld for her STOP, and her
        follow-up opens. No card is assigned; the campus's pager roster names
        an active on-call contact, who ranks after the notice's owner. The
        authorizing seat holds it, with the fallback window: a correction's
        owner is not a graph node."""
        self._seat(self.AUTHORIZER, "Own Confession Approver")
        seed_approver(self.conn, T, self.AUTHORIZER)
        self._seat(ONCALL, "Own On-Call")
        self.roster(APPROVER, ONCALL)
        self.assertIn(ONCALL, self.eligible(),
                      "fixture: the on-call contact could not hold it")
        node, tag = self.hall()
        harmed, phone = f"own-{tag}-harmed", "+12015550197"
        self.member(node, harmed, sms=phone)
        wire = self.TestClient(self.app)
        self.addCleanup(wire.close)
        r = wire.post("/webhooks/sms/inbound",
                      json={"from_number": phone, "body": "STOP"})
        self.assertEqual((r.status_code, r.json().get("disposition")),
                         (200, "consent"), r.text)
        card = self.card()
        d = assess_and_draft(self.conn, tenant_id=T, card_id=card,
                             entities=[node], owner_ref=DUTY, now=NOW)
        notice = str(d["notice_id"])
        digest = next(
            n["rendering_hash"]
            for n in self.client(APPROVER).get(
                f"/api/console/cards/{card}/notices").json()["notices"]
            if n["notice_id"] == notice
        )
        r = self.client(APPROVER).post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "the outage affects the hall",
                  "rendering_hash": digest})
        self.assertEqual(r.status_code, 200, r.text)
        fold_staging(self.conn, tenant_id=T)
        (approved,) = self._q(
            "SELECT event_id::text FROM spine.events WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'notice.approved' ORDER BY seq "
            "LIMIT 1", (T, card))[0]
        r = self.client(self.AUTHORIZER).post(
            f"/api/console/cards/{card}/corrections",
            json={"corrects_event_id": approved,
                  "corrects_notice_id": notice,
                  "reason": "the notice sent residents toward the closed "
                            "stair",
                  "harmed_recipients": [harmed]})
        self.assertEqual(r.status_code, 200, r.text)
        fold_staging(self.conn, tenant_id=T)
        (issued,) = self._q(
            "SELECT event_id::text FROM spine.events WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'correction.issued' ORDER BY seq "
            "DESC LIMIT 1", (T, card))[0]
        r = self.client(self.AUTHORIZER).post(
            f"/api/console/cards/{card}/confessions",
            json={"correction_event_id": issued,
                  "expiry": (self._q("SELECT now()")[0][0]
                             + timedelta(days=2)).isoformat()})
        self.assertEqual(r.status_code, 200, r.text)
        app = self._app("own1041-560")
        out = worker.beat(app, tenant_id=T, adapter=_Wire(),
                          email_adapter=_Wire(), now=NOW,
                          send_clock=self._q("SELECT now()")[0][0])
        self.assertNotIn("last_inch", out["errors"], out["errors"])
        rows = [e for e in self.get("/api/console/escalations")
                ["escalations"]
                if e["member_ref"] == harmed and e["notice_harm_correction"]]
        self.assertEqual(len(rows), 1, "her withheld correction opened no "
                         "follow-up through the opener")
        (e,) = rows
        self.assertEqual(e["reason"], "endpoint_suppressed")
        self.assertEqual(e["notice_owner_ref"], self.AUTHORIZER)
        self.assertEqual((e["held_by"], e["holder_basis"]),
                         (self.AUTHORIZER, "notice_owner"))
        fallback = int(route_resolve._UNGOVERNED_ACK.total_seconds() // 60)
        [held] = self.holdings(e["task_id"])
        self.assertEqual((held["ack_window_minutes"], held["window_source"],
                          held["window_policy"]),
                         (fallback, "ungoverned", None))
        self.assertIn(e["task_id"], self.lane(self.AUTHORIZER))


# ── (5) nobody can be named, then someone can ─────────────────────────────
class NobodyCanBeNamedThenSomeoneCan(_Campus):

    def test_unnamed_follow_ups_are_listed_then_named_without_a_later_clock(
            self):
        """No on-call contact, no roster, the campus-wide seats left, no
        assignee: the follow-ups open with nobody holding them and the lane
        lists them. Then the campus ratifies a release whose policy gives
        their owner's class a far longer window, a seat sets the roster
        naming herself, and a beat with nothing newly unreached names her:
        the `none` holding is ended `named`, the new one points back at it
        and records the policy's window, and its deadline is not later."""
        desk, policy = "seat-zz-own1041-none", "policy-zz-own1041-none"
        app = self._app("own1041-none")
        card, notice, people = self.two_people(owner=desk, urgency="routine")
        for (h,) in self._q(
                "SELECT handle FROM spine.operator_roles WHERE tenant_id = %s "
                "AND zone IS NULL AND role IN ('on_call','approver')", (T,)):
            self.leave(h)
        self.assertEqual(self._q("SELECT count(*) FROM spine.oncall_contacts "
                                 "WHERE tenant_id = %s", (T,)), [(0,)])
        self.end_and_sweep(app)
        owed = self.owed(notice, DISPATCHER)
        self.assertEqual(set(owed), set(people))
        lane = self.lane(DISPATCHER)
        for e in owed.values():
            self.assertEqual((e["held_by"], e["holder_basis"]), (None, None))
            self.assertIn(e["task_id"], lane, "an unheld follow-up is not "
                          "listed on the lane")
            self.assertIsNone(lane[e["task_id"]]["held_by"])
        # a beat while still nobody can be named writes nothing: no end
        # that says a seat was named, no second `none` row
        self.beat(app)
        for e in owed.values():
            with self.subTest(task=e["task_id"], beat="still nobody"):
                [only] = self.holdings(e["task_id"])
                self.assertEqual((only["basis"], only["ended_at"],
                                  only["ended_reason"]), ("none", None, None),
                                 "a beat that found nobody rewrote the record")
        self.plant(desk, policy, {"routine": 240})
        self.roster(DISPATCHER, DISPATCHER)
        out = self.beat(app)
        self.assertEqual(out["last_inch"]["opened"], 0, out)
        owed = self.owed(notice, DISPATCHER)
        for e in owed.values():
            with self.subTest(task=e["task_id"]):
                self.assertEqual((e["held_by"], e["holder_basis"]),
                                 (DISPATCHER, "on_call_contact"))
                first, second = self.holdings(e["task_id"])
                self.assertEqual((first["basis"], first["ended_reason"]),
                                 ("none", "named"))
                self.assertIsNone(second["ended_at"])
                self.assertEqual(second["from_holding"], first["holding_id"])
                self.assertEqual((second["ack_window_minutes"],
                                  second["window_source"]), (240, "policy"))
                self.assertLessEqual(second["ack_deadline"],
                                     first["ack_deadline"])
                self.assertEqual(_at(e["ack_due"]), second["ack_deadline"])


# ── (1) continued: naming that fails never costs the follow-up ────────────
class NamingThatFailsStillOpensTheFollowUp(_Campus):

    def test_a_failure_to_name_opens_and_seals_the_follow_up_and_a_later_beat_names_it(
            self):
        """The resolver's statement fails while the sweep opens two
        follow-ups (a fault injected at the resolver, the one seam a
        database cannot be made to fail at on its own). Each follow-up still
        opens and is sealed, with none of the holder's four keys; the failure
        is logged by notice id and names no person; the next beat names the
        on-call contact, from the follow-up's own opening."""
        self._seat(ONCALL, "Own On-Call")
        self.roster(APPROVER, ONCALL)
        app = self._app("own1041-fails")
        card, notice, people = self.two_people()
        # the resolver is named by its path, so the module's other tests
        # still import and run on a tree that has no resolver at all
        with mock.patch("packages.spine.notify.owed._HOLDER",
                        "SELECT handle, basis FROM spine.no_such_seat"), \
                self.assertLogs("packages.spine.notify.restore_reach",
                                "WARNING") as logged:
            self.end_and_sweep(app)
        self.assertEqual(len(logged.output), len(people))
        for line in logged.output:
            self.assertIn(notice, line)
            for person in people:
                self.assertNotIn(person, line, "the log names a person")
        owed = self.owed(notice)
        self.assertEqual(set(owed), set(people), "a follow-up was refused "
                         "for want of a holder")
        seals = self.opened_seals(notice)
        for e in owed.values():
            self.assertEqual((e["held_by"], e["holding_id"]), (None, None))
            [seal] = seals[e["task_id"]]
            self.assertEqual(set(seal) & {"holder", "basis",
                                          "ack_window_minutes",
                                          "ack_deadline"}, set())
        self.beat(app)
        for e in self.owed(notice).values():
            self.assertEqual((e["held_by"], e["holder_basis"]),
                             (ONCALL, "on_call_contact"))
            [held] = self.holdings(e["task_id"])
            self.assertIsNone(held["from_holding"])
            self.assertEqual(_at(e["ack_due"]) - _at(e["opened_at"]),
                             timedelta(minutes=self.window_of(DUTY,
                                                              "urgent")))


# ── (6) two beats at once ──────────────────────────────────────────────────
class TwoBeatsAtOnceWriteOneHolding(_Campus):

    def test_two_beats_at_once_write_one_holding_and_one_seal_per_follow_up(
            self):
        """The test holds the notice's row lock; two beats start, each on
        its own connection as the application's role, and both are seen
        waiting on that lock in the opener's notice-lock statement. On
        release: one live holding and one `restore_reach.opened` per
        follow-up."""
        self._seat(ONCALL, "Own On-Call")
        self.roster(APPROVER, ONCALL)
        card, notice, people = self.two_people()
        ended = worker._expire(self._app("own1041-race-end"), tenant_id=T)
        self.assertEqual(ended.get("dispatch_expired"), 1, ended)
        lock = self._login(autocommit=False)
        self.addCleanup(lock.close)
        lock.execute("SELECT 1 FROM spine.notices WHERE tenant_id = %s AND "
                     "notice_id = %s FOR UPDATE", (T, notice))
        names = ("own1041-race-a", "own1041-race-b")
        conns = [self._app(n) for n in names]
        outs, errors = {}, []

        def run(name, conn):
            try:
                outs[name] = worker.beat(conn, tenant_id=T, adapter=_Wire(),
                                         email_adapter=_Wire(), now=NOW)
            except BaseException as exc:  # noqa: BLE001 — reported below
                errors.append(exc)

        threads = [threading.Thread(target=run, args=(n, c))
                   for n, c in zip(names, conns)]
        for t in threads:
            t.start()
        deadline = time.monotonic() + BOUND
        waiting = []
        while time.monotonic() < deadline:
            waiting = self._q(
                "SELECT application_name, query FROM pg_stat_activity "
                "WHERE application_name = ANY(%s) AND wait_event_type = "
                "'Lock'", (list(names),))
            if len(waiting) == 2:
                break
            time.sleep(0.05)
        lock.rollback()
        for t in threads:
            t.join(BOUND)
        self.assertEqual(errors, [])
        self.assertEqual(sorted(n for n, _ in waiting), sorted(names),
                         "fixture: both beats were not seen waiting on the "
                         "notice's lock")
        for _, query in waiting:
            self.assertIn("FOR NO KEY UPDATE", query)
            self.assertIn("spine.notices", query)
        for name in names:
            self.assertNotIn("last_inch", outs[name]["errors"])
        owed = self.owed(notice)
        self.assertEqual(set(owed), set(people))
        seals = self.opened_seals(notice)
        for e in owed.values():
            live = [h for h in self.holdings(e["task_id"])
                    if h["ended_at"] is None]
            self.assertEqual(len(live), 1)
            self.assertEqual(len(seals[e["task_id"]]), 1)
            self.assertEqual(e["held_by"], ONCALL)


# ── (7) the holder leaves ──────────────────────────────────────────────────
class AHolderWhoLeavesStopsHolding(_Campus):

    def test_a_holder_who_leaves_holds_nothing_and_the_next_seat_is_named(
            self):
        """The on-call contact holds the follow-ups, then leaves. At once the
        escalations name nobody for them; the next beat ends her holding
        `holder_left` and names the next seat (the roster's backup), whose
        holding points back at hers with a deadline at or before hers."""
        self._seat(ONCALL, "Own On-Call")
        self._seat(BACKUP, "Own Backup")
        self.roster(APPROVER, ONCALL, BACKUP)
        app = self._app("own1041-leaves")
        card, notice, people = self.two_people()
        self.end_and_sweep(app)
        before = self.owed(notice)
        self.assertEqual({e["held_by"] for e in before.values()}, {ONCALL})
        self.leave(ONCALL)
        now = self.owed(notice)
        lane = self.lane(APPROVER)
        for e in now.values():
            self.assertEqual((e["held_by"], e["holder_basis"]), (None, None),
                             "a seat that left still holds the follow-up")
            self.assertIsNone(lane[e["task_id"]]["held_by"],
                              "the lane still says a seat that left holds it")
        self.beat(app)
        # each follow-up is one line on the new holder's lane (`lane` fails
        # on a second), held by her since her own naming
        lane = self.lane(BACKUP)
        for member, e in self.owed(notice).items():
            with self.subTest(member=member):
                self.assertEqual((e["held_by"], e["holder_basis"]),
                                 (BACKUP, "on_call_backup"))
                old, new = self.holdings(e["task_id"])
                self.assertEqual((old["holder_ref"], old["ended_reason"]),
                                 (ONCALL, "holder_left"))
                self.assertEqual(new["from_holding"], old["holding_id"])
                self.assertLessEqual(new["ack_deadline"], old["ack_deadline"])
                self.assertLessEqual(_at(e["ack_due"]),
                                     _at(before[member]["ack_due"]))
                self.assertEqual(lane[e["task_id"]]["held_by"], BACKUP)
                self.assertEqual(lane[e["task_id"]]["holding_id"],
                                 new["holding_id"])
                for read in (e, lane[e["task_id"]]):
                    self.assertEqual(_at(read["held_since"]),
                                     new["assigned_at"],
                                     "held since the opening, not the naming")
        task = sorted(e["task_id"] for e in self.owed(notice).values())[0]
        r = self.client(BACKUP).post(
            f"/api/console/escalations/{task}/resolve",
            json={"reason": "called the resident and read her the notice"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertNotIn(task, self.lane(BACKUP),
                         "a closed follow-up stays on the holder's lane")


class AHolderTurnedShieldStopsHolding(_Campus):

    def test_a_holder_granted_a_shield_role_holds_nothing_and_is_replaced(
            self):
        """The on-call contact holds the follow-ups; then the campus's
        shield-backup grant moves to her (an owner write, as a seat leaving
        is one; ruling 140: a shield seat is outside the dispatch chain). At
        once neither read names her; the next beat ends her holding
        `holder_left` and names the roster's backup."""
        self._seat(ONCALL, "Own On-Call")
        self._seat(BACKUP, "Own Backup")
        self.roster(APPROVER, ONCALL, BACKUP)
        app = self._app("own1041-shield-later")
        card, notice, people = self.two_people()
        self.end_and_sweep(app)
        self.assertEqual({e["held_by"] for e in self.owed(notice).values()},
                         {ONCALL})
        moved = self._q("UPDATE spine.operator_roles SET handle = %s WHERE "
                        "tenant_id = %s AND role = 'shield_backup' "
                        "RETURNING handle", (ONCALL, T))
        self.assertEqual(len(moved), 1, "fixture: no shield-backup grant")
        self.assertNotIn(ONCALL, self.eligible())
        lane = self.lane(APPROVER)
        for e in self.owed(notice).values():
            self.assertEqual((e["held_by"], e["holder_basis"]), (None, None),
                             "a shield seat still holds the follow-up")
            self.assertIsNone(lane[e["task_id"]]["held_by"],
                              "the lane still says a shield seat holds it")
        self.beat(app)
        for member, e in self.owed(notice).items():
            with self.subTest(member=member):
                self.assertEqual((e["held_by"], e["holder_basis"]),
                                 (BACKUP, "on_call_backup"))
                old, new = self.holdings(e["task_id"])
                self.assertEqual((old["holder_ref"], old["ended_reason"]),
                                 (ONCALL, "holder_left"))
                self.assertEqual(new["from_holding"], old["holding_id"])


class AnOldRostersBackupIsNotNamed(_Campus):

    def test_a_backup_the_current_roster_does_not_name_is_passed_over(self):
        """The roster is set with a backup, then set again with none; then
        the on-call contact leaves. The backup of the older roster is still
        an active, ordinary seat, but the current roster does not name her:
        the campus-wide on-call grant holds the follow-ups."""
        self._seat(ONCALL, "Own On-Call")
        self._seat(BACKUP, "Own Backup")
        self.roster(APPROVER, ONCALL, BACKUP)
        self.roster(APPROVER, ONCALL)
        self.leave(ONCALL)
        self.assertIn(BACKUP, self.eligible())
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.oncall_roster WHERE tenant_id = %s "
            "AND slot = 'backup' AND seat_ref = %s", (T, BACKUP)), [(1,)],
            "fixture: the older roster's backup row is not kept")
        app = self._app("own1041-old-roster")
        card, notice, people = self.two_people()
        self.end_and_sweep(app)
        for e in self.owed(notice).values():
            self.assertNotEqual(e["held_by"], BACKUP,
                                "a backup the current roster does not name "
                                "holds the follow-up")
            self.assertIn(e["held_by"], self.eligible())
            self.assertEqual(e["holder_basis"], "campus_on_call")


# ── (7) continued: naming later runs when nobody is newly unreached ───────
class NamingRunsWhenNobodyIsUnreached(_Campus):

    def test_a_beat_that_finds_nobody_unreached_still_names_the_next_seat(
            self):
        """A follow-up stays open after its person is reached (a human
        closes it; the machine never does), so a beat can find nobody
        unreached on the whole campus while a follow-up still needs a seat
        because its holder left. That beat still names the next seat: the
        naming runs before the opener returns early (statement 7). The road
        is the no-phone one (`test_no_phone_paged_at_the_send_attack_r1`,
        F10): a high-need resident with a mail address and no phone; the
        beat sends her mail and, her missing phone being the lapse, opens
        her follow-up; her mail server then reports the notice delivered
        through the provider's webhook."""
        self._seat(ONCALL, "Own On-Call")
        self._seat(BACKUP, "Own Backup")
        self.roster(APPROVER, ONCALL, BACKUP)
        app = self._app("own1041-reached")
        node, tag = self.hall()
        her = f"own-{tag}-dependant"
        self._q("INSERT INTO spine.declared_dependencies (tenant_id, "
                "member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s,%s,%s,'space','depends on it',%s)",
                (T, her, node, NOW - timedelta(days=5)))
        self._q("INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, opted_out, source, as_of, mirrored_at) "
                "VALUES (%s,%s,'email',%s,false,'sis.contacts',%s,%s)",
                (T, her, f"{her}@example.edu", NOW - timedelta(hours=1), NOW))
        card = self.card()
        notice = str(assess_and_draft(
            self.conn, tenant_id=T, card_id=card, entities=[node],
            owner_ref=DUTY, now=NOW, urgency="elevated")["notice_id"])
        digest = next(
            n["rendering_hash"]
            for n in self.client(APPROVER).get(
                f"/api/console/cards/{card}/notices").json()["notices"]
            if n["notice_id"] == notice
        )
        r = self.client(APPROVER).post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "the outage affects the hall",
                  "rendering_hash": digest})
        self.assertEqual(r.status_code, 200, r.text)
        out = worker.beat(app, tenant_id=T, adapter=_Wire(),
                          email_adapter=_Wire(), now=NOW,
                          send_clock=self._q("SELECT now()")[0][0],
                          window_at=_daytime)
        self.assertNotIn("last_inch", out["errors"], out["errors"])
        (e,) = self.owed(notice).values()
        self.assertEqual((e["member_ref"], e["held_by"]), (her, ONCALL))
        (receipt,) = self._q(
            "SELECT receipt_ref FROM spine.delivery_projections WHERE "
            "tenant_id = %s AND notice_id = %s AND recipient_ref = %s AND "
            "channel = 'email'", (T, notice, her))[0]
        wire = self.TestClient(self.app)
        self.addCleanup(wire.close)
        r = wire.post("/webhooks/email/events",
                      json={"provider_ref": receipt, "event": "Delivery"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(restore_reach.derive_unreached(app, tenant_id=T), [],
                         "fixture: somebody is still unreached, so the beat "
                         "would not reach the opener's early return")
        self.leave(ONCALL)
        out = self.beat(app)
        self.assertEqual(out["last_inch"]["opened"], 0, out)
        (e,) = self.owed(notice).values()
        self.assertEqual((e["held_by"], e["holder_basis"]),
                         (BACKUP, "on_call_backup"),
                         "a beat with nobody unreached named no seat")


# ── (8) a shield seat, another campus's seat ──────────────────────────────
class NoShieldSeatAndNoOtherCampusSeatIsNamed(_Campus):

    def test_a_shield_on_call_contact_and_another_campus_grant_are_passed_over(
            self):
        """A shield seat is set as the on-call contact, and another campus
        grants `on_call` to a handle that sorts first and that this campus
        also has as an ordinary seat. Neither is named: the next eligible
        seat, this campus's own campus-wide on-call grant, is."""
        shield = self._q("SELECT handle FROM spine.operator_roles WHERE "
                         "tenant_id = %s AND role = 'shield_officer' "
                         "ORDER BY handle LIMIT 1", (T,))[0][0]
        elsewhere = "aa-own-elsewhere"
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (OTHER,))
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, "
                        "'own-elsewhere', 'Another Campus (synthetic)', true)",
                        (OTHER,))
            cur.execute("INSERT INTO spine.operators (tenant_id, handle, "
                        "display_name, password_hash) VALUES (%s, %s, "
                        "'Elsewhere Desk', crypt(%s, gen_salt('bf')))",
                        (OTHER, elsewhere, PASSWORD))
            cur.execute("INSERT INTO spine.operator_roles (tenant_id, handle, "
                        "role, zone, granted_by) VALUES (%s, %s, 'on_call', "
                        "NULL, 'hand:own1041-fixture')", (OTHER, elsewhere))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
        self._seat(elsewhere, "Elsewhere Namesake")
        # The door refuses a shield seat (DD-017): the role comes back after.
        role = ("UPDATE spine.operator_roles SET role = %s "
                "WHERE tenant_id = %s AND handle = %s")
        self._q(role, ("on_call", T, shield))
        self.roster(APPROVER, shield)
        self._q(role, ("shield_officer", T, shield))
        app = self._app("own1041-shield")
        card, notice, people = self.two_people()
        self.end_and_sweep(app)
        on_call = {h for (h,) in self._q(
            "SELECT r.handle FROM spine.operator_roles r JOIN "
            "spine.operators o ON o.tenant_id = r.tenant_id AND o.handle = "
            "r.handle AND o.active WHERE r.tenant_id = %s AND r.zone IS NULL "
            "AND r.role = 'on_call'", (T,))}
        self.assertTrue(on_call, "fixture: the campus has no on-call grant")
        for e in self.owed(notice).values():
            self.assertNotIn(e["held_by"], (shield, elsewhere))
            self.assertIn(e["held_by"], self.eligible())
            self.assertIn(e["held_by"], on_call)
            self.assertEqual(e["holder_basis"], "campus_on_call")


# ── (9) the window lengthens with urgency, never the other way ────────────
class WindowsOnTheFictionalGraph(_Campus):

    def test_an_urgent_notice_never_gets_a_longer_window_than_an_elevated_one(
            self):
        """The fictional policy governing the duty seat names `urgent` and
        no other notice class. An urgent and an elevated notice on that
        owner each get the window the rule computes, and the urgent one's
        is not the longer."""
        named = self._q(
            "SELECT n.attrs->'ack_minutes' FROM graph.edges e JOIN "
            "graph.nodes n ON n.release_id = e.release_id AND n.node_id = "
            "e.dst_node WHERE e.release_id = %s AND e.src_node = %s AND "
            "e.edge_type = 'governed_by'", (self.release, DUTY))[0][0]
        self.assertIn("urgent", named, "fixture: the policy names no urgent")
        app = self._app("own1041-windows")
        got = {}
        for urgency in ("urgent", "elevated"):
            node, tag = self.hall()
            ref, phone = f"own-{tag}-{urgency}", _phone(60 + self._n)
            self.member(node, ref, sms=phone)
            card = self.card()
            notice = self.dispatching(node, card,
                                      [(ref, "sms", phone, "queued")],
                                      urgency=urgency)
            self.end_and_sweep(app)
            (e,) = self.owed(notice).values()
            got[urgency] = _at(e["ack_due"]) - _at(e["opened_at"])
            self.assertEqual(got[urgency],
                             timedelta(minutes=self.window_of(DUTY, urgency)))
        self.assertLessEqual(got["urgent"], got["elevated"],
                             "a more urgent notice got the longer window")


class WindowsOnAPolicyThatNamesEveryClass(_Campus):

    DESK, POLICY = "seat-zz-own1041-desk", "policy-zz-own1041-every"
    MINUTES = {"routine": 240, "elevated": 30, "urgent": 60, "critical": 10}

    def test_each_class_gets_the_least_window_of_itself_and_the_less_urgent(
            self):
        """A release, ratified after the one in force, whose policy names all
        four notice classes and is not monotone. Each class gets the
        minimum over itself and every less urgent class, recorded as the
        policy's with its node id."""
        app = self._app("own1041-every")
        notices = {}
        for urgency in URGENCIES:
            node, tag = self.hall()
            ref, phone = f"own-{tag}-{urgency}", _phone(70 + self._n)
            self.member(node, ref, sms=phone)
            card = self.card()
            notices[urgency] = self.dispatching(
                node, card, [(ref, "sms", phone, "queued")], owner=self.DESK,
                urgency=urgency)
        self.plant(self.DESK, self.POLICY, self.MINUTES)
        self.end_and_sweep(app)
        for i, urgency in enumerate(URGENCIES):
            with self.subTest(urgency=urgency):
                want = min(self.MINUTES[u] for u in URGENCIES[:i + 1])
                self.assertEqual(want, self.window_of(self.DESK, urgency))
                (e,) = self.owed(notices[urgency]).values()
                self.assertEqual(_at(e["ack_due"]) - _at(e["opened_at"]),
                                 timedelta(minutes=want))
                [held] = self.holdings(e["task_id"])
                self.assertEqual((held["ack_window_minutes"],
                                  held["window_source"],
                                  held["window_policy"]),
                                 (want, "policy", self.POLICY))


class AWindowTheFallbackSetIsNotThePolicys(_Campus):

    DESK, POLICY = "seat-zz-own1041-some", "policy-zz-own1041-some"

    def test_the_record_credits_the_policy_only_with_a_number_it_named(
            self):
        """A release whose policy names one notice class, with a number
        below routing's fallback. A class whose least window is the
        fallback's is recorded `ungoverned`, with no policy; a class whose
        least window is the policy's own number is recorded as the
        policy's, with its id."""
        fallback = int(route_resolve._UNGOVERNED_ACK.total_seconds() // 60)
        self.assertGreater(fallback, 1, "fixture: no number lies below the "
                           "fallback")
        minutes = {"urgent": fallback - 1}
        app = self._app("own1041-some")
        notices = {}
        for urgency in URGENCIES:
            node, tag = self.hall()
            ref, phone = f"own-{tag}-{urgency}", _phone(90 + self._n)
            self.member(node, ref, sms=phone)
            card = self.card()
            notices[urgency] = self.dispatching(
                node, card, [(ref, "sms", phone, "queued")], owner=self.DESK,
                urgency=urgency)
        self.plant(self.DESK, self.POLICY, minutes)
        self.end_and_sweep(app)
        sources = set()
        for i, urgency in enumerate(URGENCIES):
            with self.subTest(urgency=urgency):
                named = [minutes[u] for u in URGENCIES[:i + 1] if u in minutes]
                want = min(named + ([fallback] if len(named) <= i else []))
                source = "policy" if want in named else "ungoverned"
                sources.add(source)
                (e,) = self.owed(notices[urgency]).values()
                [held] = self.holdings(e["task_id"])
                self.assertEqual((held["ack_window_minutes"],
                                  held["window_source"],
                                  held["window_policy"]),
                                 (want, source, self.POLICY
                                  if source == "policy" else None))
                [seal] = self.opened_seals(notices[urgency])[e["task_id"]]
                self.assertEqual(seal["ack_window_minutes"], want)
        self.assertEqual(sources, {"policy", "ungoverned"},
                         "fixture: the classes do not take both sources")


# ── (11) the database's guard ──────────────────────────────────────────────
class TheHoldingIsKept(_Campus):

    def test_the_application_cannot_rewrite_remove_or_double_a_holding(self):
        """As the application's role: DELETE, TRUNCATE, ending a row twice,
        and changing its seat or its deadline are each refused; a second
        live holding is refused by the index; another campus's session sees
        none of this campus's rows. (The owner's TRUNCATE is refused by the
        guard too, so the refusal is the trigger's, not a privilege's.)"""
        self._seat(ONCALL, "Own On-Call")
        self.roster(APPROVER, ONCALL)
        app = self._app("own1041-guard")
        card, notice, people = self.two_people()
        self.end_and_sweep(app)
        owed = self.owed(notice)
        first, second = sorted(e["task_id"] for e in owed.values())
        (live,) = [h for h in self.holdings(first) if h["ended_at"] is None]
        hid = live["holding_id"]

        def refused(sql, args=(), conn=None):
            with self.assertRaises(psycopg.Error, msg=sql):
                (conn or app).execute(sql, args)

        refused("DELETE FROM spine.last_inch_holders WHERE holding_id = %s",
                (hid,))
        refused("TRUNCATE spine.last_inch_holders")
        with self.assertRaisesRegex(psycopg.Error, "kept"):
            self.conn.execute("TRUNCATE spine.last_inch_holders")
        refused("UPDATE spine.last_inch_holders SET holder_ref = %s WHERE "
                "holding_id = %s", (APPROVER, hid))
        refused("UPDATE spine.last_inch_holders SET ack_deadline = "
                "ack_deadline + interval '1 minute' WHERE holding_id = %s",
                (hid,))
        # an earlier deadline passes the window's CHECK; only the guard
        # refuses it
        refused("UPDATE spine.last_inch_holders SET ack_deadline = "
                "ack_deadline - interval '1 minute' WHERE holding_id = %s",
                (hid,))
        # …and an end that carries a changed deadline with it is still a
        # rewrite: the end is admitted only with every other column as it was
        refused("UPDATE spine.last_inch_holders SET ended_at = now(), "
                "ended_reason = 'named', ack_deadline = ack_deadline - "
                "interval '1 minute' WHERE holding_id = %s", (hid,))
        # …and so is an end that re-points which holding this one replaced
        # (or the re-pointing alone): the chain of who held it before whom
        # is written once
        (other,) = [h for h in self.holdings(second) if h["ended_at"] is None]
        refused("UPDATE spine.last_inch_holders SET from_holding = %s "
                "WHERE holding_id = %s", (other["holding_id"], hid))
        refused("UPDATE spine.last_inch_holders SET ended_at = now(), "
                "ended_reason = 'named', from_holding = %s "
                "WHERE holding_id = %s", (other["holding_id"], hid))
        app.execute("UPDATE spine.last_inch_holders SET ended_at = now(), "
                    "ended_reason = 'named' WHERE holding_id = %s", (hid,))
        refused("UPDATE spine.last_inch_holders SET ended_at = now(), "
                "ended_reason = 'holder_left' WHERE holding_id = %s", (hid,))
        # an acknowledgement (no product act writes one yet) is admitted
        # once, by the holder, while the holding is live: never on an ended
        # holding, never with an end in the same act, never twice
        ack = ("UPDATE spine.last_inch_holders SET acked_at = now(), "
               "acked_by = holder_ref")
        refused(ack + " WHERE holding_id = %s", (hid,))
        oid = other["holding_id"]
        refused(ack + ", ended_at = now(), ended_reason = 'named' "
                "WHERE holding_id = %s", (oid,))
        app.execute(ack + " WHERE holding_id = %s", (oid,))
        refused(ack + " WHERE holding_id = %s", (oid,))
        with self.assertRaisesRegex(psycopg.Error,
                                    "last_inch_one_live_holding"):
            app.execute(
                "INSERT INTO spine.last_inch_holders (tenant_id, task_id, "
                "holder_ref, basis, ack_window_minutes, window_source, "
                "ack_deadline) VALUES (%s, %s, NULL, 'none', 5, 'ungoverned', "
                "now())", (T, second))
        self.assertEqual(app.execute(
            "SELECT count(*) FROM spine.last_inch_holders").fetchone()[0],
            len(self.holdings(first)) + len(self.holdings(second)))
        elsewhere = self._app("own1041-guard-elsewhere")
        elsewhere.execute("SELECT set_config('app.tenant_id',%s,false)",
                          (OTHER,))
        self.assertEqual(elsewhere.execute(
            "SELECT count(*) FROM spine.last_inch_holders").fetchone()[0], 0,
            "another campus's session reads this campus's holdings")


# ── (12) who holds her follow-up: the whole ladder, one table ─────────────
#: The ladder as `owed._HOLDER` orders it: each rung's basis, its step in that
#: statement, and a seat of this table's own that holds it when that rung
#: can. The schema's CHECK and the statement are what this table is read
#: against (the first test below): a rung added later fails it.
RUNGS = (
    ("card_assignee", 0, "rung-assignee"),
    ("notice_owner", 1, "rung-owner"),
    ("on_call_contact", 2, "rung-contact"),
    ("on_call_backup", 3, "rung-backup"),
    ("campus_on_call", 4, "rung-on-call"),
    ("campus_approver", 4, "rung-approver"),
)
LADDER = tuple(basis for basis, _, _ in RUNGS)
SEAT_OF = {basis: seat for basis, _, seat in RUNGS}
#: The rows: each rung alone, then nobody at all, then each adjacent pair
#: (where both could hold, the earlier rung holds).
LADDER_ROWS = (tuple((basis,) for basis in LADDER) + ((),)
               + tuple(LADDER[i:i + 2] for i in range(len(LADDER) - 1)))


class WhoHoldsItRungByRung(_Campus):
    """One table over the whole ladder. A row is the set of rungs that CAN
    hold her follow-up: exactly those rungs' seats are active, every other
    rung has a seat that is not. The card's assignee (assigned through the
    assign route) and the notice's owner (a console seat) are set per row;
    the on-call contact and the backup are the current roster's; the
    campus-wide on-call and approver grants are this table's own seats',
    the seeded holders having left. Then a follow-up opens, and the record,
    its opening seal, the escalations read and the lane each name the
    row's earliest rung, with that rung's basis; a row with no rung names
    nobody (`none`). A seat leaving or coming back is an owner write of
    `active` (0092: disabled, never deleted), and the two grants are owner
    writes (no console route grants a role)."""

    def test_the_table_is_the_ladder_the_schema_and_the_statement_declare(
            self):
        """Every basis the schema admits but `none` is a rung of the table,
        each appears once in the resolver's statement, in the table's
        order, and the statement has as many steps as the table has."""
        from packages.spine.notify import owed
        (check,) = self._q(
            "SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE "
            "conrelid = 'spine.last_inch_holders'::regclass AND conname = "
            "'last_inch_basis_is_known'")[0]
        declared = re.findall(r"'(\w+)'::text", check)
        self.assertEqual(set(declared) - {"none"}, set(LADDER),
                         "the schema admits a basis this table has no rung "
                         "for, or the table names one it does not admit")
        for basis in LADDER:
            self.assertEqual(owed._HOLDER.count(f"'{basis}'"), 1,
                             f"{basis} is not one rung of the statement")
        self.assertEqual(
            sorted(LADDER, key=lambda b: owed._HOLDER.index(f"'{b}'")),
            list(LADDER), "the table's ladder is not the statement's order")
        self.assertEqual(owed._HOLDER.count("UNION ALL SELECT") + 1,
                         len({step for _, step, _ in RUNGS}),
                         "the statement has a step this table has no row for")

    def test_each_rung_alone_holds_it_and_the_earlier_of_two_wins(self):
        for basis, _, seat in RUNGS:
            self._seat(seat, f"Rung {basis}")
        for (h,) in self._q(
                "SELECT handle FROM spine.operator_roles WHERE tenant_id = %s "
                "AND zone IS NULL AND role IN ('on_call','approver')", (T,)):
            self.leave(h)
        for role, basis in (("on_call", "campus_on_call"),
                            ("approver", "campus_approver")):
            self._q("INSERT INTO spine.operator_roles (tenant_id, handle, "
                    "role, zone, granted_by) VALUES (%s,%s,%s,NULL,"
                    "'hand:own1041-ladder')", (T, SEAT_OF[basis], role))
        self.roster(DISPATCHER, SEAT_OF["on_call_contact"],
                    SEAT_OF["on_call_backup"])
        rungs = sorted(SEAT_OF.values())
        app = self._app("own1041-ladder")
        previous = None
        for row in LADDER_ROWS:
            with self.subTest(can_hold=" and ".join(row) or "nobody"):
                self._q("UPDATE spine.operators SET active = (handle = "
                        "ANY(%s)) WHERE tenant_id = %s AND handle = ANY(%s)",
                        ([SEAT_OF[b] for b in row], T, rungs))
                self.assertEqual(self.eligible() & set(rungs),
                                 {SEAT_OF[b] for b in row},
                                 "fixture: the row is not the state it says")
                node, tag = self.hall()
                ref, phone = f"own-{tag}-rung", _phone(10 + self._n)
                self.member(node, ref, sms=phone)
                card = self.card()
                if "card_assignee" in row:
                    r = self.client(DISPATCHER).post(
                        f"/api/console/cards/{card}/assign",
                        json={"assignee_ref": SEAT_OF["card_assignee"],
                              "ack_minutes": 30})
                    self.assertEqual(r.status_code, 200, r.text)
                owner = (SEAT_OF["notice_owner"] if "notice_owner" in row
                         else DUTY)
                # #636 requires an active approver during `record_approval`
                # inside `dispatching`; restore APPROVER inactive before
                # `end_and_sweep` so the ladder's eligible-seat fixture is unchanged.
                self._q("UPDATE spine.operators SET active = true "
                        "WHERE tenant_id = %s AND handle = %s",
                        (T, APPROVER))
                try:
                    notice = self.dispatching(
                        node, card, [(ref, "sms", phone, "queued")], owner=owner)
                finally:
                    self._q("UPDATE spine.operators SET active = false "
                            "WHERE tenant_id = %s AND handle = %s",
                            (T, APPROVER))
                self.end_and_sweep(app)
                want = (SEAT_OF[row[0]], row[0]) if row else (None, "none")
                e = self.owed(notice, DISPATCHER)[ref]
                [held] = self.holdings(e["task_id"])
                self.assertEqual((held["holder_ref"], held["basis"]), want,
                                 "the record names another seat or basis")
                [seal] = self.opened_seals(notice)[e["task_id"]]
                self.assertEqual((seal["holder"], seal["basis"]), want,
                                 "the opening seal names another")
                self.assertEqual((e["held_by"], e["holder_basis"]),
                                 want if row else (None, None),
                                 "the escalations read names another")
                self.assertEqual(
                    self.lane(DISPATCHER)[e["task_id"]]["held_by"], want[0],
                    "the lane names another")
                if not row:
                    # the row before held it by the last rung, whose seat
                    # is now gone with nobody to follow: her holding is
                    # ended `holder_left`, and a `none` holding follows it
                    *_, gone, now = self.holdings(previous)
                    self.assertEqual(
                        (gone["holder_ref"], gone["ended_reason"],
                         now["basis"], now["ended_at"], now["from_holding"]),
                        (SEAT_OF[LADDER[-1]], "holder_left", "none", None,
                         gone["holding_id"]),
                        "a seat that left with nobody to follow still holds")
                previous = e["task_id"]


class AClosedCardsAssigneeNeverHoldsIt(_Campus):
    """Over every terminal base the state model declares
    (`statespec.model.TERMINALS`): a card is assigned through the assign
    route, its notice's dispatch ends, and the card is closed under its
    assignment (an owner write of the card's base, with the track its
    CHECKs require), leaving the assignment `assigned`. The assignee is not
    named; the on-call contact, the next rung, is."""

    #: terminal base → the tracks its CHECKs require with it (0003)
    CLOSED = {"resolved": {"resolve": "verified_resolved",
                           "protect": "protect_complete"},
              "closed_unverified": {"resolve": "closed_unverified"},
              "closed_not_campus": {}, "merged": {}}

    def test_no_terminal_card_s_assignee_holds_its_follow_up(self):
        from packages.spine.statespec.model import TERMINALS
        self.assertEqual(set(self.CLOSED), {b.value for b in TERMINALS},
                         "the state model declares a terminal base this "
                         "table has no row for")
        self._seat(ONCALL, "Own On-Call")
        self.roster(APPROVER, ONCALL)
        app = self._app("own1041-closed")
        for base, tracks in self.CLOSED.items():
            with self.subTest(base=base):
                node, tag = self.hall()
                ref, phone = f"own-{tag}-closed", _phone(50 + self._n)
                self.member(node, ref, sms=phone)
                card = self.card()
                r = self.client(DISPATCHER).post(
                    f"/api/console/cards/{card}/assign",
                    json={"assignee_ref": COLLEAGUE, "ack_minutes": 30})
                self.assertEqual(r.status_code, 200, r.text)
                notice = self.dispatching(node, card,
                                          [(ref, "sms", phone, "queued")])
                ended = worker._expire(app, tenant_id=T)
                self.assertEqual(ended.get("dispatch_expired"), 1, ended)
                sets = {"base": base, **tracks}
                self._q("UPDATE spine.cards SET "
                        + ", ".join(f"{k} = %s" for k in sets)
                        + " WHERE tenant_id = %s AND card_id = %s",
                        (*sets.values(), T, card))
                self.assertEqual(self._q(
                    "SELECT state FROM spine.assignment_states WHERE "
                    "tenant_id = %s AND card_id = %s", (T, card)),
                    [("assigned",)], "fixture: the assignment is not live")
                worker._sweep(app, tenant_id=T, now=NOW)
                e = self.owed(notice)[ref]
                self.assertEqual((e["held_by"], e["holder_basis"]),
                                 (ONCALL, "on_call_contact"),
                                 "a closed card's assignee holds it")


# ── (13) her clock and her window: two tables ─────────────────────────────
FALLBACK = int(route_resolve._UNGOVERNED_ACK.total_seconds() // 60)


class HerClockAcrossHoldings(_Campus):
    """Over the number of holdings: one, two, three. The campus's policy
    for the notice's owner names a long window, then a short one, then the
    long one again (each a release ratified after the last), and the holder
    leaves twice (the on-call contact, then the backup; the campus-wide
    on-call seat holds third). Each holding records the window in force
    when it was named, and is due by the earliest deadline she was ever
    owed: the second's short window binds the third."""

    DESK, POLICY = "seat-zz-own1041-clock", "policy-zz-own1041-clock"
    #: (the window in force when the holding is named, the minutes from her
    #: follow-up's opening at which it is due)
    HOLDINGS = ((240, 240), (10, 10), (240, 10))

    def test_each_holding_is_due_by_the_earliest_deadline_she_was_owed(self):
        self._seat(ONCALL, "Own On-Call")
        self._seat(BACKUP, "Own Backup")
        self.roster(APPROVER, ONCALL, BACKUP)
        app = self._app("own1041-clock")
        card, notice, people = self.two_people(owner=self.DESK,
                                               urgency="routine")
        for count, leaving in ((1, None), (2, ONCALL), (3, BACKUP)):
            window = self.HOLDINGS[count - 1][0]
            self.plant(self.DESK, self.POLICY, {"routine": window},
                       ratified=f"2026-08-{4 + count:02d}", n=count)
            if leaving is None:
                self.end_and_sweep(app)
            else:
                self.leave(leaving)
                self.beat(app)
            owed = self.owed(notice)
            self.assertEqual(set(owed), set(people))
            for member, e in owed.items():
                with self.subTest(holdings=count, member=member):
                    opened = _at(e["opened_at"])
                    held = self.holdings(e["task_id"])
                    self.assertEqual(
                        [(h["ack_window_minutes"], h["window_source"],
                          h["window_policy"]) for h in held],
                        [(w, "policy", self.POLICY)
                         for w, _ in self.HOLDINGS[:count]],
                        "a holding records another window")
                    self.assertEqual(
                        [h["ack_deadline"] - opened for h in held],
                        [timedelta(minutes=due)
                         for _, due in self.HOLDINGS[:count]],
                        "a holding is due later than she was owed")
                    self.assertEqual(
                        _at(e["ack_due"]) - opened,
                        timedelta(minutes=self.HOLDINGS[count - 1][1]))


class EveryUrgencyAndNoneGetsItsWindow(_Campus):
    """Over every urgency class the product declares, and no urgency at
    all (0075 admits an unclassified notice). A policy, ratified after the
    release in force, names all four classes and is not monotone. Each
    class's follow-up records the least window of itself and every less
    urgent class, as the policy's; the unclassified notice's records
    routing's fallback as `ungoverned`, with no policy, and is held."""

    DESK, POLICY = "seat-zz-own1041-classes", "policy-zz-own1041-classes"
    NAMED = {"routine": 240, "elevated": 30, "urgent": 60, "critical": 10}
    #: urgency → (the window, its recorded source)
    ROWS = {"routine": (240, "policy"), "elevated": (30, "policy"),
            "urgent": (30, "policy"), "critical": (10, "policy"),
            None: (FALLBACK, "ungoverned")}

    def test_the_table_is_every_class_the_schema_and_the_code_declare(self):
        from packages.spine.notify import owed
        (check,) = self._q(
            "SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE "
            "conrelid = 'spine.notices'::regclass AND conname = "
            "'notices_urgency_check'")[0]
        declared = set(re.findall(r"'(\w+)'::text", check))
        self.assertEqual(declared, set(self.ROWS) - {None},
                         "the schema admits a class this table has no row "
                         "for, or the table names one it does not admit")
        self.assertEqual(set(owed.URGENCY_ORDER), declared)
        self.assertEqual(set(self.NAMED), declared)

    def test_each_class_and_no_class_record_their_window_and_its_source(
            self):
        self._seat(ONCALL, "Own On-Call")
        self.roster(APPROVER, ONCALL)
        app = self._app("own1041-classes")
        notices = {u: self.two_people(("x",), owner=self.DESK,
                                      urgency=u)[1] for u in self.ROWS}
        self.plant(self.DESK, self.POLICY, self.NAMED)
        self.end_and_sweep(app)
        for urgency, (window, source) in self.ROWS.items():
            with self.subTest(urgency=urgency or "none"):
                (e,) = self.owed(notices[urgency]).values()
                self.assertEqual((e["held_by"], e["holder_basis"]),
                                 (ONCALL, "on_call_contact"),
                                 "the follow-up is not held")
                [held] = self.holdings(e["task_id"])
                self.assertEqual(
                    (held["ack_window_minutes"], held["window_source"],
                     held["window_policy"]),
                    (window, source,
                     self.POLICY if source == "policy" else None))
                self.assertEqual(_at(e["ack_due"]) - _at(e["opened_at"]),
                                 timedelta(minutes=window))
                [seal] = self.opened_seals(notices[urgency])[e["task_id"]]
                self.assertEqual(seal["ack_window_minutes"], window)


class EveryUrgencyUnderAPolicyItsNumbersCannotGovern(
        EveryUrgencyAndNoneGetsItsWindow):
    """The same table under a policy whose every number is one no window can
    be (past the schema's bounds of 1 to 1440 minutes, zero, or not a whole
    number): no class takes it, and each records the fallback, `ungoverned`,
    and is held."""

    DESK, POLICY = "seat-zz-own1041-unbound", "policy-zz-own1041-unbound"
    NAMED = {"routine": 1441, "elevated": 0, "urgent": 2000,
             "critical": 7.5}
    ROWS = {u: (FALLBACK, "ungoverned")
            for u in ("routine", "elevated", "urgent", "critical", None)}


# ── (14) the lane: one table over its keys ────────────────────────────────
#: The keys the lane orders by, in `dispatch_read._FOLLOW_UPS`'s order.
LANE_KEYS = ("t.high_need", "t.opened_at", "t.task_id")


class TheLaneOrdersByEveryKey(_Campus):
    """Over every key the lane orders by, two follow-ups that agree on every
    key before it and differ in it; every key after it points the other
    way, so dropping the key or turning it round changes the order. High
    need is a resident who declared she depends on the hall (sealed in the
    notice's snapshot). The instants a follow-up opened are owner writes
    (`restore_reach_tasks` carries no guard), because the opener opens each
    in its own transaction and two never share one."""

    def test_the_table_is_the_order_the_read_declares(self):
        from packages.spine.console import dispatch_read
        order = re.search(r"ORDER BY ([^\n]+)",
                          dispatch_read._FOLLOW_UPS).group(1)
        self.assertEqual(tuple(k.split()[0] for k in order.split(",")),
                         LANE_KEYS, "the lane orders by a key this table "
                         "has no row for")

    def test_two_follow_ups_that_differ_in_one_key_are_listed_by_it(self):
        self._seat(ONCALL, "Own On-Call")
        self.roster(APPROVER, ONCALL)
        app = self._app("own1041-lane")
        node, tag = self.hall()
        plain, dependant = f"own-{tag}-plain", f"own-{tag}-dependant"
        phones = {plain: _phone(20 + 2 * self._n),
                  dependant: _phone(21 + 2 * self._n)}
        self.member(node, plain, sms=phones[plain])
        self._q("INSERT INTO spine.declared_dependencies (tenant_id, "
                "member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s,%s,%s,'space','depends on it',%s)",
                (T, dependant, node, NOW - timedelta(days=5)))
        self._q("INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, opted_out, source, as_of, mirrored_at) "
                "VALUES (%s,%s,'sms',%s,false,'sis.contacts',%s,%s)",
                (T, dependant, phones[dependant], NOW - timedelta(hours=1),
                 NOW))
        card = self.card()
        need = self.dispatching(node, card, [
            (ref, "sms", phones[ref], "queued") for ref in (plain, dependant)])
        cards = {need: card}
        others = []
        for pair in (("b1", "b2"), ("c1", "c2")):
            card, notice, _ = self.two_people(pair)
            cards[notice] = card
            others.append(notice)
        self.end_and_sweep(app)
        hn = self.owed(need)
        self.assertEqual({m: e["high_need"] for m, e in hn.items()},
                         {plain: False, dependant: True},
                         "fixture: one high-need and one ordinary follow-up")
        b, c = ([e for e in self.owed(n).values()] for n in others)
        for e in b + c:
            self.assertFalse(e["high_need"], "fixture: a high-need follow-up")
        b, c = (sorted(e["task_id"] for e in pair) for pair in (b, c))
        (base,) = self._q("SELECT min(opened_at) FROM "
                          "spine.restore_reach_tasks WHERE tenant_id = %s",
                          (T,))[0]
        rows = {
            # high need first: she opened after him
            "t.high_need": ((hn[dependant]["task_id"], 2),
                            (hn[plain]["task_id"], 1)),
            # then the longest open: the earlier has the greater task id
            "t.opened_at": ((b[1], 3), (b[0], 4)),
            # then the task id: both opened at one instant
            "t.task_id": ((c[0], 5), (c[1], 5)),
        }
        self.assertEqual(tuple(rows), LANE_KEYS)
        for pair in rows.values():
            for task, minutes in pair:
                self._q("UPDATE spine.restore_reach_tasks SET opened_at = %s "
                        "WHERE tenant_id = %s AND task_id = %s",
                        (base + timedelta(minutes=minutes), T, task))
        lane = self.lane(ONCALL)
        listed = list(lane)
        for task, f in lane.items():
            self.assertEqual(f["card_id"], cards[f["notice_id"]],
                             "the lane names another card")
        for key, pair in rows.items():
            with self.subTest(key=key):
                want = [task for task, _ in pair]
                self.assertEqual([t for t in listed if t in want], want)
        self.assertEqual(listed, [task for pair in rows.values()
                                  for task, _ in pair],
                         "the whole lane is not in its order")


if __name__ == "__main__":
    unittest.main()
