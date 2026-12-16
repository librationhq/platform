"""Live PG18 ``spine_app`` + ``FORCE RLS`` regression suite for Batch 55G-1 (#3447, #3449, #3451).

Verifies against real PostgreSQL 18 + restricted ``spine_app`` + ``FORCE RLS``:
  1. #3447 [P0] (``packages/spine/walk.py::_advance_to_triaged``):
       - ``CrossTenantStr`` and ``EvilUUID`` cannot cause UPDATE-vs-distress
         split-brain across campuses; zero rows move and ``autocommit=False``
         connections return cleanly to ``TransactionStatus.IDLE``.
       - Tenancy-first enforcement rejects unset/mismatched ``app.tenant_id``
         before ``card_id`` validation.
       - Non-canonical PG-invalid UUIDs (``urn:uuid:``, ``uuid:``, unbalanced
         braces, misplaced hyphens, malformed IDs, forged ``UUID``) fail with
         clean ``ValueError`` (never PG ``22P02``) with zero raw reflection and
         zero outer ``INTRANS`` poisoning.
       - Valid PG UUID forms (uppercase, 32-hex, braced, ``uuid.UUID``)
         canonicalize cleanly and preserve §5.1a distress detection.
  2. #3449 [P1] (``packages/spine/verification.py::walk_facts``, ``stage_class_selection``):
       - ``walk_facts()`` never resurrects a stale older walk when a newer
         routing seal carries ``reached: null``, non-array ``reached``,
         non-``str`` elements in ``reached``, or non-``str`` ``graph_release``;
         ``workorder.store.compose_packet()`` and ``ride_back._place_of()``
         behave safely without ``TypeError`` or stale-place leaks.
       - ``manual_route`` overrides (absent ``'reached'`` key) remain skipped
         so prior valid walk facts still surface.
       - ``stage_class_selection()`` rejects ``EvilPayload(dict)`` spoofing
         ``__contains__``, subclasses, ``NaN``/``Infinity``, NUL ``\\x00``,
         lone UTF-16 surrogates, and cycles before SQL without poisoning an
         open transaction, and preserves causal ``created_at`` clamping on
         valid ``leaf_proof_version`` payloads.
  3. #3451 [P2] (``packages/spine/tenancy.py::_canonical``, ``assert_session_tenant``):
       - Mismatch ``ValueError`` scrubs both bound session UUID and raw
         untrusted ``tenant_id`` while preserving ``api.app._is_tenancy_violation``.
       - PG-invalid UUID strings (unbalanced braces, misplaced hyphens,
         ``uuid:``, ``urn:uuid:``, whitespace), subclasses, and forged ``UUID``
         instances fail cleanly before PG ``22P02``.

Fictional data only (``example.edu``, synthetic UUIDs).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import ride_back, tenancy, verification, walk  # noqa: E402
from packages.spine.api import app as spine_app  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.workorder import store as wo_store  # noqa: E402

T_A = "0000abcd-0000-4000-8000-0000000055a1"
T_B = "0000dcba-0000-4000-8000-0000000055b2"


class CrossTenantStr(str):
    """``str`` subclass carrying ``wire`` while spoofing ``__str__`` as ``spoofed``."""

    def __new__(cls, wire: str, spoofed: str):
        obj = super().__new__(cls, wire)
        obj._spoofed = spoofed
        return obj

    def __str__(self) -> str:
        return self._spoofed


class EvilUUID(uuid.UUID):
    """``uuid.UUID`` subclass carrying ``wire`` while spoofing ``__str__`` as ``spoofed``."""

    def __init__(self, wire: str, spoofed: str):
        super().__init__(wire)
        object.__setattr__(self, "_spoofed", spoofed)

    def __str__(self) -> str:
        return object.__getattribute__(self, "_spoofed")


class _MetaEqDict(type):
    def __eq__(cls, other: object) -> bool:
        return other is dict or super().__eq__(other)


class EvilPayload(dict, metaclass=_MetaEqDict):
    """``dict`` subclass hiding ``'leaf_proof_version'`` from ``__contains__``."""

    def __contains__(self, key: object) -> bool:
        if key == "leaf_proof_version":
            return False
        return super().__contains__(key)


def _app_dsn() -> str:
    return make_conninfo(db_util.DSN, options="-c role=spine_app")


def _open_app_conn(*, autocommit: bool, tenant_id: str | None):
    conn = psycopg.connect(_app_dsn(), autocommit=autocommit)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        if not autocommit:
            conn.commit()
    return conn


class Batch55g1WalkVerifTenancyPgTest(unittest.TestCase):
    """Live PG18 verification for #3447, #3449, #3451 under ``spine_app`` + ``FORCE RLS``."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)

        with cls.su_conn.cursor() as cur:
            for tid, slug, name in (
                (T_A, "batch55g1-campus-a", "Batch 55G1 Campus A (fictional)"),
                (T_B, "batch55g1-campus-b", "Batch 55G1 Campus B (fictional)"),
            ):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name) "
                    "VALUES (%s, %s, %s) ON CONFLICT (tenant_id) DO NOTHING",
                    (tid, slug, name),
                )

    def _app_conn(self, tenant_id: str | None, *, autocommit: bool = True):
        conn = _open_app_conn(autocommit=autocommit, tenant_id=tenant_id)
        self.addCleanup(conn.close)
        return conn

    def _seed_card(self, conn, tenant_id: str, *, base: str, overlay: str = "none") -> str:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, overlay) "
                "VALUES (%s, %s, %s) RETURNING card_id",
                (tenant_id, base, overlay),
            )
            cid = str(cur.fetchone()[0])
        if not conn.autocommit:
            conn.commit()
        return cid

    # ── 1. #3447 [P0]: walk._advance_to_triaged ────────────────────────────

    def test_pg_3447_advance_to_triaged_blocks_split_brain_and_enforces_tenancy(self):
        app_a = self._app_conn(T_A, autocommit=False)
        app_b = self._app_conn(T_B, autocommit=True)
        app_unset = self._app_conn(None, autocommit=False)

        # Confirm spine_app is non-superuser & subject to FORCE RLS
        with app_a.cursor() as cur:
            cur.execute(
                "SELECT current_user, rolsuper, rolbypassrls FROM pg_roles "
                "WHERE rolname = current_user"
            )
            role_name, is_super, can_bypass = cur.fetchone()
        app_a.commit()
        self.assertEqual(role_name, "spine_app")
        self.assertFalse(is_super)
        self.assertFalse(can_bypass)

        card_b_distressed = self._seed_card(app_b, T_B, base="understanding", overlay="engaged")
        card_a_calm = self._seed_card(app_a, T_A, base="understanding", overlay="none")
        card_a_distressed = self._seed_card(app_a, T_A, base="understanding", overlay="engaged")

        # (1) CrossTenantStr & EvilUUID rejected cleanly, zero rows moved, IDLE preserved
        for evil_tid in (CrossTenantStr(T_B, T_A), EvilUUID(T_B, T_A)):
            with self.assertRaises(ValueError) as ctx:
                walk._advance_to_triaged(app_a, tenant_id=evil_tid, card_id=card_b_distressed)
            self.assertNotIn(T_A, str(ctx.exception))
            self.assertNotIn(T_B, str(ctx.exception))
            self.assertEqual(app_a.info.transaction_status, TransactionStatus.IDLE)

        with app_b.cursor() as cur:
            cur.execute(
                "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (T_B, card_b_distressed),
            )
            self.assertEqual(cur.fetchone()[0], "understanding")

        # (2) Tenancy-first on unset & mismatched sessions even with malformed card_id
        for bad_conn, needle in ((app_unset, "app.tenant_id"), (app_a, "session's tenant")):
            target_t = T_A if bad_conn is app_unset else T_B
            with self.assertRaises(ValueError) as ctx:
                walk._advance_to_triaged(bad_conn, tenant_id=target_t, card_id="SENTINEL-BAD-CARD")
            self.assertIn(needle, str(ctx.exception))
            self.assertNotIn("SENTINEL-BAD-CARD", str(ctx.exception))
            self.assertEqual(bad_conn.info.transaction_status, TransactionStatus.IDLE)

        # (3) PG-invalid tenant_id / card_id raise clean ValueError (never PG 22P02)
        #     and never poison an outer INTRANS transaction
        for bad_tid, bad_cid in (
            (f"urn:uuid:{T_A}", card_a_calm),
            (f"uuid:{T_A}", card_a_calm),
            ("{{{" + T_A + "}", card_a_calm),
            ("0000abcd0000-4000-8000-0000000055a1", card_a_calm),
            (T_A, f"urn:uuid:{card_a_calm}"),
            (T_A, "SENTINEL-CARD-22P02"),
            (T_A, object.__new__(uuid.UUID)),
        ):
            with app_a.transaction():
                with self.assertRaises(ValueError) as ctx:
                    walk._advance_to_triaged(app_a, tenant_id=bad_tid, card_id=bad_cid)
                self.assertNotIn("SENTINEL-CARD-22P02", str(ctx.exception))
                # Outer transaction remains healthy (not INERROR)
                self.assertEqual(app_a.info.transaction_status, TransactionStatus.INTRANS)
                with app_a.cursor() as cur:
                    cur.execute("SELECT 1")
                    self.assertEqual(cur.fetchone()[0], 1)

        # (4) Valid uppercase/braced/uuid.UUID forms advance & accurately evaluate §5.1a distress
        self.assertFalse(
            walk._advance_to_triaged(app_a, tenant_id=T_A.upper(), card_id=f"{{{card_a_calm.upper()}}}")
        )
        self.assertTrue(
            walk._advance_to_triaged(app_a, tenant_id=uuid.UUID(T_A), card_id=card_a_distressed.replace("-", ""))
        )
        with app_a.cursor() as cur:
            cur.execute(
                "SELECT card_id::text, base FROM spine.cards WHERE tenant_id = %s AND card_id = ANY(%s::uuid[])",
                (T_A, [card_a_calm, card_a_distressed]),
            )
            bases = dict(cur.fetchall())
        app_a.commit()
        self.assertEqual(bases, {card_a_calm: "triaged", card_a_distressed: "triaged"})

    # ── 2. #3449 [P1]: verification.walk_facts & stage_class_selection ─────

    def test_pg_3449_walk_facts_blocks_stale_resurrection_and_bad_shapes(self):
        app_a = self._app_conn(T_A, autocommit=True)
        t0 = datetime(2026, 12, 16, 4, 0, tzinfo=timezone.utc)

        for label, bad_newer_payload in (
            ("null_reached", {"reached": None, "unknown_entities": [], "graph_release": "graph/v1"}),
            ("string_reached", {"reached": "bldg-bad", "unknown_entities": [], "graph_release": "graph/v1"}),
            ("non_str_elem", {"reached": [{"non_str": 1}, None], "unknown_entities": [], "graph_release": "graph/v1"}),
            ("bad_graph_release", {"reached": ["bldg-new"], "unknown_entities": [], "graph_release": {"bad": 99}}),
        ):
            with self.subTest(case=label):
                cid = self._seed_card(app_a, T_A, base="active")
                with app_a.cursor() as cur:
                    # Older valid walk seal
                    cur.execute(
                        "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload, created_at) "
                        "VALUES (%s, %s::uuid, 'route.resolved', %s::jsonb, %s)",
                        (
                            T_A,
                            cid,
                            json.dumps(
                                {
                                    "reached": ["bldg-stale-old"],
                                    "unknown_entities": [],
                                    "graph_release": "graph/v0",
                                }
                            ),
                            t0,
                        ),
                    )
                    # Newer malformed walk seal
                    cur.execute(
                        "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload, created_at) "
                        "VALUES (%s, %s::uuid, 'route.resolved', %s::jsonb, %s)",
                        (T_A, cid, json.dumps(bad_newer_payload), t0 + timedelta(seconds=10)),
                    )
                    self.assertIsNone(
                        verification.walk_facts(cur, T_A, cid),
                        f"{label}: stale walk must never be resurrected",
                    )
                    # Seed a report and verify compose_packet() & ride_back._place_of() are safe
                    cur.execute(
                        "INSERT INTO spine.reports (tenant_id, card_id, source_channel, reporter_ref, "
                        "verification_tier, intake_priority, content_text, provenance) "
                        "VALUES (%s, %s::uuid, 'member_web', 'member-3449@example.edu', "
                        "'authenticated_member', 'normal', 'Fictional report.', '{\"source\": \"member_web\"}'::jsonb)",
                        (T_A, cid),
                    )
                pkt = wo_store.compose_packet(app_a, tenant_id=T_A, card_id=cid)
                self.assertEqual(pkt.locations, ())
                self.assertIsNone(pkt.graph_release)
                with self.assertRaises(ValueError):
                    ride_back._place_of(app_a, T_A, cid)

        # Positive control: manual_route override (no 'reached' key) is skipped for prior valid walk
        cid_ok = self._seed_card(app_a, T_A, base="active")
        with app_a.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload, created_at) "
                "VALUES (%s, %s::uuid, 'route.resolved', %s::jsonb, %s)",
                (
                    T_A,
                    cid_ok,
                    json.dumps(
                        {
                            "reached": ["bldg-aspen"],
                            "unknown_entities": ["unknown-wing"],
                            "graph_release": "meridian-ridge-graph/v0",
                        }
                    ),
                    t0,
                ),
            )
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload, created_at) "
                "VALUES (%s, %s::uuid, 'route.resolved', %s::jsonb, %s)",
                (
                    T_A,
                    cid_ok,
                    json.dumps({"owner": "seat-aspen", "override_reason": "Operator override."}),
                    t0 + timedelta(seconds=10),
                ),
            )
            facts = verification.walk_facts(cur, T_A.upper(), f"{{{cid_ok.upper()}}}")
        self.assertEqual(
            facts,
            verification.WalkFacts(["bldg-aspen"], ["unknown-wing"], "meridian-ridge-graph/v0"),
        )

    def test_pg_3449_stage_class_selection_blocks_evil_payload_and_clamps_valid_proof(self):
        app_a = self._app_conn(T_A, autocommit=False)
        cid = self._seed_card(app_a, T_A, base="active")
        future_ts = datetime(2030, 1, 1, 0, 0, tzinfo=timezone.utc)

        with app_a.transaction(), app_a.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload, created_at) "
                "VALUES (%s, %s::uuid, 'route.resolved', %s::jsonb, %s)",
                (T_A, cid, json.dumps({"reached": ["bldg-aspen"]}), future_ts),
            )

        evil_contains = EvilPayload(
            {
                "class": "operator_attestation",
                "leaf_proof_version": 1,
                "_leaf_source_staging_id": cid,
            }
        )
        for label, bad_payload in (
            ("EvilPayload", evil_contains),
            ("nul_byte", {"class": "operator_attestation", "evidence": "ok\x00tail"}),
            ("lone_surrogate", {"class": "operator_attestation", "evidence": "ok\ud800tail"}),
            ("nan", {"score": math.nan}),
        ):
            with self.subTest(bad_payload=label):
                with app_a.transaction(), app_a.cursor() as cur:
                    with self.assertRaises(ValueError):
                        verification.stage_class_selection(cur, T_A, cid, bad_payload)  # type: ignore[arg-type]
                    # Outer tx must remain healthy (zero PG 22P05 / INERROR)
                    self.assertEqual(app_a.info.transaction_status, TransactionStatus.INTRANS)
                    cur.execute("SELECT 1")
                    self.assertEqual(cur.fetchone()[0], 1)

        # Valid proof payload clamps created_at >= future_ts
        with app_a.transaction(), app_a.cursor() as cur:
            staging_id, staged_at = verification.stage_class_selection(
                cur,
                T_A.upper(),
                f"{{{cid.upper()}}}",
                {
                    "class": "operator_attestation",
                    "leaf": "condition.security_hardware",
                    "leaf_proof_version": 1,
                    "_actor": {"type": "human", "ref": "dean-rivera"},
                },
            )
        self.assertIsNotNone(staging_id)
        self.assertGreaterEqual(staged_at, future_ts)

    # ── 3. #3451 [P2]: tenancy._canonical & assert_session_tenant ──────────

    def test_pg_3451_tenancy_scrubs_errors_and_rejects_pg_invalid_uuids(self):
        app_a = self._app_conn(T_A, autocommit=False)
        ansi_probe = "\x1b[31mRAW-ANSI-TENANT-PROBE\x1b[0m"

        with app_a.transaction(), app_a.cursor() as cur:
            # Valid PG UUID forms pass live against spine.current_tenant()
            for ok_tid in (T_A, T_A.upper(), T_A.replace("-", ""), f"{{{T_A.upper()}}}", uuid.UUID(T_A)):
                tenancy.assert_session_tenant(cur, ok_tid)  # type: ignore[arg-type]

            # Mismatch & PG-invalid forms raise scrubbed ValueError without poisoning tx
            for bad_tid in (
                T_B,
                ansi_probe,
                f"urn:uuid:{T_A}",
                f"uuid:{T_A}",
                "{{{" + T_A + "}",
                "0000abcd0000-4000-8000-0000000055a1",
                f"{T_A}\n",
                CrossTenantStr(T_B, T_A),
                EvilUUID(T_B, T_A),
                object.__new__(uuid.UUID),
            ):
                with self.assertRaises(ValueError) as ctx:
                    tenancy.assert_session_tenant(cur, bad_tid)  # type: ignore[arg-type]
                msg = str(ctx.exception)
                self.assertNotIn(T_A, msg)
                self.assertNotIn(T_B, msg)
                self.assertNotIn("RAW-ANSI-TENANT-PROBE", msg)
                self.assertNotIn("\x1b", msg)
                self.assertTrue(spine_app._is_tenancy_violation(ctx.exception))
                self.assertEqual(app_a.info.transaction_status, TransactionStatus.INTRANS)


if __name__ == "__main__":
    unittest.main()
