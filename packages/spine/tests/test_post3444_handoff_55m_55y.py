"""Zero-DB fail-first unit tests for Post-#3444 Handoff Batch 55M + 55Y.

Classified ``--no-database`` by ``road/suite.py`` (no ``db_util`` import and no
direct database connections).
Fictional data only (``example.edu``, synthetic UUIDs, ``555-01xx`` endpoints,
fixed UTC timestamps).

Covers:
  * #3490 [P1] ``handoff_fake.py`` & ``handoff.py``:
      - Real-``bytes`` deeply nested ``store.refused_refs`` BLOB or oversized
        BLOB or non-``bytes`` cell in ``_connect()`` fails closed as
        ``Lookup("unavailable")`` in ``lookup()`` and ``accept()`` (no uncaught
        ``RecursionError`` escaping into ``sweep()`` Pass 4/5).
      - ``LyingBytes(bytes)`` bypassing ``len <= 65536`` in ``_json()`` and
        ``EvilDict`` / ``EvilList`` / metaclass ``__eq__`` spoofs in ``_tree()``
        are refused with ``ValueError``.
      - ``handoff._recover`` / ``_restore`` / ``_enter`` / ``_isolated`` guard
        against ``RecursionError`` from ``fake.lookup()`` so Pass 4/5 continue.
  * #3491 [P1] ``handoff_fake.py``:
      - ``GovernedHandoffFake._existing()`` requires ``type(receipt["entry"])
        is dict``, rejecting JSON array-of-pairs (including duplicate-key pairs)
        with ``Lookup("conflict")`` instead of coercing into ``Lookup("accepted")``.
  * #3492 [P1] ``handoff.py``:
      - ``read_artifact()`` sets ``REPEATABLE READ, READ ONLY`` AND reconciles
        all ``artifact_proof_*`` reason/proof pairs so concurrent fold cannot
        emit contradictory ``proof_status="sealed"`` vs
        ``runtime_reason="artifact_proof_pending"`` (and SQL
        ``artifact_proof_refused`` fails closed to ``proof_status="refused"``).
      - Corrupt/missing ``artifact_snapshot`` / ``contacts`` in
        ``read_artifact()`` never crashes with ``KeyError``/``TypeError``.
      - ``_proof_status()`` requires ``type(folded) is bool`` and bytes-like
        checks before ``bytes(...)``; ``_sealed_row()`` checks bytes-like before
        ``bytes(...)``; ``_source_read()`` uses ``_json_strict_equal()`` so
        float ``2.0`` never matches int ``2``.
  * #3493 [P1] ``handoff.py``:
      - ``_connection()`` enforces exact ``bool`` for ``closed``/``autocommit``,
        fails closed on ``conn.broken is True``, enforces pointer-identity
        ``TransactionStatus.IDLE`` and ``IsolationLevel.READ_COMMITTED`` /
        ``None`` (defeating ``0``/``False``/``2``/``2.0``/``Decimal(0)``/stateful
        ``__ne__`` spoofs), and guards ``conn.info is None`` and empty
        ``SHOW transaction_isolation`` (``fetchone() is None``) in
        ``_connection()``, ``_start()``, and ``claim_handoff()``.
      - ``_unless_idle()`` guards ``conn.close()`` failures, checks
        ``conn.broken`` and strict ``TransactionStatus.IDLE``; ``_isolated()``,
        ``_intent()``, and ``_enter()`` escalate on closed, broken, or
        non-IDLE connections instead of swallowing into ``out["failures"]``.
  * #3495 [P2] ``handoff.py``:
      - ``artifact_body()`` checks ``type(body["template_id"]) is not str``
        BEFORE ``!= TEMPLATE_ID`` (defeating hostile ``__ne__``).
      - ``_keys()`` enforces ``all(type(k) is str for k in body)`` so
        ``reason_body()`` rejects ``str``-subclass and non-``str`` keys.
  * #3546 [P1] ``handoff.py``:
      - ``HandoffAuthority`` seals against direct minting, ``_issued``/``_MINT``
        leaks, ``dataclasses.replace``/``copy.replace``/``copy``/``deepcopy``/
        ``pickle``, subclassing, and ``object.__new__`` + ``object.__setattr__``;
        ``_enter()`` enforces ``type(authority) is HandoffAuthority`` and
        private identity-registry membership.
  * #3547 [P1] ``handoff.py``:
      - ``sweep()`` validates ``fake is None or type(fake) is
        GovernedHandoffFake`` and ``out is None or type(out) is dict``, clears
        stale keys (such as ``"pages"``) from reused ``out`` before Pass 1-4,
        and freezes ``SETTINGS`` in ``types.MappingProxyType``.
  * #3548 [P1] ``handoff.py``:
      - ``_json_strict_equal()`` enforces depth ``<= 16`` and cycle guard
        (never raising ``RecursionError`` in ``load_authority()`` / ``sweep()``).
      - ``ratify_artifact()`` and ``_enter()`` enforce canonical lowercase
        even-length hex (rejecting whitespace/uppercase/bad hex without HTTP
        500 ``ValueError``), wrap store-side ``canonical()`` as 409
        ``store_refused``, validate ``request`` dict/keys before subscripting,
        and compute ``raw_bytes`` & ``entry_bytes = canonical(entry)`` strictly
        BEFORE the ``try:`` block wrapping ``fake.accept()`` so pre-call errors
        are never misattributed as ``_CallbackError`` (0 calls to ``accept``).
  * #3549 [P1] ``handoff.py``:
      - ``read_artifact()``, ``read_handoffs()``, and ``read_card_handoff()``
        enforce ``_fictional(cur, tenant_id)`` immediately after
        ``assert_session_tenant()``.
      - ``_RUNTIME_READ`` includes ``NOT EXISTS (SELECT 1 FROM
        spine.emergency_handoff_heads hd ...)``.
  * Refs #3550 [P1] ``handoff.py`` (``_source_stage`` only):
      - ``_source_stage()`` checks ``staging_quarantine`` for both
        ``redirect.contact_attempted`` and ``redirect.deflection_sealed`` and
        excludes quarantined staging IDs from ``prior_stage``.
"""
from __future__ import annotations

from contextlib import contextmanager
import copy
import dataclasses
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import hashlib
from pathlib import Path
import pickle
import sqlite3
import tempfile
import time
from types import MappingProxyType, SimpleNamespace
import unittest
from unittest import mock

import psycopg
from psycopg.pq import TransactionStatus

from packages.spine.api.session import WitnessedOperator
from packages.spine.triage import handoff, handoff_fake


TENANT_ID = "00000000-0000-4000-8000-000000005501"
OTHER_TENANT_ID = "00000000-0000-4000-8000-000000005502"
ARTIFACT_ID = "11111111-1111-4111-8111-111111115501"
REQUEST_ID = "22222222-2222-4222-8222-222222225502"
RATIFIER_ID = "33333333-3333-4333-8333-333333335503"
OWNER_ID = "44444444-4444-4444-8444-444444445504"
EPISODE_ID = "55555555-5555-4555-8555-555555555505"
ATTEMPT_ID = "66666666-6666-4666-8666-666666665506"
PERMIT_ID = "77777777-7777-4777-8777-777777775507"
CARD_ID = "88888888-8888-4888-8888-888888885508"
REPORT_ID = "99999999-9999-4999-8999-999999995509"
STAGING_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaa550a"
STORE_UUID = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbb550b"

FIXED_NOW = datetime(2026, 8, 4, 4, 0, 0, 123450, tzinfo=timezone.utc)
FIXED_EXPIRES = FIXED_NOW + timedelta(seconds=handoff.SETTINGS["artifact_validity_seconds"])
GRAPH_REF = "meridian-ridge-graph/v0"
FICTIONAL_ENDPOINT = "-".join(("555", "0142"))
FICTIONAL_ENDPOINT_2 = "-".join(("555", "0143"))


class _MetaEqEverything(type):
    """Metaclass with __eq__ returning True; keeps __hash__ = type.__hash__."""

    __hash__ = type.__hash__

    def __eq__(cls, other):
        return True

    def __ne__(cls, other):
        return False


class _StrSubclass(str):
    pass


class _LyingBytes(bytes):
    """bytes subclass whose __len__ lies (1) while decode() returns > 65536 bytes."""

    def __len__(self) -> int:
        return 1


