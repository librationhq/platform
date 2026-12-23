"""Zero-DB red-first regression suite for Batch 53E-1 (#3169 & #3172).

Covers:
  - #3169 [P1] (`packages/spine/console/posture.py`):
      (a) `RESERVED_SCOPE_ZONES` (`'campus'`, `'intake.damper'`, case-insensitive)
          excluded from `authorized_serious_event_scopes()` and
          `this_seat.allowed_zones` while preserving campus-wide visibility of
          legacy reserved-scope episodes for stand-down.
      (b) Strict `tenant_id` canonicalization via `require_canonical_uuid`
          BEFORE SQL across `authorized_serious_event_scopes()`,
          `read_serious_event_posture()`, and `read_send_posture()` so
          `urn:uuid:<T1>` raises `ValueError` without touching PostgreSQL or
          poisoning `INTRANS` connections, while uppercase/32-hex/braced/UUID
          inputs normalize to lowercase hyphenated UUIDs.
      (c) Cross-field invariants via Pydantic `@model_validator(mode="after")`
          on `SeriousEventSeatScope` and `SeriousEventPosture` matching
          `web/src/console/SeriousEvent.tsx`.
  - #3172 [P2] (`packages/spine/console/posture.py` & `packages/spine/console/holds.py`):
      On `autocommit=False, IDLE` psycopg connections, wrap `read_send_posture`,
      `authorized_serious_event_scopes`, `read_serious_event_posture`, and
      `read_holds` in ONE `REPEATABLE READ READ ONLY` transaction returning
      cleanly to `IDLE` on both normal return and exception (`LookupError`,
      `ValueError`, etc.); join `INTRANS` / run on `autocommit=True` without
      nesting `BEGIN` or `SET TRANSACTION`; fail closed on `INERROR`/`UNKNOWN`.

Classified ``--no-database`` by ``road/suite.py`` (no ``db_util`` import).
Fictional data only (`example.edu`, `555-01xx`).
"""
from __future__ import annotations

import pathlib
import sys
import unittest
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from psycopg.pq import TransactionStatus  # noqa: E402
from pydantic import ValidationError  # noqa: E402

from packages.spine.console.holds import CardHolds, read_holds  # noqa: E402
from packages.spine.console.posture import (  # noqa: E402
    SeriousEventModePosture,
    SeriousEventPosture,
    SeriousEventSeatScope,
    authorized_serious_event_scopes,
    read_send_posture,
    read_serious_event_posture,
)
from packages.spine.notify import serious_event as se  # noqa: E402

TENANT_ID = "00000000-0000-4000-8000-0000000053e1"
CARD_ID = "11111111-1111-4111-8111-1111111153e1"
MISSING_CARD_ID = "22222222-2222-4222-8222-2222222253e1"
MODE_CAMPUS_ID = "44444444-4444-4444-8444-444444445301"
MODE_NORTH_ID = "44444444-4444-4444-8444-444444445302"
MODE_SOUTH_ID = "44444444-4444-4444-8444-444444445303"
MODE_LEGACY_DAMPER_ID = "44444444-4444-4444-8444-444444445304"

BASE_CLOCK = datetime(2026, 12, 15, 10, 0, 0, tzinfo=timezone.utc)
LIVE_NOW = BASE_CLOCK + timedelta(minutes=5)


def _episode(
    *,
    mode_id: str,
    scope_zone: str | None,
    activated_by: str = "dean-rivera",
    reason: str = "Fictional serious-event drill",
    activated_at: datetime = BASE_CLOCK,
    ttl_minutes: int = 60,
    persisted: bool = False,
) -> se.SeriousEventEpisode:
    if persisted:
        return se.SeriousEventEpisode._from_persisted(
            tenant_id=TENANT_ID,
            mode_id=mode_id,
            activated_by=activated_by,
            reason=reason,
            scope_zone=scope_zone,
            activated_at=activated_at,
            ttl_minutes=ttl_minutes,
            expires_at=activated_at + timedelta(minutes=ttl_minutes),
        )
    return se.SeriousEventEpisode(
        tenant_id=TENANT_ID,
        mode_id=mode_id,
        activated_by=activated_by,
        reason=reason,
        scope_zone=scope_zone,
        activated_at=activated_at,
        ttl_minutes=ttl_minutes,
        expires_at=activated_at + timedelta(minutes=ttl_minutes),
    )


def _mode_posture(
    *,
    mode_id: str = MODE_NORTH_ID,
    scope_zone: str | None = "zone-north",
) -> SeriousEventModePosture:
    return SeriousEventModePosture(
        mode_id=mode_id,
        activated_by="ops-lead",
        reason="Fictional serious-event drill",
        scope_zone=scope_zone,
        activated_at=BASE_CLOCK,
        ttl_minutes=60,
        expires_at=BASE_CLOCK + timedelta(minutes=60),
    )


