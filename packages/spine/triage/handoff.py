"""PR89 corrected Cut B: fictional standing authority, without a handoff performer.

The HTTP route witnesses a directory session. Neither a Python object nor a
GUC authenticates that session against a hostile holder of application SQL
credentials. Schema guards bind valid actors, immutable snapshots and atomic
proof; they are not cryptographic HTTP-session provenance. No provider,
discover/sweep, retry, clock firing or dispatch is implemented in this cut.
"""
from __future__ import annotations

import base64
from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import json
import re
from uuid import UUID

import psycopg

from packages.spine.api.session import WitnessedOperator
from packages.spine.reasons import has_visible_character
from packages.spine.tenancy import assert_session_tenant

SCHEMA = "emergency-handoff/v1"
TEMPLATE_ID = "fictional_referral_v1"
TEMPLATE = ("Fictional emergency handoff for card {card_id}; report {report_id}. "
            "Use the campus manual safety protocol.")
SETTINGS = {
    "first_deadline_seconds": 60, "next_contact_seconds": 60,
    "artifact_validity_seconds": 604800, "lease_seconds": 10,
    "permit_entry_seconds": 10, "callback_budget_ms": 1000,
    "queue_age_seconds": 60, "rolling_window_seconds": 60,
    "reservation_horizon_seconds": 70, "max_starts": 10,
    "batch_limit": 20, "lock_timeout_ms": 250,
    "statement_timeout_ms": 2000, "fake_busy_timeout_ms": 100,
}
# This is a supported-version shape, NOT a second mutable policy store.
# The operative values are read from the immutable database version row.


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
    if type(body) is not dict or set(body) != set(names):
        _fail("invalid_body", "Request fields do not match this act.", 422)


def _uuid(value):
    if type(value) is not str:
        _fail("invalid_body", "An identifier must be a UUID string.", 422)
    try:
        parsed = str(UUID(value))
        if parsed != value:
            _fail("invalid_body", "Identifiers must use canonical lowercase UUID spelling.", 422)
        return parsed
    except (ValueError, AttributeError):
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
    if body["template_id"] != TEMPLATE_ID or type(body["template_id"]) is not str:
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


def _connection(conn):
    if (conn.closed or not conn.autocommit
            or conn.info.transaction_status != psycopg.pq.TransactionStatus.IDLE):
        _fail("connection_contract", "This act requires an idle autocommit connection.")
    if conn.execute("SHOW transaction_isolation").fetchone()[0] != "read committed":
        _fail("connection_contract", "This act requires READ COMMITTED.")


def _start(cur, tenant_id, operator=None):
    assert_session_tenant(cur, tenant_id)
    cur.execute("SET LOCAL TIME ZONE 'UTC'")
    cur.execute("SET LOCAL lock_timeout = '250ms'")
    cur.execute("SET LOCAL statement_timeout = '2000ms'")
    # All writers take table locks in the contract's order, before row locks.
    for table in ("emergency_handoff_settings", "send_policy", "tenant_send_freeze",
                  "releases", "graph_releases", "operators", "tenants"):
        cur.execute("LOCK TABLE spine." + table + " IN SHARE MODE")
    cur.execute("SELECT synthetic FROM spine.tenants WHERE tenant_id=%s", (tenant_id,))
    row = cur.fetchone()
    if row is None or row[0] is not True:
        _fail("not_fictional", "This handoff unit serves the fictional enclosure only.")
    if operator is not None:
        if not isinstance(operator, WitnessedOperator) or str(operator.tenant_id) != tenant_id:
            _fail("store_refused", "This act requires its witnessed tenant operator.")
        cur.execute("SELECT handle FROM spine.operators WHERE tenant_id=%s "
                    "AND operator_id=%s AND active", (tenant_id, operator.operator_id))
        row = cur.fetchone()
        if row is None or row[0] != operator.handle:
            _fail("owner_unavailable", "The witnessed operator is no longer active.")
    cur.execute("SELECT settings FROM spine.emergency_handoff_settings WHERE version=1")
    row = cur.fetchone()
    values = row[0] if row else None
    if (type(values) is not dict or set(values) != set(SETTINGS)
            or any(type(v) is not int or v <= 0 for v in values.values())
            or values != SETTINGS):
        _fail("configuration_missing", "The supported provisional settings are absent.")