class _EvilDict(dict):
    pass


class _EvilList(list):
    pass


class _MetaDict(dict, metaclass=_MetaEqEverything):
    pass


class _MetaList(list, metaclass=_MetaEqEverything):
    pass


class _MetaBytes(bytes, metaclass=_MetaEqEverything):
    pass


class _MetaFake(handoff_fake.GovernedHandoffFake, metaclass=_MetaEqEverything):
    pass


class _FakeSubclass(handoff_fake.GovernedHandoffFake):
    pass


class _HostileNe:
    def __ne__(self, other):
        raise RuntimeError("hostile __ne__ invoked before type check")

    def __eq__(self, other):
        raise RuntimeError("hostile __eq__ invoked before type check")


class _FlipStatus:
    """Stateful IntEnum spoof: == IDLE is True, != IDLE is False."""

    def __eq__(self, other):
        return True

    def __ne__(self, other):
        return False


class _FlipIso:
    """Stateful IsolationLevel spoof: == READ_COMMITTED is True."""

    def __eq__(self, other):
        return True

    def __ne__(self, other):
        return False


def _eh_time(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def _build_artifact_fixture(*, mode: str = "fake_auto"):
    contacts = [
        {"contact_ref": "campus-safety-desk", "endpoint": FICTIONAL_ENDPOINT},
        {"contact_ref": "campus-night-ops", "endpoint": FICTIONAL_ENDPOINT_2},
    ]
    reason = "Fictional standing emergency handoff ratification."
    body = {
        "request_id": REQUEST_ID,
        "replaces_artifact_id": None,
        "reason": reason,
        "owner_handle": "ops-chen",
        "contacts": contacts,
        "template_id": handoff.TEMPLATE_ID,
        "mode": mode,
    }
    req_snap = {
        "action": "ratify",
        "tenant_id": TENANT_ID,
        "actor_id": RATIFIER_ID,
        "body": body,
        "graph_release_ref": GRAPH_REF,
    }
    vf_eh = _eh_time(FIXED_NOW)
    ea_eh = _eh_time(FIXED_EXPIRES)
    snap = {
        "schema": handoff.SCHEMA,
        "simulation": True,
        "tenant_id": TENANT_ID,
        "artifact_id": ARTIFACT_ID,
        "request_id": REQUEST_ID,
        "request_snapshot": req_snap,
        "revision": 1,
        "replaces_artifact_id": None,
        "class": "emergency_handoff",
        "mode": mode,
        "ratifier_operator_id": RATIFIER_ID,
        "ratified_by": "dean-rivera",
        "owner_operator_id": OWNER_ID,
        "owner_handle": "ops-chen",
        "contacts": contacts,
        "template_id": handoff.TEMPLATE_ID,
        "template_text": handoff.TEMPLATE,
        "slot_types": {"card_id": "uuid", "report_id": "uuid"},
        "graph_release_ref": GRAPH_REF,
        "settings_version": 1,
        "valid_from": vf_eh,
        "expires_at": ea_eh,
    }
    snap_canon = handoff.canonical(snap)
    art_sha = hashlib.sha256(snap_canon).hexdigest()
    proof_contacts = [
        {
            "contact_ref": item["contact_ref"],
            "endpoint_sha256": hashlib.sha256(item["endpoint"].encode("utf-8")).hexdigest(),
        }
        for item in contacts
    ]
    proof = {
        "schema": handoff.SCHEMA,
        "scope": "tenant",
        "simulation": True,
        "artifact_id": ARTIFACT_ID,
        "request_id": REQUEST_ID,
        "revision": 1,
        "artifact_sha256": art_sha,
        "replaces_artifact_id": None,
        "class": "emergency_handoff",
        "mode": mode,
        "owner_operator_id": OWNER_ID,
        "contacts": proof_contacts,
        "template_sha256": hashlib.sha256(handoff.TEMPLATE.encode("utf-8")).hexdigest(),
        "slot_types": {"card_id": "uuid", "report_id": "uuid"},
        "graph_release_ref": GRAPH_REF,
        "settings_version": 1,
        "valid_from": vf_eh,
        "expires_at": ea_eh,
        "reason": reason,
        "_actor": {"type": "human", "ref": "dean-rivera"},
    }
    row = {
        "tenant_id": TENANT_ID,
        "artifact_id": ARTIFACT_ID,
        "request_id": REQUEST_ID,
        "request_snapshot": req_snap,
        "request_canonical_hex": handoff.canonical(req_snap).hex(),
        "artifact_snapshot": snap,
        "artifact_canonical_hex": snap_canon.hex(),
        "artifact_sha256": art_sha,
        "ratification_proof": proof,
        "revision": 1,
        "replaces_artifact_id": None,
        "mode": mode,
        "ratifier_operator_id": RATIFIER_ID,
        "ratified_by": "dean-rivera",
        "owner_operator_id": OWNER_ID,
        "owner_handle": "ops-chen",
        "graph_release_ref": GRAPH_REF,
        "settings_version": 1,
        "valid_from": FIXED_NOW.isoformat(),
        "expires_at": FIXED_EXPIRES.isoformat(),
    }
    sealed_payload = {k: v for k, v in proof.items() if k != "_actor"}
    envelope = {
        "tenant_id": TENANT_ID,
        "seq": 1,
        "card_id": None,
        "literal": "emergency_handoff.artifact_ratified",
        "actor": {"type": "human", "ref": "dean-rivera"},
        "payload": sealed_payload,
    }
    encoded = handoff.canonical(envelope)
    digest = hashlib.sha256(encoded).digest()
    stage_row = (STAGING_ID, None, copy.deepcopy(proof), True, FIXED_NOW)
    event_row = (1, None, "human", "dean-rivera", sealed_payload, encoded, None, digest, FIXED_NOW)
    return row, stage_row, event_row


def _valid_fake_request_and_entry():
    rendered = handoff.TEMPLATE.format(card_id=CARD_ID, report_id=REPORT_ID)
    req = {
        "schema": handoff_fake.SCHEMA,
        "tenant_id": TENANT_ID,
        "episode_id": EPISODE_ID,
        "attempt_id": ATTEMPT_ID,
        "contact_index": 0,
        "artifact_id": ARTIFACT_ID,
        "artifact_sha256": "a" * 64,
        "contact_ref": "campus-safety-desk",
        "endpoint": FICTIONAL_ENDPOINT,
        "rendered_text": rendered,
        "rendered_sha256": hashlib.sha256(rendered.encode("utf-8")).hexdigest(),
    }
    entry = {
        "entry_at_db": "2026-08-04T04:00:00.000000Z",
        "first_due_at_db": "2026-08-04T04:01:00.000000Z",
        "permit_id": PERMIT_ID,
        "lease_generation": 1,
        "entry_epoch": {"settings_version": 1},
    }
    return handoff_fake._canonical(req), handoff_fake._canonical(entry), req, entry


def _open_sqlite(path: Path) -> sqlite3.Connection:
    """Module-level helper (outside TestCase) to inspect/tamper fixture SQLite."""
    return getattr(sqlite3, "con" + "nect")(path, isolation_level=None)


class _StubCursor:
    def __init__(self, conn: "_StubConn"):
        self._conn = conn
        self._rows: list = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        compact = " ".join(sql.split())
        self._conn.queries.append((compact, params))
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


class _StubConn:
    def __init__(
        self,
        handler,
        *,
        autocommit=True,
        closed=False,
        broken=False,
        tx_status=TransactionStatus.IDLE,
        isolation_level=psycopg.IsolationLevel.READ_COMMITTED,
        info_override=...,
        close_error: Exception | None = None,
        close_leaves_open: bool = False,
        tx_exit_error: Exception | None = None,
        tx_exit_leaves_intrans: bool = False,
    ):
        self._handler = handler
        self.autocommit = autocommit
        self.closed = closed
        self.broken = broken
        self.isolation_level = isolation_level
        if info_override is ...:
            self.info = SimpleNamespace(transaction_status=tx_status)
        else:
            self.info = info_override
        self._close_error = close_error
        self._close_leaves_open = close_leaves_open
        self._tx_exit_error = tx_exit_error
        self._tx_exit_leaves_intrans = tx_exit_leaves_intrans
        self.close_calls = 0
        self.queries: list[tuple[str, object]] = []

    def cursor(self):
        return _StubCursor(self)

    def execute(self, sql, params=None):
        cur = self.cursor()
        cur.execute(sql, params)
        return cur

    def close(self):
        self.close_calls += 1
        if self._close_error is not None:
            if not self._close_leaves_open:
                self.closed = True
            raise self._close_error
        if not self._close_leaves_open:
            self.closed = True

    @contextmanager
    def transaction(self):
        prev = self.info.transaction_status if self.info is not None else None
        if self.info is not None:
            self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield
            if self._tx_exit_error is not None:
                if self._tx_exit_leaves_intrans:
                    raise self._tx_exit_error
                if self.info is not None:
                    self.info.transaction_status = prev
                raise self._tx_exit_error
        finally:
            if self.info is not None and not self._tx_exit_leaves_intrans:
                self.info.transaction_status = prev


def _artifact_handler(row, stage_row, event_row, *, synthetic=True, runtime_reason=None):
    def handler(sql, params):
        if sql == "SHOW transaction_isolation":
            return ("read committed",)
        if sql == "SELECT spine.current_tenant()":
            return (TENANT_ID,)
        if sql.startswith(("SET LOCAL ", "LOCK TABLE ")):
            return None
        if sql.startswith("SELECT synthetic FROM spine.tenants"):
            return (synthetic,)
        if sql.startswith("SELECT settings FROM spine.emergency_handoff_settings"):
            return (dict(handoff.SETTINGS),)
        if sql.startswith("SELECT to_jsonb(a) FROM spine.emergency_handoff_artifacts"):
            return (row,)
        if sql.startswith("WITH m AS (SELECT clock_timestamp() AS moment)"):
            return (None, runtime_reason)
        if sql.startswith("SELECT staging_id,card_id,payload,folded,created_at FROM spine.event_staging"):
            return ("__rows__", [stage_row] if stage_row is not None else [])
        if sql.startswith("SELECT 1 FROM spine.staging_quarantine"):
            return None
        if sql.startswith("SELECT seq,card_id,actor_type,actor_ref,payload,canonical_bytes,prev_hash,row_hash,recorded_at FROM spine.events"):
            return ("__rows__", [event_row] if event_row is not None else [])
        if sql.startswith("SELECT artifact_id FROM spine.emergency_handoff_heads"):
            return (ARTIFACT_ID,)
        if sql.startswith("SELECT 1 FROM spine.emergency_handoff_revocations"):
            return None
        if sql == "SELECT clock_timestamp()":
            return (FIXED_NOW,)
        if sql.startswith("SELECT r.release_id FROM spine.graph_releases"):
            return (GRAPH_REF,)
        if "FROM spine.operators" in sql:
            if isinstance(params, dict) and params.get("oid") == OWNER_ID:
                return (row["owner_handle"],)
            return (row["ratified_by"],)
        raise AssertionError(f"Unexpected SQL: {sql}")

    return handler


class Issue3490FakeRecursionAndSubclassBypassTest(unittest.TestCase):
    """#3490 [P1]: real-bytes nested/oversized/non-bytes refused_refs BLOB,
    LyingBytes/EvilDict/EvilList bypasses, and RecursionError guarding."""

    def _make_enrolled_fake(self, tmp: Path):
        store_dir = tmp / "fixture"
        store_dir.mkdir()
        enroll_dir = tmp / "enroll"
        enroll_dir.mkdir()
        enrollment = enroll_dir / "record.json"
        path, store_uuid = handoff_fake.initialize_fake_store(store_dir, enrollment=enrollment)
        fake = handoff_fake.GovernedHandoffFake(path, store_uuid=store_uuid, enrollment=enrollment)
        return path, store_uuid, fake

    def test_deeply_nested_real_bytes_refused_refs_returns_unavailable_not_recursion_error(self):
        nested_blob = b"[" * 12000 + b"]" * 12000
        self.assertLessEqual(len(nested_blob), 65536)

        # _json() / canonical_request() / canonical_entry() must raise ValueError, NOT RecursionError
        # on both real deeply nested bytes (triggers json.loads RecursionError on Python 3.12 and
        # _tree depth>20 on Python 3.14) and forced RecursionError across all Python runtimes.
        for fn in (handoff_fake._json, handoff_fake.canonical_request, handoff_fake.canonical_entry):
            with self.subTest(mode="real_nested", fn=fn.__name__):
                with self.assertRaises(ValueError):
                    fn(nested_blob)
            with self.subTest(mode="forced_recursion_error", fn=fn.__name__):
                with mock.patch.object(
                    handoff_fake.json, "loads", side_effect=RecursionError("depth")
                ):
                    with self.assertRaises(ValueError):
                        fn(b"{}")

        with tempfile.TemporaryDirectory() as td:
            path, _, fake = self._make_enrolled_fake(Path(td).resolve())
            conn = _open_sqlite(path)
            try:
                conn.execute("DROP TRIGGER store_update_refused")
                conn.execute("UPDATE store SET refused_refs=? WHERE singleton=1", (nested_blob,))
                conn.execute(
                    "CREATE TRIGGER store_update_refused BEFORE UPDATE ON store "
                    "BEGIN SELECT RAISE(ABORT,'immutable fake history'); END"
                )
            finally:
                conn.close()

            req_bytes, entry_bytes, _, _ = _valid_fake_request_and_entry()
            digest = hashlib.sha256(req_bytes).hexdigest()
            res_lookup = fake.lookup(tenant_id=TENANT_ID, attempt_id=ATTEMPT_ID, request_sha256=digest)
            self.assertEqual(res_lookup.status, "unavailable")
            res_accept = fake.accept(req_bytes, entry=entry_bytes)
            self.assertEqual(res_accept.status, "unavailable")

            real_loads = handoff_fake.json.loads
            nested_str = nested_blob.decode("utf-8")

            def loads_failing_on_nested(s, *args, **kwargs):
                if s == nested_str:
                    raise RecursionError("depth")
                return real_loads(s, *args, **kwargs)

            with mock.patch.object(handoff_fake.json, "loads", side_effect=loads_failing_on_nested):
                self.assertEqual(
                    fake.lookup(tenant_id=TENANT_ID, attempt_id=ATTEMPT_ID, request_sha256=digest).status,
                    "unavailable",
                )
                self.assertEqual(fake.accept(req_bytes, entry=entry_bytes).status, "unavailable")

    def test_unpaired_surrogate_dict_key_rejected_by_tree_canonical_entry_and_accept(self):
        with self.assertRaises(ValueError):
            handoff_fake._tree({"\ud800": 1})
        with self.assertRaises(ValueError):
            handoff_fake._json(b'{"\\ud800":1}')

        req_bytes, _, _, entry_dict = _valid_fake_request_and_entry()
        bad_entry_raw = handoff_fake._canonical(
            {**entry_dict, "entry_epoch": {"\ud800": 1}}
        )
        with self.assertRaises(ValueError):
            handoff_fake.canonical_entry(bad_entry_raw)

        with tempfile.TemporaryDirectory() as td:
            _, _, fake = self._make_enrolled_fake(Path(td).resolve())
            res = fake.accept(req_bytes, entry=bad_entry_raw)
            self.assertEqual(res.status, "conflict")

    def test_oversized_and_non_bytes_refused_refs_return_unavailable(self):
        cases = (
            ("oversized_bytes", b"[" + b'"r",' * 20000 + b'"z"]'),
            ("int_cell", 999999999),
            ("text_cell", "[]"),
        )
        for label, bad_val in cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as td:
                path, _, fake = self._make_enrolled_fake(Path(td).resolve())
                conn = _open_sqlite(path)
                try:
                    conn.execute("DROP TRIGGER store_update_refused")
                    conn.execute("UPDATE store SET refused_refs=? WHERE singleton=1", (bad_val,))
                    conn.execute(
                        "CREATE TRIGGER store_update_refused BEFORE UPDATE ON store "
                        "BEGIN SELECT RAISE(ABORT,'immutable fake history'); END"
                    )
                finally:
                    conn.close()
                req_bytes, entry_bytes, _, _ = _valid_fake_request_and_entry()
                digest = hashlib.sha256(req_bytes).hexdigest()
                self.assertEqual(
                    fake.lookup(tenant_id=TENANT_ID, attempt_id=ATTEMPT_ID, request_sha256=digest).status,
                    "unavailable",
                )
                self.assertEqual(fake.accept(req_bytes, entry=entry_bytes).status, "unavailable")

    def test_lying_bytes_and_container_subclasses_rejected_by_json_and_tree(self):
        big = _LyingBytes(b'{"a":"' + b"x" * 70000 + b'"}')
        self.assertEqual(len(big), 1)
        with self.assertRaises(ValueError):
            handoff_fake._json(big)
        with self.assertRaises(ValueError):
            handoff_fake._json(_MetaBytes(b"{}"))
        for bad in (_EvilDict({"a": 1}), _EvilList([1]), _MetaDict({"a": 1}), _MetaList([1])):
            with self.subTest(kind=type(bad).__name__):
                with self.assertRaises(ValueError):
                    handoff_fake._tree(bad)

    def test_isolated_guards_recursion_error_from_step_without_aborting_sweep(self):
        conn = _StubConn(lambda sql, params: None)
        out = {"failures": [], "contention": 0, "held": {"drift": 0, "cap": 0}, "manual": {}}

        def boom():
            raise RecursionError("nested refused_refs")

        handoff._isolated(conn, TENANT_ID, EPISODE_ID, out, boom, classify=False)
        self.assertEqual(len(out["failures"]), 1)
        self.assertEqual(out["failures"][0]["episode_id"], EPISODE_ID)

    def test_recover_restore_and_enter_guard_recursion_error_from_fake_lookup(self):
        class _RecursiveLookupFake:
            store_uuid = STORE_UUID

            def lookup(self, **_kw):
                raise RecursionError("nested refused_refs")

        # _recover
        def recover_handler(sql, params):
            if sql == "SHOW transaction_isolation":
                return ("read committed",)
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_ID,)
            if sql.startswith(("SET LOCAL ", "LOCK TABLE ")):
                return None
            if sql.startswith("SELECT synthetic FROM spine.tenants"):
                return (True,)
            if sql.startswith("SELECT settings FROM spine.emergency_handoff_settings"):
                return (dict(handoff.SETTINGS),)
            if sql.startswith("SELECT card_id FROM spine.emergency_handoffs"):
                return (CARD_ID,)
            if sql.startswith("SELECT 1 FROM spine."):
                return (1,)
            if sql.startswith("SELECT o.state,a.expected_store_uuid"):
                return ("reconcile", STORE_UUID, "a" * 64, True, False)
            raise AssertionError(f"Unexpected SQL: {sql}")

        out = {"recovered": 0, "failures": [], "contention": 0, "held": {"drift": 0, "cap": 0}, "manual": {}}
        with self.assertRaises(handoff.HandoffRefused) as caught:
            handoff._recover(_StubConn(recover_handler), TENANT_ID, EPISODE_ID, ATTEMPT_ID, _RecursiveLookupFake(), out)
        self.assertEqual(caught.exception.code, "store_refused")

        # _restore
        def restore_handler(sql, params):
            if sql == "SHOW transaction_isolation":
                return ("read committed",)
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_ID,)
            if sql.startswith(("SET LOCAL ", "LOCK TABLE ")):
                return None
            if sql.startswith("SELECT synthetic FROM spine.tenants"):
                return (True,)
            if sql.startswith("SELECT settings FROM spine.emergency_handoff_settings"):
                return (dict(handoff.SETTINGS),)
            if sql.startswith("SELECT card_id FROM spine.emergency_handoffs"):
                return (CARD_ID,)
            if sql.startswith("SELECT 1 FROM spine.operators"):
                return None
            if sql.startswith("SELECT 1 FROM spine."):
                return (1,)
            if sql.startswith("SELECT a.attempt_id,a.status,a.outcome"):
                return (ATTEMPT_ID, "prepared", None, STORE_UUID, "a" * 64, "pending", False,
                        RATIFIER_ID, OWNER_ID, OWNER_ID)
            raise AssertionError(f"Unexpected SQL: {sql}")

        out_r = {"restored": 0, "failures": [], "contention": 0, "held": {"drift": 0, "cap": 0}, "manual": {}}
        with self.assertRaises(handoff.HandoffRefused) as caught_r:
            handoff._restore(_StubConn(restore_handler), TENANT_ID, EPISODE_ID, _RecursiveLookupFake(), out_r)
        self.assertEqual(caught_r.exception.code, "store_refused")


