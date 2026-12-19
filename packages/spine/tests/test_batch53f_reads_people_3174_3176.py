"""Zero-DB offline witnesses for Batch 53F (#3174, #3175, #3176).

Classified ``--no-database`` by ``road/suite.py`` (imports no ``db_util``).

Covers:
  1. #3174 (console readers: ``notice_read``, ``dispatch_read``,
     ``disposition_read``, ``escalation_read``, ``quarantine_read``):
       - ``read_notices`` enforces ``assert_session_tenant`` BEFORE ``card_id``
         validation (closes pre-tenancy validation inversion).
       - ``read_notices`` strictly validates ``card_id`` via
         ``reasons.require_canonical_uuid`` (refusing ``urn:uuid:``, misplaced
         hyphens, whitespace/Unicode-padded strings, arbitrary objects) and
         raises ``LookupError("card_not_found")`` with zero raw ``card_id``
         reflection on both invalid-UUID and empty-row misses.
       - All 5 readers reject ``urn:uuid:<session_tenant>`` cleanly with
         ``ValueError`` before executing domain SQL (preventing PG ``22P02``)
         and pass canonical lowercase hyphenated ``tenant_id`` to every SQL
         statement and helper call.
  2. #3175 (``criteria/people.py``):
       - Strict UUID canonicalization of ``tenant_id`` and ``card_id`` via
         ``reasons.require_canonical_uuid`` across ``assert_active_card``,
         ``resolve_people``, ``union_declared_dependencies``, and
         ``seal_assessment`` — closing the guard-vs-INSERT ``.strip()``
         split-brain and ``urn:uuid:`` PG ``22P02`` misblame/tx poisoning.
       - Zero reflection of rejected PII/free-prose (``_assert_no_free_prose``),
         raw ``card_id`` (``assert_active_card``), or raw ``criteria_version``
         (``seal_assessment``) in exception messages.
  3. #3176 (``console/quarantine_read.py::_row``):
       - Strict closed-allowlist filtering for ``source`` (``INTAKE_SOURCE``
         only), ``claimed_channel`` (``damper.ALLOWED_CHANNELS``), and
         ``claimed_tier`` (``damper._ALLOWED_TIERS``), mapping unrecognised or
         poisoned values to ``None``.
       - Strict gating of ``claimed_channel``, ``claimed_tier``, and
         ``claimed_lane`` (and ``priority_of`` invocation) on
         ``source == INTAKE_SOURCE``, so fold-shaped event rows never leak
         payload fields or trigger ``priority_of``.

Fictional data only (example.edu, dialable fictional numbers).
"""
from __future__ import annotations

import contextlib
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.console import (  # noqa: E402
    dispatch_read,
    disposition_read,
    escalation_read,
    notice_read,
    quarantine_read,
)
from packages.spine.criteria import people  # noqa: E402
from packages.spine.criteria.expand import Expansion, Reached  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.reasons import require_canonical_uuid  # noqa: E402

T_HEX = "0000abcd-0000-4000-8000-000000003174"
T_OTHER = "0000dcba-0000-4000-8000-000000003174"
CARD_HEX = "1111abcd-2222-4333-8444-555555553174"
ABSENT_CARD = "9999abcd-2222-4333-8444-555555553174"
NOTICE_HEX = "aaaaabcd-0000-4000-8000-000000003174"
SNAP_HEX = "bbbbabcd-0000-4000-8000-000000003174"
NOW = datetime(2026, 12, 15, 15, 0, tzinfo=timezone.utc)
W0 = NOW - timedelta(hours=2)
W1 = NOW + timedelta(hours=2)
FRESH = timedelta(hours=24)


class _StrictUuidCursor:
    """In-memory cursor that mimics PostgreSQL ``uuid_in`` strictness
    (rejecting ``urn:uuid:`` and padded strings) and records every SQL call."""

    def __init__(self, conn: "_StrictUuidConn"):
        self._conn = conn
        self._rows: list[tuple] = []
        self.description: list[SimpleNamespace] = []

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def _assert_pg_uuid(self, val):
        if not isinstance(val, str):
            raise AssertionError(f"PG uuid param expected str, got {type(val).__name__}")
        if val.lower().startswith("urn:uuid:") or val != val.strip():
            raise RuntimeError(f"simulated PG 22P02 InvalidTextRepresentation for {val!r}")
        uuid.UUID(val)

    def execute(self, sql: str, params=None):
        q = " ".join(str(sql).split())
        self._conn.calls.append((q, params))
        self._rows = []
        self.description = []

        if q == "SELECT spine.current_tenant()":
            self._rows = [(self._conn.session_tenant,)]
            return
        if q.startswith("SET TRANSACTION ISOLATION LEVEL"):
            return

        # Enforce PostgreSQL uuid_in strictness on tenant_id / card_id params
        if isinstance(params, dict):
            if "t" in params:
                self._assert_pg_uuid(params["t"])
            if "c" in params:
                self._assert_pg_uuid(params["c"])
        elif isinstance(params, (tuple, list)) and params:
            # First param on tenant-scoped queries is tenant_id
            if "WHERE tenant_id" in q or "WHERE m.tenant_id" in q or "WHERE n.tenant_id" in q or "INSERT INTO spine." in q:
                self._assert_pg_uuid(params[0])
            if "AND card_id = %s" in q or "INSERT INTO spine.impact_snapshots" in q or "INSERT INTO spine.event_staging" in q:
                self._assert_pg_uuid(params[1])

        handler = self._conn.handler
        if handler is not None:
            desc, rows = handler(q, params)
            self.description = [SimpleNamespace(name=c) for c in desc]
            self._rows = list(rows)

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _StrictUuidConn:
    def __init__(self, *, session_tenant: str | None, handler=None):
        self.session_tenant = session_tenant
        self.handler = handler
        self.calls: list[tuple[str, object]] = []

    def cursor(self):
        return _StrictUuidCursor(self)

    @contextlib.contextmanager
    def transaction(self):
        yield


