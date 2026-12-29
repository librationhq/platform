"""ONE ACT OF ONE PERSON WAITS ONCE FOR ITS EVENTS, NOT ONCE AN EVENT.

Ending a notice seals one event for each person who was still to be told;
placing or lifting a legal hold seals one for each card. Each of the three
sent those rows one at a time and waited for an answer to each, so a hold on
a whole campus waited as often as the campus has cards.

Failure modes, named before the change:
  (1) the number of waits grows with the number of people or cards;
  (2) an act that concerns nobody still sends something for its events;
  (3) a person or a card loses its event, or the events change their order,
      their reason, their actor or, for the holds, their own moment;
  (4) one refused row leaves half an act behind, or reaches the caller as
      another error than the database's own;
  (5) a sending pass texts somebody after the act that ended the notice, or
      the act no longer waits for a pass that is moving a row;
  (6) a card that is hidden from the person who acts gets an event in that
      person's name;
  (7) the typed reason is kept in memory once a card before the first row
      is sent;
  (8) the act needs a prepared statement, which a proxy that shares sessions
      may not have, or sends statements as a group, behind which the server's
      limit for an idle transaction does not run;
  (9) a hold's events are dated against the order of their rows: the fold
      reads the moment first, so a lift could be sealed before its hold.

Waits are counted ON THE WIRE, between the driver and the database: every
message that asks the server to answer now (a simple Query, or the Sync that
ends a group of statements) is one. The acts run as `spine_app`, the
application's own role. State is held by a lock or at the wire's stand-in,
never by speed. Fictional data only (555-01xx, example.edu).
"""
import json
import pathlib
import socket
import sys
import threading
import time
import tracemalloc
import unittest
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg import errors  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.lifecycle import (  # noqa: E402
    expire_due_notices, resolve_notice)
from packages.spine.notify.send import release_deferred, run_send  # noqa: E402
from packages.spine.retention import (  # noqa: E402
    WORKER_ACTOR_REF, lift_legal_hold, place_legal_hold)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_ac10_crash_replay as ac10  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver_cur  # noqa: E402

T = db_util.TENANT
#: The campus of these tests keeps UTC. Last night, inside the quiet hours of
#: 22:00 to 07:00, and the morning after them.
NIGHT = (datetime.now(timezone.utc) - timedelta(days=1)).replace(
    hour=23, minute=0, second=0, microsecond=0)
MORNING = NIGHT + timedelta(hours=9)
#: The advisory lock a held-open statement stands at.
GATE = 672


class CountedWire:
    """A port that hands everything on to the test database and counts what
    the client asks for."""

    def __init__(self):
        self.waits = self.grouped = 0
        self.ran, self.prepared = [], []  # texts; the second: given a name
        self.listener = socket.create_server(("127.0.0.1", 0))
        self.port = self.listener.getsockname()[1]
        threading.Thread(target=self._serve, daemon=True).start()

    def _serve(self):
        while True:
            try:
                client, _ = self.listener.accept()
            except OSError:
                return
            server = socket.create_connection(("127.0.0.1", db_util.PORT))
            for pump in (self._up, self._down):
                threading.Thread(target=pump, args=(client, server),
                                 daemon=True).start()

    def _up(self, client, server):
        # the first message has no type byte; every later one is a type, a
        # length that counts itself, and its content
        held, head, named, group = b"", 0, {}, 0
        try:
            while data := client.recv(1 << 16):
                held += data
                while len(held) >= head + 4:
                    end = head + int.from_bytes(held[head:head + 4], "big")
                    if len(held) < end:
                        break
                    kind, body = held[:head], held[head + 4:end]
                    held, head = held[end:], 1
                    if kind == b"P":  # a name, which may be empty, and a text
                        name, text = body.split(b"\0")[:2]
                        named[name] = text.decode()
                        if name:
                            self.prepared.append(named[name])
                    elif kind == b"B":  # a portal, and the name it runs
                        self.ran.append(named[body.split(b"\0")[1]])
                        group += 1
                    elif kind in (b"Q", b"S"):
                        self.waits += 1
                        self.grouped += max(0, group - 1)
                        group = 0
                server.sendall(data)
        except OSError:
            pass
        finally:
            server.close()

    def _down(self, client, server):
        try:
            while data := server.recv(1 << 16):
                client.sendall(data)
        except OSError:
            pass
        finally:
            client.close()

    def of(self, act):
        """How often `act` waits, and the statements it runs."""
        waits, ran = self.waits, len(self.ran)
        act()
        return self.waits - waits, self.ran[ran:]