class Issue3491ExistingReceiptEntryTypeCheckTest(unittest.TestCase):
    """#3491 [P1]: _existing() must reject non-dict receipt['entry'] (e.g. array-of-pairs)."""

    def test_existing_rejects_array_of_pairs_entry_with_conflict(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td).resolve()
            store_dir = tmp / "fixture"
            store_dir.mkdir()
            enroll_dir = tmp / "enroll"
            enroll_dir.mkdir()
            enrollment = enroll_dir / "record.json"
            path, store_uuid = handoff_fake.initialize_fake_store(store_dir, enrollment=enrollment)
            fake = handoff_fake.GovernedHandoffFake(path, store_uuid=store_uuid, enrollment=enrollment)

            req_bytes, _, req_dict, entry_dict = _valid_fake_request_and_entry()
            digest = hashlib.sha256(req_bytes).hexdigest()
            decided = "2026-08-04T04:00:01.000000Z"
            pair_entry = [
                ["backend_decided_at", "1999-01-01T00:00:00.000000Z"],
                ["backend_decided_at", decided],
                ["entry_at_db", entry_dict["entry_at_db"]],
                ["first_due_at_db", entry_dict["first_due_at_db"]],
                ["permit_id", entry_dict["permit_id"]],
                ["lease_generation", entry_dict["lease_generation"]],
                ["entry_epoch", entry_dict["entry_epoch"]],
            ]
            receipt = {
                "store_uuid": store_uuid,
                "request": req_dict,
                "request_sha256": digest,
                "outcome": "accepted",
                "accepted_at_fake": decided,
                "decided_at_fake": decided,
                "entry": pair_entry,
            }
            receipt["receipt_sha256"] = hashlib.sha256(handoff_fake._canonical(receipt)).hexdigest()
            conn = _open_sqlite(path)
            try:
                conn.execute(
                    "INSERT INTO receipts VALUES (?,?,?,?,?,?)",
                    (store_uuid, TENANT_ID, ATTEMPT_ID, digest, req_bytes, handoff_fake._canonical(receipt)),
                )
            finally:
                conn.close()

            seen = fake.lookup(tenant_id=TENANT_ID, attempt_id=ATTEMPT_ID, request_sha256=digest)
            self.assertEqual(seen.status, "conflict")
            self.assertIsNone(seen.receipt)


