"""Zero-DB fail-first unit tests for Batch 53W (#3238, #3239, #3240, #3241, #3242).

Classified ``--no-database`` by ``road/suite.py`` (no ``db_util`` import).
All fixtures use fictional data only (``@example.edu``, ``555-01xx``, fixed UTC
timestamps).

Covers:
  * #3238 (P0) ``triage/handoff.py``:
      - Exact ``WitnessedOperator`` type check + single primitive ``str``
        snapshot across ``_start``, ``_actor``, ``_request``,
        ``ratify_artifact``, ``revoke_artifact``, and ``claim_handoff``,
        defeating subclass property TOCTOU and stateful ``str``-subclass
        field spoofing.
      - ``_start()`` adds ``AND o.handle NOT IN (SHIELD_SEATS)`` in SQL,
        checks ``is_shield_seat(cur, tenant_id, row[0])`` on the fetched DB
        handle, and compares exact ``str`` ``row[0] != actor_handle``.
  * #3239 (P1) ``triage/handoff.py``:
      - ``read_artifact()`` reconciles ``effective_status`` and
        ``runtime_reason`` with ``proof_status`` so it NEVER reports
        ``effective_status="valid"`` while ``proof_status != "sealed"``.
      - UTC-overflowing aware ISO timestamps
        (``9999-12-31T23:59:59.000000-05:00``,
        ``0001-01-01T00:00:00.000000+05:00``) fail closed across
        ``_eh_time``, ``_expected_ratification_proof``, ``_proof_status``,
        ``read_artifact``, ``load_authority``, and ``sweep._isolated``
        instead of raising uncaught ``OverflowError``.
      - ``_expected_ratification_proof()`` validates ``ratified_by`` via
        ``_ref()`` (``^[!-~]{1,64}$``, exact ``str``).
  * #3242 (P2) ``triage/handoff.py``:
      - ``read_handoffs()`` requires exact ``type(scope) is str``, defeating
        stateful ``str`` subclasses that pass ``"open"`` validation and then
        drop the open-only SQL filter.
  * #3241 (P0) ``route/apply.py``:
      - ``_intake_distress_engaged()`` enforces ``type(lock_mode) is str``
        and maps through fixed literal table ``_CARD_LOCK_SQL`` (preserving
        ``FOR UPDATE``, ``FOR NO KEY UPDATE``, ``FOR SHARE``; ``FOR KEY SHARE``
        was removed by #3531 because it does not block ``FOR NO KEY UPDATE``),
        defeating ``str``-subclass SQL injection.
  * #3240 (P1) ``route/apply.py``:
      - ``route_card()`` requires exact ``str`` for ``urgency``,
        ``issue_class``, ``calendar_window``, and optional
        ``issue_class_run``, defeating ``UrgencySpoof`` distress-floor bypass.
      - ``commit_action()`` requires exact ``str`` for ``action_name``,
        ``expect_base``, ``expect_resolve``, ``literal``, and ``rides``, and
        resolves the canonical exact ``str`` action once, defeating stateful
        ``action_name`` (#690 hold & §5.7 atomic proof bypass) and
        ``expect_base``/``expect_resolve`` CAS bypass.
"""
from __future__ import annotations

from contextlib import contextmanager
import copy
from datetime import datetime, timedelta, timezone
import hashlib
import json
from types import SimpleNamespace
import unittest
from unittest import mock

import psycopg
from psycopg.pq import TransactionStatus

from packages.spine.api.session import WitnessedOperator
from packages.spine.roles import SHIELD_SEATS
from packages.spine.route import apply as apply_mod
from packages.spine.route.resolve import Assignment
from packages.spine.statespec.model import (
    Base,
    CardState,
    Overlay,
    Protect,
    Resolve,
)
from packages.spine.triage import handoff


TENANT_ID = "00000000-0000-4000-8000-000000005300"
ARTIFACT_ID = "11111111-1111-4111-8111-111111115301"
REQUEST_ID = "22222222-2222-4222-8222-222222225302"
OP_DEAN_ID = "33333333-3333-4333-8333-333333335303"
OP_SHIELD_ID = "44444444-4444-4444-8444-444444445304"
EPISODE_ID = "55555555-5555-4555-8555-555555555305"
CARD_ID = "66666666-6666-4666-8666-666666665306"
STAGING_ID = "77777777-7777-4777-8777-777777775307"
ATTEMPT_ID = "88888888-8888-4888-8888-888888885308"
PERMIT_ID = "99999999-9999-4999-8999-999999995309"

FIXED_NOW = datetime(2026, 8, 4, 4, 0, 0, 123450, tzinfo=timezone.utc)
FIXED_EXPIRES = FIXED_NOW + timedelta(seconds=handoff.SETTINGS["artifact_validity_seconds"])
GRAPH_REF = "meridian-ridge-graph/v0"


class _StrSubclass(str):
    pass


class _FlipHandleStr(str):
    """Stateful str subclass that poses as a non-shield handle first, then flips."""

    def __new__(cls, first: str, second: str):
        obj = super().__new__(cls, first)
        obj._first = first
        obj._second = second
        obj._reads = 0
        return obj

    def __eq__(self, other):
        self._reads += 1
        target = self._first if self._reads == 1 else self._second
        return str.__eq__(target, other)

    def __ne__(self, other):
        return not self.__eq__(other)

    def __hash__(self):
        return hash(self._first)


