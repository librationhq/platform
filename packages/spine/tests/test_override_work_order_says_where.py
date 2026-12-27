"""Issue 1094: a work order placed by a human's override still says where
the hazard is.

A card the routing walk could not hand to anyone (a rota gap, no owning
desk, or W6-3's elevated refusal) waits in `routing_exception` until a named
dispatcher places it through `POST /api/console/cards/{id}/route`. That
placement seals `route.resolved` with the override's own facts and none of
the walk's (`route/apply.py::override`, F-010 (A)). The work order's packet
read "the newest routing seal", found the override's, and so named no place,
counted nothing unrecognised and named no map release, and that packet's
hash was sealed into `workorder.drafted`.

The walk's three facts (`reached`, `unknown_entities`, `graph_release`) now
come from ONE row: the card's newest routing seal that carries the key
`reached` (`verification.py::walk_facts`), shared by `compose_packet` and the
ride-back's `_place_of`.

**THE WAYS IT CAN FAIL, NAMED BEFORE THE TESTS:**
  W1  the override's seal hides the walk's: the packet names no place,
      counts no unknowns, names no release (the issue);
  W2  a walk that recognised nothing (`reached: []`) is skipped as if it
      were not a walk, so its unknowns and its release are lost;
  W3  only `route.exception` is read, so a card the walk routed itself
      loses its facts;
  W4  the three facts come from two different rows, so a card walked twice
      mixes the first walk's release or count with the second's places;
  W5  seals tied on `created_at` (one transaction) are ordered by chance;
  W6  the two readers (the packet and the reporter's page) drift apart;
  W7  the elevated minimal form widens: the count unclamped, or the
      release, the received time or the report count let through;
  W8  the read is not scoped to the card: another card's walk is read;
  W9  one card's answer is reused for the next card in the beat;
  W10 a second work order on the same walk (after a released, cancelled or
      done close, or an abandoned draft) reads something else;
  W11 an unrecognised name, or a part of one, crosses in the packet;
  W12 an override that is refused writes a routing seal or a work order;
  W13 a routing act is added to the statespec, or a new way onto `active`,
      and nobody decides what its packet reads.

Every act a person or the machine performs is driven through its public
entry: `route_card` with its clock passed in (the walk), the console route
with a signed-in seat (the placement and the close), `worker.beat` on a
passed-in clock (the draft), and `GET /r/{receipt}` (the reporter's page).
The door and the beat run on the application's own role (`spine_app`).
Three moves have no product caller that a test can drive without a signing
authority or a reporter's answer, and are driven through the statespec's
own engine (`route/apply.py::commit_action`), with no row written by hand:
`late_not_campus` (no producer in this tree), `reopen_verdict_error` (the
terminal organ's move, which needs a verified export) and `resolve_reopen`
(the reporter's No, which needs a sent ride-back ask).

Each test has its own fictional campus, so one beat never meets another
test's cards.
"""
import html
import json
import os
import pathlib
import sys
import unittest
import uuid
from collections import deque
from dataclasses import asdict
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.types.json import Jsonb  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.api import receipt_door  # noqa: E402
from packages.spine.notify.correction import (  # noqa: E402
    reopen_for_correction)
from packages.spine.route.apply import (  # noqa: E402
    commit_action, override, route_card)
from packages.spine.route.resolve import (  # noqa: E402
    Assignment, RoutingException)
from packages.spine.statespec.model import (  # noqa: E402
    INITIAL, REFINEMENT, Base, actions)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.verification import ROUTING_LITERALS  # noqa: E402
from packages.spine.workorder import store  # noqa: E402
from packages.spine.workorder.contract import (  # noqa: E402
    RedactedPacketView, Refused)
from packages.spine.workorder.store import (  # noqa: E402
    abandon_draft, compose_packet, draft_work_order, manual_entry_packet,
    packet_sha256)
from packages.spine.workorder.stub import StubbedVendor  # noqa: E402

APP_DSN = make_conninfo(db_util.DSN, options="-c role=spine_app")
#: The seeded sandbox password (migration 0092, documented there).
PW = "meridian-sandbox"
DISPATCH = "zz-dispatch-1094"
ONTOLOGY = "synthetic-campus-ontology/v0"
#: The clock every walk and every beat is handed; far from the wall clock.
NOW = datetime(2026, 8, 4, 9, 0, tzinfo=timezone.utc)
#: When each fictional report arrived (the packet carries it, formatted).
RECEIVED = datetime(2026, 8, 4, 2, 0, tzinfo=timezone.utc)
RECEIVED_TEXT = "2026-08-04T02:00:00Z"

