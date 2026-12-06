"""#1204: A STOP AND A START FROM ONE NUMBER TAKE TURNS.

A person texts STOP and START close together, or her carrier hands us both at
once. On main the two acts can cross: the act that answers last can say "it
is now opted out of routine texts" while a store keeps the other act, and
when her number has no stop recorded yet one of two overlapping acts answers
a server error and is rolled back whole (a STOP ALL with its email half).

THE RULE (the act that commits last holds; rulings 211 and 116): on one
campus and one SMS number the consent acts (the STOP words, the START words,
STOP ALL) apply one at a time, in the order they take their turn. Once they
have all answered, the live suppression row and the live `opted_out` of every
member whose live SMS contact is that number read the act that committed
last; an email row a STOP ALL stopped stays stopped (START restores texts
only); every act answers its own reply, whole, with status 200.

THE WAYS IT CAN FAIL, WRITTEN BEFORE THE CODE:
  * two acts on a number with no live suppression row both insert, and the
    loser answers 500 with its whole act rolled back (STOP against START,
    STOP ALL against STOP, the carrier's duplicate STOP);
  * STOP ALL is held at her email row while a START commits, then supersedes
    the START's suppression: her contact row says START, her number STOP;
  * an act reads or writes a store before it holds its turn, so the issue's
    crossing stays reachable;
  * the turn is wider than one campus and one number (another campus's STOP,
    or another number's, waits), or narrower (a campus spelled another way
    is another turn);
  * the turn outlives its transaction, or is taken where it ends at once
    (an autocommit cursor), or two STOP ALLs and a START deadlock;
  * a retried act writes again after the race;
  * a later writer of either store is added outside the turn unseen.

Every wait is seen in `pg_locks`, never slept for. Every act goes through
`POST /webhooks/sms/inbound` under the application's own login
(`-c role=spine_app`), and the receiving side is read through `run_send` and
`release_deferred` on that login, with the send clock passed in: the
database's `now()`, read once, and a quiet window six hours away from it.

Fixtures are fictional: example.edu mail and dialable 415-555-01xx numbers,
each used once in this module (campus B reuses campus A's on purpose).
"""
import ast
import os
import pathlib
import re
import sys
import threading
import time
import unittest
import uuid
from collections import Counter
from datetime import timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import json  # noqa: E402

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import consent_commands  # noqa: E402
from packages.spine.notify import send  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000002"
RELEASE = "consent-turns-graph/v1"
APPROVER = "dean-rivera"
PKG = pathlib.Path(__file__).resolve().parents[1]
#: The two stores a consent act keeps her choice in.
STORES = ("spine.member_contacts", "spine.channel_suppressions")

_LINES = iter(range(100, 200))
_REFS = iter(range(1000))


def _number():
    return f"+1415555{next(_LINES):04d}"


class Phones:
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


class Mail:
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, subject, body, client_ref):
        self.sent.append(endpoint)
        return f"SES-{client_ref[:8]}"


class _Act(threading.Thread):
    """One text through the door, on its own client, so that a 500 comes
    back as an answer."""

    def __init__(self, app, number, body):
        super().__init__(daemon=True)
        self.app, self.number, self.body = app, number, body
        self.answer = None

    def run(self):
        from fastapi.testclient import TestClient
        self.answer = TestClient(self.app, raise_server_exceptions=False).post(
            "/webhooks/sms/inbound",
            json={"from_number": self.number, "body": self.body})


