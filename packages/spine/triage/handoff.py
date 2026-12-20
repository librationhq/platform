"""PR89 corrected Cut B: fictional standing authority, without a handoff performer.

The HTTP route witnesses a directory session. Neither a Python object nor a
GUC authenticates that session against a hostile holder of application SQL
credentials. Schema guards bind valid actors, immutable snapshots and atomic
proof; they are not cryptographic HTTP-session provenance. ~~No provider,
discover/sweep, retry, clock firing or dispatch is implemented in this cut.~~
RETIRED by Cut C (PR-117, 2026-09-29): `sweep`, at the end of this module, is
the worker's performer — discovery, the non-dispatch transitions, intent, the
fence around the concrete fake's one call, and lookup-first recovery. Still no
provider and no broad retry; every decision reads the database's clock.
"""
from __future__ import annotations

import base64
import contextvars
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import json
import logging
from pathlib import Path
import re
import threading
import time
from types import MappingProxyType
from unittest.mock import NonCallableMock as _NonCallableMock
from uuid import UUID
import weakref

import psycopg

from packages.spine.api.session import WitnessedOperator
# Pass 5 writes pages with paging's own page writer and clock read, reused
# byte-identical (E-5); paging never imports this module (PR-125 R2).
from packages.spine.paging import _ack_minutes, _page
from packages.spine.reasons import has_visible_character, is_visible_single_line
from packages.spine.roles import (SHIELD_SEAT_MESSAGE, SHIELD_SEATS,
                                  SHIELD_SEATS_CORRELATED, is_shield_seat)
from packages.spine.tenancy import assert_session_tenant
from packages.spine.triage.handoff_fake import GovernedHandoffFake
from packages.spine.triage.release import UNRENDERED_MINUTES

log = logging.getLogger(__name__)

SCHEMA = "emergency-handoff/v1"
TEMPLATE_ID = "fictional_referral_v1"
TEMPLATE = ("Fictional emergency handoff for card {card_id}; report {report_id}. "
            "Use the campus manual safety protocol.")
SETTINGS = MappingProxyType({
    "first_deadline_seconds": 60, "next_contact_seconds": 60,
    "artifact_validity_seconds": 604800, "lease_seconds": 10,
    "permit_entry_seconds": 10, "callback_budget_ms": 1000,
    "queue_age_seconds": 60, "rolling_window_seconds": 60,
    "reservation_horizon_seconds": 70, "max_starts": 10,
    "batch_limit": 20, "lock_timeout_ms": 250,
    "statement_timeout_ms": 2000, "fake_busy_timeout_ms": 100,
})
# This is a supported-version shape, NOT a second mutable policy store.
# The operative values are read from the immutable database version row.
_CANONICAL_HEX_RE = re.compile(r"(?:[0-9a-f]{2})+")


def _canonical_hex_bytes(value) -> bytes | None:
    if type(value) is not str or _CANONICAL_HEX_RE.fullmatch(value) is None:
        return None
    return bytes.fromhex(value)


def _as_bytes(value) -> bytes | None:
    t = type(value)
    if t is bytes:
        return value
    if t is bytearray or t is memoryview:
        return bytes(value)
    return None


class HandoffRefused(ValueError):
    def __init__(self, code: str, message: str, status: int = 409):
        super().__init__(message)
        self.code, self.status = code, status


def _fail(code, message, status=409):
    raise HandoffRefused(code, message, status)


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            _fail("invalid_body", "Duplicate JSON keys are refused.", 422)
        result[key] = value
    return result


def _constant(_):
    _fail("invalid_body", "Nonfinite JSON numbers are refused.", 422)


def _json_tree(value, depth=0):
    if depth > 16:
        _fail("invalid_body", "JSON nesting exceeds this contract.", 422)
    if value is None or type(value) is bool or type(value) is int:
        return
    if type(value) is str:
        try:
            value.encode("utf-8")
        except UnicodeError:
            _fail("invalid_body", "Text must be valid Unicode.", 422)
        if "\x00" in value:
            _fail("invalid_body", "Text contains a NUL character.", 422)
        return
    if type(value) is list:
        for item in value:
            _json_tree(item, depth + 1)
        return
    if type(value) is dict and all(type(k) is str for k in value):
        for key, item in value.items():
            _json_tree(key, depth + 1)
            _json_tree(item, depth + 1)
        return
    _fail("invalid_body", "Only the contract's strict JSON types are accepted.", 422)


def canonical(value) -> bytes:
    _json_tree(value)
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode("utf-8")


def parse_body(raw: bytes) -> dict:
    if type(raw) is not bytes or len(raw) > 16384:
        _fail("invalid_body", "The handoff request is too large.", 422)
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs,
                           parse_constant=_constant)
    except (ValueError, UnicodeError, RecursionError) as exc:
        if isinstance(exc, HandoffRefused):
            raise
        _fail("invalid_body", "The request must be strict JSON.", 422)
    _json_tree(value)
    if type(value) is not dict:
        _fail("invalid_body", "The request must be a JSON object.", 422)
    return value


def _keys(body, names):
    if (type(body) is not dict
            or not all(type(k) is str for k in body)
            or set(body) != set(names)):
        _fail("invalid_body", "Request fields do not match this act.", 422)


def _uuid(value, *, allow_uuid: bool = False):
    if allow_uuid and type(value) is UUID:
        try:
            raw = str(value)
            parsed = str(UUID(raw))
        except (ValueError, AttributeError, TypeError, OverflowError):
            _fail("invalid_body", "An identifier must be a UUID string.", 422)
        if type(raw) is not str or parsed != raw:
            _fail("invalid_body", "An identifier must be a UUID string.", 422)
        return parsed
    if type(value) is not str:
        _fail("invalid_body", "An identifier must be a UUID string.", 422)
    try:
        parsed = str(UUID(value))
        if parsed != value:
            _fail("invalid_body", "Identifiers must use canonical lowercase UUID spelling.", 422)
        return parsed
    except (ValueError, AttributeError, TypeError, OverflowError):
        _fail("invalid_body", "An identifier must be a UUID string.", 422)


def _ref(value):
    if type(value) is not str or re.fullmatch(r"[!-~]{1,64}", value) is None:
        _fail("invalid_body", "A reference must be bounded visible ASCII.", 422)
    return value


def _reason(value):
    if (type(value) is not str or not 1 <= len(value) <= 512
            or not has_visible_character(value)):
        _fail("invalid_body", "A visible reason is required.", 422)
    _json_tree(value)
    return value


def artifact_body(body):
    _keys(body, ("request_id", "replaces_artifact_id", "reason", "owner_handle",
                 "contacts", "template_id", "mode"))
    result = dict(body)
    result["request_id"] = _uuid(body["request_id"])
    previous = body["replaces_artifact_id"]
    result["replaces_artifact_id"] = None if previous is None else _uuid(previous)
    result["reason"] = _reason(body["reason"])
    result["owner_handle"] = _ref(body["owner_handle"])
    if type(body["template_id"]) is not str or body["template_id"] != TEMPLATE_ID:
        _fail("invalid_body", "Only the fictional reference template is supported.", 422)
    if type(body["mode"]) is not str or body["mode"] not in ("fake_auto", "human_relay"):
        _fail("invalid_body", "Unknown handoff mode.", 422)
    contacts = body["contacts"]
    if type(contacts) is not list or not 1 <= len(contacts) <= 4:
        _fail("invalid_body", "A ladder has one to four named fictional contacts.", 422)
    refs, endpoints, normalized = set(), set(), []
    for item in contacts:
        _keys(item, ("contact_ref", "endpoint"))
        ref = _ref(item["contact_ref"])
        endpoint = item["endpoint"]
        if type(endpoint) is not str or re.fullmatch(r"555-01[0-9]{2}", endpoint) is None:
            _fail("invalid_body", "Only reserved fictional endpoints are supported.", 422)
        if ref in refs or endpoint in endpoints:
            _fail("invalid_body", "Ladder contacts and endpoints must be unique.", 422)
        refs.add(ref)
        endpoints.add(endpoint)
        normalized.append({"contact_ref": ref, "endpoint": endpoint})
    result["contacts"] = normalized
    canonical(result)
    return result


def reason_body(body):
    _keys(body, ("request_id", "reason"))
    return {"request_id": _uuid(body["request_id"]), "reason": _reason(body["reason"])}


_TYPE_DIR = type.__dir__
_CONN_MISSING = object()
_CONN_UNREADABLE = object()


def _is_unittest_mock(obj: object) -> bool:
    return issubclass(type(obj), _NonCallableMock)


def _get_closed(obj: object) -> object:
    return obj.closed


def _get_broken(obj: object) -> object:
    return obj.broken


def _get_info(obj: object) -> object:
    return obj.info


def _get_tx_status(obj: object) -> object:
    return obj.transaction_status


def _read_conn_attr_safe(obj: object, reader, attr_name: str) -> object:
    """Read a connection/info attribute without raising; returns `_CONN_MISSING`
    only when genuinely absent on a plain stub or `unittest.mock` spec, and
    `_CONN_UNREADABLE` on any exception or declared/custom-hook `AttributeError`."""
    try:
        return reader(obj)
    except AttributeError as exc:
        type_names = _TYPE_DIR(type(obj))
        if attr_name in type_names or (
            not _is_unittest_mock(obj)
            and (
                "__getattr__" in type_names
                or exc.__traceback__.tb_next.tb_next is not None
            )
        ):
            return _CONN_UNREADABLE
        return _CONN_MISSING
    except Exception:
        return _CONN_UNREADABLE


def _conn_closed_or_broken(conn) -> bool:
    closed = _read_conn_attr_safe(conn, _get_closed, "closed")
    if closed is _CONN_UNREADABLE or closed is not False:
        return True
    broken = _read_conn_attr_safe(conn, _get_broken, "broken")
    return broken is _CONN_UNREADABLE or (
        broken is not False and broken is not _CONN_MISSING
    )


def _conn_unusable(conn) -> bool:
    if _conn_closed_or_broken(conn):
        return True
    info = _read_conn_attr_safe(conn, _get_info, "info")
    if info is _CONN_UNREADABLE or info is None or info is _CONN_MISSING:
        return True
    tx_status = _read_conn_attr_safe(info, _get_tx_status, "transaction_status")
    return tx_status is not psycopg.pq.TransactionStatus.IDLE


def _check_read_committed(cur_or_conn):
    row = cur_or_conn.execute("SHOW transaction_isolation").fetchone()
    if not row or type(row[0]) is not str or row[0] != "read committed":
        _fail("connection_contract", "This act requires READ COMMITTED.")


def _connection(conn):
    closed = getattr(conn, "closed", None)
    broken = getattr(conn, "broken", False)
    autocommit = getattr(conn, "autocommit", None)
    info = getattr(conn, "info", None)
    tx_status = getattr(info, "transaction_status", None) if info is not None else None
    if (closed is not False or broken is not False or autocommit is not True
            or tx_status is not psycopg.pq.TransactionStatus.IDLE):
        _fail("connection_contract", "This act requires an idle autocommit connection.")
    iso = getattr(conn, "isolation_level", None)
    if iso is not None and iso is not psycopg.IsolationLevel.READ_COMMITTED:
        _fail("connection_contract", "This act requires READ COMMITTED.")
    _check_read_committed(conn)


def _entry_tenant(conn, tenant_id) -> str:
    """Canonicalize `tenant_id`, verify the idle autocommit READ COMMITTED
    connection contract, and enforce `assert_session_tenant` strictly BEFORE
    any secondary argument validation or business SQL (#3425, #3426)."""
    tid = _uuid(tenant_id, allow_uuid=True)
    _connection(conn)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tid)
    return tid


def _has_shield_actor(cur, tenant_id, *operator_ids) -> bool:
    """True when any non-null `operator_id` in `operator_ids` maps to a seat in
    `roles.SHIELD_SEATS` on `tenant_id` (Ruling 140)."""
    oids = [str(oid) for oid in operator_ids if oid is not None]
    if not oids:
        return False
    cur.execute(
        "SELECT 1 FROM spine.operators o "
        "WHERE o.tenant_id = %(t)s AND o.operator_id = ANY(%(oids)s::uuid[]) "
        "AND o.handle IN (" + SHIELD_SEATS + ")",
        {"t": tenant_id, "oids": oids},
    )
    return cur.fetchone() is not None


def _fictional(cur, tenant_id):
    """The enclosure's one refusal: `_start` reads it under its table locks,
    and `sweep` at its entry before any nomination or write (PR-125 R1)."""
    cur.execute("SELECT synthetic FROM spine.tenants WHERE tenant_id=%s", (tenant_id,))
    row = cur.fetchone()
    if row is None or row[0] is not True:
        _fail("not_fictional", "This handoff unit serves the fictional enclosure only.")


def _witnessed_operator(operator, tenant_id: str) -> tuple[str, str]:
    """Verify exact ``WitnessedOperator`` type and snapshot primitive ``str``
    identity fields ONCE at entry so subclass properties or stateful ``str``
    subclasses cannot flip values across checks and SQL writes."""
    if type(operator) is not WitnessedOperator:
        _fail("store_refused", "This act requires its witnessed tenant operator.")
    op_tenant = operator.tenant_id
    actor_id = operator.operator_id
    actor_handle = operator.handle
    try:
        if _uuid(op_tenant) != tenant_id:
            _fail("store_refused", "This act requires its witnessed tenant operator.")
        return _uuid(actor_id), _ref(actor_handle)
    except HandoffRefused:
        _fail("store_refused", "This act requires its witnessed tenant operator.")


def _start(cur, tenant_id, operator=None, *, _actor_identity: tuple[str, str] | None = None):
    tenant_id = _uuid(tenant_id, allow_uuid=True)
    _check_read_committed(cur)
    assert_session_tenant(cur, tenant_id)
    cur.execute("SET LOCAL TIME ZONE 'UTC'")
    cur.execute("SET LOCAL lock_timeout = '250ms'")
    cur.execute("SET LOCAL statement_timeout = '2000ms'")
    # All writers take table locks in the contract's order, before row locks.
    for table in ("emergency_handoff_settings", "send_policy", "tenant_send_freeze",
                  "releases", "graph_releases", "operators", "operator_roles", "tenants"):
        cur.execute("LOCK TABLE spine." + table + " IN SHARE MODE")
    _fictional(cur, tenant_id)
    if _actor_identity is not None or operator is not None:
        if _actor_identity is not None:
            actor_id, actor_handle = _actor_identity
            if type(actor_id) is not str or type(actor_handle) is not str:
                _fail("store_refused", "This act requires its witnessed tenant operator.")
        else:
            actor_id, actor_handle = _witnessed_operator(operator, tenant_id)
        if is_shield_seat(cur, tenant_id, actor_handle):
            _fail("shield_seat", SHIELD_SEAT_MESSAGE, 403)
        cur.execute(
            "SELECT o.handle FROM spine.operators o "
            "WHERE o.tenant_id = %(t)s AND o.operator_id = %(oid)s AND o.active "
            "AND o.handle NOT IN (" + SHIELD_SEATS + ")",
            {"t": tenant_id, "oid": actor_id},
        )
        row = cur.fetchone()
        if row is None or type(row[0]) is not str:
            _fail("owner_unavailable", "The witnessed operator is no longer active.")
        if is_shield_seat(cur, tenant_id, row[0]):
            _fail("shield_seat", SHIELD_SEAT_MESSAGE, 403)
        if row[0] != actor_handle:
            _fail("owner_unavailable", "The witnessed operator is no longer active.")
    cur.execute("SELECT settings FROM spine.emergency_handoff_settings WHERE version=1")
    row = cur.fetchone()
    values = row[0] if row else None
    if (type(values) is not dict or set(values) != set(SETTINGS)
            or any(type(v) is not int or v <= 0 for v in values.values())
            or values != SETTINGS):
        _fail("configuration_missing", "The supported provisional settings are absent.")


def _actor(cur, operator, *, actor_id: str | None = None):
    # Audit attribution only, not authenticated provenance against SQL credentials.
    if actor_id is None:
        if type(operator) is not WitnessedOperator:
            _fail("store_refused", "This act requires its witnessed tenant operator.")
        try:
            actor_id = _uuid(operator.operator_id)
        except HandoffRefused:
            _fail("store_refused", "This act requires its witnessed tenant operator.")
    else:
        try:
            actor_id = _uuid(actor_id)
        except HandoffRefused:
            _fail("store_refused", "This act requires its witnessed tenant operator.")
    cur.execute("SELECT set_config('app.handoff_actor_id',%s,true)",
                (actor_id,))