class _TxTrackingCursor:
    """Strict psycopg-shaped cursor double enforcing PG transaction rules."""

    def __init__(self, conn: "_TxTrackingConn"):
        self._conn = conn
        self._rows: list[tuple] = []
        self._one = None
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=None):
        compact = " ".join(str(sql).split())
        if self._conn.info.transaction_status in (
            TransactionStatus.INERROR,
            TransactionStatus.UNKNOWN,
            TransactionStatus.ACTIVE,
        ):
            raise AssertionError(
                f"SQL executed on non-IDLE/non-INTRANS connection "
                f"({self._conn.info.transaction_status!r}): {compact}"
            )

        # Simulate PostgreSQL implicit transaction start on autocommit=False.
        if (
            not self._conn.autocommit
            and self._conn.info.transaction_status == TransactionStatus.IDLE
        ):
            self._conn.info.transaction_status = TransactionStatus.INTRANS
            self._conn.implicit_tx_opened = True

        self._conn.sql_log.append((compact, params))

        if compact.upper().startswith("SET TRANSACTION"):
            if self._conn.info.transaction_status != TransactionStatus.INTRANS:
                raise AssertionError(
                    "SET TRANSACTION called outside an active transaction"
                )
            if self._conn.queries_in_tx > 0:
                raise AssertionError(
                    "SET TRANSACTION called after a query already ran in the transaction"
                )
            self._conn.set_tx_statements.append(compact)
            self._one = None
            self._rows = []
            return self

        self._conn.queries_in_tx += 1

        # Reject urn:uuid: just like PostgreSQL uuid_in does!
        self._reject_urn_uuid(params)

        if compact == "SELECT spine.current_tenant()":
            self._one = (self._conn.session_tenant,)
            self._rows = [self._one]
            return self
        if (
            compact.startswith("WITH fence AS")
            and "global_send_freeze" in compact
            and "tenant_send_freeze" in compact
        ):
            self._one = (
                False, False, BASE_CLOCK, None, None, None, None, None, None, None, None, None,
            )
            self._rows = [self._one]
            return self
        if compact.startswith("WITH auth_scopes AS") and "UNION ALL" in compact:
            handle = params["h"]
            zones = self._conn.approver_zones.get(handle, [])
            out: list[tuple] = [
                (0, z, None, None, None, None, None, None, None, None, None, None, None, None, None)
                for z in zones
            ]
            if zones:
                live = [ep for ep in self._conn.episodes if ep.is_live_at(LIVE_NOW)]
                live.sort(
                    key=lambda ep: (ep.scope_zone is not None, ep.scope_zone or "", ep.mode_id)
                )
                for ep in live:
                    out.append(
                        (
                            1,
                            None,
                            ep.tenant_id,
                            ep.mode_id,
                            ep.activated_by,
                            ep.reason,
                            ep.scope_zone,
                            ep.activated_at,
                            ep.ttl_minutes,
                            ep.expires_at,
                            ep.ended_at,
                            ep.ended_reason,
                            ep.ended_by,
                            ep.end_reason_text,
                            ep.supersedes_mode_id,
                        )
                    )
            self._rows = out
            self._one = out[0] if out else None
            return self
        if compact.startswith("WITH card_row AS") and "unserved_json" in compact:
            card_arg = params["c"]
            if card_arg in self._conn.cards:
                overlay, base = self._conn.cards[card_arg]
                self._one = (overlay, base, [], [], [], False, 0)
                self._rows = [self._one]
            else:
                self._one = None
                self._rows = []
            return self
        if "global_send_freeze" in compact and "tenant_send_freeze" in compact:
            self._one = (False, False)
            self._rows = [self._one]
            return self
        if "SELECT last_beat_at FROM spine.tenants" in compact:
            self._one = (BASE_CLOCK,)
            self._rows = [self._one]
            return self
        if "FROM spine.send_freeze_episodes" in compact:
            self._one = None
            self._rows = []
            return self
        if "SELECT r.zone FROM spine.operator_roles r" in compact:
            handle = params["h"]
            zones = self._conn.approver_zones.get(handle, [])
            self._rows = [(z,) for z in zones]
            self._one = self._rows[0] if self._rows else None
            return self
        if "FROM spine.serious_event_modes" in compact:
            live = [ep for ep in self._conn.episodes if ep.is_live_at(LIVE_NOW)]
            live.sort(
                key=lambda ep: (ep.scope_zone is not None, ep.scope_zone or "", ep.mode_id)
            )
            self._rows = [
                (
                    ep.tenant_id,
                    ep.mode_id,
                    ep.activated_by,
                    ep.reason,
                    ep.scope_zone,
                    ep.activated_at,
                    ep.ttl_minutes,
                    ep.expires_at,
                    ep.ended_at,
                    ep.ended_reason,
                    ep.ended_by,
                    ep.end_reason_text,
                    ep.supersedes_mode_id,
                )
                for ep in live
            ]
            self._one = self._rows[0] if self._rows else None
            return self
        if "SELECT overlay, base FROM spine.cards" in compact:
            card_arg = params[1]
            if card_arg in self._conn.cards:
                self._one = self._conn.cards[card_arg]
                self._rows = [self._one]
            else:
                self._one = None
                self._rows = []
            return self
        if "FROM spine.audiences" in compact:
            self._rows = []
            self._one = None
            return self
        if "FROM spine.notices" in compact:
            self._rows = []
            self._one = None
            return self
        if "FROM spine.escalation_tasks" in compact:
            self._rows = []
            self._one = None
            return self
        if "SELECT EXISTS" in compact:
            self._one = (False,)
            self._rows = [self._one]
            return self
        if "SELECT COUNT(*)" in compact and "redirect.contact_attempted" in compact:
            self._one = (0,)
            self._rows = [self._one]
            return self
        raise AssertionError(f"Unexpected SQL in _TxTrackingCursor: {compact}")

    @staticmethod
    def _reject_urn_uuid(params) -> None:
        values = (
            params.values()
            if isinstance(params, dict)
            else (params if isinstance(params, (list, tuple)) else ())
        )
        for v in values:
            if isinstance(v, str) and v.lower().startswith("urn:uuid:"):
                raise ValueError(f"PostgreSQL uuid_in rejects urn:uuid: ({v!r})")

    def fetchone(self):
        return self._one

    def fetchall(self):
        return list(self._rows)