class Remembers(psycopg.Cursor):
    """Keeps the rows an ending withdrew, as the database returned them."""

    def fetchall(self):
        rows = super().fetchall()
        if [c.name for c in self.description] == ["recipient_ref", "channel"]:
            self.connection.withdrawn = rows
        return rows


class Texts:
    """The SMS seam. It stands inside the call for `stop` until let go."""
    wire = "fake"

    def __init__(self, stop=None):
        self.sent, self.stop = [], stop
        self.arrived, self.go = threading.Event(), threading.Event()

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        if endpoint == self.stop:
            self.arrived.set()
            if not self.go.wait(60):
                raise AssertionError("nobody let the pass go on")
        return f"SM-{client_ref[:8]}"


class OneWaitPerAct(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.wire = CountedWire()
        cls.addClassCleanup(cls.wire.listener.close)
        cls.admin = ac10._connect()
        cls.addClassCleanup(cls.admin.close)
        cls.admin.execute("ALTER ROLE spine_app LOGIN PASSWORD 'one-wait'")
        cls.addClassCleanup(cls.admin.execute,
                            "ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
        cls.admin.execute("UPDATE spine.tenants SET timezone = 'UTC' "
                          "WHERE tenant_id = %s", (T,))
        ac10.CrashReplay._graph(cls.admin, cls)

    # ── fixtures ─────────────────────────────────────────────────────────
    def _app(self, tenant=T, port=None):
        """A connection of the application's own role; counted unless a
        port is named."""
        conn = psycopg.connect(
            f"postgresql://spine_app:one-wait@127.0.0.1:"
            f"{port or self.wire.port}/postgres?sslmode=disable"
            "&gssencmode=disable", autocommit=True, cursor_factory=Remembers)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
        return conn

    def _all(self, sql, *params):
        return self.admin.execute(sql, params).fetchall()

    def _held(self, people):
        """A routine notice sent in quiet hours by the product's own sending
        pass: it is active and every person's text waits for the morning.
        Returns (card, notice, {member_ref: number})."""
        uid = ac10._uid()
        space = f"space-wait-{uid}"
        numbers = {f"wait-{uid}-{i:02d}": f"+1201555{100 + i:04d}"
                   for i in range(people)}
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,%s,'space',"
                "%s,'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (T, ac10.RELEASE, self.ontology, space, f"Wait Hall {uid}"))
            card = str(cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES "
                "(%s,'triaged') RETURNING card_id", (T,)).fetchone()[0])
            for ref, number in numbers.items():
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (T, ref, space, ac10.NOW - timedelta(days=30),
                     ac10.NOW - timedelta(hours=1), ac10.NOW))
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'sms',%s,'sis.contacts',"
                    "%s,%s)", (T, ref, number,
                               ac10.NOW - timedelta(hours=1), ac10.NOW))
        notice = str(assess_and_draft(
            self.admin, tenant_id=T, card_id=card, entities=[space],
            owner_ref="ops-lead", now=ac10.NOW,
            urgency="routine")["notice_id"])
        record_approval(self.admin, tenant_id=T, notice_id=notice,
                        approver_ref="dean-rivera",
                        reason="the outage affects Wait Hall")
        outbox = self._all(
            "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
            "payload_ref) VALUES (%s,'notice.dispatch',%s) "
            "RETURNING outbox_id::text", T, json.dumps({"notice_id": notice}))
        out = run_send(self.admin, tenant_id=T, outbox_id=outbox[0][0],
                       claimant="wait-worker", adapter=Texts(),
                       send_clock=NIGHT)
        self.assertEqual((out["accepted"], out["deferred"]), (0, people))
        self.assertEqual(self._notice(notice)[0], "notice_active")
        return card, notice, numbers

    def _notice(self, notice):
        """`(state of the notice, {member_ref: state of her text})`"""
        [(state,)] = self._all("SELECT state FROM spine.notices "
                               "WHERE notice_id = %s", notice)
        return state, dict(self._all(
            "SELECT recipient_ref, state FROM spine.delivery_projections "
            "WHERE notice_id = %s ORDER BY recipient_ref", notice))

    def _campus(self, cards):
        """A campus of its own with one report on each of its cards, and a
        connection to it that has asked nothing yet."""
        tenant = str(uuid.uuid4())
        self.admin.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s,%s,'Hold Campus (synthetic)',true)",
            (tenant, f"hold-{tenant}"))
        with ac10._connect(tenant) as conn, conn.cursor() as cur:
            seed_approver_cur(cur, tenant, "dean-rivera")
        filing = self._app(tenant)
        made = [intake_report(
            filing, tenant_id=tenant, source_channel="member_web",
            reporter_ref="member-00@example.edu",
            verification_tier="authenticated_member",
            content_text="Fictional: the lamp on the stairs is out.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"})["card_id"]
            for _ in range(cards)]
        return tenant, self._app(tenant), sorted(made)

    def _place(self, app, tenant):
        return place_legal_hold(app, tenant_id=tenant, scope={"kind": "tenant"},
                                placed_by="dean-rivera",
                                reason="counsel asked that nothing be deleted")

    def _lift(self, app, tenant, hold):
        return lift_legal_hold(app, tenant_id=tenant, hold_id=hold["hold_id"],
                               lifted_by="dean-rivera",
                               reason="counsel released the hold")

    def _resolve(self, conn, notice):
        return resolve_notice(conn, tenant_id=T, notice_id=notice,
                              actor_ref="ops-lead", reason="the heat is back")

    def _staged(self, card_or_tenant, *literals,
                by="created_at, staging_seq"):
        """Every column of the staged events but their ids and times, in the
        order in which the fold reads them or, by their number alone, in
        the one in which they were written."""
        return self._all(
            "SELECT tenant_id::text, card_id::text, literal, payload, folded "
            "FROM spine.event_staging WHERE %s IN (card_id, tenant_id) "
            f"AND literal = ANY(%s) ORDER BY {by}",
            card_or_tenant, list(literals))

    def _sealed(self, card_or_tenant, *literals):
        return self._all(
            "SELECT tenant_id::text, card_id::text, literal, actor_type, "
            "actor_ref, payload FROM spine.events WHERE %s IN (card_id, "
            "tenant_id) AND literal = ANY(%s) ORDER BY seq",
            card_or_tenant, list(literals))

    # ── (1) and (2): what the act waits for ──────────────────────────────
    def test_ending_a_notice_waits_once_however_many_were_held(self):
        waits = {}
        for people in (2, 12):
            _, notice, _ = self._held(people)
            app = self._app()  # one a request, as the console opens them
            waits[people], _ = self.wire.of(lambda: self._resolve(app, notice))
        self.assertEqual(waits[12], waits[2])

    def test_placing_and_lifting_a_hold_wait_once_however_many_cards(self):
        placing, lifting = {}, {}
        for cards in (2, 12):
            tenant, app, _ = self._campus(cards)
            hold = {}
            placing[cards], _ = self.wire.of(
                lambda: hold.update(self._place(app, tenant)))
            app = self._app(tenant)
            lifting[cards], _ = self.wire.of(
                lambda: self._lift(app, tenant, hold))
        with self.subTest("place"):
            self.assertEqual(placing[12], placing[2])
        with self.subTest("lift"):
            self.assertEqual(lifting[12], lifting[2])

    def test_an_act_that_concerns_nobody_sends_nothing_for_it(self):
        app = self._app()
        _, notice, _ = self._held(2)
        # everybody was told in the morning: no text is waiting any more
        release_deferred(self.admin, tenant_id=T, adapter=Texts(),
                         send_clock=MORNING)
        tenant, holding, _ = self._campus(0)
        hold = {}
        for name, literal, act in (
                ("a notice with nobody waiting", "endpoint_suppressed'",
                 lambda: self._resolve(app, notice)),
                ("a hold on a campus with no card", "retention.hold_placed'",
                 lambda: hold.update(self._place(holding, tenant))),
                ("its lift", "retention.hold_lifted'",
                 lambda: self._lift(holding, tenant, hold))):
            with self.subTest(name):
                self.assertEqual([t for t in self.wire.of(act)[1]
                                  if "event_staging" in t and literal in t], [])
        self.assertEqual(self._staged(tenant, "retention.hold_placed",
                                      "retention.hold_lifted"), [])

    # ── (8): nothing prepared, nothing grouped ───────────────────────────
    def test_an_act_prepares_nothing_for_its_events_and_groups_nothing(self):
        """On a connection that has asked nothing yet, as the console opens
        one for each request."""
        _, notice, _ = self._held(12)
        tenant, placing, _ = self._campus(12)
        lifting, hold = self._app(tenant), {}
        app = self._app()
        for name, act in (
                ("end", lambda: self._resolve(app, notice)),
                ("place", lambda: hold.update(self._place(placing, tenant))),
                ("lift", lambda: self._lift(lifting, tenant, hold))):
            with self.subTest(name):
                grouped, named = self.wire.grouped, len(self.wire.prepared)
                act()
                self.assertEqual(self.wire.grouped, grouped)
                self.assertEqual([t for t in self.wire.prepared[named:]
                                  if "event_staging" in t], [])

    # ── (3): the same events, in the same order ──────────────────────────
    def test_every_held_person_keeps_her_event(self):
        """By a named human, and by the notice's own clock."""
        for actor in ({"type": "human", "ref": "ops-lead"},
                      {"type": "system_job", "ref": "notify.expiry_sweeper"}):
            with self.subTest(actor["type"]):
                app = self._app()
                card, notice, numbers = self._held(12)
                if actor["type"] == "human":
                    act, end = "resolve", "notice.resolved"
                    self._resolve(app, notice)
                else:
                    act, end = "expire", "notice.expired"
                    ended = expire_due_notices(
                        app, tenant_id=T, now=NIGHT + timedelta(days=8))
                    self.assertIn(notice, [e["notice_id"] for e in ended])
                self.assertEqual({r for r, _ in app.withdrawn}, set(numbers))
                payloads = [{"notice_id": notice, "member_ref": ref,
                             "channel": "sms", "why": f"notice_{act}d",
                             "_actor": actor} for ref, _ in app.withdrawn]
                literals = "delivery.endpoint_suppressed", end
                staged = self._staged(card, *literals)
                self.assertEqual(staged[:-1], [
                    (T, card, literals[0], p, False) for p in payloads])
                self.assertEqual(staged[-1][2], end)
                self.assertEqual(staged[-1][3]["held_rows_withdrawn"], 12)
                fold_staging(app, tenant_id=T)
                sealed = self._sealed(card, *literals)
                for p in payloads:
                    del p["_actor"]
                self.assertEqual(sealed[:-1], [
                    (T, card, literals[0], actor["type"], actor["ref"], p)
                    for p in payloads])
                self.assertEqual(sealed[-1][2:5],
                                 (end, actor["type"], actor["ref"]))

    def test_every_card_keeps_its_event_and_its_own_moment(self):
        tenant, app, cards = self._campus(12)
        hold = self._place(app, tenant)
        lift = self._lift(app, tenant, hold)
        self.assertEqual(hold["affected_cards"], cards)
        self.assertEqual(lift["affected_cards"], cards)
        human = {"type": "human", "ref": "dean-rivera"}
        placed = {"hold_id": hold["hold_id"], "scope": {"kind": "tenant"},
                  "reason": "counsel asked that nothing be deleted",
                  "placed_by": "dean-rivera",
                  "placed_at": hold["placed_at"].isoformat()}
        lifted = {"hold_id": hold["hold_id"], "scope": {"kind": "tenant"},
                  "reason": "counsel released the hold",
                  "lifted_by": "dean-rivera",
                  "lifted_at": lift["lifted_at"].isoformat()}
        both = [(card, literal, payload) for literal, payload in (
            ("retention.hold_placed", placed),
            ("retention.hold_lifted", lifted)) for card in cards]
        literals = "retention.hold_placed", "retention.hold_lifted"
        self.assertEqual(self._staged(tenant, *literals, by="staging_seq"), [
            (tenant, card, literal, {**payload, "_actor": human}, False)
            for card, literal, payload in both])
        # one moment for all of them would be the clock of the transaction
        self.assertEqual(self._all(
            "SELECT literal, count(DISTINCT created_at) FROM "
            "spine.event_staging WHERE tenant_id = %s AND literal = ANY(%s) "
            "GROUP BY literal ORDER BY literal DESC", tenant, list(literals)),
            [(literal, 12) for literal in literals])
        # (9) no row is dated before the one written before it; half a
        # second is forgiven, because the server's clock may step back
        moments = [m for (m,) in self._all(
            "SELECT created_at FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = ANY(%s) ORDER BY staging_seq",
            tenant, list(literals))]
        self.assertEqual([n for n, (before, after) in enumerate(
            zip(moments, moments[1:]))
            if after <= before - timedelta(milliseconds=500)], [])
        # sealed as the fold reads them: by the server's clock, which may
        # step back between two rows, and then by number
        read = self._staged(tenant, *literals)
        fold_staging(app, tenant_id=tenant)
        for _, _, _, payload, _ in read:
            del payload["_actor"]
        self.assertEqual(self._sealed(tenant, *literals), [
            (tenant, card, literal, "human", "dean-rivera", payload)
            for _, card, literal, payload, _ in read])

    # ── (4): one refused row ─────────────────────────────────────────────
    def _refusals(self, column, value):
        """The database refuses the one event whose `column` is `value`, by a
        constraint and then by a trigger; yields the refusal's name."""
        self.admin.execute(
            f"ALTER TABLE spine.event_staging ADD CONSTRAINT one_refused "
            f"CHECK ({column} IS DISTINCT FROM '{value}') NOT VALID")
        try:
            yield "one_refused"
        finally:
            self.admin.execute("ALTER TABLE spine.event_staging "
                               "DROP CONSTRAINT one_refused")
        self.admin.execute(
            "CREATE OR REPLACE FUNCTION public.refuses() RETURNS trigger "
            "LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'refused' USING "
            "ERRCODE = 'check_violation', CONSTRAINT = 'by_trigger'; END $$")
        self.admin.execute(
            "CREATE TRIGGER refuses AFTER INSERT ON spine.event_staging FOR "
            f"EACH ROW WHEN (NEW.{column} = '{value}') "
            "EXECUTE FUNCTION public.refuses()")
        try:
            yield "by_trigger"
        finally:
            self.admin.execute("DROP TRIGGER refuses ON spine.event_staging")

    def _refused(self, conn, act, name):
        with self.assertRaises(errors.CheckViolation) as caught:
            act()
        self.assertEqual(caught.exception.diag.constraint_name, name)
        # and the connection serves the next act
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(conn.execute("SELECT 1").fetchone(), (1,))

    def test_a_refused_person_undoes_the_whole_ending(self):
        app = self._app()
        card, notice, numbers = self._held(12)
        before = self._notice(notice)
        for name in self._refusals("payload->>'member_ref'",
                                   list(numbers)[6]):
            with self.subTest(name):
                self._refused(app, lambda: self._resolve(app, notice), name)
                self.assertEqual(self._notice(notice), before)
                self.assertEqual(self._staged(
                    card, "delivery.endpoint_suppressed", "notice.resolved"), [])
        self.assertEqual(self._resolve(app, notice)["held_rows_withdrawn"], 12)

    def test_a_refused_card_undoes_the_whole_hold_and_the_whole_lift(self):
        tenant, app, cards = self._campus(12)
        both = "retention.hold_placed", "retention.hold_lifted"
        holds = ("SELECT count(*), count(lifted_at) FROM spine.legal_holds "
                 "WHERE tenant_id = %s")
        for name in self._refusals("card_id", cards[6]):
            with self.subTest(f"place, {name}"):
                self._refused(app, lambda: self._place(app, tenant), name)
                self.assertEqual(self._all(holds, tenant), [(0, 0)])
                self.assertEqual(self._staged(tenant, *both), [])
        hold = self._place(app, tenant)
        for name in self._refusals("card_id", cards[6]):
            with self.subTest(f"lift, {name}"):
                self._refused(app, lambda: self._lift(app, tenant, hold), name)
                self.assertEqual(self._all(holds, tenant), [(1, 0)])
                self.assertEqual(self._staged(tenant, both[1]), [])
        self.assertEqual(self._lift(app, tenant, hold)["affected_cards"], cards)

    # ── (5): the act and a sending pass ──────────────────────────────────
    @contextmanager
    def _gate(self, table, when):
        """The one statement that `when` names stands at `GATE` until the
        yielded call opens it, or the test leaves the block."""
        self.admin.execute(
            "CREATE OR REPLACE FUNCTION public.stands() RETURNS trigger "
            "LANGUAGE plpgsql AS $$ BEGIN PERFORM "
            f"pg_advisory_xact_lock({GATE}); RETURN NEW; END $$")
        self.admin.execute(
            f"CREATE TRIGGER stands BEFORE INSERT OR UPDATE ON spine.{table} "
            f"FOR EACH ROW WHEN ({when}) EXECUTE FUNCTION public.stands()")
        self.addCleanup(self.admin.execute,
                        f"DROP TRIGGER stands ON spine.{table}")
        self.admin.execute("SELECT pg_advisory_lock(%s)", (GATE,))

        def open_gate():
            self.admin.execute("SELECT pg_advisory_unlock_all()")
        try:
            yield open_gate
        finally:  # a red test too: the threads are waited for after this
            open_gate()

    def _waits_for(self, waiting, holder):
        """Until the database itself says that `waiting` waits for `holder`."""
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            if self._all("SELECT %s = ANY(pg_blocking_pids(%s))",
                         holder.info.backend_pid,
                         waiting.info.backend_pid) == [(True,)]:
                return
            time.sleep(0.02)
        self.fail("the one never waited for the other")

    def _pass(self, conn, texts):
        return release_deferred(conn, tenant_id=T, adapter=texts,
                                send_clock=MORNING)

    def _three_told_the_rest_not(self, card, notice, numbers, texts, app):
        """The first three, in the pass's order, were texted; everybody else
        has an event that says she was not; and no later pass texts her."""
        refs = sorted(numbers)
        self.assertEqual(texts.sent, [numbers[r] for r in refs[:3]])
        self.assertEqual(self._notice(notice), ("notice_resolved", {
            r: "dispatched" if r in refs[:3] else "endpoint_suppressed"
            for r in refs}))
        self.assertEqual(sorted(p["member_ref"] for _, _, _, p, _ in
                                self._staged(card, "delivery.endpoint_suppressed")),
                         refs[3:])
        later = Texts()
        self._pass(app, later)
        self.assertEqual(later.sent, [])

    def test_an_act_between_two_people_of_a_pass_stops_it_there(self):
        app, worker = self._app(), self._app(port=db_util.PORT)
        card, notice, numbers = self._held(8)
        texts = Texts(stop=numbers[sorted(numbers)[2]])
        self.addCleanup(texts.go.set)
        with ThreadPoolExecutor(1) as pool:
            going = pool.submit(self._pass, worker, texts)
            self.assertTrue(texts.arrived.wait(60))
            out = self._resolve(app, notice)
            texts.go.set()
            going.result(60)
        self.assertEqual(out["held_rows_withdrawn"], 5)
        self._three_told_the_rest_not(card, notice, numbers, texts, app)

    def test_a_pass_waits_while_the_act_writes_its_events(self):
        """The act stands in the middle of its events, not committed. The
        pass that comes back from the third person finds the notice's lock
        taken and hands nothing more to the wire."""
        app, worker = self._app(), self._app(port=db_util.PORT)
        card, notice, numbers = self._held(8)
        refs = sorted(numbers)
        texts = Texts(stop=numbers[refs[2]])
        self.addCleanup(texts.go.set)
        with ThreadPoolExecutor(2) as pool, self._gate(
                "event_staging",
                f"NEW.payload->>'member_ref' = '{refs[5]}'") as open_gate:
            going = pool.submit(self._pass, worker, texts)
            self.assertTrue(texts.arrived.wait(60))
            act = pool.submit(self._resolve, app, notice)
            self._waits_for(app, self.admin)
            texts.go.set()
            self._waits_for(worker, app)
            self.assertEqual(len(texts.sent), 3)
            open_gate()
            act.result(60)
            going.result(60)
        self._three_told_the_rest_not(card, notice, numbers, texts, app)

    def test_the_act_waits_for_a_pass_that_moves_a_row(self):
        """The pass stands inside the move of the third person's row, the
        notice's lock in its hand: the act waits for it, and that person,
        whose row was moved first, is texted."""
        app, worker = self._app(), self._app(port=db_util.PORT)
        card, notice, numbers = self._held(8)
        third = sorted(numbers)[2]
        texts = Texts(stop=numbers[third])
        self.addCleanup(texts.go.set)
        with ThreadPoolExecutor(2) as pool, self._gate(
                "delivery_projections", f"NEW.recipient_ref = '{third}' "
                "AND NEW.state = 'sending'") as open_gate:
            going = pool.submit(self._pass, worker, texts)
            self._waits_for(worker, self.admin)
            act = pool.submit(self._resolve, app, notice)
            self._waits_for(app, worker)
            self.assertEqual(self._notice(notice)[0], "notice_active")
            open_gate()
            act.result(60)
            texts.go.set()
            going.result(60)
        self._three_told_the_rest_not(card, notice, numbers, texts, app)

    # ── (6) and (7): hidden cards, and a long reason ─────────────────────
    def test_a_hidden_card_gets_no_event_in_the_name_of_who_acts(self):
        tenant, app, cards = self._campus(5)
        hidden, seen = cards[1::2], cards[::2]
        with ac10._connect(tenant) as conn:
            conn.execute("UPDATE spine.reports SET shield_level = 'elevated' "
                         "WHERE card_id = ANY(%s::uuid[])", (hidden,))
            conn.execute("UPDATE spine.cards SET implicated_refs = %s "
                         "WHERE card_id = ANY(%s::uuid[])",
                         (["dean-rivera"], hidden))
        hold = self._place(app, tenant)
        lift = self._lift(app, tenant, hold)
        self.assertEqual(hold["affected_cards"], seen)
        self.assertEqual(lift["affected_cards"], seen)
        placed, lifted = "retention.hold_placed", "retention.hold_lifted"
        rows = self._staged(tenant, placed, lifted, by="staging_seq")
        human = "human", "dean-rivera", "counsel asked that nothing be deleted"
        kept = ("system_job", WORKER_ACTOR_REF,
                "protective_hold_preserved_under_shield")
        freed = "human", "dean-rivera", "counsel released the hold"
        self.assertEqual(
            [(card, literal, p["_actor"]["type"], p["_actor"]["ref"],
              p["reason"]) for _, card, literal, p, _ in rows],
            [(card, placed, *human) for card in seen]
            + [(card, placed, *kept) for card in hidden]
            + [(card, lifted, *freed) for card in seen])
        # the hidden cards stay held, each by a hold of its own
        self.assertEqual(self._all(
            "SELECT scope->>'card_id', placed_by FROM spine.legal_holds "
            "WHERE tenant_id = %s AND lifted_at IS NULL ORDER BY 1", tenant),
            [(card, WORKER_ACTOR_REF) for card in hidden])

    def test_a_long_reason_is_not_kept_once_a_card(self):
        """Bytes are counted (tracemalloc), not time. The longest reason the
        product takes, against a short one: what the act holds more at its
        peak is a few copies of that reason, not one for each card."""
        tenant, _, _ = self._campus(60)
        app = self._app(tenant, port=db_util.PORT)
        campus = {"tenant_id": tenant, "scope": {"kind": "tenant"},
                  "placed_by": "dean-rivera"}
        long = "\U0001F4C4" * 2000
        peaks = {}
        for reason in ("counsel asked", long):
            hold = {}
            peaks["place", reason] = self._peak(lambda: hold.update(
                place_legal_hold(app, reason=reason, **campus)))
            peaks["lift", reason] = self._peak(lambda: lift_legal_hold(
                app, tenant_id=tenant, hold_id=hold["hold_id"],
                lifted_by="dean-rivera", reason=reason))
        for act in ("place", "lift"):
            with self.subTest(act):
                self.assertLess(
                    (peaks[act, long] - peaks[act, "counsel asked"])
                    / len(json.dumps(long)), 10, "copies held at once")

    def _peak(self, act):
        tracemalloc.start()
        try:
            tracemalloc.reset_peak()  # if somebody traces already
            before = tracemalloc.get_traced_memory()[0]
            act()
            return tracemalloc.get_traced_memory()[1] - before
        finally:
            tracemalloc.stop()


if __name__ == "__main__":
    unittest.main()