def _row(cur, artifact_id, tenant_id, *, check_fictional: bool = False):
    if check_fictional:
        _fictional(cur, tenant_id)
    cur.execute("SELECT to_jsonb(a) FROM spine.emergency_handoff_artifacts a "
                "WHERE tenant_id=%s AND artifact_id=%s", (tenant_id, artifact_id))
    row = cur.fetchone()
    if row is None:
        _fail("not_found", "No handoff record is available.", 404)
    return row[0]


def _wire(row):
    names = ("artifact_id", "request_id", "mode", "revision", "artifact_sha256",
             "ratified_by", "owner_handle", "valid_from", "expires_at",
             "settings_version", "replaces_artifact_id", "graph_release_ref")
    return {**{key: row[key] for key in names},
            "class": "emergency_handoff", "simulation": True}


def _request(body, tenant_id, operator, action, *, actor_id: str | None = None):
    if actor_id is None:
        actor_id, _ = _witnessed_operator(operator, tenant_id)
    else:
        try:
            actor_id = _uuid(actor_id)
        except HandoffRefused:
            _fail("store_refused", "A witnessed tenant operator is required.")
    return {"action": action, "tenant_id": tenant_id,
            "actor_id": actor_id, "body": body}


def ratify_artifact(conn, *, tenant_id, operator, body):
    """Return (HTTP status, committed result); no worker/fake is called."""
    tenant_id = _entry_tenant(conn, tenant_id)
    body = artifact_body(body)
    actor_id, actor_handle = _witnessed_operator(operator, tenant_id)
    request = _request(body, tenant_id, None, "ratify", actor_id=actor_id)
    with conn.transaction(), conn.cursor() as cur:
        _start(cur, tenant_id, _actor_identity=(actor_id, actor_handle))
        if is_shield_seat(cur, tenant_id, body["owner_handle"]):
            _fail("shield_seat", SHIELD_SEAT_MESSAGE, 403)
        cur.execute("LOCK TABLE spine.emergency_handoff_heads IN ROW EXCLUSIVE MODE")
        cur.execute("LOCK TABLE spine.emergency_handoff_revocations IN ROW EXCLUSIVE MODE")
        # Serialize first-head creation too. This row lock grants no authority.
        cur.execute("SELECT tenant_id FROM spine.tenants WHERE tenant_id=%s FOR UPDATE",
                    (tenant_id,))
        cur.execute("SELECT to_jsonb(a) FROM spine.emergency_handoff_artifacts a "
                    "WHERE tenant_id=%s AND request_id=%s", (tenant_id, body["request_id"]))
        found = cur.fetchone()
        if found:
            stored_row = found[0]
            if (type(stored_row) is not dict
                    or "request_canonical_hex" not in stored_row
                    or "graph_release_ref" not in stored_row):
                _fail("store_refused", "The stored artifact record is malformed.")
            stored_hex = stored_row["request_canonical_hex"]
            if _canonical_hex_bytes(stored_hex) is None:
                _fail("store_refused", "The stored artifact request encoding is malformed.")
            try:
                expected_hex = canonical({**request, "graph_release_ref": stored_row["graph_release_ref"]}).hex()
            except (HandoffRefused, ValueError):
                _fail("store_refused", "The stored artifact record does not verify.")
            if stored_hex != expected_hex:
                _fail("request_conflict", "This request identifier already names another act.")
            return 200, _wire(stored_row)
        _actor(cur, None, actor_id=actor_id)
        cur.execute("INSERT INTO spine.emergency_handoff_artifacts "
                    "(tenant_id,request_id,request_snapshot) VALUES (%s,%s,%s) "
                    "RETURNING artifact_id", (tenant_id, body["request_id"],
                                               json.dumps(request, allow_nan=False)))
        artifact_id = cur.fetchone()[0]
        result = _wire(_row(cur, artifact_id, tenant_id))
    return 201, result


def _revocation_reply(artifact_id, request_id, when, who, recorded):
    # One constructor for the first response and its replay, from the typed
    # stored instant: to_jsonb's text drops trailing zeros that isoformat()
    # keeps, so a replay read as JSON text differed (door 4655's A3).
    return {"artifact_id": artifact_id, "request_id": request_id,
            "revoked_at": when.isoformat(), "revoked_by": who, "already_recorded": recorded}


def revoke_artifact(conn, *, tenant_id, operator, artifact_id, body):
    tenant_id = _entry_tenant(conn, tenant_id)
    artifact_id = _uuid(artifact_id)
    body = reason_body(body)
    actor_id, actor_handle = _witnessed_operator(operator, tenant_id)
    request = _request({**body, "artifact_id": artifact_id}, tenant_id, None, "revoke", actor_id=actor_id)
    with conn.transaction(), conn.cursor() as cur:
        _start(cur, tenant_id, _actor_identity=(actor_id, actor_handle))
        cur.execute("LOCK TABLE spine.emergency_handoff_heads IN ROW EXCLUSIVE MODE")
        cur.execute("LOCK TABLE spine.emergency_handoff_revocations IN ROW EXCLUSIVE MODE")
        cur.execute("SELECT tenant_id FROM spine.tenants WHERE tenant_id=%s FOR UPDATE",
                    (tenant_id,))
        _row(cur, artifact_id, tenant_id)
        cur.execute("SELECT to_jsonb(r),r.revoked_at FROM spine.emergency_handoff_revocations r "
                    "WHERE tenant_id=%s AND request_id=%s", (tenant_id, body["request_id"]))
        replay = cur.fetchone()
        if replay:
            row, when = replay
            if row["request_snapshot"] != request:
                _fail("request_conflict", "This request identifier already names another act.")
            return _revocation_reply(artifact_id, body["request_id"], when, row["revoked_by"], True)
        cur.execute("SELECT 1 FROM spine.emergency_handoff_revocations WHERE tenant_id=%s AND artifact_id=%s",
                    (tenant_id, artifact_id))
        if cur.fetchone():
            _fail("artifact_already_revoked", "The artifact already has its immutable revocation.")
        _actor(cur, None, actor_id=actor_id)
        cur.execute("INSERT INTO spine.emergency_handoff_revocations "
                    "(tenant_id,artifact_id,request_id,request_snapshot) "
                    "VALUES (%s,%s,%s,%s) RETURNING revoked_at,revoked_by",
                    (tenant_id, artifact_id, body["request_id"], json.dumps(request)))
        when, who = cur.fetchone()
        result = _revocation_reply(artifact_id, body["request_id"], when, who, False)
    return result


#: Issue 1075 (DD-021, pull request 1120): what an emergency arriving now
#: gets because of this artifact, in ONE statement at ONE moment of the
#: database's clock. The runtime's own judgment (0127's discovery in
#: `eh_episode_guard`, as 0146 replaced it, then `eh_invalid_reason` over the
#: episode it bound) cannot be called for a read: it takes an episode row.
#: So the actors are the runtime's own `spine.eh_authority_actors` (the task
#: owner is the artifact's owner, as discovery passes it) and the other
#: checks are stated beside it in the order the runtime gives them, found by
#: driving pairs (test_handoff_read_says_what_runtime_does): discovery
#: records revoked, expired, the actors and human relay; the release is
#: judged only after binding, so human relay is named before it; a proof
#: that is not sealed makes the episode wait with no reason recorded, so it
#: is named last, in the loader's own codes (`load_authority`). Codes only,
#: never a sentence. "Not yet valid" (`valid_from`) is not judged: the
#: insert sets it to its own moment, and the runtime's discovery does not read it.
_RUNTIME_READ = (
    "WITH m AS (SELECT clock_timestamp() AS moment)"
    " SELECT (SELECT to_jsonb(r) FROM spine.emergency_handoff_revocations r"
    " WHERE r.tenant_id=a.tenant_id AND r.artifact_id=a.artifact_id),"
    " CASE WHEN EXISTS(SELECT 1 FROM spine.emergency_handoff_revocations r"
    " WHERE r.tenant_id=a.tenant_id AND r.artifact_id=a.artifact_id)"
    " OR NOT EXISTS(SELECT 1 FROM spine.emergency_handoff_heads hd"
    " WHERE hd.tenant_id=a.tenant_id AND hd.artifact_id=a.artifact_id) THEN 'artifact_revoked'"
    " WHEN a.expires_at<=m.moment THEN 'artifact_expired'"
    " WHEN NOT spine.eh_authority_actors(a,a.owner_operator_id)"
    " OR EXISTS(SELECT 1 FROM spine.operators o WHERE o.tenant_id=a.tenant_id"
    " AND o.operator_id IN (a.ratifier_operator_id,a.owner_operator_id)"
    " AND o.handle IN (" + SHIELD_SEATS_CORRELATED + ")) THEN 'owner_unavailable'"
    " WHEN a.mode='human_relay' THEN 'shadow_relay'"
    " WHEN a.graph_release_ref IS DISTINCT FROM (SELECT r.release_id FROM spine.graph_releases g"
    " JOIN spine.releases r ON r.release_id=g.release_id WHERE g.tenant_id=a.tenant_id"
    " AND r.kind='graph' ORDER BY r.ratified_at DESC,r.release_id DESC LIMIT 1) THEN 'release_changed'"
    " WHEN spine.eh_artifact_proof(a)='pending' THEN 'artifact_proof_pending'"
    " WHEN spine.eh_artifact_proof(a)<>'sealed' THEN 'artifact_proof_refused' END"
    " FROM spine.emergency_handoff_artifacts a, m WHERE a.tenant_id=%s AND a.artifact_id=%s")
#: The three words the read gave before issue 1075 keep their place; every
#: other reason is carried as the runtime's own code.
_EFFECTIVE = MappingProxyType({
    None: "valid", "artifact_revoked": "revoked",
    "artifact_expired": "expired", "owner_unavailable": "owner_unavailable",
})


def read_artifact(conn, *, tenant_id, artifact_id):
    tenant_id = _entry_tenant(conn, tenant_id)
    artifact_id = _uuid(artifact_id)
    with conn.transaction(), conn.cursor() as cur:
        cur.execute("SET LOCAL transaction_isolation = 'repeatable read'")
        cur.execute("SET LOCAL transaction_read_only = on")
        assert_session_tenant(cur, tenant_id)
        row = _row(cur, artifact_id, tenant_id, check_fictional=True)
        runtime_row = cur.execute(_RUNTIME_READ, (tenant_id, artifact_id)).fetchone()
        if runtime_row is None:
            _fail("not_found", "No handoff record is available.", 404)
        rev, reason = runtime_row
        revoked = (None if not rev else {"by": rev["revoked_by"],
                   "reason": rev["reason"], "at": rev["revoked_at"],
                   "replacement_artifact_id": rev["replacement_artifact_id"]})
        proof_status = _proof_status(cur, tenant_id, row)
        if reason == "artifact_proof_refused":
            proof_status = "refused"
        elif reason in (None, "artifact_proof_pending"):
            if proof_status == "sealed":
                reason = None
            elif proof_status == "pending":
                reason = "artifact_proof_pending"
            else:
                proof_status = "refused"
                reason = "artifact_proof_refused"
        snap = row.get("artifact_snapshot") if type(row) is dict else None
        contacts = snap.get("contacts") if type(snap) is dict and type(snap.get("contacts")) is list else []
        return {**_wire(row), "contacts": contacts,
                "template_text": TEMPLATE, "slot_types": {"card_id": "uuid", "report_id": "uuid"},
                "revocation": revoked, "effective_status": _EFFECTIVE.get(reason, reason),
                "proof_status": proof_status, "runtime_reason": reason}


_ARTIFACT_SNAPSHOT_KEYS = frozenset({
    "schema", "simulation", "tenant_id", "artifact_id", "request_id",
    "request_snapshot", "revision", "replaces_artifact_id", "class", "mode",
    "ratifier_operator_id", "ratified_by", "owner_operator_id", "owner_handle",
    "contacts", "template_id", "template_text", "slot_types", "graph_release_ref",
    "settings_version", "valid_from", "expires_at",
})


def _eh_time(dt: datetime) -> str:
    """Format a tz-aware timestamp to match 0127's `spine.eh_time(timestamptz)`."""
    try:
        return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    except OverflowError as exc:
        raise ValueError("timestamp overflows UTC range") from exc


def _json_strict_equal(left, right, depth: int = 0,
                       _seen_left: set[int] | None = None,
                       _seen_right: set[int] | None = None,
                       _known_equal: set[tuple[int, int, int]] | None = None) -> bool:
    """Strict recursive JSON value + exact Python type equality so `1 != 1.0`,
    `True != 1`, `False != 0`, and subclasses never match. Bounded to depth
    <= 16, cycle-safe, and memoized by `(id(left), id(right), depth)` so
    diamond DAGs stay linear."""
    if depth > 16:
        return False
    t_left = type(left)
    if t_left is not type(right):
        return False
    if left is None or t_left is bool or t_left is int or t_left is str:
        return left == right
    if t_left is list:
        if len(left) != len(right):
            return False
        if _seen_left is None:
            _seen_left = set()
            _seen_right = set()
            _known_equal = set()
        lid, rid = id(left), id(right)
        if lid in _seen_left or rid in _seen_right:
            return False
        memo_key = (lid, rid, depth)
        if memo_key in _known_equal:
            return True
        _seen_left.add(lid)
        _seen_right.add(rid)
        try:
            equal = all(
                _json_strict_equal(a, b, depth + 1, _seen_left, _seen_right, _known_equal)
                for a, b in zip(left, right)
            )
        finally:
            _seen_left.discard(lid)
            _seen_right.discard(rid)
        if equal:
            _known_equal.add(memo_key)
        return equal
    if t_left is dict:
        if (len(left) != len(right)
                or not all(type(k) is str for k in left)
                or not all(type(k) is str for k in right)
                or left.keys() != right.keys()):
            return False
        if _seen_left is None:
            _seen_left = set()
            _seen_right = set()
            _known_equal = set()
        lid, rid = id(left), id(right)
        if lid in _seen_left or rid in _seen_right:
            return False
        memo_key = (lid, rid, depth)
        if memo_key in _known_equal:
            return True
        _seen_left.add(lid)
        _seen_right.add(rid)
        try:
            equal = all(
                _json_strict_equal(left[k], right[k], depth + 1, _seen_left, _seen_right, _known_equal)
                for k in left
            )
        finally:
            _seen_left.discard(lid)
            _seen_right.discard(rid)
        if equal:
            _known_equal.add(memo_key)
        return equal
    return False