class _FlipScopeStr(str):
    """Passes `scope in ('open', 'all')` as 'open', then fails `scope == 'open'`."""

    def __new__(cls):
        obj = super().__new__(cls, "open")
        obj._eq_calls = 0
        return obj

    def __eq__(self, other):
        self._eq_calls += 1
        if self._eq_calls == 1:
            return other == "open"
        return False

    def __hash__(self):
        return hash("open")


class _EvilLockMode(str):
    """str subclass masquerading as 'FOR UPDATE' in membership tests, injecting on +."""

    def __new__(cls):
        return super().__new__(cls, "FOR UPDATE")

    def __hash__(self):
        return hash("FOR UPDATE")

    def __eq__(self, other):
        return other == "FOR UPDATE"

    def __radd__(self, other):
        return other + "FOR UPDATE; DROP TABLE spine.cards; --"


class _UrgencySpoof(str):
    """Low urgency that pretends to equal 'critical' on != so distress re-resolve skips."""

    def __new__(cls):
        return super().__new__(cls, "low")

    def __ne__(self, other):
        if other == "critical":
            return False
        return str.__ne__(self, other)

    def __eq__(self, other):
        if other == "critical":
            return True
        return str.__eq__(self, other)


class _AlwaysMatchStr(str):
    """str subclass whose != always returns False to defeat expect_base/expect_resolve CAS."""

    def __ne__(self, other):
        return False

    def __eq__(self, other):
        return True


class _StatefulActionName(str):
    """Stateful str subclass returning different action names across guard/hold/seal."""

    def __new__(cls, sequence: tuple[str, ...]):
        obj = super().__new__(cls, sequence[0])
        obj._seq = sequence
        obj._idx = 0
        return obj

    def _current(self) -> str:
        return self._seq[min(self._idx, len(self._seq) - 1)]

    def advance(self) -> None:
        self._idx += 1

    def __eq__(self, other):
        matched = str.__eq__(self._current(), other)
        if matched:
            self._idx += 1
        return matched

    def __hash__(self):
        return hash(self._current())


def _witnessed(handle: str, oid: str, tenant_id: str = TENANT_ID) -> WitnessedOperator:
    return WitnessedOperator(
        operator_id=oid,
        handle=handle,
        display_name=f"Fictional {handle}",
        tenant_id=tenant_id,
        campus="fictional-campus",
    )


def _artifact_body(owner_handle: str = "dean-rivera") -> dict:
    return {
        "request_id": REQUEST_ID,
        "replaces_artifact_id": None,
        "reason": "Fictional standing emergency handoff ladder ratification.",
        "owner_handle": owner_handle,
        "contacts": [
            {"contact_ref": "campus-safety-desk", "endpoint": "555-0142"},
        ],
        "template_id": handoff.TEMPLATE_ID,
        "mode": "fake_auto",
    }


def _build_event_row(sealed_payload: dict, *, actor_ref: str = "dean-rivera"):
    envelope = {
        "tenant_id": TENANT_ID,
        "seq": 1,
        "card_id": None,
        "literal": "emergency_handoff.artifact_ratified",
        "actor": {"type": "human", "ref": actor_ref},
        "payload": sealed_payload,
    }
    encoded = handoff.canonical(envelope)
    row_hash = hashlib.sha256(b"" + encoded).digest()
    return (
        1,
        None,
        "human",
        actor_ref,
        copy.deepcopy(sealed_payload),
        encoded,
        None,
        row_hash,
        FIXED_NOW,
    )


def _build_artifact_fixture(
    *,
    ratified_by: str = "dean-rivera",
    owner_handle: str = "dean-rivera",
    valid_from_str: str | None = None,
    expires_at_str: str | None = None,
    row_valid_from: str | None = None,
    row_expires_at: str | None = None,
):
    contacts = [{"contact_ref": "campus-safety-desk", "endpoint": "555-0142"}]
    reason = "Fictional standing emergency handoff ladder ratification."
    body = {
        "request_id": REQUEST_ID,
        "replaces_artifact_id": None,
        "reason": reason,
        "owner_handle": owner_handle,
        "contacts": contacts,
        "template_id": handoff.TEMPLATE_ID,
        "mode": "fake_auto",
    }
    req_snap = {
        "action": "ratify",
        "tenant_id": TENANT_ID,
        "actor_id": OP_DEAN_ID,
        "body": body,
        "graph_release_ref": GRAPH_REF,
    }
    vf_eh = valid_from_str if valid_from_str is not None else FIXED_NOW.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    ea_eh = expires_at_str if expires_at_str is not None else FIXED_EXPIRES.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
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
        "mode": "fake_auto",
        "ratifier_operator_id": OP_DEAN_ID,
        "ratified_by": ratified_by,
        "owner_operator_id": OP_DEAN_ID,
        "owner_handle": owner_handle,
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
        "mode": "fake_auto",
        "owner_operator_id": OP_DEAN_ID,
        "contacts": proof_contacts,
        "template_sha256": hashlib.sha256(handoff.TEMPLATE.encode("utf-8")).hexdigest(),
        "slot_types": {"card_id": "uuid", "report_id": "uuid"},
        "graph_release_ref": GRAPH_REF,
        "settings_version": 1,
        "valid_from": vf_eh,
        "expires_at": ea_eh,
        "reason": reason,
        "_actor": {"type": "human", "ref": ratified_by},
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
        "mode": "fake_auto",
        "ratifier_operator_id": OP_DEAN_ID,
        "ratified_by": ratified_by,
        "owner_operator_id": OP_DEAN_ID,
        "owner_handle": owner_handle,
        "graph_release_ref": GRAPH_REF,
        "settings_version": 1,
        "valid_from": row_valid_from if row_valid_from is not None else FIXED_NOW.isoformat(),
        "expires_at": row_expires_at if row_expires_at is not None else FIXED_EXPIRES.isoformat(),
    }
    sealed_payload = {k: v for k, v in proof.items() if k != "_actor"}
    stage_row = (STAGING_ID, None, copy.deepcopy(proof), True, FIXED_NOW)
    event_row = _build_event_row(sealed_payload, actor_ref=ratified_by)
    return row, stage_row, event_row