class _TxTrackingConn:
    """State-machine psycopg connection double tracking tx lifecycle."""

    def __init__(
        self,
        *,
        autocommit: bool = False,
        initial_status: TransactionStatus = TransactionStatus.IDLE,
        session_tenant: str | None = TENANT_ID,
        approver_zones: dict[str, list[str | None]] | None = None,
        episodes: list[se.SeriousEventEpisode] | None = None,
        cards: dict[str, tuple[str, str]] | None = None,
    ):
        self.autocommit = autocommit
        self.info = SimpleNamespace(transaction_status=initial_status)
        self.session_tenant = session_tenant
        self.approver_zones = dict(approver_zones or {})
        self.episodes = list(episodes or [])
        self.cards = dict(cards if cards is not None else {CARD_ID: ("none", "active")})
        self.sql_log: list[tuple[str, object]] = []
        self.set_tx_statements: list[str] = []
        self.tx_events: list[str] = []
        self.implicit_tx_opened = False
        self.queries_in_tx = 1 if initial_status == TransactionStatus.INTRANS else 0

    def cursor(self):
        return _TxTrackingCursor(self)

    @contextmanager
    def transaction(self):
        if self.info.transaction_status == TransactionStatus.INTRANS:
            raise AssertionError(
                "Nested conn.transaction() called while already INTRANS"
            )
        if self.info.transaction_status != TransactionStatus.IDLE:
            raise AssertionError(
                f"conn.transaction() called in status {self.info.transaction_status!r}"
            )
        self.info.transaction_status = TransactionStatus.INTRANS
        self.queries_in_tx = 0
        self.tx_events.append("begin")
        try:
            yield
        except BaseException:
            self.tx_events.append("rollback")
            self.info.transaction_status = TransactionStatus.IDLE
            self.queries_in_tx = 0
            raise
        else:
            self.tx_events.append("commit")
            self.info.transaction_status = TransactionStatus.IDLE
            self.queries_in_tx = 0


