"""6047 private UNRUN prepared-page atomic ACK successor to selected6019.

The legacy HTTP ACK route is not integrated by this finite source cut.

Callers owe existing page entitlement and server-derived actors. This core adds
no reader/role/API. Fictional receipts never imply human ACK or breach closure.
"""
from __future__ import annotations
from datetime import datetime, timedelta, timezone
import hashlib
import json
import re
import uuid
from psycopg import Error as DatabaseError
from psycopg.errors import CheckViolation, UniqueViolation
from packages.spine.tenancy import assert_session_tenant


class PagingError(ValueError):
    pass


class Unconfigured(PagingError):
    pass


class Conflict(PagingError):
    pass


class NotAddressed(PagingError):
    pass


class Expired(PagingError):
    pass


_BOUNDARY = "fictional_paging_v1"
_HANDLE = re.compile(r"[!-~]{1,64}\Z")
_RECEIPT = re.compile(r"[ -~]{1,128}\Z")


def _uuid(value):
    try:
        return str(uuid.UUID(str(value)))
    except (ValueError, AttributeError, TypeError) as exc:
        raise PagingError("UUID required") from exc


def _handle(value):
    return isinstance(value, str) and _HANDLE.fullmatch(value) is not None


def _idle(conn):
    if conn.autocommit is not True or int(conn.info.transaction_status) != 0:
        raise Conflict("idle autocommit connection required; no outer transaction")


def _utc_value(value):
    # psycopg reflects the connection TimeZone in timestamptz results. Normalize
    # also before duration arithmetic/comparison, including DST fold boundaries.
    if isinstance(value, datetime):
        if value.tzinfo is None or value.utcoffset() is None:
            raise Conflict("aware stored timestamp required")
        return value.astimezone(timezone.utc)
    return value


def _row(cur):
    values = cur.fetchone()
    return None if values is None else dict(zip(
        (x.name for x in cur.description), map(_utc_value, values)))


def _canonical(value):
    def encode(item):
        if isinstance(item, datetime):
            if item.tzinfo is None or item.utcoffset() is None:
                raise TypeError("canonical datetime must be aware")
            return item.astimezone(timezone.utc).isoformat()
        if isinstance(item, uuid.UUID):
            return str(item)
        raise TypeError("unsupported canonical value")
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, default=encode)


def _digest(value):
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


def _moment(cur, tenant, at):
    if at is None:
        cur.execute("SELECT clock_timestamp()")
        return _utc_value(cur.fetchone()[0])
    if not isinstance(at, datetime) or at.tzinfo is None or at.utcoffset() is None:
        raise PagingError("aware witness datetime required")
    cur.execute("SELECT synthetic FROM spine.tenants WHERE tenant_id=%s", (tenant,))
    row = cur.fetchone()
    if row is None or row[0] is not True:
        raise Conflict("clock injection is fictional-only")
    return at.astimezone(timezone.utc)


def _root(cur, tenant, page):
    cur.execute("SELECT * FROM spine.pages WHERE tenant_id=%s AND page_id=%s FOR UPDATE",
                (tenant, page))
    row = _row(cur)
    if row is None:
        raise Conflict("existing tenant page required")
    return row


def _binding(root):
    return _digest({key: root[key] for key in (
        "page_id", "subject_kind", "subject_id", "card_id", "contact_ref",
        "channel", "sent_at", "ack_deadline")})


def _flow(cur, tenant, page):
    cur.execute("SELECT * FROM spine.paging_deliveries "
                "WHERE tenant_id=%s AND page_id=%s FOR UPDATE", (tenant, page))
    return _row(cur)


def _clock(cur, tenant, clock_id):
    cur.execute("SELECT clock_id,tenant_id,subject_ref,data_class,policy_ref,state,"
                "CASE WHEN isfinite(expires_at) THEN expires_at END AS expires_at "
                "FROM spine.retention_clocks WHERE tenant_id=%s AND clock_id=%s FOR UPDATE",
                (tenant, clock_id))
    clock = _row(cur)
    if clock is None or clock["expires_at"] is None:
        raise Unconfigured("finite retention clock unavailable")
    return clock


def _expiry(flow, clock):
    return min(flow["retention_expires_at"], clock["expires_at"])


def _expired(flow, clock, now):
    return flow["phase"] == "expired" or now >= _expiry(flow, clock)


def _live(flow, clock, now):
    if _expired(flow, clock, now):
        raise Expired("paging operational access expired")


def _coherent(flow):
    """Reject corrupt responsibility before using a stored slot as authority."""
    slot, phase = flow["active_slot"], flow["phase"]
    prepared, observed = flow["prepared_at"], flow["last_observed_at"]
    escalated, manual, acked = (flow[key] for key in
                                ("escalated_at", "manual_required_at", "acked_at"))
    valid = observed >= prepared and slot in ("primary", "backup")
    if slot == "primary":
        valid = valid and escalated is None and manual is None and (
            flow["next_due_at"] == flow["original_deadline"] and
            phase in ("primary", "acknowledged", "expired"))
    elif slot == "backup":
        valid = valid and escalated is not None and prepared <= escalated <= observed
        if valid:
            valid = (flow["next_due_at"] == escalated + timedelta(seconds=flow["ack_seconds"])
                     and phase in ("backup", "manual_required", "acknowledged", "expired"))
    valid = valid and (phase != "manual_required" or manual is not None)
    valid = valid and (phase != "backup" or manual is None)
    if manual is not None:
        valid = valid and escalated is not None and escalated <= manual <= observed
    valid = valid and ((acked is None) == (flow["acked_by"] is None))
    valid = valid and (phase != "acknowledged" or acked is not None)
    if acked is not None:
        valid = valid and prepared <= acked <= observed and phase in ("acknowledged", "expired")
        valid = valid and flow["acked_by"] == flow.get(slot + "_ref")
        valid = valid and (manual is None or manual <= acked)
    if not valid:
        raise Conflict("incoherent paging responsibility")