def _expected_ratification_proof(tenant_id: str, row) -> dict | None:
    """Recompute the exact 20-key `ratification_proof` payload constructed by
    `0127::eh_artifact_prepare` from the stored artifact row, immutable
    snapshot, and original request snapshot. Returns None if any bound field
    is malformed or inconsistent."""
    if type(row) is not dict:
        return None
    snap = row.get("artifact_snapshot")
    request = row.get("request_snapshot")
    if (type(snap) is not dict or set(snap) != _ARTIFACT_SNAPSHOT_KEYS
            or type(request) is not dict
            or set(request) != {"action", "tenant_id", "actor_id", "body", "graph_release_ref"}):
        return None
    try:
        if _uuid(row.get("tenant_id")) != tenant_id:
            return None
        artifact_id = _uuid(row.get("artifact_id"))
        request_id = _uuid(row.get("request_id"))
        ratifier_id = _uuid(row.get("ratifier_operator_id"))
        owner_id = _uuid(row.get("owner_operator_id"))
        replaces = row.get("replaces_artifact_id")
        replaces_id = None if replaces is None else _uuid(replaces)
        ratified_by = _ref(row.get("ratified_by"))
        validated_body = artifact_body(request["body"])
        request_canon_hex = canonical(request).hex()
        snap_canon = canonical(snap)
    except HandoffRefused:
        return None
    revision = row.get("revision")
    settings_version = row.get("settings_version")
    mode = row.get("mode")
    graph_release_ref = row.get("graph_release_ref")
    if (type(revision) is not int or revision < 1
            or type(settings_version) is not int or settings_version != 1
            or type(mode) is not str or mode not in ("fake_auto", "human_relay")
            or type(graph_release_ref) is not str or not graph_release_ref):
        return None
    for key in ("tenant_id", "artifact_id", "request_id", "revision", "replaces_artifact_id", "mode",
                "ratifier_operator_id", "ratified_by", "owner_operator_id", "owner_handle",
                "graph_release_ref", "settings_version", "request_snapshot"):
        if not _json_strict_equal(snap[key], row.get(key)):
            return None
    if (not _json_strict_equal(snap["schema"], SCHEMA)
            or snap["simulation"] is not True
            or not _json_strict_equal(snap["class"], "emergency_handoff")
            or not _json_strict_equal(snap["template_id"], TEMPLATE_ID)
            or not _json_strict_equal(snap["template_text"], TEMPLATE)
            or not _json_strict_equal(snap["slot_types"], {"card_id": "uuid", "report_id": "uuid"})):
        return None
    if (not _json_strict_equal(request["action"], "ratify")
            or not _json_strict_equal(request["tenant_id"], tenant_id)
            or not _json_strict_equal(request["actor_id"], ratifier_id)
            or not _json_strict_equal(request["graph_release_ref"], graph_release_ref)
            or not _json_strict_equal(request_canon_hex, row.get("request_canonical_hex"))):
        return None
    if any(not _json_strict_equal(validated_body[k], snap[k]) for k in
           ("request_id", "replaces_artifact_id", "owner_handle", "contacts", "template_id", "mode")):
        return None
    vf_str, ea_str = snap["valid_from"], snap["expires_at"]
    row_vf, row_ea = row.get("valid_from"), row.get("expires_at")
    if (type(vf_str) is not str or type(ea_str) is not str
            or type(row_vf) is not str or type(row_ea) is not str):
        return None
    try:
        vf_dt = datetime.fromisoformat(vf_str)
        ea_dt = datetime.fromisoformat(ea_str)
        row_vf_dt = datetime.fromisoformat(row_vf)
        row_ea_dt = datetime.fromisoformat(row_ea)
        if (vf_dt.tzinfo is None or ea_dt.tzinfo is None
                or row_vf_dt.tzinfo is None or row_ea_dt.tzinfo is None):
            return None
        vf_canon = _eh_time(vf_dt)
        ea_canon = _eh_time(ea_dt)
        _eh_time(row_vf_dt)
        _eh_time(row_ea_dt)
    except (ValueError, OverflowError):
        return None
    if (row_vf_dt != vf_dt or row_ea_dt != ea_dt
            or vf_str != vf_canon or ea_str != ea_canon
            or ea_dt - vf_dt != timedelta(seconds=SETTINGS["artifact_validity_seconds"])):
        return None
    calculated = hashlib.sha256(snap_canon).hexdigest()
    if (not _json_strict_equal(calculated, row.get("artifact_sha256"))
            or not _json_strict_equal(snap_canon.hex(), row.get("artifact_canonical_hex"))):
        return None
    proof_contacts = [
        {
            "contact_ref": item["contact_ref"],
            "endpoint_sha256": hashlib.sha256(item["endpoint"].encode("utf-8")).hexdigest(),
        }
        for item in validated_body["contacts"]
    ]
    return {
        "schema": SCHEMA,
        "scope": "tenant",
        "simulation": True,
        "artifact_id": artifact_id,
        "request_id": request_id,
        "revision": revision,
        "artifact_sha256": calculated,
        "replaces_artifact_id": replaces_id,
        "class": "emergency_handoff",
        "mode": mode,
        "owner_operator_id": owner_id,
        "contacts": proof_contacts,
        "template_sha256": hashlib.sha256(TEMPLATE.encode("utf-8")).hexdigest(),
        "slot_types": {"card_id": "uuid", "report_id": "uuid"},
        "graph_release_ref": graph_release_ref,
        "settings_version": 1,
        "valid_from": vf_str,
        "expires_at": ea_str,
        "reason": validated_body["reason"],
        "_actor": {"type": "human", "ref": ratified_by},
    }


def _proof_status(cur, tenant_id, row):
    """PR85: retained staging, sealed local chain, and external anchor differ.

    This verifies one artifact's chain-bound fact, not an external timestamp or
    the complete exported history. IDs are transport correlation, not its hash.
    """
    expected = _expected_ratification_proof(tenant_id, row)
    if expected is None or not _json_strict_equal(row.get("ratification_proof"), expected):
        return "refused"
    aid = expected["artifact_id"]
    cur.execute("SELECT staging_id,card_id,payload,folded,created_at FROM spine.event_staging "
                "WHERE tenant_id=%s AND literal='emergency_handoff.artifact_ratified' "
                "AND payload->>'artifact_id'=%s", (tenant_id, aid))
    stages = cur.fetchall()
    if (len(stages) != 1 or stages[0][1] is not None
            or not _json_strict_equal(stages[0][2], expected)):
        return "refused"
    sid, _, _, folded, created_at = stages[0]
    cur.execute("SELECT 1 FROM spine.staging_quarantine WHERE tenant_id=%s "
                "AND (staging_row->>'staging_id'=%s OR "
                "(staging_row->>'literal'='emergency_handoff.artifact_ratified' "
                "AND staging_row->'payload'->>'artifact_id'=%s))", (tenant_id, str(sid), aid))
    if cur.fetchone():
        return "refused"
    cur.execute("SELECT seq,card_id,actor_type,actor_ref,payload,canonical_bytes,prev_hash,row_hash,recorded_at "
                "FROM spine.events WHERE tenant_id=%s "
                "AND literal='emergency_handoff.artifact_ratified' AND payload->>'artifact_id'=%s",
                (tenant_id, aid))
    events = cur.fetchall()
    if type(folded) is not bool:
        return "refused"
    if not events:
        return "pending" if folded is False else "refused"
    if len(events) != 1 or folded is not True:
        return "refused"
    seq, card, typ, ref, payload, stored, previous, digest, recorded = events[0]
    sealed = {k: v for k, v in expected.items() if k != "_actor"}
    if (type(seq) is not int or seq < 1 or card is not None
            or type(typ) is not str or type(ref) is not str
            or (typ, ref) != ("human", row["ratified_by"])
            or not _json_strict_equal(payload, sealed)):
        return "refused"
    try:
        if created_at > recorded:
            return "refused"
    except TypeError:
        return "refused"
    envelope = {"tenant_id": tenant_id, "seq": seq, "card_id": None,
                "literal": "emergency_handoff.artifact_ratified",
                "actor": {"type": typ, "ref": ref}, "payload": payload}
    try:
        encoded = canonical(envelope)
    except (HandoffRefused, ValueError):
        return "refused"
    if previous is None:
        prior = b""
    else:
        prior = _as_bytes(previous)
        if prior is None:
            return "refused"
    stored_b = _as_bytes(stored)
    digest_b = _as_bytes(digest)
    if stored_b is None or digest_b is None:
        return "refused"
    if stored_b != encoded or digest_b != hashlib.sha256(prior + encoded).digest():
        return "refused"
    if seq == 1:
        return "sealed" if not prior else "refused"
    cur.execute("SELECT row_hash FROM spine.events WHERE tenant_id=%s AND seq=%s", (tenant_id, seq - 1))
    predecessor = cur.fetchone()
    pred_b = _as_bytes(predecessor[0]) if predecessor else None
    return "sealed" if pred_b is not None and pred_b == prior else "refused"


@dataclass(frozen=True, slots=True, weakref_slot=True, init=False)
class HandoffAuthority:
    tenant_id: str
    artifact_id: str
    artifact_sha256: str
    graph_release_ref: str
    owner_operator_id: str
    mode: str
    contacts: tuple[tuple[str, str], ...]
    expires_at: datetime

    def __init_subclass__(cls, **kwargs):
        _fail("store_refused", "HandoffAuthority cannot be subclassed.")

    def __init__(self, *args, **kwargs):
        _fail("store_refused", "Load standing authority from its persisted record.")

    def __post_init__(self):
        _fail("store_refused", "Load standing authority from its persisted record.")

    def __copy__(self):
        _fail("store_refused", "HandoffAuthority cannot be copied.")

    def __deepcopy__(self, memo):
        _fail("store_refused", "HandoffAuthority cannot be copied.")

    def __replace__(self, **changes):
        _fail("store_refused", "HandoffAuthority cannot be replaced.")

    def __reduce__(self):
        _fail("store_refused", "HandoffAuthority cannot be serialized.")

    def __reduce_ex__(self, protocol):
        _fail("store_refused", "HandoffAuthority cannot be serialized.")


_ISSUED_AUTHORITIES: dict[int, tuple[weakref.ref, tuple]] = {}
_ISSUED_LOCK = threading.RLock()
_PATH_TYPE = type(Path())


def _authority_snapshot(authority: HandoffAuthority) -> tuple:
    return (
        authority.tenant_id,
        authority.artifact_id,
        authority.artifact_sha256,
        authority.graph_release_ref,
        authority.owner_operator_id,
        authority.mode,
        authority.contacts,
        authority.expires_at,
    )


def _register_authority(authority: HandoffAuthority) -> None:
    aid = id(authority)
    snapshot = _authority_snapshot(authority)

    def _cleanup(dead_ref, _aid=aid):
        with _ISSUED_LOCK:
            entry = _ISSUED_AUTHORITIES.get(_aid)
            if entry is not None and entry[0] is dead_ref:
                _ISSUED_AUTHORITIES.pop(_aid, None)

    ref = weakref.ref(authority, _cleanup)
    entry = (ref, snapshot)
    with _ISSUED_LOCK:
        _ISSUED_AUTHORITIES[aid] = entry


def _is_issued_authority(authority) -> bool:
    if type(authority) is not HandoffAuthority:
        return False
    with _ISSUED_LOCK:
        entry = _ISSUED_AUTHORITIES.get(id(authority))
    if entry is None:
        return False
    ref, snapshot = entry
    if ref() is not authority:
        return False
    try:
        current = _authority_snapshot(authority)
    except AttributeError:
        return False
    return all(cur is exp for cur, exp in zip(current, snapshot))


def load_authority(conn, *, tenant_id, artifact_id):
    """Refinement only; current wire permission is deliberately NOT issued here.

    Explicitly declared machine/fake/missing actors and missing/malformed proof
    fail. A valid active handle forged by a holder of arbitrary app SQL is NOT
    cryptographically distinguished from a route's stored declaration.
    """
    tenant_id = _entry_tenant(conn, tenant_id)
    artifact_id = _uuid(artifact_id)
    with conn.transaction(), conn.cursor() as cur:
        _start(cur, tenant_id)
        cur.execute("LOCK TABLE spine.emergency_handoff_heads IN SHARE MODE")
        cur.execute("LOCK TABLE spine.emergency_handoff_revocations IN SHARE MODE")
        row = _row(cur, artifact_id, tenant_id)
        snap = row["artifact_snapshot"]
        if type(snap) is not dict or set(snap) != _ARTIFACT_SNAPSHOT_KEYS:
            _fail("store_refused", "The artifact shape is not this supported contract.")
        for key in ("tenant_id", "artifact_id", "request_id", "revision", "replaces_artifact_id", "mode",
                    "ratifier_operator_id", "ratified_by", "owner_operator_id", "owner_handle",
                    "graph_release_ref", "settings_version", "request_snapshot"):
            if not _json_strict_equal(snap[key], row[key]):
                _fail("store_refused", "The artifact columns and immutable snapshot disagree.")
        if (snap["schema"] != SCHEMA or snap["simulation"] is not True
                or snap["class"] != "emergency_handoff" or snap["template_text"] != TEMPLATE
                or not _json_strict_equal(snap["slot_types"], {"card_id": "uuid", "report_id": "uuid"})
                or type(snap["revision"]) is not int or snap["revision"] < 1
                or type(snap["settings_version"]) is not int or snap["settings_version"] != 1):
            _fail("store_refused", "The artifact's closed values do not verify.")
        if any(type(snap[k]) is not str or type(row[k]) is not str for k in ("valid_from", "expires_at")):
            _fail("store_refused", "The artifact validity times are malformed.")
        try:
            time_pairs = [(datetime.fromisoformat(snap[k]), datetime.fromisoformat(row[k]))
                          for k in ("valid_from", "expires_at")]
        except (TypeError, ValueError, OverflowError):
            _fail("store_refused", "The artifact validity times are malformed.")
        if any(left.tzinfo is None or right.tzinfo is None for left, right in time_pairs):
            _fail("store_refused", "The artifact validity times do not bind its columns.")
        try:
            for left, right in time_pairs:
                _eh_time(left)
                _eh_time(right)
        except (TypeError, ValueError, OverflowError):
            _fail("store_refused", "The artifact validity times are malformed.")
        if any(left != right for left, right in time_pairs):
            _fail("store_refused", "The artifact validity times do not bind its columns.")
        valid_from_dt, expires_at_dt = time_pairs[0][1], time_pairs[1][1]
        if expires_at_dt - valid_from_dt != timedelta(seconds=SETTINGS["artifact_validity_seconds"]):
            _fail("store_refused", "The artifact validity interval does not match supported settings.")
        request = row["request_snapshot"]
        if (type(request) is not dict
                or set(request) != {"action", "tenant_id", "actor_id", "body", "graph_release_ref"}
                or request["action"] != "ratify" or request["tenant_id"] != tenant_id
                or request["actor_id"] != row["ratifier_operator_id"]
                or request["graph_release_ref"] != row["graph_release_ref"]):
            _fail("store_refused", "The original request does not bind this artifact.")
        try:
            request_canon_hex = canonical(request).hex()
        except HandoffRefused:
            _fail("store_refused", "The original request does not bind this artifact.")
        if request_canon_hex != row["request_canonical_hex"]:
            _fail("store_refused", "The original request does not bind this artifact.")
        try:
            validated_body = artifact_body(request["body"])
        except HandoffRefused:
            _fail("store_refused", "The stored artifact request body does not verify.")
        if any(not _json_strict_equal(validated_body[k], snap[k]) for k in
               ("request_id", "replaces_artifact_id", "owner_handle", "contacts", "template_id", "mode")):
            _fail("store_refused", "The original request and artifact differ.")
        try:
            snap_canon = canonical(snap)
        except HandoffRefused:
            _fail("store_refused", "The immutable artifact snapshot does not verify.")
        calculated = hashlib.sha256(snap_canon).hexdigest()
        if calculated != row["artifact_sha256"] or snap_canon.hex() != row["artifact_canonical_hex"]:
            _fail("store_refused", "The immutable artifact snapshot does not verify.")
        if row["mode"] == "human_relay":
            _fail("shadow_relay", "Human-relay artifacts do not grant automatic handoff authority.")
        if row["mode"] != "fake_auto":
            _fail("store_refused", "The artifact mode is not executable for automatic handoff.")
        cur.execute("SELECT artifact_id FROM spine.emergency_handoff_heads WHERE tenant_id=%s",
                    (tenant_id,))
        head = cur.fetchone()
        if not head or str(head[0]) != artifact_id:
            _fail("artifact_head_changed", "This artifact is not the current standing authority.")
        cur.execute("SELECT 1 FROM spine.emergency_handoff_revocations WHERE tenant_id=%s "
                    "AND artifact_id=%s", (tenant_id, artifact_id))
        if cur.fetchone():
            _fail("artifact_already_revoked", "The standing authority was revoked.")
        cur.execute("SELECT clock_timestamp()")
        now = cur.fetchone()[0]
        if valid_from_dt > now or expires_at_dt <= now:
            _fail("invalid_transition", "The standing artifact is not in its validity interval.")
        cur.execute("SELECT r.release_id FROM spine.graph_releases g JOIN spine.releases r "
                    "ON r.release_id=g.release_id WHERE g.tenant_id=%s AND r.kind='graph' "
                    "ORDER BY r.ratified_at DESC,r.release_id DESC LIMIT 1", (tenant_id,))
        graph = cur.fetchone()
        if not graph or graph[0] != row["graph_release_ref"]:
            _fail("invalid_transition", "The tenant graph changed; named re-ratification is required.")
        for key, handle in (("ratifier_operator_id", "ratified_by"), ("owner_operator_id", "owner_handle")):
            cur.execute(
                "SELECT o.handle FROM spine.operators o "
                "WHERE o.tenant_id = %(t)s AND o.operator_id = %(oid)s AND o.active "
                "AND o.handle NOT IN (" + SHIELD_SEATS + ")",
                {"t": tenant_id, "oid": row[key]},
            )
            actor = cur.fetchone()
            if not actor or actor[0] != row[handle]:
                _fail("owner_unavailable",
                      "The artifact's named directory actor is unavailable or holds a shield seat.")
        proof_status = _proof_status(cur, tenant_id, row)
        if proof_status != "sealed":
            _fail("artifact_proof_" + ("pending" if proof_status == "pending" else "refused"),
                  "The standing artifact has no usable sealed human approval proof.")
        authority = object.__new__(HandoffAuthority)
        object.__setattr__(authority, "tenant_id", tenant_id)
        object.__setattr__(authority, "artifact_id", artifact_id)
        object.__setattr__(authority, "artifact_sha256", calculated)
        object.__setattr__(authority, "graph_release_ref", row["graph_release_ref"])
        object.__setattr__(authority, "owner_operator_id", row["owner_operator_id"])
        object.__setattr__(authority, "mode", row["mode"])
        object.__setattr__(authority, "contacts",
                           tuple((x["contact_ref"], x["endpoint"]) for x in snap["contacts"]))
        object.__setattr__(authority, "expires_at", expires_at_dt)
        _register_authority(authority)
        return authority