OWNED = "access.entrance"     # the desk owns it, by day
UNOWNED = "condition.pest"    # nobody owns it on this campus

OPENER = "asset-zz-brindle-opener"
HALL = "bldg-zz-brindle-hall"
ANNEX = "bldg-zz-brindle-annex"
DESK = "seat-zz-brindle-doors"
CAL_DAY = "cal-zz-brindle-day"
LABELS = {OPENER: "Brindle Hall west door opener", HALL: "Brindle Hall",
          ANNEX: "Brindle Annex", DESK: "Brindle Doors Desk",
          CAL_DAY: "Weekdays"}
#: Names a reporter typed that no release holds. Each token is distinctive,
#: so a part of one that crossed would be found in the packet's bytes.
UNKNOWN = ("wing-qzsouth-annexunmapped", "kiosk-qzorchard-unlisted",
           "stair-qzquillon-nowhere")

#: The three kinds of exception `route_card` seals, each with the window,
#: the class and the shield that produce it on this campus.
KINDS = {
    "rota_gap": ("after_hours", OWNED, "default"),
    "no_desk": ("business_hours", UNOWNED, "default"),
    "w6_3": ("business_hours", OWNED, "elevated"),
}
SUCCESS = ("business_hours", OWNED, "default")

_PROV = Jsonb({"source_document": "issue-1094-witness", "page": 0,
               "ingestion_run": "issue-1094"})


def _node(cur, tenant, release, node_id, node_type, attrs=None):
    cur.execute(
        "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
        "ontology_release, node_id, node_type, label, epistemic_class, "
        "provenance, attrs) VALUES (%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s)",
        (tenant, release, ONTOLOGY, node_id, node_type, LABELS[node_id],
         _PROV, Jsonb(attrs or {})))


def _edge(cur, tenant, release, edge_type, src, dst, attrs=None):
    cur.execute(
        "INSERT INTO spine.graph_edges (tenant_id, release_id, "
        "ontology_release, edge_type, src_node, dst_node, epistemic_class, "
        "provenance, attrs) VALUES (%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s)",
        (tenant, release, ONTOLOGY, edge_type, src, dst, _PROV,
         Jsonb(attrs or {})))


def _plain_packet(card, locations, unresolved, release):
    """The packet the walk's own inputs predict for a plain card: what the
    test fed the walk, never a value read back through the reader."""
    return RedactedPacketView(
        card_id=card, locations=tuple(locations), priority="normal",
        received_at=RECEIVED_TEXT, report_count=1, graph_release=release,
        elevated=False, unresolved_count=unresolved)


def _elevated_packet(card, locations, unresolved):
    """The elevated minimal form: locations and priority; the count clamped
    to 0 or 1; the received time, the report count and the release
    withheld."""
    return RedactedPacketView(
        card_id=card, locations=tuple(locations), priority="normal",
        received_at=None, report_count=None, graph_release=None,
        elevated=True, unresolved_count=min(unresolved, 1))


def _onto(target):
    """The statespec's actions that move a card onto `target` from another
    base, over every state reachable from INITIAL (`explore.py`'s walk)."""
    acts = actions()
    seen, queue, found = {INITIAL}, deque([INITIAL]), set()
    while queue:
        s = queue.popleft()
        for a in acts:
            if a.guard(s):
                t = a.effect(s)
                if s.base is not target and t.base is target:
                    found.add(a.name)
                if t not in seen:
                    seen.add(t)
                    queue.append(t)
    return found