class Issue3169ReservedZonesCanonicalUuidAndModelInvariantsTests(unittest.TestCase):
    """[P1] #3169: reserved scope exclusion, canonical UUID before SQL, model invariants."""

    # ── (a) RESERVED_SCOPE_ZONES excluded from allowed_zones ─────────────

    def test_3169a_reserved_only_seat_is_not_advertised_as_zone_scoped(self):
        for reserved_zones in (
            ["campus"],
            ["CAMPUS"],
            ["Campus"],
            ["intake.damper"],
            ["INTAKE.DAMPER"],
            ["campus", "intake.damper", "CAMPUS", "Intake.Damper"],
        ):
            with self.subTest(reserved_zones=reserved_zones):
                conn = _TxTrackingConn(
                    autocommit=True,
                    approver_zones={"reserved-only": reserved_zones},
                    episodes=[
                        _episode(mode_id=MODE_CAMPUS_ID, scope_zone=None),
                        _episode(mode_id=MODE_NORTH_ID, scope_zone="zone-north"),
                        _episode(
                            mode_id=MODE_LEGACY_DAMPER_ID,
                            scope_zone="intake.damper",
                            persisted=True,
                        ),
                    ],
                )
                cw, zones = authorized_serious_event_scopes(
                    conn, tenant_id=TENANT_ID, actor_ref="reserved-only",
                )
                self.assertFalse(cw)
                self.assertEqual(zones, frozenset())

                posture = read_serious_event_posture(
                    conn, tenant_id=TENANT_ID, now=LIVE_NOW, actor_ref="reserved-only",
                )
                self.assertEqual(
                    posture.this_seat,
                    SeriousEventSeatScope(
                        posture_scope="none",
                        may_activate_campus_wide=False,
                        allowed_zones=[],
                    ),
                )
                # #3169 + #3463: reserved-only seats never get activatable
                # allowed_zones (posture_scope='none'), but retain live-episode
                # visibility strictly for exact legacy reserved zone grants so
                # stand-down remains reachable (never leaking campus-wide or
                # foreign-zone episodes).
                expected_ids = (
                    [MODE_LEGACY_DAMPER_ID]
                    if "intake.damper" in reserved_zones
                    else []
                )
                self.assertEqual(posture.active, bool(expected_ids))
                self.assertFalse(posture.campus_wide_active)
                self.assertFalse(posture.automation_suspended)
                self.assertEqual([ep.mode_id for ep in posture.episodes], expected_ids)

    def test_3169a_mixed_seat_filters_reserved_zones_and_never_auto_selects_campus(self):
        conn = _TxTrackingConn(
            autocommit=True,
            approver_zones={
                "mixed-lead": ["zone-north", "campus", "CAMPUS", "intake.damper", "bldg-aspen"],
            },
            episodes=[
                _episode(mode_id=MODE_CAMPUS_ID, scope_zone=None),
                _episode(mode_id=MODE_NORTH_ID, scope_zone="zone-north"),
                _episode(mode_id=MODE_SOUTH_ID, scope_zone="zone-south"),
                _episode(
                    mode_id=MODE_LEGACY_DAMPER_ID,
                    scope_zone="intake.damper",
                    persisted=True,
                ),
            ],
        )
        cw, zones = authorized_serious_event_scopes(
            conn, tenant_id=TENANT_ID, actor_ref="mixed-lead",
        )
        self.assertFalse(cw)
        self.assertEqual(zones, frozenset({"bldg-aspen", "zone-north"}))

        posture = read_serious_event_posture(
            conn, tenant_id=TENANT_ID, now=LIVE_NOW, actor_ref="mixed-lead",
        )
        self.assertEqual(
            posture.this_seat,
            SeriousEventSeatScope(
                posture_scope="zone_scoped",
                may_activate_campus_wide=False,
                allowed_zones=["bldg-aspen", "zone-north"],
            ),
        )
        self.assertNotEqual(posture.this_seat.allowed_zones[0].casefold(), "campus")
        # #3169 + #3463: mixed seat sees its activatable zone-north episode AND
        # its exact legacy 'intake.damper' episode for stand-down (never
        # campus-wide or foreign zone-south).
        self.assertEqual(
            {ep.mode_id for ep in posture.episodes},
            {MODE_NORTH_ID, MODE_LEGACY_DAMPER_ID},
        )

    def test_3169a_campus_wide_seat_preserves_legacy_reserved_episode_stand_down_visibility(self):
        conn = _TxTrackingConn(
            autocommit=True,
            approver_zones={"dean-rivera": [None, "campus"]},
            episodes=[
                _episode(
                    mode_id=MODE_LEGACY_DAMPER_ID,
                    scope_zone="intake.damper",
                    persisted=True,
                ),
            ],
        )
        cw, zones = authorized_serious_event_scopes(
            conn, tenant_id=TENANT_ID, actor_ref="dean-rivera",
        )
        self.assertTrue(cw)
        self.assertEqual(zones, frozenset())

        posture = read_serious_event_posture(
            conn, tenant_id=TENANT_ID, now=LIVE_NOW, actor_ref="dean-rivera",
        )
        self.assertEqual(posture.this_seat.posture_scope, "campus_wide")
        self.assertTrue(posture.this_seat.may_activate_campus_wide)
        self.assertEqual(posture.this_seat.allowed_zones, [])
        self.assertTrue(posture.active)
        self.assertFalse(posture.campus_wide_active)
        self.assertEqual([ep.mode_id for ep in posture.episodes], [MODE_LEGACY_DAMPER_ID])

    # ── (b) Strict tenant_id canonicalization BEFORE SQL ─────────────────

    def test_3169b_urn_uuid_and_malformed_tenant_id_rejected_before_sql_never_poisons_intrans(self):
        bad_tenants = (
            f"urn:uuid:{TENANT_ID}",
            f"URN:UUID:{TENANT_ID.upper()}",
            f"{TENANT_ID}\n",
            f" {TENANT_ID}",
            "not-a-uuid",
            "",
            None,
        )
        for bad in bad_tenants:
            with self.subTest(bad=bad):
                conn = _TxTrackingConn(
                    autocommit=False,
                    initial_status=TransactionStatus.INTRANS,
                    approver_zones={"ops-lead": ["zone-north"]},
                )
                with self.assertRaises(ValueError):
                    authorized_serious_event_scopes(
                        conn, tenant_id=bad, actor_ref="ops-lead",  # type: ignore[arg-type]
                    )
                with self.assertRaises(ValueError):
                    read_serious_event_posture(
                        conn, tenant_id=bad, now=LIVE_NOW, actor_ref="ops-lead",  # type: ignore[arg-type]
                    )
                with self.assertRaises(ValueError):
                    read_serious_event_posture(
                        conn, tenant_id=bad, now=LIVE_NOW,  # type: ignore[arg-type]
                    )
                with self.assertRaises(ValueError):
                    read_send_posture(conn, tenant_id=bad)  # type: ignore[arg-type]
                business_sql = [
                    (sql, params)
                    for sql, params in conn.sql_log
                    if sql != "SELECT spine.current_tenant()" or params is not None
                ]
                self.assertEqual(
                    business_sql, [],
                    f"malformed tenant_id={bad!r} must fail BEFORE any domain or parameterized SQL executes",
                )
                self.assertEqual(
                    conn.info.transaction_status, TransactionStatus.INTRANS,
                )

    def test_3169b_valid_non_canonical_uuid_forms_canonicalized_before_sql(self):
        variants = (
            TENANT_ID.upper(),
            TENANT_ID.replace("-", ""),
            f"{{{TENANT_ID.upper()}}}",
            uuid.UUID(TENANT_ID),
        )
        for variant in variants:
            with self.subTest(variant=variant):
                conn = _TxTrackingConn(
                    autocommit=True,
                    approver_zones={"ops-lead": ["zone-north"]},
                    episodes=[_episode(mode_id=MODE_NORTH_ID, scope_zone="zone-north")],
                )
                cw, zones = authorized_serious_event_scopes(
                    conn, tenant_id=variant, actor_ref="ops-lead",  # type: ignore[arg-type]
                )
                self.assertFalse(cw)
                self.assertEqual(zones, frozenset({"zone-north"}))
                role_queries = [
                    params for sql, params in conn.sql_log
                    if "FROM spine.operator_roles" in sql
                ]
                self.assertEqual(len(role_queries), 1)
                self.assertEqual(role_queries[0]["t"], TENANT_ID)

                conn2 = _TxTrackingConn(autocommit=True)
                sp = read_send_posture(conn2, tenant_id=variant)  # type: ignore[arg-type]
                self.assertTrue(sp.sends_open)
                for _sql, params in conn2.sql_log:
                    self.assertEqual(params["t"], TENANT_ID)

                conn3 = _TxTrackingConn(
                    autocommit=True,
                    approver_zones={"ops-lead": ["zone-north"]},
                    episodes=[_episode(mode_id=MODE_NORTH_ID, scope_zone="zone-north")],
                )
                ep_posture = read_serious_event_posture(
                    conn3, tenant_id=variant, now=LIVE_NOW, actor_ref="ops-lead",  # type: ignore[arg-type]
                )
                self.assertTrue(ep_posture.active)

    # ── (c) Pydantic cross-field invariants ──────────────────────────────

    def test_3169c_seat_scope_rejects_contradictory_and_reserved_payloads(self):
        # Lawful payloads pass
        SeriousEventSeatScope(
            posture_scope="campus_wide", may_activate_campus_wide=True, allowed_zones=[],
        )
        SeriousEventSeatScope(
            posture_scope="zone_scoped",
            may_activate_campus_wide=False,
            allowed_zones=["bldg-aspen", "zone-north"],
        )
        SeriousEventSeatScope(
            posture_scope="none", may_activate_campus_wide=False, allowed_zones=[],
        )

        contradictory = [
            ("none_with_campus_wide_flag", dict(posture_scope="none", may_activate_campus_wide=True, allowed_zones=[])),
            ("none_with_zones", dict(posture_scope="none", may_activate_campus_wide=False, allowed_zones=["zone-north"])),
            ("campus_wide_flag_false", dict(posture_scope="campus_wide", may_activate_campus_wide=False, allowed_zones=[])),
            ("campus_wide_with_zones", dict(posture_scope="campus_wide", may_activate_campus_wide=True, allowed_zones=["zone-north"])),
            ("zone_scoped_with_campus_flag", dict(posture_scope="zone_scoped", may_activate_campus_wide=True, allowed_zones=["zone-north"])),
            ("zone_scoped_empty_zones", dict(posture_scope="zone_scoped", may_activate_campus_wide=False, allowed_zones=[])),
            ("zone_scoped_reserved_campus", dict(posture_scope="zone_scoped", may_activate_campus_wide=False, allowed_zones=["campus"])),
            ("zone_scoped_reserved_CAMPUS", dict(posture_scope="zone_scoped", may_activate_campus_wide=False, allowed_zones=["CAMPUS"])),
            ("zone_scoped_reserved_damper", dict(posture_scope="zone_scoped", may_activate_campus_wide=False, allowed_zones=["intake.damper"])),
            ("zone_scoped_duplicate_zone", dict(posture_scope="zone_scoped", may_activate_campus_wide=False, allowed_zones=["zone-north", "zone-north"])),
            ("zone_scoped_empty_string", dict(posture_scope="zone_scoped", may_activate_campus_wide=False, allowed_zones=[""])),
            ("zone_scoped_whitespace", dict(posture_scope="zone_scoped", may_activate_campus_wide=False, allowed_zones=[" zone-north"])),
            ("zone_scoped_bidi", dict(posture_scope="zone_scoped", may_activate_campus_wide=False, allowed_zones=["zone\u202enorth"])),
        ]
        for label, kwargs in contradictory:
            with self.subTest(label=label):
                with self.assertRaises(ValidationError):
                    SeriousEventSeatScope(**kwargs)

    def test_3169c_posture_rejects_contradictory_payloads(self):
        campus_ep = _mode_posture(mode_id=MODE_CAMPUS_ID, scope_zone=None)
        north_ep = _mode_posture(mode_id=MODE_NORTH_ID, scope_zone="zone-north")
        south_ep = _mode_posture(mode_id=MODE_SOUTH_ID, scope_zone="zone-south")
        none_scope = SeriousEventSeatScope(
            posture_scope="none", may_activate_campus_wide=False, allowed_zones=[],
        )
        north_scope = SeriousEventSeatScope(
            posture_scope="zone_scoped",
            may_activate_campus_wide=False,
            allowed_zones=["zone-north"],
        )
        campus_scope = SeriousEventSeatScope(
            posture_scope="campus_wide", may_activate_campus_wide=True, allowed_zones=[],
        )

        # Lawful payloads pass
        SeriousEventPosture(
            active=False, campus_wide_active=False, automation_suspended=False,
            episodes=[], this_seat=none_scope,
        )
        SeriousEventPosture(
            active=True, campus_wide_active=True, automation_suspended=True,
            episodes=[campus_ep, north_ep], this_seat=campus_scope,
        )
        SeriousEventPosture(
            active=True, campus_wide_active=False, automation_suspended=False,
            episodes=[north_ep], this_seat=north_scope,
        )

        contradictory = [
            ("inactive_with_episodes", dict(active=False, campus_wide_active=False, automation_suspended=False, episodes=[north_ep])),
            ("active_without_episodes", dict(active=True, campus_wide_active=False, automation_suspended=False, episodes=[])),
            ("inactive_with_campus_wide_active", dict(active=False, campus_wide_active=True, automation_suspended=True, episodes=[])),
            ("campus_wide_active_without_campus_ep", dict(active=True, campus_wide_active=True, automation_suspended=True, episodes=[north_ep])),
            ("campus_ep_without_campus_wide_active", dict(active=True, campus_wide_active=False, automation_suspended=False, episodes=[campus_ep])),
            ("automation_suspended_mismatch_false", dict(active=True, campus_wide_active=True, automation_suspended=False, episodes=[campus_ep])),
            ("automation_suspended_mismatch_true", dict(active=True, campus_wide_active=False, automation_suspended=True, episodes=[north_ep])),
            ("duplicate_mode_id", dict(active=True, campus_wide_active=False, automation_suspended=False, episodes=[north_ep, _mode_posture(mode_id=MODE_NORTH_ID, scope_zone="zone-north")])),
            ("none_seat_with_episodes", dict(active=True, campus_wide_active=False, automation_suspended=False, episodes=[north_ep], this_seat=none_scope)),
            ("zone_scoped_seat_with_foreign_zone_ep", dict(active=True, campus_wide_active=False, automation_suspended=False, episodes=[south_ep], this_seat=north_scope)),
            ("zone_scoped_seat_with_campus_wide_ep", dict(active=True, campus_wide_active=True, automation_suspended=True, episodes=[campus_ep], this_seat=north_scope)),
        ]
        for label, kwargs in contradictory:
            with self.subTest(label=label):
                with self.assertRaises(ValidationError):
                    SeriousEventPosture(**kwargs)


