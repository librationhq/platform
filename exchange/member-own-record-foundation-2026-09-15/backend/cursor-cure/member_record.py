"""Prospective member-owned retained-record read with durable access logging.

No enrollment, new identity registry, approval, delivery or appeal action. The
report lineage is the actual member-web receipt producer. Notice qualification
is restricted to the canonical synthetic-local fixture boundary until a real
source mapping is independently qualified. A current session authorizes access;
an old submitting session remains identity evidence after its ordinary logout.
"""
from __future__ import annotations

import base64
import binascii
import json
from datetime import datetime, timezone
from uuid import UUID

import psycopg
from fastapi import APIRouter, HTTPException, Request
from starlette.responses import JSONResponse

from packages.spine.api import member_session
from packages.spine.api.db import tenant_connection
from packages.spine.correction_origin import FORMAT as CORRECTION_FORMAT, artifact_origin
from packages.spine.notify.compose import artifact_hash
from packages.spine.notify.send import _signed_audience, signed_words
from packages.spine.tenancy import assert_tenant_transaction

router = APIRouter(prefix="/api/member", tags=["member-record"])
PAGE_SIZE = 20
_HEADERS = {"Cache-Control": "no-store", "Vary": "Cookie"}
_UNAVAILABLE = "Member records are unavailable. Try again."
_CURSOR_KEYS = {"v", "tenant_id", "member_id", "session_id", "kind", "cutoff", "after_at", "after_id"}
_NOTICE_STATES = {"dispatching", "notice_active", "withdrawn", "rejected", "expired", "notice_resolved"}
_CHANNELS = {"in_app", "sms", "push", "email", "voice"}
_DELIVERY_STATES = {"queued", "sending", "dispatched", "gateway_accepted", "carrier_delivered",
                    "confirmed_read", "outcome_ambiguous", "endpoint_suppressed", "failed"}


class CursorRejected(ValueError):
    pass


def _text(availability, text=None):
    return {"availability": availability, "text": text}


def _iso(value):
    return value.astimezone(timezone.utc).isoformat() if value is not None else None


def _time(value):
    if not isinstance(value, str) or len(value) > 40:
        raise CursorRejected()
    result = datetime.fromisoformat(value)
    if result.tzinfo is None:
        raise CursorRejected()
    return result.astimezone(timezone.utc)


def _cursor(token, *, scope, kind, now):
    """An encoded keyset position, never a credential or database snapshot.

Like the existing queue's keyset, positions may select where in one's own view
to continue. Scope checks and every SQL ownership predicate remain mandatory.
No signing secret or server-side cursor registry is necessary for this read.
"""
    if token is None:
        return {"cutoff": now, "after_at": None, "after_id": None}
    try:
        if not token or len(token) > 1024:
            raise CursorRejected()
        raw = base64.b64decode(token + "=" * (-len(token) % 4), altchars=b"-_", validate=True)
        value = json.loads(raw)
        if (not isinstance(value, dict) or set(value) != _CURSOR_KEYS
                or type(value["v"]) is not int or value["v"] != 1
                or value["kind"] != kind
                or any(value[k] != v for k, v in scope.items())):
            raise CursorRejected()
        cutoff, after_at = _time(value["cutoff"]), _time(value["after_at"])
        after_id = str(UUID(value["after_id"]))
        if after_id != value["after_id"] or not (after_at <= cutoff <= now):
            raise CursorRejected()
        return {"cutoff": cutoff, "after_at": after_at, "after_id": after_id}
    except (ValueError, OverflowError, TypeError, KeyError, AttributeError, UnicodeError, binascii.Error):
        raise CursorRejected() from None


def _next(scope, kind, position, last):
    payload = {"v": 1, **scope, "kind": kind, "cutoff": _iso(position["cutoff"]),
               "after_at": _iso(last[0]), "after_id": str(last[1])}
    return base64.urlsafe_b64encode(json.dumps(payload, separators=(",", ":")).encode()).rstrip(b"=").decode()


_REPORTS = """
SELECT i.accepted_at,r.report_id,e.recorded_at,e.payload->>'disposition'
FROM spine.reports r
JOIN spine.intake_receipts i ON i.tenant_id=r.tenant_id AND i.receipt_id=r.intake_receipt_id
  AND i.source_kind='report' AND i.source_id=r.report_id AND i.report_id=r.report_id
  AND i.original_card_id=r.origin_card_id AND i.comparison_available
LEFT JOIN LATERAL (
  SELECT e.recorded_at,e.payload FROM spine.events e
  WHERE e.tenant_id=r.tenant_id AND e.card_id=r.origin_card_id
    AND e.literal='report.dispositioned' AND e.actor_type='human'
  ORDER BY e.seq DESC LIMIT 1
) e ON true
WHERE r.tenant_id=%(tenant_id)s AND r.reporter_ref=%(member_id)s
  AND r.source_channel='member_web' AND r.verification_tier='authenticated_member'
  AND r.provenance->>'source'='member_web' AND r.provenance->>'chain'='direct'
  AND EXISTS (SELECT 1 FROM spine.member_sessions s
    WHERE s.tenant_id=r.tenant_id AND s.member_id=%(member_id)s::uuid
      AND r.provenance->>'report_session_scope'=s.tenant_id::text || '/' || s.session_id::text)
  AND i.accepted_at<=%(cutoff)s
  AND (%(after_at)s::timestamptz IS NULL OR (i.accepted_at,r.report_id)<(%(after_at)s::timestamptz,%(after_id)s::uuid))
ORDER BY i.accepted_at DESC,r.report_id DESC LIMIT 21
"""