def _notice_hit_handler(q: str, params):
    if q.startswith("SELECT n.notice_id, n.state, n.owner_ref"):
        cols = [
            "notice_id", "state", "owner_ref", "urgency",
            "harm_correction", "expiry", "correction_event_id",
            "instruction", "approver_ref", "reason", "approved_at",
            "artifact", "corrected_literal", "corrected_at",
            "card_base", "card_protect", "audience_status",
            "verified_harm_correction", "outbox_state",
            "aggregate_cap_hold_raw",
        ]
        if params["c"] == CARD_HEX:
            return cols, [(
                NOTICE_HEX, "approved", "ops-lead", "urgent",
                False, None, None, None,
                "dean-rivera", "fictional approval", NOW,
                {"rendered_body": "Fictional signed notice body."},
                None, None,
                "active", "protect_in_progress", "unserved",
                False, None, None,
            )]
        return cols, []
    if q.startswith("SELECT d.notice_id, d.channel, d.state"):
        return ("notice_id", "channel", "state", "detail", "n"), []
    if q.startswith("SELECT snapshot_id, recipient_count FROM spine.impact_snapshots"):
        return ("snapshot_id", "recipient_count"), [(SNAP_HEX, 3)]
    return (), []


class _FakeUuidCarrier:
    """Arbitrary non-str object whose ``__str__`` returns a real card UUID."""

    def __init__(self, val: str):
        self._val = val

    def __str__(self) -> str:
        return self._val


class _EvilStr(str):
    """str subclass used to verify exact-type checks in quarantine_read."""


class _TenantSwapStr(str):
    """Malicious str subclass that passes `assert_session_tenant` as T_HEX
    (via `str(value)` returning plain T_HEX) but swaps to T_OTHER inside
    `uuid.UUID(value)` when `uuid.UUID.__init__` calls `hex.replace('urn:', '')`."""

    def __str__(self) -> str:
        return str.__str__(self)

    def replace(self, old, new, count=-1):
        if old == "urn:" and new == "":
            return T_OTHER
        return super().replace(old, new, count)


class _EvilUUID(uuid.UUID):
    """Malicious uuid.UUID subclass whose `__str__` returns poisoned non-UUID text."""

    def __init__(self, hex_val: str, spoofed: str = "alice@example.edu\x1b[31m"):
        super().__init__(hex_val)
        object.__setattr__(self, "_spoofed", spoofed)

    def __str__(self) -> str:
        return self._spoofed


class _FlippingUUID(uuid.UUID):
    """Malicious uuid.UUID subclass whose first `__str__` returns the real UUID
    (passing `assert_session_tenant`) and subsequent `__str__` calls return
    poisoned non-UUID text (testing that `require_canonical_uuid` rejects
    `uuid.UUID` subclasses before SQL with zero reflection)."""

    def __init__(self, hex_val: str, spoofed: str = "alice@example.edu\x1b[31m"):
        super().__init__(hex_val)
        object.__setattr__(self, "_real", super().__str__())
        object.__setattr__(self, "_spoofed", spoofed)
        object.__setattr__(self, "_calls", 0)

    def __str__(self) -> str:
        n = self._calls
        object.__setattr__(self, "_calls", n + 1)
        return self._real if n == 0 else self._spoofed