def _episode(cur, tenant_id, episode_id):
    cur.execute("SELECT to_jsonb(h) FROM spine.emergency_handoffs h "
                "WHERE tenant_id=%s AND episode_id=%s", (tenant_id, episode_id))
    got = cur.fetchone()
    if not got:
        _fail("not_found", "No handoff record is available.", 404)
    row = got[0]
    owner_id = row["owner_operator_id"]
    if owner_id is None:
        owner_handle, owner_status = None, "unassigned"
    else:
        cur.execute(
            "SELECT o.handle, o.active, "
            "EXISTS (SELECT 1 FROM (" + SHIELD_SEATS + ") s WHERE s.handle = o.handle) "
            "FROM spine.operators o WHERE o.tenant_id = %(t)s AND o.operator_id = %(oid)s",
            {"t": tenant_id, "oid": owner_id},
        )
        owner = cur.fetchone()
        owner_handle = owner[0] if owner else None
        if owner and owner[1] and not owner[2]:
            owner_status = "active"
        elif owner and owner[2]:
            owner_status = "unavailable"
        else:
            owner_status = "disabled"
    public = {key: row[key] for key in (
        "episode_id", "card_id", "origin_at", "origin_basis", "first_due_at", "predecessor",
        "phase", "manual_reason", "artifact_id", "artifact_sha256", "contact_index",
        "next_due_at", "owner_operator_id", "page_id", "page_status", "first_attempt_at",
        "first_deadline_missed_at", "last_observed_at", "recovery_pending")}
    public.update(owner_handle=owner_handle, owner_status=owner_status)
    cur.execute("SELECT to_jsonb(a),o.state FROM spine.emergency_handoff_attempts a "
                "JOIN spine.emergency_handoff_outbox o ON "
                "(o.tenant_id,o.attempt_id)=(a.tenant_id,a.attempt_id) "
                "WHERE a.tenant_id=%s AND a.episode_id=%s ORDER BY a.contact_index,a.attempt_id",
                (tenant_id, episode_id))
    public["attempts"] = [
        {**{k: item[k] for k in ("attempt_id", "contact_index", "status",
                               "entry_at", "observed_at", "outcome", "receipt_sha256")},
         "outbox_state": state, "contact_ref": item["request_snapshot"]["contact_ref"]}
        for item, state in cur.fetchall()]

    return public


def read_handoffs(conn, *, tenant_id, scope="open", limit=50, cursor=None):
    tenant_id = _entry_tenant(conn, tenant_id)
    if (type(scope) is not str or scope not in ("open", "all")
            or type(limit) is not int or not 1 <= limit <= 100):
        _fail("invalid_body", "Invalid handoff page selection.", 422)
    after = None
    if cursor is not None:
        try:
            if type(cursor) is not str or len(cursor) > 512:
                raise ValueError()
            raw = base64.b64decode(cursor, altchars=b"-_", validate=True)
            if base64.urlsafe_b64encode(raw).decode("ascii") != cursor:
                raise ValueError()
            after = parse_body(raw)
            _keys(after, ("origin_at", "episode_id"))
            when = datetime.fromisoformat(after["origin_at"])
            if when.tzinfo is None or when.utcoffset().total_seconds() != 0:
                raise ValueError()
            after = (when, _uuid(after["episode_id"]))
        except (ValueError, TypeError, KeyError, OverflowError):
            _fail("invalid_body", "Invalid handoff page cursor.", 422)
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        _fictional(cur, tenant_id)
        query = "SELECT episode_id,origin_at FROM spine.emergency_handoffs WHERE tenant_id=%s"
        params = [tenant_id]
        if scope == "open":
            query += " AND (phase <> 'human_confirmed' OR recovery_pending)"
        if after:
            query += " AND (origin_at,episode_id) > (%s,%s)"
            params.extend(after)
        query += " ORDER BY origin_at,episode_id LIMIT %s"
        params.append(limit + 1)
        cur.execute(query, params)
        rows = cur.fetchall()
        items = [_episode(cur, tenant_id, str(r[0])) for r in rows[:limit]]
        next_cursor = None
        if len(rows) > limit:
            last = rows[limit - 1]
            next_cursor = base64.urlsafe_b64encode(canonical({
                "origin_at": last[1].isoformat(), "episode_id": str(last[0])})).decode("ascii")
        return {"items": items, "next_cursor": next_cursor}


def _sealed_row(cur, tenant_id, event):
    seq, card_id, literal, actor_type, actor_ref, payload, stored, previous, digest, recorded = event
    if type(seq) is not int or seq < 1:
        return False
    envelope = {"tenant_id": tenant_id, "seq": seq,
                "card_id": str(card_id) if card_id is not None else None,
                "literal": literal, "actor": {"type": actor_type, "ref": actor_ref}, "payload": payload}
    try:
        encoded = canonical(envelope)
    except (HandoffRefused, ValueError):
        return False
    if previous is None:
        prior = b""
    else:
        prior = _as_bytes(previous)
        if prior is None:
            return False
    stored_b = _as_bytes(stored)
    digest_b = _as_bytes(digest)
    if stored_b is None or digest_b is None:
        return False
    if stored_b != encoded or digest_b != hashlib.sha256(prior + encoded).digest():
        return False
    if seq == 1:
        return not prior
    row = cur.execute("SELECT row_hash FROM spine.events WHERE tenant_id=%s AND seq=%s",
                      (tenant_id, seq - 1)).fetchone()
    pred_b = _as_bytes(row[0]) if row else None
    return pred_b is not None and pred_b == prior


def _source_stage(cur, tenant_id, card_id, stage):
    """Read one actual retained web stage and its exact report-correlated seal."""
    sid, staging_seq, payload, folded, created_at = stage
    report = payload.get("report_ref") if type(payload) is dict else None
    try:
        _uuid(report)
    except HandoffRefused:
        return "source_incompatible", None
    semantic = {"surface": "member_web", "report_ref": report}
    actor = {"type": "system_job", "ref": "member_web_surface"}
    if not _json_strict_equal(payload, {**semantic, "_actor": actor}):
        return "source_incompatible", None
    source = cur.execute("SELECT source_channel FROM spine.reports WHERE tenant_id=%s "
                         "AND card_id=%s AND report_id=%s", (tenant_id, card_id, report)).fetchone()
    if not source or source[0] != "member_web":
        return "source_incompatible", None
    poisoned = cur.execute(
        "SELECT 1 FROM spine.staging_quarantine WHERE tenant_id=%s "
        "AND (staging_row->>'staging_id'=%s "
        "OR (staging_row->>'literal' IN ('redirect.contact_attempted','redirect.deflection_sealed') "
        "AND staging_row->'payload'->>'report_ref'=%s))",
        (tenant_id, str(sid), report),
    ).fetchone()
    if poisoned:
        return "quarantined_predecessor", None
    prior_stage = cur.execute(
        "SELECT 1 FROM spine.event_staging s WHERE s.tenant_id=%s AND s.card_id=%s "
        "AND s.literal='redirect.deflection_sealed' AND s.staging_seq<%s AND s.payload=%s::jsonb "
        "AND NOT EXISTS (SELECT 1 FROM spine.staging_quarantine q "
        "WHERE q.tenant_id=s.tenant_id AND q.staging_row->>'staging_id'=s.staging_id::text)",
        (tenant_id, card_id, staging_seq, json.dumps({**semantic, "_actor": actor})),
    ).fetchone()
    if not prior_stage:
        return "no_compatible_predecessor", None
    columns = "seq,card_id,literal,actor_type,actor_ref,payload,canonical_bytes,prev_hash,row_hash,recorded_at"
    events = cur.execute("SELECT " + columns + " FROM spine.events WHERE tenant_id=%s AND card_id=%s "
        "AND literal='redirect.contact_attempted' AND payload->>'surface'='member_web' "
        "AND payload->>'report_ref'=%s", (tenant_id, card_id, report)).fetchall()
    if type(folded) is not bool:
        return "source_incompatible", None
    if not events and folded is False:
        return "awaiting_fold", None
    if len(events) != 1 or folded is not True:
        return "ambiguous_predecessor", None
    event = events[0]
    if (event[3:5] != ("system_job", "member_web_surface")
            or not _json_strict_equal(event[5], semantic)
            or created_at > event[9] or not _sealed_row(cur, tenant_id, event)):
        return "source_incompatible", None
    prior = cur.execute("SELECT " + columns + " FROM spine.events WHERE tenant_id=%s AND card_id=%s "
        "AND literal='redirect.deflection_sealed' AND seq<%s AND payload=%s::jsonb "
        "AND actor_type='system_job' AND actor_ref='member_web_surface'",
        (tenant_id, card_id, event[0], json.dumps(semantic))).fetchall()
    if len(prior) != 1:
        return "ambiguous_predecessor", None
    if not _sealed_row(cur, tenant_id, prior[0]):
        return "source_incompatible", None
    digest_b = _as_bytes(event[8])
    if digest_b is None:
        return "source_incompatible", None
    return "eligible", {"tenant_id": tenant_id, "seq": event[0], "row_hash_sha256_hex": digest_b.hex()}


def _source_read(cur, tenant_id, card_id):
    """Classify retained sources without changing the pinned original occurrence.

    Multiple rows alone never establish another occurrence. Each must pass the
    independent original source/actor/chain checks, with distinct reports and
    increasing stage/chain order after the retained episode predecessor.
    """
    stages = cur.execute("SELECT staging_id,staging_seq,payload,folded,created_at FROM spine.event_staging "
        "WHERE tenant_id=%s AND card_id=%s AND literal='redirect.contact_attempted' "
        "AND payload->>'surface'='member_web' ORDER BY staging_seq", (tenant_id, card_id)).fetchall()
    if not stages:
        return "no_compatible_predecessor", None
    existing = cur.execute("SELECT predecessor FROM spine.emergency_handoffs WHERE tenant_id=%s AND card_id=%s",
                           (tenant_id, card_id)).fetchone()
    pinned = existing[0] if existing else None
    total = cur.execute("SELECT count(*) FROM spine.events WHERE tenant_id=%s AND card_id=%s "
        "AND literal='redirect.contact_attempted' AND payload->>'surface'='member_web'",
        (tenant_id, card_id)).fetchone()[0]
    reports = set()
    first = None
    previous_seq = None
    for stage in stages:
        status, predecessor = _source_stage(cur, tenant_id, card_id, stage)
        if len(stages) == 1:
            if ((status == "eligible" and total != 1)
                    or (status == "awaiting_fold" and total != 0)
                    or (status == "eligible" and pinned is not None
                        and not _json_strict_equal(pinned, predecessor))):
                return "ambiguous_predecessor", None
            return status, predecessor
        if status != "eligible":
            return "ambiguous_predecessor", None
        report = stage[2]["report_ref"]
        if report in reports:
            return "ambiguous_predecessor", None
        if first is None:
            if pinned is None or not _json_strict_equal(pinned, predecessor):
                return "ambiguous_predecessor", None
            first = predecessor
        elif predecessor["seq"] <= previous_seq:
            return "ambiguous_predecessor", None
        reports.add(report)
        previous_seq = predecessor["seq"]
    if total != len(stages):
        return "ambiguous_predecessor", None
    return "unsupported_occurrence", first


def read_card_handoff(conn, *, tenant_id, card_id):
    tenant_id = _entry_tenant(conn, tenant_id)
    card_id = _uuid(card_id)
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        _fictional(cur, tenant_id)
        card = cur.execute("SELECT overlay FROM spine.cards WHERE tenant_id=%s AND card_id=%s",
                           (tenant_id, card_id)).fetchone()
        if not card:
            _fail("not_found", "No handoff record is available.", 404)
        existing = cur.execute("SELECT episode_id FROM spine.emergency_handoffs WHERE tenant_id=%s AND card_id=%s",
                               (tenant_id, card_id)).fetchone()
        episode = _episode(cur, tenant_id, str(existing[0])) if existing else None
        if card[0] == "handoff_confirmed":
            eligibility = "already_confirmed"
        elif card[0] == "contact_attempted":
            eligibility, _ = _source_read(cur, tenant_id, card_id)
        else:
            eligibility = "no_compatible_predecessor"
        return {"card_id": card_id, "overlay": card[0], "episode": episode,
                "eligibility": eligibility, "reason_code": eligibility}


def claim_handoff(conn, *, tenant_id, operator, episode_id, body):
    tenant_id = _entry_tenant(conn, tenant_id)
    episode_id = _uuid(episode_id)
    body = reason_body(body)
    actor_id, actor_handle = _witnessed_operator(operator, tenant_id)
    with conn.transaction(), conn.cursor() as cur:
        _check_read_committed(cur)
        assert_session_tenant(cur, tenant_id)
        cur.execute("SET LOCAL lock_timeout='250ms'")
        cur.execute("SET LOCAL statement_timeout='2000ms'")
        cur.execute("LOCK TABLE spine.operators IN SHARE MODE")
        cur.execute("LOCK TABLE spine.operator_roles IN SHARE MODE")
        cur.execute("LOCK TABLE spine.tenants IN SHARE MODE")
        if is_shield_seat(cur, tenant_id, actor_handle):
            _fail("shield_seat", SHIELD_SEAT_MESSAGE, 403)
        cur.execute(
            "SELECT 1 FROM spine.operators o JOIN spine.tenants t ON t.tenant_id = o.tenant_id "
            "WHERE o.tenant_id = %(t)s AND o.operator_id = %(oid)s AND o.handle = %(h)s "
            "AND o.active AND t.synthetic AND o.handle NOT IN (" + SHIELD_SEATS + ")",
            {"t": tenant_id, "oid": actor_id, "h": actor_handle},
        )
        if not cur.fetchone():
            _fail("owner_unavailable", "The witnessed fictional operator is unavailable.")
        cur.execute("SELECT card_id FROM spine.emergency_handoffs WHERE tenant_id=%s AND episode_id=%s",
                    (tenant_id, episode_id))
        record = cur.fetchone()
        if not record:
            _fail("not_found", "No handoff record is available.", 404)
        cur.execute("SELECT card_id FROM spine.cards WHERE tenant_id=%s AND card_id=%s FOR UPDATE",
                    (tenant_id, record[0]))
        cur.execute("SELECT owner_operator_id,claim_requests,phase,recovery_pending FROM spine.emergency_handoffs "
                    "WHERE tenant_id=%s AND episode_id=%s FOR UPDATE", (tenant_id, episode_id))
        owner, requests, phase, recovery_pending = cur.fetchone()
        request = _request(body, tenant_id, None, "claim", actor_id=actor_id)
        prior = requests.get(body["request_id"])
        if prior is not None:
            if prior != request:
                _fail("request_conflict", "The request identifier names another claim.")
            return _episode(cur, tenant_id, episode_id)
        if phase == "human_confirmed" and not recovery_pending:
            _fail("invalid_transition", "This handoff no longer has an open task to claim.")
        if owner is not None:
            cur.execute(
                "SELECT o.active FROM spine.operators o "
                "WHERE o.tenant_id = %(t)s AND o.operator_id = %(oid)s "
                "AND o.handle NOT IN (" + SHIELD_SEATS + ")",
                {"t": tenant_id, "oid": owner},
            )
            active = cur.fetchone()
            if active and active[0]:
                _fail("already_owned", "This handoff already has an active owner.")
        _actor(cur, None, actor_id=actor_id)
        cur.execute("UPDATE spine.emergency_handoffs SET owner_operator_id=%s,claim_request=%s "
                    "WHERE tenant_id=%s AND episode_id=%s",
                    (actor_id, json.dumps(request), tenant_id, episode_id))
        result = _episode(cur, tenant_id, episode_id)
    return result