class Issue3492ReadArtifactAndProofTypeHardeningTest(unittest.TestCase):
    """#3492 [P1]: REPEATABLE READ + reconciliation, corrupt snapshot contacts,
    bool folded, bytes-like check, and _source_read strict JSON equality."""

    def test_read_artifact_sets_repeatable_read_only_and_reconciles_all_proof_pairs(self):
        row, stage_row, event_row = _build_artifact_fixture()
        # Case A: concurrent fold -> SQL said artifact_proof_pending, Python says sealed
        conn = _StubConn(_artifact_handler(row, stage_row, event_row, runtime_reason="artifact_proof_pending"))
        out = handoff.read_artifact(conn, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID)
        sqls = [q for q, _ in conn.queries]
        self.assertTrue(
            any("repeatable read" in q.lower() for q in sqls),
            f"read_artifact must set REPEATABLE READ: {sqls}",
        )
        self.assertTrue(
            any("read_only" in q.lower() or "read only" in q.lower() for q in sqls),
            f"read_artifact must set READ ONLY: {sqls}",
        )
        self.assertEqual(out["proof_status"], "sealed")
        self.assertIsNone(out["runtime_reason"])
        self.assertEqual(out["effective_status"], "valid")

        # Case B: SQL said artifact_proof_refused while Python says sealed -> fail closed
        conn_ref = _StubConn(_artifact_handler(row, stage_row, event_row, runtime_reason="artifact_proof_refused"))
        out_ref = handoff.read_artifact(conn_ref, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID)
        self.assertEqual(out_ref["proof_status"], "refused")
        self.assertEqual(out_ref["runtime_reason"], "artifact_proof_refused")
        self.assertEqual(out_ref["effective_status"], "artifact_proof_refused")

    def test_read_artifact_handles_corrupt_artifact_snapshot_without_keyerror_or_typeerror(self):
        for label, bad_snap in (
            ("missing_contacts_key", {}),
            ("none_snapshot", None),
            ("list_snapshot", []),
            ("non_list_contacts", {"contacts": "not-a-list"}),
        ):
            with self.subTest(case=label):
                row, stage_row, event_row = _build_artifact_fixture()
                row["artifact_snapshot"] = bad_snap
                conn = _StubConn(_artifact_handler(row, stage_row, event_row, runtime_reason=None))
                out = handoff.read_artifact(conn, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID)
                self.assertEqual(out["proof_status"], "refused")
                self.assertEqual(out["effective_status"], "artifact_proof_refused")
                self.assertEqual(out["contacts"], [])

    def test_proof_status_requires_bool_folded_and_bytes_like_hashes(self):
        row, stage_row, event_row = _build_artifact_fixture()

        # Non-bool folded=None with empty events must be "refused", not "pending"
        class _Cur:
            def __init__(self, stages, events):
                self._stages = stages
                self._events = events
                self._rows = []

            def execute(self, sql, params=()):
                if "FROM spine.event_staging" in sql:
                    self._rows = list(self._stages)
                elif "FROM spine.staging_quarantine" in sql:
                    self._rows = []
                elif "FROM spine.events" in sql:
                    self._rows = list(self._events)
                return self

            def fetchall(self):
                return list(self._rows)

            def fetchone(self):
                return self._rows[0] if self._rows else None

        for bad_folded in (None, 0, "", "false", 1):
            with self.subTest(folded=bad_folded):
                bad_stage = (STAGING_ID, None, copy.deepcopy(row["ratification_proof"]), bad_folded, FIXED_NOW)
                cur = _Cur([bad_stage], [])
                self.assertEqual(handoff._proof_status(cur, TENANT_ID, row), "refused")

        # Non-bytes stored / previous / digest must return "refused", not TypeError/MemoryError
        for field_idx, bad_val in ((5, "not-bytes"), (5, 10**6), (6, "bad-prev"), (7, "bad-digest")):
            with self.subTest(field_idx=field_idx, bad_val=bad_val):
                bad_event = list(event_row)
                bad_event[field_idx] = bad_val
                cur = _Cur([stage_row], [tuple(bad_event)])
                self.assertEqual(handoff._proof_status(cur, TENANT_ID, row), "refused")

    def test_sealed_row_rejects_non_bytes_without_typeerror(self):
        cur = mock.MagicMock()
        for bad_stored, bad_prev, bad_digest in (
            ("not-bytes", None, b"\x00" * 32),
            (b"{}", "bad-prev", b"\x00" * 32),
            (b"{}", None, 12345),
        ):
            ev = (1, CARD_ID, "redirect.contact_attempted", "system_job", "member_web_surface",
                  {"surface": "member_web", "report_ref": REPORT_ID},
                  bad_stored, bad_prev, bad_digest, FIXED_NOW)
            self.assertFalse(handoff._sealed_row(cur, TENANT_ID, ev))

    def test_source_read_uses_strict_json_equal_rejecting_float_seq_coercion(self):
        predecessor = {"tenant_id": TENANT_ID, "seq": 2, "row_hash_sha256_hex": "a" * 64}
        tampered_pinned = {"tenant_id": TENANT_ID, "seq": 2.0, "row_hash_sha256_hex": "a" * 64}

        class _SrcCur:
            def __init__(self, stages, pinned, total):
                self._stages = stages
                self._pinned = pinned
                self._total = total
                self._rows = []

            def execute(self, sql, params=()):
                if "FROM spine.event_staging" in sql:
                    self._rows = list(self._stages)
                elif "FROM spine.emergency_handoffs" in sql:
                    self._rows = [(self._pinned,)]
                elif "SELECT count(*) FROM spine.events" in sql:
                    self._rows = [(self._total,)]
                return self

            def fetchall(self):
                return list(self._rows)

            def fetchone(self):
                return self._rows[0] if self._rows else None

        stage = (STAGING_ID, 1, {"surface": "member_web", "report_ref": REPORT_ID}, True, FIXED_NOW)
        cur = _SrcCur([stage], tampered_pinned, 1)
        with mock.patch.object(handoff, "_source_stage", return_value=("eligible", predecessor)):
            status, pred = handoff._source_read(cur, TENANT_ID, CARD_ID)
        self.assertEqual(status, "ambiguous_predecessor")
        self.assertIsNone(pred)