def _coherent_attempt(attempt):
    """Refuse an incoherent lease/observation before it can authorize a port act."""
    state = attempt["state"]
    created, submitted, observed, reconciled = (attempt[key] for key in
        ("created_at", "submitted_at", "observed_at", "reconciled_at"))
    token, until, kind = (attempt[key] for key in ("lease_token", "lease_until", "lease_kind"))
    valid = state in ("ready", "submitting", "unknown", "accepted", "refused", "cancelled")
    valid = valid and ((state == "accepted") == (attempt["receipt"] is not None))
    valid = valid and (submitted is None or submitted >= created)
    valid = valid and (observed is None or (observed >= created and
                                            (submitted is None or observed >= submitted)))
    if state == "submitting":
        valid = valid and (token is not None and until is not None and
            kind in ("submit", "lookup") and submitted is not None and
            until > submitted and reconciled is None and
            (kind != "submit" or observed is None))
    else:
        valid = valid and token is None and until is None and kind is None
    if state == "ready":
        valid = valid and submitted is None and observed is None and reconciled is None
    if state in ("unknown", "accepted") or (state in ("refused", "cancelled") and submitted is not None):
        valid = valid and submitted is not None and observed is not None
    if reconciled is not None:
        valid = valid and (submitted is not None and observed is not None and
            submitted <= reconciled <= observed and
            state in ("unknown", "accepted", "refused", "cancelled"))
    if not valid:
        raise Conflict("incoherent paging attempt lease or observation")


def _locked_attempts(cur, tenant, page, flow):
    # All existing attempts are locked before the observation/decision time.
    cur.execute("SELECT * FROM spine.paging_delivery_attempts "
                "WHERE tenant_id=%s AND page_id=%s ORDER BY slot FOR UPDATE", (tenant, page))
    columns = [column.name for column in cur.description]
    attempts = {row["slot"]: row for row in
                (dict(zip(columns, map(_utc_value, values))) for values in cur.fetchall())}
    required = {"primary"} if flow["active_slot"] == "primary" else {"primary", "backup"}
    if set(attempts) != required:
        raise Conflict("incoherent paging attempts")
    for slot, attempt in attempts.items():
        created = flow["prepared_at"] if slot == "primary" else flow["escalated_at"]
        if attempt["recipient_ref"] != flow[slot + "_ref"] or attempt["created_at"] != created:
            raise Conflict("attempt differs from frozen responsibility")
        _coherent_attempt(attempt)
    return attempts


def _seats(cur, tenant, *actors):
    handles = sorted({actor for actor in actors if _handle(actor)})
    if not handles:
        return {}
    cur.execute("SELECT handle,active FROM spine.operators WHERE tenant_id=%s "
                "AND handle=ANY(%s) ORDER BY handle COLLATE \"C\" FOR SHARE",
                (tenant, handles))
    return dict(cur.fetchall())


def _active(seats, actor):
    return seats.get(actor) is True if _handle(actor) else False


def _lock_relations(cur):
    # Shared with the direct-INSERT guard: sufficient compatible table modes
    # precede every row/identity wait and every authoritative decision sample.
    cur.execute("SELECT spine.paging_lock_relations()")


def _new_attempt_id():
    return str(uuid.uuid4())


def _lock_attempt_id(cur, tenant, attempt_id):
    # The single-identity guard delegates to the same actual-resource protocol.
    # Full UUID identity is independent of its advisory serialization key.
    cur.execute("SELECT spine.paging_lock_attempt_id(%s,%s)", (tenant, attempt_id))


def _lock_attempt_ids(cur, tenant, attempt_ids):
    # SQL validates the bounded original UUID list, then sorts/deduplicates the
    # actual signed hash keys. UUID lexical order does not order those resources.
    cur.execute("SELECT spine.paging_lock_attempt_ids(%s,%s::uuid[])", (tenant, attempt_ids))


def _contract_rows(cur, tenant, page):
    try:
        cur.execute("SELECT * FROM spine.paging_prepare_rows(%s,%s,false)", (tenant,page))
        return _row(cur)
    except DatabaseError as exc:
        name = getattr(exc.diag, "constraint_name", None)
        kind = _ACK_REFUSALS.get((exc.sqlstate, name))
        if kind is None:
            raise
        raise kind("page contract refused: " + name) from exc