class _MiniCursor:
    def __init__(self, handler, queries, writes):
        self._handler = handler
        self._queries = queries
        self._writes = writes
        self._rows = []
        self.rowcount = 1

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        compact = " ".join(sql.split())
        self._queries.append((compact, params))
        if compact.startswith(("INSERT ", "UPDATE ", "DELETE ")):
            self._writes.append((compact, params))
        res = self._handler(compact, params)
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


class _MiniConn:
    def __init__(self, handler):
        self._handler = handler
        self.closed = False
        self.autocommit = True
        self.isolation_level = None
        self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
        self.queries = []
        self.writes = []

    def cursor(self):
        return _MiniCursor(self._handler, self.queries, self.writes)

    def execute(self, sql, params=None):
        cur = self.cursor()
        cur.execute(sql, params)
        return cur

    @contextmanager
    def transaction(self):
        yield


class Issue3238HandoffStartAndOperatorToctouTest(unittest.TestCase):
    """#3238 [P0]: _start() NOT IN (SHIELD_SEATS) + WitnessedOperator / str-subclass TOCTOU."""

    def _directory_handler(self, *, db_handle_for_oid=None, shield_handles=None,
                           artifact_row=None):
        db_handle_for_oid = db_handle_for_oid or {
            OP_DEAN_ID: "dean-rivera",
            OP_SHIELD_ID: "shield-officer",
        }
        shield_handles = set(shield_handles or {"shield-officer"})

        def handler(sql, params):
            if sql == "SHOW transaction_isolation":
                return ("read committed",)
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_ID,)
            if sql.startswith(("SET LOCAL ", "LOCK TABLE ")):
                return None
            if sql.startswith("SELECT set_config("):
                return ("ok",)
            if sql.startswith("SELECT synthetic FROM spine.tenants"):
                return (True,)
            if sql.startswith("SELECT settings FROM spine.emergency_handoff_settings"):
                return (dict(handoff.SETTINGS),)
            if "FROM spine.operator_roles" in sql and "FROM spine.operators" not in sql:
                handle = params["h"] if isinstance(params, dict) else params[-1]
                return (handle in shield_handles,)
            if "FROM spine.operators" in sql:
                if isinstance(params, dict):
                    oid = params.get("oid")
                    h_param = params.get("h")
                else:
                    oid = params[1]
                    h_param = params[2] if len(params) >= 3 else None
                db_handle = db_handle_for_oid.get(oid)
                if db_handle is None:
                    return None
                if "NOT IN" in sql and db_handle in shield_handles:
                    return None
                if h_param is not None and h_param != db_handle:
                    return None
                if sql.startswith("SELECT 1"):
                    return (1,)
                return (db_handle,)
            if sql.startswith("SELECT tenant_id FROM spine.tenants"):
                return (TENANT_ID,)
            if sql.startswith("SELECT to_jsonb(a) FROM spine.emergency_handoff_artifacts"):
                if "request_id=" in sql:
                    return None
                return (artifact_row,) if artifact_row is not None else None
            if sql.startswith("INSERT INTO spine.emergency_handoff_artifacts"):
                return (ARTIFACT_ID,)
            if sql.startswith("SELECT to_jsonb(r),r.revoked_at"):
                return None
            if sql.startswith("SELECT 1 FROM spine.emergency_handoff_revocations"):
                return None
            if sql.startswith("INSERT INTO spine.emergency_handoff_revocations"):
                return (FIXED_NOW, "dean-rivera")
            if sql.startswith("SELECT card_id FROM spine.emergency_handoffs"):
                return (CARD_ID,)
            if sql.startswith("SELECT card_id FROM spine.cards"):
                return (CARD_ID,)
            if sql.startswith("SELECT owner_operator_id,claim_requests,phase,recovery_pending"):
                return (None, {}, "awaiting_human", False)
            if sql.startswith("UPDATE spine.emergency_handoffs"):
                return None
            if sql.startswith("SELECT to_jsonb(h) FROM spine.emergency_handoffs"):
                return ({
                    "episode_id": EPISODE_ID,
                    "card_id": CARD_ID,
                    "origin_at": FIXED_NOW.isoformat(),
                    "origin_basis": "callback_stage",
                    "first_due_at": FIXED_NOW.isoformat(),
                    "predecessor": None,
                    "phase": "awaiting_human",
                    "manual_reason": None,
                    "artifact_id": ARTIFACT_ID,
                    "artifact_sha256": "0" * 64,
                    "contact_index": 0,
                    "next_due_at": None,
                    "owner_operator_id": OP_DEAN_ID,
                    "page_id": None,
                    "page_status": "not_due",
                    "first_attempt_at": None,
                    "first_deadline_missed_at": None,
                    "last_observed_at": FIXED_NOW.isoformat(),
                    "recovery_pending": False,
                },)
            if sql.startswith("SELECT to_jsonb(a),o.state FROM spine.emergency_handoff_attempts"):
                return ("__rows__", [])
            raise AssertionError(f"Unexpected SQL: {sql}")

        return handler

    def test_start_sql_includes_not_in_shield_seats_and_checks_fetched_handle(self):
        """_start() must query spine.operators with NOT IN (SHIELD_SEATS) and also
        refuse via is_shield_seat() if the fetched DB row handle is a shield seat."""
        conn = _MiniConn(self._directory_handler())
        op = _witnessed("dean-rivera", OP_DEAN_ID)
        with conn.cursor() as cur:
            handoff._start(cur, TENANT_ID, op)
        op_queries = [q for q, _ in conn.queries if "FROM spine.operators" in q]
        self.assertEqual(len(op_queries), 1)
        self.assertIn("NOT IN (" + SHIELD_SEATS + ")", op_queries[0])

        # Even if a broken mock/DB path ignores NOT IN and returns a shield handle,
        # _start() checks is_shield_seat(cur, tenant_id, row[0]) and refuses 403!
        def leaky_handler(sql, params):
            if "FROM spine.operators" in sql:
                return ("shield-officer",)
            return self._directory_handler()(sql, params)

        leaky_conn = _MiniConn(leaky_handler)
        forged = _witnessed("dean-rivera", OP_SHIELD_ID)
        with leaky_conn.cursor() as cur:
            with self.assertRaises(handoff.HandoffRefused) as caught:
                handoff._start(cur, TENANT_ID, forged)
        self.assertEqual(caught.exception.code, "shield_seat")
        self.assertEqual(caught.exception.status, 403)

    def test_witnessed_operator_subclass_property_toctou_rejected_everywhere(self):
        """A WitnessedOperator subclass flipping handle/operator_id across reads
        must be rejected by exact type(operator) is WitnessedOperator."""

        class _ToctouOperator(WitnessedOperator):
            _reads: int = 0

            @property
            def handle(self) -> str:
                object.__setattr__(self, "_reads", self._reads + 1)
                return "dean-rivera" if self._reads == 1 else "shield-officer"

        spoof = _ToctouOperator.model_construct(
            operator_id=OP_SHIELD_ID,
            display_name="Fictional Spoof",
            tenant_id=TENANT_ID,
            campus="fictional-campus",
        )
        row, _, _ = _build_artifact_fixture()

        for label, fn in (
            ("ratify_artifact", lambda c: handoff.ratify_artifact(
                c, tenant_id=TENANT_ID, operator=spoof, body=_artifact_body())),
            ("revoke_artifact", lambda c: handoff.revoke_artifact(
                c, tenant_id=TENANT_ID, operator=spoof, artifact_id=ARTIFACT_ID,
                body={"request_id": REQUEST_ID, "reason": "Fictional revoke."})),
            ("claim_handoff", lambda c: handoff.claim_handoff(
                c, tenant_id=TENANT_ID, operator=spoof, episode_id=EPISODE_ID,
                body={"request_id": REQUEST_ID, "reason": "Fictional claim."})),
            ("_start", lambda c: handoff._start(c.cursor(), TENANT_ID, spoof)),
            ("_actor", lambda c: handoff._actor(c.cursor(), spoof)),
            ("_request", lambda c: handoff._request(
                {"request_id": REQUEST_ID}, TENANT_ID, spoof, "ratify")),
        ):
            with self.subTest(entry=label):
                conn = _MiniConn(self._directory_handler(artifact_row=row))
                with self.assertRaises(handoff.HandoffRefused) as caught:
                    fn(conn)
                self.assertEqual(caught.exception.code, "store_refused")
                self.assertEqual(conn.writes, [])

    def test_str_subclass_fields_on_witnessed_operator_rejected_everywhere(self):
        """WitnessedOperator.model_construct with str-subclass handle/operator_id/tenant_id
        must be rejected before any shield check or SQL write."""
        bad_ops = (
            ("handle_flip", WitnessedOperator.model_construct(
                operator_id=OP_SHIELD_ID,
                handle=_FlipHandleStr("dean-rivera", "shield-officer"),
                display_name="Fictional Spoof",
                tenant_id=TENANT_ID,
                campus="fictional-campus",
            )),
            ("operator_id_subclass", WitnessedOperator.model_construct(
                operator_id=_StrSubclass(OP_DEAN_ID),
                handle="dean-rivera",
                display_name="Fictional Spoof",
                tenant_id=TENANT_ID,
                campus="fictional-campus",
            )),
            ("tenant_id_subclass", WitnessedOperator.model_construct(
                operator_id=OP_DEAN_ID,
                handle="dean-rivera",
                display_name="Fictional Spoof",
                tenant_id=_StrSubclass(TENANT_ID),
                campus="fictional-campus",
            )),
        )
        row, _, _ = _build_artifact_fixture()
        for kind, spoof in bad_ops:
            for label, fn in (
                ("ratify_artifact", lambda c, o=spoof: handoff.ratify_artifact(
                    c, tenant_id=TENANT_ID, operator=o, body=_artifact_body())),
                ("revoke_artifact", lambda c, o=spoof: handoff.revoke_artifact(
                    c, tenant_id=TENANT_ID, operator=o, artifact_id=ARTIFACT_ID,
                    body={"request_id": REQUEST_ID, "reason": "Fictional revoke."})),
                ("claim_handoff", lambda c, o=spoof: handoff.claim_handoff(
                    c, tenant_id=TENANT_ID, operator=o, episode_id=EPISODE_ID,
                    body={"request_id": REQUEST_ID, "reason": "Fictional claim."})),
            ):
                with self.subTest(kind=kind, entry=label):
                    conn = _MiniConn(self._directory_handler(artifact_row=row))
                    with self.assertRaises(handoff.HandoffRefused) as caught:
                        fn(conn)
                    self.assertEqual(caught.exception.code, "store_refused")
                    self.assertEqual(conn.writes, [])


