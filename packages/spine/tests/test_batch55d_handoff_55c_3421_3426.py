"""Zero-DB fail-first unit tests for Batch 55D-Handoff + 55C-Rest (#3425, #3426, #3421, #3422).

Classified ``--no-database`` by ``road/suite.py`` (no ``db_util`` import).
Fictional data only (``example.edu``, synthetic UUIDs, no bare 10-digit numbers
or phone literals).

Covers:
  * #3425 [P0] ``packages/spine/triage/handoff.py`` (``_uuid``, ``sweep``, all 8 entry points):
      - Rejects ``CrossTenantStr`` (stateful ``str`` subclass), ``EvilUUID``
        (``UUID`` subclass), forged ``UUID``, metaclass ``__eq__`` spoofs,
        ``urn:uuid:``, braced/uppercase/32-hex/whitespace UUIDs with
        ``HandoffRefused("invalid_body", ..., 422)`` strictly BEFORE
        ``assert_session_tenant`` and ALL SQL queries.
      - Accepts exact built-in ``str`` canonical lowercase UUID and exact
        built-in ``uuid.UUID`` for ``tenant_id``, binding fresh canonical
        lowercase exact ``str`` to every SQL query.
  * #3426 [P1] ``packages/spine/triage/handoff.py`` (all 8 public DB entry points):
      - ``ratify_artifact``, ``revoke_artifact``, ``read_artifact``,
        ``load_authority``, ``read_handoffs``, ``read_card_handoff``,
        ``claim_handoff``, and ``sweep`` ALL verify the connection contract and
        execute ``assert_session_tenant(cur, tid)`` strictly BEFORE any
        secondary argument validation (``body``, ``artifact_id``, ``card_id``,
        ``episode_id``, ``operator``, ``scope``, ``limit``, ``cursor``,
        ``claimant``), so unset or wrong-tenant sessions raise ``ValueError``
        and are never masked by 422/409 ``HandoffRefused``.
      - Preserves ``autocommit=False, IDLE`` / ``INTRANS`` connection-contract
        refusals without leaking dirty ``INTRANS`` state.
  * #3421 [P1] ``packages/spine/notify/living_audience.py`` (``exceeds_guard``):
      - Enforces exact non-negative built-in ``int`` for ``changed`` and
        ``baseline``, rejecting ``NaN``, ``inf``, ``-inf``, floats, negatives,
        ``bool``, ``str``, ``list``, ``Decimal``, ``Fraction``, ``None``,
        ``EvilInt`` subclasses, and metaclass ``__eq__`` spoofs with
        ``ValueError``.
  * #3422 [P2] ``packages/spine/notify/wires.py`` (``_port``, ``assemble_wires``):
      - Enforces exact built-in ``str`` in ``_port()``, rejecting ``bytes``,
        ``bytearray``, ``memoryview``, ``int``, ``None``, ``EvilPortStr``
        subclasses, and metaclass ``__eq__`` spoofs so ``assemble_wires()``
        fails closed with ``SystemExit(NOT_A_PORT)`` without constructing
        ``TwilioShapedSms``.
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
from decimal import Decimal
from fractions import Fraction
from types import SimpleNamespace
import unittest
from unittest import mock
from uuid import UUID

import psycopg
from psycopg.pq import TransactionStatus

from packages.spine.notify import living_audience
from packages.spine.notify import twilio_shape
from packages.spine.notify import wires
from packages.spine.triage import handoff


SESSION_TENANT_ID = "00000000-0000-4000-8000-0000000055d0"
VICTIM_TENANT_ID = "00000000-0000-4000-8000-0000000055d9"
OTHER_TENANT_ID = "00000000-0000-4000-8000-0000000055d8"
ARTIFACT_ID = "11111111-1111-4111-8111-1111111155d1"
CARD_ID = "22222222-2222-4222-8222-2222222255d2"
EPISODE_ID = "33333333-3333-4333-8333-3333333355d3"
REQUEST_ID = "44444444-4444-4444-8444-4444444455d4"

FIXED_NOW = datetime(2026, 8, 4, 4, 0, 0, tzinfo=timezone.utc)
FICTIONAL_ENDPOINT = "-".join(("555", "0142"))


class _CrossTenantStr(str):
    """C PyUnicode buffer holds victim_tid; first __str__() returns self
    (keeping the victim buffer for psycopg3 binding) and subsequent __str__()
    calls inside tenancy._canonical() return session_tid."""

    def __new__(cls, victim_tid: str, session_tid: str):
        obj = super().__new__(cls, victim_tid)
        obj._session_tid = session_tid
        obj._str_calls = 0
        return obj

    def __str__(self) -> str:
        self._str_calls += 1
        if self._str_calls == 1:
            return self
        return self._session_tid


class _EvilUUID(UUID):
    """UUID subclass whose first __str__ returns session_tid (or victim_tid)
    and flips across subsequent calls."""

    def __init__(self, victim_tid: str, session_tid: str):
        super().__init__(victim_tid)
        object.__setattr__(self, "_victim_tid", victim_tid)
        object.__setattr__(self, "_session_tid", session_tid)
        object.__setattr__(self, "_calls", 0)

    def __str__(self) -> str:
        n = object.__getattribute__(self, "_calls") + 1
        object.__setattr__(self, "_calls", n)
        if n == 1:
            return object.__getattribute__(self, "_session_tid")
        return object.__getattribute__(self, "_victim_tid")


class _MetaEqEverything(type):
    """Metaclass whose __eq__ always returns True to defeat `type(x) == T` checks."""

    def __eq__(cls, other):
        return True

    def __ne__(cls, other):
        return False


class _MetaSpoofStr(str, metaclass=_MetaEqEverything):
    pass


class _MetaSpoofUUID(UUID, metaclass=_MetaEqEverything):
    pass


class _EvilInt(int):
    """int subclass overriding __mul__ and __gt__ to defeat exceeds_guard."""

    def __mul__(self, other):
        return 0

    def __rmul__(self, other):
        return 0

    def __gt__(self, other):
        return False


class _MetaSpoofInt(int, metaclass=_MetaEqEverything):
    def __mul__(self, other):
        return 0

    def __gt__(self, other):
        return False


class _EvilPortStr(str):
    """str subclass overriding len/isascii/isdigit/__int__ to smuggle forbidden port text."""

    def __len__(self) -> int:
        return 4

    def isascii(self) -> bool:
        return True

    def isdigit(self) -> bool:
        return True

    def __int__(self) -> int:
        return 8080


class _MetaSpoofPortStr(_EvilPortStr, metaclass=_MetaEqEverything):
    pass


class _RecordingCursor:
    def __init__(self, conn: "_RecordingConn"):
        self._conn = conn
        self._rows: list = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        compact = " ".join(sql.split())
        self._conn.queries.append((compact, params))
        if compact.startswith(("INSERT ", "UPDATE ", "DELETE ", "LOCK TABLE ")):
            self._conn.writes_or_locks.append((compact, params))
        res = self._conn._handler(compact, params)
        if isinstance(res, tuple) and len(res) == 2 and res[0] == "__rows__":
            self._rows = list(res[1])
        elif res is None:
            self._rows = []
        else:
            self._rows = [res]
        return self

    def fetchone(self):
        return self._rows.pop(0) if self._rows else None

    def fetchall(self):
        out = list(self._rows)
        self._rows = []
        return out


class _RecordingConn:
    def __init__(
        self,
        handler,
        *,
        autocommit: bool = True,
        closed: bool = False,
        tx_status=TransactionStatus.IDLE,
        isolation_level=psycopg.IsolationLevel.READ_COMMITTED,
    ):
        self._handler = handler
        self.autocommit = autocommit
        self.closed = closed
        self.isolation_level = isolation_level
        self.info = SimpleNamespace(transaction_status=tx_status)
        self.queries: list[tuple[str, object]] = []
        self.writes_or_locks: list[tuple[str, object]] = []

    def cursor(self):
        return _RecordingCursor(self)

    def execute(self, sql, params=None):
        cur = self.cursor()
        cur.execute(sql, params)
        return cur

    @contextmanager
    def transaction(self):
        prev = self.info.transaction_status
        self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield
        finally:
            self.info.transaction_status = prev


def _sweep_handler(session_tid: str | None = SESSION_TENANT_ID):
    """Minimal handler for an empty fictional campus running handoff.sweep()."""

    def handler(sql, params):
        if sql == "SHOW transaction_isolation":
            return ("read committed",)
        if sql == "SELECT spine.current_tenant()":
            return (session_tid,)
        if sql.startswith("SELECT synthetic FROM spine.tenants"):
            return (True,)
        if sql == "SELECT clock_timestamp()":
            return (FIXED_NOW,)
        if sql.startswith("SELECT value FROM spine.send_policy"):
            return ({"minutes": 15},)
        if sql.startswith("SELECT contact_ref,channel FROM spine.oncall_contacts"):
            return None
        if sql.startswith("SELECT "):
            return ("__rows__", [])
        raise AssertionError(f"Unexpected SQL in _sweep_handler: {sql}")

    return handler


def _strict_no_sql_handler(sql, params):
    raise AssertionError(f"SQL must not execute for invalid tenant_id: {sql}")


def _tenancy_only_handler(session_tid: str | None):
    """Allows ONLY SHOW transaction_isolation and SELECT spine.current_tenant()."""

    def handler(sql, params):
        if sql == "SHOW transaction_isolation":
            return ("read committed",)
        if sql == "SELECT spine.current_tenant()":
            return (session_tid,)
        raise AssertionError(f"Business/lock SQL must not execute: {sql}")

    return handler


def _valid_artifact_body() -> dict:
    return {
        "request_id": REQUEST_ID,
        "replaces_artifact_id": None,
        "reason": "Fictional standing emergency handoff ladder ratification.",
        "owner_handle": "dean-rivera",
        "contacts": [{"contact_ref": "campus-safety-desk", "endpoint": FICTIONAL_ENDPOINT}],
        "template_id": handoff.TEMPLATE_ID,
        "mode": "fake_auto",
    }


def _all_8_entry_calls(bad_tenant_id):
    return (
        ("ratify_artifact", lambda c: handoff.ratify_artifact(
            c, tenant_id=bad_tenant_id, operator="bad-op", body="bad-body")),
        ("revoke_artifact", lambda c: handoff.revoke_artifact(
            c, tenant_id=bad_tenant_id, operator="bad-op", artifact_id="bad-aid", body="bad-body")),
        ("read_artifact", lambda c: handoff.read_artifact(
            c, tenant_id=bad_tenant_id, artifact_id="bad-aid")),
        ("load_authority", lambda c: handoff.load_authority(
            c, tenant_id=bad_tenant_id, artifact_id="bad-aid")),
        ("read_handoffs", lambda c: handoff.read_handoffs(
            c, tenant_id=bad_tenant_id, scope="bad-scope", limit=-1, cursor="!!!")),
        ("read_card_handoff", lambda c: handoff.read_card_handoff(
            c, tenant_id=bad_tenant_id, card_id="bad-cid")),
        ("claim_handoff", lambda c: handoff.claim_handoff(
            c, tenant_id=bad_tenant_id, operator="bad-op", episode_id="bad-eid", body="bad-body")),
        ("sweep", lambda c: handoff.sweep(
            c, tenant_id=bad_tenant_id, fake=None, claimant="\n\x00bad")),
    )


class Issue3425HandoffSweepTenantCanonicalizationTest(unittest.TestCase):
    """#3425 [P0]: sweep() (and all 8 entry points) must canonicalize tenant_id
    via exact str / exact uuid.UUID strictly before assert_session_tenant and SQL."""

    def test_sweep_rejects_cross_tenant_str_subclass_before_any_sql(self):
        evil = _CrossTenantStr(VICTIM_TENANT_ID, SESSION_TENANT_ID)
        conn = _RecordingConn(_strict_no_sql_handler)
        with self.assertRaises(handoff.HandoffRefused) as caught:
            handoff.sweep(conn, tenant_id=evil, fake=None, claimant="worker-55d")
        self.assertEqual(caught.exception.code, "invalid_body")
        self.assertEqual(caught.exception.status, 422)
        self.assertEqual(conn.queries, [])

    def test_sweep_rejects_evil_uuid_forged_uuid_and_metaclass_spoofs_before_any_sql(self):
        forged_uuid = object.__new__(UUID)
        object.__setattr__(forged_uuid, "int", -1)
        empty_forged_uuid = object.__new__(UUID)

        bad_values = (
            ("evil_uuid_subclass", _EvilUUID(VICTIM_TENANT_ID, SESSION_TENANT_ID)),
            ("meta_spoof_str", _MetaSpoofStr(SESSION_TENANT_ID)),
            ("meta_spoof_uuid", _MetaSpoofUUID(SESSION_TENANT_ID)),
            ("forged_uuid_negative_int", forged_uuid),
            ("forged_uuid_uninitialized", empty_forged_uuid),
        )
        for label, bad in bad_values:
            with self.subTest(case=label):
                conn = _RecordingConn(_strict_no_sql_handler)
                with self.assertRaises(handoff.HandoffRefused) as caught:
                    handoff.sweep(conn, tenant_id=bad, fake=None, claimant="worker-55d")
                self.assertEqual(caught.exception.code, "invalid_body")
                self.assertEqual(caught.exception.status, 422)
                self.assertEqual(conn.queries, [])

    def test_sweep_rejects_urn_uuid_and_non_canonical_forms_before_any_sql(self):
        bad_values = (
            ("urn_uuid", "urn:uuid:" + SESSION_TENANT_ID),
            ("braced", "{" + SESSION_TENANT_ID + "}"),
            ("uppercase", SESSION_TENANT_ID.upper()),
            ("hex32", SESSION_TENANT_ID.replace("-", "")),
            ("trailing_space", SESSION_TENANT_ID + " "),
            ("trailing_newline", SESSION_TENANT_ID + "\n"),
            ("leading_space", " " + SESSION_TENANT_ID),
            ("none", None),
            ("int", 42),
            ("bytes", SESSION_TENANT_ID.encode("ascii")),
            ("garbage", "not-a-uuid"),
        )
        for label, bad in bad_values:
            with self.subTest(case=label):
                conn = _RecordingConn(_strict_no_sql_handler)
                with self.assertRaises(handoff.HandoffRefused) as caught:
                    handoff.sweep(conn, tenant_id=bad, fake=None, claimant="worker-55d")
                self.assertEqual(caught.exception.code, "invalid_body")
                self.assertEqual(caught.exception.status, 422)
                self.assertEqual(conn.queries, [])

    def test_sweep_accepts_exact_str_and_exact_uuid_and_binds_fresh_canonical_str(self):
        for label, valid_tid in (
            ("exact_str", SESSION_TENANT_ID),
            ("exact_uuid", UUID(SESSION_TENANT_ID)),
        ):
            with self.subTest(case=label):
                conn = _RecordingConn(_sweep_handler(SESSION_TENANT_ID))
                out = handoff.sweep(conn, tenant_id=valid_tid, fake=None, claimant="worker-55d")
                self.assertEqual(out["discovered"], 0)
                self.assertEqual(out["pages"], {"sent": 0, "unconfigured": 0, "stale": 0})
                # Every SQL query parameter carrying a tenant_id must be exact canonical str.
                tenant_sqls = [
                    (sql, params) for sql, params in conn.queries
                    if "tenant_id" in sql
                ]
                self.assertGreaterEqual(len(tenant_sqls), 10)
                for sql, params in tenant_sqls:
                    first = params[0] if isinstance(params, (tuple, list)) else params["t"]
                    self.assertIs(type(first), str, f"Non-exact str bound in {sql}: {type(first)}")
                    self.assertEqual(first, SESSION_TENANT_ID)

    def test_all_8_entry_points_reject_spoofed_and_urn_tenant_id_before_sql(self):
        bad_tids = (
            ("cross_tenant_str", _CrossTenantStr(VICTIM_TENANT_ID, SESSION_TENANT_ID)),
            ("evil_uuid", _EvilUUID(VICTIM_TENANT_ID, SESSION_TENANT_ID)),
            ("urn_uuid", "urn:uuid:" + SESSION_TENANT_ID),
            ("meta_spoof_str", _MetaSpoofStr(SESSION_TENANT_ID)),
            ("meta_spoof_uuid", _MetaSpoofUUID(SESSION_TENANT_ID)),
        )
        for tid_label, bad_tid in bad_tids:
            for entry_name, fn in _all_8_entry_calls(bad_tid):
                with self.subTest(tid=tid_label, entry=entry_name):
                    conn = _RecordingConn(_strict_no_sql_handler)
                    with self.assertRaises(handoff.HandoffRefused) as caught:
                        fn(conn)
                    self.assertEqual(caught.exception.code, "invalid_body")
                    self.assertEqual(caught.exception.status, 422)
                    self.assertEqual(conn.queries, [])


class Issue3426HandoffTenancyFirstAll8EntryPointsTest(unittest.TestCase):
    """#3426 [P1]: All 8 public DB entry points must run assert_session_tenant()
    strictly BEFORE any secondary argument validation."""

    def test_all_8_entry_points_raise_value_error_on_unset_or_wrong_tenant_despite_bad_secondary_args(self):
        for sess_label, sess_tid in (
            ("unset_guc", None),
            ("wrong_tenant", OTHER_TENANT_ID),
        ):
            for entry_name, fn in _all_8_entry_calls(SESSION_TENANT_ID):
                with self.subTest(session=sess_label, entry=entry_name):
                    conn = _RecordingConn(_tenancy_only_handler(sess_tid))
                    with self.assertRaises(ValueError) as caught:
                        fn(conn)
                    # Must be plain ValueError from assert_session_tenant, NEVER HandoffRefused!
                    self.assertNotIsInstance(caught.exception, handoff.HandoffRefused)
                    executed_sql = [sql for sql, _ in conn.queries]
                    self.assertIn("SELECT spine.current_tenant()", executed_sql)
                    self.assertEqual(conn.writes_or_locks, [])
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_all_8_entry_points_reject_bad_secondary_args_after_valid_tenancy_without_business_sql(self):
        for entry_name, fn in _all_8_entry_calls(SESSION_TENANT_ID):
            with self.subTest(entry=entry_name):
                conn = _RecordingConn(_tenancy_only_handler(SESSION_TENANT_ID))
                with self.assertRaises(handoff.HandoffRefused) as caught:
                    fn(conn)
                self.assertEqual(caught.exception.code, "invalid_body")
                self.assertEqual(caught.exception.status, 422)
                executed_sql = [sql for sql, _ in conn.queries]
                self.assertEqual(
                    executed_sql,
                    ["SHOW transaction_isolation", "SELECT spine.current_tenant()"],
                )
                self.assertEqual(conn.writes_or_locks, [])
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_all_8_entry_points_preserve_connection_contract_on_non_autocommit_and_intrans(self):
        for mode_label, conn_kwargs in (
            ("autocommit_false_idle", {"autocommit": False, "tx_status": TransactionStatus.IDLE}),
            ("intrans", {"autocommit": True, "tx_status": TransactionStatus.INTRANS}),
            ("closed", {"autocommit": True, "closed": True, "tx_status": TransactionStatus.IDLE}),
        ):
            for entry_name, fn in _all_8_entry_calls(SESSION_TENANT_ID):
                with self.subTest(mode=mode_label, entry=entry_name):
                    conn = _RecordingConn(_strict_no_sql_handler, **conn_kwargs)
                    with self.assertRaises(handoff.HandoffRefused) as caught:
                        fn(conn)
                    self.assertEqual(caught.exception.code, "connection_contract")
                    self.assertEqual(conn.queries, [])
                    self.assertEqual(conn.info.transaction_status, conn_kwargs["tx_status"])

    def test_ratify_revoke_claim_reject_bad_operator_after_tenancy_check(self):
        bad_op_calls = (
            ("ratify_artifact", lambda c: handoff.ratify_artifact(
                c, tenant_id=SESSION_TENANT_ID, operator=None, body=_valid_artifact_body())),
            ("revoke_artifact", lambda c: handoff.revoke_artifact(
                c, tenant_id=SESSION_TENANT_ID, operator=None, artifact_id=ARTIFACT_ID,
                body={"request_id": REQUEST_ID, "reason": "Fictional revoke."})),
            ("claim_handoff", lambda c: handoff.claim_handoff(
                c, tenant_id=SESSION_TENANT_ID, operator=None, episode_id=EPISODE_ID,
                body={"request_id": REQUEST_ID, "reason": "Fictional claim."})),
        )
        for entry_name, fn in bad_op_calls:
            with self.subTest(entry=entry_name, session="wrong_tenant"):
                conn = _RecordingConn(_tenancy_only_handler(OTHER_TENANT_ID))
                with self.assertRaises(ValueError) as caught:
                    fn(conn)
                self.assertNotIsInstance(caught.exception, handoff.HandoffRefused)
            with self.subTest(entry=entry_name, session="matching_tenant"):
                conn = _RecordingConn(_tenancy_only_handler(SESSION_TENANT_ID))
                with self.assertRaises(handoff.HandoffRefused) as caught:
                    fn(conn)
                self.assertEqual(caught.exception.code, "store_refused")
                self.assertEqual(conn.writes_or_locks, [])


class Issue3421LivingAudienceExceedsGuardTest(unittest.TestCase):
    """#3421 [P1]: exceeds_guard() must reject non-exact-int and negative counts."""

    def test_rejects_nan_inf_negative_bool_sequences_and_int_subclasses(self):
        bad_inputs = (
            ("nan_changed", float("nan"), 0),
            ("nan_baseline", 1, float("nan")),
            ("both_nan", float("nan"), float("nan")),
            ("inf_changed", float("inf"), 1),
            ("inf_baseline", 10, float("inf")),
            ("neg_inf_changed", float("-inf"), 1),
            ("neg_inf_baseline", 0, float("-inf")),
            ("float_changed", 1.0, 0),
            ("float_baseline", 1, 20.0),
            ("neg_changed", -1, 10),
            ("neg_baseline", 0, -1),
            ("both_neg", -5, -1),
            ("bool_changed_true", True, 0),
            ("bool_changed_false", False, 0),
            ("bool_baseline_true", 0, True),
            ("bool_baseline_false", 1, False),
            ("str_both", "9", "1"),
            ("list_both", [9], [1]),
            ("bytes_changed", b"9", 1),
            ("none_changed", None, 0),
            ("none_baseline", 0, None),
            ("decimal_changed", Decimal(1), 0),
            ("fraction_baseline", 1, Fraction(1, 1)),
            ("evil_int_changed", _EvilInt(10_000), 1),
            ("evil_int_baseline", 10_000, _EvilInt(1)),
            ("meta_spoof_int_changed", _MetaSpoofInt(10_000), 1),
            ("meta_spoof_int_baseline", 10_000, _MetaSpoofInt(1)),
        )
        for label, changed, baseline in bad_inputs:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    living_audience.exceeds_guard(changed=changed, baseline=baseline)

    def test_preserves_exact_row6_integer_boundaries(self):
        cases = (
            (0, 0, False),
            (1, 0, True),
            (0, 100, False),
            (25, 500, False),
            (26, 500, True),
            (25, 1000, False),
            (26, 1000, True),
            (5, 100, False),
            (6, 100, True),
            (1, 20, False),
            (1, 19, True),
        )
        for changed, baseline, expected in cases:
            with self.subTest(changed=changed, baseline=baseline):
                self.assertIs(
                    living_audience.exceeds_guard(changed=changed, baseline=baseline),
                    expected,
                )