def _load_locked(cur, tenant, page, *, actor_ref=None):
    assert_session_tenant(cur, tenant)
    _lock_relations(cur)
    root = _root(cur, tenant, page)
    contract = _contract_rows(cur, tenant, page)
    flow = _flow(cur, tenant, page)
    if flow is None:
        raise Unconfigured("delivery is not prepared")
    if (contract["backup_ref"], str(contract["retention_clock_id"])) != (flow["backup_ref"], str(flow["retention_clock_id"])):
        raise Conflict("admitted pair differs from workflow")
    flow["_birth_policy"] = (not contract["historical_prepared"] and
        contract["policy_ref"] == _BIRTH_POLICY and contract["policy_revision"] == 1 and
        contract["retention_seconds"] == 86400 and contract["birth_origin"] is not None and
        contract["registration_sha256"] == "ed4c1104e778a035449103e78478cf8049c9bfffb2a989061af31212730d5757")
    _coherent(flow)
    expected_primary = root["contact_ref"] if _handle(root["contact_ref"]) else None
    if (_binding(root) != flow["root_binding_sha256"] or
            flow["primary_ref"] != expected_primary or
            flow["original_deadline"] != root["ack_deadline"]):
        raise Conflict("immutable page binding changed")
    clock = _clock(cur, tenant, flow["retention_clock_id"])
    if (clock["subject_ref"] != "page:" + page or clock["data_class"] != "delivery_notice" or
            clock["policy_ref"] != flow["retention_policy_ref"]):
        raise Conflict("retention binding changed")
    _locked_attempts(cur, tenant, page, flow)
    seats = _seats(cur, tenant, flow["primary_ref"], flow["backup_ref"], actor_ref)
    if root["acked_at"] is not None or flow["acked_at"] is not None:
        if ((root["acked_at"], root["acked_by"]) != (flow["acked_at"], flow["acked_by"])
                or flow["phase"] not in ("acknowledged", "expired")):
            raise Conflict("incoherent joined acknowledgement")
    return root, flow, clock, seats


def _load(cur, tenant, page, at, *, completion=False, actor_ref=None):
    root, flow, clock, seats = _load_locked(cur, tenant, page, actor_ref=actor_ref)
    # The decision point follows relation, row and identity admission locks. Later
    # commit/host scheduling is not claimed to occur at this same instant.
    now = _wall_observation(cur, flow, clock, _moment(cur, tenant, at))
    if now < flow["last_observed_at"]:
        if not completion:
            raise Conflict("clock moved backwards")
        now = flow["last_observed_at"]
    _observe(cur, flow, clock, now)
    return root, flow, clock, now, seats


def _attempt(cur, tenant, page, slot):
    cur.execute("SELECT * FROM spine.paging_delivery_attempts "
                "WHERE tenant_id=%s AND page_id=%s AND slot=%s FOR UPDATE", (tenant, page, slot))
    row = _row(cur)
    if row is None:
        raise Conflict("prepared attempt missing")
    return row


def _touch(cur, flow, now):
    cur.execute("UPDATE spine.paging_deliveries SET last_observed_at=%s "
                "WHERE tenant_id=%s AND page_id=%s", (now, flow["tenant_id"], flow["page_id"]))
    flow["last_observed_at"] = now


def _observe(cur, flow, clock, now):
    # Successful reads/replays also establish the durable clock high-water mark.
    # Expiry is irreversible even if a later caller or host clock regresses.
    phase = "expired" if _expired(flow, clock, now) else flow["phase"]
    cur.execute("UPDATE spine.paging_deliveries SET phase=%s,last_observed_at=%s "
                "WHERE tenant_id=%s AND page_id=%s",
                (phase, now, flow["tenant_id"], flow["page_id"]))
    flow["phase"], flow["last_observed_at"] = phase, now


def _redacted():
    return dict(phase="expired", active_slot=None, attempt_id=None, delivery_state=None,
                acknowledged_by=None, manual_count=0, next_due_at=None, purged=False)


def _result(cur, flow, clock, now):
    if _expired(flow, clock, now):
        return _redacted()
    attempt = _attempt(cur, flow["tenant_id"], flow["page_id"], flow["active_slot"])
    cur.execute("SELECT count(*) FROM spine.paging_manual_fallbacks "
                "WHERE tenant_id=%s AND page_id=%s", (flow["tenant_id"], flow["page_id"]))
    return dict(phase=flow["phase"], active_slot=flow["active_slot"],
                attempt_id=str(attempt["attempt_id"]), delivery_state=attempt["state"],
                acknowledged_by=flow["acked_by"], manual_count=cur.fetchone()[0],
                next_due_at=flow["next_due_at"], purged=False)


def _restore_clear(cur, tenant, clock_id):
    cur.execute("SELECT 1 FROM spine.retention_pauses WHERE tenant_id=%s "
                "AND clock_id=%s AND cause='restore' AND resumed_at IS NULL LIMIT 1",
                (tenant, clock_id))
    if cur.fetchone() is not None:
        raise Conflict("restore admission is paused")