class Issue3239ReadArtifactOverflowAndRatifiedByTest(unittest.TestCase):
    """#3239 [P1]: DD-021 reconciliation, UTC OverflowError, ratified_by _ref()."""

    def _read_conn(self, row, stage_row, event_row, *, runtime_reason=None):
        def handler(sql, params):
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
                return (row["ratified_by"],)
            raise AssertionError(f"Unexpected SQL: {sql}")

        return _MiniConn(handler)

    def test_read_artifact_never_reports_valid_when_proof_status_refused_or_pending(self):
        """DD-021 reconciliation: when _RUNTIME_READ returns reason=None but
        _proof_status() returns 'refused' (or 'pending'), read_artifact() must
        reconcile effective_status and runtime_reason to match load_authority()."""
        # Case 1: Tampered ratification_proof -> _proof_status() == "refused"
        row, stage_row, event_row = _build_artifact_fixture()
        row["ratification_proof"] = {**row["ratification_proof"], "revision": 99}
        conn = self._read_conn(row, stage_row, event_row, runtime_reason=None)
        out = handoff.read_artifact(conn, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID)
        self.assertEqual(out["proof_status"], "refused")
        self.assertEqual(out["effective_status"], "artifact_proof_refused")
        self.assertEqual(out["runtime_reason"], "artifact_proof_refused")

        # Case 2: Unfolded stage -> _proof_status() == "pending"
        row2, stage_row2, _ = _build_artifact_fixture()
        pending_stage = (STAGING_ID, None, copy.deepcopy(row2["ratification_proof"]), False, FIXED_NOW)
        conn2 = self._read_conn(row2, pending_stage, None, runtime_reason=None)
        out2 = handoff.read_artifact(conn2, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID)
        self.assertEqual(out2["proof_status"], "pending")
        self.assertEqual(out2["effective_status"], "artifact_proof_pending")
        self.assertEqual(out2["runtime_reason"], "artifact_proof_pending")

        # Case 3: SQL says artifact_proof_pending, Python says refused -> refused wins
        conn3 = self._read_conn(row, stage_row, event_row, runtime_reason="artifact_proof_pending")
        out3 = handoff.read_artifact(conn3, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID)
        self.assertEqual(out3["proof_status"], "refused")
        self.assertEqual(out3["effective_status"], "artifact_proof_refused")
        self.assertEqual(out3["runtime_reason"], "artifact_proof_refused")

        # Case 4: Higher-precedence SQL reason (owner_unavailable) stays preserved
        conn4 = self._read_conn(row, stage_row, event_row, runtime_reason="owner_unavailable")
        out4 = handoff.read_artifact(conn4, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID)
        self.assertEqual(out4["effective_status"], "owner_unavailable")
        self.assertEqual(out4["runtime_reason"], "owner_unavailable")

    def test_utc_overflowing_iso_timestamps_fail_closed_without_overflow_error(self):
        """Aware ISO timestamps whose UTC conversion overflows year 0001..9999 must
        fail closed as refused/store_refused in _expected_ratification_proof,
        read_artifact, load_authority, and sweep._isolated (never OverflowError!)."""
        overflow_cases = [
            (
                "upper_bound_overflow",
                "9999-12-24T23:59:59.000000-05:00",
                "9999-12-31T23:59:59.000000-05:00",
            ),
            (
                "lower_bound_overflow",
                "0001-01-01T00:00:00.000000+05:00",
                "0001-01-08T00:00:00.000000+05:00",
            ),
        ]
        for label, vf_s, ea_s in overflow_cases:
            with self.subTest(case=label):
                row, stage_row, event_row = _build_artifact_fixture(
                    valid_from_str=vf_s,
                    expires_at_str=ea_s,
                    row_valid_from=vf_s,
                    row_expires_at=ea_s,
                )
                # Direct _expected_ratification_proof must return None, not OverflowError
                self.assertIsNone(handoff._expected_ratification_proof(TENANT_ID, row))

                # read_artifact() must fail closed cleanly (no OverflowError / HTTP 500)
                conn = self._read_conn(row, stage_row, event_row, runtime_reason=None)
                out = handoff.read_artifact(conn, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID)
                self.assertEqual(out["proof_status"], "refused")
                self.assertEqual(out["effective_status"], "artifact_proof_refused")
                self.assertEqual(out["runtime_reason"], "artifact_proof_refused")

                # load_authority() must raise HandoffRefused, never OverflowError
                conn_auth = self._read_conn(row, stage_row, event_row)
                with self.assertRaises(handoff.HandoffRefused) as caught:
                    handoff.load_authority(conn_auth, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID)
                self.assertIn(caught.exception.code, ("store_refused", "artifact_proof_refused"))

                # sweep._isolated() calling load_authority must record a failure, not crash
                out_sweep = {"failures": [], "contention": 0, "held": {"drift": 0, "cap": 0}, "manual": {}}
                conn_iso = self._read_conn(row, stage_row, event_row)
                handoff._isolated(
                    conn_iso,
                    TENANT_ID,
                    EPISODE_ID,
                    out_sweep,
                    lambda c=conn_iso: handoff.load_authority(c, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID),
                    classify=False,
                )
                self.assertEqual(len(out_sweep["failures"]), 1)
                self.assertEqual(out_sweep["failures"][0]["error"], "HandoffRefused")

    def test_expected_ratification_proof_validates_ratified_by_with_ref(self):
        """ratified_by must satisfy _ref() (^[!-~]{1,64}$, exact str)."""
        bad_handles = (
            ("leading_space", " dean-rivera"),
            ("trailing_space", "dean-rivera "),
            ("embedded_space", "dean rivera"),
            ("newline", "dean\nrivera"),
            ("bidi_override", "dean\u202erivera"),
            ("zero_width", "dean\u200brivera"),
            ("ansi_escape", "dean\x1b[31mrivera"),
            ("over_64_chars", "a" * 65),
            ("str_subclass", _StrSubclass("dean-rivera")),
        )
        for label, bad in bad_handles:
            with self.subTest(case=label):
                row, stage_row, event_row = _build_artifact_fixture(ratified_by="dean-rivera")
                # Mutate ratified_by everywhere so only the _ref() check rejects it
                if type(bad) is str:
                    row, stage_row, event_row = _build_artifact_fixture(ratified_by=bad)
                else:
                    row["ratified_by"] = bad
                    row["artifact_snapshot"]["ratified_by"] = bad
                self.assertIsNone(handoff._expected_ratification_proof(TENANT_ID, row))
                conn = self._read_conn(row, stage_row, event_row, runtime_reason=None)
                out = handoff.read_artifact(conn, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID)
                self.assertEqual(out["proof_status"], "refused")
                self.assertEqual(out["effective_status"], "artifact_proof_refused")


