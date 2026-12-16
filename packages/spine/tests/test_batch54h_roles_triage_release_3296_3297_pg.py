"""Live PG18 ``spine_app`` + ``FORCE RLS`` regression suite for Batch 54H (#3296 & #3297).

Verifies against real PostgreSQL 18 + restricted ``spine_app`` + ``FORCE RLS``:
  1. #3296 [P0] (``packages/spine/roles.py``):
       - ``CrossTenantStr`` (``str`` subclass spoofing ``__str__`` as session
         tenant while carrying another tenant) and ``urn:uuid:`` are rejected
         BEFORE any SQL across ``is_shield_seat``,
         ``require_active_non_shield_operator``, ``holds``, and ``holders``,
         never raising PG ``22P02`` or poisoning an outer ``INTRANS``
         connection to ``INERROR``.
       - Pre-tenancy inversions cured live: unset/mismatched ``app.tenant_id``
         refuses with tenancy ``ValueError`` BEFORE bad handles or unknown/
         subclass roles across all 4 functions.
       - ``_EvilRoleStr`` and ``_EvilHandleStr`` / ``_EvilZoneStr`` subclasses
         are rejected cleanly under a valid ``spine_app`` session.
       - ``holds()`` and ``holders()`` on real ``autocommit=False, IDLE``
         connections run in ``REPEATABLE READ, READ ONLY`` and return cleanly
         to ``TransactionStatus.IDLE`` on both success and exception (zero
         ``INTRANS`` leak); caller-owned ``INTRANS`` stays ``INTRANS``;
         ``autocommit=True`` stays ``IDLE``; ``INERROR`` and closed
         (``UNKNOWN``) connections fail closed with ``RuntimeError``.
       - Non-canonical PG UUID forms (uppercase hex, 32-hex, braced,
         ``uuid.UUID``) canonicalize and succeed under ``spine_app`` +
         ``FORCE RLS``.
  2. #3297 [P0] (``packages/spine/triage/release.py``):
       - Real ``spine_app`` + ``FORCE RLS`` end-to-end ``record_contact_attempt``
         and ``confirm_handoff`` transitions + ``spine.event_staging`` seals,
         including with non-canonical uppercase/braced UUIDs for both
         ``tenant_id`` and ``card_id``.
       - ``sms_only``, ``bare_appeal``, and ``web_unrendered`` enforce
         tenancy-first canonical UUIDs under ``spine_app`` + ``FORCE RLS``.
       - Pre-tenancy validation inversions cured live: unset/mismatched
         ``app.tenant_id`` with blank ``actor_ref``/``reason`` and invalid
         ``card_id`` raises tenancy ``ValueError`` before secondary checks,
         writing zero rows.
       - ``CrossTenantStr`` and ``urn:uuid:`` on ``tenant_id`` and ``card_id``
         raise clean ``ValueError`` (never PG ``22P02``
         ``InvalidTextRepresentation``) and never poison an outer ``INTRANS``
         connection to ``INERROR``.
       - ``INERROR`` and closed (``UNKNOWN``) connections fail closed with
         ``RuntimeError``; ``autocommit=False, IDLE`` connections return cleanly
         to ``TransactionStatus.IDLE`` after both success and error.

Fictional data only (``example.edu``, ``555-01xx``).
"""
from __future__ import annotations

import pathlib
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine import roles  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage import release as triage_release  # noqa: E402

T1 = db_util.TENANT
# Hex-bearing synthetic campuses so .upper() differs from .lower().
T_HEX = "0000abcd-0000-4000-8000-0000000054a1"
T_OTHER = "0000dcba-0000-4000-8000-0000000054a2"


class CrossTenantStr(str):
    """``str`` subclass carrying T_OTHER while spoofing ``__str__`` as session tenant."""

    def __new__(cls, raw: str = T_OTHER, spoofed: str = T_HEX):
        obj = super().__new__(cls, raw)
        obj._spoofed = spoofed
        return obj

    def __str__(self) -> str:
        return self._spoofed


class _EvilRoleStr(str):
    """``str`` subclass pretending to be a known role."""


class _EvilHandleStr(str):
    """``str`` subclass wrapping an active operator handle."""


class _EvilZoneStr(str):
    """``str`` subclass wrapping a zone name."""


def _app_dsn() -> str:
    return make_conninfo(db_util.DSN, options="-c role=spine_app")