class Issue3172TransactionHygieneTests(unittest.TestCase):
    """[P2] #3172: REPEATABLE READ READ ONLY snapshot hygiene for posture.py & holds.py."""

    @contextmanager
    def _mock_holds_helpers(self):
        with (
            mock.patch("packages.spine.console.holds.rest_holds", return_value=[]),
            mock.patch("packages.spine.console.holds.holds_rows", return_value=[]),
            mock.patch("packages.spine.console.holds.sms_only", return_value=False),
            mock.patch("packages.spine.console.holds.web_unrendered", return_value=None),
            mock.patch("packages.spine.console.holds.bare_appeal", return_value=False),
            mock.patch("packages.spine.console.holds.waiting_alarm_holds", return_value=False),
            mock.patch("packages.spine.console.holds.active_correction_holds", return_value=[]),
            mock.patch("packages.spine.console.holds.correction_holds", return_value=([], [])),
        ):
            yield

    def test_3172_autocommit_false_idle_wraps_in_repeatable_read_and_returns_idle(self):
        # 1. read_send_posture
        conn = _TxTrackingConn(autocommit=False, initial_status=TransactionStatus.IDLE)
        posture = read_send_posture(conn, tenant_id=TENANT_ID)
        self.assertTrue(posture.sends_open)
        self.assertFalse(conn.implicit_tx_opened)
        self.assertEqual(conn.tx_events, ["begin", "commit"])
        self.assertEqual(
            conn.set_tx_statements,
            ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"],
        )
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # 2. authorized_serious_event_scopes
        conn2 = _TxTrackingConn(
            autocommit=False,
            initial_status=TransactionStatus.IDLE,
            approver_zones={"ops-lead": ["zone-north"]},
        )
        cw, zones = authorized_serious_event_scopes(
            conn2, tenant_id=TENANT_ID, actor_ref="ops-lead",
        )
        self.assertFalse(cw)
        self.assertEqual(zones, frozenset({"zone-north"}))
        self.assertFalse(conn2.implicit_tx_opened)
        self.assertEqual(conn2.tx_events, ["begin", "commit"])
        self.assertEqual(
            conn2.set_tx_statements,
            ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"],
        )
        self.assertEqual(conn2.info.transaction_status, TransactionStatus.IDLE)

        # 3. read_serious_event_posture (outer snapshot; nested authorized_serious_event_scopes joins!)
        conn3 = _TxTrackingConn(
            autocommit=False,
            initial_status=TransactionStatus.IDLE,
            approver_zones={"ops-lead": ["zone-north"]},
            episodes=[_episode(mode_id=MODE_NORTH_ID, scope_zone="zone-north")],
        )
        se_posture = read_serious_event_posture(
            conn3, tenant_id=TENANT_ID, now=LIVE_NOW, actor_ref="ops-lead",
        )
        self.assertTrue(se_posture.active)
        self.assertFalse(conn3.implicit_tx_opened)
        self.assertEqual(conn3.tx_events, ["begin", "commit"])
        self.assertEqual(
            conn3.set_tx_statements,
            ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"],
        )
        self.assertEqual(conn3.info.transaction_status, TransactionStatus.IDLE)

        # 4. read_holds (found card)
        conn4 = _TxTrackingConn(autocommit=False, initial_status=TransactionStatus.IDLE)
        with self._mock_holds_helpers():
            holds = read_holds(conn4, tenant_id=TENANT_ID, card_id=CARD_ID)
        self.assertIsInstance(holds, CardHolds)
        self.assertFalse(conn4.implicit_tx_opened)
        self.assertEqual(conn4.tx_events, ["begin", "commit"])
        self.assertEqual(
            conn4.set_tx_statements,
            ["SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"],
        )
        self.assertEqual(conn4.info.transaction_status, TransactionStatus.IDLE)

    def test_3172_autocommit_false_idle_rolls_back_cleanly_to_idle_on_exceptions(self):
        # 1. read_holds missing card -> LookupError, conn cleanly IDLE!
        conn_miss = _TxTrackingConn(autocommit=False, initial_status=TransactionStatus.IDLE)
        with self.assertRaises(LookupError):
            read_holds(conn_miss, tenant_id=TENANT_ID, card_id=MISSING_CARD_ID)
        self.assertFalse(conn_miss.implicit_tx_opened)
        self.assertEqual(conn_miss.tx_events, ["begin", "rollback"])
        self.assertEqual(conn_miss.info.transaction_status, TransactionStatus.IDLE)

        # 2. read_holds unset session tenant -> ValueError, conn cleanly IDLE!
        conn_unset = _TxTrackingConn(
            autocommit=False, initial_status=TransactionStatus.IDLE, session_tenant=None,
        )
        with self.assertRaises(ValueError):
            read_holds(conn_unset, tenant_id=TENANT_ID, card_id=CARD_ID)
        self.assertFalse(conn_unset.implicit_tx_opened)
        self.assertEqual(conn_unset.tx_events, ["begin", "rollback"])
        self.assertEqual(conn_unset.info.transaction_status, TransactionStatus.IDLE)

        # 3. authorized_serious_event_scopes unset session tenant -> ValueError, conn cleanly IDLE!
        conn_se_unset = _TxTrackingConn(
            autocommit=False, initial_status=TransactionStatus.IDLE, session_tenant=None,
        )
        with self.assertRaises(ValueError):
            authorized_serious_event_scopes(
                conn_se_unset, tenant_id=TENANT_ID, actor_ref="ops-lead",
            )
        self.assertFalse(conn_se_unset.implicit_tx_opened)
        self.assertEqual(conn_se_unset.tx_events, ["begin", "rollback"])
        self.assertEqual(conn_se_unset.info.transaction_status, TransactionStatus.IDLE)

        # 4. read_serious_event_posture unset session tenant -> ValueError, conn cleanly IDLE!
        conn_sep_unset = _TxTrackingConn(
            autocommit=False, initial_status=TransactionStatus.IDLE, session_tenant=None,
        )
        with self.assertRaises(ValueError):
            read_serious_event_posture(
                conn_sep_unset, tenant_id=TENANT_ID, now=LIVE_NOW, actor_ref="ops-lead",
            )
        self.assertFalse(conn_sep_unset.implicit_tx_opened)
        self.assertEqual(conn_sep_unset.tx_events, ["begin", "rollback"])
        self.assertEqual(conn_sep_unset.info.transaction_status, TransactionStatus.IDLE)

    def test_3172_intrans_joins_existing_tx_without_nesting_begin_or_set_tx(self):
        conn = _TxTrackingConn(
            autocommit=False,
            initial_status=TransactionStatus.INTRANS,
            approver_zones={"ops-lead": ["zone-north"]},
            episodes=[_episode(mode_id=MODE_NORTH_ID, scope_zone="zone-north")],
        )
        self.assertTrue(read_send_posture(conn, tenant_id=TENANT_ID).sends_open)
        self.assertEqual(
            authorized_serious_event_scopes(conn, tenant_id=TENANT_ID, actor_ref="ops-lead"),
            (False, frozenset({"zone-north"})),
        )
        self.assertTrue(
            read_serious_event_posture(
                conn, tenant_id=TENANT_ID, now=LIVE_NOW, actor_ref="ops-lead",
            ).active
        )
        with self._mock_holds_helpers():
            self.assertEqual(
                read_holds(conn, tenant_id=TENANT_ID, card_id=CARD_ID).card_id, CARD_ID,
            )
        with self.assertRaises(LookupError):
            read_holds(conn, tenant_id=TENANT_ID, card_id=MISSING_CARD_ID)

        self.assertEqual(conn.tx_events, [])
        self.assertEqual(conn.set_tx_statements, [])
        self.assertEqual(conn.info.transaction_status, TransactionStatus.INTRANS)

    def test_3172_autocommit_true_idle_does_not_open_tx_and_stays_idle(self):
        conn = _TxTrackingConn(
            autocommit=True,
            initial_status=TransactionStatus.IDLE,
            approver_zones={"ops-lead": ["zone-north"]},
            episodes=[_episode(mode_id=MODE_NORTH_ID, scope_zone="zone-north")],
        )
        self.assertTrue(read_send_posture(conn, tenant_id=TENANT_ID).sends_open)
        self.assertEqual(
            authorized_serious_event_scopes(conn, tenant_id=TENANT_ID, actor_ref="ops-lead"),
            (False, frozenset({"zone-north"})),
        )
        self.assertTrue(
            read_serious_event_posture(
                conn, tenant_id=TENANT_ID, now=LIVE_NOW, actor_ref="ops-lead",
            ).active
        )
        with self._mock_holds_helpers():
            self.assertEqual(
                read_holds(conn, tenant_id=TENANT_ID, card_id=CARD_ID).card_id, CARD_ID,
            )
        self.assertEqual(conn.tx_events, [])
        self.assertEqual(conn.set_tx_statements, [])
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_3172_inerror_and_unknown_connections_fail_closed_with_runtime_error(self):
        for bad_status in (
            TransactionStatus.INERROR,
            TransactionStatus.UNKNOWN,
            TransactionStatus.ACTIVE,
        ):
            with self.subTest(bad_status=bad_status):
                conn = _TxTrackingConn(autocommit=False, initial_status=bad_status)
                with self.assertRaises(RuntimeError):
                    read_send_posture(conn, tenant_id=TENANT_ID)
                with self.assertRaises(RuntimeError):
                    authorized_serious_event_scopes(
                        conn, tenant_id=TENANT_ID, actor_ref="ops-lead",
                    )
                with self.assertRaises(RuntimeError):
                    read_serious_event_posture(
                        conn, tenant_id=TENANT_ID, now=LIVE_NOW, actor_ref="ops-lead",
                    )
                with self.assertRaises(RuntimeError):
                    read_holds(conn, tenant_id=TENANT_ID, card_id=CARD_ID)
                self.assertEqual(conn.sql_log, [])


if __name__ == "__main__":
    unittest.main()