# ═════════════════════════════════════════════════════════════════════════
# PR-117 CUT C — THE PERFORMER (maker 4677, 2026-09-29): plan v2 §1–§6 and
# §9.2 as amended by PR-119 (A3–A7, A9), PR-121, PR-123 and PR-124. Five
# bounded passes over actionable work only. Each pass NOMINATES by a plain
# SELECT outside any transaction; each move is its own top-level transaction
# that takes PRE(t) and ROWS(ep), re-reads its row under those locks and acts
# on what it read there, never on the nomination (TC U8).
# ═════════════════════════════════════════════════════════════════════════
_CONTENTION = frozenset({"55P03", "57014", "40P01", "40001"})
_RECOVERABLE = ("adapter_missing", "backend_unavailable")
_LIVE = ("waiting_proof", "queued", "awaiting_human")
#: load_authority's refusals (C.1) that mean the authority moved under a
#: committed claim: the guard's own reason then decides, hold or manual.
_MOVED = frozenset({"artifact_head_changed", "artifact_already_revoked", "invalid_transition",
                    "owner_unavailable", "artifact_proof_pending", "artifact_proof_refused",
                    "shadow_relay"})

#: eh_episode_guard's own waiting_proof→queued admission, over the row `h`.
_BINDABLE = (
    "(h.phase='waiting_proof' AND spine.eh_predecessor(h.tenant_id,h.card_id)->>'status'='eligible'"
    " AND EXISTS(SELECT 1 FROM spine.emergency_handoff_heads hd JOIN spine.emergency_handoff_artifacts x"
    " ON (x.tenant_id,x.artifact_id)=(hd.tenant_id,hd.artifact_id) WHERE hd.tenant_id=h.tenant_id"
    " AND spine.eh_artifact_proof(x)='sealed' AND x.expires_at>clock_timestamp() AND x.mode='fake_auto'"
    " AND NOT EXISTS(SELECT 1 FROM spine.emergency_handoff_revocations r"
    " WHERE r.tenant_id=x.tenant_id AND r.artifact_id=x.artifact_id)"
    " AND spine.eh_authority_actors(x,coalesce(h.owner_operator_id,x.owner_operator_id))"
    " AND NOT EXISTS(SELECT 1 FROM spine.operators o WHERE o.tenant_id=h.tenant_id"
    " AND o.operator_id IN (x.ratifier_operator_id,x.owner_operator_id,coalesce(h.owner_operator_id,x.owner_operator_id))"
    " AND o.handle IN (" + SHIELD_SEATS_CORRELATED + "))"
    " AND (h.artifact_id IS NULL OR x.artifact_id=h.artifact_id)))")
#: Decision A6's one manual arm: a live or seam-manual episode whose
#: guard-computed reason is non-null and not a confirmation. Since U2
#: (0127's eh_invalid_reason, null-artifact branch) the function computes
#: discovery's own reason — source first, then the head — and NULL while a
#: stage awaits its fold, so no separate "no head at all" arm exists.
_INVALID = (
    "((h.phase IN ('waiting_proof','queued','awaiting_human') OR (h.phase='manual_required'"
    " AND h.manual_reason IN ('adapter_missing','backend_unavailable')))"
    " AND spine.eh_invalid_reason(h) IS NOT NULL AND spine.eh_invalid_reason(h)<>'human_confirmed')")
#: eh_episode_guard's own deadline_missed admission.
_LATE = (
    "(h.first_due_at<clock_timestamp() AND h.first_deadline_missed_at IS NULL AND NOT EXISTS("
    "SELECT 1 FROM spine.emergency_handoff_attempts a WHERE a.tenant_id=h.tenant_id"
    " AND a.episode_id=h.episode_id AND a.outcome='accepted' AND a.entry_at<=h.first_due_at))")
#: S1: the retained stage's origin, once one is visible.
_EARLIER = "(spine.eh_predecessor(h.tenant_id,h.card_id)->>'origin_at')::timestamptz"

# ── the nominations (plan v2 §3.1), each LIMIT batch_limit ─────────────────
#: Pass 1 (A): contact_attempted cards with no episode yet. A WEB `engaged`
#: card stays out: its deflection may still render, and discovered before it
#: does, it would be absorbed as `no_compatible_predecessor` for good. Pass 1b
#: takes the SMS-only `engaged` ones as manual obligations (Contract §3:
#: "a manual discovery record with nullable predecessor", never a send identity).
#: (2026-10-01, EM-1, ruling 126: a texted card a named human has already
#: recorded an attempt on is `contact_attempted` too, so if no beat found it
#: at `engaged` this pass takes it; the guard derives no web predecessor for
#: it and records it manual / `no_compatible_predecessor` / `discovery_only`,
#: as pass 1b would — measured once by EM-1's builder, held by no witness.)
_UNDISCOVERED = (
    "SELECT c.card_id FROM spine.cards c WHERE c.tenant_id=%s AND c.overlay='contact_attempted'"
    " AND NOT EXISTS(SELECT 1 FROM spine.emergency_handoffs h"
    " WHERE h.tenant_id=c.tenant_id AND h.card_id=c.card_id)"
    " ORDER BY c.created_at,c.card_id LIMIT %s")
#: Pass 1b (PR-126 (4)): an `engaged` card with at least one report, EVERY
#: report `member_sms`, and no episode yet. The render route refuses every
#: non-web report, so such a card can never gain a compatible predecessor:
#: the guard records it manual_required / no_compatible_predecessor /
#: discovery_only, and pass 5 pages the on-call human. Nothing is sent.
#: (2026-10-01, EM-1, ruling 126: "can never gain a compatible predecessor"
#: stands, and the card is no longer unclosable — a named human's recorded
#: attempt, `triage/release.py::record_contact_attempt`, moves it to
#: `contact_attempted`, and the incumbent confirmation then releases it.
#: And, door 4695's A2, ~~"pass 5 pages the on-call human"~~: pass 5 pages
#: the on-call human where a contact is configured; otherwise the episode
#: reads `unconfigured_contact` and no page is fabricated.)
# ponytail: `_discover` does not re-read this predicate under the card lock.
# Safe because no product path changes a card's reports or moves an SMS-only
# card's overlay, and the guard derives every recorded value under the card
# lock, so even a mis-nomination is recorded truthfully. Revisit when a merge
# performer lands (ledger row G-A15-a): it could join a web report to the card.
# (2026-10-01, EM-1: ~~"no product path … moves an SMS-only card's
# overlay"~~ — one does now, a named human's recorded attempt, which moves
# it to `contact_attempted` under the card lock. The ceiling still holds: a
# card nominated here and attempted before `_discover` runs is recorded from
# what the guard reads under that lock, so truthfully. And, door 4695's A2,
# ~~"no product path changes a card's reports"~~: no product path changes a
# report's channel or card — the content shredder, `store/envelope.py`,
# changes a report's text only.)
# ponytail: a tenant scan by overlay, as pass 1; an index on (tenant_id,
# overlay) if a campus ever carries many.
_SMS_ONLY_ENGAGED = (
    "SELECT c.card_id FROM spine.cards c WHERE c.tenant_id=%s AND c.overlay='engaged'"
    " AND EXISTS(SELECT 1 FROM spine.reports r WHERE r.tenant_id=c.tenant_id"
    " AND r.card_id=c.card_id AND r.source_channel='member_sms')"
    " AND NOT EXISTS(SELECT 1 FROM spine.reports r WHERE r.tenant_id=c.tenant_id"
    " AND r.card_id=c.card_id AND r.source_channel<>'member_sms')"
    " AND NOT EXISTS(SELECT 1 FROM spine.emergency_handoffs h"
    " WHERE h.tenant_id=c.tenant_id AND h.card_id=c.card_id)"
    " ORDER BY c.created_at,c.card_id LIMIT %s")
#: Pass 1c (J6, 2026-10-11; the founder's ruling 246): an `engaged` card
#: holding a `member_web` report with no render confirmation from its page —
#: no `redirect.contact_attempted` staged — once its card is
#: `UNRENDERED_MINUTES` old (PROVISIONAL, PS-108), and no episode yet. Pass
#: 1's reason for leaving a web `engaged` card out holds only while its page
#: may still render; past the clock (tab closed, browser crashed, report queued,
#: an old bundle) the guard records it manual_required /
#: no_compatible_predecessor / discovery_only, as pass 1b's, and pass 5 pages
#: whoever is on call, where a contact is configured. A render that arrives
#: later moves the overlay and the human's confirmation still closes the
#: episode (0127's `eh_existing_fact_mirror`); the card has lost the
#: automatic ladder, said plainly. Mixed cards (a text and a web report)
#: are taken here too: pass 1b refuses them. Nothing is sent.
# (2026-10-11, J6 round 2, the hand's decision on doors 4992 A1 and 4993
# A4: a staged `redirect.deflection_sealed{surface: member_web}` also counts
# as a render, so a card sealed before M5a — seal staged, still `engaged`,
# `api/app.py`'s "no backfill" — is not taken here as never rendered.)
# ponytail: `_discover` does not re-read this predicate under the card lock,
# pass 1b's ceiling: a render that lands between the nomination and the
# insert is read by the guard under that lock and recorded truthfully (an
# eligible or awaiting predecessor, not this manual reason).
_UNRENDERED_ENGAGED = (
    "SELECT c.card_id FROM spine.cards c WHERE c.tenant_id=%s AND c.overlay='engaged'"
    " AND c.created_at<=clock_timestamp()-make_interval(mins=>%s)"
    " AND EXISTS(SELECT 1 FROM spine.reports r WHERE r.tenant_id=c.tenant_id"
    " AND r.card_id=c.card_id AND r.source_channel='member_web')"
    " AND NOT EXISTS(SELECT 1 FROM spine.event_staging s WHERE s.tenant_id=c.tenant_id"
    " AND s.card_id=c.card_id AND (s.literal='redirect.contact_attempted'"
    " OR (s.literal='redirect.deflection_sealed' AND s.payload->>'surface'='member_web')))"
    " AND NOT EXISTS(SELECT 1 FROM spine.emergency_handoffs h"
    " WHERE h.tenant_id=c.tenant_id AND h.card_id=c.card_id)"
    " ORDER BY c.created_at,c.card_id LIMIT %s")
#: Pass 1d (the appeal, ruling 252; door 5049's A3; maker 4976): the bare
#: `engaged` card an un-anchored appeal births on a tripwire hit (`appeal.py`)
#: — no report at all, so no render can ever give it a compatible
#: predecessor: pass 1b's situation exactly. The guard records it
#: manual_required / no_compatible_predecessor / discovery_only and pass 5
#: pages the on-call human. Nothing is sent. Disjoint from 1b (which needs a
#: report). (J6's pass 1c sits beside this one; the two are disjoint: 1c
#: needs a `member_web` report and 1d needs none, so no card meets both.)
#: (2026-11-04, bare-appeal-end, the hand's decision: the
#: card "can never gain a compatible predecessor" stands, and it is no longer
#: unclosable: `triage/release.py::record_contact_attempt` moves it to
#: `contact_attempted` on a seat's own record, and the incumbent confirmation
#: then releases it. Its
#: one-card twin is `release.py::bare_appeal`; if these clauses change, change
#: that one. A card attempted before any beat is pass 1's, as a texted one is.)
# ponytail: `_discover` does not re-read this predicate under the card lock,
# pass 1b's ceiling: no product path gives a bare appeal card a report.
_APPEAL_ENGAGED = (
    "SELECT c.card_id FROM spine.cards c WHERE c.tenant_id=%s AND c.overlay='engaged'"
    " AND NOT EXISTS(SELECT 1 FROM spine.reports r WHERE r.tenant_id=c.tenant_id"
    " AND r.card_id=c.card_id)"
    " AND EXISTS(SELECT 1 FROM spine.appeals a WHERE a.tenant_id=c.tenant_id"
    " AND a.card_id=c.card_id AND a.concerns ? 'uncovered_claim')"
    " AND NOT EXISTS(SELECT 1 FROM spine.emergency_handoffs h"
    " WHERE h.tenant_id=c.tenant_id AND h.card_id=c.card_id)"
    " ORDER BY c.created_at,c.card_id LIMIT %s")
#: Pass 2a: a state the guard can move now — bind, or manualize (A6).
_MOVABLE = ("SELECT h.episode_id FROM spine.emergency_handoffs h WHERE h.tenant_id=%s"
            " AND h.phase<>'human_confirmed' AND (" + _BINDABLE + " OR " + _INVALID + ")"
            " ORDER BY coalesce(h.first_due_at,h.origin_at),h.origin_at,h.episode_id LIMIT %s")
#: Pass 2b: records owed once — the missed first deadline, S1's earlier origin.
_OWED = ("SELECT h.episode_id FROM spine.emergency_handoffs h WHERE h.tenant_id=%s"
         " AND h.phase<>'human_confirmed' AND (" + _LATE + " OR (h.origin_basis='discovery_only' AND "
         + _EARLIER + "<h.origin_at))"
         " ORDER BY coalesce(h.first_due_at,h.origin_at),h.origin_at,h.episode_id LIMIT %s")
#: Pass 1e (#482, slice W; the migration
#: `a_callback_ahead_of_the_clock_is_handed_to_a_human`): an episode still
#: waiting on a callback whose staged moment is AHEAD of the database's clock
#: (a clock that ran ahead and stepped back) and that an earlier beat already
#: saw waiting: its last observation is older than this run of the organ. The
#: fold seals that callback only once the clock reaches its moment, and its
#: first deadline is dated from that moment, so without this pass nothing
#: would reach her or a human meanwhile. A callback that only waited one fold
#: (committed inside a fold's own window) is dated in the past and never
#: matches. Nominated first, before any pass that moves the episode.
_AHEAD = ("SELECT h.episode_id FROM spine.emergency_handoffs h WHERE h.tenant_id=%s"
          " AND h.phase IN ('waiting_proof','queued') AND h.origin_basis='callback_stage'"
          " AND h.origin_at>clock_timestamp() AND h.last_observed_at<%s"
          " ORDER BY h.origin_at,h.episode_id LIMIT %s")
#: Pass 1e, its second arm: the same episode whose last observation is itself
#: AHEAD of the database's clock. Her render and her discovery were both
#: stamped while the clock ran ahead, and it stepped back: no beat's start is
#: later than that observation, so the first arm never takes her, and nothing
#: else writes the episode until the clock passes it again. On a clock that
#: never goes back no observation is ahead of a later reader: every
#: `last_observed_at` is a guard's own `clock_timestamp()`, read inside the
#: writing transaction before its commit, and a caller cannot name one. 0127's
#: own `clock_uncertain` condition (the clock behind the last observation)
#: admits the move.
_AHEAD_STEPPED = ("SELECT h.episode_id FROM spine.emergency_handoffs h WHERE h.tenant_id=%s"
                  " AND h.phase IN ('waiting_proof','queued') AND h.origin_basis='callback_stage'"
                  " AND h.origin_at>clock_timestamp() AND h.last_observed_at>clock_timestamp()"
                  " ORDER BY h.origin_at,h.episode_id LIMIT %s")
# Pass 3 is three bounded arms, in order (Decision A3), so no arm starves
# another; inside each, rows whose last recorded lookup is still
# unavailable/conflict sink behind the fresh.
#: Pass 3, arm 1: expired claims.
_EXPIRED = (
    "SELECT a.episode_id,a.attempt_id FROM spine.emergency_handoff_outbox o"
    " JOIN spine.emergency_handoff_attempts a ON (a.tenant_id,a.attempt_id)=(o.tenant_id,o.attempt_id)"
    " JOIN spine.emergency_handoffs h ON (h.tenant_id,h.episode_id)=(a.tenant_id,a.episode_id)"
    " WHERE o.tenant_id=%s AND o.state='claimed' AND o.lease_expires_at<=clock_timestamp()"
    " ORDER BY coalesce(a.lookup_observations->-1->>'kind' IN ('unavailable','conflict'),false),"
    "h.origin_at,h.episode_id LIMIT %s")
#: Pass 3, arm 2: reconcile rows past their lease, pinned to this seam's store.
_RECONCILE = (
    "SELECT a.episode_id,a.attempt_id FROM spine.emergency_handoff_outbox o"
    " JOIN spine.emergency_handoff_attempts a ON (a.tenant_id,a.attempt_id)=(o.tenant_id,o.attempt_id)"
    " JOIN spine.emergency_handoffs h ON (h.tenant_id,h.episode_id)=(a.tenant_id,a.episode_id)"
    " WHERE o.tenant_id=%s AND o.state='reconcile'"
    " AND (o.lease_expires_at IS NULL OR o.lease_expires_at<=clock_timestamp())"
    " AND a.expected_store_uuid=%s"
    " ORDER BY coalesce(a.lookup_observations->-1->>'kind' IN ('unavailable','conflict'),false),"
    "h.origin_at,h.episode_id LIMIT %s")
