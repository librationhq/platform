"""Trusted appeal responsibility storage; not an authorization boundary.

An eventual producer must authenticate the actor, authorize current case access,
validate protected references and policy, and commit its decision/staging with
this operation. Staged claims and directory references do not establish those
facts. This layer checks structural agreement, versions and durable debt only.
Every returned duty remains outstanding; no sealing, contact or send is inferred.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import re
from uuid import UUID

from packages.spine.tenancy import assert_tenant_transaction


class ResponsibilityConflict(ValueError):
    pass


class ResponsibilitySourceError(ValueError):
    pass


@dataclass(frozen=True)
class Duty:
    owner_operator_id: str | None = None
    clock_policy_ref: str | None = None
    due_at: datetime | None = None
    route_policy_ref: str | None = None


_REF = re.compile(r"[!-~]{1,200}")
_KINDS = {"answer", "correction"}
_OUTCOMES = {"covered", "should_have_been", "correctly_not_covered", "record_expired"}
_COLUMNS = ("tenant_id", "appeal_id", "duty_kind", "revision", "waiting_since",
            "origin_staging_id", "revision_staging_id", "revision_source_digest",
            "recorded_at", "owner_operator_id", "clock_policy_ref", "due_at",
            "route_policy_ref", "phase", "recorded_by_operator_id", "action_staging_id")


def _uuid(value):
    if not isinstance(value, (str, UUID)):
        raise ValueError("A UUID reference is required.")
    return str(UUID(str(value)))


def _ref(value):
    if value is not None and (not isinstance(value, str) or _REF.fullmatch(value) is None):
        raise ValueError("Use a bounded reference, not free-form text.")
    return value


def _time(value):
    if value is None:
        return None
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("Use an aware deadline or no configured clock.")
    return value.astimezone(timezone.utc).isoformat()


def transition_metadata(*, kind, expected_revisions, duties, recorded_by_operator_id=None):
    """Structural payload for a producer's staging row; confers no authority."""
    if not isinstance(kind, str) or kind not in {"opened", "routed", "answered"}:
        raise ValueError("Unknown responsibility transition.")
    if (not isinstance(expected_revisions, dict) or not isinstance(duties, dict)
            or not duties or set(duties) != set(expected_revisions)
            or not set(duties) <= _KINDS
            or any(type(v) is not int or v < 0 for v in expected_revisions.values())):
        raise ValueError("Name the exact duty predecessors.")
    encoded = {}
    for name, duty in sorted(duties.items()):
        if not isinstance(duty, Duty):
            raise ValueError("Use a typed duty description.")
        deadline, policy = _time(duty.due_at), _ref(duty.clock_policy_ref)
        if (deadline is None) != (policy is None):
            raise ValueError("A deadline requires its recorded policy reference.")
        encoded[name] = {"owner_operator_id": _uuid(duty.owner_operator_id) if duty.owner_operator_id is not None else None,
                         "clock_policy_ref": policy, "due_at": deadline,
                         "route_policy_ref": _ref(duty.route_policy_ref)}
    return {"version": 1, "kind": kind, "expected_revisions": dict(sorted(expected_revisions.items())),
            "duties": encoded,
            "recorded_by_operator_id": _uuid(recorded_by_operator_id) if recorded_by_operator_id is not None else None}


def _row(row):
    return dict(zip(_COLUMNS, row))


def _rows(cur, tenant_id, appeal_id, *, staging_id=None):
    if staging_id is None:
        relation, predicate, params = "spine.appeal_responsibility_latest", "", (tenant_id, appeal_id)
    else:
        relation = "spine.appeal_responsibility_revisions"
        predicate, params = " AND revision_staging_id=%s", (tenant_id, appeal_id, staging_id)
    cur.execute("SELECT " + ",".join(_COLUMNS) + " FROM " + relation +
                " WHERE tenant_id=%s AND appeal_id=%s" + predicate + " ORDER BY duty_kind,revision", params)
    return [_row(row) for row in cur.fetchall()]


def _route_source(cur, tenant_id, appeal_id, staging_id, parent, metadata):
    # The isolated SQL reader returns only validated structural fields. The
    # caller never SELECTs raw staging payload or the appeal's concern/opener.
    cur.execute("SELECT card_id,created_at,appeal_matches,metadata_matches,"
                "actor_shape_valid,actor_reference_valid,actor_type,actor_ref,destination_operator_id "
                "FROM spine.appeal_route_source(%s,%s,%s,%s::jsonb)",
                (tenant_id, appeal_id, staging_id,
                 json.dumps(metadata, sort_keys=True, separators=(",", ":"))))
    row = cur.fetchone()
    if row is None:
        raise ResponsibilitySourceError("Responsibility source is unavailable.")
    (card_id, created_at, appeal_matches, metadata_matches, actor_shape_valid,
     actor_reference_valid, actor_type, actor_ref, destination) = row
    if card_id != parent["card_id"] or appeal_matches is not True or metadata_matches is not True:
        raise ResponsibilitySourceError("Responsibility source does not match the transition.")
    if actor_shape_valid is not True:
        raise ResponsibilitySourceError("Responsibility source has no explicit actor claim.")
    if actor_reference_valid is not True:
        raise ResponsibilitySourceError("Responsibility actor reference is malformed.")
    actor = {"type": actor_type, "ref": actor_ref}
    # This is reconstructed safe structure, not a retrieved payload. The SQL
    # projection validates exactly canonical destination spelling before cast.
    payload = {"to": str(destination) if destination is not None else None}
    return card_id, "appeal.routed", payload, created_at, actor