# ── Issue #3174: Console read tenancy, UUID canonicalization, no reflection ────
class Issue3174ConsoleReadersTest(unittest.TestCase):
    def test_read_notices_checks_tenancy_before_card_id_validation(self):
        poison = "alice@example.edu\x1b[31m"
        for session_t, expected_phrase in (
            (None, "app.tenant_id"),
            (T_OTHER, "different campus"),
        ):
            for bad_card in ("not-a-uuid", f"urn:uuid:{CARD_HEX}", "", poison):
                with self.subTest(session=session_t, card=bad_card):
                    conn = _StrictUuidConn(
                        session_tenant=session_t, handler=_notice_hit_handler
                    )
                    with self.assertRaises(ValueError) as caught:
                        notice_read.read_notices(
                            conn, tenant_id=T_HEX, card_id=bad_card
                        )
                    self.assertIn(expected_phrase, str(caught.exception))
                    self.assertEqual(
                        [q for q, _ in conn.calls],
                        ["SELECT spine.current_tenant()"],
                        "no domain query may run after tenancy fails",
                    )

    def test_read_notices_refuses_permissive_uuid_aliasing_and_never_reflects_card_id(self):
        misplaced_hyphens = "1111-1111abcd2222-4333-8444-555555553174"[:36]
        # Build a misplaced-hyphen variant with exact 32 hex chars of CARD_HEX:
        hex32 = CARD_HEX.replace("-", "")
        misplaced_hyphens = f"{hex32[:4]}-{hex32[4:12]}-{hex32[12:16]}-{hex32[16:20]}-{hex32[20:]}"
        # Sanity check: Python's uuid.UUID accepts misplaced hyphens while PG rejects them.
        self.assertEqual(str(uuid.UUID(misplaced_hyphens)), CARD_HEX)

        poison_pii = "reporter-alice@example.edu\x1b[31m"
        bad_inputs = [
            f"urn:uuid:{CARD_HEX}",
            misplaced_hyphens,
            f" {CARD_HEX} ",
            f"\n{CARD_HEX}",
            f"\u00a0{CARD_HEX}",
            f"\u3000{CARD_HEX}",
            _FakeUuidCarrier(CARD_HEX),
            poison_pii,
            "not-a-uuid",
        ]
        for bad_card in bad_inputs:
            with self.subTest(bad_card=repr(bad_card)):
                conn = _StrictUuidConn(
                    session_tenant=T_HEX, handler=_notice_hit_handler
                )
                with self.assertRaises(LookupError) as caught:
                    notice_read.read_notices(
                        conn, tenant_id=T_HEX, card_id=bad_card
                    )
                self.assertEqual(caught.exception.args, ("card_not_found",))
                self.assertNotIn(str(bad_card), str(caught.exception))
                # No domain SQL ran for invalid UUID shapes.
                self.assertEqual(
                    [q for q, _ in conn.calls],
                    ["SELECT spine.current_tenant()"],
                )

        # Valid absent UUID: queries DB, raises LookupError("card_not_found")
        # without reflecting ABSENT_CARD.
        conn_miss = _StrictUuidConn(
            session_tenant=T_HEX, handler=_notice_hit_handler
        )
        with self.assertRaises(LookupError) as caught_miss:
            notice_read.read_notices(
                conn_miss, tenant_id=T_HEX, card_id=ABSENT_CARD
            )
        self.assertEqual(caught_miss.exception.args, ("card_not_found",))
        self.assertNotIn(ABSENT_CARD, str(caught_miss.exception))

    def test_read_notices_accepts_canonical_pg_uuid_forms(self):
        for form in (
            CARD_HEX.upper(),
            CARD_HEX.replace("-", ""),
            f"{{{CARD_HEX.upper()}}}",
            uuid.UUID(CARD_HEX),
        ):
            with self.subTest(card_form=repr(form)):
                conn = _StrictUuidConn(
                    session_tenant=T_HEX, handler=_notice_hit_handler
                )
                out = notice_read.read_notices(
                    conn, tenant_id=T_HEX.upper(), card_id=form
                )
                self.assertEqual(out.card_id, CARD_HEX)
                self.assertEqual(len(out.notices), 1)
                # Every domain SQL call received canonical lowercase UUIDs.
                for q, params in conn.calls:
                    if q == "SELECT spine.current_tenant()":
                        continue
                    if isinstance(params, dict):
                        self.assertEqual(params["t"], T_HEX)
                        self.assertEqual(params["c"], CARD_HEX)
                    elif isinstance(params, tuple):
                        self.assertEqual(params[0], T_HEX)
                        self.assertEqual(params[1], CARD_HEX)

    def test_all_five_readers_reject_urn_tenant_id_before_sql(self):
        urn_tenant = f"urn:uuid:{T_HEX}"

        def _invoke_all(conn, tid):
            return [
                ("notice_read", lambda: notice_read.read_notices(conn, tenant_id=tid, card_id=CARD_HEX)),
                ("dispatch_read", lambda: dispatch_read.open_dispatch(conn, tenant_id=tid)),
                ("disposition_read", lambda: disposition_read.read_disposition_facts(conn, tenant_id=tid, card_id=CARD_HEX)),
                ("escalation_read", lambda: escalation_read.read_escalations(conn, tenant_id=tid)),
                ("quarantine_read", lambda: quarantine_read.read_quarantine(conn, tenant_id=tid)),
            ]

        for name, _ in _invoke_all(None, urn_tenant):
            conn = _StrictUuidConn(session_tenant=T_HEX, handler=_notice_hit_handler)
            call = dict(_invoke_all(conn, urn_tenant))[name]
            with self.subTest(reader=name):
                with self.assertRaises(ValueError) as caught:
                    call()
                self.assertNotIn(urn_tenant, str(caught.exception))
                domain_sql = [
                    q for q, _ in conn.calls
                    if q != "SELECT spine.current_tenant()"
                    and not q.startswith("SET TRANSACTION ISOLATION LEVEL")
                ]
                self.assertEqual(
                    domain_sql,
                    [],
                    f"{name} executed domain SQL with raw urn:uuid tenant_id",
                )

    def test_all_five_readers_canonicalize_pg_tenant_id_for_sql(self):
        upper_t = T_HEX.upper()
        braced_t = f"{{{T_HEX.upper()}}}"

        for tid_in in (upper_t, braced_t):
            # dispatch_read
            conn_d = _StrictUuidConn(session_tenant=T_HEX)
            dispatch_read.open_dispatch(conn_d, tenant_id=tid_in)
            for q, params in conn_d.calls:
                if isinstance(params, dict):
                    self.assertEqual(params["t"], T_HEX)

            # escalation_read
            conn_e = _StrictUuidConn(session_tenant=T_HEX)
            escalation_read.read_escalations(conn_e, tenant_id=tid_in)
            for q, params in conn_e.calls:
                if isinstance(params, dict):
                    self.assertEqual(params["t"], T_HEX)

            # quarantine_read
            conn_q = _StrictUuidConn(session_tenant=T_HEX)
            quarantine_read.read_quarantine(conn_q, tenant_id=tid_in)
            for q, params in conn_q.calls:
                if isinstance(params, dict):
                    self.assertEqual(params["t"], T_HEX)

            # disposition_read
            def _disp_handler(q, params):
                if q.startswith("SELECT base FROM spine.cards"):
                    return ("base",), [("active",)]
                return (), []

            conn_disp = _StrictUuidConn(session_tenant=T_HEX, handler=_disp_handler)
            fake_holds = mock.MagicMock()
            fake_holds.card_id = CARD_HEX
            with mock.patch.object(
                disposition_read, "read_holds", return_value=fake_holds
            ) as mock_holds, mock.patch.object(
                disposition_read, "DispositionFacts", side_effect=lambda **kw: kw
            ):
                disposition_read.read_disposition_facts(
                    conn_disp, tenant_id=tid_in, card_id=CARD_HEX
                )
            self.assertEqual(mock_holds.call_args.kwargs["tenant_id"], T_HEX)
            for q, params in conn_disp.calls:
                if isinstance(params, tuple):
                    self.assertEqual(params[0], T_HEX)