# S2 reads the attempt at the episode's current index — the one `_intent` joins
# and 0127's seam_restored branch reads (E-19; PR-125 (3)) — or none.
#: Pass 3, arm 3: seam restorations (S2), store-matched when the current index has an attempt.
_RESTORABLE = (
    "SELECT h.episode_id FROM spine.emergency_handoffs h LEFT JOIN spine.emergency_handoff_attempts a"
    " ON (a.tenant_id,a.episode_id,a.contact_index)=(h.tenant_id,h.episode_id,h.contact_index)"
    " WHERE h.tenant_id=%s AND h.phase='manual_required'"
    " AND h.manual_reason IN ('adapter_missing','backend_unavailable') AND NOT h.recovery_pending"
    " AND NOT EXISTS(SELECT 1 FROM spine.emergency_handoff_attempts y WHERE y.tenant_id=h.tenant_id"
    " AND y.episode_id=h.episode_id AND y.outcome='accepted')"
    " AND (a.expected_store_uuid IS NULL OR a.expected_store_uuid=%s)"
    " ORDER BY coalesce(a.lookup_observations->-1->>'kind' IN ('unavailable','conflict'),false),"
    "h.origin_at,h.episode_id LIMIT %s")
#: Pass 4 (B, C and the ladder): Contract §6's "sweep batch20 oldest due
#: items ordered (due_at,origin_at,episode_id)"; held rows stay nominated.
_DUE = (
    "SELECT h.episode_id FROM spine.emergency_handoffs h WHERE h.tenant_id=%s"
    " AND h.phase IN ('queued','awaiting_human')"
    " AND NOT h.recovery_pending AND h.next_due_at<=clock_timestamp()"
    " AND NOT EXISTS(SELECT 1 FROM spine.emergency_handoff_attempts a JOIN spine.emergency_handoff_outbox o"
    " ON (o.tenant_id,o.attempt_id)=(a.tenant_id,a.attempt_id) WHERE a.tenant_id=h.tenant_id"
    " AND a.episode_id=h.episode_id AND o.state IN ('claimed','reconcile'))"
    " ORDER BY h.next_due_at,h.origin_at,h.episode_id LIMIT %s")
#: Pass 5's owed page: eh_page_guard's own admission (manual_required, or
#: first_due_at passed) on an unconfirmed, unpaged episode (Decision A7).
_PAGE_OWED = ("h.page_id IS NULL AND h.phase<>'human_confirmed'"
              " AND (h.phase='manual_required' OR h.first_due_at<clock_timestamp())")
#: Pass 5, owed pages; with no on-call contact only a not_due row has a
#: write to make (the unconfigured mark).
# ponytail: unbounded, as before PR-125 — each row owes one page ever; a
# LIMIT if a campus ever carries thousands.
_UNPAGED = ("SELECT h.episode_id FROM spine.emergency_handoffs h WHERE h.tenant_id=%s AND " + _PAGE_OWED +
            " AND (%s OR h.page_status='not_due') ORDER BY coalesce(h.first_due_at,h.origin_at),h.episode_id")
#: Pass 5, stale: `sweep_pages`' stale arm restricted to this subject.
_STALE = ("SELECT p.page_id,p.subject_id FROM spine.pages p WHERE p.tenant_id=%s"
          " AND p.subject_kind='emergency_handoff' AND p.acked_at IS NULL AND p.stale_sealed_at IS NULL"
          " AND p.ack_deadline<now() ORDER BY p.ack_deadline,p.page_id")


class _CallbackError(Exception):
    """An exception escaped `fake.accept` itself (TC U1); carries its type name."""


def _pre(cur, tenant_id):
    """PRE(t): Contract §5 lock steps 1–7 with the timeouts — load_authority's prelude."""
    _start(cur, tenant_id)
    cur.execute("LOCK TABLE spine.emergency_handoff_heads IN SHARE MODE")
    cur.execute("LOCK TABLE spine.emergency_handoff_revocations IN SHARE MODE")


def _rows(cur, tenant_id, episode_id):
    """ROWS(ep): steps 8–10 in the guards' own order — the card, the tenant's
    head, the episode, then its outbox and attempt rows — so the guards
    re-take held locks and add no edge."""
    card = cur.execute("SELECT card_id FROM spine.emergency_handoffs WHERE tenant_id=%s AND episode_id=%s",
                       (tenant_id, episode_id)).fetchone()[0]
    cur.execute("SELECT 1 FROM spine.cards WHERE tenant_id=%s AND card_id=%s FOR UPDATE", (tenant_id, card))
    cur.execute("SELECT 1 FROM spine.emergency_handoff_heads WHERE tenant_id=%s FOR UPDATE", (tenant_id,))
    cur.execute("SELECT 1 FROM spine.emergency_handoffs WHERE tenant_id=%s AND episode_id=%s FOR UPDATE",
                (tenant_id, episode_id))
    cur.execute("SELECT 1 FROM spine.emergency_handoff_outbox o JOIN spine.emergency_handoff_attempts a"
                " ON (a.tenant_id,a.attempt_id)=(o.tenant_id,o.attempt_id) WHERE o.tenant_id=%s"
                " AND a.episode_id=%s ORDER BY o.attempt_id FOR UPDATE", (tenant_id, episode_id))


def _manual(cur, tenant_id, episode_id, reason, out):
    cur.execute("UPDATE spine.emergency_handoffs SET phase='manual_required',manual_reason=%s"
                " WHERE tenant_id=%s AND episode_id=%s", (reason, tenant_id, episode_id))
    out["manual"][reason] = out["manual"].get(reason, 0) + 1


def _seen(tenant_id, attempt_id, store, digest, kind, receipt=None):
    """The typed observation: the guard binds it to the attempt and stamps its DB time."""
    return {"kind": kind, "store_uuid": str(store), "tenant_id": tenant_id, "attempt_id": attempt_id,
            "request_sha256": digest, "observed_at_db": None, "receipt": receipt}


def _observe(cur, tenant_id, attempt_id, store, digest, seen) -> bool:
    """Append the one lookup this transaction acts on (GD: an observation used
    for a real transition); the fake's status is passed through unchanged.
    Returns True iff `lookup_observations` actually grew (0127's
    `eh_attempt_guard` may `RETURN OLD` on repeated unavailable/conflict
    lookups without appending)."""
    before = cur.execute(
        "SELECT jsonb_array_length(lookup_observations) FROM spine.emergency_handoff_attempts"
        " WHERE tenant_id=%s AND attempt_id=%s",
        (tenant_id, attempt_id),
    ).fetchone()
    if before is None:
        return False
    after = cur.execute(
        "UPDATE spine.emergency_handoff_attempts SET lookup_observations=lookup_observations||%s::jsonb"
        " WHERE tenant_id=%s AND attempt_id=%s"
        " RETURNING jsonb_array_length(lookup_observations)",
        (json.dumps([_seen(tenant_id, attempt_id, store, digest, seen.status, seen.receipt)]),
         tenant_id, attempt_id),
    ).fetchone()
    return after is not None and after[0] > before[0]


def _lookup(fake, *, tenant_id: str, attempt_id: str, request_sha256: str):
    try:
        return fake.lookup(tenant_id=tenant_id, attempt_id=attempt_id, request_sha256=request_sha256)
    except RecursionError:
        _fail("store_refused", "The handoff receipt store lookup exceeded recursion limits.")


_CLOSE_ATTEMPTED: contextvars.ContextVar[set[int] | None] = contextvars.ContextVar(
    "_handoff_close_attempted", default=None
)


def _close_conn_once(conn) -> None:
    attempted = _CLOSE_ATTEMPTED.get()
    if attempted is not None:
        if id(conn) in attempted:
            return
        attempted.add(id(conn))
    try:
        conn.close()
    except Exception:  # noqa: BLE001 — never mask the prior error
        log.warning("emergency_handoff: failed to close non-idle/broken connection")


def _unless_idle(conn):
    """PR-125 R6 (door 4678 A3), first in both uncertain-ACK branches:
    psycopg opens a TOP-LEVEL transaction only on an IDLE connection. One
    left open in a transaction whose COMMIT was not acknowledged would turn
    the branch's "new top-level transaction", and every later move of the
    beat, into SAVEPOINTs inside the uncommitted one. So nothing is opened
    on it: it is closed (the server rolls the open transaction back) and the
    caller leaves by the world path, as for a closed connection."""
    if conn is None:
        return
    conn_is_mock = _is_unittest_mock(conn)
    closed = _read_conn_attr_safe(conn, _get_closed, "closed")
    if closed is _CONN_UNREADABLE:
        _close_conn_once(conn)
        return
    t_closed = type(closed)
    if closed is True or (t_closed is int and closed != 0):
        return
    if not (
        closed is False
        or (t_closed is int and closed == 0)
        or closed is _CONN_MISSING
        or (conn_is_mock and _is_unittest_mock(closed))
    ):
        _close_conn_once(conn)
        return
    broken = _read_conn_attr_safe(conn, _get_broken, "broken")
    if broken is _CONN_UNREADABLE:
        _close_conn_once(conn)
        return
    if (
        broken is not False
        and broken is not _CONN_MISSING
        and not (conn_is_mock and _is_unittest_mock(broken))
    ):
        _close_conn_once(conn)
        return
    info = _read_conn_attr_safe(conn, _get_info, "info")
    if info is _CONN_UNREADABLE:
        _close_conn_once(conn)
        return
    if info is _CONN_MISSING:
        return
    if info is None:
        _close_conn_once(conn)
        return
    tx_status = _read_conn_attr_safe(info, _get_tx_status, "transaction_status")
    if tx_status is _CONN_UNREADABLE:
        _close_conn_once(conn)
        return
    if tx_status is not psycopg.pq.TransactionStatus.IDLE and not (
        conn_is_mock and _is_unittest_mock(tx_status)
    ):
        _close_conn_once(conn)


def _uncertain(conn, tenant_id, attempt_id, cause):
    """TC U1 in a new top-level transaction: the possible entry owes reconciliation (reconcile, P)."""
    with conn.transaction(), conn.cursor() as cur:
        _pre(cur, tenant_id)
        # E-27: the siblings' order — ROWS(ep), the card before the attempt row, never after;
        # an attempt's episode never changes (eh_attempt_immutable), so it is read unlocked.
        ep = cur.execute("SELECT episode_id FROM spine.emergency_handoff_attempts WHERE tenant_id=%s"
                         " AND attempt_id=%s", (tenant_id, attempt_id)).fetchone()[0]
        _rows(cur, tenant_id, ep)
        cur.execute("UPDATE spine.emergency_handoff_attempts SET uncertainty_cause=%s"
                    " WHERE tenant_id=%s AND attempt_id=%s", (cause, tenant_id, attempt_id))


def _discover(conn, t, card, out):
    """A (plan §3.2): one card per transaction; the guard derives origin, basis,
    slots, phase, artifact and owner. A concurrent same-card discovery is a
    no-op (ON CONFLICT DO NOTHING). No lookup, no accept."""
    with conn.transaction(), conn.cursor() as cur:
        _pre(cur, t)
        if cur.execute("INSERT INTO spine.emergency_handoffs(tenant_id,card_id) VALUES(%s,%s)"
                       " ON CONFLICT (tenant_id,card_id) DO NOTHING RETURNING episode_id",
                       (t, card)).fetchone():
            out["discovered"] += 1


def _state(conn, t, ep, out):
    """A′ (plan §3.3): bind a waiting_proof episode the guard admits, or
    manualize a live or seam-manual one with the reason the guard computes,
    read here under ROWS(ep) — never a reason composed in Python. Returns
    the reason read (None while the authority is valid)."""
    with conn.transaction(), conn.cursor() as cur:
        _pre(cur, t)
        _rows(cur, t, ep)
        phase, manual, reason, bindable = cur.execute(
            "SELECT h.phase,h.manual_reason,spine.eh_invalid_reason(h)," + _BINDABLE +
            " FROM spine.emergency_handoffs h WHERE h.tenant_id=%s AND h.episode_id=%s", (t, ep)).fetchone()
        if bindable:  # authority_bound; next_due_at := origin, so pass 4 takes it this beat
            cur.execute("UPDATE spine.emergency_handoffs SET phase='queued' WHERE tenant_id=%s AND episode_id=%s",
                        (t, ep))
            out["bound"] += 1
        elif reason is not None and reason != "human_confirmed" and (phase in _LIVE or manual in _RECOVERABLE):
            # zz_eh_episode_mirrors then cancels pending rows and turns a
            # claimed one into reconcile (the guard sets recovery_pending).
            _manual(cur, t, ep, reason, out)
        return reason


def _drift(conn, t, ep, out):
    """Where holds are classified (Decision A9). A freeze, or a newly invalid
    authority, refuses `eh_entry_authority` at B or at the fence; a valid cap
    change does NOT refuse B (eh_current_epoch checks only the cap's shape) —
    at the fence it refuses `eh_entry_claim`, the pinned epoch no longer
    current. A null guard reason is drift: held, never manualized (B1). A
    non-null one is A′ now. PR-121 (iii): a queued episode whose artifact
    proof stopped being sealed (E-12) also reads as drift here — held,
    visible, paged; the label is approximate until E-12 is decided."""
    if _state(conn, t, ep, out) is None:
        out["held"]["drift"] += 1


def _clock(conn, t, ep, out):
    """PR-123: a DB clock regression manualizes `clock_uncertain` FIRST, in
    its own transaction, through the episode's manual branch (which sets
    recovery_pending). Only a live or seam-manual episode can take it."""
    with conn.transaction(), conn.cursor() as cur:
        _pre(cur, t)
        _rows(cur, t, ep)
        phase, manual = cur.execute("SELECT phase,manual_reason FROM spine.emergency_handoffs"
                                    " WHERE tenant_id=%s AND episode_id=%s", (t, ep)).fetchone()
        if phase in _LIVE or manual in _RECOVERABLE:
            _manual(cur, t, ep, "clock_uncertain", out)


def _ahead(conn, t, ep, began, out):
    """Pass 1e: one episode whose callback is still ahead of the clock after
    a beat, or whose last observation is itself ahead of the clock (either
    arm), re-read under PRE(t) and ROWS(ep) and handed to a human as
    `manual_required / clock_uncertain` (the guard admits it only while the
    origin is ahead of the moment of the write, or the moment is behind the
    last observation). The page follows in pass 5 by the existing rule; a
    re-read that finds it moved writes nothing."""
    with conn.transaction(), conn.cursor() as cur:
        _pre(cur, t)
        _rows(cur, t, ep)
        row = cur.execute("SELECT 1 FROM spine.emergency_handoffs h WHERE h.tenant_id=%s AND h.episode_id=%s"
                          " AND h.phase IN ('waiting_proof','queued') AND h.origin_basis='callback_stage'"
                          " AND h.origin_at>clock_timestamp()"
                          " AND (h.last_observed_at<%s OR h.last_observed_at>clock_timestamp())",
                          (t, ep, began)).fetchone()
        if row is not None:
            _manual(cur, t, ep, "clock_uncertain", out)


def _record(conn, t, ep, out):
    """Pass 2b: S1's once-only earlier origin, else the missed first deadline."""
    with conn.transaction(), conn.cursor() as cur:
        _pre(cur, t)
        _rows(cur, t, ep)
        row = cur.execute("SELECT h.origin_basis,h.origin_at," + _EARLIER + "," + _LATE +
                          " FROM spine.emergency_handoffs h WHERE h.tenant_id=%s AND h.episode_id=%s"
                          " AND h.phase<>'human_confirmed'", (t, ep)).fetchone()
        if row is None:
            return
        basis, origin, earlier, late = row
        if basis == "discovery_only" and earlier is not None and earlier < origin:
            cur.execute("UPDATE spine.emergency_handoffs SET origin_at=%s,origin_basis='callback_stage',"
                        "first_due_at=%s::timestamptz+interval '60 seconds' WHERE tenant_id=%s AND episode_id=%s",
                        (earlier, earlier, t, ep))
            out["origin_corrected"] += 1
        elif late:  # the guard overwrites the value with its own moment
            cur.execute("UPDATE spine.emergency_handoffs SET first_deadline_missed_at=clock_timestamp()"
                        " WHERE tenant_id=%s AND episode_id=%s", (t, ep))
            out["deadline_missed"] += 1