def _source(cur, tenant_id, appeal_id, staging_id, parent, metadata):
    kind = metadata["kind"]
    if kind == "routed":
        card_id, literal, payload, created_at, actor = _route_source(
            cur, tenant_id, appeal_id, staging_id, parent, metadata)
    else:
        cur.execute("SELECT card_id,literal,payload,created_at, "
                    "(payload->'concerns') IS NOT DISTINCT FROM "
                    "(SELECT concerns FROM spine.appeals WHERE tenant_id=%s AND appeal_id=%s) "
                    "FROM spine.event_staging WHERE tenant_id=%s AND staging_id=%s FOR SHARE",
                    (tenant_id, appeal_id, tenant_id, staging_id))
        row = cur.fetchone()
        if row is None:
            raise ResponsibilitySourceError("Responsibility source is unavailable.")
        card_id, literal, payload, created_at, concerns_match = row
        kind = metadata["kind"]
        if (card_id != parent["card_id"] or literal != "appeal." + kind
                or not isinstance(payload, dict) or payload.get("appeal_id") != appeal_id
                or json.dumps(payload.get("responsibility"), sort_keys=True, separators=(",", ":"))
                   != json.dumps(metadata, sort_keys=True, separators=(",", ":"))):
            raise ResponsibilitySourceError("Responsibility source does not match the transition.")
        actor = payload.get("_actor")
        if (not isinstance(actor, dict) or set(actor) != {"type", "ref"}
                or not isinstance(actor["type"], str) or actor["type"] not in {"human", "system_job"}):
            raise ResponsibilitySourceError("Responsibility source has no explicit actor claim.")
        try:
            if actor["type"] == "human":
                actor = {"type": "human", "ref": _uuid(actor["ref"])}
            else:
                if not actor["ref"]:
                    raise ValueError()
                _ref(actor["ref"])
        except ValueError:
            raise ResponsibilitySourceError("Responsibility actor reference is malformed.") from None
    used = {"tenant_id": tenant_id, "appeal_id": appeal_id, "staging_id": staging_id,
            "card_id": str(card_id) if card_id is not None else None,
            "literal": literal, "actor": actor, "responsibility": metadata,
            "staged_at": _time(created_at)}
    if kind == "opened":
        if (set(metadata["duties"]) != {"answer"} or metadata["expected_revisions"] != {"answer": 0}
                or metadata["recorded_by_operator_id"] is not None
                or metadata["duties"]["answer"]["owner_operator_id"] is not None
                or actor != {"type": "human", "ref": parent["opened_by"]}
                or payload.get("by") != parent["opened_by"]
                or not concerns_match):
            raise ResponsibilitySourceError("Opening does not match the retained appeal.")
        used["by"] = actor["ref"]
    elif kind == "routed":
        if len(metadata["duties"]) != 1 or metadata["recorded_by_operator_id"] is not None:
            raise ResponsibilitySourceError("Routing names one existing duty.")
        duty = next(iter(metadata["duties"].values()))
        owner = duty["owner_operator_id"]
        if owner is None or payload.get("to") != owner or duty["route_policy_ref"] is None:
            raise ResponsibilitySourceError("Routing must record a named destination and basis.")
        used["to"] = owner
    else:
        outcome = payload.get("outcome")
        by = metadata["recorded_by_operator_id"]
        kinds = {"answer", "correction"} if outcome == "should_have_been" else {"answer"}
        if (not isinstance(outcome, str) or outcome not in _OUTCOMES or by is None or set(metadata["duties"]) != kinds
                or actor != {"type": "human", "ref": by} or payload.get("by") != by
                or parent["state"] != "answered" or parent["answer_class"] != outcome
                or parent["answered_by"] != by):
            raise ResponsibilitySourceError("Recorded decision does not match the appeal and source.")
        if "correction" in kinds and metadata["expected_revisions"]["correction"] != 0:
            raise ResponsibilitySourceError("The decision must open its correction duty.")
        used.update(by=by, outcome=outcome)
    # Bind only validated structural metadata. Concern/reason content is not
    # copied or hashed here; its protected-reference validator belongs upstream.
    digest = hashlib.sha256(b"libration:appeal-responsibility:v1\0" +
                            json.dumps(used, sort_keys=True, separators=(",", ":")).encode()).digest()
    return created_at, digest