def _actor(cur, operator):
    # Audit attribution only, not authenticated provenance against SQL credentials.
    cur.execute("SELECT set_config('app.handoff_actor_id',%s,true)",
                (str(operator.operator_id),))


def _row(cur, artifact_id, tenant_id):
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


def _request(body, tenant_id, operator, action):
    if not isinstance(operator, WitnessedOperator) or operator.tenant_id != tenant_id:
        _fail("store_refused", "A witnessed tenant operator is required.")
    return {"action": action, "tenant_id": tenant_id,
            "actor_id": str(operator.operator_id), "body": body}


def ratify_artifact(conn, *, tenant_id, operator, body):
    """Return (HTTP status, committed result); no worker/fake is called."""
    tenant_id = _uuid(tenant_id)
    body = artifact_body(body)
    _connection(conn)
    request = _request(body, tenant_id, operator, "ratify")
    with conn.transaction(), conn.cursor() as cur:
        _start(cur, tenant_id, operator)
        cur.execute("LOCK TABLE spine.emergency_handoff_heads IN ROW EXCLUSIVE MODE")
        cur.execute("LOCK TABLE spine.emergency_handoff_revocations IN ROW EXCLUSIVE MODE")
        # Serialize first-head creation too. This row lock grants no authority.
        cur.execute("SELECT tenant_id FROM spine.tenants WHERE tenant_id=%s FOR UPDATE",
                    (tenant_id,))
        cur.execute("SELECT to_jsonb(a) FROM spine.emergency_handoff_artifacts a "
                    "WHERE tenant_id=%s AND request_id=%s", (tenant_id, body["request_id"]))
        found = cur.fetchone()
        if found:
            if bytes.fromhex(found[0]["request_canonical_hex"]) != canonical({**request, "graph_release_ref": found[0]["graph_release_ref"]}):
                _fail("request_conflict", "This request identifier already names another act.")
            return 200, _wire(found[0])
        _actor(cur, operator)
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
    tenant_id, artifact_id = _uuid(tenant_id), _uuid(artifact_id)
    body = reason_body(body)
    _connection(conn)
    request = _request({**body, "artifact_id": artifact_id}, tenant_id, operator, "revoke")
    with conn.transaction(), conn.cursor() as cur:
        _start(cur, tenant_id, operator)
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
        _actor(cur, operator)
        cur.execute("INSERT INTO spine.emergency_handoff_revocations "
                    "(tenant_id,artifact_id,request_id,request_snapshot) "
                    "VALUES (%s,%s,%s,%s) RETURNING revoked_at,revoked_by",
                    (tenant_id, artifact_id, body["request_id"], json.dumps(request)))
        when, who = cur.fetchone()
        result = _revocation_reply(artifact_id, body["request_id"], when, who, False)
    return result


def read_artifact(conn, *, tenant_id, artifact_id):
    tenant_id, artifact_id = _uuid(tenant_id), _uuid(artifact_id)
    _connection(conn)
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        row = _row(cur, artifact_id, tenant_id)
        cur.execute("SELECT to_jsonb(r) FROM spine.emergency_handoff_revocations r "
                    "WHERE tenant_id=%s AND artifact_id=%s", (tenant_id, artifact_id))
        rev = cur.fetchone()
        cur.execute("SELECT active FROM spine.operators WHERE tenant_id=%s AND operator_id=%s",
                    (tenant_id, row["owner_operator_id"]))
        owner = cur.fetchone()
        now = cur.execute("SELECT clock_timestamp()").fetchone()[0]
        expiry = datetime.fromisoformat(row["expires_at"])
        effective = ("revoked" if rev else "expired" if expiry <= now else
                     "owner_unavailable" if not owner or owner[0] is not True else "valid")
        revoked = (None if not rev else {"by": rev[0]["revoked_by"],
                   "reason": rev[0]["reason"], "at": rev[0]["revoked_at"],
                   "replacement_artifact_id": rev[0]["replacement_artifact_id"]})
        return {**_wire(row), "contacts": row["artifact_snapshot"]["contacts"],
                "template_text": TEMPLATE, "slot_types": {"card_id": "uuid", "report_id": "uuid"},
                "revocation": revoked, "effective_status": effective,
                "proof_status": _proof_status(cur, tenant_id, row)}