def _recover(conn, t, ep, attempt, fake, out):
    """D (plan §3.6, §4): lookup first, under the locks, for the same id and
    request hash — never an accept, and no permit consumed."""
    with conn.transaction(), conn.cursor() as cur:
        _pre(cur, t)
        _rows(cur, t, ep)
        row = cur.execute(
            "SELECT o.state,a.expected_store_uuid,a.request_sha256,h.recovery_pending,"
            "clock_timestamp()<h.last_observed_at FROM spine.emergency_handoff_outbox o"
            " JOIN spine.emergency_handoff_attempts a ON (a.tenant_id,a.attempt_id)=(o.tenant_id,o.attempt_id)"
            " JOIN spine.emergency_handoffs h ON (h.tenant_id,h.episode_id)=(a.tenant_id,a.episode_id)"
            " WHERE o.tenant_id=%s AND o.attempt_id=%s AND o.state IN ('claimed','reconcile')"
            " AND (o.lease_expires_at IS NULL OR o.lease_expires_at<=clock_timestamp())",
            (t, attempt)).fetchone()
        if row is None:
            return None
        state, store, digest, pending, regressed = row
        if regressed:
            return "regressed"  # PR-123: never a not_seen under a regression
        if fake is None or str(store) != fake.store_uuid:
            # No lookup is possible, and a different store never turns an old
            # uncertain attempt into not_seen (GD §1): an expired claim is
            # marked once (U1: reconcile, P); a reconcile row waits.
            if state == "claimed":
                cur.execute("UPDATE spine.emergency_handoff_attempts SET uncertainty_cause="
                            "'unresolved_claim_recovered' WHERE tenant_id=%s AND attempt_id=%s", (t, attempt))
            return None
        seen = _lookup(fake, tenant_id=t, attempt_id=attempt, request_sha256=digest)
        appended = _observe(cur, t, attempt, store, digest, seen)
        if seen.status == "not_seen":
            # The settle target is the guard's: pending while no reason is
            # computed (drift included), cancelled once one is (U5/U6).
            reason = cur.execute("SELECT spine.eh_invalid_reason(h) FROM spine.emergency_handoffs h"
                                 " WHERE h.tenant_id=%s AND h.episode_id=%s", (t, ep)).fetchone()[0]
            cur.execute("UPDATE spine.emergency_handoff_outbox SET state=%s WHERE tenant_id=%s AND attempt_id=%s",
                        ("pending" if reason is None else "cancelled", t, attempt))
        elif seen.status in ("accepted", "refused") and pending:
            # TC S3: the first known outcome and the close of its recovery, one commit (PR-133 (2); door 4690 A4).
            cur.execute("UPDATE spine.emergency_handoffs SET recovery_pending=false"
                        " WHERE tenant_id=%s AND episode_id=%s", (t, ep))
        if appended:
            out["recovered"] += 1
    return None


def _restore(conn, t, ep, fake, out):
    """S2: a seam-manual episode resumes on its same authority once the seam
    answers; with a pending attempt, only after a fresh not_seen appended in
    this same transaction. A refusal by drift is a hold (Decision A3)."""
    with conn.transaction(), conn.cursor() as cur:
        _pre(cur, t)
        _rows(cur, t, ep)
        row = cur.execute(
            "SELECT a.attempt_id,a.status,a.outcome,a.expected_store_uuid,a.request_sha256,o.state,"
            "clock_timestamp()<h.last_observed_at,x.ratifier_operator_id,x.owner_operator_id,"
            "h.owner_operator_id FROM spine.emergency_handoffs h"
            " LEFT JOIN spine.emergency_handoff_artifacts x ON (x.tenant_id,x.artifact_id)=(h.tenant_id,h.artifact_id)"
            " LEFT JOIN spine.emergency_handoff_attempts a"
            " ON (a.tenant_id,a.episode_id,a.contact_index)=(h.tenant_id,h.episode_id,h.contact_index)"
            " LEFT JOIN spine.emergency_handoff_outbox o ON (o.tenant_id,o.attempt_id)=(a.tenant_id,a.attempt_id)"
            " WHERE h.tenant_id=%s AND h.episode_id=%s AND h.phase='manual_required'"
            " AND h.manual_reason IN ('adapter_missing','backend_unavailable') AND NOT h.recovery_pending"
            " AND NOT EXISTS(SELECT 1 FROM spine.emergency_handoff_attempts y WHERE y.tenant_id=h.tenant_id"
            " AND y.episode_id=h.episode_id AND y.outcome='accepted')", (t, ep)).fetchone()
        if row is None:
            return None
        (attempt, status, outcome, store, digest, state, regressed,
         ratifier_oid, art_owner_oid, ep_owner_oid) = row
        if regressed:
            return "regressed"
        if _has_shield_actor(cur, t, ratifier_oid, art_owner_oid, ep_owner_oid):
            _fail("owner_unavailable",
                  "The handoff's named actor or episode owner holds a shield seat.")
        phase = "queued"
        if attempt is not None:
            if status == "observed":
                if outcome != "refused":
                    return None
                phase = "awaiting_human"  # a known refusal keeps its entry-based cadence
            else:
                if state != "pending" or str(store) != fake.store_uuid:
                    return None
                seen = _lookup(fake, tenant_id=t, attempt_id=str(attempt), request_sha256=digest)
                _observe(cur, t, str(attempt), store, digest, seen)
                if seen.status != "not_seen":
                    return None  # U2a/U3/U7: the guard records what the seam said
        cur.execute("UPDATE spine.emergency_handoffs SET phase=%s,manual_reason=NULL"
                    " WHERE tenant_id=%s AND episode_id=%s", (phase, t, ep))
        out["restored"] += 1
    return None


def _intent(conn, t, ep, fake, claimant, out):
    """Pass 4's one episode under ROWS(ep): the ladder's A′ moves, U0, or B
    (plan §3.4). Returns "advanced" after contact_advanced, the committed
    intent (attempt, generation, permit, artifact) once B's COMMIT
    acknowledgment is observed — the block returned normally — or None."""
    intent, body_done = None, False
    try:
        with conn.transaction(), conn.cursor() as cur:
            _pre(cur, t)
            _rows(cur, t, ep)
            row = cur.execute(
                "SELECT h.phase,h.contact_index,h.artifact_id,spine.eh_invalid_reason(h),"
                "jsonb_array_length(x.artifact_snapshot->'contacts'),a.attempt_id,a.status,"
                "a.expected_store_uuid,o.state,x.ratifier_operator_id,x.owner_operator_id,"
                "h.owner_operator_id FROM spine.emergency_handoffs h"
                " LEFT JOIN spine.emergency_handoff_artifacts x ON (x.tenant_id,x.artifact_id)=(h.tenant_id,h.artifact_id)"
                " LEFT JOIN spine.emergency_handoff_attempts a"
                " ON (a.tenant_id,a.episode_id,a.contact_index)=(h.tenant_id,h.episode_id,h.contact_index)"
                " LEFT JOIN spine.emergency_handoff_outbox o ON (o.tenant_id,o.attempt_id)=(a.tenant_id,a.attempt_id)"
                " WHERE h.tenant_id=%s AND h.episode_id=%s AND h.phase IN ('queued','awaiting_human')"
                " AND NOT h.recovery_pending AND h.next_due_at<=clock_timestamp() AND NOT EXISTS("
                "SELECT 1 FROM spine.emergency_handoff_attempts y JOIN spine.emergency_handoff_outbox z"
                " ON (z.tenant_id,z.attempt_id)=(y.tenant_id,y.attempt_id) WHERE y.tenant_id=h.tenant_id"
                " AND y.episode_id=h.episode_id AND z.state IN ('claimed','reconcile'))", (t, ep)).fetchone()
            if row is None:
                return None
            (phase, index, artifact, reason, contacts, attempt, status, store, state,
             ratifier_oid, art_owner_oid, ep_owner_oid) = row
            if reason is not None:
                if reason != "human_confirmed":
                    _manual(cur, t, ep, reason, out)
                return None
            if _has_shield_actor(cur, t, ratifier_oid, art_owner_oid, ep_owner_oid):
                _fail("owner_unavailable",
                      "The handoff's named actor or episode owner holds a shield seat.")
            if phase == "awaiting_human":
                if status != "observed":
                    return None
                if index + 1 < contacts:  # contact_advanced; due at the prior DB entry_at + 60 s
                    cur.execute("UPDATE spine.emergency_handoffs SET contact_index=contact_index+1,phase='queued'"
                                " WHERE tenant_id=%s AND episode_id=%s", (t, ep))
                    out["advanced"] += 1
                    return "advanced"
                _manual(cur, t, ep, "ladder_exhausted", out)
                return None
            if fake is None or (store is not None and str(store) != fake.store_uuid):
                _manual(cur, t, ep, "adapter_missing", out)  # U0: no seam, or the pinned store absent
                return None
            if attempt is None:
                attempt = cur.execute(
                    "INSERT INTO spine.emergency_handoff_attempts(tenant_id,episode_id,contact_index,"
                    "expected_store_uuid) VALUES(%s,%s,%s,%s) RETURNING attempt_id",
                    (t, ep, index, fake.store_uuid)).fetchone()[0]
            elif state != "pending":
                return None
            generation = cur.execute(
                "UPDATE spine.emergency_handoff_outbox SET state='claimed',claimant=%s"
                " WHERE tenant_id=%s AND attempt_id=%s AND state='pending' RETURNING lease_generation",
                (claimant, t, attempt)).fetchone()[0]
            permit = cur.execute("INSERT INTO spine.emergency_handoff_permits(tenant_id,attempt_id)"
                                 " VALUES(%s,%s) RETURNING permit_id", (t, attempt)).fetchone()[0]
            intent = (str(attempt), generation, str(permit), str(artifact))
            body_done = True  # PR-90's body-end marker: only the COMMIT is left
    except psycopg.Error as exc:
        if not body_done or (exc.sqlstate and not _conn_closed_or_broken(conn)):
            raise  # a certain rollback; the caller classifies the refusal
        # TC U8: B's COMMIT acknowledgment is uncertain. This invocation calls
        # nothing and looks nothing up; a committed claim is D's, after its
        # lease, and a slot that never committed is re-prepared as the same id.
        log.warning("emergency_handoff: intent ACK uncertain; attempt %s generation %s — no call made",
                    intent[0], intent[1])
        _unless_idle(conn)
        if _conn_unusable(conn):
            raise psycopg.OperationalError(f"intent ACK uncertain for attempt {intent[0]}") from exc
        return None
    out["claimed"] += 1
    return intent


def _enter(conn, t, ep, fake, claimant, attempt, generation, permit, artifact, out):
    """C (plan §3.5), only for the (attempt, generation, permit) whose B this
    invocation committed with an observed ACK. C.1 refines the capability in
    its own transaction; C.2 is the fence: PRE, ROWS, the re-read, the
    same-id lookup, lock 3 (eh_validate_entry) and the one bounded call, with
    every lock held until outcome, proof and projection commit together."""
    authority = load_authority(conn, tenant_id=t, artifact_id=artifact)  # C.1: a refusal is no call
    if (not _is_issued_authority(authority)
            or authority.tenant_id != t
            or authority.artifact_id != artifact):
        _fail("store_refused", "Load standing authority from its persisted record.")
    outcome, body_done = None, False
    try:
        with conn.transaction(), conn.cursor() as cur:
            _pre(cur, t)
            _rows(cur, t, ep)
            actors = cur.execute(
                "SELECT h.owner_operator_id, x.ratifier_operator_id, x.owner_operator_id "
                "FROM spine.emergency_handoffs h "
                "LEFT JOIN spine.emergency_handoff_artifacts x "
                "ON (x.tenant_id, x.artifact_id) = (h.tenant_id, h.artifact_id) "
                "WHERE h.tenant_id = %s AND h.episode_id = %s",
                (t, ep),
            ).fetchone()
            if actors is not None and _has_shield_actor(cur, t, *actors):
                _fail("owner_unavailable",
                      "The handoff's named actor or episode owner holds a shield seat.")
            row = cur.execute(
                "SELECT a.request_snapshot,a.request_sha256,a.request_canonical_hex,a.expected_store_uuid"
                " FROM spine.emergency_handoff_attempts a"
                " JOIN spine.emergency_handoff_outbox o ON (o.tenant_id,o.attempt_id)=(a.tenant_id,a.attempt_id)"
                " JOIN spine.emergency_handoff_permits p ON (p.tenant_id,p.attempt_id)=(a.tenant_id,a.attempt_id)"
                " WHERE a.tenant_id=%s AND a.attempt_id=%s AND a.status='prepared' AND o.state='claimed'"
                " AND o.claimant=%s AND o.lease_generation=%s AND p.permit_id=%s AND p.generation=%s",
                (t, attempt, claimant, generation, permit, generation)).fetchone()
            if row is None:
                return None  # the fence's re-read refuses first (door 4659 A9): zero calls
            request, digest, raw, store = row
            if (type(request) is not dict
                    or not all(k in request for k in ("contact_index", "artifact_id",
                                                      "artifact_sha256", "contact_ref", "endpoint"))
                    or type(digest) is not str):
                _fail("store_refused", "The prepared request does not bind its loaded authority.")
            raw_bytes = _canonical_hex_bytes(raw)
            if raw_bytes is None:
                _fail("store_refused", "The prepared request does not bind its loaded authority.")
            index = request["contact_index"]
            if (type(index) is not int or index < 0 or index >= len(authority.contacts)
                    or type(request["artifact_id"]) is not str
                    or type(request["artifact_sha256"]) is not str
                    or type(request["contact_ref"]) is not str
                    or type(request["endpoint"]) is not str
                    or (request["artifact_id"], request["artifact_sha256"])
                    != (authority.artifact_id, authority.artifact_sha256)
                    or (request["contact_ref"], request["endpoint"]) != authority.contacts[index]
                    or hashlib.sha256(raw_bytes).hexdigest() != digest):
                _fail("store_refused", "The prepared request does not bind its loaded authority.")
            seen = _lookup(fake, tenant_id=t, attempt_id=attempt, request_sha256=digest)
            if seen.status != "not_seen":
                # U7 (known history, no accept) or U2b/U3 (reconcile, P).
                _observe(cur, t, attempt, store, digest, seen)
                outcome = seen.status
            else:
                # The not_seen used for entry is not appended; lock 3 returns
                # entry_at = clock_timestamp(), the last statement before the call.
                entry_row = cur.execute("SELECT spine.eh_validate_entry(%s,%s,%s,%s,%s::jsonb)",
                                        (t, attempt, permit, claimant,
                                         json.dumps(_seen(t, attempt, store, digest, "not_seen")))).fetchone()
                entry = entry_row[0] if entry_row else None
                if type(entry) is not dict or entry.get("first_due_at_db") is None:
                    _fail("store_refused", "The episode has no first due time to bind an entry to.")
                try:
                    entry_bytes = canonical(entry)
                except (HandoffRefused, ValueError):
                    _fail("store_refused", "The entry metadata does not verify.")
                started = time.monotonic()
                try:
                    result = fake.accept(raw_bytes, entry=entry_bytes)
                except Exception as exc:  # noqa: BLE001 — U1, whatever escaped the callback
                    raise _CallbackError(type(exc).__name__) from exc
                # Contract §5: over 1 s is an over-budget observation, never a
                # proof of preemption; the locks stayed held throughout.
                out["over_budget"] += int(time.monotonic() - started > 1.0)
                out["entered"] += 1
                outcome = result.status
                if outcome in ("accepted", "refused"):
                    cur.execute("UPDATE spine.emergency_handoff_attempts SET receipt_snapshot=%s::jsonb,"
                                "result_provenance='accept_result' WHERE tenant_id=%s AND attempt_id=%s",
                                (json.dumps(result.receipt), t, attempt))
                else:  # unavailable/conflict, passed through unchanged (PR-121 (ii))
                    cur.execute("UPDATE spine.emergency_handoff_attempts SET actual_result_kind=%s,"
                                "result_provenance='accept_result' WHERE tenant_id=%s AND attempt_id=%s",
                                (outcome, t, attempt))
            body_done = True
    except _CallbackError as exc:
        # TC U1: the callback raised, so its outcome transaction rolled back;
        # the possible entry is marked in a new one. Never a second accept.
        _uncertain(conn, t, attempt, "callback_error")
        out["failures"].append({"episode_id": ep, "error": str(exc)})
        return None
    except psycopg.Error as exc:
        if not body_done or (exc.sqlstate and not _conn_closed_or_broken(conn)):
            raise  # rolled back; after a call, D reconciles by lookup once the lease expires
        _unless_idle(conn)
        if _conn_unusable(conn):  # as U8: nothing is written; the world path reconnects
            raise psycopg.OperationalError(f"outcome ACK uncertain for attempt {attempt}") from exc
        # Decision A5 (TC U1): the fence's COMMIT ACK is uncertain on a live
        # connection. One new transaction asks the attempt guard: a refusal
        # `eh_attempt_immutable` proves the fence committed (the attempt is
        # observed); success proves it did not — the row is now reconcile with
        # P, and pass 3 reconciles it lookup-first after the lease.
        try:
            _uncertain(conn, t, attempt, "outcome_commit_ack_uncertain")
        except psycopg.Error as refused:
            if refused.diag.constraint_name != "eh_attempt_immutable":
                raise
            log.warning("emergency_handoff: outcome ACK uncertain; attempt %s already observed", attempt)
        return None
    out[outcome if outcome in ("accepted", "refused") else "unknown"] += 1
    return None