# ── Issue #3175: criteria/people.py strict UUID & zero reflection ────────────
class Issue3175CriteriaPeopleTest(unittest.TestCase):
    def _expansion(self):
        step = Reached(
            node="space-a",
            depth=1,
            path=(("space-a", "contains", "space-a"),),
            under_doubt=False,
        )
        return Expansion(
            reached=(step,),
            release_id="meridian-ridge-graph/v1",
            ontology_release="synthetic-campus-ontology/v0",
            rules_applied=(("contains", "fwd"),),
            thresholds={
                "depth_bound": 3,
                "doubt_expansion": {"doubt": False, "relations": None},
            },
            truncated_at_depth=False,
            unfollowed=(),
            unknown_seeds=(),
            included_without_named_relation=(),
        )

    def _active_card_handler(self, q: str, params):
        if q.startswith("SELECT base FROM spine.cards"):
            if params[1] == CARD_HEX:
                return ("base",), [("active",)]
            if params[1] == ABSENT_CARD:
                return ("base",), []
            return ("base",), [("resolved",)]
        if q.startswith("SELECT pg_get_constraintdef"):
            return ("def",), [("CHECK ((relation = ANY (ARRAY['residence'::text])))",)]
        if q.startswith("SELECT min(mirrored_at)"):
            return ("min",), [(NOW,)]
        if q.startswith("INSERT INTO spine.impact_snapshots"):
            return ("snapshot_id",), [(SNAP_HEX,)]
        return (), []

    def test_assert_active_card_rejects_padded_and_urn_ids_before_sql_without_reflection(self):
        poison = "alice@example.edu\x1b[31m"
        for bad_card in (
            f" {CARD_HEX} ",
            f"\u00a0{CARD_HEX}",
            f"\u3000{CARD_HEX}",
            f"\n{CARD_HEX}",
            f"urn:uuid:{CARD_HEX}",
            poison,
            _FakeUuidCarrier(CARD_HEX),
        ):
            with self.subTest(card_id=repr(bad_card)):
                conn = _StrictUuidConn(
                    session_tenant=T_HEX, handler=self._active_card_handler
                )
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError) as caught:
                        people.assert_active_card(cur, T_HEX, bad_card)
                self.assertNotIn(str(bad_card), str(caught.exception))
                self.assertEqual(conn.calls, [], "must fail before any SQL")

        # Uncanonicalized tenant_id must blame tenant_id (never card_id) before SQL.
        urn_t = f"urn:uuid:{T_HEX}"
        conn_t = _StrictUuidConn(
            session_tenant=T_HEX, handler=self._active_card_handler
        )
        with conn_t.cursor() as cur:
            with self.assertRaises(ValueError) as caught_t:
                people.assert_active_card(cur, urn_t, CARD_HEX)
        self.assertIn("tenant_id", str(caught_t.exception))
        self.assertNotIn(CARD_HEX, str(caught_t.exception))
        self.assertNotIn(urn_t, str(caught_t.exception))
        self.assertEqual(conn_t.calls, [], "must fail before any SQL")

        # Missing card and terminal card must not reflect card_id.
        conn_miss = _StrictUuidConn(
            session_tenant=T_HEX, handler=self._active_card_handler
        )
        with conn_miss.cursor() as cur:
            with self.assertRaises(ValueError) as caught_miss:
                people.assert_active_card(cur, T_HEX, ABSENT_CARD)
        self.assertNotIn(ABSENT_CARD, str(caught_miss.exception))

        terminal_card = "2222abcd-2222-4333-8444-555555553174"
        conn_term = _StrictUuidConn(
            session_tenant=T_HEX, handler=self._active_card_handler
        )
        with conn_term.cursor() as cur:
            with self.assertRaises(ValueError) as caught_term:
                people.assert_active_card(cur, T_HEX, terminal_card)
        self.assertNotIn(terminal_card, str(caught_term.exception))

    def test_resolve_people_checks_tenancy_first_and_canonicalizes_ids(self):
        exp = self._expansion()
        # Unset session + empty card_id must fail on tenancy first.
        conn_unset = _StrictUuidConn(
            session_tenant=None, handler=self._active_card_handler
        )
        with conn_unset.cursor() as cur:
            with self.assertRaises(ValueError) as caught:
                people.resolve_people(
                    cur,
                    tenant_id=T_HEX,
                    card_id="",
                    expansion=exp,
                    window_start=W0,
                    window_end=W1,
                    now=NOW,
                    freshness_threshold=FRESH,
                )
        self.assertIn("app.tenant_id", str(caught.exception))

        # urn:uuid tenant_id matching session must fail with ValueError before card SQL.
        conn_urn = _StrictUuidConn(
            session_tenant=T_HEX, handler=self._active_card_handler
        )
        with conn_urn.cursor() as cur:
            with self.assertRaises(ValueError) as caught_urn:
                people.resolve_people(
                    cur,
                    tenant_id=f"urn:uuid:{T_HEX}",
                    card_id=CARD_HEX,
                    expansion=exp,
                    window_start=W0,
                    window_end=W1,
                    now=NOW,
                    freshness_threshold=FRESH,
                )
        self.assertIn("tenant_id", str(caught_urn.exception))
        self.assertNotIn(CARD_HEX, str(caught_urn.exception))
        self.assertEqual(
            [q for q, _ in conn_urn.calls], ["SELECT spine.current_tenant()"]
        )

        # Padded card_id must fail before card lookup (no .strip() split-brain).
        for padded in (f" {CARD_HEX} ", f"\u00a0{CARD_HEX}", f"\u3000{CARD_HEX}"):
            conn_pad = _StrictUuidConn(
                session_tenant=T_HEX, handler=self._active_card_handler
            )
            with conn_pad.cursor() as cur:
                with self.assertRaises(ValueError) as caught_pad:
                    people.resolve_people(
                        cur,
                        tenant_id=T_HEX,
                        card_id=padded,
                        expansion=exp,
                        window_start=W0,
                        window_end=W1,
                        now=NOW,
                        freshness_threshold=FRESH,
                    )
            self.assertNotIn(padded, str(caught_pad.exception))
            self.assertEqual(
                [q for q, _ in conn_pad.calls], ["SELECT spine.current_tenant()"]
            )

        # Uppercase / braced PG forms canonicalize onto Audience and every SQL call.
        conn_ok = _StrictUuidConn(
            session_tenant=T_HEX, handler=self._active_card_handler
        )
        with conn_ok.cursor() as cur:
            aud = people.resolve_people(
                cur,
                tenant_id=f"{{{T_HEX.upper()}}}",
                card_id=CARD_HEX.upper(),
                expansion=exp,
                window_start=W0,
                window_end=W1,
                now=NOW,
                freshness_threshold=FRESH,
            )
        self.assertEqual(aud.tenant_id, T_HEX)
        self.assertEqual(aud.card_id, CARD_HEX)
        for q, params in conn_ok.calls:
            if isinstance(params, tuple) and params and "tenant_id" in q:
                self.assertEqual(params[0], T_HEX)

    def test_union_declared_dependencies_rejects_urn_tenant_and_padded_card(self):
        exp = self._expansion()
        aud = people.Audience(
            recipients=(),
            tenant_id=T_HEX,
            card_id=CARD_HEX,
            release_id=exp.release_id,
            ontology_release=exp.ontology_release,
            rules_applied=exp.rules_applied,
            thresholds=dict(exp.thresholds),
        )
        conn_urn = _StrictUuidConn(
            session_tenant=T_HEX, handler=self._active_card_handler
        )
        with conn_urn.cursor() as cur:
            with self.assertRaises(ValueError) as caught:
                people.union_declared_dependencies(
                    cur,
                    tenant_id=f"urn:uuid:{T_HEX}",
                    card_id=CARD_HEX,
                    expansion=exp,
                    audience=aud,
                    ontology_release=exp.ontology_release,
                )
        self.assertIn("tenant_id", str(caught.exception))
        self.assertEqual(
            [q for q, _ in conn_urn.calls], ["SELECT spine.current_tenant()"]
        )

        conn_pad = _StrictUuidConn(
            session_tenant=T_HEX, handler=self._active_card_handler
        )
        with conn_pad.cursor() as cur:
            with self.assertRaises(ValueError) as caught_pad:
                people.union_declared_dependencies(
                    cur,
                    tenant_id=T_HEX,
                    card_id=f"\u00a0{CARD_HEX}",
                    expansion=exp,
                    audience=aud,
                    ontology_release=exp.ontology_release,
                )
        self.assertNotIn(CARD_HEX, str(caught_pad.exception))
        self.assertEqual(
            [q for q, _ in conn_pad.calls], ["SELECT spine.current_tenant()"]
        )

    def test_seal_assessment_canonicalizes_ids_and_suppresses_pii_reflection(self):
        recip = people.Recipient(
            member_ref="member-1",
            entity_ref="space-a",
            entity_path=(("space-a", "contains", "space-a"),),
            relation="residence",
            source="sis.housing",
            as_of=NOW,
            membership_ref="00000000-0000-4000-8000-000000000099",
        )
        base_aud = people.dedupe(
            people.Audience(
                recipients=(recip,),
                tenant_id=T_HEX,
                card_id=CARD_HEX,
                release_id="meridian-ridge-graph/v1",
                ontology_release="synthetic-campus-ontology/v0",
                rules_applied=(("contains", "fwd"),),
                thresholds={
                    "depth_bound": 3,
                    "doubt_expansion": {"doubt": False, "relations": None},
                },
            )
        )
        reg = {
            "doubt_expansion_ceiling": people.NO_DOUBT_EXPANSION_CEILING,
            "magnitude_seeds": people.NO_MAGNITUDE_SEEDS,
        }

        # 1. Free-prose PII in threshold value must not be reflected in ValueError.
        pii_prose = "Reach alice-student@example.edu in West Dorm 4B"
        conn_noop = _StrictUuidConn(
            session_tenant=T_HEX, handler=self._active_card_handler
        )
        with self.assertRaises(ValueError) as caught_prose:
            people.seal_assessment(
                conn_noop,
                audience=base_aud,
                criteria_version="criteria/v1",
                registry_thresholds={
                    "doubt_expansion_ceiling": people.NO_DOUBT_EXPANSION_CEILING,
                    "magnitude_seeds": {"note": pii_prose},
                },
            )
        self.assertIn("magnitude_seeds.note", str(caught_prose.exception))
        self.assertIn("free text", str(caught_prose.exception))
        self.assertNotIn("alice-student@example.edu", str(caught_prose.exception))
        self.assertNotIn("West Dorm", str(caught_prose.exception))

        # 2. Rejected criteria_version must not be reflected in ValueError.
        bad_ver = "bad version alice-student@example.edu\x1b[31m"
        with self.assertRaises(ValueError) as caught_ver:
            people.seal_assessment(
                conn_noop,
                audience=base_aud,
                criteria_version=bad_ver,
                registry_thresholds=reg,
            )
        self.assertNotIn("alice-student@example.edu", str(caught_ver.exception))
        self.assertNotIn("\x1b", str(caught_ver.exception))

        # 3. Padded card_id / urn:uuid tenant_id on hand-built Audience must fail
        #    before INSERT (zero PG 22P02 / zero split-brain).
        from dataclasses import replace

        for mutated, expected in (
            (replace(base_aud, card_id=f"\u00a0{CARD_HEX}"), "card_id"),
            (replace(base_aud, card_id=f" {CARD_HEX} "), "card_id"),
            (replace(base_aud, card_id=f"urn:uuid:{CARD_HEX}"), "card_id"),
            (replace(base_aud, tenant_id=f"urn:uuid:{T_HEX}"), "tenant_id"),
        ):
            with self.subTest(tenant_id=mutated.tenant_id, card_id=mutated.card_id):
                conn_bad = _StrictUuidConn(
                    session_tenant=T_HEX, handler=self._active_card_handler
                )
                with self.assertRaises(ValueError) as caught_mut:
                    people.seal_assessment(
                        conn_bad,
                        audience=mutated,
                        criteria_version="criteria/v1",
                        registry_thresholds=reg,
                    )
                self.assertIn(expected, str(caught_mut.exception))
                self.assertNotIn(CARD_HEX, str(caught_mut.exception))
                self.assertEqual(
                    [q for q, _ in conn_bad.calls],
                    ["SELECT spine.current_tenant()"],
                )

        # 4. Uppercase / braced PG forms canonicalize cleanly into both INSERTs.
        conn_ok = _StrictUuidConn(
            session_tenant=T_HEX, handler=self._active_card_handler
        )
        sid = people.seal_assessment(
            conn_ok,
            audience=replace(
                base_aud,
                tenant_id=T_HEX.upper(),
                card_id=f"{{{CARD_HEX.upper()}}}",
            ),
            criteria_version="criteria/v1",
            registry_thresholds=reg,
        )
        self.assertEqual(sid, SNAP_HEX)
        inserts = [
            (q, p) for q, p in conn_ok.calls if q.startswith("INSERT INTO spine.")
        ]
        self.assertEqual(len(inserts), 2)
        for _, p in inserts:
            self.assertEqual(p[0], T_HEX)
            self.assertEqual(p[1], CARD_HEX)