def _prepare_owner(conn, *, tenant_id, page_id, backup_ref=None, retention_clock_id=None, at=None, configured=False):
    """Freeze primary/backup against an already durable existing page."""
    _idle(conn)
    tenant, page = map(_uuid, (tenant_id, page_id))
    clock_id = None if configured else _uuid(retention_clock_id)
    if not configured and not _handle(backup_ref):
        raise Unconfigured("bounded witnessed backup required")
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant)
        _lock_relations(cur)
        root = _root(cur, tenant, page)
        contract = _contract_rows(cur, tenant, page)
        flow = _flow(cur, tenant, page)
        if flow is not None:
            if configured:
                backup_ref, clock_id = flow["backup_ref"], str(flow["retention_clock_id"])
            root, flow, clock, now, _ = _load(cur, tenant, page, at)
            _live(flow, clock, now)
            if (str(flow["retention_clock_id"]) != clock_id or
                    flow["backup_ref"] != backup_ref):
                raise Conflict("preparation inputs changed")
            return _result(cur, flow, clock, now)
        if root["acked_at"] is not None:
            raise Conflict("legacy ACK requires the coordinated integration join")
        cur.execute("SELECT value,version FROM spine.send_policy "
                    "WHERE policy_key='oncall_page_ack' ORDER BY version DESC LIMIT 1")
        policy = cur.fetchone()
        minutes = policy[0].get("minutes") if policy and isinstance(policy[0], dict) else None
        if type(minutes) is not int or not 0 < minutes <= 35791394:
            raise Unconfigured("finite configured ACK interval required")
        seconds = minutes * 60
        primary = root["contact_ref"] if _handle(root["contact_ref"]) else None
        cur.execute("SELECT * FROM spine.paging_prepare_latest(%s)", (tenant,))
        settings = _row(cur)
        if not configured and backup_ref != settings["backup_ref"]:
            raise Conflict("explicit backup differs from server selection")
        backup_ref = settings["backup_ref"]
        if configured:
            clock_id = str(uuid.uuid4())  # one issuance identity, no collision retry
        cur.execute("SELECT spine.paging_prepare_rule(c) FROM spine.page_ack_contracts c "
                    "WHERE tenant_id=%s AND page_id=%s", (tenant,page))
        issued_expiry = _utc_value(cur.fetchone()[0])
        cur.execute("SELECT 1 FROM spine.retention_clocks WHERE clock_id=%s FOR UPDATE", (clock_id,))
        if cur.fetchone() is not None:
            raise Conflict("first clock must be issued by this preparation")
        cur.execute("INSERT INTO spine.retention_clocks "
                    "(clock_id,tenant_id,subject_ref,data_class,policy_ref,expires_at,state) "
                    "VALUES(%s,%s,%s,'delivery_notice',%s,%s,'running')",
                    (clock_id,tenant,'page:'+page,contract["policy_ref"],issued_expiry))
        clock = _clock(cur, tenant, clock_id)
        seats = _seats(cur, tenant, primary, backup_ref)
        if backup_ref == primary or not _active(seats, backup_ref):
            raise Unconfigured("backup must be distinct and active")
        primary_active = _active(seats, primary)
        _restore_clear(cur, tenant, clock_id)
        attempt_ids = {"primary": _new_attempt_id()}
        if not primary_active:
            attempt_ids["backup"] = _new_attempt_id()
        # Admit all new identities before freezing preparation/escalation time.
        # A rollback at a colliding other-page INSERT releases the same UUID;
        # a committed duplicate still refuses, never allocates a replacement.
        _lock_attempt_ids(cur, tenant, list(attempt_ids.values()))
        now = _moment(cur, tenant, at)
        if (clock["subject_ref"] != "page:" + page or
                clock["data_class"] != "delivery_notice" or not clock["policy_ref"] or
                clock["state"] != "running" or
                clock["expires_at"] <= max(now, root["ack_deadline"]) + timedelta(seconds=seconds)):
            raise Unconfigured("applicable finite proof-log retention clock required")
        phase = "primary" if primary_active else "backup"
        due = root["ack_deadline"] if primary_active else now + timedelta(seconds=seconds)
        wall = _moment(cur, tenant, None)
        if clock["expires_at"] <= max(wall, root["ack_deadline"]) + timedelta(seconds=seconds):
            raise Unconfigured("actual retention support unavailable")
        cur.execute("UPDATE spine.page_ack_contracts SET backup_ref=%s,retention_clock_id=%s,"
                    "backup_settings_revision=%s WHERE tenant_id=%s AND page_id=%s",
                    (backup_ref,clock_id,settings["revision"],tenant,page))
        cur.execute("INSERT INTO spine.paging_deliveries "
                    "(tenant_id,page_id,root_binding_sha256,primary_ref,backup_ref,ack_seconds,"
                    "ack_policy_version,original_deadline,retention_clock_id,retention_policy_ref,"
                    "retention_expires_at,phase,active_slot,next_due_at,prepared_at,escalated_at,last_observed_at) "
                    "VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                    (tenant, page, _binding(root), primary, backup_ref, seconds, policy[1],
                     root["ack_deadline"], clock_id, clock["policy_ref"], clock["expires_at"],
                     phase, phase, due, now, None if primary_active else now, now))
        cur.execute("INSERT INTO spine.paging_delivery_attempts "
                    "(tenant_id,attempt_id,page_id,slot,recipient_ref,state,created_at) "
                    "VALUES(%s,%s,%s,'primary',%s,%s,%s)",
                    (tenant, attempt_ids["primary"], page, primary, "ready" if primary_active else "refused", now))
        if not primary_active:
            cur.execute("INSERT INTO spine.paging_delivery_attempts "
                        "(tenant_id,attempt_id,page_id,slot,recipient_ref,state,created_at) "
                        "VALUES(%s,%s,%s,'backup',%s,'ready',%s)",
                        (tenant, attempt_ids["backup"], page, backup_ref, now))
        # Recheck total preparation support after creation as well. Identity
        # admission above precedes the first frozen timestamp; a refusal here
        # still rolls back the complete new workflow and its attempts.
        flow = _flow(cur, tenant, page)
        if at is None or contract["policy_ref"] == _BIRTH_POLICY:
            observed = _moment(cur, tenant, None)
            if at is None and observed < now:
                raise Conflict("clock moved backwards")
            if clock["expires_at"] <= max(observed, root["ack_deadline"]) + timedelta(seconds=seconds):
                raise Unconfigured("retention support elapsed during preparation")
            if at is None:
                now = observed
            _observe(cur, flow, clock, now)
        return _result(cur, flow, clock, now)