def _dispatch(conn, t, ep, fake, claimant, out):
    """Pass 4's one episode: an advance and the next contact's start happen
    in ONE beat (PR-124), then the fence for the intent just acknowledged."""
    intent = _intent(conn, t, ep, fake, claimant, out)
    if intent == "advanced":
        intent = _intent(conn, t, ep, fake, claimant, out)
    if intent and intent != "advanced":
        _enter(conn, t, ep, fake, claimant, *intent, out)


def _page_owed(conn, t, ep, contact, ack_minutes, pages):
    """Pass 5, one owed episode (PR-125 R2), window-blind (Contract §4:
    "Immediate manual state or any overdue first/next deadline creates a
    page"). Under PRE(t) — the enclosure, the timeouts, the table locks —
    and ROWS(ep), re-read what is owed and act on the re-read: a
    confirmation or a page that raced the nomination is seen first. With a
    contact, `_page` (paging's own, byte-identical; its transaction nests)
    writes the row and its `page.sent`, one per subject ever. Without one,
    the episode reads `unconfigured_contact` and no page is fabricated; a
    later contact pages it, since the owed read keys on `page_id IS NULL`."""
    with conn.transaction(), conn.cursor() as cur:
        _pre(cur, t)
        _rows(cur, t, ep)
        row = cur.execute("SELECT h.card_id,h.page_status FROM spine.emergency_handoffs h"
                          " WHERE h.tenant_id=%s AND h.episode_id=%s AND " + _PAGE_OWED, (t, ep)).fetchone()
        if row is None:
            return None
        card, status = row
        if contact is not None:
            pages["sent"] += _page(conn, tenant_id=t, subject_kind="emergency_handoff", subject_id=ep,
                                   card_id=card, contact_ref=contact[0], channel=contact[1],
                                   ack_minutes=ack_minutes, extra={})
        elif status == "not_due":
            cur.execute("UPDATE spine.emergency_handoffs SET page_status='unconfigured_contact'"
                        " WHERE tenant_id=%s AND episode_id=%s AND page_id IS NULL AND page_status='not_due'",
                        (t, ep))
            pages["unconfigured"] += cur.rowcount


def _page_stale(conn, t, page, ep, pages):
    """Pass 5, one overdue emergency page (PR-125 R2): under PRE(t) and
    ROWS(ep) for the page's subject episode, seal it stale exactly once —
    the UPDATE re-reads that it is still unacknowledged, unsealed and past
    its deadline — and stage `page.stale_escalated`, whose honesty is the
    incumbent's: no second on-call, no cascade."""
    with conn.transaction(), conn.cursor() as cur:
        _pre(cur, t)
        _rows(cur, t, ep)
        row = cur.execute("UPDATE spine.pages SET stale_sealed_at=now() WHERE tenant_id=%s AND page_id=%s"
                          " AND subject_kind='emergency_handoff' AND acked_at IS NULL AND stale_sealed_at IS NULL"
                          " AND ack_deadline<now() RETURNING card_id,ack_deadline", (t, page)).fetchone()
        if row is None:
            return None
        cur.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(%s,%s,%s,%s)",
                    (t, row[0], "page.stale_escalated", json.dumps({
                        "page_id": page, "subject_kind": "emergency_handoff", "subject_id": ep,
                        "ack_deadline": row[1].isoformat(), "cascade": "none_configured",
                        "_actor": {"type": "system_job", "ref": "paging.sweep"}})))
        pages["stale"] += 1


def _isolated(conn, t, key, out, step, *, label="episode_id", classify=True):
    """One nominated row's move, isolated (plan §3.7). Contention is counted
    and the next row taken (no broad retry); `eh_budget` is held.cap; drift
    and a moved authority go to `_drift`; a clock regression to `_clock`;
    any other refusal is a failure `{episode_id, error: TypeName}`.
    `not_fictional` (Decision A4) and a closed connection escape to the organ."""
    token = _CLOSE_ATTEMPTED.set(set()) if _CLOSE_ATTEMPTED.get() is None else None
    try:
        try:
            if step() == "regressed":
                _isolated(conn, t, key, out, lambda: _clock(conn, t, key, out), classify=False)
        except (HandoffRefused, psycopg.Error, RecursionError) as exc:
            refusal = exc.code if isinstance(exc, HandoffRefused) else None
            if _conn_unusable(conn):
                _unless_idle(conn)
                raise
            if refusal == "not_fictional":
                raise
            name = exc.diag.constraint_name if isinstance(exc, psycopg.Error) else None
            if isinstance(exc, psycopg.Error) and exc.sqlstate in _CONTENTION:
                out["contention"] += 1
            elif name == "eh_budget":
                out["held"]["cap"] += 1  # Contract §6: overload queues visibly; nothing refunded
            elif classify and name == "eh_clock_uncertain":
                _isolated(conn, t, key, out, lambda: _clock(conn, t, key, out), classify=False)
            elif classify and (name in ("eh_entry_authority", "eh_entry_claim") or refusal in _MOVED):
                _isolated(conn, t, key, out, lambda: _drift(conn, t, key, out), classify=False)
            else:
                out["failures"].append({label: key, "error": type(exc).__name__})
        except BaseException:
            _unless_idle(conn)
            raise
    finally:
        if token is not None:
            _CLOSE_ATTEMPTED.reset(token)


def _nominate(conn, t, sql, params):
    """A pass's nomination: a plain SELECT outside any transaction, after THE ONE GUARD."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, t)
        return [tuple(str(v) for v in row) for row in cur.execute(sql, params).fetchall()]


def _validate_fake(fake) -> str:
    if type(fake) is not GovernedHandoffFake:
        _fail("store_refused", "A concrete governed handoff fake store is required.")
    try:
        store_uuid = fake.store_uuid
        path = fake.path
        enrollment = fake.enrollment
    except Exception:
        _fail("store_refused", "A concrete governed handoff fake store is required.")
    if type(store_uuid) is not str:
        _fail("store_refused", "A concrete governed handoff fake store is required.")
    try:
        canonical_store_uuid = str(UUID(store_uuid))
    except (ValueError, AttributeError, TypeError, OverflowError):
        _fail("store_refused", "A concrete governed handoff fake store is required.")
    if canonical_store_uuid != store_uuid:
        _fail("store_refused", "A concrete governed handoff fake store is required.")
    if type(path) is not _PATH_TYPE or type(enrollment) is not _PATH_TYPE:
        _fail("store_refused", "A concrete governed handoff fake store is required.")
    return canonical_store_uuid


def sweep(conn, *, tenant_id, fake, claimant, out=None) -> dict:
    """THE GOVERNED HANDOFF PERFORMER — the worker's `emergency_handoff` organ.

    Runs on every beat, with or without a seam. `fake` is the concrete
    `GovernedHandoffFake` the worker recognised by its exact type, or None.
    Refuses, before any SQL, a connection that is not idle, autocommit and
    READ COMMITTED — psycopg's own `isolation_level` included — and commits
    or rolls back nothing of a caller's. Then, before any nomination or
    write, a campus that is not synthetic: `not_fictional`, the enclosure's
    own refusal, loud even on an idle campus (PR-125 R1). Then the passes,
    in order, each move its own top-level transaction under PRE(t) and
    ROWS(ep), isolated per row (`_isolated`):

      1. discovery (A), then 1b. SMS-only `engaged` cards as manual
      obligations (PR-126 (4)), then 1c. web `engaged` cards with no render
      confirmation from their page, past the provisional clock, as manual
      obligations (J6, ruling 246), then 1d. the bare `engaged` card an
      un-anchored appeal births (ruling 252); 2a. state the guard can move now — bind or
      manualize; 2b. records owed once — the missed deadline, S1; 3.
      recovery and restoration — expired claims, reconcile rows, seam
      restorations, three bounded arms (Decision A3); 4. the ladder's moves
      and dispatch — B, its observed ACK, then C; 5. the emergency pages,
      window-blind — owed pages, then stale seals (PR-125 R2, R3).

    Decisions read `clock_timestamp()`, never a worker `now`. It never
    confirms a handoff, releases a hold, chooses recipients, re-authorizes,
    resets an origin, refunds a reservation or manualizes a drift. Returns
    counts and record ids only — never a person, endpoint, body or receipt.
    `out`, when given, is the dict the counts are written into as they are
    taken, so a caller that catches an error escaping after the entry checks
    still holds what was counted (the worker's `_handoff`, R4).

    WHAT EACH COUNT COUNTS (PR-125 R7). A count is taken when its statement
    ran, before its transaction's COMMIT, so a COMMIT refused afterwards
    leaves it counted — except `claimed`, `accepted`, `refused` and
    `unknown`, taken after the COMMIT returned.
      discovered — pass-1, pass-1b, pass-1c and pass-1d episodes this sweep's
        INSERT created (a concurrent same-card discovery creates none).
      bound — waiting_proof→queued bindings `_state` wrote, in pass 2a or
        in a drift re-read of any pass.
      claimed — B intents whose COMMIT was acknowledged (pending→claimed,
        one permit); an uncertain intent ACK (TC U8) is not counted.
      entered — `fake.accept` calls that returned, counted inside the fence
        before its outcome write: an outcome write refused afterwards
        (door 4679 A7, beside `contention`) and Decision A5's uncertain
        outcome ACK (door 4678 A2) count `entered` and no outcome.
      accepted / refused — fence transactions that committed with that
        outcome, from this beat's accept OR from the same-id lookup finding
        known history (U7: counted though no accept ran, door 4678 A2).
      unknown — fence transactions that committed with an unavailable or
        conflict result, from the accept or from the lookup.
      recovered — the lookups appended by pass 3's first two arms (expired
        claims and reconcile rows), whatever the seam said (not_seen,
        accepted, refused, unavailable or conflict). The restoration arm's
        own lookup is appended and counted in no key; a restoration it
        permits is counted in `restored`.
      restored — S2 restorations written; advanced — contact_advanced
        writes; deadline_missed — first-deadline misses written;
        origin_corrected — S1 origin corrections written.
      manual — {reason: n}, manual_required writes by reason: the guard's
        own reason, or the performer's `ladder_exhausted`,
        `adapter_missing` or `clock_uncertain`.
      held — {drift, cap}; neither is retried in the beat. `drift` counts a
        row refused `eh_entry_authority` or `eh_entry_claim`, or whose
        authority moved, only when the re-read under the locks finds no
        guard reason. With a reason, a row still live or seam-manual is
        manualized and counted in `manual`; a re-read that finds it
        confirmed or already manual writes nothing and counts it in no key.
        `cap` counts rows refused `eh_budget`.
      contention — row moves refused 55P03, 57014, 40P01 or 40001, in any
        pass (pass 5 included), once per refusal.
      over_budget — accept calls that took over one second (monotonic).
      failures — [{card_id | episode_id | page_id: the id, error: the
        exception's type name}], one per row move that raised any other
        refusal (card_id in passes 1, 1b, 1c and 1d, page_id for a stale seal), and one per
        `callback_error`.
      pages — pass 5, present once its configuration reads succeeded:
        {sent: page rows `_page` inserted, unconfigured: episodes marked
        `unconfigured_contact`, stale: emergency pages sealed stale}.
    """
    t = _entry_tenant(conn, tenant_id)
    if (type(claimant) is not str or not 1 <= len(claimant) <= 128
            or not is_visible_single_line(claimant)):
        _fail("invalid_body", "A visible single-line claimant is required.", 422)
    fake_store_uuid = _validate_fake(fake) if fake is not None else None
    if out is not None and type(out) is not dict:
        _fail("invalid_body", "Sweep output accumulator must be a dict.", 422)
    if out is not None:
        out.clear()
    # ponytail: the version-1 constant, not a read of the row — the row is
    # immutable and every transaction's _start refuses one that differs.
    n = SETTINGS["batch_limit"]
    with conn.cursor() as cur:  # R1: the enclosure, before any nomination or write
        assert_session_tenant(cur, t)
        _fictional(cur, t)
        # this run's start on the database's clock: pass 1e moves only what
        # an earlier beat already saw waiting
        began_row = cur.execute("SELECT clock_timestamp()").fetchone()
        if not began_row:
            _fail("connection_contract", "The database clock is unavailable.")
        began = began_row[0]
    out = {} if out is None else out
    out.update({"discovered": 0, "bound": 0, "claimed": 0, "entered": 0, "accepted": 0, "refused": 0,
                "unknown": 0, "recovered": 0, "restored": 0, "advanced": 0, "deadline_missed": 0,
                "origin_corrected": 0, "manual": {}, "held": {"drift": 0, "cap": 0}, "contention": 0,
                "over_budget": 0, "failures": []})
    for (card,) in _nominate(conn, t, _UNDISCOVERED, (t, n)):
        _isolated(conn, t, card, out, lambda: _discover(conn, t, card, out), label="card_id", classify=False)
    for (card,) in _nominate(conn, t, _SMS_ONLY_ENGAGED, (t, n)):
        _isolated(conn, t, card, out, lambda: _discover(conn, t, card, out), label="card_id", classify=False)
    for (card,) in _nominate(conn, t, _UNRENDERED_ENGAGED, (t, UNRENDERED_MINUTES, n)):
        _isolated(conn, t, card, out, lambda: _discover(conn, t, card, out), label="card_id", classify=False)
    for (card,) in _nominate(conn, t, _APPEAL_ENGAGED, (t, n)):
        _isolated(conn, t, card, out, lambda: _discover(conn, t, card, out), label="card_id", classify=False)
    for (ep,) in _nominate(conn, t, _AHEAD, (t, began, n)):
        _isolated(conn, t, ep, out, lambda: _ahead(conn, t, ep, began, out), classify=False)
    for (ep,) in _nominate(conn, t, _AHEAD_STEPPED, (t, n)):
        _isolated(conn, t, ep, out, lambda: _ahead(conn, t, ep, began, out), classify=False)
    for (ep,) in _nominate(conn, t, _MOVABLE, (t, n)):
        _isolated(conn, t, ep, out, lambda: _state(conn, t, ep, out))
    for (ep,) in _nominate(conn, t, _OWED, (t, n)):
        _isolated(conn, t, ep, out, lambda: _record(conn, t, ep, out))
    for ep, attempt in _nominate(conn, t, _EXPIRED, (t, n)):
        _isolated(conn, t, ep, out, lambda: _recover(conn, t, ep, attempt, fake, out))
    if fake is not None:
        for ep, attempt in _nominate(conn, t, _RECONCILE, (t, fake_store_uuid, n)):
            _isolated(conn, t, ep, out, lambda: _recover(conn, t, ep, attempt, fake, out))
        for (ep,) in _nominate(conn, t, _RESTORABLE, (t, fake_store_uuid, n)):
            _isolated(conn, t, ep, out, lambda: _restore(conn, t, ep, fake, out))
    for (ep,) in _nominate(conn, t, _DUE, (t, n)):
        _isolated(conn, t, ep, out, lambda: _dispatch(conn, t, ep, fake, claimant, out))
    # Pass 5's configuration: plain reads before the loop, as sweep_pages
    # makes them; a missing ack-clock row raises LookupError loudly.
    with conn.cursor() as cur:
        assert_session_tenant(cur, t)
        ack = _ack_minutes(cur)
        contact = cur.execute("SELECT contact_ref,channel FROM spine.oncall_contacts WHERE tenant_id=%s",
                              (t,)).fetchone()
    pages = out["pages"] = {"sent": 0, "unconfigured": 0, "stale": 0}
    for (ep,) in _nominate(conn, t, _UNPAGED, (t, contact is not None)):
        _isolated(conn, t, ep, out, lambda: _page_owed(conn, t, ep, contact, ack, pages), classify=False)
    for page, ep in _nominate(conn, t, _STALE, (t,)):
        _isolated(conn, t, page, out, lambda: _page_stale(conn, t, page, ep, pages),
                  label="page_id", classify=False)
    return out
