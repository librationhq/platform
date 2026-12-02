"""PEOPLE THE LAST-INCH SWEEP CANNOT READ OR CLASSIFY ARE TOLD TO A NAMED
HUMAN, AND THEIR CARD HOLDS (issue 844).

The sweep (`notify/restore_reach.py`) refuses to invent a person, a reason
word or a high-need mark when the record cannot say them: a signed audience
it cannot read, a suppression word nobody ruled, a need trace it cannot read,
a person the sealed traces do not carry. Before this change the refusal was a
count in the beat's return and a log line: no console read named the notice,
and a named operator could close the card over everyone on it. Now each
refused notice is a follow-up of the kind `last_inch_refused` on its card (an
escalation task, `escalation.open_task`), sealed `report.stale_escalated`
with the notice, the refusal's code, the count of people refused and the seat
that holds it; the stale lane and the card's holds read name it, the page
lane pages it after hours, the card reaches no terminal while it is open, and
a named human answers it through the stale route.

Ways it can fail, each named before the code and each witnessed below:
  (1) a refusal code nobody decided for: the table over the product's own
      tuple fails until its row is written;
  (2) arm (a) alone on the campus: both early returns pass it by;
  (3) a refusal on a live notice, a clock-ended one, or a harm correction's
      notice on a reopened card is told to nobody, or its card closes over it
      (the return of a reopened card included);
  (4) the seal is missing, carries a person, a wrong count, a wrong code or
      the wrong holder, or is written again on every beat;
  (5) the holds read does not name the notice, its code, its count and the
      seat, or names them for a task of another kind;
  (6) the page goes out in business hours, or not after hours;
  (7) two sweeps write two tasks or two seals; a sweep holding the card
      deadlocks or refuses a named human's answer; a sweep that waited rides
      a task a human answered while it waited;
  (8) the close racing the open closes the card over nobody, or 500s;
  (9) a card closed before the sweep (a worker killed between the end and
      the sweep, or a card closed before this change) gets no follow-up, or
      the follow-up reopens or breaks the close;
  (10) a second notice on the card opens a second task or is not named
       while the first's follow-up is open; the card closes before every
       follow-up is answered;
  (11) more people refused after an answer opens nothing; the same people
       again open another;
  (18) a seal that rode an open follow-up is answered unseen: the stale
       route takes nothing of what the operator read, so a seal committed
       after her read (more people on the notice, a second notice, or a
       seal written while her press waits on the task row) would be closed
       over by her answer. An answer answers only the seals that OPENED its
       follow-up; each (notice, code) that only rode it gets a follow-up of
       its own on the next beat (round one's attack, issue 844);
  (19) the lock timeout outlives the follow-up's transaction, or is set
       before the card lock and so refuses the sweep the card; a card base
       on which the follow-up's axis is decided wrongly;
  (12) a clean notice's people stop being tasked as before; one notice's
       failed follow-up stops the rest, raises into the beat, or names a
       person in the log;
  (13) one notice's answer reused for the next one in the same pass;
  (14) another campus's refused notice reaches this campus's reads;
  (15) a read or the answer without a session;
  (16) a named-notice call writes anything;
  (17) the worker's return, the `errors` list or the sweep's rows change.

Public entries: the worker's beat on the application's runtime role
(`spine_app`, 0116) with the beat's `now` and window passed in, sign-in at
`/api/console/session/login`, `GET /api/console/stale`, `POST
/api/console/stale/{id}/resolve`, `GET /api/console/cards/{id}/holds` and
`POST /api/console/cards/{id}/not-campus`. The refused records are built by
fixture rows, because no product writer seals them (an approval naming no
readable snapshot, a suppression word nobody ruled, a trace whose need is not
a boolean or is missing). Races are held by a lock the test holds or by the
sweep held at its own lock (a named point), observed in `pg_stat_activity`
and `pg_locks`, never by a sleep. Every name, number and address is
fictional (`example.edu`, 201-555-01xx).
"""
import json
import logging
import os
import pathlib
import shutil
import sys
import tempfile
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import restore_reach  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.lifecycle import withdraw_notice  # noqa: E402
from packages.spine.route.apply import ActionRefused, commit_action  # noqa: E402
from packages.spine.statespec.model import TERMINALS  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T = db_util.TENANT
OTHER = "00000000-0000-4000-8000-0000000008a4"
NOW = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)
PASSWORD = "meridian-sandbox"            # 0092's seeded fictional seats
APPROVER, COLLEAGUE, OWNER = "dean-rivera", "r-okafor", "ops-lead"
KIND = "last_inch_refused"
LITERAL = "report.stale_escalated"
ACTOR = {"type": "system_job", "ref": "notify.restore_reach"}
#: A suppression word no ruling gave a meaning.
UNRULED = "a-word-nobody-ruled"
#: The whole sentence the not-campus close answers while an escalation is
#: open (`console_api._a_refusal`, unchanged by this change).
ESCALATION_409 = (
    "this card carries an OPEN escalation — the clock noticed silence, and a "
    "named human must answer it before the card can close (resolve its stale "
    "task first). The store's `stale_blocks_terminals` check is floor 4's "
    "wall: a quiet veto cannot be buried by closing the card over it.")
#: Distinctive fictional names, so a part of a person's ref leaking into a
#: log, a seal or a page is seen, not only the whole ref.
NAMES = ("alder", "birch", "cedar", "damson", "elmwood", "fennel")


def business(_moment):
    return "business_hours"


def after_hours(_moment):
    return "after_hours"


def _phone(n):
    """A dialable fictional number, 201-555-01xx, built at run time."""
    return "+1" + "201" + "555" + f"{100 + n % 100:04d}"


class _Wire:
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, client_ref, body, subject=None):
        self.sent.append(endpoint)
        return f"SM-{client_ref[:12]}"

    def lookup(self, *, client_ref):
        return None


class _WorkerDied(BaseException):
    """The worker process dying: not an `Exception`, so no organ's catch
    takes it."""