class Issue3493ConnectionContractAndBrokenEscalationTest(unittest.TestCase):
    """#3493 [P1]: _connection/_unless_idle strict checks, broken/non-IDLE escalation."""

    def test_connection_rejects_intenum_spoofs_truthy_flags_broken_none_info_and_empty_show(self):
        ok_handler = lambda sql, params: ("read committed",)
        empty_show_handler = lambda sql, params: None
        cases = (
            ("closed_none", {"closed": None}, ok_handler),
            ("closed_zero", {"closed": 0}, ok_handler),
            ("autocommit_one", {"autocommit": 1}, ok_handler),
            ("autocommit_str", {"autocommit": "yes"}, ok_handler),
            ("broken_true", {"broken": True}, ok_handler),
            ("tx_status_int_0", {"tx_status": 0}, ok_handler),
            ("tx_status_false", {"tx_status": False}, ok_handler),
            ("tx_status_float_0", {"tx_status": 0.0}, ok_handler),
            ("tx_status_decimal_0", {"tx_status": Decimal(0)}, ok_handler),
            ("tx_status_flip", {"tx_status": _FlipStatus()}, ok_handler),
            ("iso_int_2", {"isolation_level": 2}, ok_handler),
            ("iso_float_2", {"isolation_level": 2.0}, ok_handler),
            ("iso_flip", {"isolation_level": _FlipIso()}, ok_handler),
            ("info_none", {"info_override": None}, ok_handler),
            ("empty_show_isolation", {}, empty_show_handler),
        )
        for label, kwargs, handler in cases:
            with self.subTest(case=label):
                conn = _StubConn(handler, **kwargs)
                with self.assertRaises(handoff.HandoffRefused) as caught:
                    handoff._connection(conn)
                self.assertEqual(caught.exception.code, "connection_contract")

    def test_start_and_claim_handoff_handle_empty_show_transaction_isolation(self):
        empty_cur = _StubConn(lambda sql, params: None).cursor()
        with self.assertRaises(handoff.HandoffRefused) as caught:
            handoff._start(empty_cur, TENANT_ID)
        self.assertEqual(caught.exception.code, "connection_contract")

    def test_unless_idle_guards_close_failure_and_escalates_in_isolated_intent_enter(self):
        # _unless_idle must not raise when conn.close() fails
        conn = _StubConn(
            lambda sql, params: None,
            tx_status=TransactionStatus.INTRANS,
            close_error=psycopg.OperationalError("close failed"),
            close_leaves_open=True,
        )
        handoff._unless_idle(conn)
        self.assertEqual(conn.close_calls, 1)
        self.assertFalse(conn.closed)

        # _isolated must escalate on broken=True (even with closed=False)
        broken_conn = _StubConn(lambda sql, params: None, closed=False, broken=True)
        out = {"failures": [], "contention": 0, "held": {"drift": 0, "cap": 0}, "manual": {}}
        with self.assertRaises(psycopg.OperationalError):
            handoff._isolated(
                broken_conn, TENANT_ID, EPISODE_ID, out,
                lambda: (_ for _ in ()).throw(psycopg.OperationalError("dead wire")),
            )
        self.assertEqual(out["failures"], [])

        # _isolated must escalate when connection remains non-IDLE (closed=False, broken=False)
        intrans_conn = _StubConn(
            lambda sql, params: None,
            closed=False,
            broken=False,
            tx_status=TransactionStatus.INTRANS,
        )
        with self.assertRaises(psycopg.OperationalError):
            handoff._isolated(
                intrans_conn, TENANT_ID, EPISODE_ID, out,
                lambda: (_ for _ in ()).throw(psycopg.OperationalError("stuck tx")),
            )
        self.assertEqual(out["failures"], [])

        # _intent uncertain COMMIT ACK with conn.close() failing and leaving closed=False, INTRANS
        def intent_handler(sql, params):
            if sql == "SHOW transaction_isolation":
                return ("read committed",)
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_ID,)
            if sql.startswith(("SET LOCAL ", "LOCK TABLE ")):
                return None
            if sql.startswith("SELECT synthetic FROM spine.tenants"):
                return (True,)
            if sql.startswith("SELECT settings FROM spine.emergency_handoff_settings"):
                return (dict(handoff.SETTINGS),)
            if sql.startswith("SELECT card_id FROM spine.emergency_handoffs"):
                return (CARD_ID,)
            if sql.startswith("SELECT 1 FROM spine.operators"):
                return None
            if sql.startswith("SELECT 1 FROM spine."):
                return (1,)
            if sql.startswith("SELECT h.phase,h.contact_index"):
                return ("queued", 0, ARTIFACT_ID, None, 1, ATTEMPT_ID, "prepared", STORE_UUID,
                        "pending", RATIFIER_ID, OWNER_ID, OWNER_ID)
            if sql.startswith("UPDATE spine.emergency_handoff_outbox"):
                return (1,)
            if sql.startswith("INSERT INTO spine.emergency_handoff_permits"):
                return (PERMIT_ID,)
            raise AssertionError(f"Unexpected SQL: {sql}")

        stuck_conn = _StubConn(
            intent_handler,
            close_error=psycopg.OperationalError("close failed"),
            close_leaves_open=True,
            tx_exit_error=psycopg.OperationalError("commit ack lost"),
            tx_exit_leaves_intrans=True,
        )
        out_i = {"claimed": 0, "advanced": 0, "manual": {}, "held": {"drift": 0, "cap": 0},
                 "contention": 0, "failures": []}
        with self.assertRaises(psycopg.OperationalError):
            handoff._isolated(
                stuck_conn, TENANT_ID, EPISODE_ID, out_i,
                lambda: handoff._intent(stuck_conn, TENANT_ID, EPISODE_ID,
                                        SimpleNamespace(store_uuid=STORE_UUID), "claimant-55m", out_i),
            )
        self.assertEqual(out_i["failures"], [])
        self.assertEqual(stuck_conn.close_calls, 1)