_BIRTH_POLICY = "fictional/paging-delivery/birth-24h/v1"


def _prepare_call(conn, **kwargs):
    try:
        return _prepare_owner(conn, **kwargs)
    except DatabaseError as exc:
        name = getattr(exc.diag, "constraint_name", None)
        kind = _ACK_REFUSALS.get((exc.sqlstate, name))
        if kind is None:
            raise
        raise kind("preparation refused: " + name) from exc


def prepare_delivery(conn, *, tenant_id, page_id, backup_ref, retention_clock_id, at=None):
    """Explicit internal inputs remain subordinate to server policy/issuance."""
    return _prepare_call(conn, tenant_id=tenant_id, page_id=page_id,
                         backup_ref=backup_ref, retention_clock_id=retention_clock_id, at=at)


def prepare_configured_delivery(conn, *, tenant_id, page_id):
    """Internal tenant/page-only server nomination; owns the same transaction."""
    return _prepare_call(conn, tenant_id=tenant_id, page_id=page_id, configured=True)


def _wall_observation(cur, flow, clock, selected):
    if flow.get("_birth_policy", False):
        wall = _moment(cur, flow["tenant_id"], None)
        if wall >= _expiry(flow, clock):
            return max(selected, wall, flow["last_observed_at"])
    return selected


def read_delivery(conn, *, tenant_id, page_id, at=None):
    _idle(conn)
    tenant, page = map(_uuid, (tenant_id, page_id))
    with conn.transaction(), conn.cursor() as cur:
        _, flow, clock, now, _ = _load(cur, tenant, page, at)
        return _result(cur, flow, clock, now)


def _advance(cur, flow, clock, now, seats, attempt_id, actual_support_at=None):
    tenant, page = flow["tenant_id"], flow["page_id"]
    if flow["active_slot"] == "primary":
        due = now + timedelta(seconds=flow["ack_seconds"])
        actual_support = (actual_support_at is None or
            actual_support_at + timedelta(seconds=flow["ack_seconds"]) < _expiry(flow, clock))
        usable = _active(seats, flow["backup_ref"]) and due < _expiry(flow, clock) and actual_support
        # Bind responsibility first; the INSERT guard then verifies its slot.
        cur.execute("UPDATE spine.paging_deliveries SET phase='backup',active_slot='backup',"
                    "next_due_at=%s,escalated_at=%s,last_observed_at=%s "
                    "WHERE tenant_id=%s AND page_id=%s", (due, now, now, tenant, page))
        cur.execute("INSERT INTO spine.paging_delivery_attempts "
                    "(tenant_id,attempt_id,page_id,slot,recipient_ref,state,created_at) "
                    "VALUES(%s,%s,%s,'backup',%s,%s,%s) RETURNING state",
                    (tenant, attempt_id, page, flow["backup_ref"], "ready" if usable else "refused", now))
        # SQL samples support after its own identity admission too. Honor its
        # stored refusal if the boundary moved after our separate observation.
        stored_ready = cur.fetchone()[0] == "ready"
        flow = _flow(cur, tenant, page)
        if stored_ready or flow["phase"] == "manual_required":
            return flow
    cur.execute("UPDATE spine.paging_deliveries SET phase='manual_required',"
                "manual_required_at=%s,last_observed_at=%s WHERE tenant_id=%s AND page_id=%s",
                (now, now, tenant, page))
    return _flow(cur, tenant, page)


class _LateAttempt(Exception):
    """Internal savepoint rollback signal, never a public result."""