class _Campus(unittest.TestCase):
    """One fresh campus per class (db_util: one clone per class), the
    application's runtime role through a login of the class's own, the
    console through the app, and an on-call contact who is a seat."""

    LOGIN = "li844_login"

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ)
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T
        os.environ["SPINE_SESSION_SECRET"] = "last-inch-refused-secret"
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True,
                                   application_name="li844-owner")
        cls.addClassCleanup(cls.conn.close)
        cls.login = f"{cls.LOGIN}_{cls.__name__.lower()}"[:60]
        cls.login_password = "li844-fictional"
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
            # the on-call contact is a seat: pages go to it
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                        "contact_ref) VALUES (%s,%s)", (T, COLLEAGUE))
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
    def _app(self, name, tenant=T):
        """A connection as the product's runtime role (`worker._connect`'s
        shape), proven to be `spine_app` and unprivileged."""
        dsn = db_util.DSN.replace(
            "postgres:test@", f"{self.login}:{self.login_password}@")
        conn = psycopg.connect(dsn, autocommit=True, application_name=name)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (tenant,))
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

    # ── the console, signed in ──────────────────────────────────────────
    def client(self, handle=APPROVER):
        if handle not in self.clients:
            browser = self.TestClient(self.app)
            type(self).addClassCleanup(browser.close)
            r = browser.post("/api/console/session/login",
                             json={"handle": handle, "password": PASSWORD})
            self.assertEqual(r.status_code, 200, r.text)
            self.clients[handle] = browser
        return self.clients[handle]

    def get(self, path):
        r = self.client().get(path)
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def close_card(self, card):
        return self.client().post(
            f"/api/console/cards/{card}/not-campus",
            json={"reason": "a contractor's line, not ours"})

    def answer(self, task):
        return self.client().post(
            f"/api/console/stale/{task}/resolve",
            json={"reason": "walked the hall and checked every door"})

    def lane_row(self, task):
        return [t for t in self.get("/api/console/stale")["tasks"]
                if t["task_id"] == task]

    def held_tasks(self, card):
        return self.get(f"/api/console/cards/{card}/holds")["open_tasks"]

    # ── the record ──────────────────────────────────────────────────────
    def seals(self, notice):
        """`[(card_id, payload)]` of this kind's seals naming `notice`. Each
        payload's `commitments` (round three) is checked by its properties
        here and given as its number, so `seal_of` asserts a seal whole:
        the algorithm's tag and 64 hex characters each, sorted and
        distinct, None exactly for an unreadable signed audience."""
        out = []
        for c, p in self._q(
                "SELECT card_id::text, payload FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = %s "
                "AND payload->>'kind' = %s AND payload->>'notice_id' = %s "
                "ORDER BY staging_seq", (T, LITERAL, KIND, notice)):
            cs = p["commitments"]
            if cs is not None:
                self.assertEqual(cs, sorted(set(cs)))
                for one in cs:
                    self.assertRegex(one, r"\Ahmac-sha256-v1:[0-9a-f]{64}\Z")
            out.append((c, {**p, "commitments": None if cs is None
                            else len(cs)}))
        return out

    def tasks(self, card, tenant=T):
        """`[(task_id, open, resolved_by)]` of this kind on `card`."""
        return [tuple(r) for r in self._q(
            "SELECT task_id::text, resolved_at IS NULL, resolved_by "
            "FROM spine.escalation_tasks WHERE tenant_id = %s "
            "AND card_id = %s AND kind = %s ORDER BY opened_at, task_id",
            (tenant, card, KIND))]

    def opened_at(self, task):
        return self._q("SELECT opened_at FROM spine.escalation_tasks "
                       "WHERE task_id = %s", (task,))[0][0]

    def card_row(self, card):
        return tuple(self._q("SELECT base, stale_pending FROM spine.cards "
                             "WHERE card_id = %s", (card,))[0])

    def pages(self, task):
        return [tuple(r) for r in self._q(
            "SELECT subject_kind, subject_id::text, card_id::text, "
            "contact_ref, channel, acked_at FROM spine.pages "
            "WHERE tenant_id = %s AND subject_id = %s", (T, task))]

    def page_seals(self, task):
        return [p for (p,) in self._q(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'page.sent' AND payload->>'subject_id' = %s",
            (T, task))]

    def seal_of(self, card, task, notice, code, people, holder=OWNER,
                basis="notice_owner", opening=True):
        """A seal whole. `opening`: it was written in the transaction that
        opened its follow-up (round three); a rider's is False. Its
        commitments are as many as `people` (see `seals`)."""
        return (card, {"kind": KIND, "task_id": task, "notice_id": notice,
                       "code": code, "people": people, "commitments": people,
                       "opening": opening, "holder": holder,
                       "basis": basis, "_actor": ACTOR})

    def held_of(self, task, refused, holder=OWNER, basis="notice_owner"):
        return {"task_id": task, "kind": KIND,
                "opened_at": self.opened_at(task),
                "refused": [{"notice_id": n, "code": c, "people": p}
                            for n, c, p in refused],
                "holder": holder, "basis": basis}

    def held(self, card):
        """The holds read's open tasks, `opened_at` parsed."""
        out = []
        for t in self.held_tasks(card):
            out.append({**t, "opened_at": datetime.fromisoformat(
                t["opened_at"])})
        return out

    # ── a beat ──────────────────────────────────────────────────────────
    def beat(self, conn, window=business, **kw):
        out = worker.beat(conn, tenant_id=kw.pop("tenant", T),
                          adapter=_Wire(), email_adapter=_Wire(),
                          window_at=window, now=NOW, **kw)
        self.assertNotIn("last_inch", out["errors"], out["errors"])
        return out

    # ── cards, people and refused notices, by fixture rows ──────────────
    _n = 0

    def card(self, base="triaged", resolve="none", protect="none",
             prior=None, tenant=T):
        return self._q(
            "INSERT INTO spine.cards (tenant_id, base, resolve, protect, "
            "prior_terminal) VALUES (%s,%s,%s,%s,%s) RETURNING card_id::text",
            (tenant, base, resolve, protect, prior))[0][0]

    def people(self, n):
        """A hall and `n` residents of it, each with a text number."""
        type(self)._n += 1
        node = f"space-li844-{self._n:03d}"
        self._q("INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,%s,'space',%s,"
                "'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (T, self.release, self.ontology, node,
                 f"Refused Hall {self._n}"))
        refs = []
        for i in range(n):
            ref = f"li844-{self._n:03d}-{NAMES[i]}"
            refs.append(ref)
            self._q("INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (T, ref, node, NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
            self._q("INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at, opted_out) VALUES (%s,%s,'sms',%s,"
                    "'sis.contacts',%s,%s,false)",
                    (T, ref, _phone(self._n * 6 + i),
                     NOW - timedelta(hours=1), NOW))
        return node, refs

    def slot(self, card, tenant=T, status="unserved"):
        """The card's first audience slot, made when it has none."""
        rows = self._q("SELECT audience_idx FROM spine.audiences WHERE "
                       "tenant_id = %s AND card_id = %s ORDER BY "
                       "audience_idx LIMIT 1", (tenant, card))
        if rows:
            return rows[0][0]
        self._q("INSERT INTO spine.audiences (tenant_id, card_id, "
                "audience_idx, status) VALUES (%s,%s,0,%s)",
                (tenant, card, status))
        return 0

    #: How each refusal is built. A code the product adds later has no row
    #: here, and the tables below fail until someone decides it.
    BUILT = {
        "signed_audience_unreadable": None,     # no people: no snapshot
        "unknown_suppression_reason": "",       # the real snapshot
        "high_need_unreadable": "jsonb_set(inclusion_traces, '{0,high_need}', "
                                "'\"maybe\"'::jsonb)",
        "unclassifiable_person": "inclusion_traces #- '{0,high_need}'",
    }

    def refused(self, card, code, n=2, *, state="dispatching", harm=False,
                owner=OWNER, tenant=T):
        """A notice on `card` the sweep refuses on `code`, built by rows.
        `state` `dispatching` with its expiry at the database's clock is a
        notice the beat's own end makes `dispatch_expired`;
        `notice_active` is live; `dispatch_expired` is ended by rows.
        Returns `(notice, people, refs)`: `people` is the count the seal
        must carry (None for an unreadable signed audience)."""
        spec = self.BUILT[code]
        refs = []
        if spec is None and state != "dispatching":
            idx = self.slot(card, tenant)
            snapshot = "li844-not-a-snapshot"
        else:
            node, refs = self.people(n)
            d = assess_and_draft(self.conn, tenant_id=tenant, card_id=card,
                                 entities=[node], owner_ref=owner, now=NOW,
                                 urgency="urgent")
            draft, snapshot = str(d["notice_id"]), str(d["snapshot_id"])
            idx = self._q("SELECT audience_idx FROM spine.notices WHERE "
                          "notice_id = %s", (draft,))[0][0]
            withdraw_notice(self.conn, tenant_id=tenant, notice_id=draft,
                            actor_ref=APPROVER,
                            reason="superseded by the send below")
            if spec is None:
                # the reviewer's shape (#844): an approval whose artifact
                # names no readable snapshot, over a hall that was assessed
                snapshot = "li844-not-a-snapshot"
            elif spec:
                snapshot = self._q(
                    "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
                    "criteria_version, graph_release_ref, memberships_digest,"
                    " threshold_versions, recipient_count, inclusion_traces)"
                    " SELECT tenant_id, card_id, criteria_version, "
                    "graph_release_ref, memberships_digest, "
                    "threshold_versions, recipient_count, " + spec + " "
                    "FROM spine.impact_snapshots WHERE snapshot_id = %s "
                    "RETURNING snapshot_id::text", (snapshot,))[0][0]
        approval = self._q(
            "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
            "reason, rendering_hash, artifact) VALUES (%s,%s,%s,"
            "'the outage affects the hall',%s,%s::jsonb) "
            "RETURNING approval_id", (tenant, card, APPROVER, b"\x00",
                                      json.dumps({"snapshot_id": snapshot})))
        expiry = ("clock_timestamp() + interval '1 day'"
                  if state == "notice_active" else "clock_timestamp()")
        notice = self._q(
            "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
            "state, owner_ref, approval_id, expiry, harm_correction) VALUES "
            f"(%s,%s,%s,%s,%s,%s,{expiry},%s) RETURNING notice_id::text",
            (tenant, card, idx, state, owner, approval[0][0], harm))[0][0]
        for i, ref in enumerate(refs):
            unruled = code == "unknown_suppression_reason"
            self._q("INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, endpoint, state, "
                    "detail) VALUES (%s,%s,%s,'sms',%s,%s,%s)",
                    (tenant, notice, ref, _phone(self._n * 6 + i),
                     "endpoint_suppressed" if unruled else "failed",
                     UNRULED if unruled else None))
        if state == "dispatch_expired":
            self._q("UPDATE spine.audiences SET status = 'served' WHERE "
                    "tenant_id = %s AND card_id = %s AND audience_idx = %s",
                    (tenant, card, idx))
        if spec is None:
            refs = []          # an unreadable audience names nobody
        return notice, (None if spec is None else len(refs)), refs

    def ghost(self, notice, name="ghost"):
        """One more person on `notice` the sealed traces do not carry."""
        self._q("INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state) VALUES "
                "(%s,%s,%s,'sms',%s,'failed')",
                (T, notice, f"li844-{name}", _phone(99)))

    def codes(self):
        """The product's own tuple, and this module's rows for it."""
        codes = restore_reach.REFUSAL_CODES
        self.assertEqual(set(self.BUILT), set(codes),
                         "a refusal code has no row in this table: decide "
                         "how it is built and what it must show")
        return codes

    # ── observing locks, never sleeping past them ───────────────────────
    def until(self, predicate, what):
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            if predicate():
                return
            time.sleep(0.02)
        with psycopg.connect(db_util.DSN, autocommit=True) as obs:
            seen = obs.execute(
                "SELECT state, wait_event_type, left(query, 70) FROM "
                "pg_stat_activity WHERE datname = current_database() "
                "AND pid <> pg_backend_pid()").fetchall()
        self.fail(f"never observed: {what}; backends: {seen}")

    def waiting_on(self, statement):
        """How many backends wait on a lock while running `statement`."""
        with psycopg.connect(db_util.DSN, autocommit=True) as obs:
            return obs.execute(
                "SELECT count(*) FROM pg_stat_activity WHERE datname = "
                "current_database() AND wait_event_type = 'Lock' "
                "AND query LIKE %s", (statement + "%",)).fetchone()[0]

    def waited_past_deadlock_check(self):
        """A backend has waited on a lock longer than PostgreSQL's deadlock
        check, so that check has run for it and found no cycle."""
        with psycopg.connect(db_util.DSN, autocommit=True) as obs:
            return obs.execute(
                "SELECT count(*) FROM pg_locks WHERE NOT granted AND "
                "waitstart < clock_timestamp() - "
                "current_setting('deadlock_timeout')::interval").fetchone()[0]


# ── (1) to (6): the table over every refusal ───────────────────────────────
class EveryRefusalIsTold(_Campus):

    def test_each_refusal_of_a_clock_ended_notice_is_told_held_paged_and_answered(
            self):
        """ONE ROW PER REFUSAL CODE, read from the product's tuple. Each:
        a clock-ended notice the beat's own end makes `dispatch_expired`,
        refused on that code; a beat in business hours as `spine_app`.
        Then, whole: the stale lane's row, the seal, the holds read's task,
        the not-campus 409 and its sentence, no page; a beat after hours
        pages it once and seals nothing more; a named human answers it
        through the stale route; the close then answers 200; and a next
        beat opens nothing and seals nothing."""
        app = self._app("li844-table")
        for code in self.codes():
            with self.subTest(code=code):
                card = self.card()
                notice, people, refs = self.refused(card, code)
                self.beat(app)
                (task, is_open, by), = self.tasks(card)
                self.assertEqual((is_open, by), (True, None))
                self.assertEqual(self.card_row(card), ("triaged", True))
                self.assertEqual(self.lane_row(task), [{
                    "task_id": task, "card_id": card, "kind": KIND,
                    "opened_at": self.opened_at(task).isoformat(),
                    "age_minutes": 0}])
                self.assertEqual(self.seals(notice), [self.seal_of(
                    card, task, notice, code, people)])
                self.assertEqual(self.held(card), [self.held_of(
                    task, [(notice, code, people)])])
                self.assertEqual(self.pages(task), [])
                r = self.close_card(card)
                self.assertEqual((r.status_code, r.json()),
                                 (409, {"detail": ESCALATION_409}))

                self.beat(app, after_hours)
                self.assertEqual(self.pages(task), [(
                    "escalation_task", task, card, COLLEAGUE, "seam", None)])
                (paged,) = self.page_seals(task)
                self.assertEqual(paged["kind"], KIND)
                self.assertEqual(len(self.seals(notice)), 1)
                self.assertEqual(len(self.tasks(card)), 1)

                r = self.answer(task)
                self.assertEqual((r.status_code, r.json()),
                                 (200, {"resolved": True, "task_id": task}))
                self.assertEqual(self.tasks(card), [(task, False, APPROVER)])
                self.assertEqual(self.held_tasks(card), [])
                r = self.close_card(card)
                self.assertEqual((r.status_code, r.json()), (200, {
                    "disposed": "not_campus", "card_id": card}))

                self.beat(app, after_hours)
                self.assertEqual(self.tasks(card), [(task, False, APPROVER)])
                self.assertEqual(len(self.seals(notice)), 1)
                self.assertEqual(self.card_row(card),
                                 ("closed_not_campus", False))
                text = json.dumps([p for _c, p in self.seals(notice)]
                                  + self.page_seals(task))
                for ref in refs:
                    for part in (ref, ref.rsplit("-", 1)[1]):
                        self.assertNotIn(part, text)

    def test_each_refusal_a_live_notice_can_carry_holds_its_card(self):
        """The arms that fire on a notice still in effect (`notice_active`),
        each its own card. An unreadable signed audience is read only for a
        notice the clock ended, so it has no live row, and the table says
        so rather than skipping it silently."""
        app = self._app("li844-live")
        live = [c for c in self.codes() if c != "signed_audience_unreadable"]
        self.assertEqual(set(self.codes()) - set(live),
                         {"signed_audience_unreadable"})
        for code in live:
            with self.subTest(code=code):
                card = self.card()
                notice, people, _refs = self.refused(
                    card, code, 3, state="notice_active")
                # an open escalation of another kind already on the card
                # (fixture rows, `escalation._open`'s task and axis): the
                # follow-up is its own task, and the new fields are empty
                # for the other kind
                (other,) = self._q(
                    "INSERT INTO spine.escalation_tasks (tenant_id, card_id,"
                    " kind, opened_at) VALUES (%s,%s,'notice_draft',"
                    "now() - interval '1 minute') RETURNING task_id::text, "
                    "opened_at", (T, card))
                self._q("UPDATE spine.cards SET stale_pending = true "
                        "WHERE card_id = %s", (card,))
                self.beat(app)
                (task, is_open, _by), = self.tasks(card)
                self.assertTrue(is_open)
                self.assertEqual(self.seals(notice), [self.seal_of(
                    card, task, notice, code, 3)])
                self.assertEqual(self.held(card), [
                    {"task_id": other[0], "kind": "notice_draft",
                     "opened_at": other[1], "refused": [], "holder": None,
                     "basis": None},
                    self.held_of(task, [(notice, code, 3)])])
                r = self.close_card(card)
                self.assertEqual((r.status_code, r.json()),
                                 (409, {"detail": ESCALATION_409}))

    def test_each_refusal_on_a_reopened_cards_correction_holds_its_return(
            self):
        """A harm correction's notice on a card reopened for correction:
        each refusal opens the follow-up on the card and the return
        (`reterminalize`, the engine the terminal organ calls) is refused
        for the open escalation."""
        app = self._app("li844-reopened")
        for code in self.codes():
            with self.subTest(code=code):
                card = self.card()
                notice, people, _refs = self.refused(
                    card, code, 2, harm=True,
                    state=("dispatch_expired"
                           if code == "signed_audience_unreadable"
                           else "notice_active"))
                self._q("UPDATE spine.cards SET base = "
                        "'reopened_for_correction', prior_terminal = "
                        "'closed_not_campus' WHERE card_id = %s", (card,))
                self.beat(app)
                (task, is_open, _by), = self.tasks(card)
                self.assertTrue(is_open)
                self.assertEqual(self.seals(notice), [self.seal_of(
                    card, task, notice, code, people)])
                with self.assertRaises(ActionRefused) as refused:
                    commit_action(app, T, card, "reterminalize",
                                  lambda c: {}, expect_base=
                                  "reopened_for_correction")
                self.assertIn("escalation", refused.exception.holds)

    def test_a_named_notice_call_raises_and_writes_nothing(self):
        """A call that names a notice raises, as on main, and writes no
        task and no seal, for every refusal code."""
        app = self._app("li844-named")
        for code in self.codes():
            with self.subTest(code=code):
                card = self.card()
                notice, _people, _refs = self.refused(
                    card, code, 2,
                    state=("dispatch_expired"
                           if code == "signed_audience_unreadable"
                           else "notice_active"))
                with self.assertRaises(Exception):
                    restore_reach.open_restore_reach_tasks(
                        app, tenant_id=T, notice_id=notice, errors=[])
                self.assertEqual(self.tasks(card), [])
                self.assertEqual(self.seals(notice), [])
                self.assertEqual(self.card_row(card), ("triaged", False))


# ── (7) to (9): races, a killed worker, a card already closed ──────────────
class TheRaces(_Campus):

    def test_two_sweeps_at_once_write_one_task_and_one_seal(self):
        card = self.card()
        notice, _people, _refs = self.refused(
            card, "signed_audience_unreadable", state="dispatch_expired")
        a, b = self._app("li844-sweep-a"), self._app("li844-sweep-b")
        lock = "SELECT base, protect FROM spine.cards"
        with ThreadPoolExecutor(max_workers=2) as pool:
            with self.conn.transaction(), self.conn.cursor() as cur:
                cur.execute("SELECT 1 FROM spine.cards WHERE card_id = %s "
                            "FOR NO KEY UPDATE", (card,))
                fa = pool.submit(self.beat, a)
                fb = pool.submit(self.beat, b)
                self.until(lambda: self.waiting_on(lock) == 2,
                           "both sweeps waiting on the card")
            fa.result(timeout=60), fb.result(timeout=60)
        (task, is_open, _by), = self.tasks(card)
        self.assertTrue(is_open)
        self.assertEqual(self.seals(notice), [self.seal_of(
            card, task, notice, "signed_audience_unreadable", None)])

    def _held_sweep(self, notice, after_lock):
        """`restore_reach.lock_notice_parent`, held at a named point for
        `notice` alone (the campus's other refused notices pass): after the
        card and notice locks (`after_lock`) or before them. Returns the
        patcher and the two events (`held`: the sweep is there; `go`)."""
        real = restore_reach.lock_notice_parent
        held, go = threading.Event(), threading.Event()

        def at_the_point(cur, **kw):
            mine = kw.get("notice_id") == notice
            if mine and not after_lock:
                held.set()
                go.wait(30)
            out = real(cur, **kw)
            if mine and after_lock:
                held.set()
                go.wait(30)
            return out
        return (mock.patch.object(restore_reach, "lock_notice_parent",
                                  at_the_point), held, go)

    def test_a_named_humans_answer_while_a_sweep_holds_the_card_waits_and_reopens_its_seal(
            self):
        """Round three (issue 844): nothing yields. The sweep holds the card
        (and the notice) and seals one more person against the open
        follow-up, which it reads with a plain statement; the named human's
        answer locks the task, then waits for the card inside its reopen.
        The sweep commits its seal, the answer then reopens it on a new
        follow-up and commits (200), and the close is refused: nothing is
        logged as failed, and a next beat writes nothing."""
        card = self.card()
        notice, _p, refs = self.refused(card, "unclassifiable_person", 1,
                                        state="notice_active")
        app = self._app("li844-answer-held")
        self.beat(app)
        (task, _o, _b), = self.tasks(card)
        self.ghost(notice)
        patcher, held, go = self._held_sweep(notice, after_lock=True)
        with patcher, ThreadPoolExecutor(max_workers=2) as pool:
            sweep = pool.submit(self.beat, app)
            self.assertTrue(held.wait(30))
            answer = pool.submit(self.answer, task)
            self.until(lambda: self.waiting_on(
                "SELECT base FROM spine.cards") == 1,
                "the answer waiting on the held card")
            go.set()
            r = answer.result(timeout=60)
            sweep.result(timeout=60)
        self.assertEqual((r.status_code, r.json()),
                         (200, {"resolved": True, "task_id": task}))
        (_t, o1, by), (new, o2, _b) = self.tasks(card)
        self.assertEqual((_t, o1, by, o2), (task, False, APPROVER, True))
        self.assertEqual(self.seals(notice), [
            self.seal_of(card, task, notice, "unclassifiable_person", 1),
            self.seal_of(card, task, notice, "unclassifiable_person", 2,
                         opening=False),
            self.seal_of(card, new, notice, "unclassifiable_person", 2)])
        self.assertEqual(self.close_card(card).status_code, 409)
        self.beat(app)
        self.assertEqual(len(self.seals(notice)), 3)
        self.assertEqual(len(self.tasks(card)), 2)

    def test_an_answer_committed_while_a_sweep_waits_is_read_after_the_lock(
            self):
        """The reverse: the sweep has derived the refusal and waits to take
        the card; the named human's answer commits meanwhile. With more
        people refused than were sealed, the sweep reads the task AFTER the
        lock, sees it answered, and opens a new follow-up for the seal
        rather than riding the answered one."""
        card = self.card()
        notice, _p, _refs = self.refused(card, "unclassifiable_person", 1,
                                         state="notice_active")
        app = self._app("li844-answer-waits")
        self.beat(app)
        (task, _o, _b), = self.tasks(card)
        self.ghost(notice)
        patcher, held, go = self._held_sweep(notice, after_lock=False)
        with patcher, ThreadPoolExecutor(max_workers=1) as pool:
            sweep = pool.submit(self.beat, app)
            self.assertTrue(held.wait(30))
            r = self.answer(task)
            self.assertEqual(r.status_code, 200, r.text)
            go.set()
            sweep.result(timeout=60)
        (old, o1, _b1), (new, o2, _b2) = self.tasks(card)
        self.assertEqual((old, o1, o2), (task, False, True))
        self.assertEqual(self.seals(notice)[1:], [self.seal_of(
            card, new, notice, "unclassifiable_person", 2)])
        self.assertEqual(self.card_row(card), ("triaged", True))

    def test_the_close_racing_the_open_in_either_order_holds_or_records(
            self):
        """Both wait on the card's lock, in each order. The close first:
        it closes (200) and the sweep then finds the card terminal under
        its lock, writes the task with no axis and seals it; nothing
        raises. The sweep first: it opens the task and the close is refused
        409 with the escalation's sentence."""
        lock = "SELECT base, protect FROM spine.cards"
        for order in ("close_first", "open_first"):
            with self.subTest(order=order):
                card = self.card()
                notice, _p, _r = self.refused(
                    card, "signed_audience_unreadable",
                    state="dispatch_expired")
                app = self._app(f"li844-race-{order}")
                with ThreadPoolExecutor(max_workers=2) as pool:
                    with self.conn.transaction(), self.conn.cursor() as cur:
                        cur.execute("SELECT 1 FROM spine.cards WHERE "
                                    "card_id = %s FOR NO KEY UPDATE",
                                    (card,))
                        if order == "close_first":
                            closed = pool.submit(self.close_card, card)
                            self.until(lambda: self.waiting_on("") == 1,
                                       "the close waiting")
                            sweep = pool.submit(self.beat, app)
                            self.until(lambda: self.waiting_on(lock) == 1,
                                       "the sweep waiting")
                        else:
                            sweep = pool.submit(self.beat, app)
                            self.until(lambda: self.waiting_on(lock) == 1,
                                       "the sweep waiting")
                            closed = pool.submit(self.close_card, card)
                            self.until(lambda: self.waiting_on("") == 2,
                                       "the close waiting")
                    r = closed.result(timeout=60)
                    sweep.result(timeout=60)
                (task, is_open, _by), = self.tasks(card)
                self.assertTrue(is_open)
                self.assertEqual(self.seals(notice), [self.seal_of(
                    card, task, notice, "signed_audience_unreadable", None)])
                if order == "close_first":
                    self.assertEqual(r.status_code, 200, r.text)
                    self.assertEqual(self.card_row(card),
                                     ("closed_not_campus", False))
                else:
                    self.assertEqual((r.status_code, r.json()),
                                     (409, {"detail": ESCALATION_409}))
                    self.assertEqual(self.card_row(card), ("triaged", True))
                self.assertEqual(self.held(card), [self.held_of(
                    task, [(notice, "signed_audience_unreadable", None)])])

    def test_a_card_closed_before_the_sweep_gets_its_follow_up_and_stays_closed(
            self):
        """Two roads to a card already terminal when the sweep comes: the
        worker killed between the end and the sweep with a named human's
        close in that window, and a card closed before this change landed
        (built closed by rows). Each: the task with no axis and its seal,
        listed on the stale lane and the holds read, paged after hours,
        answered through the stale route; the close is not undone; a reopen
        of the card cannot return while the task is open."""
        app = self._app("li844-closed-before")
        for road in ("killed_worker", "closed_before_this_change"):
            with self.subTest(road=road):
                if road == "killed_worker":
                    card = self.card()
                    notice, _p, _r = self.refused(
                        card, "signed_audience_unreadable")
                    with mock.patch.object(worker, "_sweep",
                                           side_effect=_WorkerDied()):
                        with self.assertRaises(_WorkerDied):
                            worker.beat(app, tenant_id=T, adapter=_Wire(),
                                        email_adapter=_Wire(),
                                        window_at=business, now=NOW)
                    self.assertEqual(self.tasks(card), [])
                    r = self.close_card(card)
                    self.assertEqual(r.status_code, 200, r.text)
                else:
                    card = self.card(base="closed_not_campus")
                    self.slot(card, status="served")   # a closed card's
                    notice, _p, _r = self.refused(
                        card, "signed_audience_unreadable",
                        state="dispatch_expired")
                self.beat(app, after_hours)
                (task, is_open, _by), = self.tasks(card)
                self.assertTrue(is_open)
                self.assertEqual(self.card_row(card),
                                 ("closed_not_campus", False))
                self.assertEqual(self.seals(notice), [self.seal_of(
                    card, task, notice, "signed_audience_unreadable", None)])
                self.assertEqual([r["kind"] for r in self.lane_row(task)],
                                 [KIND])
                self.assertEqual(self.held(card), [self.held_of(
                    task, [(notice, "signed_audience_unreadable", None)])])
                self.assertEqual(len(self.pages(task)), 1)
                commit_action(app, T, card, "reopen_for_correction",
                              lambda c: {"reason": "a fictional reopen",
                                         "_actor": {"type": "human",
                                                    "ref": APPROVER}},
                              expect_base="closed_not_campus")
                with self.assertRaises(ActionRefused) as refused:
                    commit_action(app, T, card, "reterminalize",
                                  lambda c: {}, expect_base=
                                  "reopened_for_correction")
                self.assertIn("escalation", refused.exception.holds)
                r = self.answer(task)
                self.assertEqual(r.status_code, 200, r.text)
                self.beat(app)
                self.assertEqual(self.tasks(card), [(task, False, APPROVER)])
                self.assertEqual(len(self.seals(notice)), 1)


# ── (10) to (16) ───────────────────────────────────────────────────────────
class TheRecord(_Campus):

    def test_a_second_notice_rides_the_open_follow_up_and_is_asked_again_on_its_own(
            self):
        """Two refused notices on one card, the same code, a smaller count
        and another owner on the second: the second's seal rides the open
        task at once, the holds read names both and the seat of the notice
        that opened it, and the close is refused. The answer answers the
        first only (the route takes nothing of what the operator read): in
        its own transaction it opens a follow-up of the second's own (round
        three), sealed with its own seat, naming it alone, and the next beat
        seals the first nothing more. A third notice rides that one and is
        asked again on its own by that one's answer. The card closes only
        once every follow-up is answered, and a later beat writes
        nothing."""
        code = "unknown_suppression_reason"
        app = self._app("li844-two")
        card = self.card()
        first, _p1, _r1 = self.refused(card, code, 2)
        self.beat(app)
        (task, _o, _b), = self.tasks(card)
        second, _p2, _r2 = self.refused(card, code, 1, owner=COLLEAGUE)
        self.beat(app)
        self.assertEqual(self.tasks(card), [(task, True, None)])
        self.assertEqual(self.seals(first), [self.seal_of(
            card, task, first, code, 2)])
        self.assertEqual(self.seals(second), [self.seal_of(
            card, task, second, code, 1, holder=COLLEAGUE, opening=False)])
        self.assertEqual(self.held(card), [self.held_of(task, [
            (first, code, 2), (second, code, 1)])])
        r = self.close_card(card)
        self.assertEqual((r.status_code, r.json()),
                         (409, {"detail": ESCALATION_409}))
        self.assertEqual(self.answer(task).status_code, 200)

        self.beat(app)
        (_t, _o1, _b1), (own, is_open, _b2) = self.tasks(card)
        self.assertTrue(is_open)
        self.assertEqual(self.seals(first), [self.seal_of(
            card, task, first, code, 2)])
        self.assertEqual(self.seals(second), [
            self.seal_of(card, task, second, code, 1, holder=COLLEAGUE,
                         opening=False),
            self.seal_of(card, own, second, code, 1, holder=COLLEAGUE)])
        self.assertEqual(self.held(card), [self.held_of(
            own, [(second, code, 1)], holder=COLLEAGUE)])
        r = self.close_card(card)
        self.assertEqual((r.status_code, r.json()),
                         (409, {"detail": ESCALATION_409}))

        third, _p3, _r3 = self.refused(card, code, 1)
        self.beat(app)
        self.assertEqual(self.seals(third), [self.seal_of(
            card, own, third, code, 1, opening=False)])
        self.assertEqual(self.held(card), [self.held_of(
            own, [(second, code, 1), (third, code, 1)], holder=COLLEAGUE)])
        self.assertEqual(self.answer(own).status_code, 200)
        self.beat(app)
        (_t, _o1, _b1), (_s, _o2, _b2), (last, is_open, _b3) = \
            self.tasks(card)
        self.assertTrue(is_open)
        self.assertEqual(self.seals(third)[1:], [self.seal_of(
            card, last, third, code, 1)])
        self.assertEqual(self.held(card), [self.held_of(
            last, [(third, code, 1)])])
        self.assertEqual(self.answer(last).status_code, 200)
        r = self.close_card(card)
        self.assertEqual(r.status_code, 200, r.text)
        self.beat(app)
        self.assertEqual(self.tasks(card), [(task, False, APPROVER),
                                            (own, False, APPROVER),
                                            (last, False, APPROVER)])
        self.assertEqual([len(self.seals(n)) for n in (first, second, third)],
                         [1, 2, 2])

    def test_more_people_after_an_answer_open_a_new_follow_up_and_the_same_people_none(
            self):
        """More people refused while the follow-up is open: a second seal
        rides it and the holds read shows the larger count at once. The
        answer answers only the people the follow-up was opened for, so it
        opens a follow-up for the rider's people itself (round three); after
        that one's answer, the same people again open nothing and more
        people open a new follow-up. And the same notice refused on another code with the
        same count is sealed again: the seal is per notice AND code."""
        app = self._app("li844-more")
        card = self.card()
        notice, _p, refs = self.refused(card, "unclassifiable_person", 1,
                                        state="notice_active")
        self.beat(app)
        (task, _o, _b), = self.tasks(card)
        self.ghost(notice, "ghost-one")
        self.beat(app)
        self.assertEqual(self.tasks(card), [(task, True, None)])
        self.assertEqual(self.seals(notice), [
            self.seal_of(card, task, notice, "unclassifiable_person", 1),
            self.seal_of(card, task, notice, "unclassifiable_person", 2,
                         opening=False)])
        self.assertEqual(self.held(card), [self.held_of(
            task, [(notice, "unclassifiable_person", 2)])])
        self.assertEqual(self.answer(task).status_code, 200)
        self.beat(app)
        (_t, _o, _b), (again, is_open, _by) = self.tasks(card)
        self.assertTrue(is_open)
        self.assertEqual(self.seals(notice)[2:], [self.seal_of(
            card, again, notice, "unclassifiable_person", 2)])
        self.assertEqual(self.held(card), [self.held_of(
            again, [(notice, "unclassifiable_person", 2)])])
        self.assertEqual(self.answer(again).status_code, 200)
        self.beat(app)
        self.assertEqual(self.tasks(card), [(task, False, APPROVER),
                                            (again, False, APPROVER)])
        self.assertEqual(len(self.seals(notice)), 3)
        self.ghost(notice, "ghost-two")
        self.beat(app)
        (_t, _o, _b), _again, (new, is_open, _by) = self.tasks(card)
        self.assertTrue(is_open)
        self.assertEqual(self.seals(notice)[3:], [self.seal_of(
            card, new, notice, "unclassifiable_person", 3)])
        self.assertEqual(self.held(card), [self.held_of(
            new, [(notice, "unclassifiable_person", 3)])])
        self.beat(app)
        self.assertEqual(len(self.seals(notice)), 4)
        self.assertEqual(len(self.tasks(card)), 3)
        # the same notice and count, now refused on a suppression word
        # nobody ruled (that arm is asked before the need): one person's
        # mail leg carries it
        self._q("INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, detail)"
                " VALUES (%s,%s,%s,'email','li844-mail@example.edu',"
                "'endpoint_suppressed',%s)", (T, notice, refs[0], UNRULED))
        self.beat(app)
        self.assertEqual(self.seals(notice)[4:], [self.seal_of(
            card, new, notice, "unknown_suppression_reason", 3,
            opening=False)])

    def test_a_failed_follow_up_is_logged_by_notice_and_code_and_retried(
            self):
        """One notice's follow-up fails inside its own transaction: it is
        rolled back whole, logged by notice id and code (never a person),
        the other notice's follow-up and the beat go on, and the next beat
        writes it."""
        app = self._app("li844-fault")
        bad_card, good_card = self.card(), self.card()
        bad, _p, refs = self.refused(bad_card, "unclassifiable_person", 2,
                                     state="notice_active")
        good, _q, _r = self.refused(good_card, "unclassifiable_person", 1,
                                    state="notice_active")
        cls = app.cursor_factory
        real, seen = cls.execute, []

        def fault(cur, query, params=None, *args, **kwargs):
            result = real(cur, query, params, *args, **kwargs)
            if (str(query).startswith("INSERT INTO spine.event_staging")
                    and bad in json.dumps([str(p) for p in params or ()])
                    and not seen):
                seen.append(query)
                raise RuntimeError("planted fault after the seal")
            return result

        with mock.patch.object(cls, "execute", fault):
            with self.assertLogs("packages.spine.notify.restore_reach",
                                 "ERROR") as logged:
                self.beat(app)
        self.assertEqual(len(seen), 1)
        self.assertEqual(self.tasks(bad_card), [])
        self.assertEqual(self.seals(bad), [])
        self.assertEqual(self.card_row(bad_card), ("triaged", False))
        self.assertEqual(len(self.tasks(good_card)), 1)
        lines = [ln for ln in logged.output
                 if bad in ln and "RuntimeError" in ln]
        self.assertEqual(len(lines), 1, logged.output)
        self.assertIn("code=unclassifiable_person", lines[0])
        for ref in refs:
            for part in (ref, ref.rsplit("-", 1)[1]):
                self.assertNotIn(part, "\n".join(logged.output))
        self.beat(app)
        (task, is_open, _by), = self.tasks(bad_card)
        self.assertTrue(is_open)
        self.assertEqual(self.seals(bad), [self.seal_of(
            bad_card, task, bad, "unclassifiable_person", 2)])

    def test_the_seat_is_resolved_when_the_holds_are_read(self):
        """The seal records who held it at the opening; the holds read
        names who holds it now (`owed.resolve_holder`): the notice's owner
        leaves, and the on-call seat is named."""
        app = self._app("li844-seat")
        card = self.card()
        notice, _p, _r = self.refused(card, "unknown_suppression_reason", 1)
        self.beat(app)
        (task, _o, _b), = self.tasks(card)
        self._q("UPDATE spine.operators SET active = false WHERE "
                "tenant_id = %s AND handle = %s", (T, OWNER))
        self.addCleanup(self._q, "UPDATE spine.operators SET active = true "
                        "WHERE tenant_id = %s AND handle = %s", (T, OWNER))
        self.assertEqual(self.seals(notice), [self.seal_of(
            card, task, notice, "unknown_suppression_reason", 1)])
        self.assertEqual(self.held(card), [self.held_of(
            task, [(notice, "unknown_suppression_reason", 1)],
            holder=COLLEAGUE, basis="on_call_contact")])

    def test_after_hours_with_no_on_call_contact_nobody_is_paged_and_the_card_holds(
            self):
        app = self._app("li844-no-contact")
        contact = self._q("DELETE FROM spine.oncall_contacts WHERE "
                          "tenant_id = %s RETURNING contact_ref", (T,))
        self.addCleanup(self._q, "INSERT INTO spine.oncall_contacts "
                        "(tenant_id, contact_ref) VALUES (%s,%s)",
                        (T, contact[0][0]))
        card = self.card()
        notice, _p, _r = self.refused(card, "signed_audience_unreadable")
        out = self.beat(app, after_hours)
        self.assertEqual(out["page"].get("unconfigured"), "oncall_contact")
        (task, is_open, _by), = self.tasks(card)
        self.assertTrue(is_open)
        self.assertEqual(self.pages(task), [])
        r = self.close_card(card)
        self.assertEqual((r.status_code, r.json()),
                         (409, {"detail": ESCALATION_409}))

    def test_another_campus_refusal_stays_on_its_own_campus(self):
        """A refused notice on another campus: this campus's beat writes
        nothing on it and this campus's reads do not list it; its own
        campus's beat tells it there."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s,'li844-other',"
                        "'Other College (synthetic)',true)", (OTHER,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (OTHER,))
        try:
            theirs = self.card(tenant=OTHER)
            notice, _p, _r = self.refused(
                theirs, "signed_audience_unreadable",
                state="dispatch_expired", tenant=OTHER)
        finally:
            self._q("SELECT set_config('app.tenant_id',%s,false)", (T,))
        ours = self._app("li844-ours")
        self.beat(ours)
        self.assertEqual(self.tasks(theirs, OTHER), [])
        r = self.client().get(f"/api/console/cards/{theirs}/holds")
        self.assertEqual(r.status_code, 404, r.text)
        self.beat(self._app("li844-theirs", OTHER), tenant=OTHER)
        (task, is_open, _by), = self.tasks(theirs, OTHER)
        self.assertTrue(is_open)
        self.assertEqual(self.lane_row(task), [])

    def test_the_reads_and_the_answer_refuse_without_a_session(self):
        app = self._app("li844-unsigned")
        card = self.card()
        self.refused(card, "signed_audience_unreadable")
        self.beat(app)
        (task, _o, _b), = self.tasks(card)
        stranger = self.TestClient(self.app)
        self.addCleanup(stranger.close)
        for method, path, body in (
                ("get", "/api/console/stale", None),
                ("get", f"/api/console/cards/{card}/holds", None),
                ("post", f"/api/console/stale/{task}/resolve",
                 {"reason": "nobody signed in"})):
            with self.subTest(path=path):
                r = (stranger.get(path) if method == "get"
                     else stranger.post(path, json=body))
                self.assertEqual(r.status_code, 401, r.text)
                self.assertNotIn(card, r.text)
        self.assertEqual(self.tasks(card), [(task, True, None)])


# ── (12), (13) and (17): one pass over four refusals and a clean notice ───
class OnePass(_Campus):

    def test_one_pass_seals_each_notice_its_own_answer_and_leaves_the_rest_as_on_main(
            self):
        """Four refused notices, one per code, each its own card and count,
        and a clean notice beside the suppression one on the same card,
        swept in ONE beat: each seal carries its own notice, code and count;
        the clean notice's person is tasked and sealed as on main; the
        worker's return, the `errors` list and the sweep's rows are as on
        main; no log line, seal or page carries a person or a part of one."""
        app = self._app("li844-one-pass")
        built = {}
        for code, n in zip(self.codes(), (1, 2, 1, 3)):
            card = self.card()
            built[code] = (card, *self.refused(card, code, n))
        suppressed_card = built["unknown_suppression_reason"][0]
        node, (clean_ref,) = self.people(1)
        d = assess_and_draft(self.conn, tenant_id=T, card_id=suppressed_card,
                             entities=[node], owner_ref=OWNER, now=NOW,
                             urgency="urgent")
        draft = str(d["notice_id"])
        withdraw_notice(self.conn, tenant_id=T, notice_id=draft,
                        actor_ref=APPROVER, reason="superseded below")
        approval = self._q(
            "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
            "reason, rendering_hash, artifact) VALUES (%s,%s,%s,'clean',%s,"
            "%s::jsonb) RETURNING approval_id",
            (T, suppressed_card, APPROVER, b"\x00",
             json.dumps({"snapshot_id": str(d["snapshot_id"])})))[0][0]
        clean = self._q(
            "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
            "state, owner_ref, approval_id, expiry) SELECT tenant_id, "
            "card_id, audience_idx, 'dispatching', owner_ref, %s, "
            "clock_timestamp() FROM spine.notices "
            "WHERE notice_id = %s RETURNING notice_id::text",
            (approval, draft))[0][0]
        self._q("INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state) VALUES "
                "(%s,%s,%s,'sms',%s,'failed')", (T, clean, clean_ref,
                                                 _phone(77)))

        with self.assertLogs("packages.spine", "DEBUG") as logged:
            out = self.beat(app, after_hours)
        self.assertEqual(out["last_inch"], {
            "opened": 1, "standing": 0, "refused": 6,
            "unreadable_notices": 3})
        everyone = [clean_ref] + [r for b in built.values() for r in b[3]]
        for code, (card, notice, people, _refs) in built.items():
            with self.subTest(code=code):
                (task, is_open, _by), = self.tasks(card)
                self.assertTrue(is_open)
                self.assertEqual(self.seals(notice), [self.seal_of(
                    card, task, notice, code, people)])
                self.assertEqual(len(self.pages(task)), 1)
                text = json.dumps([p for _c, p in self.seals(notice)]
                                  + self.page_seals(task)
                                  + self.held_tasks(card))
                for ref in everyone:
                    for part in (ref, ref.rsplit("-", 1)[1]):
                        self.assertNotIn(part, text)
        logs = "\n".join(logged.output)
        for ref in [r for b in built.values() for r in b[3]]:
            for part in (ref, ref.rsplit("-", 1)[1]):
                self.assertNotIn(part, logs)
        # the clean notice (ended by the same beat), as on main: one person
        # task and its seal
        self.assertEqual(self._q(
            "SELECT member_ref, reason, high_need FROM "
            "spine.restore_reach_tasks WHERE notice_id = %s", (clean,)),
            [(clean_ref, "dispatch_expired", False)])
        (opened,) = [p for (p,) in self._q(
            "SELECT payload FROM spine.event_staging WHERE literal = "
            "'restore_reach.opened' AND payload->>'notice_id' = %s",
            (clean,))]
        self.assertEqual({k: opened[k] for k in (
            "notice_id", "member_ref", "reason", "high_need", "_actor")}, {
            "notice_id": clean, "member_ref": clean_ref,
            "reason": "dispatch_expired", "high_need": False,
            "_actor": ACTOR})
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.restore_reach_tasks WHERE "
            "notice_id = ANY(%s::uuid[])",
            ([b[1] for b in built.values()],))[0][0], 0)

        # the sweep's own answer, called again (nothing new is written)
        errors = []
        rows = restore_reach.open_restore_reach_tasks(app, tenant_id=T,
                                                      errors=errors)
        notice_of = {code: b[1] for code, b in built.items()}
        self.assertEqual(errors, [
            {"notice_id": notice_of["signed_audience_unreadable"],
             "code": "signed_audience_unreadable"},
            {"notice_id": notice_of["unknown_suppression_reason"],
             "code": "unknown_suppression_reason"},
            {"notice_id": notice_of["high_need_unreadable"],
             "code": "high_need_unreadable"}])
        keys = {"notice_id", "member_ref", "reason", "high_need", "refused",
                "opened", "task_id"}
        refused_rows = [r for r in rows if r["refused"]]
        self.assertEqual(len(refused_rows), 6)
        for r in refused_rows:
            self.assertEqual(set(r), keys)
            self.assertEqual((r["reason"], r["high_need"], r["opened"],
                              r["task_id"]), (None, None, False, None))
        (standing,) = [r for r in rows if not r["refused"]]
        self.assertEqual(set(standing), keys)
        self.assertEqual((standing["notice_id"], standing["member_ref"],
                          standing["reason"], standing["opened"]),
                         (clean, clean_ref, "dispatch_expired", False))
        for code, (card, notice, _p, _r) in built.items():
            self.assertEqual(len(self.seals(notice)), 1)


# ── every terminal the product commits is held by the open follow-up ──────
class EveryTerminalHolds(_Campus):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        from packages.spine.tests.test_proof_export import _generate_local_tsa
        tsa = tempfile.mkdtemp(prefix="libration-li844-tsa-")
        cls.addClassCleanup(shutil.rmtree, tsa, ignore_errors=True)
        _generate_local_tsa(tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        cls.sign = staticmethod(sign)
        with open(pathlib.Path(tsa) / "ca.crt", "rb") as f:
            cls.ca = f.read()

    #: Each action that can commit a terminal, the base it commits, the card
    #: it starts from, and who performs it in production: a door, the
    #: terminal organ, or nobody (the engine alone).
    ROWS = (
        ("early_not_campus", "closed_not_campus",
         ("triaged", "none", "none", None), "the not-campus door"),
        ("late_not_campus", "closed_not_campus",
         ("active", "none", "none", None), None),
        ("merge", "merged", ("triaged", "none", "none", None), None),
        ("seal_proof", "resolved",
         ("resolved_pending_proof", "verified_resolved", "protect_complete",
          None), "the terminal organ"),
        ("close_unverified", "closed_unverified",
         ("active", "work_done", "protect_complete", None),
         "the terminal organ"),
        ("reterminalize", "resolved",
         ("reopened_for_correction", "verified_resolved",
          "protect_complete", "resolved"), "the terminal organ"),
    )

    def test_every_terminal_is_refused_while_the_follow_up_is_open(self):
        """A table over `TERMINALS`, read from the statespec: every base it
        names is reached by a row here. Each row's card carries one notice
        refused on an unreadable signed audience; after the beat, the act
        is refused for the open escalation and nothing else (`holds` is
        exactly the escalation); after a named human's answer, nothing of
        it holds the card. The not-campus close is driven through its door;
        `seal_proof` through the terminal organ's beat; `close_unverified`
        and `reterminalize` through the engine the organ calls (their
        organ's eligibility, a lapsed ride-back ask and a completed
        correction, is not built here); `merge` and `late_not_campus` have
        no production caller and are driven through the engine alone."""
        self.assertEqual({row[1] for row in self.ROWS},
                         {b.value for b in TERMINALS})
        app = self._app("li844-terminals")
        for action, terminal, (base, res, prot, prior), who in self.ROWS:
            with self.subTest(action=action, performer=who):
                card = self.card(base, res, prot, prior)
                self._q("INSERT INTO spine.event_staging (tenant_id, "
                        "card_id, literal, payload) VALUES (%s,%s,"
                        "'understand.pipeline_completed',%s)",
                        (T, card, '{"degraded": false, "_actor": '
                         '{"type": "ai_run", "ref": "understand.pipeline"}}'))
                self.slot(card, status="served")
                self.refused(card, "signed_audience_unreadable",
                             state="dispatch_expired")
                out = self.beat(app, sign=self.sign, trusted_ca_pem=self.ca)
                (task, is_open, _by), = self.tasks(card)
                self.assertTrue(is_open)
                if action == "early_not_campus":
                    r = self.close_card(card)
                    self.assertEqual((r.status_code, r.json()),
                                     (409, {"detail": ESCALATION_409}))
                elif action == "seal_proof":
                    self.assertIn({"card_id": card, "layer": "guard",
                                   "detail": "seal_proof"},
                                  out["terminal"]["held"])
                else:
                    with self.assertRaises(ActionRefused) as refused:
                        commit_action(app, T, card, action, lambda c: {},
                                      expect_base=base)
                    self.assertEqual(refused.exception.holds,
                                     ("escalation",))
                self.assertEqual(self.card_row(card)[0], base)
                self.assertEqual(self.answer(task).status_code, 200)
                self.assertEqual(self.held_tasks(card), [])
                self.assertEqual(self.card_row(card), (base, False))
                if action == "seal_proof":
                    self.beat(app, sign=self.sign, trusted_ca_pem=self.ca)
                    self.assertEqual(self.card_row(card)[0], terminal)
                elif action == "early_not_campus":
                    self.assertEqual(self.close_card(card).status_code, 200)


# ── (18): an answer answers only the seals that opened its follow-up ──────
class AnAnswerAnswersWhatItOpened(_Campus):
    """Round one's attack (issue 844): a seal that rode an open follow-up
    could commit after the operator's read, and the stale route takes
    nothing of what she read. Since round three her answer reopens every
    (notice, code) that rode it, on ONE new follow-up, in its own
    transaction (`escalation.resolve_stale_task` calls
    `restore_reach.reopen_riders`). The rule is witnessed as a table over
    every state a (notice, code)'s seals can be in, swept in ONE beat, and
    the seal written while her press waits on the card is driven by
    locks."""

    CODE = "unclassifiable_person"

    #: Every state a (notice, code)'s seals can be in before a beat, and
    #: what that one beat must write for it: `(which notice, people, on
    #: which follow-up, opening)`; `"own"` is the row's first follow-up,
    #: `"reopened"` the one its answer opened for what rode it, `"new"` one
    #: the beat opens. A rider is a seal that did not open its follow-up.
    RULE = {
        "never_sealed": [("first", 1, "new", True)],
        "opener_open_same_people": [],
        "opener_open_more_people": [("first", 2, "own", False)],
        "opener_answered_same_people": [],
        "opener_answered_more_people": [("first", 2, "new", True)],
        "rider_open_same_people": [],
        "rider_answered_same_people": [],
        "rider_answered_more_people": [("first", 3, "reopened", False)],
        "second_notice_rode_open": [],
        "second_notice_rode_answered": [],
        "unreadable_audience_rode_answered": [],
    }
    #: What the card's holds read names after that beat: each open
    #: follow-up, the notices sealed against it with their largest count,
    #: oldest first, and which notice opened it.
    HELD = {
        "never_sealed": [("new", [("first", 1)], "first")],
        "opener_open_same_people": [("own", [("first", 1)], "first")],
        "opener_open_more_people": [("own", [("first", 2)], "first")],
        "opener_answered_same_people": [],
        "opener_answered_more_people": [("new", [("first", 2)], "first")],
        "rider_open_same_people": [("own", [("first", 2)], "first")],
        "rider_answered_same_people": [("reopened", [("first", 2)], "first")],
        "rider_answered_more_people": [
            ("reopened", [("first", 3)], "first")],
        "second_notice_rode_open": [
            ("own", [("first", 1), ("second", 1)], "first")],
        "second_notice_rode_answered": [
            ("reopened", [("second", 1)], "second")],
        "unreadable_audience_rode_answered": [
            ("reopened", [("second", None)], "second")],
    }
    ANSWERED = ("opener_answered_same_people", "opener_answered_more_people",
                "rider_answered_same_people", "rider_answered_more_people",
                "second_notice_rode_answered",
                "unreadable_audience_rode_answered")
    #: What each answer reopened: `(which notice, people)`.
    REOPENED = {
        "rider_answered_same_people": ("first", 2),
        "rider_answered_more_people": ("first", 2),
        "second_notice_rode_answered": ("second", 1),
        "unreadable_audience_rode_answered": ("second", None),
    }

    def _code(self, row, which):
        return ("signed_audience_unreadable"
                if row.get("unreadable") == which else self.CODE)

    def _seals_of_row(self, row):
        return {k: self.seals(row[k]) for k in ("first", "second")
                if k in row}

    def test_every_state_of_a_notices_seals_in_one_pass(self):
        """Each row its own card. The answered rows' answers reopen what
        rode them (each asserted whole); then all rows are swept in ONE
        beat, and each row's seals and follow-ups are asserted whole, and
        its holds read. Then every open follow-up is answered: each that a
        seal rode is reopened by its answer on a follow-up of its own; once
        those are answered, a beat writes nothing for any row."""
        self.assertEqual(set(self.HELD), set(self.RULE))
        app = self._app("li844-rule")
        code, live = self.CODE, {"state": "notice_active"}
        rows = {}
        # one notice per row, told (every row but the never-sealed one)
        for name in self.RULE:
            if name == "never_sealed":
                continue
            card = self.card()
            first, _p, _r = self.refused(card, code, 1, **live)
            rows[name] = {"card": card, "first": first,
                          "holder": {"first": OWNER}}
        self.beat(app)
        for row in rows.values():
            (row["own"], _o, _b), = self.tasks(row["card"])
        # riders: one more person on the notice, or a second notice
        for name in ("rider_open_same_people", "rider_answered_same_people",
                     "rider_answered_more_people"):
            self.ghost(rows[name]["first"], f"rider-{name}")
        for name in ("second_notice_rode_open",
                     "second_notice_rode_answered"):
            rows[name]["second"] = self.refused(
                rows[name]["card"], code, 1, owner=COLLEAGUE, **live)[0]
            rows[name]["holder"]["second"] = COLLEAGUE
        row = rows["unreadable_audience_rode_answered"]
        row["second"] = self.refused(row["card"],
                                     "signed_audience_unreadable")[0]
        row["holder"]["second"], row["unreadable"] = OWNER, "second"
        self.beat(app)
        for name in self.ANSWERED:
            row = rows[name]
            before = self._seals_of_row(row)
            self.assertEqual(self.answer(row["own"]).status_code, 200)
            tasks = self.tasks(row["card"])
            if name not in self.REOPENED:
                self.assertEqual(tasks, [(row["own"], False, APPROVER)])
                continue
            with self.subTest(row=name, step="her answer reopens"):
                (_o, _o1, _b1), (row["reopened"], is_open, by) = tasks
                self.assertEqual((is_open, by), (True, None))
                which, people = self.REOPENED[name]
                written = {k: s[len(before[k]):]
                           for k, s in self._seals_of_row(row).items()}
                want = {k: [] for k in written}
                want[which] = [self.seal_of(
                    row["card"], row["reopened"], row[which],
                    self._code(row, which), people,
                    holder=row["holder"][which])]
                self.assertEqual(written, want)
        card = self.card()
        rows["never_sealed"] = {
            "card": card, "own": None, "holder": {"first": OWNER},
            "first": self.refused(card, code, 1, **live)[0]}
        for name in ("opener_open_more_people", "opener_answered_more_people",
                     "rider_answered_more_people"):
            self.ghost(rows[name]["first"], f"more-{name}")
        self.assertEqual(set(rows), set(self.RULE))
        before = {n: (self.tasks(r["card"]), self._seals_of_row(r))
                  for n, r in rows.items()}

        self.beat(app)                                   # ONE pass
        for name, row in rows.items():
            with self.subTest(row=name):
                tasks_before, seals_before = before[name]
                tasks = self.tasks(row["card"])
                wants_new = any(w == "new" for _k, _p, w, _o in
                                self.RULE[name])
                self.assertEqual(len(tasks),
                                 len(tasks_before) + int(wants_new))
                self.assertEqual(tasks[:len(tasks_before)], tasks_before)
                if wants_new:
                    row["new"] = tasks[-1][0]
                    self.assertEqual(tasks[-1][1:], (True, None))
                written = {k: s[len(seals_before[k]):]
                           for k, s in self._seals_of_row(row).items()}
                want = {k: [] for k in written}
                for which, people, on, opening in self.RULE[name]:
                    want[which].append(self.seal_of(
                        row["card"], row[on], row[which],
                        self._code(row, which), people,
                        holder=row["holder"][which], opening=opening))
                self.assertEqual(written, want)
                # the holds read, whole: the one open follow-up, the notices
                # sealed against it with their largest count, and the seat
                # of the notice that opened it
                held = []
                for on, named, opener in self.HELD[name]:
                    held.append(self.held_of(
                        row[on],
                        [(row[w], self._code(row, w), p) for w, p in named],
                        holder=row["holder"][opener]))
                self.assertEqual(self.held(row["card"]), held)

        # every open follow-up answered: each one a seal rode is reopened by
        # its answer, on its own; then nothing more, anywhere
        rode_open = {"opener_open_more_people": ("first", 2),
                     "rider_open_same_people": ("first", 2),
                     "second_notice_rode_open": ("second", 1),
                     "rider_answered_more_people": ("first", 3)}
        for name, row in rows.items():
            with self.subTest(row=name, step="the last answers"):
                (open_task,) = [t for t, o, _b in self.tasks(row["card"])
                                if o] or [None]
                if open_task is None:
                    self.assertNotIn(name, rode_open)
                    continue
                tasks_before = self.tasks(row["card"])
                seals_before = self._seals_of_row(row)
                self.assertEqual(self.answer(open_task).status_code, 200)
                tasks = self.tasks(row["card"])
                written = {k: s[len(seals_before[k]):]
                           for k, s in self._seals_of_row(row).items()}
                if name not in rode_open:
                    self.assertEqual(len(tasks), len(tasks_before))
                    self.assertEqual(written, {k: [] for k in written})
                    continue
                which, people = rode_open[name]
                (last, is_open, _by) = tasks[-1]
                self.assertEqual(len(tasks), len(tasks_before) + 1)
                self.assertTrue(is_open)
                want = {k: [] for k in written}
                want[which] = [self.seal_of(
                    row["card"], last, row[which], code, people,
                    holder=row["holder"][which])]
                self.assertEqual(written, want)
                self.assertEqual(self.held(row["card"]), [self.held_of(
                    last, [(row[which], code, people)],
                    holder=row["holder"][which])])
                self.assertEqual(self.answer(last).status_code, 200)
        before = {n: (self.tasks(r["card"]), self._seals_of_row(r))
                  for n, r in rows.items()}
        self.beat(app)
        for name, row in rows.items():
            with self.subTest(row=name, beat="the last"):
                self.assertEqual((self.tasks(row["card"]),
                                  self._seals_of_row(row)), before[name])
                self.assertEqual(self.held_tasks(row["card"]), [])

    def test_two_notices_that_rode_one_answered_follow_up_both_go_on_the_next(
            self):
        """One notice opens the follow-up; two more ride it; it is
        answered. The answer opens ONE follow-up naming both riders, in the
        riders' order, each an opening seal (round three), so the holds
        read names both at once; the first notice is sealed nothing more,
        and a next beat writes nothing."""
        code = self.CODE
        app = self._app("li844-two-riders")
        card = self.card()
        first = self.refused(card, code, 1, state="notice_active")[0]
        self.beat(app)
        (task, _o, _b), = self.tasks(card)
        riders = [self.refused(card, code, n, state="notice_active")[0]
                  for n in (1, 2)]
        self.beat(app)
        # the two riders are sealed in the sweep's own order (by notice id)
        rode = sorted([(riders[0], code, 1), (riders[1], code, 2)])
        self.assertEqual(self.held(card), [self.held_of(
            task, [(first, code, 1)] + rode)])
        self.assertEqual(self.answer(task).status_code, 200)
        (_t, _o1, _b1), (new, is_open, _b2) = self.tasks(card)
        self.assertTrue(is_open)
        self.assertEqual(len(self.seals(first)), 1)
        self.assertEqual(
            [self.seals(n) for n in riders],
            [[self.seal_of(card, task, n, code, p, opening=False),
              self.seal_of(card, new, n, code, p)]
             for n, p in zip(riders, (1, 2))])
        self.assertEqual(self.held(card), [self.held_of(new, rode)])
        self.beat(app)
        self.assertEqual(len(self.tasks(card)), 2)
        self.assertEqual([len(self.seals(n)) for n in [first] + riders],
                         [1, 2, 2])

    def test_a_seal_written_while_her_press_waits_on_the_card_is_reopened(
            self):
        """The sweep holds the card and has read the follow-up open (it is
        sealing one more person against it); the named human's answer
        locks the follow-up's row and waits on the card inside its reopen
        (round three: the sweep no longer locks that row). The sweep
        commits its seal, then her answer reopens it on a follow-up of its
        own and commits (200); the holds read names it and the close is
        refused."""
        card = self.card()
        notice, _p, _refs = self.refused(card, self.CODE, 1,
                                         state="notice_active")
        app = self._app("li844-press-waits")
        self.beat(app)
        (task, _o, _b), = self.tasks(card)
        self.ghost(notice, "while-she-presses")
        real = restore_reach.owed.resolve_holder
        held, go = threading.Event(), threading.Event()

        def at_the_seal(cur, **kw):
            # called after the follow-up is read open, before its seal
            if kw.get("notice_id") == notice and not held.is_set():
                held.set()
                go.wait(30)
            return real(cur, **kw)

        with mock.patch.object(restore_reach.owed, "resolve_holder",
                               at_the_seal), \
                ThreadPoolExecutor(max_workers=2) as pool:
            sweep = pool.submit(self.beat, app)
            self.assertTrue(held.wait(30))
            press = pool.submit(self.answer, task)
            self.until(lambda: self.waiting_on("SELECT base FROM "
                                               "spine.cards") == 1,
                       "her answer waiting on the card")
            go.set()
            sweep.result(timeout=60)
            r = press.result(timeout=60)
        self.assertEqual((r.status_code, r.json()),
                         (200, {"resolved": True, "task_id": task}))
        (_t, o1, by), (new, is_open, _by) = self.tasks(card)
        self.assertEqual((_t, o1, by, is_open), (task, False, APPROVER, True))
        self.assertEqual(self.seals(notice), [
            self.seal_of(card, task, notice, self.CODE, 1),
            self.seal_of(card, task, notice, self.CODE, 2, opening=False),
            self.seal_of(card, new, notice, self.CODE, 2)])
        self.assertEqual(self.held(card), [self.held_of(
            new, [(notice, self.CODE, 2)])])
        self.assertEqual(self.close_card(card).status_code, 409)
        self.beat(app)
        self.assertEqual(len(self.seals(notice)), 3)


# ── (19): the lock timeout's reach, and the axis on every card base ───────
class TheLockAndTheBases(_Campus):

    def test_the_lock_timeout_does_not_outlive_the_follow_up(self):
        """The sweep sets no lock timeout of its own since round three (it
        waits on nothing a named human's answer holds): the worker's
        connection reads the same setting after the beat as before it."""
        app = self._app("li844-timeout")
        before = app.execute("SHOW lock_timeout").fetchone()[0]
        card = self.card()
        self.refused(card, "signed_audience_unreadable")
        self.beat(app)
        self.assertEqual(len(self.tasks(card)), 1)
        self.assertEqual(app.execute("SHOW lock_timeout").fetchone()[0],
                         before)

    def test_the_sweep_waits_for_the_card_past_the_lock_timeout(self):
        """A sweep that waits on the card longer than PostgreSQL's deadlock
        check (and so longer than `RECORD_LOCK_TIMEOUT`, which bounded a
        wait of round two's and bounds nothing since round three) still
        tells the notice on that beat."""
        card = self.card()
        notice, _p, _r = self.refused(card, "signed_audience_unreadable",
                                      state="dispatch_expired")
        app = self._app("li844-card-wait")
        with ThreadPoolExecutor(max_workers=1) as pool:
            with self.conn.transaction(), self.conn.cursor() as cur:
                cur.execute("SELECT 1 FROM spine.cards WHERE card_id = %s "
                            "FOR NO KEY UPDATE", (card,))
                sweep = pool.submit(self.beat, app)
                self.until(self.waited_past_deadlock_check,
                           "the sweep waiting on the card past the check")
            sweep.result(timeout=60)
        (task, is_open, _by), = self.tasks(card)
        self.assertTrue(is_open)
        self.assertEqual(self.seals(notice), [self.seal_of(
            card, task, notice, "signed_audience_unreadable", None)])

    #: A lawful card in each base, by fixture rows: `(resolve, protect,
    #: prior_terminal)`. A base the statespec adds later has no row here
    #: and the table fails until someone decides it.
    BASES = {
        "received": ("none", "none", None),
        "understanding": ("none", "none", None),
        "triage_review": ("none", "none", None),
        "triaged": ("none", "none", None),
        "routing_exception": ("none", "none", None),
        "active": ("none", "none", None),
        "resolved_pending_proof": ("verified_resolved", "protect_complete",
                                   None),
        "resolved": ("verified_resolved", "protect_complete", None),
        "closed_unverified": ("closed_unverified", "protect_complete", None),
        "closed_not_campus": ("none", "none", None),
        "merged": ("none", "none", None),
        "reopened_for_correction": ("verified_resolved", "protect_complete",
                                    "resolved"),
    }

    def test_every_card_base_gets_the_follow_up_with_its_axis_decided(self):
        """A table over every base the statespec declares (`Base`): a card
        in each, one notice refused on an unreadable signed audience, the
        sweep's own entry as `spine_app` (the beat's other organs would move
        a card through its bases). A terminal base (`TERMINALS`) gets the
        follow-up with no axis; every other base gets it with its axis.
        Either way the follow-up is open and sealed once."""
        from packages.spine.statespec.model import Base
        self.assertEqual(set(self.BASES), {b.value for b in Base})
        terminal = {b.value for b in TERMINALS}
        app = self._app("li844-bases")
        for base, (res, prot, prior) in self.BASES.items():
            with self.subTest(base=base):
                card = self.card(base, res, prot, prior)
                self.slot(card, status="served")
                notice, _p, _r = self.refused(
                    card, "signed_audience_unreadable",
                    state="dispatch_expired")
                restore_reach.open_restore_reach_tasks(app, tenant_id=T,
                                                       errors=[])
                (task, is_open, _by), = self.tasks(card)
                self.assertTrue(is_open)
                self.assertEqual(self.card_row(card),
                                 (base, base not in terminal))
                self.assertEqual(self.seals(notice), [self.seal_of(
                    card, task, notice, "signed_audience_unreadable",
                    None)])


if __name__ == "__main__":
    unittest.main()