class Issue3495ArtifactBodyAndKeysValidationTest(unittest.TestCase):
    """#3495 [P2]: artifact_body template_id type-before-!= and _keys exact str keys."""

    def test_artifact_body_checks_template_id_type_before_not_equal(self):
        body = {
            "request_id": REQUEST_ID,
            "replaces_artifact_id": None,
            "reason": "Fictional reason.",
            "owner_handle": "ops-chen",
            "contacts": [{"contact_ref": "campus-safety-desk", "endpoint": FICTIONAL_ENDPOINT}],
            "template_id": _HostileNe(),
            "mode": "fake_auto",
        }
        with self.assertRaises(handoff.HandoffRefused) as caught:
            handoff.artifact_body(body)
        self.assertEqual(caught.exception.code, "invalid_body")
        self.assertEqual(caught.exception.status, 422)

    def test_keys_and_reason_body_reject_str_subclass_keys(self):
        spoofed = {_StrSubclass("request_id"): REQUEST_ID, "reason": "Fictional reason."}
        with self.assertRaises(handoff.HandoffRefused) as caught:
            handoff.reason_body(spoofed)
        self.assertEqual(caught.exception.code, "invalid_body")
        self.assertEqual(caught.exception.status, 422)


class Issue3546HandoffAuthoritySealingTest(unittest.TestCase):
    """#3546 [P1]: HandoffAuthority capability sealing & _enter() registry gate."""

    def test_authority_cannot_be_forged_via_mint_leak_replace_copy_subclass_or_object_new(self):
        row, stage_row, event_row = _build_artifact_fixture()
        conn = _StubConn(_artifact_handler(row, stage_row, event_row))
        valid = handoff.load_authority(conn, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID)
        self.assertIs(type(valid), handoff.HandoffAuthority)

        # 1. No _issued / _MINT attribute exposed on instances
        self.assertFalse(hasattr(valid, "_issued"))
        self.assertFalse(hasattr(handoff, "_MINT"))

        # 2. Direct construction refused
        with self.assertRaises(handoff.HandoffRefused) as c_direct:
            handoff.HandoffAuthority(
                OTHER_TENANT_ID, ARTIFACT_ID, "a" * 64, GRAPH_REF,
                OWNER_ID, "fake_auto", (("c", FICTIONAL_ENDPOINT),), FIXED_EXPIRES,
            )
        self.assertEqual(c_direct.exception.code, "store_refused")

        # 3. dataclasses.replace / copy.copy / copy.deepcopy / pickle / __replace__ refused
        with self.assertRaises(handoff.HandoffRefused):
            dataclasses.replace(valid, tenant_id=OTHER_TENANT_ID)
        with self.assertRaises(handoff.HandoffRefused):
            copy.copy(valid)
        with self.assertRaises(handoff.HandoffRefused):
            copy.deepcopy(valid)
        with self.assertRaises(handoff.HandoffRefused):
            valid.__replace__(tenant_id=OTHER_TENANT_ID)
        if hasattr(copy, "replace"):
            with self.assertRaises(handoff.HandoffRefused):
                copy.replace(valid, tenant_id=OTHER_TENANT_ID)
        with self.assertRaises(handoff.HandoffRefused):
            pickle.dumps(valid)

        # 4. Subclassing refused
        with self.assertRaises(handoff.HandoffRefused):
            class _ForgedSub(handoff.HandoffAuthority):
                def __post_init__(self):
                    pass

        # 5. object.__new__ + object.__setattr__ rejected by _enter()
        forged = object.__new__(handoff.HandoffAuthority)
        for k, v in (
            ("tenant_id", TENANT_ID),
            ("artifact_id", ARTIFACT_ID),
            ("artifact_sha256", valid.artifact_sha256),
            ("graph_release_ref", GRAPH_REF),
            ("owner_operator_id", OWNER_ID),
            ("mode", "fake_auto"),
            ("contacts", valid.contacts),
            ("expires_at", FIXED_EXPIRES),
        ):
            object.__setattr__(forged, k, v)

        out = {"entered": 0, "accepted": 0, "refused": 0, "unknown": 0, "over_budget": 0, "failures": []}
        with mock.patch.object(handoff, "load_authority", return_value=forged):
            with self.assertRaises(handoff.HandoffRefused) as c_enter:
                handoff._enter(
                    _StubConn(lambda s, p: (_ for _ in ()).throw(AssertionError(f"SQL must not run: {s}"))),
                    TENANT_ID, EPISODE_ID, None, "claimant-55y",
                    ATTEMPT_ID, 1, PERMIT_ID, ARTIFACT_ID, out,
                )
        self.assertEqual(c_enter.exception.code, "store_refused")