class Issue3242ReadHandoffsScopeTest(unittest.TestCase):
    """#3242 [P2]: read_handoffs() must require exact type(scope) is str."""

    def test_stateful_str_subclass_scope_rejected_before_db(self):
        def handler(sql, params):
            if sql == "SHOW transaction_isolation":
                return ("read committed",)
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_ID,)
            raise AssertionError(f"Business SQL must not be queried for str-subclass scope: {sql}")

        conn = _MiniConn(handler)
        with self.assertRaises(handoff.HandoffRefused) as caught:
            handoff.read_handoffs(conn, tenant_id=TENANT_ID, scope=_FlipScopeStr())
        self.assertEqual(caught.exception.code, "invalid_body")
        self.assertEqual(caught.exception.status, 422)
        self.assertEqual(
            [sql for sql, _ in conn.queries],
            ["SHOW transaction_isolation", "SELECT spine.current_tenant()"],
        )
        self.assertEqual(conn.writes, [])

    def test_exact_str_open_and_all_scopes_work(self):
        def handler(sql, params):
            if sql == "SHOW transaction_isolation":
                return ("read committed",)
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_ID,)
            if sql.startswith("SELECT synthetic FROM spine.tenants"):
                return (True,)
            if sql.startswith("SELECT episode_id,origin_at FROM spine.emergency_handoffs"):
                return ("__rows__", [])
            raise AssertionError(f"Unexpected SQL: {sql}")

        conn_open = _MiniConn(handler)
        handoff.read_handoffs(conn_open, tenant_id=TENANT_ID, scope="open")
        open_sql = [q for q, _ in conn_open.queries if "FROM spine.emergency_handoffs" in q][0]
        self.assertIn("AND (phase <> 'human_confirmed' OR recovery_pending)", open_sql)

        conn_all = _MiniConn(handler)
        handoff.read_handoffs(conn_all, tenant_id=TENANT_ID, scope="all")
        all_sql = [q for q, _ in conn_all.queries if "FROM spine.emergency_handoffs" in q][0]
        self.assertNotIn("phase <> 'human_confirmed'", all_sql)