# ── Issue #3176: quarantine_read._row allowlist & intake-source gate ─────────
class Issue3176QuarantineReadRowTest(unittest.TestCase):
    def test_poisoned_channel_tier_and_source_are_dropped_never_reflected(self):
        poison_values = [
            "alice@example.edu",
            "+12015550199",
            "\x1b[31mINJECTED\x1b[0m",
            "\u202eSPOOFED",
            "carrier_pigeon",
            _EvilStr("member_sms"),
        ]
        for poison in poison_values:
            with self.subTest(poison=repr(poison)):
                row = quarantine_read._row(
                    "q-1",
                    "queue row names no usable source_channel",
                    NOW,
                    {
                        "source": damper.INTAKE_SOURCE,
                        "payload": {
                            "source_channel": poison,
                            "verification_tier": poison,
                            "content_text": "SOS",
                        },
                    },
                )
                self.assertEqual(row.source, damper.INTAKE_SOURCE)
                self.assertTrue(row.readmittable)
                self.assertIsNone(row.claimed_channel)
                self.assertIsNone(row.claimed_tier)
                # Bare SOS is only tripwire on member_sms; poisoned channel maps to None -> normal.
                self.assertEqual(row.claimed_lane, "normal")
                blob = row.model_dump_json()
                self.assertNotIn("alice@example.edu", blob)
                self.assertNotIn("+12015550199", blob)
                self.assertNotIn("\x1b", blob)
                self.assertNotIn("\u202e", blob)
                self.assertNotIn("carrier_pigeon", blob)

        # Poisoned or unknown `source` itself must map to None and readmittable=False.
        for bad_source in (
            "alice@example.edu",
            "\x1b[31mspoof",
            "spine.other_source",
            _EvilStr(damper.INTAKE_SOURCE),
        ):
            with self.subTest(source=repr(bad_source)):
                with mock.patch.object(
                    quarantine_read, "priority_of", wraps=damper.priority_of
                ) as spy:
                    row = quarantine_read._row(
                        "q-2",
                        "unfoldable staging row: ValueError",
                        NOW,
                        {
                            "source": bad_source,
                            "payload": {
                                "source_channel": "member_sms",
                                "verification_tier": "unverified",
                                "content_text": "There is smoke in the east stairwell.",
                            },
                        },
                    )
                self.assertIsNone(row.source)
                self.assertFalse(row.readmittable)
                self.assertIsNone(row.claimed_channel)
                self.assertIsNone(row.claimed_tier)
                self.assertIsNone(row.claimed_lane)
                spy.assert_not_called()

    def test_fold_shaped_event_row_never_extracts_claims_or_runs_priority_of(self):
        with mock.patch.object(
            quarantine_read, "priority_of", wraps=damper.priority_of
        ) as spy:
            row = quarantine_read._row(
                "q-fold",
                "unfoldable staging row: DataError",
                NOW,
                {
                    "staging_id": "00000000-0000-4000-8000-000000000001",
                    "card_id": None,
                    "literal": "report.received",
                    "payload": {
                        "source_channel": "member_sms",
                        "verification_tier": "unverified",
                        "content_text": "There is smoke in the east stairwell.",
                    },
                },
            )
        self.assertIsNone(row.source)
        self.assertFalse(row.readmittable)
        self.assertIsNone(row.claimed_channel)
        self.assertIsNone(row.claimed_tier)
        self.assertIsNone(row.claimed_lane)
        spy.assert_not_called()

    def test_ratified_channels_and_tiers_surface_for_intake_rows(self):
        for ch in sorted(damper.ALLOWED_CHANNELS):
            for tier in sorted(damper._ALLOWED_TIERS):
                with self.subTest(channel=ch, tier=tier):
                    row = quarantine_read._row(
                        "q-ok",
                        "undrainable intake_overflow row: ValueError",
                        NOW,
                        {
                            "source": damper.INTAKE_SOURCE,
                            "payload": {
                                "source_channel": ch,
                                "verification_tier": tier,
                                "content_text": "There is smoke in the east stairwell.",
                            },
                        },
                    )
                    self.assertEqual(row.source, damper.INTAKE_SOURCE)
                    self.assertTrue(row.readmittable)
                    self.assertEqual(row.claimed_channel, ch)
                    self.assertEqual(row.claimed_tier, tier)
                    self.assertEqual(row.claimed_lane, "tripwire_lexicon")