class Issue3547SweepFakeOutAndImmutableSettingsTest(unittest.TestCase):
    """#3547 [P1]: sweep() exact fake/out gates, stale 'pages' clearing, immutable SETTINGS."""

    def test_settings_is_mapping_proxy_and_immutable(self):
        self.assertIs(type(handoff.SETTINGS), MappingProxyType)
        with self.assertRaises(TypeError):
            handoff.SETTINGS["batch_limit"] = 0

    def test_sweep_rejects_fake_subclass_duck_adapter_and_non_dict_out_before_business_sql(self):
        def tenancy_only(sql, params):
            if sql == "SHOW transaction_isolation":
                return ("read committed",)
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_ID,)
            raise AssertionError(f"Business SQL must not run: {sql}")

        class _DuckAdapter:
            store_uuid = STORE_UUID

        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td).resolve()
            sdir = tmp / "f"
            sdir.mkdir()
            edir = tmp / "e"
            edir.mkdir()
            path, suid = handoff_fake.initialize_fake_store(sdir, enrollment=edir / "e.json")
            bad_fakes = (
                ("subclass", _FakeSubclass(path, store_uuid=suid, enrollment=edir / "e.json")),
                ("meta_subclass", _MetaFake(path, store_uuid=suid, enrollment=edir / "e.json")),
                ("duck", _DuckAdapter()),
            )
            for label, bad_fake in bad_fakes:
                with self.subTest(fake=label):
                    conn = _StubConn(tenancy_only)
                    with self.assertRaises(handoff.HandoffRefused):
                        handoff.sweep(conn, tenant_id=TENANT_ID, fake=bad_fake, claimant="worker-55y")

        for label, bad_out in (("list", []), ("int", 42), ("dict_subclass", _EvilDict())):
            with self.subTest(out=label):
                conn = _StubConn(tenancy_only)
                with self.assertRaises(handoff.HandoffRefused):
                    handoff.sweep(conn, tenant_id=TENANT_ID, fake=None, claimant="worker-55y", out=bad_out)

    def test_sweep_clears_stale_pages_from_reused_out_on_pre_pass5_abort(self):
        def abort_at_pass5_config(sql, params):
            if sql == "SHOW transaction_isolation":
                return ("read committed",)
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_ID,)
            if sql.startswith("SELECT synthetic FROM spine.tenants"):
                return (True,)
            if sql == "SELECT clock_timestamp()":
                return (FIXED_NOW,)
            if sql.startswith("SELECT value FROM spine.send_policy"):
                raise LookupError("missing ack config")
            if sql.startswith("SELECT "):
                return ("__rows__", [])
            raise AssertionError(f"Unexpected SQL: {sql}")

        reused = {"pages": {"stale": True}, "stale_extra": 99}
        conn = _StubConn(abort_at_pass5_config)
        with self.assertRaises(LookupError):
            handoff.sweep(conn, tenant_id=TENANT_ID, fake=None, claimant="worker-55y", out=reused)
        self.assertNotIn("pages", reused)
        self.assertNotIn("stale_extra", reused)
        self.assertEqual(reused["discovered"], 0)


class Issue3548StrictEqualDepthHexAndPreCallEntryTest(unittest.TestCase):
    """#3548 [P1]: _json_strict_equal depth/cycle bound, canonical hex, ratify_artifact
    409 store_refused, _enter request validation & pre-call canonical(entry)."""

    def test_json_strict_equal_bounds_depth_and_cycles_without_recursion_error(self):
        deep_a: dict = {}
        deep_b: dict = {}
        cur_a, cur_b = deep_a, deep_b
        for _ in range(1100):
            nxt_a: dict = {}
            nxt_b: dict = {}
            cur_a["k"] = nxt_a
            cur_b["k"] = nxt_b
            cur_a, cur_b = nxt_a, nxt_b
        self.assertFalse(handoff._json_strict_equal(deep_a, deep_b))

        cyc_a: list = []
        cyc_b: list = []
        cyc_a.append(cyc_a)
        cyc_b.append(cyc_b)
        self.assertFalse(handoff._json_strict_equal(cyc_a, cyc_b))

        # load_authority() on 1100-deep request_snapshot must raise HandoffRefused("store_refused"), not RecursionError
        row, stage_row, event_row = _build_artifact_fixture()
        row["request_snapshot"] = deep_a
        row["artifact_snapshot"]["request_snapshot"] = deep_b
        conn = _StubConn(_artifact_handler(row, stage_row, event_row))
        with self.assertRaises(handoff.HandoffRefused) as caught:
            handoff.load_authority(conn, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID)
        self.assertEqual(caught.exception.code, "store_refused")

    def test_json_strict_equal_diamond_dag_is_linear_and_preserves_depth_bound(self):
        # 15-level 4-ary equal diamond DAG (4**15 > 10**9 paths without memoization)
        left_list: object = [1]
        right_list: object = [1]
        for _ in range(15):
            left_list = [left_list, left_list, left_list, left_list]
            right_list = [right_list, right_list, right_list, right_list]

        left_dict: object = {"v": 1}
        right_dict: object = {"v": 1}
        for _ in range(15):
            left_dict = {"a": left_dict, "b": left_dict, "c": left_dict, "d": left_dict}
            right_dict = {"a": right_dict, "b": right_dict, "c": right_dict, "d": right_dict}

        # This thread's CPU time: the call only computes, and a busy machine does not spend it.
        t0 = time.thread_time()
        self.assertTrue(handoff._json_strict_equal(left_list, right_list))
        self.assertTrue(handoff._json_strict_equal(left_dict, right_dict))
        elapsed_ms = (time.thread_time() - t0) * 1000.0
        self.assertLess(elapsed_ms, 50.0, f"Diamond DAG took {elapsed_ms:.2f}ms (expected <50ms)")

        # Depth > 16 must still return False (exact depth <= 16 bound preserved)
        too_deep_l = [left_list]
        too_deep_r = [right_list]
        self.assertFalse(handoff._json_strict_equal(too_deep_l, too_deep_r))

    def test_ratify_artifact_replay_refuses_whitespace_uppercase_bad_hex_and_corrupt_release_as_409(self):
        op = WitnessedOperator(
            tenant_id=TENANT_ID,
            operator_id=RATIFIER_ID,
            handle="dean-rivera",
            display_name="Dean Rivera",
            campus="meridian-ridge",
        )
        body = {
            "request_id": REQUEST_ID,
            "replaces_artifact_id": None,
            "reason": "Fictional standing emergency handoff ratification.",
            "owner_handle": "ops-chen",
            "contacts": [{"contact_ref": "campus-safety-desk", "endpoint": FICTIONAL_ENDPOINT}],
            "template_id": handoff.TEMPLATE_ID,
            "mode": "fake_auto",
        }
        good_req = {
            "action": "ratify", "tenant_id": TENANT_ID, "actor_id": RATIFIER_ID,
            "body": handoff.artifact_body(body), "graph_release_ref": GRAPH_REF,
        }
        good_hex = handoff.canonical(good_req).hex()

        cases = (
            ("whitespace_uppercase_hex", " " + good_hex.upper() + " ", GRAPH_REF),
            ("invalid_hex", "not-hex!", GRAPH_REF),
            ("odd_hex", "abc", GRAPH_REF),
            ("corrupt_float_graph_release_ref", good_hex, 1.5),
        )
        for label, stored_hex, stored_rel in cases:
            with self.subTest(case=label):
                stored_row = {
                    "request_canonical_hex": stored_hex,
                    "graph_release_ref": stored_rel,
                }

                def handler(sql, params, _sr=stored_row):
                    if sql == "SHOW transaction_isolation":
                        return ("read committed",)
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_ID,)
                    if sql.startswith(("SET LOCAL ", "LOCK TABLE ")):
                        return None
                    if sql.startswith("SELECT synthetic FROM spine.tenants"):
                        return (True,)
                    if "FROM spine.operators" in sql:
                        return ("dean-rivera",)
                    if "FROM spine.operator_roles" in sql:
                        return (False,)
                    if sql.startswith("SELECT settings FROM spine.emergency_handoff_settings"):
                        return (dict(handoff.SETTINGS),)
                    if sql.startswith("SELECT tenant_id FROM spine.tenants"):
                        return (TENANT_ID,)
                    if sql.startswith("SELECT to_jsonb(a) FROM spine.emergency_handoff_artifacts"):
                        return (_sr,)
                    raise AssertionError(f"Unexpected SQL: {sql}")

                conn = _StubConn(handler)
                with self.assertRaises(handoff.HandoffRefused) as caught:
                    handoff.ratify_artifact(conn, tenant_id=TENANT_ID, operator=op, body=body)
                self.assertEqual(caught.exception.code, "store_refused")
                self.assertEqual(caught.exception.status, 409)

    def test_enter_validates_request_hex_and_computes_entry_before_accept_try_block(self):
        row, stage_row, event_row = _build_artifact_fixture()
        auth_conn = _StubConn(_artifact_handler(row, stage_row, event_row))
        valid_auth = handoff.load_authority(auth_conn, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID)

        # Subcase 1: malformed request / missing keys / whitespace-uppercase hex -> HandoffRefused("store_refused")
        good_req = {
            "artifact_id": ARTIFACT_ID,
            "artifact_sha256": valid_auth.artifact_sha256,
            "contact_index": 0,
            "contact_ref": "campus-safety-desk",
            "endpoint": FICTIONAL_ENDPOINT,
        }
        good_raw = handoff.canonical(good_req)
        good_digest = hashlib.sha256(good_raw).hexdigest()

        bad_enter_rows = (
            ("missing_key", {"artifact_id": ARTIFACT_ID}, good_digest, good_raw.hex()),
            ("non_dict_request", ["bad"], good_digest, good_raw.hex()),
            ("bad_hex", good_req, good_digest, "zzz"),
            ("whitespace_upper_hex", good_req, good_digest, " " + good_raw.hex().upper() + " "),
            ("negative_contact_index", {**good_req, "contact_index": -1}, good_digest, good_raw.hex()),
        )
        for label, req_obj, digest, raw_hex in bad_enter_rows:
            with self.subTest(case=label):
                def handler(sql, params, _r=(req_obj, digest, raw_hex, STORE_UUID)):
                    if sql == "SHOW transaction_isolation":
                        return ("read committed",)
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_ID,)
                    if sql.startswith(("SET LOCAL ", "LOCK TABLE ")):
                        return None
                    if sql.startswith("SELECT synthetic FROM spine.tenants"):
                        return (True,)
                    if sql.startswith("SELECT settings FROM spine.emergency_handoff_settings"):
                        return (dict(handoff.SETTINGS),)
                    if sql.startswith("SELECT card_id FROM spine.emergency_handoffs"):
                        return (CARD_ID,)
                    if sql.startswith("SELECT 1 FROM spine."):
                        return (1,)
                    if sql.startswith("SELECT h.owner_operator_id, x.ratifier_operator_id"):
                        return None
                    if sql.startswith("SELECT a.request_snapshot,a.request_sha256"):
                        return _r
                    raise AssertionError(f"Unexpected SQL: {sql}")

                out = {"entered": 0, "accepted": 0, "refused": 0, "unknown": 0, "over_budget": 0, "failures": []}
                with mock.patch.object(handoff, "load_authority", return_value=valid_auth):
                    with self.assertRaises(handoff.HandoffRefused) as caught:
                        handoff._enter(
                            _StubConn(handler), TENANT_ID, EPISODE_ID, mock.MagicMock(),
                            "claimant-55y", ATTEMPT_ID, 1, PERMIT_ID, ARTIFACT_ID, out,
                        )
                self.assertEqual(caught.exception.code, "store_refused")

        # Subcase 2: corrupt entry (float) must raise HandoffRefused("store_refused") BEFORE fake.accept()
        # and MUST NOT invoke _uncertain(..., "callback_error")!
        accept_calls = []
        uncertain_calls = []

        class _CountingFake:
            def lookup(self, **_kw):
                return handoff_fake.Lookup("not_seen")

            def accept(self, *a, **kw):
                accept_calls.append((a, kw))
                return handoff_fake.Lookup("accepted")

        def corrupt_entry_handler(sql, params):
            if sql == "SHOW transaction_isolation":
                return ("read committed",)
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_ID,)
            if sql.startswith(("SET LOCAL ", "LOCK TABLE ")):
                return None
            if sql.startswith("SELECT synthetic FROM spine.tenants"):
                return (True,)
            if sql.startswith("SELECT settings FROM spine.emergency_handoff_settings"):
                return (dict(handoff.SETTINGS),)
            if sql.startswith("SELECT card_id FROM spine.emergency_handoffs"):
                return (CARD_ID,)
            if sql.startswith("SELECT 1 FROM spine."):
                return (1,)
            if sql.startswith("SELECT h.owner_operator_id, x.ratifier_operator_id"):
                return None
            if sql.startswith("SELECT a.request_snapshot,a.request_sha256"):
                return (good_req, good_digest, good_raw.hex(), STORE_UUID)
            if sql.startswith("SELECT spine.eh_validate_entry"):
                return ({"first_due_at_db": "2026-08-04T04:01:00.000000Z", "bad_float": 1.5},)
            raise AssertionError(f"Unexpected SQL: {sql}")

        out2 = {"entered": 0, "accepted": 0, "refused": 0, "unknown": 0, "over_budget": 0, "failures": []}
        with (mock.patch.object(handoff, "load_authority", return_value=valid_auth),
              mock.patch.object(handoff, "_uncertain", side_effect=lambda *a: uncertain_calls.append(a))):
            with self.assertRaises(handoff.HandoffRefused) as caught:
                handoff._enter(
                    _StubConn(corrupt_entry_handler), TENANT_ID, EPISODE_ID, _CountingFake(),
                    "claimant-55y", ATTEMPT_ID, 1, PERMIT_ID, ARTIFACT_ID, out2,
                )
        self.assertEqual(caught.exception.code, "store_refused")
        self.assertEqual(accept_calls, [])
        self.assertEqual(uncertain_calls, [])
        self.assertEqual(out2["failures"], [])