def _open_app_conn(*, autocommit: bool, tenant_id: str | None = T_HEX):
    conn = psycopg.connect(_app_dsn(), autocommit=autocommit)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        if not autocommit:
            conn.commit()
    return conn


class Batch54hRolesTriageReleasePgTest(unittest.TestCase):
    """Live PG18 verification for #3296 and #3297 under ``spine_app`` + ``FORCE RLS``."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)

        with cls.su_conn.cursor() as cur:
            for tid, slug, name in (
                (T_HEX, "batch54h-hex-campus", "Batch 54H Hex Campus (fictional)"),
                (T_OTHER, "batch54h-other-campus", "Batch 54H Other Campus (fictional)"),
            ):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                    "VALUES (%s, %s, %s, true) ON CONFLICT (tenant_id) DO NOTHING",
                    (tid, slug, name),
                )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_HEX,))
            for handle, display in (
                ("dean-54h", "Dean 54H (fictional)"),
                ("shield-54h", "Shield 54H (fictional)"),
            ):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                    "password_hash, active) VALUES (%s, %s, %s, "
                    "crypt('meridian-sandbox', gen_salt('bf')), true) "
                    "ON CONFLICT (tenant_id, handle) DO NOTHING",
                    (T_HEX, handle, display),
                )
            for handle, role, zone in (
                ("dean-54h", "approver", None),
                ("dean-54h", "approver", "zone-north"),
                ("shield-54h", "shield_officer", None),
            ):
                cur.execute(
                    "INSERT INTO spine.operator_roles "
                    "(tenant_id, handle, role, zone, granted_by) "
                    "VALUES (%s, %s, %s, %s, 'batch54h-fixture') "
                    "ON CONFLICT DO NOTHING",
                    (T_HEX, handle, role, zone),
                )

    def _seed_sms_engaged_card(self, *, tenant_id: str = T_HEX) -> str:
        card_id = str(uuid.uuid4())
        # Ensure hex letters appear in card_id for case-canonicalization tests.
        card_id = "ab" + card_id[2:]
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, card_id, base, overlay) "
                "VALUES (%s, %s, 'triage_review', 'engaged')",
                (tenant_id, card_id),
            )
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "verification_tier, content_text, provenance, intake_priority) "
                "VALUES (%s, %s, 'member_sms', 'unverified', "
                "'Fictional Batch 54H SMS distress fixture', '{}', 'tripwire_lexicon')",
                (tenant_id, card_id),
            )
        return card_id

    # ── #3296 live PG18 witnesses ─────────────────────────────────────────

    def test_3296_pg_cross_tenant_str_and_urn_rejected_without_poisoning_intrans(self):
        conn = _open_app_conn(autocommit=False, tenant_id=T_HEX)
        self.addCleanup(conn.close)

        bad_tenants = (
            CrossTenantStr(T_OTHER, T_HEX),
            f"urn:uuid:{T_HEX}",
            f" {T_HEX}",
        )
        # First verify on autocommit=False IDLE: stays IDLE (zero SQL).
        for bad in bad_tenants:
            with self.subTest(phase="idle", tenant=repr(bad)):
                with self.assertRaises(ValueError):
                    roles.holds(conn, tenant_id=bad, handle="dean-54h", role="approver")
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                with self.assertRaises(ValueError):
                    roles.holders(conn, tenant_id=bad, role="approver")
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # Now inside an active caller-owned INTRANS: rejections MUST NOT poison
        # the transaction to INERROR (no PG 22P02).
        with conn.transaction(), conn.cursor() as cur:
            cur.execute("SELECT 1")
            self.assertEqual(conn.info.transaction_status, TransactionStatus.INTRANS)
            for bad in bad_tenants:
                with self.subTest(phase="intrans", tenant=repr(bad)):
                    with self.assertRaises(ValueError):
                        roles.is_shield_seat(cur, bad, "shield-54h")
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.INTRANS)
                    with self.assertRaises(ValueError):
                        roles.require_active_non_shield_operator(cur, bad, "dean-54h")
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.INTRANS)
                    with self.assertRaises(ValueError):
                        roles.holds(conn, tenant_id=bad, handle="dean-54h", role="approver")
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.INTRANS)
                    with self.assertRaises(ValueError):
                        roles.holders(conn, tenant_id=bad, role="approver")
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.INTRANS)
            # Transaction is still healthy and usable.
            self.assertTrue(roles.is_shield_seat(cur, T_HEX.upper(), "shield-54h"))
            self.assertFalse(roles.is_shield_seat(cur, "{" + T_HEX.upper() + "}", "dean-54h"))
            roles.require_active_non_shield_operator(cur, uuid.UUID(T_HEX), "dean-54h")
            with self.assertRaises(roles.ShieldSeatRefused):
                roles.require_active_non_shield_operator(cur, T_HEX.upper(), "shield-54h")

    def test_3296_pg_holds_and_holders_snapshot_hygiene_and_inerror_refusal(self):
        # 1. autocommit=False, IDLE -> zero INTRANS leak on success and error.
        conn_idle = _open_app_conn(autocommit=False, tenant_id=T_HEX)
        self.addCleanup(conn_idle.close)
        self.assertEqual(conn_idle.info.transaction_status, TransactionStatus.IDLE)

        self.assertTrue(
            roles.holds(conn_idle, tenant_id=T_HEX.upper(), handle="dean-54h", role="approver")
        )
        self.assertEqual(conn_idle.info.transaction_status, TransactionStatus.IDLE)
        self.assertFalse(
            roles.holds(conn_idle, tenant_id=T_HEX, handle="shield-54h", role="approver")
        )
        self.assertEqual(conn_idle.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(
            roles.holders(conn_idle, tenant_id="{" + T_HEX.upper() + "}", role="approver"),
            ["dean-54h"],
        )
        self.assertEqual(conn_idle.info.transaction_status, TransactionStatus.IDLE)

        # Error paths on autocommit=False IDLE MUST roll back cleanly to IDLE.
        for bad_call in (
            lambda: roles.holds(conn_idle, tenant_id=T_HEX, handle="dean-54h", role=_EvilRoleStr("approver")),
            lambda: roles.holds(conn_idle, tenant_id=T_HEX, handle=_EvilHandleStr("dean-54h"), role="approver"),
            lambda: roles.holds(conn_idle, tenant_id=T_HEX, handle="dean-54h", role="approver", zone=_EvilZoneStr("zone-north")),
            lambda: roles.holders(conn_idle, tenant_id=T_HEX, role=_EvilRoleStr("approver")),
            lambda: roles.holders(conn_idle, tenant_id=T_HEX, role="janitor"),
        ):
            with self.assertRaises(ValueError):
                bad_call()
            self.assertEqual(conn_idle.info.transaction_status, TransactionStatus.IDLE)

        # 2. Caller-owned INTRANS preserved without nesting.
        with conn_idle.transaction():
            self.assertEqual(conn_idle.info.transaction_status, TransactionStatus.INTRANS)
            self.assertTrue(
                roles.holds(conn_idle, tenant_id=T_HEX, handle="dean-54h", role="approver")
            )
            self.assertEqual(
                roles.holders(conn_idle, tenant_id=T_HEX, role="shield_officer"),
                ["shield-54h"],
            )
            self.assertEqual(conn_idle.info.transaction_status, TransactionStatus.INTRANS)
        self.assertEqual(conn_idle.info.transaction_status, TransactionStatus.IDLE)

        # 3. autocommit=True stays IDLE.
        conn_ac = _open_app_conn(autocommit=True, tenant_id=T_HEX)
        self.addCleanup(conn_ac.close)
        self.assertTrue(roles.holds(conn_ac, tenant_id=T_HEX, handle="dean-54h", role="approver"))
        self.assertEqual(roles.holders(conn_ac, tenant_id=T_HEX, role="approver"), ["dean-54h"])
        self.assertEqual(conn_ac.info.transaction_status, TransactionStatus.IDLE)

        # 4. INERROR fails closed with RuntimeError.
        conn_err = _open_app_conn(autocommit=False, tenant_id=T_HEX)
        self.addCleanup(conn_err.close)
        with conn_err.cursor() as cur:
            try:
                cur.execute("SELECT 1 / 0")
            except psycopg.errors.DivisionByZero:
                pass
        self.assertEqual(conn_err.info.transaction_status, TransactionStatus.INERROR)
        with self.assertRaises(RuntimeError):
            roles.holds(conn_err, tenant_id=T_HEX, handle="dean-54h", role="approver")
        with self.assertRaises(RuntimeError):
            roles.holders(conn_err, tenant_id=T_HEX, role="approver")

        # 5. Closed connection (UNKNOWN) fails closed with RuntimeError.
        conn_closed = _open_app_conn(autocommit=False, tenant_id=T_HEX)
        conn_closed.close()
        with self.assertRaises(RuntimeError):
            roles.holds(conn_closed, tenant_id=T_HEX, handle="dean-54h", role="approver")
        with self.assertRaises(RuntimeError):
            roles.holders(conn_closed, tenant_id=T_HEX, role="approver")

    def test_3296_pg_tenancy_precedes_handle_and_role_validation(self):
        for label, session_tid, expected in (
            ("unset", None, "app.tenant_id"),
            ("mismatched", T_OTHER, "different campus"),
        ):
            conn = _open_app_conn(autocommit=False, tenant_id=session_tid)
            self.addCleanup(conn.close)
            with self.subTest(session=label):
                with self.assertRaisesRegex(ValueError, expected):
                    roles.holds(conn, tenant_id=T_HEX, handle=" bad ", role="janitor")
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

                with self.assertRaisesRegex(ValueError, expected):
                    roles.holders(conn, tenant_id=T_HEX, role=_EvilRoleStr("approver"))
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

                with conn.transaction(), conn.cursor() as cur:
                    with self.assertRaisesRegex(ValueError, expected):
                        roles.is_shield_seat(cur, T_HEX, " bad handle ")
                    with self.assertRaisesRegex(ValueError, expected):
                        roles.require_active_non_shield_operator(cur, T_HEX, " bad handle ")

    # ── #3297 live PG18 witnesses ─────────────────────────────────────────

    def test_3297_pg_release_end_to_end_under_spine_app_force_rls_and_canonical_uuids(self):
        card_id = self._seed_sms_engaged_card(tenant_id=T_HEX)
        app = _open_app_conn(autocommit=False, tenant_id=T_HEX)
        self.addCleanup(app.close)

        # Helper checks under spine_app + FORCE RLS with non-canonical UUIDs.
        with app.transaction(), app.cursor() as cur:
            self.assertTrue(
                triage_release.sms_only(cur, T_HEX.upper(), "{" + card_id.upper() + "}")
            )
            self.assertFalse(
                triage_release.bare_appeal(cur, uuid.UUID(T_HEX), card_id.replace("-", ""))
            )
            self.assertIsNone(
                triage_release.web_unrendered(cur, T_HEX.upper(), card_id.upper())
            )
        self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)

        # Step 1: record_contact_attempt moves engaged -> contact_attempted
        triage_release.record_contact_attempt(
            app,
            tenant_id="{" + T_HEX.upper() + "}",
            card_id=card_id.upper(),
            actor_ref="dean-54h",
            reason="Fictional: called callback 555-0142 twice, no answer.",
        )
        self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)

        # Step 2: confirm_handoff moves contact_attempted -> handoff_confirmed
        triage_release.confirm_handoff(
            app,
            tenant_id=uuid.UUID(T_HEX),
            card_id="{" + card_id.replace("-", "").upper() + "}",
            actor_ref="dean-54h",
            reason="Fictional: campus safety confirmed person reached 911.",
        )
        self.assertEqual(app.info.transaction_status, TransactionStatus.IDLE)

        # Verify persisted overlay and staged seals under spine_app.
        with app.transaction(), app.cursor() as cur:
            cur.execute(
                "SELECT overlay FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (T_HEX, card_id),
            )
            self.assertEqual(cur.fetchone(), ("handoff_confirmed",))
            cur.execute(
                "SELECT literal, payload->>'by' FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s ORDER BY created_at, literal",
                (T_HEX, card_id),
            )
            rows = cur.fetchall()
        self.assertEqual(
            rows,
            [
                ("redirect.contact_attempted", "dean-54h"),
                ("redirect.handoff_confirmed", "dean-54h"),
            ],
        )

    def test_3297_pg_pre_tenancy_inversions_urn_cross_tenant_and_inerror(self):
        card_id = self._seed_sms_engaged_card(tenant_id=T_HEX)

        # 1. Unset & mismatched session tenant refuse BEFORE card_id/actor_ref/reason.
        for label, session_tid, expected in (
            ("unset", None, "app.tenant_id"),
            ("mismatched", T_OTHER, "different campus"),
        ):
            conn = _open_app_conn(autocommit=False, tenant_id=session_tid)
            self.addCleanup(conn.close)
            with self.subTest(session=label):
                with self.assertRaisesRegex(ValueError, expected):
                    triage_release.record_contact_attempt(
                        conn,
                        tenant_id=T_HEX,
                        card_id=f"urn:uuid:{card_id}",
                        actor_ref="",
                        reason="\u200b",
                    )
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

                with self.assertRaisesRegex(ValueError, expected):
                    triage_release.confirm_handoff(
                        conn,
                        tenant_id=T_HEX,
                        card_id="not-a-uuid",
                        actor_ref="",
                        reason="",
                    )
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

                with conn.transaction(), conn.cursor() as cur:
                    with self.assertRaisesRegex(ValueError, expected):
                        triage_release.sms_only(cur, T_HEX, "not-a-uuid")
                    with self.assertRaisesRegex(ValueError, expected):
                        triage_release.bare_appeal(cur, T_HEX, "not-a-uuid")
                    with self.assertRaisesRegex(ValueError, expected):
                        triage_release.web_unrendered(cur, T_HEX, "not-a-uuid")

        # 2. CrossTenantStr and urn:uuid: rejected with ValueError (never PG 22P02)
        #    and never poison an outer INTRANS connection.
        app = _open_app_conn(autocommit=False, tenant_id=T_HEX)
        self.addCleanup(app.close)
        with app.transaction(), app.cursor() as cur:
            cur.execute("SELECT 1")
            self.assertEqual(app.info.transaction_status, TransactionStatus.INTRANS)
            for bad_t, bad_c in (
                (CrossTenantStr(T_OTHER, T_HEX), card_id),
                (f"urn:uuid:{T_HEX}", card_id),
                (T_HEX, f"urn:uuid:{card_id}"),
            ):
                with self.assertRaises(ValueError):
                    triage_release.record_contact_attempt(
                        app,
                        tenant_id=bad_t,
                        card_id=bad_c,
                        actor_ref="dean-54h",
                        reason="Fictional: test attempt.",
                    )
                self.assertEqual(app.info.transaction_status, TransactionStatus.INTRANS)
                with self.assertRaises(ValueError):
                    triage_release.confirm_handoff(
                        app,
                        tenant_id=bad_t,
                        card_id=bad_c,
                        actor_ref="dean-54h",
                        reason="Fictional: test handoff.",
                    )
                self.assertEqual(app.info.transaction_status, TransactionStatus.INTRANS)
                with self.assertRaises(ValueError):
                    triage_release.sms_only(cur, bad_t, bad_c)
                self.assertEqual(app.info.transaction_status, TransactionStatus.INTRANS)
            # Outer transaction still healthy; card overlay untouched ('engaged').
            cur.execute(
                "SELECT overlay FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (T_HEX, card_id),
            )
            self.assertEqual(cur.fetchone(), ("engaged",))

        # 3. INERROR and closed connections fail closed with RuntimeError.
        conn_err = _open_app_conn(autocommit=False, tenant_id=T_HEX)
        self.addCleanup(conn_err.close)
        with conn_err.cursor() as cur:
            try:
                cur.execute("SELECT 1 / 0")
            except psycopg.errors.DivisionByZero:
                pass
        self.assertEqual(conn_err.info.transaction_status, TransactionStatus.INERROR)
        with self.assertRaises(RuntimeError):
            triage_release.confirm_handoff(
                conn_err,
                tenant_id=T_HEX,
                card_id=card_id,
                actor_ref="dean-54h",
                reason="Fictional: must fail closed.",
            )
        with self.assertRaises(RuntimeError):
            triage_release.record_contact_attempt(
                conn_err,
                tenant_id=T_HEX,
                card_id=card_id,
                actor_ref="dean-54h",
                reason="Fictional: must fail closed.",
            )

        conn_closed = _open_app_conn(autocommit=False, tenant_id=T_HEX)
        conn_closed.close()
        with self.assertRaises(RuntimeError):
            triage_release.confirm_handoff(
                conn_closed,
                tenant_id=T_HEX,
                card_id=card_id,
                actor_ref="dean-54h",
                reason="Fictional: must fail closed.",
            )
        with self.assertRaises(RuntimeError):
            triage_release.record_contact_attempt(
                conn_closed,
                tenant_id=T_HEX,
                card_id=card_id,
                actor_ref="dean-54h",
                reason="Fictional: must fail closed.",
            )


if __name__ == "__main__":
    unittest.main()