def _proof_status(cur, tenant_id, row):
    """PR85: retained staging, sealed local chain, and external anchor differ.

    This verifies one artifact's chain-bound fact, not an external timestamp or
    the complete exported history. IDs are transport correlation, not its hash.
    """
    aid = row["artifact_id"]
    expected = row["ratification_proof"]
    if (type(expected) is not dict or expected.get("_actor") !=
            {"type": "human", "ref": row["ratified_by"]}):
        return "refused"
    cur.execute("SELECT staging_id,card_id,payload,folded,created_at FROM spine.event_staging "
                "WHERE tenant_id=%s AND literal='emergency_handoff.artifact_ratified' "
                "AND payload->>'artifact_id'=%s", (tenant_id, aid))
    stages = cur.fetchall()
    if len(stages) != 1 or stages[0][1] is not None or stages[0][2] != expected:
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
    if not events:
        return "pending" if not folded else "refused"
    if len(events) != 1 or not folded:
        return "refused"
    seq, card, typ, ref, payload, stored, previous, digest, recorded = events[0]
    sealed = {k: v for k, v in expected.items() if k != "_actor"}
    if card is not None or (typ, ref) != ("human", row["ratified_by"]) or payload != sealed or created_at > recorded:
        return "refused"
    envelope = {"tenant_id": tenant_id, "seq": seq, "card_id": None,
                "literal": "emergency_handoff.artifact_ratified",
                "actor": {"type": typ, "ref": ref}, "payload": payload}
    encoded = canonical(envelope)
    prior = bytes(previous) if previous is not None else b""
    if bytes(stored) != encoded or bytes(digest) != hashlib.sha256(prior + encoded).digest():
        return "refused"
    if seq == 1:
        return "sealed" if not prior else "refused"
    cur.execute("SELECT row_hash FROM spine.events WHERE tenant_id=%s AND seq=%s", (tenant_id, seq-1))
    predecessor = cur.fetchone()
    return "sealed" if predecessor and bytes(predecessor[0]) == prior else "refused"


_MINT = object()


@dataclass(frozen=True)
class HandoffAuthority:
    tenant_id: str
    artifact_id: str
    artifact_sha256: str
    graph_release_ref: str
    owner_operator_id: str
    mode: str
    contacts: tuple[tuple[str, str], ...]
    expires_at: datetime
    _issued: object = field(repr=False, compare=False)

    def __post_init__(self):
        if self._issued is not _MINT:
            _fail("store_refused", "Load standing authority from its persisted record.")