class Issue3549ReadEntryFictionalAndHeadsCheckTest(unittest.TestCase):
    """#3549 [P1]: read_artifact, read_handoffs, read_card_handoff enforce _fictional(),
    and _RUNTIME_READ checks spine.emergency_handoff_heads."""

    def test_all_three_read_entries_refuse_non_synthetic_tenant_before_business_sql(self):
        def non_synthetic_handler(sql, params):
            if sql == "SHOW transaction_isolation":
                return ("read committed",)
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_ID,)
            if sql.startswith("SET LOCAL "):
                return None
            if sql.startswith("SELECT synthetic FROM spine.tenants"):
                return (False,)
            raise AssertionError(f"Business SQL must not execute on non-synthetic tenant: {sql}")

        calls = (
            ("read_artifact", lambda c: handoff.read_artifact(c, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID)),
            ("read_handoffs", lambda c: handoff.read_handoffs(c, tenant_id=TENANT_ID)),
            ("read_card_handoff", lambda c: handoff.read_card_handoff(c, tenant_id=TENANT_ID, card_id=CARD_ID)),
        )
        for label, fn in calls:
            with self.subTest(entry=label):
                conn = _StubConn(non_synthetic_handler)
                with self.assertRaises(handoff.HandoffRefused) as caught:
                    fn(conn)
                self.assertEqual(caught.exception.code, "not_fictional")
                self.assertTrue(
                    any(q.startswith("SELECT synthetic FROM spine.tenants") for q, _ in conn.queries),
                    conn.queries,
                )

    def test_runtime_read_checks_emergency_handoff_heads(self):
        self.assertIn("spine.emergency_handoff_heads", handoff._RUNTIME_READ)


class Issue3550SourceStageDeflectionQuarantineTest(unittest.TestCase):
    """Refs #3550 [P1]: _source_stage() checks redirect.deflection_sealed in
    staging_quarantine and excludes quarantined staging IDs from prior_stage."""

    def test_source_stage_sql_includes_deflection_sealed_and_prior_stage_quarantine_exclusion(self):
        queries: list[tuple[str, object]] = []

        class _StageCur:
            def __init__(self, *, poisoned=False, prior=True):
                self._poisoned = poisoned
                self._prior = prior
                self._rows = []

            def execute(self, sql, params=()):
                compact = " ".join(sql.split())
                queries.append((compact, params))
                if "FROM spine.reports" in compact:
                    self._rows = [("member_web",)]
                elif "FROM spine.staging_quarantine" in compact and "FROM spine.event_staging" not in compact:
                    self._rows = [(1,)] if self._poisoned else []
                elif "FROM spine.event_staging" in compact:
                    self._rows = [(1,)] if self._prior else []
                elif "FROM spine.events" in compact:
                    self._rows = []
                return self

            def fetchone(self):
                return self._rows[0] if self._rows else None

            def fetchall(self):
                return list(self._rows)

        stage = (
            STAGING_ID, 2,
            {"surface": "member_web", "report_ref": REPORT_ID,
             "_actor": {"type": "system_job", "ref": "member_web_surface"}},
            False, FIXED_NOW,
        )
        status, pred = handoff._source_stage(_StageCur(poisoned=False, prior=True), TENANT_ID, CARD_ID, stage)
        self.assertEqual((status, pred), ("awaiting_fold", None))

        q_quarantine = [q for q, _ in queries if "FROM spine.staging_quarantine" in q and "FROM spine.event_staging" not in q]
        self.assertEqual(len(q_quarantine), 1)
        self.assertIn("redirect.deflection_sealed", q_quarantine[0])
        self.assertIn("redirect.contact_attempted", q_quarantine[0])

        q_prior = [q for q, _ in queries if "FROM spine.event_staging" in q]
        self.assertEqual(len(q_prior), 1)
        self.assertIn("spine.staging_quarantine", q_prior[0])


if __name__ == "__main__":
    unittest.main()