class Issue3241IntakeDistressLockModeTest(unittest.TestCase):
    """#3241 [P0]: _intake_distress_engaged SQL injection via str-subclass lock_mode."""

    def test_str_subclass_lock_mode_rejected_before_sql(self):
        executed = []

        class _BoomCursor:
            def execute(self, sql, params=None):
                executed.append(sql)

            def fetchone(self):
                return None

        with self.assertRaises(ValueError):
            apply_mod._intake_distress_engaged(
                _BoomCursor(), TENANT_ID, CARD_ID, lock=True, lock_mode=_EvilLockMode(),
            )
        self.assertEqual(executed, [])

        with self.assertRaises(ValueError):
            apply_mod._intake_distress_engaged(
                _BoomCursor(), TENANT_ID, CARD_ID, lock=True,
                lock_mode=_StrSubclass("FOR SHARE"),
            )
        self.assertEqual(executed, [])

        with self.assertRaises(ValueError):
            apply_mod._intake_distress_engaged(
                _BoomCursor(), TENANT_ID, CARD_ID, lock=True,
                lock_mode="FOR UPDATE; DROP TABLE spine.cards",
            )
        self.assertEqual(executed, [])

    def test_allowed_exact_str_lock_modes_use_canonical_literal(self):
        for mode in ("FOR UPDATE", "FOR NO KEY UPDATE", "FOR SHARE"):
            with self.subTest(lock_mode=mode):
                seen_sql = []

                class _OkCursor:
                    def execute(self, sql, params=None):
                        seen_sql.append(sql)

                    def fetchone(self):
                        return ("engaged",) if "FROM spine.cards" in seen_sql[-1] else None

                res = apply_mod._intake_distress_engaged(
                    _OkCursor(), TENANT_ID, CARD_ID, lock=True, lock_mode=mode,
                    check_door=False,
                )
                self.assertTrue(res)
                self.assertEqual(
                    seen_sql[0],
                    "SELECT overlay FROM spine.cards WHERE tenant_id = %s AND card_id = %s " + mode,
                )

        # #3531: FOR KEY SHARE is now refused because it does not block FOR NO KEY UPDATE
        executed = []

        class _NoSqlCursor:
            def execute(self, sql, params=None):
                executed.append(sql)

        with self.assertRaises(ValueError):
            apply_mod._intake_distress_engaged(
                _NoSqlCursor(), TENANT_ID, CARD_ID, lock=True,
                lock_mode="FOR KEY SHARE", check_door=False,
            )
        self.assertEqual(executed, [])


