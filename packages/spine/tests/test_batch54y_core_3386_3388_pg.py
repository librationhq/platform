"""Live PG18 (`spine_app` + `FORCE ROW LEVEL SECURITY`) witnesses for Batch 54Y (#3386, #3387).

Runs against real PostgreSQL 18 schema constraints, SECURITY DEFINER `graph.*`
views, migration 0155's generated `contested_report_id` index, and `spine_app`
FORCE ROW LEVEL SECURITY (`db_util.start_db()`):

1. #3386 (`packages/spine/criteria/expand.py`):
   - `CrossTenantStr(T2, T1)` rejected before SQL; canonical uppercase/UUID
     `tenant_id` accepted; wrong session tenant fails on tenancy strictly
     before secondary bad arguments.
   - `UnboundedDepth(0)` / `ClampedDepth(4)` / `bool` rejected so depth bound
     cannot be bypassed against real `graph.edges`.
   - `ShadowStr` / `FlippingList` `doubt_relations` rejected so unasked
     adjacent spaces (`shares_wall`) cannot be smuggled past the allowlist.
   - `ShadowStr` / `FlippingList` `seeds`, `release_id`, `ontology_release`
     rejected against real `graph.releases` / `graph.nodes` / `graph.edge_expansion`.

2. #3387 (`packages/spine/ride_back.py`):
   - Post-commit non-idempotent `wire_open.close()` `OSError(EBADF)` in
     `send_due()` preserves `{"sent": 1}` (zero `"errors"`), DB `state = 'sent'`,
     `provider_ref`, and staged `verification.ride_back_sent`.
   - Waiting `#690` tripwire alarm in `spine.intake_overflow` (`priority =
     'tripwire_lexicon'`, `drained_at IS NULL`, `payload->'appeal'->>'report_id'`)
     refuses `askable()` (`"waiting_alarm"`), refuses `approve()`, withdraws
     in `send_due()` and `housekeep()` with `why = 'not_askable:waiting_alarm'`
     and zero SMS sent, and refuses `answer(word="yes")` (card stays
     `work_done`) while leaving `answer(word="no")` receivable (reopens card),
     and leaving unrelated cards, calm (`normal`) overflow rows, and drained
     rows unaffected.
   - Concurrent exclusive `pg_advisory_xact_lock(hashtext(f"{T1}:member_web"))`
     held on a second PG connection causes `askable()` -> `(False, "door_busy")`
     without blocking, refuses `approve()`, and
     defers `send_due()` (`{"door_busy": 1}`) and `housekeep()` without
     permanently withdrawing the approved ask; once released, `send_due()`
     dispatches cleanly.

Fictional data only (`example.edu`, `555-01xx`, synthetic UUIDs/handles).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import os
import pathlib
import sys
import unittest
from unittest import mock
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import ride_back  # noqa: E402
from packages.spine.api.app import app  # noqa: E402
from packages.spine.criteria import expand as expand_mod  # noqa: E402
from packages.spine.route.apply import route_card  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000005492"
GRAPH_RELEASE = "meridian-ridge-graph/v0"
RELEASE_54Y = "meridian-ridge-graph/v54y"
NOW = datetime(2026, 8, 4, 15, 0, tzinfo=timezone.utc)
MIRROR_AT = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
PHONE_1 = "+12015550161"
PHONE_2 = "+12015550162"
PHONE_3 = "+12015550163"
PHONE_4 = "+12015550164"
PHONE_5 = "+12015550165"
PHONE_6 = "+12015550166"
PHONE_7 = "+12015550167"


def _app_conn(tenant_id: str | None = T1, *, autocommit: bool = True):
    """Open a connection running as non-superuser `spine_app` (FORCE RLS bound)."""
    dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
    conn = psycopg.connect(dsn, autocommit=autocommit)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
    return conn


def _su_conn(tenant_id: str = T1, *, autocommit: bool = True):
    """Open a superuser fixture connection for seeding immutable graph/tenant rows."""
    conn = psycopg.connect(db_util.DSN, autocommit=autocommit)
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
    return conn


class _CrossTenantStr(str):
    def __new__(cls, buffer_tenant: str, spoofed_tenant: str):
        obj = super().__new__(cls, buffer_tenant)
        obj._spoofed = spoofed_tenant
        return obj

    def __str__(self) -> str:
        return self._spoofed


class _UnboundedDepth(int):
    def __lt__(self, other):
        return False

    def __le__(self, other):
        return False

    def __gt__(self, other):
        return True

    def __ge__(self, other):
        return False


class _ClampedDepth(int):
    def __lt__(self, other):
        return False

    def __ge__(self, other):
        return True


class _ShadowStr(str):
    def __new__(cls, real_buf: str, mask: str):
        obj = super().__new__(cls, real_buf)
        obj._mask = mask
        return obj

    def __hash__(self) -> int:
        return hash(self._mask)

    def __eq__(self, other: object) -> bool:
        return other == self._mask

    def __ne__(self, other: object) -> bool:
        return other != self._mask


class _FlippingList(list):
    def __init__(self, first_pass, second_pass):
        super().__init__(first_pass)
        self._first = list(first_pass)
        self._second = list(second_pass)
        self._calls = 0

    def __iter__(self):
        self._calls += 1
        return iter(self._first if self._calls == 1 else self._second)


class _CapturingSmsAdapter:
    wire = "fictional_sms_54y_pg"

    def __init__(self):
        self.sent: list[dict] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        self.sent.append({"endpoint": endpoint, "body": body, "client_ref": client_ref})
        return f"SM-54y-pg-{len(self.sent)}"


class Batch54YCorePgTest(unittest.TestCase):
    """Live PG18 + `spine_app` + `FORCE RLS` witnesses for #3386 and #3387."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.su_conn = _su_conn(T1, autocommit=True)
        with cls.su_conn.cursor() as cur:
            cur.execute("SELECT timezone FROM spine.tenants WHERE tenant_id = %s", (T1,))
            cls._orig_tz = cur.fetchone()[0]
            cur.execute("SELECT value FROM spine.send_policy WHERE policy_key = 'quiet_hours'")
            cls._orig_quiet = cur.fetchone()[0]
            cur.execute("SELECT now() AT TIME ZONE 'UTC'")
            db_now = cur.fetchone()[0]
            q_start = (db_now + timedelta(hours=3)).strftime("%H:%M")
            q_end = (db_now + timedelta(hours=4)).strftime("%H:%M")
            cur.execute("UPDATE spine.tenants SET timezone = 'UTC' WHERE tenant_id = %s", (T1,))
            cur.execute(
                "UPDATE spine.send_policy SET value = %s WHERE policy_key = 'quiet_hours'",
                (json.dumps({"start": q_start, "end": q_end}),),
            )
            cur.execute(
                "SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1"
            )
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'founder (54Y)', '2020-01-01', 'fictional 54Y graph') "
                "ON CONFLICT DO NOTHING",
                (RELEASE_54Y,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, %s) ON CONFLICT DO NOTHING",
                (T1, RELEASE_54Y, cls.ontology, '{"source": "fictional 54Y", "ingestion_run": "54y"}'),
            )
            prov = '{"source_document": "campus-54y.pdf", "page": 1, "ingestion_run": "54y"}'
            for node in ("space-54y-3f", "room-54y-301", "room-54y-302", "space-54y-2f", "space-54y-wall"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                    "node_id, node_type, label, epistemic_class, provenance) "
                    "VALUES (%s, %s, %s, %s, 'space', %s, 'asserted_fact', %s) "
                    "ON CONFLICT DO NOTHING",
                    (T1, RELEASE_54Y, cls.ontology, node, node, prov),
                )
            for etype, src, dst, attrs in (
                ("contains", "space-54y-3f", "room-54y-301", "{}"),
                ("contains", "room-54y-301", "room-54y-302", "{}"),
                ("adjacent_to", "space-54y-3f", "space-54y-2f", '{"relation": "below"}'),
                ("adjacent_to", "space-54y-3f", "space-54y-wall", '{"relation": "shares_wall"}'),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_edges (tenant_id, release_id, ontology_release, "
                    "edge_type, src_node, dst_node, epistemic_class, provenance, attrs) "
                    "VALUES (%s, %s, %s, %s, %s, %s, 'asserted_fact', %s, %s) "
                    "ON CONFLICT DO NOTHING",
                    (T1, RELEASE_54Y, cls.ontology, etype, src, dst, prov, attrs),
                )
        with _app_conn(T1) as app_c, app_c.cursor() as cur:
            cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            )
            role_row = cur.fetchone()
            assert role_row == ("spine_app", False, False), f"expected spine_app, got {role_row}"

    @classmethod
    def tearDownClass(cls):
        try:
            with cls.su_conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
                    (cls._orig_tz, T1),
                )
                cur.execute(
                    "UPDATE spine.send_policy SET value = %s WHERE policy_key = 'quiet_hours'",
                    (json.dumps(cls._orig_quiet),),
                )
        finally:
            cls.su_conn.close()
            db_util.stop_db()

    def _seed_ride_back_card(self, conn, *, phone: str) -> tuple[str, str]:
        member_ref = f"rb-54y-{uuid.uuid4().hex[:8]}"
        entrance = "entr-aspen-west"
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
                "relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'role', %s, 'sis.roles', %s, %s) "
                "RETURNING membership_id::text",
                (
                    T1,
                    member_ref,
                    entrance,
                    MIRROR_AT - timedelta(days=30),
                    MIRROR_AT - timedelta(hours=1),
                    MIRROR_AT,
                ),
            )
            membership_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
                "endpoint, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
                (T1, member_ref, phone, MIRROR_AT - timedelta(hours=1), MIRROR_AT),
            )
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                "RETURNING card_id::text",
                (T1,),
            )
            card_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "reporter_ref, verification_tier, shield_level, content_text, "
                "provenance, intake_priority, received_at) "
                "VALUES (%s, %s, 'member_sms', %s, 'unverified', 'default', "
                "'west entrance opener stuck', %s, 'normal', %s) "
                "RETURNING report_id::text",
                (T1, card_id, phone, json.dumps({"endpoint_matched": True}), NOW),
            )
            report_id = cur.fetchone()[0]
        route_card(
            conn,
            tenant_id=T1,
            card_id=card_id,
            issue_class="access.entrance",
            entities=[entrance],
            urgency="routine",
            calendar_window="business_hours",
            now=NOW,
        )
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'claim.ratified', %s)",
                (
                    T1,
                    card_id,
                    json.dumps({
                        "issue_class": "access.entrance",
                        "entities": [entrance],
                        "urgency": "routine",
                        "safety_adjacent": False,
                        "ratification_reason": "fictional 54Y verification fixture",
                        "_actor": {"type": "human", "ref": "dean-rivera"},
                    }),
                ),
            )
            cur.execute(
                "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
                "criteria_version, graph_release_ref, memberships_digest, "
                "threshold_versions, recipient_count, inclusion_traces, "
                "harm_correction) VALUES (%s, %s, 'criteria/v1', %s, %s, '{}', "
                "1, %s, false)",
                (
                    T1,
                    card_id,
                    GRAPH_RELEASE,
                    b"\x00" * 32,
                    json.dumps([{"reason_refs": [membership_id]}]),
                ),
            )
        # Migration 0160 (#2176) forbids non-superuser direct jump
        # owner_assigned -> work_done; advance test fixture card via su_conn
        # while keeping 100% of ride_back runtime assertions on spine_app.
        with self.su_conn.cursor() as su_cur:
            su_cur.execute(
                "UPDATE spine.cards SET base = 'active', resolve = 'work_done', "
                "protect = 'protect_complete' WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
        return card_id, report_id

    def _enqueue_overflow(self, conn, *, report_id: str, priority: str = "tripwire_lexicon", drained: bool = False) -> str:
        payload = json.dumps({
            "source_channel": "member_web",
            "appeal": {"report_id": report_id, "text": "fictional 911 alarm"},
        })
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, priority) "
                "VALUES (%s, %s::jsonb, %s) "
                "RETURNING overflow_id::text",
                (T1, payload, priority),
            )
            overflow_id = cur.fetchone()[0]
            if drained:
                # 0162 forbids spine_app from inserting pre-drained rows; drain via UPDATE.
                cur.execute(
                    "UPDATE spine.intake_overflow SET drained_at = clock_timestamp() "
                    "WHERE tenant_id = %s AND overflow_id = %s",
                    (T1, overflow_id),
                )
            return overflow_id

    def _delete_overflow(self, overflow_id: str) -> None:
        """Test-only cleanup via superuser (spine_app has no DELETE on intake_overflow)."""
        with self.su_conn.cursor() as cur:
            cur.execute(
                "DELETE FROM spine.intake_overflow WHERE tenant_id = %s AND overflow_id = %s",
                (T1, overflow_id),
            )

    # ── #3386 live PG18 tests (spine_app + graph.* DEFINER views) ────────

    def test_pg_3386_expand_refuses_all_four_subclass_smuggling_classes(self):
        with _app_conn(T1) as conn, conn.cursor() as cur:
            # (a) CrossTenantStr refused before SQL; uppercase & uuid.UUID accepted.
            with self.assertRaises(ValueError):
                expand_mod.expand(
                    cur,
                    tenant_id=_CrossTenantStr(T2, T1),
                    release_id=RELEASE_54Y,
                    ontology_release=self.ontology,
                    seeds=["space-54y-3f"],
                    max_depth=1,
                )
            for valid_tid in (T1.upper(), uuid.UUID(T1)):
                got = expand_mod.expand(
                    cur,
                    tenant_id=valid_tid,
                    release_id=RELEASE_54Y,
                    ontology_release=self.ontology,
                    seeds=["space-54y-3f"],
                    max_depth=1,
                )
                self.assertEqual(set(got.nodes), {"space-54y-3f", "room-54y-301"})
                self.assertTrue(got.truncated_at_depth)

            # Tenancy-first ordering: mismatched tenant fails on tenancy before bad max_depth/seeds.
            with self.assertRaises(ValueError) as tenancy_ctx:
                expand_mod.expand(
                    cur,
                    tenant_id=T2,
                    release_id=RELEASE_54Y,
                    ontology_release=self.ontology,
                    seeds=[],
                    max_depth=-1,
                )
            self.assertIn("session's tenant", str(tenancy_ctx.exception))

            # (b) int subclasses and bools rejected for max_depth.
            for bad_depth in (_UnboundedDepth(0), _ClampedDepth(4), True, False):
                with self.subTest(bad_depth=repr(bad_depth)):
                    with self.assertRaises(ValueError):
                        expand_mod.expand(
                            cur,
                            tenant_id=T1,
                            release_id=RELEASE_54Y,
                            ontology_release=self.ontology,
                            seeds=["space-54y-3f"],
                            max_depth=bad_depth,
                        )

            # (c) str subclass & mutating container rejected for doubt_relations.
            for bad_rels in (
                (_ShadowStr("shares_wall", "below"),),
                _FlippingList(["below"], ["shares_wall"]),
            ):
                with self.subTest(bad_rels=type(bad_rels).__name__):
                    with self.assertRaises(ValueError):
                        expand_mod.expand(
                            cur,
                            tenant_id=T1,
                            release_id=RELEASE_54Y,
                            ontology_release=self.ontology,
                            seeds=["space-54y-3f"],
                            max_depth=1,
                            doubt=True,
                            doubt_relations=bad_rels,
                        )
            # Positive control: lawful doubt_relations=("below",) includes 2f and excludes wall.
            narrow = expand_mod.expand(
                cur,
                tenant_id=T1,
                release_id=RELEASE_54Y,
                ontology_release=self.ontology,
                seeds=["space-54y-3f"],
                max_depth=1,
                doubt=True,
                doubt_relations=("below",),
            )
            self.assertIn("space-54y-2f", narrow.nodes)
            self.assertNotIn("space-54y-wall", narrow.nodes)

            # (d) str subclass / mutating container rejected for seeds, release_id, ontology_release.
            for bad_kwargs in (
                {"seeds": [_ShadowStr("room-54y-302", "space-54y-3f")]},
                {"seeds": _FlippingList(["space-54y-3f"], ["room-54y-302"])},
                {"release_id": _ShadowStr("evil/v0", RELEASE_54Y)},
                {"ontology_release": _ShadowStr("evil/v0", self.ontology)},
            ):
                with self.subTest(bad_kwargs=list(bad_kwargs)):
                    kw = dict(
                        tenant_id=T1,
                        release_id=RELEASE_54Y,
                        ontology_release=self.ontology,
                        seeds=["space-54y-3f"],
                        max_depth=1,
                    )
                    kw.update(bad_kwargs)
                    with self.assertRaises(ValueError):
                        expand_mod.expand(cur, **kw)

    # ── #3387 live PG18 tests (spine_app + FORCE RLS) ────────────────────

    def test_pg_3387_wire_close_oserror_preserves_committed_sent_and_seal(self):
        close_calls = {"count": 0}

        class _CloseFailHandle:
            def send(self):
                return "SM-54y-close-ok"

            def close(self):
                close_calls["count"] += 1
                if close_calls["count"] >= 2:
                    raise OSError(f"EBADF post-commit close failure {PHONE_1}")

        class _CloseFailAdapter:
            wire = "fictional_sms_54y_close"

            def open_send(self, *, endpoint: str, body: str, client_ref: str):
                return _CloseFailHandle()

        with _app_conn(T1) as conn:
            card_id, _report_id = self._seed_ride_back_card(conn, phone=PHONE_1)
            approved = ride_back.approve(
                conn,
                tenant_id=T1,
                card_id=card_id,
                approver_ref="dean-rivera",
                reason="fictional 54Y close-error witness",
            )
            ask_id = approved["ask_id"]
            with self.assertLogs(ride_back.__name__, level="WARNING") as logs:
                report = ride_back.send_due(
                    conn,
                    tenant_id=T1,
                    adapter=_CloseFailAdapter(),
                    claimant="worker-54y",
                    limit=10,
                )
            self.assertEqual(close_calls["count"], 2)
            self.assertEqual(report.get("sent"), 1)
            self.assertNotIn("errors", report)
            self.assertNotIn(PHONE_1, "\n".join(logs.output))
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT state, provider_ref FROM spine.ride_back_asks "
                    "WHERE tenant_id = %s AND ask_id = %s",
                    (T1, ask_id),
                )
                self.assertEqual(cur.fetchone(), ("sent", "SM-54y-close-ok"))
                cur.execute(
                    "SELECT count(*) FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "AND literal = 'verification.ride_back_sent'",
                    (T1, card_id),
                )
                self.assertEqual(cur.fetchone()[0], 1)

    def test_pg_3387_waiting_alarm_blocks_approve_send_housekeep_and_yes_but_allows_no(self):
        with _app_conn(T1) as conn:
            # 1. Waiting alarm on card_a refuses askable() & approve(); card_b stays askable.
            card_a, report_a = self._seed_ride_back_card(conn, phone=PHONE_2)
            card_b, report_b = self._seed_ride_back_card(conn, phone=PHONE_3)
            ov_a = self._enqueue_overflow(conn, report_id=report_a, priority="tripwire_lexicon")
            ov_b_calm = self._enqueue_overflow(conn, report_id=report_b, priority="normal")
            ov_b_drained = self._enqueue_overflow(conn, report_id=report_b, priority="tripwire_lexicon", drained=True)
            try:
                with conn.cursor() as cur:
                    for phase in ("approve", "send", "answer", "withdraw"):
                        self.assertEqual(
                            ride_back.askable(cur, T1.upper(), card_a.upper(), at=phase),
                            (False, "waiting_alarm"),
                        )
                    # [P0-1]: attestation_refusal() must refuse waiting_alarm (never fall open).
                    refusal_a = ride_back.attestation_refusal(cur, T1, card_a)
                    self.assertIsNotNone(refusal_a)
                    self.assertIn("waiting_alarm", refusal_a)
                    # Unrelated card with calm + drained overflow rows stays askable.
                    self.assertEqual(
                        ride_back.askable(cur, T1, card_b, at="approve"),
                        (True, None),
                    )
                with self.assertRaises(ValueError) as appr_ctx:
                    ride_back.approve(
                        conn,
                        tenant_id=T1,
                        card_id=card_a,
                        approver_ref="dean-rivera",
                        reason="fictional 54Y waiting-alarm refusal",
                    )
                self.assertIn("waiting_alarm", str(appr_ctx.exception))
            finally:
                self._delete_overflow(ov_a)
                self._delete_overflow(ov_b_calm)
                self._delete_overflow(ov_b_drained)

            # 2. Pre-approved ask on card_c withdrawn by send_due() when waiting alarm lands.
            card_c, report_c = self._seed_ride_back_card(conn, phone=PHONE_4)
            ask_c = ride_back.approve(
                conn,
                tenant_id=T1,
                card_id=card_c,
                approver_ref="dean-rivera",
                reason="fictional 54Y pre-alarm send witness",
            )["ask_id"]
            ov_c = self._enqueue_overflow(conn, report_id=report_c, priority="tripwire_lexicon")
            try:
                adapter_c = _CapturingSmsAdapter()
                out_c = ride_back.send_due(
                    conn, tenant_id=T1, adapter=adapter_c, claimant="worker-54y", limit=10
                )
                self.assertEqual(adapter_c.sent, [])
                self.assertGreaterEqual(out_c.get("withdrawn", 0), 1)
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT state, why FROM spine.ride_back_asks "
                        "WHERE tenant_id = %s AND ask_id = %s",
                        (T1, ask_c),
                    )
                    self.assertEqual(cur.fetchone(), ("withdrawn", "not_askable:waiting_alarm"))
            finally:
                self._delete_overflow(ov_c)

            # 3. Pre-approved ask on card_d withdrawn by housekeep() when waiting alarm lands.
            card_d, report_d = self._seed_ride_back_card(conn, phone=PHONE_5)
            ask_d = ride_back.approve(
                conn,
                tenant_id=T1,
                card_id=card_d,
                approver_ref="dean-rivera",
                reason="fictional 54Y pre-alarm housekeep witness",
            )["ask_id"]
            ov_d = self._enqueue_overflow(conn, report_id=report_d, priority="tripwire_lexicon")
            try:
                hk = ride_back.housekeep(conn, tenant_id=T1)
                self.assertGreaterEqual(hk.get("withdrawn", 0), 1)
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT state, why FROM spine.ride_back_asks "
                        "WHERE tenant_id = %s AND ask_id = %s",
                        (T1, ask_d),
                    )
                    self.assertEqual(cur.fetchone(), ("withdrawn", "not_askable:waiting_alarm"))
            finally:
                self._delete_overflow(ov_d)

            # 4. Sent ask on card_e: waiting alarm refuses YES (stays work_done), preserves NO!
            card_e, report_e = self._seed_ride_back_card(conn, phone=PHONE_6)
            ask_e = ride_back.approve(
                conn,
                tenant_id=T1,
                card_id=card_e,
                approver_ref="dean-rivera",
                reason="fictional 54Y sent-then-alarm witness",
            )["ask_id"]
            adapter_e = _CapturingSmsAdapter()
            ride_back.send_due(
                conn, tenant_id=T1, adapter=adapter_e, claimant="worker-54y", limit=10
            )
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT state, page_token::text FROM spine.ride_back_asks "
                    "WHERE tenant_id = %s AND ask_id = %s",
                    (T1, ask_e),
                )
                state_e, token_e = cur.fetchone()
            self.assertEqual(state_e, "sent")
            ov_e = self._enqueue_overflow(conn, report_id=report_e, priority="tripwire_lexicon")
            try:
                self.assertFalse(
                    ride_back.answer(conn, tenant_id=T1, token=token_e, word="yes"),
                    "YES must be refused while a waiting alarm holds the card",
                )
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT base, resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                        (T1, card_e),
                    )
                    self.assertEqual(cur.fetchone(), ("active", "work_done"))
                    cur.execute(
                        "SELECT count(*) FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s AND literal = 'verification.confirmed'",
                        (T1, card_e),
                    )
                    self.assertEqual(cur.fetchone()[0], 0)
                # NO remains receivable even while waiting alarm holds the card.
                self.assertTrue(
                    ride_back.answer(conn, tenant_id=T1, token=token_e, word="no"),
                    "NO must remain receivable even under a waiting alarm",
                )
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT base, resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                        (T1, card_e),
                    )
                    self.assertEqual(cur.fetchone(), ("active", "in_progress"))
            finally:
                self._delete_overflow(ov_e)

    def test_pg_3387_door_busy_exclusive_advisory_lock_fails_closed_without_withdrawing(self):
        with _app_conn(T1) as conn:
            card_f, _report_f = self._seed_ride_back_card(conn, phone=PHONE_7)
            ask_f = ride_back.approve(
                conn,
                tenant_id=T1,
                card_id=card_f,
                approver_ref="dean-rivera",
                reason="fictional 54Y door-busy witness",
            )["ask_id"]

            # Hold the web door's exclusive advisory transaction lock on a separate connection.
            with _app_conn(T1, autocommit=False) as door_conn:
                with door_conn.cursor() as dcur:
                    dcur.execute(
                        "SELECT pg_advisory_xact_lock(hashtext(%s))",
                        (f"{T1}:member_web",),
                    )
                try:
                    # [P1-3]: atomic single-statement probe works both on autocommit=True AND inside INTRANS.
                    with conn.cursor() as cur:
                        self.assertEqual(
                            ride_back.askable(cur, T1, card_f, at="send"),
                            (False, "door_busy"),
                        )
                    with conn.transaction(), conn.cursor() as cur:
                        self.assertEqual(
                            ride_back.askable(cur, T1, card_f, at="approve"),
                            (False, "door_busy"),
                        )
                    adapter_busy = _CapturingSmsAdapter()
                    out_busy = ride_back.send_due(
                        conn, tenant_id=T1, adapter=adapter_busy, claimant="worker-54y", limit=10
                    )
                    self.assertEqual(adapter_busy.sent, [])
                    self.assertGreaterEqual(out_busy.get("door_busy", 0), 1)
                    # Ask MUST stay 'approved' (never permanently withdrawn on transient busyness).
                    ride_back.housekeep(conn, tenant_id=T1)
                    with conn.cursor() as cur:
                        cur.execute(
                            "SELECT state, why FROM spine.ride_back_asks "
                            "WHERE tenant_id = %s AND ask_id = %s",
                            (T1, ask_f),
                        )
                        self.assertEqual(cur.fetchone(), ("approved", None))
                finally:
                    door_conn.rollback()

            # Once door lock releases, send_due() dispatches cleanly.
            adapter_ok = _CapturingSmsAdapter()
            out_ok = ride_back.send_due(
                conn, tenant_id=T1, adapter=adapter_ok, claimant="worker-54y", limit=10
            )
            self.assertGreaterEqual(out_ok.get("sent", 0), 1)
            self.assertEqual(len([m for m in adapter_ok.sent if m["client_ref"] == ask_f]), 1)

            # [P0-1] live PG18: attestation_refusal() refuses door_busy on a card with no open ask.
            card_g, _report_g = self._seed_ride_back_card(conn, phone="+12015550168")
            with _app_conn(T1, autocommit=False) as door_conn2:
                with door_conn2.cursor() as dcur:
                    dcur.execute(
                        "SELECT pg_advisory_xact_lock(hashtext(%s))",
                        (f"{T1}:member_web",),
                    )
                try:
                    with conn.transaction(), conn.cursor() as cur:
                        refusal_g = ride_back.attestation_refusal(cur, T1, card_g)
                    self.assertIsNotNone(refusal_g)
                    self.assertIn("door_busy", refusal_g)
                finally:
                    door_conn2.rollback()

            # [P0-2] live PG18: CrossTenantStr and wrong session tenant refused on ride_back entrypoints.
            evil = _CrossTenantStr(T2, T1)
            with conn.cursor() as cur:
                with self.assertRaises(ValueError):
                    ride_back.askable(cur, evil, card_g, at="approve")
            with self.assertRaises(ValueError):
                ride_back.approve(
                    conn, tenant_id=evil, card_id=card_g, approver_ref="dean-rivera", reason="x"
                )
            with _app_conn(T2) as wrong_conn, wrong_conn.cursor() as wcur:
                with self.assertRaises(ValueError) as wrong_ctx:
                    ride_back.askable(wcur, T1, card_g, at="approve")
                self.assertIn("session's tenant", str(wrong_ctx.exception))

    def test_a_yes_waits_for_a_report_that_is_being_saved(self):
        """POST /n/{token}/yes while the web door holds its lock: refused as an
        unknown link if the door never comes free, taken if it does."""
        with _app_conn(T1) as conn, _app_conn(T1, autocommit=False) as door:
            card, _report = self._seed_ride_back_card(conn, phone="+12015550169")
            ask = ride_back.approve(
                conn, tenant_id=T1, card_id=card, approver_ref="dean-rivera",
                reason="fictional busy-door witness")["ask_id"]
            adapter = _CapturingSmsAdapter()
            ride_back.send_due(conn, tenant_id=T1, adapter=adapter,
                               claimant="worker-54y", limit=10)
            [token] = [m["body"].rsplit("/n/", 1)[1] for m in adapter.sent
                       if m["client_ref"] == ask]
            answer = ride_back.answer

            def door_frees_after_one_try(*args, **kwargs):
                taken = answer(*args, **kwargs)
                door.rollback()
                return taken

            client = TestClient(app)
            self.addCleanup(client.close)
            with mock.patch.dict(os.environ, {
                    "SPINE_TENANT_ID": T1,
                    "SPINE_DATABASE_URL": make_conninfo(
                        db_util.DSN, options="-c role=spine_app")}):
                unknown = client.post(f"/n/{uuid.uuid4()}/yes")
                door.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",
                             (f"{T1}:member_web",))
                held = client.post(f"/n/{token}/yes")
                self.assertEqual((held.status_code, held.content, held.headers),
                                 (unknown.status_code, unknown.content, unknown.headers))
                with mock.patch.object(ride_back, "answer", door_frees_after_one_try):
                    freed = client.post(f"/n/{token}/yes")
            self.assertEqual(freed.status_code, 200, freed.text)
            self.assertEqual(
                conn.execute("SELECT state, answer FROM spine.ride_back_asks WHERE "
                             "tenant_id = %s AND ask_id = %s", (T1, ask)).fetchone(),
                ("answered", "yes"))


if __name__ == "__main__":
    unittest.main()