def _advance_result(cur, flow, clock, now, seats, at):
    attempt_id = None
    if flow["active_slot"] == "primary":
        attempt_id = _new_attempt_id()
        _lock_attempt_id(cur, flow["tenant_id"], attempt_id)
        # Ordinary cross-page identity arbitration is BEFORE the first frozen
        # transfer tuple. Retain the explicit fictional timeline when supplied.
        if at is None:
            admitted = _moment(cur, flow["tenant_id"], None)
            if admitted < now:
                raise Conflict("clock moved backwards")
            now = admitted
            _observe(cur, flow, clock, now)
            if _expired(flow, clock, now):
                return _redacted()
    now = _wall_observation(cur, flow, clock, now)
    if _expired(flow, clock, now):
        _observe(cur, flow, clock, now)
        return _redacted()
    if at is not None and not flow.get("_birth_policy", False):
        return _result(cur, _advance(cur, flow, clock, now, seats, attempt_id), clock, now)
    actual_support_at = None
    if flow["active_slot"] == "primary" and flow.get("_birth_policy", False):
        # Separate actual support from the retained synthetic responsibility
        # tuple/high-water. This follows the one original identity arbitration.
        actual_support_at = _moment(cur, flow["tenant_id"], None)
        if actual_support_at >= _expiry(flow, clock):
            _observe(cur, flow, clock, max(now, actual_support_at, flow["last_observed_at"]))
            return _redacted()
    # Retain total-expiry savepoint rollback/redaction. Successful ordinary
    # identity waits cannot occur inside the INSERT now: every competing new
    # identity acquired the same advisory lock before reaching its index entry.
    try:
        with cur.connection.transaction():
            advanced = _advance(cur, flow, clock, now, seats, attempt_id, actual_support_at)
            wall = _moment(cur, flow["tenant_id"], None)
            if at is None and wall < now:
                raise Conflict("clock moved backwards")
            observed = wall if at is None else now
            if _expired(advanced, clock, wall) or _expired(advanced, clock, observed):
                raise _LateAttempt(max(wall, now))
    except _LateAttempt as late:
        _observe(cur, flow, clock, late.args[0])
        return _redacted()
    _observe(cur, advanced, clock, observed)
    return _result(cur, advanced, clock, observed)


def _message(flow, attempt):
    return dict(boundary=_BOUNDARY, tenant_id=str(flow["tenant_id"]),
                page_id=str(flow["page_id"]), attempt_id=str(attempt["attempt_id"]),
                recipient_ref=attempt["recipient_ref"], slot=attempt["slot"])


def _outcome(message, result):
    if not isinstance(result, dict) or set(result) != set(message) | {"outcome", "payload_sha256", "receipt_id"}:
        return "unknown", None
    if any(result[k] != v for k, v in message.items()) or result["payload_sha256"] != _digest(message):
        return "unknown", None
    outcome = result["outcome"]
    if outcome not in ("accepted", "refused", "absent", "unknown"):
        return "unknown", None
    if outcome == "accepted":
        if not isinstance(result["receipt_id"], str) or not _RECEIPT.fullmatch(result["receipt_id"]):
            return "unknown", None
        return "accepted", dict(result)
    if result["receipt_id"] is not None:
        return "unknown", None
    return ("refused" if outcome == "refused" else "unknown"), None