def append_responsibility_transition(conn, *, tenant_id, appeal_id, revision_staging_id,
                                     kind, expected_revisions, duties, recorded_by_operator_id=None):
    """Append a correlated storage transition, returning its exact rows/replay flag.

Caller owns the outer transaction and all actual authorization. A local savepoint
keeps answer/correction appends atomic even if this exception is caught. It cannot
roll back decision/staging writes the caller made before entering this function.
An actual producer must therefore abort its outer unit if this operation fails.
"""
    tenant_id, appeal_id, staging_id = map(_uuid, (tenant_id, appeal_id, revision_staging_id))
    metadata = transition_metadata(kind=kind, expected_revisions=expected_revisions,
                                   duties=duties, recorded_by_operator_id=recorded_by_operator_id)
    with conn.cursor() as cur:
        assert_tenant_transaction(cur, tenant_id)
    with conn.transaction(), conn.cursor() as cur:
        assert_tenant_transaction(cur, tenant_id)
        parent_columns = (("card_id", "created_at") if kind == "routed" else
                          ("card_id", "created_at", "opened_by", "state", "answer_class", "answered_by"))
        cur.execute("SELECT " + ",".join(parent_columns) +
                    " FROM spine.appeals WHERE tenant_id=%s AND appeal_id=%s FOR UPDATE", (tenant_id, appeal_id))
        row = cur.fetchone()
        if row is None:
            raise ResponsibilitySourceError("Appeal is unavailable.")
        parent = dict(zip(parent_columns, row))
        origin_time, digest = _source(cur, tenant_id, appeal_id, staging_id, parent, metadata)
        cur.execute("SELECT 1 FROM spine.appeal_responsibility_revisions "
                    "WHERE tenant_id=%s AND revision_staging_id=%s AND appeal_id<>%s LIMIT 1",
                    (tenant_id, staging_id, appeal_id))
        if cur.fetchone() is not None:
            raise ResponsibilityConflict("Staging identity was already used for another appeal.")
        prior = _rows(cur, tenant_id, appeal_id, staging_id=staging_id)
        if prior:
            if (len(prior) != len(duties) or {r["duty_kind"] for r in prior} != set(duties)
                    or any(bytes(r["revision_source_digest"]) != digest
                           or r["revision"] != expected_revisions[r["duty_kind"]] + 1 for r in prior)):
                raise ResponsibilityConflict("Staging identity was already used for a different transition.")
            return {"replayed": True, "revisions": prior}
        heads = {r["duty_kind"]: r for r in _rows(cur, tenant_id, appeal_id)}
        if any(heads.get(name, {}).get("revision", 0) != expected for name, expected in expected_revisions.items()):
            raise ResponsibilityConflict("Responsibility changed; review its current revision.")
        if kind == "routed" and any(name not in heads for name in duties):
            raise ResponsibilityConflict("Routing cannot invent a duty.")
        if kind == "answered" and ("answer" not in heads or heads["answer"]["phase"] != "awaiting_action"):
            raise ResponsibilityConflict("A decision requires the existing unanswered responsibility.")
        # Answer first, then correction, deliberately. Any second insert failure
        # rolls both back through this function's savepoint.
        for name in sorted(duties, key=lambda value: value != "answer"):
            old = heads.get(name)
            settings = metadata["duties"][name]
            waiting = old["waiting_since"] if old else parent["created_at"] if name == "answer" else origin_time
            origin_id = old["origin_staging_id"] if old else staging_id
            decision = kind == "answered" and name == "answer"
            phase = "action_recorded" if decision else old["phase"] if old else "awaiting_action"
            by = metadata["recorded_by_operator_id"] if decision else old["recorded_by_operator_id"] if old else None
            action_id = staging_id if decision else old["action_staging_id"] if old else None
            cur.execute("INSERT INTO spine.appeal_responsibility_revisions "
                        "(tenant_id,appeal_id,duty_kind,revision,waiting_since,origin_staging_id,revision_staging_id,"
                        "revision_source_digest,owner_operator_id,clock_policy_ref,due_at,route_policy_ref,phase,recorded_by_operator_id,action_staging_id) "
                        "VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                        (tenant_id, appeal_id, name, expected_revisions[name] + 1, waiting, origin_id, staging_id,
                         digest, settings["owner_operator_id"], settings["clock_policy_ref"], settings["due_at"],
                         settings["route_policy_ref"], phase, by, action_id))
        return {"replayed": False, "revisions": _rows(cur, tenant_id, appeal_id, staging_id=staging_id)}


def read_responsibility(conn, *, tenant_id, appeal_id):
    """Internal metadata read; the eventual surface still owes case authorization."""
    tenant_id, appeal_id = _uuid(tenant_id), _uuid(appeal_id)
    with conn.cursor() as cur:
        assert_tenant_transaction(cur, tenant_id)
        rows = _rows(cur, tenant_id, appeal_id)
    return [{**row, "outstanding": True, "proof_status": "not_evaluated"} for row in rows]