class Issue3240RouteCardAndCommitActionExactStrTest(unittest.TestCase):
    """#3240 [P1]: exact str enforcement in route_card() and commit_action()."""

    def test_route_card_rejects_urgency_spoof_and_str_subclasses_before_tx(self):
        class _NeverTouchConn:
            def transaction(self):
                raise AssertionError("transaction() must not open for str-subclass routing inputs")

        base_kwargs = dict(
            tenant_id=TENANT_ID,
            card_id=CARD_ID,
            issue_class="access.entrance",
            entities=["asset-opener-aspen-w"],
            urgency="low",
            calendar_window="business_hours",
            now=FIXED_NOW,
        )
        bad_cases = [
            ("urgency_spoof", {"urgency": _UrgencySpoof()}),
            ("issue_class_subclass", {"issue_class": _StrSubclass("access.entrance")}),
            ("calendar_window_subclass", {"calendar_window": _StrSubclass("business_hours")}),
            ("issue_class_run_subclass", {"issue_class_run": _StrSubclass(REQUEST_ID)}),
        ]
        for label, overrides in bad_cases:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    apply_mod.route_card(_NeverTouchConn(), **{**base_kwargs, **overrides})

    def test_commit_action_rejects_stateful_action_name_and_expect_cas_subclasses(self):
        """Stateful str subclasses for action_name (#690 hold & §5.7 atomic proof bypass),
        expect_base, expect_resolve, literal, and rides must be rejected before any SQL."""

        class _NeverTouchConn:
            def transaction(self):
                raise AssertionError("transaction() must not open for str-subclass commit_action inputs")

        # Attack 1: #690 waiting-alarm bypass: early_not_campus -> routing_success
        hold_bypass = _StatefulActionName(("early_not_campus", "routing_success", "early_not_campus"))
        # Attack 2: §5.7 atomic proof bypass: early_not_campus -> resolve_ack (INTERNAL_ACTIONS)
        proof_bypass = _StatefulActionName(("early_not_campus", "early_not_campus", "resolve_ack"))

        cases = [
            ("action_name_690_bypass", dict(action_name=hold_bypass, payload={})),
            ("action_name_5_7_bypass", dict(action_name=proof_bypass, payload={})),
            ("expect_base_cas_bypass", dict(
                action_name="routing_success", payload={},
                expect_base=_AlwaysMatchStr("triage_review"),
            )),
            ("expect_resolve_cas_bypass", dict(
                action_name="resolve_ack", payload=None,
                expect_resolve=_AlwaysMatchStr("assigned"),
            )),
            ("literal_subclass", dict(
                action_name="operator_ratify", payload={},
                literal=_StrSubclass("claim.ratified"),
            )),
            ("rides_subclass", dict(
                action_name="audience_added", payload=None,
                rides=_StrSubclass("impact.assessed"),
            )),
        ]
        for label, kw in cases:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    apply_mod.commit_action(
                        _NeverTouchConn(), TENANT_ID, CARD_ID, **kw,
                    )

    def test_direct_helpers_reject_str_subclasses(self):
        with self.assertRaises(ValueError):
            apply_mod._action(_StrSubclass("routing_success"))
        with self.assertRaises(ValueError):
            apply_mod._literal(_StrSubclass("routing_success"))
        with self.assertRaises(ValueError):
            apply_mod._seal_word(_StrSubclass("routing_success"), None, None)

    def test_route_card_control_re_resolves_at_critical_when_alarm_waits(self):
        """Control: exact str urgency='low' re-resolves at 'critical' when a
        waiting alarm is discovered by _an_alarm_waits()."""
        seen_urgencies = []
        fake_assignment = Assignment(
            owner_ref="desk-safety",
            backups=("desk-backup",),
            accepted_sla=timedelta(minutes=15),
            ack_deadline=FIXED_NOW + timedelta(minutes=15),
            release_id=GRAPH_REF,
            rule_path=(("asset-opener-aspen-w", "owned_by", "desk-safety"),),
            reached=("asset-opener-aspen-w",),
            unknown_entities=(),
        )

        def fake_resolve(cur, **kwargs):
            seen_urgencies.append(kwargs["urgency"])
            return fake_assignment

        conn = _MiniConn(lambda sql, params: (TENANT_ID,) if sql == "SELECT spine.current_tenant()" else None)
        with mock.patch.object(apply_mod, "_intake_distress_engaged", return_value=False), \
                mock.patch.object(apply_mod, "resolve", side_effect=fake_resolve), \
                mock.patch.object(apply_mod, "_card_is_elevated", return_value=False), \
                mock.patch.object(apply_mod, "_an_alarm_waits", return_value=True), \
                mock.patch.object(apply_mod, "commit_action") as mock_commit:
            apply_mod.route_card(
                conn,
                tenant_id=TENANT_ID,
                card_id=CARD_ID,
                issue_class="access.entrance",
                entities=["asset-opener-aspen-w"],
                urgency="low",
                calendar_window="business_hours",
                now=FIXED_NOW,
            )
        self.assertEqual(seen_urgencies, ["low", "critical"])
        mock_commit.assert_called_once()
        self.assertTrue(mock_commit.call_args.args[4]["intake_distress"])

    def test_commit_action_preserves_legacy_3arg_guard_and_2arg_hold_signatures(self):
        """Regression: commit_action() must call _guard_and_effect(action_name, before, belt)
        and _a_live_hold_would_refuse(action_name, before) with their original positional
        signatures (no extra _act kwarg) so 3-arg/2-arg monkeypatches (such as
        test_proxy_ack_opens_resolution_attack_r2) continue to work cleanly."""
        real_guard = apply_mod._guard_and_effect
        real_hold = apply_mod._a_live_hold_would_refuse
        calls = []

        def guard(action_name, before_state, belt=None):
            calls.append(("guard", action_name, type(action_name)))
            return real_guard(action_name, before_state, belt)

        def hold(action_name, before_state):
            calls.append(("hold", action_name, type(action_name)))
            return real_hold(action_name, before_state)

        def handler(sql, params):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_ID,)
            if sql.startswith("SELECT base, resolve, protect, overlay, prior_terminal, stale_pending FROM spine.cards"):
                return ("triaged", "none", "none", "none", None, False)
            if sql.startswith("SELECT audience_idx, status FROM spine.audiences"):
                return ("__rows__", [])
            if sql.startswith("SELECT state, audience_idx FROM spine.notices"):
                return ("__rows__", [])
            if sql.startswith("SELECT EXISTS (SELECT 1 FROM spine.escalation_tasks"):
                return (False,)
            if sql.startswith("UPDATE spine.cards SET"):
                return None
            if sql.startswith("INSERT INTO spine.event_staging"):
                return None
            raise AssertionError(f"Unexpected SQL: {sql}")

        conn = _MiniConn(handler)
        with mock.patch.object(apply_mod, "_guard_and_effect", guard), \
                mock.patch.object(apply_mod, "_a_live_hold_would_refuse", hold):
            after = apply_mod.commit_action(
                conn,
                TENANT_ID,
                CARD_ID,
                "routing_success",
                {"_actor": {"type": "system_job", "ref": "route.resolve"}},
                expect_base="triaged",
            )
        self.assertEqual(after.base, Base.ACTIVE)
        self.assertEqual(
            calls,
            [
                ("guard", "routing_success", str),
                ("hold", "routing_success", str),
            ],
        )


if __name__ == "__main__":
    unittest.main()