def _step_owner(conn, *, tenant_id, page_id, port, lease_seconds, at=None):
    """One bounded port operation, with durable intent and token-fenced result."""
    _idle(conn)
    tenant, page = map(_uuid, (tenant_id, page_id))
    with conn.transaction(), conn.cursor() as cur:
        root, flow, clock, now, seats = _load(cur, tenant, page, at)
        if _expired(flow, clock, now):
            return _redacted()
        _restore_clear(cur, tenant, flow["retention_clock_id"])
        if root["acked_at"] is not None:
            if ((flow["acked_at"], flow["acked_by"]) != (root["acked_at"], root["acked_by"])
                    or flow["phase"] != "acknowledged"):
                raise Conflict("incoherent joined acknowledgement")
            return _result(cur, flow, clock, now)
        if flow["phase"] == "acknowledged":
            raise Conflict("flow acknowledgement lacks joined root")
        if type(lease_seconds) is not int or not 0 < lease_seconds <= flow["ack_seconds"]:
            raise PagingError("positive integer lease within frozen interval required")
        if flow["phase"] in ("acknowledged", "manual_required"):
            return _result(cur, flow, clock, now)
        attempt = _attempt(cur, tenant, page, flow["active_slot"])
        if attempt["state"] == "submitting":
            if attempt["lease_until"] > now:
                return _result(cur, flow, clock, now)
            if attempt["lease_kind"] == "lookup":
                # One unsuccessful reconciliation is explicit uncertainty, not
                # permission to resubmit or an endless dependency on a dead port.
                cur.execute("UPDATE spine.paging_delivery_attempts SET state='unknown',"
                            "lease_token=NULL,lease_until=NULL,lease_kind=NULL,reconciled_at=%s,"
                            "observed_at=%s WHERE tenant_id=%s AND attempt_id=%s",
                            (now, now, tenant, attempt["attempt_id"]))
                attempt = _attempt(cur, tenant, page, flow["active_slot"])
        usable = _active(seats, attempt["recipient_ref"])
        supported_window = flow["next_due_at"] < _expiry(flow, clock)
        if attempt["state"] == "ready" and (not usable or not supported_window):
            cur.execute("UPDATE spine.paging_delivery_attempts SET state='refused',observed_at=%s "
                        "WHERE tenant_id=%s AND attempt_id=%s", (now, tenant, attempt["attempt_id"]))
            return _advance_result(cur, flow, clock, now, seats, at)
        reconciled = attempt["state"] != "unknown" or attempt["reconciled_at"] is not None
        if attempt["state"] != "submitting" and reconciled and (
                now >= flow["next_due_at"] or not usable or attempt["state"] == "refused"):
            if attempt["state"] == "ready":
                cur.execute("UPDATE spine.paging_delivery_attempts SET state='cancelled' "
                            "WHERE tenant_id=%s AND attempt_id=%s", (tenant, attempt["attempt_id"]))
            return _advance_result(cur, flow, clock, now, seats, at)
        if attempt["state"] in ("accepted", "cancelled") or (
                attempt["state"] == "unknown" and attempt["reconciled_at"] is not None):
            _touch(cur, flow, now)
            return _result(cur, flow, clock, now)
        if (getattr(port, "boundary", None) != _BOUNDARY or
                not callable(getattr(port, "submit", None)) or not callable(getattr(port, "lookup", None))):
            raise Unconfigured("explicit fictional submit-and-lookup port required")
        kind = "submit" if attempt["state"] == "ready" else "lookup"
        token = str(uuid.uuid4())
        cur.execute("UPDATE spine.paging_delivery_attempts SET state='submitting',"
                    "lease_token=%s,lease_until=%s,lease_kind=%s,"
                    "submitted_at=CASE WHEN %s='submit' THEN %s ELSE submitted_at END "
                    "WHERE tenant_id=%s AND attempt_id=%s",
                    (token, min(now + timedelta(seconds=lease_seconds), _expiry(flow, clock)),
                     kind, kind, now, tenant, attempt["attempt_id"]))
        _touch(cur, flow, now)
        message = _message(flow, attempt)
    # COMMIT must return successfully before the act. A lost commit ACK raises
    # out of the context manager, so this invocation cannot blindly submit.
    try:
        reply = getattr(port, kind)(dict(message))
    except Exception:
        reply = None
    # BaseException propagates: fictional crash witnesses leave the marker.
    state, receipt = _outcome(message, reply)
    _idle(conn)
    with conn.transaction(), conn.cursor() as cur:
        _, flow, clock, completed, _ = _load(cur, tenant, page, at, completion=True)
        if _expired(flow, clock, completed) and not flow.get("_birth_policy", False):
            return _redacted()
        original = _attempt(cur, tenant, page, message["slot"])
        if original["state"] != "submitting" or str(original["lease_token"]) != token:
            return _result(cur, flow, clock, completed)
        cur.execute("UPDATE spine.paging_delivery_attempts SET state=%s,lease_token=NULL,"
                    "lease_until=NULL,lease_kind=NULL,receipt=%s::jsonb,observed_at=%s,"
                    "reconciled_at=CASE WHEN %s='lookup' THEN %s ELSE reconciled_at END "
                    "WHERE tenant_id=%s AND attempt_id=%s AND lease_token=%s",
                    (state, None if receipt is None else _canonical(receipt), completed, kind,
                     completed, tenant, original["attempt_id"], token))
        _touch(cur, flow, completed)
        return _result(cur, flow, clock, completed)


def step_delivery(conn, *, tenant_id, page_id, port, lease_seconds, at=None):
    try:
        return _step_owner(conn, tenant_id=tenant_id, page_id=page_id,
                           port=port, lease_seconds=lease_seconds, at=at)
    except DatabaseError as exc:
        name = getattr(exc.diag, "constraint_name", None)
        kind = _ACK_REFUSALS.get((exc.sqlstate, name))
        if kind is None:
            raise
        raise kind("step admission refused: " + name) from exc


# Narrow SQLSTATE + constraint identities, including deferred COMMIT refusals.
# Unnamed or unexpected source/integrity failures retain their database type.
_ACK_REFUSALS = {
    ("23514", "paging_ack_unconfigured"): Unconfigured,
    ("23514", "paging_ack_live"): Expired,
    ("23514", "paging_ack_actor"): NotAddressed,
    **{("23514", name): Conflict for name in (
        "paging_prepare_binding", "paging_prepare_issuance", "paging_prepare_complete",
        "paging_ack_context", "paging_ack_binding", "paging_ack_clock", "paging_ack_pair",
        "paging_ack_event", "paging_ack_complete", "paging_ack_capture", "paging_ack_replay",
        "pc_stage_identity", "pc_subject_identity")},
    **{("55P03", name): Conflict for name in (
        "paging_prepare_busy", "paging_ack_busy", "pc_stage_busy", "pc_subject_busy")},
    **{("23505", name): Conflict for name in (
        "event_staging_pkey", "page_source_fact_origins_pkey",
        "page_source_captures_staging_id_key")},
}