class NumberTurns(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        saved = {k: os.environ.get(k) for k in (
            "SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_PAGE_BASE_URL")}

        def restore():
            for k, v in saved.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        cls.addClassCleanup(restore)
        cls.app_dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
        os.environ["SPINE_DATABASE_URL"] = cls.app_dsn
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_PAGE_BASE_URL"] = "https://notice.example.edu"
        from packages.spine.api import app as api
        cls.api = api
        cls.WHOLE = {
            body: {"reply": reply, "disposition": "consent",
                   "emergency_redirect": False}
            for body, reply in (("STOP", api.SMS_STOP_REPLY),
                                ("START", api.SMS_START_REPLY),
                                ("STOP ALL", api.SMS_STOP_ALL_REPLY))}
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.app_conn = psycopg.connect(cls.app_dsn, autocommit=True)
        cls.addClassCleanup(cls.app_conn.close)
        with cls.app_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            # THE SEND CLOCK: the database's now(), read once and passed in;
            # the campus's quiet window six hours from it, as EmailStopLink
            # sets one, so time of day decides nothing here.
            cur.execute("SELECT now()")
            cls.clock = cur.fetchone()[0]
            quiet = (cls.clock + timedelta(hours=6)).strftime("%H")
            cur.execute("UPDATE spine.tenants SET timezone = 'UTC' "
                        "WHERE tenant_id = %s", (T1,))
            cur.execute("UPDATE spine.send_policy SET value = %s WHERE "
                        "policy_key = 'quiet_hours'",
                        (json.dumps({"start": f"{quiet}:00",
                                     "end": f"{quiet}:01"}),))
            cur.execute("SELECT (value->>'minutes')::int FROM "
                        "spine.send_policy WHERE policy_key = "
                        "'fallback_cascade_window'")
            cls.cascade = timedelta(minutes=cur.fetchone()[0])
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (116)',"
                "'2026-09-25','the consent-turns campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"1204"}'))
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, "
                        "'cedar-hollow', 'Cedar Hollow College', true) "
                        "ON CONFLICT DO NOTHING", (T2,))

    def tearDown(self):
        # nothing a test started may still wait or hold a turn: a turn that
        # outlived its transaction would be found here.
        self.assertEqual(self._q(
            "SELECT locktype, granted FROM pg_locks WHERE locktype = "
            "'advisory' OR NOT granted"), [],
            "a lock outlived the acts that took it")

    # ── fixture and reads ────────────────────────────────────────────
    def _q(self, sql, *args):
        with self.conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall() if cur.description else cur.rowcount

    def _resident(self, number=None, *, opted_out=False, tenant=T1,
                  email=None):
        """A member of a space of her own with a live SMS row on `number`
        (a fresh one by default; `opted_out` as given) and a live email row,
        opted in, on `email` (her own example.edu address by default).
        Returns (ref, number)."""
        ref = f"turn-{next(_REFS):03d}-{uuid.uuid4().hex[:6]}"
        number = number or _number()
        if tenant == T1:
            space = f"space-{ref}"
            self._q("INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES (%s,%s,%s,%s,'space',"
                    "%s,'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                    T1, RELEASE, self.ontology, space, f"Turn Hall {ref}")
            self._q("INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)", T1, ref, space,
                    self.clock - timedelta(days=30),
                    self.clock - timedelta(hours=1), self.clock)
        self._q("SELECT set_config('app.tenant_id',%s,false)", tenant)
        try:
            for channel, endpoint, out in (
                    ("sms", number, opted_out),
                    ("email", email or f"{ref}@example.edu", False)):
                self._q("INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at, opted_out) VALUES (%s,%s,%s,%s,"
                        "'sis.contacts',%s,%s,%s)", tenant, ref, channel,
                        endpoint, self.clock - timedelta(hours=1),
                        self.clock, out)
        finally:
            self._q("SELECT set_config('app.tenant_id',%s,false)", T1)
        return ref, number

    def _state(self, number, refs, tenant=T1):
        """What the two stores read now for `number` and these members:
        each member's live rows {channel: (opted_out, source)}, and the
        number's live SMS suppressions [(suppressed, source)]."""
        members = {}
        for ref in refs:
            members[ref] = {c: (o, s) for c, o, s in self._q(
                "SELECT channel, opted_out, source FROM spine.member_contacts "
                "WHERE tenant_id = %s AND member_ref = %s AND superseded_at "
                "IS NULL", tenant, ref)}
        return members, self._q(
            "SELECT suppressed, source FROM spine.channel_suppressions WHERE "
            "tenant_id = %s AND channel = 'sms' AND endpoint = %s AND "
            "superseded_at IS NULL", tenant, number)

    def _rows(self, numbers, refs, tenant=T1):
        """Every row either store holds on this campus for these numbers
        and members, superseded ones too, whole: the history a retry or a
        bystander must leave as it was."""
        return (sorted(self._q(
            "SELECT contact_id::text, member_ref, channel, endpoint, "
            "opted_out, source, superseded_at::text FROM "
            "spine.member_contacts WHERE tenant_id = %s AND member_ref = "
            "ANY(%s)", tenant, list(refs))),
                sorted(self._q(
                    "SELECT channel, endpoint, suppressed, source, "
                    "as_of::text, superseded_at::text FROM "
                    "spine.channel_suppressions WHERE tenant_id = %s AND "
                    "endpoint = ANY(%s)", tenant, list(numbers))))

    def _post(self, number, body):
        act = _Act(self.api.app, number, body)
        act.start()
        act.join(60)
        self._answered(act)
        return act

    def _answered(self, act):
        self.assertFalse(act.is_alive(), f"{act.body!r} never answered")
        r = act.answer
        self.assertEqual(r.status_code, 200,
                         f"{act.body!r} answered {r.status_code}: "
                         f"{r.text[:80]}")
        self.assertEqual(r.json(), self.WHOLE[act.body])

    # ── the waits, seen in pg_locks ──────────────────────────────────
    def _waiters(self):
        return dict(self._q("SELECT pid, locktype FROM pg_locks WHERE NOT "
                            "granted"))

    def _send(self, number, body, *, before=()):
        """Start the act; return it with (pid, locktype) once its backend is
        seen waiting on a lock not granted, or with None once it answered.
        `before`: the pids already waiting."""
        act = _Act(self.api.app, number, body)
        act.start()
        deadline = time.monotonic() + 60
        while True:
            new = {p: t for p, t in self._waiters().items()
                   if p not in before}
            if new:
                self.assertEqual(len(new), 1, new)
                return act, next(iter(new.items()))
            if not act.is_alive():
                return act, None
            self.assertLess(time.monotonic(), deadline,
                            f"{body!r} neither waited nor answered")
            time.sleep(0.02)

    def _at_the_turn(self, wait, body):
        """The act waits at its number's turn, and has read and written
        neither store: no lock of any kind on either store or its indexes,
        and no transaction id (it has written nothing at all)."""
        self.assertIsNotNone(wait, f"{body!r} answered without its turn")
        pid, locktype = wait
        self.assertEqual(locktype, "advisory",
                         f"{body!r} waits elsewhere than at its turn")
        self.assertEqual(self._q(
            "SELECT l.locktype, l.mode, l.relation::regclass::text FROM "
            "pg_locks l WHERE l.pid = %s AND (l.locktype = 'transactionid' "
            "OR l.relation IN (SELECT c.oid FROM pg_class c WHERE c.oid = "
            "ANY(%s::regclass[]) UNION SELECT i.indexrelid FROM pg_index i "
            "WHERE i.indrelid = ANY(%s::regclass[])))",
            pid, list(STORES), list(STORES)), [],
            f"{body!r} touched a store before it held its turn")

    def _hold(self, number, tenant=T1):
        """The number's turn, held by this test through the product's own
        helper, until the returned connection rolls back."""
        hold = psycopg.connect(db_util.DSN)
        self.addCleanup(hold.close)
        with hold.cursor() as cur:
            cur.execute("SELECT 1")
            consent_commands.take_number_turn(cur, tenant, number)
        return hold

    # ── the receiving side ───────────────────────────────────────────
    def _reaches(self, ref, number):
        """A routine and an urgent notice to her space, signed and driven on
        the application's login: `run_send` at the send clock, then
        `release_deferred` once the cascade window has passed. Returns
        {(urgency, channel): whether that wire was handed her endpoint}."""
        got = {}
        for urgency in ("routine", "urgent"):
            with self.conn.cursor() as cur:
                cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES"
                            " (%s,'triaged') RETURNING card_id", (T1,))
                card = str(cur.fetchone()[0])
            drafted = assess_and_draft(
                self.conn, tenant_id=T1, card_id=card,
                entities=[f"space-{ref}"], owner_ref="ops-lead",
                now=self.clock, urgency=urgency)
            record_approval(self.conn, tenant_id=T1,
                            notice_id=drafted["notice_id"],
                            approver_ref=APPROVER, reason="#1204 turns")
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                    "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                    "RETURNING outbox_id",
                    (T1, json.dumps({"notice_id": drafted["notice_id"]})))
                outbox = str(cur.fetchone()[0])
            phones, mail = Phones(), Mail()
            send.run_send(self.app_conn, tenant_id=T1, outbox_id=outbox,
                          claimant=f"w-turn-{uuid.uuid4().hex[:8]}",
                          adapter=phones, email_adapter=mail,
                          send_clock=self.clock)
            send.release_deferred(self.app_conn, tenant_id=T1,
                                  adapter=phones, email_adapter=mail,
                                  send_clock=self.clock + self.cascade
                                  + timedelta(minutes=1))
            got[(urgency, "sms")] = number in phones.sent
            got[(urgency, "email")] = f"{ref}@example.edu" in mail.sent
        return got

    def _reach_follows(self, ref, number, *, texts, email):
        self.assertLess(self.cascade, timedelta(hours=5),
                        "the cascade window reaches the quiet window")
        self.assertEqual(self._reaches(ref, number), {
            ("routine", "sms"): texts, ("routine", "email"): email,
            ("urgent", "sms"): True, ("urgent", "email"): True})

    # ── the two that can be forced on main ───────────────────────────
    def _forced(self, number, first, second, third_sql, *args):
        """`first`, then `second`, while a third writer's open transaction
        holds what `third_sql` takes; each act is seen waiting or answered
        before the next is sent; then the third lets go."""
        third = psycopg.connect(db_util.DSN)
        self.addCleanup(third.close)
        try:
            third.execute(third_sql, args)
            one, wait = self._send(number, first)
            self.assertIsNotNone(wait, f"{first!r} answered before the "
                                       "third writer let go")
            two, _ = self._send(number, second, before={wait[0]})
        finally:
            third.rollback()
        for act in (one, two):
            act.join(60)
            self._answered(act)
        return one, two

    _INDEX = ("INSERT INTO spine.channel_suppressions (tenant_id, channel, "
              "endpoint, suppressed, source, as_of) VALUES (%s,'sms',%s,true,"
              "'the third writer',now())")

    def test_stop_against_start_with_no_stop_on_record(self):
        """RED ON MAIN: both acts insert the number's first suppression; the
        loser answers 500 and is rolled back. Expected: both answer whole,
        and both stores read START, the act sent (and committed) last."""
        ref, number = self._resident()
        self._forced(number, "STOP", "START", self._INDEX, T1, number)
        self.assertEqual(self._state(number, [ref]), (
            {ref: {"sms": (False, "member_sms_start"),
                   "email": (False, "sis.contacts")}},
            [(False, "sms_start")]))
        self._reach_follows(ref, number, texts=True, email=True)

    def test_stop_all_against_stop_with_her_texts_stopped_and_no_stop_on_record(
            self):
        """RED ON MAIN: her contact row is already opted out and her number
        has no suppression yet; STOP ALL and STOP both insert it, and the
        loser answers 500 (when it is STOP ALL, its email half is lost).
        Expected: both answer whole; her number stopped, as recorded first;
        her email stopped by STOP ALL; her SMS row as it was."""
        ref, number = self._resident(opted_out=True)
        self._forced(number, "STOP ALL", "STOP", self._INDEX, T1, number)
        self.assertEqual(self._state(number, [ref]), (
            {ref: {"sms": (True, "sis.contacts"),
                   "email": (True, "member_sms_stop_all")}},
            [(True, "sms_stop_all")]))
        self._reach_follows(ref, number, texts=False, email=False)

    def test_the_carriers_duplicate_stop_from_a_number_no_member_holds(self):
        """Mark 15's condition (one carrier message delivered twice) at the
        door this change alters. RED ON MAIN: both copies insert, one
        answers 500. Expected: both answer the one STOP reply, and the
        number holds one suppression row, its own stop."""
        number = _number()
        self._forced(number, "STOP", "STOP", self._INDEX, T1, number)
        self.assertEqual(self._q(
            "SELECT suppressed, source, superseded_at FROM "
            "spine.channel_suppressions WHERE endpoint = %s", number),
            [(True, "sms_stop", None)])
        self.assertEqual(self._q("SELECT count(*) FROM spine.member_contacts "
                                 "WHERE endpoint = %s", number), [(0,)])

    def test_stop_all_held_at_her_email_then_start(self):
        """RED ON MAIN: STOP ALL waits at her email row (a third writer
        holds it FOR UPDATE), START commits in between, then STOP ALL
        supersedes START's suppression: her contact row says START, her
        number STOP ALL. Expected: both stores read START, the act that
        committed last, and her email stays stopped."""
        ref, number = self._resident()
        self._post(number, "STOP")
        self._forced(number, "STOP ALL", "START",
                     "SELECT 1 FROM spine.member_contacts WHERE tenant_id = "
                     "%s AND member_ref = %s AND channel = 'email' AND "
                     "superseded_at IS NULL FOR UPDATE", T1, ref)
        self.assertEqual(self._state(number, [ref]), (
            {ref: {"sms": (False, "member_sms_start"),
                   "email": (True, "member_sms_stop_all")}},
            [(False, "sms_start")]))
        self._reach_follows(ref, number, texts=True, email=False)

    # ── the issue's crossing, made unreachable ───────────────────────
    PAIRS = (("STOP", "START"), ("START", "STOP"),
             ("STOP ALL", "START"), ("START", "STOP ALL"))

    def test_held_turn_each_act_waits_untouched_and_the_last_holds(self):
        """For a stopped number and an opted-in one, each pair in both
        orders, STOP and STOP ALL: with the number's turn held, the first
        act waits at it having read and written neither store, the second
        waits behind it; on release both answer whole and both stores read
        the second act, exactly as the same two acts sent one after the
        other on a twin number leave it. A retry then writes nothing; two
        bystander numbers (one opted in, one stopped with a history), a
        member whose EMAIL row holds this number's text (a roster slip: only
        SMS rows answer to a text) and this number's own history stay as
        they were. FAILS ON MAIN only because the turn does not exist
        there."""
        bystanders = [self._resident(), self._resident()]
        for body in ("STOP", "START", "STOP"):
            self._post(bystanders[1][1], body)
        for initial in ("stopped", "opted in"):
            for first, second in self.PAIRS:
                with self.subTest(initial=initial, first=first,
                                  second=second):
                    ref, number = self._resident()
                    twin, twin_number = self._resident()
                    slip, _ = self._resident(email=number)
                    if initial == "stopped":
                        for body in ("STOP", "START", "STOP"):
                            self._post(number, body)
                        self._post(twin_number, "STOP")
                    self._post(twin_number, first)
                    self._post(twin_number, second)
                    kept = self._rows([n for _, n in bystanders],
                                      [r for r, _ in bystanders] + [slip])
                    history = self._rows([number], [ref])
                    hold = self._hold(number)
                    one, wait = self._send(number, first)
                    self._at_the_turn(wait, first)
                    two, wait2 = self._send(number, second,
                                            before={wait[0]})
                    self._at_the_turn(wait2, second)
                    hold.rollback()
                    for act in (one, two):
                        act.join(60)
                        self._answered(act)
                    stop = second != "START"
                    stop_all = "STOP ALL" in (first, second)
                    members, live = self._state(number, [ref])
                    self.assertEqual(members[ref]["sms"][0], stop)
                    self.assertEqual([s for s, _ in live], [stop])
                    self.assertEqual(
                        members[ref]["email"],
                        (True, "member_sms_stop_all") if stop_all
                        else (False, "sis.contacts"))
                    serial, serial_live = self._state(twin_number, [twin])
                    self.assertEqual((members[ref], live),
                                     (serial[twin], serial_live),
                                     "not the serial order's end state")
                    after = self._rows([number], [ref])
                    for side in (0, 1):
                        old = {r[:-1]: r[-1] for r in history[side]}
                        new = {r[:-1]: r[-1] for r in after[side]}
                        for row, gone in old.items():
                            self.assertIn(row, new, "a row was rewritten")
                            if gone is not None:
                                self.assertEqual(new[row], gone,
                                                 "a superseded row moved")
                    self._post(number, second)
                    self.assertEqual(self._rows([number], [ref]), after,
                                     "a retry after the race wrote again")
                    self.assertEqual(self._rows(
                        [n for _, n in bystanders],
                        [r for r, _ in bystanders] + [slip]), kept,
                        "another number's rows, or an email row, moved")
                    self._reach_follows(ref, number, texts=not stop,
                                        email=not stop_all)

    def test_two_stop_alls_and_a_start_on_two_members_do_not_deadlock(self):
        """Two members on one number, released at once from the held turn:
        STOP ALL, STOP ALL, START. Expected: three whole answers; both
        members' texts on (START last), both emails stopped; the number's
        former holder (her SMS row superseded, now on another number)
        untouched."""
        a, number = self._resident()
        b, _ = self._resident(number)
        former, _ = self._resident(number)
        self._q("UPDATE spine.member_contacts SET superseded_at = now() WHERE "
                "member_ref = %s AND channel = 'sms'", former)
        self._q("INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s,%s,'sms',%s,'sis.contacts',now(),now())", T1, former,
                _number())
        kept = self._rows([], [former])
        hold = self._hold(number)
        acts, before = [], set()
        for body in ("STOP ALL", "STOP ALL", "START"):
            act, wait = self._send(number, body, before=before)
            self._at_the_turn(wait, body)
            acts.append(act)
            before.add(wait[0])
        hold.rollback()
        for act in acts:
            act.join(60)
            self._answered(act)
        self.assertEqual(self._state(number, [a, b]), (
            {m: {"sms": (False, "member_sms_start"),
                 "email": (True, "member_sms_stop_all")} for m in (a, b)},
            [(False, "sms_start")]))
        self.assertEqual(self._rows([], [former]), kept,
                         "the number's former holder moved")
        self._reach_follows(a, number, texts=True, email=False)

    # ── the turn's own key ───────────────────────────────────────────
    def test_another_campus_and_another_number_do_not_wait(self):
        """Campus A's turn on a number held: campus A's STOP from another
        number, and campus B's STOP from the same number, each answer at
        once; campus A's rows on the number do not move."""
        a, number = self._resident()
        b, _ = self._resident(number, tenant=T2)
        other_ref, other = self._resident()
        kept = self._rows([number], [a])
        hold = self._hold(number)
        try:
            act, wait = self._send(other, "STOP")
            self.assertIsNone(wait, "another number waited at this turn")
            self._answered(act)
            os.environ["SPINE_TENANT_ID"] = T2
            try:
                act, wait = self._send(number, "STOP")
                self.assertIsNone(wait, "another campus waited at this turn")
                self._answered(act)
            finally:
                os.environ["SPINE_TENANT_ID"] = T1
        finally:
            hold.rollback()
        self.assertEqual(self._state(number, [b], tenant=T2), (
            {b: {"sms": (True, "member_sms_stop"),
                 "email": (False, "sis.contacts")}}, [(True, "sms_stop")]))
        self.assertEqual(self._state(other, [other_ref])[1],
                         [(True, "sms_stop")])
        self.assertEqual(self._rows([number], [a]), kept,
                         "campus A's rows moved")
        self.assertEqual(kept[1], [], "campus A had a suppression already")

    def test_the_campus_is_one_turn_however_it_is_spelled(self):
        """The turn held under the campus id written without its hyphens:
        the door's STOP (its campus as the environment spells it) waits at
        it."""
        ref, number = self._resident()
        self.assertNotEqual(T1.replace("-", ""), T1)
        hold = self._hold(number, tenant=T1.replace("-", ""))
        act, wait = self._send(number, "STOP")
        self._at_the_turn(wait, "STOP")
        hold.rollback()
        act.join(60)
        self._answered(act)

    def test_the_turn_is_refused_outside_a_transaction(self):
        """On an autocommit cursor a transaction-scoped lock ends with its
        own statement: the helper refuses, holds nothing, and its refusal
        carries no part of the number. Inside a transaction it holds one
        lock, in the 64-bit form, released at commit."""
        number = _number()
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            with c.cursor() as cur, self.assertRaises(RuntimeError) as no:
                consent_commands.take_number_turn(cur, T1, number)
        self.assertEqual(self._q("SELECT count(*) FROM pg_locks WHERE "
                                 "locktype = 'advisory'"), [(0,)])
        said = str(no.exception)
        for part in (number, number[1:], number[2:], number[-7:],
                     number[-4:], f"{number[2:5]}-{number[5:8]}"):
            self.assertNotIn(part, said, "the refusal spells the number")
        with psycopg.connect(db_util.DSN) as c:
            with c.transaction(), c.cursor() as cur:
                consent_commands.take_number_turn(cur, T1, number)
                held = self._q("SELECT classid, objsubid, granted FROM "
                               "pg_locks WHERE locktype = 'advisory' AND "
                               "pid = %s", c.info.backend_pid)
        self.assertEqual(len(held), 1, held)
        [(high, sub, granted)] = held
        self.assertEqual((sub, granted), (1, True))
        self.assertNotIn(high, (0, 0xFFFFFFFF),
                         "the key's high half is a 32-bit hash's sign")

    def test_no_other_lock_uses_the_turns_namespace(self):
        """The turn's namespace, read off the helper's own SQL, is the first
        literal of exactly one advisory-lock key in the product."""
        keys = []
        for path in sorted(PKG.rglob("*.py")):
            if "tests" in path.relative_to(PKG).parts:
                continue
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if isinstance(node, ast.Constant) and isinstance(
                        node.value, str) and "advisory" in node.value:
                    keys += re.findall(r"advisory\w*lock\w*\(\s*hash\w*\(\s*"
                                       r"'([^']*)'", node.value)
        mine = re.findall(r"hash\w*\(\s*'([^']*)'",
                          consent_commands.NUMBER_TURN)
        self.assertEqual(len(mine), 1, consent_commands.NUMBER_TURN)
        self.assertEqual(Counter(keys)[mine[0]], 1, keys)

    # ── one table over the writers (decision 4) ──────────────────────
    SMS = "SMS consent: inside the lock"
    EMAIL = "email: stops only (ruling 116 has no email START)"
    #: (file, function, write) -> its decided row. The SMS rows are driven
    #: through these doors with the number's turn held.
    WRITERS = {
        ("api/app.py", "_sms_consent", "UPDATE"): SMS,
        ("api/app.py", "_sms_consent", "INSERT"): SMS,
        ("api/app.py", "_sms_consent", "record_endpoint_suppression"): SMS,
        ("consent_commands.py", "stop_all", "UPDATE"): SMS,
        ("consent_commands.py", "stop_all", "INSERT"): SMS,
        ("consent_commands.py", "stop_all",
         "record_endpoint_suppression"): SMS,
        ("notify/send.py", "stop_email_by_link",
         "record_endpoint_suppression"): EMAIL,
        ("notify/send.py", "record_dlr",
         "record_endpoint_suppression"): EMAIL,
    }
    DOORS = {"_sms_consent": ("STOP", "START"), "stop_all": ("STOP ALL",)}
    _WRITE = re.compile(r"\b(INSERT\s+INTO|UPDATE|DELETE\s+FROM)\s+"
                        r"spine\.member_contacts\b", re.I)

    def _writers(self):
        """Every product call of `record_endpoint_suppression` and every
        product statement that writes `spine.member_contacts` under
        packages/spine (tests excepted), read from the tree: {(file,
        function, write): [(call node or None, enclosing if-tests)]}."""
        found = {}
        write = self._WRITE

        class Walk(ast.NodeVisitor):
            def __init__(self, rel):
                self.rel, self.fns, self.ifs = rel, ["<module>"], []

            def visit_FunctionDef(self, node):
                self.fns.append(node.name)
                self.generic_visit(node)
                self.fns.pop()
            visit_AsyncFunctionDef = visit_FunctionDef

            def visit_If(self, node):
                self.visit(node.test)
                self.ifs.append(ast.unparse(node.test))
                for child in node.body:
                    self.visit(child)
                self.ifs.pop()
                for child in node.orelse:
                    self.visit(child)

            def visit_Expr(self, node):
                if not (isinstance(node.value, ast.Constant)
                        and isinstance(node.value.value, str)):
                    self.generic_visit(node)  # a docstring is prose

            def visit_Call(self, node):
                f = node.func
                name = getattr(f, "id", None) or getattr(f, "attr", None)
                if name == "record_endpoint_suppression":
                    found.setdefault((self.rel, self.fns[-1], name),
                                     []).append((node, list(self.ifs)))
                self.generic_visit(node)

            def visit_Constant(self, node):
                if isinstance(node.value, str):
                    for m in write.finditer(node.value):
                        found.setdefault(
                            (self.rel, self.fns[-1],
                             m.group(1).split()[0].upper()), []).append(
                                 (None, list(self.ifs)))

        for path in sorted(PKG.rglob("*.py")):
            rel = path.relative_to(PKG).as_posix()
            if rel.startswith("tests/"):
                continue
            Walk(rel).visit(ast.parse(path.read_text(encoding="utf-8")))
        return found

    def test_every_writer_of_her_choice_is_decided_and_its_row_holds(self):
        found = self._writers()
        self.assertEqual({k: len(v) for k, v in found.items()},
                         dict.fromkeys(self.WRITERS, 1),
                         "a writer of a consent store is not decided here: "
                         "decide its row")
        for (rel, fn, what), row in self.WRITERS.items():
            with self.subTest(file=rel, function=fn, write=what):
                [(call, ifs)] = found[(rel, fn, what)]
                if row == self.SMS:
                    continue  # driven through its doors below
                kw = {k.arg: k.value for k in call.keywords}
                self.assertIs(ast.literal_eval(kw["suppressed"]), True)
                if fn == "stop_email_by_link":
                    self.assertEqual(ast.literal_eval(kw["channel"]), "email")
                else:
                    self.assertTrue(
                        any("_COMPLAINT_CHANNELS" in t for t in ifs), ifs)
                    self.assertTrue(send._COMPLAINT_CHANNELS)
                    self.assertNotIn("sms", send._COMPLAINT_CHANNELS)
        for fn in sorted({fn for (_, fn, _), row in self.WRITERS.items()
                          if row == self.SMS}):
            for body in self.DOORS[fn]:
                with self.subTest(door=body, function=fn):
                    _, number = self._resident()
                    hold = self._hold(number)
                    act, wait = self._send(number, body)
                    self._at_the_turn(wait, body)
                    hold.rollback()
                    act.join(60)
                    self._answered(act)


if __name__ == "__main__":
    unittest.main()