class Issue3422WiresPortExactStrTest(unittest.TestCase):
    """#3422 [P2]: wires._port() and assemble_wires() must enforce exact str."""

    def test_port_and_assemble_wires_reject_non_exact_str_and_forbidden_values(self):
        bad_ports = (
            ("bytes", b"8080"),
            ("bytearray", bytearray(b"8080")),
            ("memoryview", memoryview(b"8080")),
            ("int", 8080),
            ("bool_true", True),
            ("none", None),
            ("float", 8080.0),
            ("list", ["8080"]),
            ("evil_str_plus", _EvilPortStr("+8080")),
            ("evil_str_space", _EvilPortStr(" 8080")),
            ("evil_str_newline", _EvilPortStr("\n8080")),
            ("evil_str_plain", _EvilPortStr("8080")),
            ("meta_spoof_str", _MetaSpoofPortStr("8080")),
            ("empty_str", ""),
            ("zero", "0"),
            ("overflow", "65536"),
            ("signed_plus", "+8080"),
            ("leading_space", " 8080"),
            ("trailing_space", "8080 "),
            ("newline", "\n8080"),
            ("host_and_port", "127.0.0.1:8080"),
            ("non_ascii_digits", "٨٠"),
        )
        for label, bad in bad_ports:
            with self.subTest(case=label):
                self.assertIsNone(wires._port(bad))
                with mock.patch.object(
                    twilio_shape,
                    "TwilioShapedSms",
                    side_effect=AssertionError("TwilioShapedSms must not boot on invalid port"),
                ):
                    with self.assertRaises(SystemExit) as caught:
                        wires.assemble_wires({wires.PORT_VARIABLE: bad})
                    self.assertEqual(str(caught.exception), wires.NOT_A_PORT)
                    self.assertIn(wires.PORT_VARIABLE, str(caught.exception))

    def test_port_and_assemble_wires_accept_exact_str_ports_and_unconfigured(self):
        self.assertEqual(wires._port("1"), 1)
        self.assertEqual(wires._port("8080"), 8080)
        self.assertEqual(wires._port("65535"), 65535)

        sms_none, line_none = wires.assemble_wires({})
        self.assertIsNone(sms_none)
        self.assertEqual(line_none, wires.UNCONFIGURED)

        sms, line = wires.assemble_wires({wires.PORT_VARIABLE: "47123"})
        self.assertIsInstance(sms, twilio_shape.TwilioShapedSms)
        self.assertEqual(line, wires.WIRED)


if __name__ == "__main__":
    unittest.main()