def acknowledge_delivery(conn, *, tenant_id, page_id, actor_ref, at=None):
    """One prepared-only ACK transaction. Missing flow is never legacy fallback.

    The SQL BEFORE edge takes final admission time; its AFTER mirror owns the
    root/flow/ready-cancellation/original human fact/EH mirror. Existing deferred
    source capture and separate completeness checks must all commit together.
    """
    _idle(conn)
    tenant, page = map(_uuid, (tenant_id, page_id))
    try:
        with conn.transaction(), conn.cursor() as cur:
            assert_session_tenant(cur, tenant)
            # Canonical public enclosure waits BEFORE acquiring the page, unlike
            # the direct row trigger which must try/NOWAIT missing resources.
            cur.execute("SELECT spine.paging_ack_enclose(%s,%s,%s,false)",
                        (tenant, page, actor_ref))
            root, flow, clock, _ = _load_locked(cur, tenant, page, actor_ref=actor_ref)
            # Transport only, never SQL authentication. Normal calls mask any
            # inherited witness. Explicit aware fictional at keeps6019 semantics.
            witness = "" if at is None else _moment(cur, tenant, at).isoformat()
            cur.execute("SELECT set_config('spine.paging_ack_witness_at',%s,true)", (witness,))
            if root["acked_at"] is not None:
                # Exact replay precedes next-revision/new-ID admission. SQL
                # applies Expired -> inactive -> actor conflict, then validates
                # existing root/flow/fact/capture and observes fresh high-water.
                cur.execute("SELECT spine.paging_ack_replay(%s,%s,%s)", (tenant,page,actor_ref))
            else:
                # Only actual first prepared-root ACK edge. The supplied
                # clock_timestamp is a placeholder overwritten AFTER admission.
                cur.execute("UPDATE spine.pages SET acked_at=clock_timestamp(),acked_by=%s "
                            "WHERE tenant_id=%s AND page_id=%s AND acked_at IS NULL RETURNING acked_at",
                            (actor_ref,tenant,page))
                if cur.fetchone() is None:
                    raise Conflict("prepared acknowledgement edge unavailable")
            _, flow, clock, _ = _load_locked(cur, tenant, page, actor_ref=actor_ref)
            return _result(cur, flow, clock, flow["last_observed_at"])
    except DatabaseError as exc:
        kind = _ACK_REFUSALS.get((exc.sqlstate, getattr(exc.diag, "constraint_name", None)))
        if kind is None:
            raise
        raise kind("prepared acknowledgement refused: " + exc.diag.constraint_name) from exc


def _manual_admission_context(cur, tenant, action, at):
    assert_session_tenant(cur, tenant)
    _lock_relations(cur)
    # This is transport for the existing explicit synthetic clock, not authority.
    # Normal calls mask inherited session settings inside their own transaction.
    witness = "" if at is None else _moment(cur, tenant, at).isoformat()
    cur.execute("SELECT set_config('spine.paging_manual_witness_at',%s,true)", (witness,))
    # The INSERT trigger takes the same tenant/action lock. It remains held until
    # commit/rollback, covering identity arbitration across different pages.
    cur.execute("SELECT spine.paging_lock_manual_action(%s,%s)", (tenant, action))


def record_manual_fallback(conn, *, tenant_id, page_id, action_id, actor_ref, outcome, at=None):
    _idle(conn)
    tenant, page, action = map(_uuid, (tenant_id, page_id, action_id))
    if outcome not in ("attempted", "reached", "unreachable"):
        raise PagingError("bounded manual outcome required")
    with conn.transaction(), conn.cursor() as cur:
        _manual_admission_context(cur, tenant, action, at)
        _, flow, clock, now, seats = _load(cur, tenant, page, at, actor_ref=actor_ref)
        _live(flow, clock, now)
        # An explicit fictional clock cannot extend operational life. Identity
        # and all admission row/seat locks are held before this independent veto,
        # which also precedes the existing-action replay branch.
        wall = _moment(cur, tenant, None)
        _live(flow, clock, wall)
        if at is None:
            if wall < now:
                raise Conflict("clock moved backwards")
            now = wall
            _touch(cur, flow, now)
        if not _active(seats, actor_ref):
            raise NotAddressed("active witnessed actor required")
        cur.execute("SELECT page_id,actor_ref,outcome FROM spine.paging_manual_fallbacks "
                    "WHERE tenant_id=%s AND action_id=%s", (tenant, action))
        previous = cur.fetchone()
        if previous is not None:
            if (str(previous[0]), previous[1], previous[2]) != (page, actor_ref, outcome):
                raise Conflict("manual identity reused with changed inputs")
            return _result(cur, flow, clock, now)
        if flow["phase"] != "manual_required":
            raise Conflict("page is not awaiting manual fallback")
        try:
            cur.execute("INSERT INTO spine.paging_manual_fallbacks "
                        "(tenant_id,action_id,page_id,actor_ref,outcome,recorded_at) "
                        "VALUES(%s,%s,%s,%s,%s,%s) RETURNING recorded_at",
                        (tenant, action, page, actor_ref, outcome, now))
            # The SQL guard records its final decision after the same lock set;
            # normal clock time can advance between _load and the INSERT.
            now = _utc_value(cur.fetchone()[0])
        except UniqueViolation as exc:
            raise Conflict("manual identity already bound") from exc
        except CheckViolation as exc:
            if exc.diag.constraint_name == "paging_manual_live":
                raise Expired("paging operational access expired") from exc
            raise
        flow["last_observed_at"] = now  # The INSERT guard advanced it atomically.
        return _result(cur, flow, clock, now)


def purge_delivery(conn, *, tenant_id, page_id, at=None):
    """Fail closed until a reviewed separately clocked proof projection exists."""
    _idle(conn)
    tenant, page = map(_uuid, (tenant_id, page_id))
    with conn.transaction(), conn.cursor() as cur:
        _load(cur, tenant, page, at)
        raise Conflict("proof projection and retention join are not implemented; purge refused")