def load_authority(conn, *, tenant_id, artifact_id):
    """Refinement only; current wire permission is deliberately NOT issued here.

    Explicitly declared machine/fake/missing actors and missing/malformed proof
    fail. A valid active handle forged by a holder of arbitrary app SQL is NOT
    cryptographically distinguished from a route's stored declaration.
    """
    tenant_id, artifact_id = _uuid(tenant_id), _uuid(artifact_id)
    _connection(conn)
    with conn.transaction(), conn.cursor() as cur:
        _start(cur, tenant_id)
        cur.execute("LOCK TABLE spine.emergency_handoff_heads IN SHARE MODE")
        cur.execute("LOCK TABLE spine.emergency_handoff_revocations IN SHARE MODE")
        row = _row(cur, artifact_id, tenant_id)
        snap = row["artifact_snapshot"]
        expected_keys = {"schema", "simulation", "tenant_id", "artifact_id", "request_id",
                         "request_snapshot", "revision", "replaces_artifact_id", "class", "mode",
                         "ratifier_operator_id", "ratified_by", "owner_operator_id", "owner_handle",
                         "contacts", "template_id", "template_text", "slot_types", "graph_release_ref",
                         "settings_version", "valid_from", "expires_at"}
        if type(snap) is not dict or set(snap) != expected_keys:
            _fail("store_refused", "The artifact shape is not this supported contract.")
        for key in ("tenant_id", "artifact_id", "request_id", "revision", "replaces_artifact_id", "mode",
                    "ratifier_operator_id", "ratified_by", "owner_operator_id", "owner_handle",
                    "graph_release_ref", "settings_version", "request_snapshot"):
            if snap[key] != row[key]:
                _fail("store_refused", "The artifact columns and immutable snapshot disagree.")
        if (snap["schema"] != SCHEMA or snap["simulation"] is not True
                or snap["class"] != "emergency_handoff" or snap["template_text"] != TEMPLATE
                or snap["slot_types"] != {"card_id": "uuid", "report_id": "uuid"}
                or type(snap["revision"]) is not int or snap["revision"] < 1
                or type(snap["settings_version"]) is not int or snap["settings_version"] != 1):
            _fail("store_refused", "The artifact's closed values do not verify.")
        try:
            time_pairs = [(datetime.fromisoformat(snap[k]), datetime.fromisoformat(row[k]))
                          for k in ("valid_from", "expires_at")]
        except (TypeError, ValueError):
            _fail("store_refused", "The artifact validity times are malformed.")
        if any(left != right or left.tzinfo is None or right.tzinfo is None
               for left, right in time_pairs):
            _fail("store_refused", "The artifact validity times do not bind its columns.")
        request = row["request_snapshot"]
        if (type(request) is not dict
                or set(request) != {"action", "tenant_id", "actor_id", "body", "graph_release_ref"}
                or request["action"] != "ratify" or request["tenant_id"] != tenant_id
                or request["actor_id"] != row["ratifier_operator_id"]
                or request["graph_release_ref"] != row["graph_release_ref"]
                or canonical(request).hex() != row["request_canonical_hex"]):
            _fail("store_refused", "The original request does not bind this artifact.")
        validated_body = artifact_body(request["body"])
        if any(validated_body[k] != snap[k] for k in
               ("request_id", "replaces_artifact_id", "owner_handle", "contacts", "template_id", "mode")):
            _fail("store_refused", "The original request and artifact differ.")
        calculated = hashlib.sha256(canonical(snap)).hexdigest()
        if calculated != row["artifact_sha256"] or canonical(snap).hex() != row["artifact_canonical_hex"]:
            _fail("store_refused", "The immutable artifact snapshot does not verify.")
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
        if datetime.fromisoformat(row["valid_from"]) > now or datetime.fromisoformat(row["expires_at"]) <= now:
            _fail("invalid_transition", "The standing artifact is not in its validity interval.")
        cur.execute("SELECT r.release_id FROM spine.graph_releases g JOIN spine.releases r "
                    "ON r.release_id=g.release_id WHERE g.tenant_id=%s AND r.kind='graph' "
                    "ORDER BY r.ratified_at DESC,r.release_id DESC LIMIT 1", (tenant_id,))
        graph = cur.fetchone()
        if not graph or graph[0] != row["graph_release_ref"]:
            _fail("invalid_transition", "The tenant graph changed; named re-ratification is required.")
        for key, handle in (("ratifier_operator_id", "ratified_by"), ("owner_operator_id", "owner_handle")):
            cur.execute("SELECT handle FROM spine.operators WHERE tenant_id=%s AND operator_id=%s AND active",
                        (tenant_id, row[key]))
            actor = cur.fetchone()
            if not actor or actor[0] != row[handle]:
                _fail("owner_unavailable", "The artifact's named directory actor is unavailable.")
        proof_status = _proof_status(cur, tenant_id, row)
        if proof_status != "sealed":
            _fail("artifact_proof_" + ("pending" if proof_status == "pending" else "refused"),
                  "The standing artifact has no usable sealed human approval proof.")
        return HandoffAuthority(tenant_id, artifact_id, calculated, row["graph_release_ref"],
                                row["owner_operator_id"], row["mode"],
                                tuple((x["contact_ref"], x["endpoint"]) for x in snap["contacts"]),
                                datetime.fromisoformat(row["expires_at"]), _MINT)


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
        cur.execute("SELECT handle,active FROM spine.operators WHERE tenant_id=%s AND operator_id=%s",
                    (tenant_id, owner_id))
        owner = cur.fetchone()
        owner_handle = owner[0] if owner else None
        owner_status = "active" if owner and owner[1] else "disabled"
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
    tenant_id = _uuid(tenant_id)
    if scope not in ("open", "all") or type(limit) is not int or not 1 <= limit <= 100:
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
        except (ValueError, TypeError, KeyError):
            _fail("invalid_body", "Invalid handoff page cursor.", 422)
    _connection(conn)
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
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
    except HandoffRefused:
        return False
    prior = bytes(previous) if previous is not None else b""
    if bytes(stored) != encoded or bytes(digest) != hashlib.sha256(prior + encoded).digest():
        return False
    if seq == 1:
        return not prior
    row = cur.execute("SELECT row_hash FROM spine.events WHERE tenant_id=%s AND seq=%s",
                      (tenant_id, seq - 1)).fetchone()
    return bool(row and bytes(row[0]) == prior)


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
    if payload != {**semantic, "_actor": actor}:
        return "source_incompatible", None
    source = cur.execute("SELECT source_channel FROM spine.reports WHERE tenant_id=%s "
                         "AND card_id=%s AND report_id=%s", (tenant_id, card_id, report)).fetchone()
    if not source or source[0] != "member_web":
        return "source_incompatible", None
    poisoned = cur.execute("SELECT 1 FROM spine.staging_quarantine WHERE tenant_id=%s "
        "AND (staging_row->>'staging_id'=%s OR (staging_row->>'literal'='redirect.contact_attempted' "
        "AND staging_row->'payload'->>'report_ref'=%s))", (tenant_id, str(sid), report)).fetchone()
    if poisoned:
        return "quarantined_predecessor", None
    prior_stage = cur.execute("SELECT 1 FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
        "AND literal='redirect.deflection_sealed' AND staging_seq<%s AND payload=%s::jsonb",
        (tenant_id, card_id, staging_seq, json.dumps({**semantic, "_actor": actor}))).fetchone()
    if not prior_stage:
        return "no_compatible_predecessor", None
    columns = "seq,card_id,literal,actor_type,actor_ref,payload,canonical_bytes,prev_hash,row_hash,recorded_at"
    events = cur.execute("SELECT " + columns + " FROM spine.events WHERE tenant_id=%s AND card_id=%s "
        "AND literal='redirect.contact_attempted' AND payload->>'surface'='member_web' "
        "AND payload->>'report_ref'=%s", (tenant_id, card_id, report)).fetchall()
    if not events and not folded:
        return "awaiting_fold", None
    if len(events) != 1 or not folded:
        return "ambiguous_predecessor", None
    event = events[0]
    if (event[3:5] != ("system_job", "member_web_surface") or event[5] != semantic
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
    return "eligible", {"tenant_id": tenant_id, "seq": event[0], "row_hash_sha256_hex": bytes(event[8]).hex()}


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
                    or (status == "eligible" and pinned is not None and pinned != predecessor)):
                return "ambiguous_predecessor", None
            return status, predecessor
        if status != "eligible":
            return "ambiguous_predecessor", None
        report = stage[2]["report_ref"]
        if report in reports:
            return "ambiguous_predecessor", None
        if first is None:
            if pinned is None or pinned != predecessor:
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
    tenant_id, card_id = _uuid(tenant_id), _uuid(card_id)
    _connection(conn)
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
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
    tenant_id, episode_id = _uuid(tenant_id), _uuid(episode_id)
    body = reason_body(body)
    _connection(conn)
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SET LOCAL lock_timeout='250ms'")
        cur.execute("SET LOCAL statement_timeout='2000ms'")
        cur.execute("LOCK TABLE spine.operators IN SHARE MODE")
        cur.execute("LOCK TABLE spine.tenants IN SHARE MODE")
        if not isinstance(operator, WitnessedOperator) or operator.tenant_id != tenant_id:
            _fail("store_refused", "A witnessed tenant operator must claim the task.")
        cur.execute("SELECT 1 FROM spine.operators o JOIN spine.tenants t ON t.tenant_id=o.tenant_id "
                    "WHERE o.tenant_id=%s AND o.operator_id=%s AND o.handle=%s AND o.active AND t.synthetic",
                    (tenant_id, operator.operator_id, operator.handle))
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
        request = _request(body, tenant_id, operator, "claim")
        prior = requests.get(body["request_id"])
        if prior is not None:
            if prior != request:
                _fail("request_conflict", "The request identifier names another claim.")
            return _episode(cur, tenant_id, episode_id)
        if phase == "human_confirmed" and not recovery_pending:
            _fail("invalid_transition", "This handoff no longer has an open task to claim.")
        if owner is not None:
            cur.execute("SELECT active FROM spine.operators WHERE tenant_id=%s AND operator_id=%s",
                        (tenant_id, owner))
            active = cur.fetchone()
            if active and active[0]:
                _fail("already_owned", "This handoff already has an active owner.")
        _actor(cur, operator)
        cur.execute("UPDATE spine.emergency_handoffs SET owner_operator_id=%s,claim_request=%s "
                    "WHERE tenant_id=%s AND episode_id=%s",
                    (operator.operator_id, json.dumps(request), tenant_id, episode_id))
        result = _episode(cur, tenant_id, episode_id)
    return result