def _reports(cur, params):
    cur.execute(_REPORTS, params)
    rows = cur.fetchall()
    items = []
    for accepted, report_id, recorded, code in rows[:PAGE_SIZE]:
        if recorded is None:
            disposition = {"state": "not_recorded", "code": None, "recorded_at": None,
                           "reason": _text("unavailable")}
        elif code == "not_campus":
            disposition = {"state": "recorded", "code": code, "recorded_at": _iso(recorded),
                           "reason": _text("withheld")}
        else:
            disposition = {"state": "unavailable", "code": None, "recorded_at": None,
                           "reason": _text("unavailable")}
        items.append({"report_id": str(report_id), "received_at": _iso(accepted), "disposition": disposition})
    return items, rows[PAGE_SIZE - 1][:2] if len(rows) > PAGE_SIZE else None


_NOTICES = """
SELECT n.created_at,n.notice_id,n.state,n.expiry,n.card_id,n.audience_idx,n.harm_correction,a.artifact,a.rendering_hash,
       n.template_release,n.template_id,n.template_slots,n.instruction
FROM spine.notices n
LEFT JOIN spine.approvals a ON a.tenant_id=n.tenant_id AND a.approval_id=n.approval_id AND a.card_id=n.card_id
WHERE n.tenant_id=%(tenant_id)s AND n.state NOT IN ('draft','pending_approval','approved')
  AND EXISTS (SELECT 1 FROM spine.delivery_projections d
              WHERE d.tenant_id=n.tenant_id AND d.notice_id=n.notice_id AND d.recipient_ref=%(member_id)s)
  AND n.created_at<=%(cutoff)s
  AND (%(after_at)s::timestamptz IS NULL OR (n.created_at,n.notice_id)<(%(after_at)s::timestamptz,%(after_id)s::uuid))
ORDER BY n.created_at DESC,n.notice_id DESC LIMIT 21
"""


def _guidance(cur, *, tenant_id, member_id, card_id, audience_idx, harm_correction, artifact, digest, content):
    """Use the signed bytes and signed audience; never re-render a draft.

This is recipient access to approved outward text, not a general-purpose
third-person redactor. Missing or corrupt authority yields no text.
"""
    try:
        body = signed_words(artifact)
        if (not isinstance(body, str) or not body.strip() or len(body) > 20_000
                or digest is None or artifact_hash(artifact) != bytes(digest)
                or [artifact.get(k) for k in ("template_release", "template_id", "template_slots", "instruction")] != list(content)):
            return _text("unavailable")
        if artifact.get("artifact_format") == CORRECTION_FORMAT:
            captured = artifact_origin(artifact["correction_origin"])
            if (not harm_correction or captured["anchor_card_id"] != str(card_id)
                    or captured["anchor_audience_idx"] != audience_idx):
                return _text("unavailable")
        snapshot = str(UUID(artifact["snapshot_id"]))
        cur.execute("SELECT inclusion_traces,recipient_count FROM spine.impact_snapshots "
                    "WHERE tenant_id=%s AND snapshot_id=%s AND card_id=%s", (tenant_id, snapshot, card_id))
        row = cur.fetchone()
        if (row is None or not isinstance(row[0], list)
                or type(artifact.get("recipient_count")) is not int
                or row[1] != artifact["recipient_count"]):
            return _text("unavailable")
        traces = row[0]
        if any(not isinstance(t, dict) or not isinstance(t.get("reason_refs"), list)
               or any(not isinstance(ref, str) or str(UUID(ref)) != ref for ref in t["reason_refs"])
               for t in traces):
            return _text("unavailable")
        signed, _, _ = _signed_audience(cur, tenant_id=tenant_id, traces=traces)
        if len(signed) != len(traces) or len(signed) != row[1] or member_id not in signed:
            return _text("unavailable")
        return _text("available", body)
    except (ValueError, TypeError, KeyError, AttributeError):
        return _text("unavailable")