class AttackerRound1BlockingCuresTest(unittest.TestCase):
    """Red-first witnesses for pre-open Local Attacker blocking findings 1 & 2
    and the half-declaration key reflection advisory."""

    def test_require_canonical_uuid_rejects_str_and_uuid_subclasses(self):
        swap = _TenantSwapStr(T_HEX)
        evil_uuid = _EvilUUID(T_HEX)
        evil_card = _EvilUUID(CARD_HEX, spoofed=f"urn:uuid:{CARD_HEX}")

        for bad in (swap, evil_uuid, evil_card, _EvilStr(T_HEX)):
            with self.subTest(bad_type=type(bad).__name__):
                with self.assertRaises(ValueError):
                    require_canonical_uuid(bad, field="id")

        # Positive controls: exact str and exact uuid.UUID still pass.
        self.assertEqual(require_canonical_uuid(T_HEX.upper(), field="id"), T_HEX)
        self.assertEqual(require_canonical_uuid(uuid.UUID(T_HEX), field="id"), T_HEX)

    def test_all_five_readers_reject_tenant_swap_str_and_evil_uuid_subclasses(self):
        swap = _TenantSwapStr(T_HEX)
        evil_t = _EvilUUID(T_HEX)
        evil_c = _EvilUUID(CARD_HEX)

        # Across all 5 readers: str subclass overriding .replace must NEVER
        # reach SQL with T_OTHER, and uuid.UUID subclass overriding __str__
        # (even one that passes assert_session_tenant on its first __str__)
        # must NEVER reach SQL with poisoned text.
        for make_bad_t in (
            lambda: _TenantSwapStr(T_HEX),
            lambda: _EvilUUID(T_HEX),
            lambda: _FlippingUUID(T_HEX),
        ):
            for name, invoke in (
                ("notice_read", lambda c, t: notice_read.read_notices(c, tenant_id=t, card_id=CARD_HEX)),
                ("dispatch_read", lambda c, t: dispatch_read.open_dispatch(c, tenant_id=t)),
                ("disposition_read", lambda c, t: disposition_read.read_disposition_facts(c, tenant_id=t, card_id=CARD_HEX)),
                ("escalation_read", lambda c, t: escalation_read.read_escalations(c, tenant_id=t)),
                ("quarantine_read", lambda c, t: quarantine_read.read_quarantine(c, tenant_id=t)),
            ):
                bad_t = make_bad_t()
                with self.subTest(reader=name, tenant_cls=type(bad_t).__name__):
                    conn = _StrictUuidConn(
                        session_tenant=T_HEX, handler=_notice_hit_handler
                    )
                    with self.assertRaises(ValueError) as caught_t:
                        invoke(conn, bad_t)
                    if isinstance(bad_t, _FlippingUUID):
                        self.assertNotIn("alice@example.edu", str(caught_t.exception))
                    domain_sql = [
                        q for q, _ in conn.calls
                        if q != "SELECT spine.current_tenant()"
                        and not q.startswith("SET TRANSACTION ISOLATION LEVEL")
                    ]
                    self.assertEqual(domain_sql, [])

        # Card UUID subclass on notice_read and disposition_read -> LookupError("card_not_found")
        for reader_name, fn in (
            ("notice_read", lambda c: notice_read.read_notices(c, tenant_id=T_HEX, card_id=evil_c)),
            ("disposition_read", lambda c: disposition_read.read_disposition_facts(c, tenant_id=T_HEX, card_id=evil_c)),
        ):
            with self.subTest(reader=reader_name, card_cls="_EvilUUID"):
                conn = _StrictUuidConn(
                    session_tenant=T_HEX, handler=_notice_hit_handler
                )
                with self.assertRaises(LookupError) as caught:
                    fn(conn)
                self.assertEqual(caught.exception.args, ("card_not_found",))
                self.assertNotIn("alice@example.edu", str(caught.exception))

    def test_criteria_people_rejects_tenant_swap_str_and_evil_uuid_subclasses(self):
        swap = _TenantSwapStr(T_HEX)
        evil_t = _EvilUUID(T_HEX)
        evil_c = _EvilUUID(CARD_HEX)
        exp = Issue3175CriteriaPeopleTest()._expansion()
        handler = Issue3175CriteriaPeopleTest()._active_card_handler

        for make_t, make_c in (
            (lambda: _TenantSwapStr(T_HEX), lambda: CARD_HEX),
            (lambda: _FlippingUUID(T_HEX), lambda: CARD_HEX),
            (lambda: T_HEX, lambda: _EvilUUID(CARD_HEX)),
            (lambda: T_HEX, lambda: _EvilStr(CARD_HEX)),
        ):
            bad_t, bad_c = make_t(), make_c()
            with self.subTest(t=type(bad_t).__name__, c=type(bad_c).__name__):
                conn = _StrictUuidConn(session_tenant=T_HEX, handler=handler)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError) as caught:
                        people.assert_active_card(cur, bad_t, bad_c)
                self.assertNotIn("alice@example.edu", str(caught.exception))
                self.assertEqual(conn.calls, [])

                bad_t2, bad_c2 = make_t(), make_c()
                conn_r = _StrictUuidConn(session_tenant=T_HEX, handler=handler)
                with conn_r.cursor() as cur:
                    with self.assertRaises(ValueError) as caught_r:
                        people.resolve_people(
                            cur,
                            tenant_id=bad_t2,
                            card_id=bad_c2,
                            expansion=exp,
                            window_start=W0,
                            window_end=W1,
                            now=NOW,
                            freshness_threshold=FRESH,
                        )
                self.assertNotIn("alice@example.edu", str(caught_r.exception))
                self.assertEqual(
                    [q for q, _ in conn_r.calls],
                    ["SELECT spine.current_tenant()"],
                )

        # Half-declaration threshold error must not reflect extra PII dict keys.
        with self.assertRaises(ValueError) as caught_half:
            people._assert_lawful_threshold(
                "odd",
                {"ratified_value": "AB1234", "alice-key@example.edu": "x"},
            )
        self.assertNotIn("alice-key@example.edu", str(caught_half.exception))

    def test_disposition_read_validates_card_id_strictly_and_never_reflects_card_id(self):
        hex32 = CARD_HEX.replace("-", "")
        misplaced = f"{hex32[:4]}-{hex32[4:12]}-{hex32[12:16]}-{hex32[16:20]}-{hex32[20:]}"
        poison = "alice@example.edu\x1b[31m"

        for bad_card in (
            f"urn:uuid:{CARD_HEX}",
            misplaced,
            f" {CARD_HEX} ",
            f"\u00a0{CARD_HEX}",
            poison,
            _FakeUuidCarrier(CARD_HEX),
            _EvilUUID(CARD_HEX),
        ):
            with self.subTest(bad_card=repr(bad_card)):
                conn = _StrictUuidConn(session_tenant=T_HEX)
                with mock.patch.object(
                    disposition_read, "read_holds"
                ) as mock_holds:
                    with self.assertRaises(LookupError) as caught:
                        disposition_read.read_disposition_facts(
                            conn, tenant_id=T_HEX, card_id=bad_card
                        )
                self.assertEqual(caught.exception.args, ("card_not_found",))
                self.assertNotIn(str(bad_card), str(caught.exception))
                mock_holds.assert_not_called()

        # Absent valid UUID: read_holds raises LookupError(ABSENT_CARD);
        # read_disposition_facts translates it to LookupError("card_not_found")
        # with zero raw card_id reflection.
        conn_miss = _StrictUuidConn(session_tenant=T_HEX)
        with mock.patch.object(
            disposition_read,
            "read_holds",
            side_effect=LookupError(ABSENT_CARD),
        ) as mock_holds:
            with self.assertRaises(LookupError) as caught_miss:
                disposition_read.read_disposition_facts(
                    conn_miss, tenant_id=T_HEX, card_id=ABSENT_CARD.upper()
                )
        self.assertEqual(mock_holds.call_args.kwargs["card_id"], ABSENT_CARD)
        self.assertEqual(caught_miss.exception.args, ("card_not_found",))
        self.assertNotIn(ABSENT_CARD, str(caught_miss.exception))


if __name__ == "__main__":
    unittest.main()