class OverrideWorkOrderSaysWhere(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = APP_DSN
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.app, cls.TestClient = app, TestClient
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.app_conn = psycopg.connect(APP_DSN, autocommit=True)

    @classmethod
    def tearDownClass(cls):
        cls.app_conn.close()
        cls.conn.close()

    # ── a campus of its own, per test ───────────────────────────────────
    def _campus(self, release=None):
        """A fictional campus with one ratified release: the opener and the
        hall route to the doors desk for `OWNED`, the desk answers by day
        only, the annex routes nowhere and nobody owns `UNOWNED`."""
        tenant = str(uuid.uuid4())
        release = release or f"zz-brindle-{tenant[:8]}/v1"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,%s,'Brindle College (fictional)',"
                "true)", (tenant, f"zz-brindle-{tenant[:8]}"))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (tenant,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s,%s,%s,"
                "crypt(%s,gen_salt('bf')))", (tenant, DISPATCH, DISPATCH, PW))
        self._release(tenant, release, "2026-08-01")
        return tenant, release

    def _release(self, tenant, release, ratified_at, places=(OPENER, HALL,
                                                             ANNEX)):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','issue-1094-witness',"
                "%s,'fictional')", (release, ratified_at))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,'{}')",
                (tenant, release, ONTOLOGY))
            types = {OPENER: "asset", HALL: "building", ANNEX: "building"}
            for place in places:
                _node(cur, tenant, release, place, types[place])
            _node(cur, tenant, release, DESK, "duty_seat")
            _node(cur, tenant, release, CAL_DAY, "calendar_window",
                  {"window": "business_hours"})
            for place in (OPENER, HALL):
                if place in places:
                    _edge(cur, tenant, release, "route_to", place, DESK,
                          {"issue_class": OWNED})
            _edge(cur, tenant, release, "scheduled_at", DESK, CAL_DAY)

    def _on(self, tenant):
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",
                          (tenant,))

    def _card(self, tenant, shield="default"):
        """A triaged card carrying one fictional report."""
        self._on(tenant)
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (tenant,))
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, verification_tier, shield_level, "
                "content_text, provenance, intake_priority, received_at) "
                "VALUES (%s,%s,'member_web','unverified',%s,"
                "'the west door opener will not close','{}','normal',%s) "
                "RETURNING report_id", (tenant, card, shield, RECEIVED))
            report = str(cur.fetchone()[0])
        return card, report

    def _walk(self, tenant, card, kind, entities, conn=None):
        window, issue_class, _shield = kind
        self._on(tenant)
        return route_card(conn or self.conn, tenant_id=tenant, card_id=card,
                          issue_class=issue_class, entities=list(entities),
                          urgency="urgent", calendar_window=window, now=NOW)

    def _walked(self, tenant, kind, entities):
        """A card, walked on its kind; the walk's outcome checked against
        the kind it was meant to be."""
        card, report = self._card(tenant, kind[2])
        out = self._walk(tenant, card, kind, entities)
        want = Assignment if kind == SUCCESS else RoutingException
        self.assertIsInstance(out, want, (kind, out))
        return card, report

    # ── the doors ───────────────────────────────────────────────────────
    def _seat(self, tenant):
        """A signed-in dispatcher on this campus's console."""
        os.environ["SPINE_TENANT_ID"] = tenant
        client = self.TestClient(self.app)
        r = client.post("/api/console/session/login",
                        json={"handle": DISPATCH, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        return client

    def _place(self, seat, tenant, card, owner=DESK):
        os.environ["SPINE_TENANT_ID"] = tenant
        r = seat.post(f"/api/console/cards/{card}/route",
                      json={"owner_ref": owner,
                            "reason": "the doors desk takes it by hand"})
        self.assertEqual(r.status_code, 200, r.text)

    def _close(self, seat, tenant, wo_id, cause):
        os.environ["SPINE_TENANT_ID"] = tenant
        r = seat.post(f"/api/console/work-orders/{wo_id}/close",
                      json={"cause": cause})
        self.assertEqual(r.status_code, 200, r.text)

    def _beat(self, tenant):
        """One beat of the real worker on the application's role, on the
        passed-in clock."""
        self.app_conn.execute("SELECT set_config('app.tenant_id',%s,false)",
                              (tenant,))
        out = worker.beat(self.app_conn, tenant_id=tenant, now=NOW)
        self.assertEqual(out["errors"], {}, out)
        return out["workorder"]

    # ── what the record says ────────────────────────────────────────────
    def _orders(self, tenant, card):
        """(wo_id, state, packet_sha256) per work order, oldest first."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT wo_id::text, state, packet_sha256 FROM "
                        "spine.work_orders WHERE tenant_id = %s AND "
                        "card_id = %s ORDER BY created_at, wo_id",
                        (tenant, card))
            return cur.fetchall()

    def _staged(self, tenant, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT literal, payload FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "ORDER BY created_at, staging_seq", (tenant, card))
            return cur.fetchall()

    def _drafted_hashes(self, tenant, card):
        return [p["packet_sha256"] for lit, p in self._staged(tenant, card)
                if lit == "workorder.drafted"]

    def _assert_drafted(self, tenant, card, expected, n=1):
        """The card's n-th work order and its `workorder.drafted` seal both
        carry the hash of the expected packet."""
        sha = packet_sha256(expected)
        orders = self._orders(tenant, card)
        self.assertEqual(len(orders), n, orders)
        self.assertEqual(orders[-1][2], sha,
                         "the work order's packet is not the walk's")
        hashes = self._drafted_hashes(tenant, card)
        self.assertEqual(len(hashes), n, hashes)
        self.assertEqual(hashes[-1], sha,
                         "the sealed draft's packet is not the walk's")

    def _assert_no_unknown_crosses(self, packet):
        """No unrecognised name, and no part of one, is in the bytes."""
        wire = json.dumps(packet if isinstance(packet, dict)
                          else asdict(packet), sort_keys=True, default=list)
        for name in UNKNOWN:
            for part in [name, *name.split("-")]:
                self.assertNotIn(part, wire, f"{part!r} crossed")

    # ── TABLE 1: by routing act ─────────────────────────────────────────
    def test_TABLE_1_every_routing_act_drafts_the_walks_packet(self):
        """Rows: every action whose REFINEMENT words include a routing
        literal (read from the declaration), `manual_route` once after each
        kind of exception. Each walk named one place the release holds and
        two it does not, so no expected packet is empty."""
        decided = {"routing_success", "routing_exception", "manual_route"}
        routing = {name for name, words in REFINEMENT.items()
                   if set(words) & set(ROUTING_LITERALS)}
        self.assertEqual(routing, decided,
                         "a routing act was added or removed: decide its row")
        tenant, release = self._campus()
        named = [OPENER, UNKNOWN[0], UNKNOWN[1]]
        seat = self._seat(tenant)

        success, _ = self._walked(tenant, SUCCESS, named)
        waiting = {k: self._walked(tenant, KINDS[k], named)[0]
                   for k in KINDS}
        placed = {k: self._walked(tenant, KINDS[k], named) for k in KINDS}
        before = {k: compose_packet(self.conn, tenant_id=tenant, card_id=c)
                  for k, (c, _r) in placed.items()}
        for k, (card, _r) in placed.items():
            self._place(seat, tenant, card)
        # One plain overridden card kept apart from the beat: the stub
        # vendor drafts it first, so its lease keeps the beat away.
        apart, apart_report = self._walked(tenant, KINDS["rota_gap"], named)
        self._place(seat, tenant, apart)
        stub = StubbedVendor()
        wo_apart, refused = draft_work_order(self.conn, tenant_id=tenant,
                                             card_id=apart, port=stub)
        self.assertIsInstance(refused, Refused)

        beat = self._beat(tenant)
        self.assertEqual((beat["drafted"], beat["elevated_withheld"]),
                         (3, 1), beat)

        with self.subTest(row="routing_success"):
            self._assert_drafted(tenant, success, _plain_packet(
                success, [OPENER], 2, release))
        for kind, card in waiting.items():
            with self.subTest(row="routing_exception", kind=kind):
                self.assertEqual(self._orders(tenant, card), [])
                self.assertEqual(
                    [lit for lit, _p in self._staged(tenant, card)
                     if lit.startswith("workorder.")], [])
        for kind in ("rota_gap", "no_desk"):
            card, _r = placed[kind]
            expected = _plain_packet(card, [OPENER], 2, release)
            with self.subTest(row="manual_route", after=kind):
                self._assert_drafted(tenant, card, expected)
                self.assertEqual(before[kind], expected,
                                 "before the override the packet differed")
        with self.subTest(row="manual_route", after="w6_3"):
            card, _r = placed["w6_3"]
            self.assertEqual(self._orders(tenant, card), [],
                             "an elevated card was drafted (ruling 75)")
            expected = _elevated_packet(card, [OPENER], 2)
            self.assertEqual(before["w6_3"], expected)
            vendor = StubbedVendor()
            wo_id, out = draft_work_order(self.conn, tenant_id=tenant,
                                          card_id=card, port=vendor)
            self.assertIsInstance(out, Refused)
            [crossed] = vendor.would_have_crossed
            self.assertEqual(crossed.packet, expected)
            manual = manual_entry_packet(self.conn, tenant_id=tenant,
                                         wo_id=wo_id)
            self.assertEqual(manual["packet"], asdict(expected))
            self.assertEqual(manual["packet"]["locations"], (OPENER,))
            self.assertEqual(manual["packet"]["unresolved_count"], 1)
            for withheld in ("received_at", "report_count",
                             "graph_release"):
                self.assertIsNone(manual["packet"][withheld], withheld)
            for scope_seat in (DESK,):
                self.assertNotIn(scope_seat, json.dumps(
                    manual["packet"], default=list))
            self._assert_no_unknown_crosses(manual["packet"])
            self._assert_no_unknown_crosses(crossed.packet)
        with self.subTest(row="manual_route", after="rota_gap",
                          port="stubbed vendor and manual entry"):
            expected = _plain_packet(apart, [OPENER], 2, release)
            [crossed] = stub.would_have_crossed
            self.assertEqual(crossed.packet, expected)
            manual = manual_entry_packet(self.conn, tenant_id=tenant,
                                         wo_id=wo_apart)
            self.assertEqual(manual["packet"], asdict(expected))
            self._assert_no_unknown_crosses(manual["packet"])
        with self.subTest(row="receipt page", after="rota_gap"):
            sentence = (receipt_door.SEATED["routed"]
                        .replace("{place}", LABELS[OPENER])
                        .replace("{owner role}", LABELS[DESK]))
            page = self._receipt(tenant, apart_report)
            self.assertIn(f"<p>{html.escape(sentence)}</p>", page)

    def _receipt(self, tenant, report):
        os.environ["SPINE_TENANT_ID"] = tenant
        r = self.TestClient(self.app).get(
            f"/r/{receipt_door.token(tenant, report)}")
        self.assertEqual(r.status_code, 200, r.text)
        return r.text

    # ── TABLE 2: the ways onto `active` ─────────────────────────────────
    def test_TABLE_2_every_way_onto_active_has_a_walk_seal_before_it(self):
        """Read from the statespec: the actions that move a card onto
        `active` from another base. `routing_success` seals its own walk;
        `manual_route` needs `routing_exception`, and each action onto that
        base is driven through its product caller (`route_card`'s two
        exception branches) to show that it seals the walk."""
        self.assertEqual(_onto(Base.ACTIVE),
                         {"routing_success", "manual_route"},
                         "a new way onto active: decide its row")
        self.assertEqual(_onto(Base.ROUTING_EXCEPTION),
                         {"routing_exception"},
                         "a new way into routing_exception: decide its row")
        tenant, release = self._campus()
        named = [OPENER, UNKNOWN[0], UNKNOWN[1]]
        rows = {"routing_success": [SUCCESS],
                "routing_exception": [KINDS["no_desk"], KINDS["w6_3"]]}
        for action, kinds in rows.items():
            [literal] = REFINEMENT[action]
            for kind in kinds:
                with self.subTest(action=action, kind=kind):
                    card, _r = self._walked(tenant, kind, named)
                    [(lit, payload)] = self._staged(tenant, card)
                    self.assertEqual(lit, literal)
                    self.assertEqual(
                        (payload["reached"], payload["unknown_entities"],
                         payload["graph_release"]),
                        ([OPENER], named[1:], release))

    # ── what the places can be ──────────────────────────────────────────
    def test_the_places_a_report_names_each_reach_the_packet(self):
        """One known place and two unknown; two known places; none known
        (`reached: []`: no place, but the unknowns counted and the release
        named). Each placed by hand after a rota gap and drafted in ONE
        beat, so each card's answer is its own (W2, W8, W9)."""
        tenant, release = self._campus()
        seat = self._seat(tenant)
        cases = {
            "one known, two unknown": ([OPENER, UNKNOWN[0], UNKNOWN[1]],
                                       [OPENER], 2),
            "two known": ([HALL, ANNEX], [HALL, ANNEX], 0),
            "none known": ([UNKNOWN[0], UNKNOWN[1], UNKNOWN[2]], [], 3),
        }
        cards = {}
        for name, (entities, _reached, _n) in cases.items():
            kind = KINDS["no_desk"] if name == "none known" else \
                KINDS["rota_gap"]
            card, _r = self._walked(tenant, kind, entities)
            self._place(seat, tenant, card)
            cards[name] = card
        self.assertEqual(self._beat(tenant)["drafted"], 3)
        for name, (_e, reached, n) in cases.items():
            with self.subTest(case=name):
                self._assert_drafted(tenant, cards[name], _plain_packet(
                    cards[name], reached, n, release))

    # ── a card walked twice ─────────────────────────────────────────────
    def test_a_card_walked_twice_takes_all_three_facts_from_its_second_walk(
            self):
        """The first walk: the opener and two unknowns on release v1,
        placed by hand, drafted, closed through the console. The card is
        returned to triage (`late_not_campus`, the console's reopen,
        `reopen_verdict_error`), a newer release is ratified, and the
        second walk names the annex and one unknown. The second packet's
        places, count and release are all the second walk's (W4)."""
        tenant, first = self._campus()
        seat = self._seat(tenant)
        card, _r = self._walked(tenant, KINDS["rota_gap"],
                                [OPENER, UNKNOWN[0], UNKNOWN[1]])
        self._place(seat, tenant, card)
        self.assertEqual(self._beat(tenant)["drafted"], 1)
        self._assert_drafted(tenant, card,
                             _plain_packet(card, [OPENER], 2, first))
        self._close(seat, tenant, self._orders(tenant, card)[0][0],
                    "released")
        actor = {"_actor": {"type": "human", "ref": DISPATCH}}
        commit_action(self.conn, tenant, card, "late_not_campus",
                      {"reason": "not the campus's after all", **actor},
                      expect_base="active")
        r = seat.post(f"/api/console/cards/{card}/reopen",
                      json={"reason": "the verdict itself was wrong"})
        self.assertEqual(r.status_code, 200, r.text)
        commit_action(self.conn, tenant, card, "reopen_verdict_error",
                      {"verdict_error": True,
                       "prior_terminal": "closed_not_campus", **actor},
                      expect_base="reopened_for_correction")
        second = f"zz-brindle-{tenant[:8]}/v2"
        self._release(tenant, second, "2026-08-02")
        self.assertIsInstance(self._walk(tenant, card, KINDS["no_desk"],
                                         [ANNEX, UNKNOWN[2]]),
                              RoutingException)
        self._place(seat, tenant, card)
        self.assertEqual(self._beat(tenant)["drafted"], 1)
        self._assert_drafted(tenant, card,
                             _plain_packet(card, [ANNEX], 1, second), n=2)

    # ── a second work order on the same walk ────────────────────────────
    def test_a_second_work_order_on_the_same_walk_names_its_place(self):
        """After a `released` close, a `cancelled` close, an abandoned
        draft, and a `done` close followed by the reporter's No (ruling 134:
        `resolve_reopen` puts the card back in the owed set), the re-drafted
        packet is the walk's (W10)."""
        tenant, release = self._campus()
        seat = self._seat(tenant)
        named = [OPENER, UNKNOWN[0], UNKNOWN[1]]
        cards = {}
        for how in ("released", "cancelled", "abandoned", "reporter_no"):
            card, _r = self._walked(tenant, KINDS["rota_gap"], named)
            self._place(seat, tenant, card)
            cards[how] = card
        stub_wo, out = draft_work_order(
            self.conn, tenant_id=tenant, card_id=cards["abandoned"],
            port=StubbedVendor())
        self.assertIsInstance(out, Refused)
        self.assertEqual(self._beat(tenant)["drafted"], 3)
        for how in ("released", "cancelled"):
            self._close(seat, tenant, self._orders(tenant, cards[how])[0][0],
                        how)
        abandon_draft(self.conn, tenant_id=tenant, wo_id=stub_wo,
                      reason="the operator will not key it in by hand")
        # The reporter's No needs the work done: assigned, acknowledged,
        # closed `done` through the console, then her No.
        card = cards["reporter_no"]
        r = seat.post(f"/api/console/cards/{card}/assign",
                      json={"assignee_ref": DISPATCH, "ack_minutes": 30})
        self.assertEqual(r.status_code, 200, r.text)
        r = seat.post(f"/api/console/assignments/"
                      f"{r.json()['assignment_id']}/acknowledge", json={})
        self.assertEqual(r.status_code, 200, r.text)
        self._close(seat, tenant, self._orders(tenant, card)[0][0], "done")
        commit_action(self.conn, tenant, card, "resolve_reopen",
                      {"answer": "no", "negatives": 1,
                       "_actor": {"type": "human",
                                  "ref": "reporter-of:fictional"}},
                      expect_base="active", expect_resolve="work_done")
        self.assertEqual(self._beat(tenant)["drafted"], 4)
        for how, card in cards.items():
            with self.subTest(after=how):
                self._assert_drafted(tenant, card, _plain_packet(
                    card, [OPENER], 2, release), n=2)

    def test_a_RELEASED_stranded_order_frees_the_card_for_ONE_new_order(self):
        """The worker loses the port's answer after a create that succeeded
        (`draft`), or its connection before the link (`pushed`)."""
        real_create, real_seal = store.OwnStore.create, store._seal
        lost = psycopg.OperationalError("the connection was lost")

        def answer_lost(port, request):
            real_create(port, request)
            raise lost

        def link_lost(cur, tenant_id, card_id, literal, payload):
            if literal == "workorder.linked":
                raise lost
            real_seal(cur, tenant_id, card_id, literal, payload)

        tenant, _release = self._campus()
        seat = self._seat(tenant)
        for state, owner, name, fault in (
                ("draft", store.OwnStore, "create", answer_lost),
                ("pushed", store, "_seal", link_lost)):
            with self.subTest(stranded_at=state):
                card, _r = self._walked(tenant, SUCCESS, [OPENER])
                with mock.patch.object(owner, name, fault):
                    self._beat(tenant)
                [(wo, at, _sha)] = self._orders(tenant, card)
                self.assertEqual(at, state)
                for cause in ("done", "cancelled"):
                    r = seat.post(f"/api/console/work-orders/{wo}/close",
                                  json={"cause": cause})
                    self.assertEqual(r.status_code, 409, r.text)
                self._close(seat, tenant, wo, "released")
                self.assertEqual(self._staged(tenant, card)[-1], (
                    "workorder.closed",
                    {"wo_id": wo, "cause": "released", "reason": None,
                     "abandoned": True,
                     "_actor": {"type": "human", "ref": DISPATCH}}))
                self._beat(tenant)
                self.assertEqual(
                    [s for _wo, s, _sha in self._orders(tenant, card)],
                    ["closed", "linked"])

    def test_a_release_never_WAITS_for_a_worker_that_holds_the_order(self):
        """The worker has written `linked` and not committed: the release is
        refused at once, writes nothing, and works when the worker is gone."""
        tenant, _release = self._campus()
        seat = self._seat(tenant)
        card, _r = self._walked(tenant, SUCCESS, [OPENER])
        real_seal, during = store._seal, []

        def release_then_lose(cur, tenant_id, card_id, literal, payload):
            if literal == "workorder.linked":
                r = seat.post(f"/api/console/work-orders/{payload['wo_id']}"
                              "/close", json={"cause": "released"})
                during.append((r.status_code, "was not in" in r.text))
                raise psycopg.OperationalError("the connection was lost")
            real_seal(cur, tenant_id, card_id, literal, payload)

        # The limit ends a request that does wait; without it this would hang.
        limited = make_conninfo(
            db_util.DSN, options="-c role=spine_app -c lock_timeout=2s")
        with mock.patch.dict(os.environ, {"SPINE_DATABASE_URL": limited}), \
                mock.patch.object(store, "_seal", release_then_lose):
            self._beat(tenant)
        self.assertEqual(during, [(409, True)])
        [(wo, at, _sha)] = self._orders(tenant, card)
        written = [s[0] for s in self._staged(tenant, card)
                   if s[0].startswith("workorder.")]
        self.assertEqual((at, written[-1]), ("pushed", "workorder.pushed"))
        self._close(seat, tenant, wo, "released")
        self.assertEqual([s for _wo, s, _sha in self._orders(tenant, card)],
                         ["closed"])

    # ── seals tied on created_at ────────────────────────────────────────
    def test_seals_tied_on_created_at_the_walk_wins(self):
        """`route_card` and then `override`, inside ONE outer transaction,
        with the product's own functions: both seals carry one `created_at`
        and the walk's facts still win (W5). Then two walk seals tied in one
        transaction (walk, return to triage through the engine, walk again):
        `staging_seq` decides, and the newer walk wins."""
        tenant, release = self._campus()
        card, _r = self._card(tenant)
        with self.conn.transaction():
            self._walk(tenant, card, KINDS["rota_gap"],
                       [OPENER, UNKNOWN[0], UNKNOWN[1]])
            override(self.conn, tenant_id=tenant, card_id=card,
                     owner_ref=DESK, actor_ref=DISPATCH,
                     reason="placed by hand in the same transaction")
        self._assert_tied(tenant, card, 2)
        self.assertEqual(
            compose_packet(self.conn, tenant_id=tenant, card_id=card),
            _plain_packet(card, [OPENER], 2, release))

        twice, _r = self._card(tenant)
        actor = {"_actor": {"type": "human", "ref": DISPATCH}}
        with self.conn.transaction():
            self._walk(tenant, twice, SUCCESS, [HALL, UNKNOWN[0]])
            commit_action(self.conn, tenant, twice, "late_not_campus",
                          {"reason": "not the campus's after all", **actor},
                          expect_base="active")
            reopen_for_correction(self.conn, tenant_id=tenant,
                                  card_id=twice, actor_ref=DISPATCH,
                                  reason="the verdict itself was wrong")
            commit_action(self.conn, tenant, twice, "reopen_verdict_error",
                          {"verdict_error": True,
                           "prior_terminal": "closed_not_campus", **actor},
                          expect_base="reopened_for_correction")
            self._walk(tenant, twice, SUCCESS,
                       [OPENER, UNKNOWN[1], UNKNOWN[2]])
        staged = self._staged(tenant, twice)
        self.assertEqual(len({p.get("graph_release") for lit, p in staged
                              if "reached" in p}), 1)
        self._assert_tied(tenant, twice, len(staged))
        self.assertEqual(
            compose_packet(self.conn, tenant_id=tenant, card_id=twice),
            _plain_packet(twice, [OPENER], 2, release))

    def _assert_tied(self, tenant, card, n):
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*), count(DISTINCT created_at) FROM "
                        "spine.event_staging WHERE tenant_id = %s AND "
                        "card_id = %s", (tenant, card))
            self.assertEqual(cur.fetchone(), (n, 1))

    # ── refused overrides write nothing ─────────────────────────────────
    def test_a_refused_override_writes_no_routing_seal_and_no_work_order(
            self):
        """A blank reason, a blank owner, a card not in `routing_exception`,
        no session, and another campus's card through this campus's door:
        each refused, and after a beat the card carries no new seal and no
        work order (W12)."""
        tenant, _release = self._campus()
        other, _other_release = self._campus()
        seat = self._seat(tenant)
        named = [OPENER, UNKNOWN[0]]
        waiting, _r = self._walked(tenant, KINDS["rota_gap"], named)
        triaged, _r = self._card(tenant)
        foreign, _r = self._walked(other, KINDS["rota_gap"], named)
        body = {"owner_ref": DESK, "reason": "the doors desk takes it"}
        cases = [
            ("blank reason", seat, waiting, {**body, "reason": "　 "},
             409),
            ("blank owner", seat, waiting, {**body, "owner_ref": "​"},
             409),
            ("not in routing_exception", seat, triaged, body, 409),
            ("no session", self.TestClient(self.app), waiting, body, 401),
            ("another campus's card", seat, foreign, body, 409),
        ]
        for name, client, card, payload, status in cases:
            with self.subTest(case=name):
                owner = other if card == foreign else tenant
                before = self._staged(owner, card)
                os.environ["SPINE_TENANT_ID"] = tenant
                r = client.post(f"/api/console/cards/{card}/route",
                                json=payload)
                self.assertEqual(r.status_code, status, r.text)
                self.assertEqual(self._staged(owner, card), before)
        self.assertEqual(self._beat(tenant)["drafted"], 0)
        self._beat(other)
        for owner, card in ((tenant, waiting), (tenant, triaged),
                            (other, foreign)):
            self.assertEqual(self._orders(owner, card), [])

    # ── the one reader ──────────────────────────────────────────────────
    def test_the_reader_returns_the_three_walk_facts_and_nothing_else(self):
        """The witness of one named failure no public entry can see: the
        shared reader handing a caller the walk's protected scope
        (`implicated_scope`) or its path (W11's neighbour; apply.py's
        comment on why the walk is not returned)."""
        from packages.spine.verification import walk_facts
        tenant, release = self._campus()
        card, _r = self._walked(tenant, KINDS["w6_3"], [OPENER, UNKNOWN[0]])
        with self.conn.cursor() as cur:
            facts = walk_facts(cur, tenant, card)
        self.assertEqual(facts._fields,
                         ("reached", "unknown_entities", "graph_release"))
        self.assertEqual(tuple(facts),
                         ([OPENER], [UNKNOWN[0]], release))
        self.assertNotIn(DESK, json.dumps(tuple(facts)))


if __name__ == "__main__":
    unittest.main()