def _notices(cur, params):
    # The actual real-campus source mapping is not seated. A fictional fixture
    # is not silently promoted into real member entitlement by UUID shape.
    cur.execute("SELECT t.synthetic,m.identity_namespace FROM spine.tenants t JOIN spine.members m "
                "ON m.tenant_id=t.tenant_id WHERE t.tenant_id=%s AND m.member_id=%s",
                (params["tenant_id"], params["member_id"]))
    if cur.fetchone() != (True, "synthetic-local"):
        raise ValueError("Notice source mapping is not qualified for this directory.")
    cur.execute(_NOTICES, params)
    rows = cur.fetchall()
    items = []
    for _, notice_id, state, expiry, card_id, audience_idx, harm_correction, artifact, digest, *content in rows[:PAGE_SIZE]:
        guidance = (_guidance(cur, tenant_id=params["tenant_id"], member_id=params["member_id"],
                             card_id=card_id, audience_idx=audience_idx, harm_correction=harm_correction,
                             artifact=artifact, digest=digest, content=content)
                    if state in _NOTICE_STATES else _text("unavailable"))
        cur.execute("SELECT channel,state FROM spine.delivery_projections WHERE tenant_id=%s "
                    "AND notice_id=%s AND recipient_ref=%s ORDER BY channel LIMIT 6",
                    (params["tenant_id"], notice_id, params["member_id"]))
        deliveries = []
        for channel, delivery_state in cur.fetchall():
            if channel not in _CHANNELS or delivery_state not in _DELIVERY_STATES:
                deliveries.append({"channel": "unavailable", "state": "unavailable"})
            elif delivery_state == "confirmed_read" and channel not in {"in_app", "push", "voice"}:
                deliveries.append({"channel": channel, "state": "unavailable"})
            else:
                deliveries.append({"channel": channel, "state": delivery_state})
        items.append({"notice_id": str(notice_id), "lifecycle": state if state in _NOTICE_STATES else "unavailable",
                      "expires_at": _iso(expiry), "guidance": guidance, "deliveries": deliveries})
    return items, rows[PAGE_SIZE - 1][:2] if len(rows) > PAGE_SIZE else None


def _audit(cur, *, scope, kind, items, read_started_at, cutoff):
    prefix, key = ("report", "report_id") if kind == "reports" else ("notice", "notice_id")
    payload = {"_actor": {"type": "human", "ref": scope["member_id"]},
               "scope": {"kind": "member_record", "member_ref": scope["member_id"]},
               "view_kind": kind, "object_refs": [prefix + ":" + i[key] for i in items],
               "read_started_at": _iso(read_started_at), "pagination_cutoff": _iso(cutoff)}
    cur.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) "
                "VALUES(%s,NULL,'access.member_view',%s)", (scope["tenant_id"], json.dumps(payload)))


@router.get("/record")
def member_record(request: Request):
    try:
        # Reject unknown and duplicate input rather than accepting a hidden
        # member/tenant selector. Query text never becomes database authority.
        pairs = list(request.query_params.multi_items())
        if (any(k not in {"kind", "cursor"} for k, _ in pairs)
                or len({k for k, _ in pairs}) != len(pairs)):
            raise HTTPException(422, "Provide one record kind and an optional cursor.")
        kind = request.query_params.get("kind", "reports")
        if kind not in {"reports", "notices"}:
            raise HTTPException(422, "Choose reports or notices.")
        tenant_id = member_session._tenant()
        with tenant_connection(tenant_id) as conn:
            identity = member_session.member_in_transaction(
                conn, tenant_id=tenant_id, token=request.cookies.get(member_session.SESSION_COOKIE))
            if identity is None:
                raise HTTPException(401, "A current member session is required.")
            scope = {k: str(getattr(identity, k)) for k in ("tenant_id", "member_id", "session_id")}
            with conn.cursor() as cur:
                assert_tenant_transaction(cur, tenant_id)
                cur.execute("SELECT clock_timestamp()")
                now = cur.fetchone()[0]
                position = _cursor(request.query_params.get("cursor"), scope=scope, kind=kind, now=now)
                params = {**scope, **position}
                items, last = (_reports(cur, params) if kind == "reports" else _notices(cur, params))
                # The cutoff limits entry keys, not their later state. Each
                # statement observes READ COMMITTED data. Neither timestamp is
                # a historical database snapshot or a claim of simultaneous reads.
                payload = {"version": "member-record/v1", "scope": scope,
                           "pagination_cutoff": _iso(position["cutoff"]), "read_started_at": _iso(now),
                           "coverage": "retained_authorized_records", "kind": kind, "items": items,
                           "next_cursor": _next(scope, kind, position, last) if last is not None else None}
                # Serialize first, then audit, then exit the owned transaction.
                # No successful response leaves this function before COMMIT.
                response = JSONResponse(payload, headers=_HEADERS)
                _audit(cur, scope=scope, kind=kind, items=items, read_started_at=now, cutoff=position["cutoff"])
        return response
    except CursorRejected:
        return JSONResponse({"detail": "The record page is unavailable. Reload the record view."}, status_code=409, headers=_HEADERS)
    except HTTPException as exc:
        return JSONResponse({"detail": exc.detail}, status_code=exc.status_code, headers=_HEADERS)
    except (psycopg.Error, ValueError, KeyError, TypeError):
        return JSONResponse({"detail": _UNAVAILABLE}, status_code=503, headers=_HEADERS)
