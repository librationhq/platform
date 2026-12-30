"""THE ON-CALL ROSTER ROUTE (PG-1) — a fictional campus names its pager seat.

`PUT /api/console/oncall/roster` writes a new revision of the campus's
on-call roster (`spine.oncall_roster`, insert-only: a new roster is a new
revision, never an edit): a primary seat and its SMS endpoint, and
optionally a backup. `GET` reads the current revision. Both are gated by
`require_operator`; `set_by` is the witnessed operator's handle, never a
body field. The PUT also points 0120's legacy `oncall_contacts` row at the
primary seat, so `page.sent`'s `contact` and the delivery seal's
`seat_ref` name one seat; no production code wrote that row before this route.

FICTIONAL ONLY: a campus whose `synthetic` flag is not true is refused
(409 `ROSTER_FICTIONAL_ONLY`), and every endpoint must be wholly a fiction
number (`pii.ALLOWED_PHONE`); an email address is refused because this
wire is SMS.
DIALABLE (#502 slice two): on the fictional campus every endpoint must also
be in the dialable fictional form (422 `ROSTER_ENDPOINT_NOT_DIALABLE`),
the one rule slice one's adapter sends by (`twilio_shape.
is_dialable_fictional_number`, never a copy): a number the adapter would
refuse before any byte would page as refused, and a refused page is never
sent again. The check sits after the campus is read, so a campus that is
not fictional is answered exactly as before (409, or 422 for a shape
outside the register). Staff endpoints have no ruled retention class, so no real one
may be written here.
A SEAT A PAGE CAN REACH (DD-017; issues #1096, #1206, #1473): each seat must
pass the one rule paging texts by (`paging._operational_seat_eligible_sql`,
never a copy): an active operator of this campus, exactly that handle, no
shield seat. Any other is refused (422 `ROSTER_SEAT_NOT_PAGEABLE`, nothing
written): once saved, nobody at it would ever be texted. One sentence serves
every cause. It never says why, nor that a shield seat is one of the causes
(the founder's answer of 2 December 2026, issue #1277). One number for both
seats is refused too (422 `ROSTER_SAME_NUMBER`, #1078). The seats are looked
at last, just before COMMIT, and nobody is kept waiting for it: a seat
switched off, or given a shield role, in that instant or AFTER the save is
not caught here.
A seat ref is refused too (422, nothing written) when it is a way to
reach a person, by `pii.addresses_a_person` (an address, a telephone
shape or a dialling URI), or when it holds five or more digits: every
number the fictional register knows has at least seven digits, and a
response shows a ref beside its endpoint's last two, so a ref of four
digits or fewer cannot spell a number, alone or beside its tail.

THE HONESTY CEILING: setting a roster makes `page_delivery` send to it over
the SMS seam (fakes only in this repository, A9); an accepted send means
the wire accepted, never that a human was told (ruling 302).

The response never carries a full endpoint (its last two characters, as
`endpoint_tail`), and no log line carries one.

WHAT THIS DOES NOT DO: page anyone (that is `page_delivery`'s beat,
which from PG-2 also pages the backup row this route writes when nobody
answers the primary).

THE MANUAL PATH (PG-2): a second router, `/api/console/pages`. `GET
/manual-required` lists this campus's unanswered pages whose manual
path is due (including an expired backup before a worker beat) and has
no record yet, with an operator prompt, and
per page only its id, subject kind, two times, the stale seal's
cascade, and its nullable `item_count` (0166, issue #1522 / R12 A). `POST /{page_id}/manual-fallback` records the outcome of the
campus's own manual path once, as the witnessed seat
(`page_delivery.record_manual_fallback`); `reached_ref`, given exactly
when the outcome is `reached`, passes the roster's own seat-ref screen.
"""
from __future__ import annotations

import os
import re
import uuid
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, field_validator, model_validator

from packages.spine import access
from packages.spine.api import console_api, session
from packages.spine.api.console_api import _FLAT_MISS_PAGE
from packages.spine.api.session import (
    WitnessedOperator, _conn, require_operator, storable_text)
from packages.spine.page_delivery import (
    ManualFallbackImplicatedRefused,
    ManualFallbackRefused,
    _AppealCardSetChanged,
    _w63_context_locked,
    record_manual_fallback as record,
)
from packages.spine.paging import (
    APPEAL_KIND,
    _cards_implicate_seat_sql,
    _emergency_card_uuid_sql,
    _operational_seat_eligible_sql,
    _page_implicates_seat_cur,
    _require_read_committed,
)
from packages.spine.notify.twilio_shape import is_dialable_fictional_number
from packages.spine.pii import (
    ALLOWED_PHONE, addresses_a_person, non_fictional_pii)
from packages.spine.reasons import (
    has_visible_character,
    is_visible_single_line,
    require_canonical_uuid,
)
from packages.spine.record_requests import (
    UNANSWERED_KIND as RECORD_KIND,
    live_counted_page_counts,
)
from packages.spine.tenancy import assert_session_tenant
from packages.spine.waiting_alarm import (
    PAGE_CARD,
    CardHeld,
    hold_card,
    unnamed_card,
)

router = APIRouter(prefix="/api/console/oncall", tags=["console"])
pages_router = APIRouter(prefix="/api/console/pages", tags=["console"])

# DRAFT (A6): operator words, unseated.
ROSTER_FICTIONAL_ONLY = ("Pager contacts can be set only on a fictional "
                         "campus in this phase.")
# Routine (#502 slice two): what to write, never the number that was sent
# and never a whole number of any kind (no response carries a full endpoint).
DIALABLE_HOWTO = ("write it as +1, then an admitted area code such as "
                  "201, then 555, then a line from 0100 to 0199, with no "
                  "spaces or other marks")
ROSTER_ENDPOINT_NOT_DIALABLE = ("A pager number must be in the dialable "
                                "fictional form: " + DIALABLE_HOWTO + ".")
# DRAFT (A6): operator words, unseated. Both lead with the outcome, then name
# each seat meant on a line of its own (`_seat_lines`), then give the rule
# (the founder's answer of 26 December 2026, issue #563).
ROSTER_SEAT_NOT_PAGEABLE = ("Nothing was saved.\n{seats}\n"
                            "A seat listed here cannot be on call on this "
                            "campus. Each seat needs an active operator's "
                            "sign-in name, typed exactly, capital letters "
                            "included.")
# DRAFT (A6): operator words, unseated.
ROSTER_SAME_NUMBER = ("Nothing was saved.\n{seats}\n"
                      "The two seats need different pager numbers, so that a "
                      "page the primary does not answer rings another phone.")

_REF = re.compile(r"^[!-~]{1,64}\Z")

# The most digits a seat ref may hold. Every number the fictional register
# knows (NANP) has at least seven digits, and a response shows each ref
# beside its endpoint's two-character tail: seven, less two, less one is
# four, so no ref can spell a whole number, alone or beside its tail.
# Derived from the register's shape and the tail's width, not tuned.
_REF_MAX_DIGITS = 4


class RosterIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    primary_ref: str
    primary_endpoint: str
    backup_ref: str | None = None
    backup_endpoint: str | None = None

    @field_validator("primary_ref", "backup_ref")
    @classmethod
    def _ref(cls, v):
        if v is not None and not (_REF.match(v) and has_visible_character(v)):
            raise ValueError("a seat ref is 1-64 visible ASCII characters")
        return v

    @field_validator("primary_ref", "backup_ref")
    @classmethod
    def _ref_reaches_no_one(cls, v):
        # ponytail: counts digits, never parses them, so a ref of four
        # digits or fewer passes even when it is a short number outside
        # NANP, such as an unseparated + number (a shape pii.py names as
        # unchecked). Upgrade: a positive seat-name shape if the register
        # ever widens beyond NANP. Any later writer of seat_ref or
        # contact_ref must apply this same screen.
        if v is not None and (
                addresses_a_person(v)
                or sum(ch in "0123456789" for ch in v) > _REF_MAX_DIGITS):
            raise ValueError("a seat ref must name a seat, not an address, "
                             "a telephone number or a dialling URI, and "
                             "may hold at most four digits")
        return v

    @field_validator("primary_endpoint", "backup_endpoint", mode="before")
    @classmethod
    def _endpoint(cls, v):
        if v is not None:
            if type(v) is not str:
                raise ValueError("an endpoint must be a fictional SMS number; "
                                 + DIALABLE_HOWTO)
            storable_text(v)
            if not ALLOWED_PHONE.match(v.encode("utf-8")):
                raise ValueError("an endpoint must be a fictional SMS number; "
                                 + DIALABLE_HOWTO)
        return v

    @model_validator(mode="after")
    def _backup(self):
        if (self.backup_ref is None) != (self.backup_endpoint is None):
            raise ValueError("a backup needs both a seat ref and an endpoint")
        if self.backup_ref is not None and self.backup_ref == self.primary_ref:
            raise ValueError("the backup seat must differ from the primary")
        return self


def _seat(seat_ref, endpoint):
    return {"seat_ref": seat_ref, "endpoint_tail": endpoint[-2:]}


def _current(cur, tenant_id: str) -> dict:
    cur.execute(
        "SELECT r.revision, r.slot, r.seat_ref, r.endpoint "
        "FROM spine.oncall_roster r WHERE r.tenant_id = %s "
        "  AND r.revision = (SELECT max(m.revision) "
        "    FROM spine.oncall_roster m WHERE m.tenant_id = %s)",
        (tenant_id, tenant_id))
    rows = cur.fetchall()
    out = {"revision": None, "primary": None, "backup": None}
    for revision, slot, seat_ref, endpoint in rows:
        out["revision"] = revision
        out[slot] = _seat(seat_ref, endpoint)
    return out


def _require_campus_operator(
    operator: WitnessedOperator,
) -> tuple[str, WitnessedOperator]:
    """Verify exact `WitnessedOperator` bound to this campus's canonical
    `SPINE_TENANT_ID`, returning `(canonical_tenant_id, clean_operator)` or
    raising HTTP 403 before opening any database connection (#3310)."""
    if type(operator) is not session.WitnessedOperator:
        raise HTTPException(
            status_code=403,
            detail="this seat does not belong to this campus",
        )
    try:
        if (
            operator.model_extra is not None
            or operator.__pydantic_private__ is not None
            or operator.__private_attributes__
            is not session.WitnessedOperator.__private_attributes__
        ):
            raise HTTPException(
                status_code=403,
                detail="this seat does not belong to this campus",
            )
        op_id_raw = operator.operator_id
        op_tenant_raw = operator.tenant_id
        op_handle = operator.handle
        op_display_name = operator.display_name
        op_campus = operator.campus
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=403,
            detail="this seat does not belong to this campus",
        ) from None
    raw_env = os.environ.get("SPINE_TENANT_ID")
    if (
        type(raw_env) is not str
        or type(op_id_raw) is not str
        or type(op_tenant_raw) is not str
        or type(op_handle) is not str
        or type(op_display_name) is not str
        or type(op_campus) is not str
        or access._HANDLE.fullmatch(op_handle) is None
        or "email" in non_fictional_pii(op_handle)
        or not is_visible_single_line(op_handle)
        or not is_visible_single_line(op_display_name)
        or not is_visible_single_line(op_campus)
    ):
        raise HTTPException(
            status_code=403,
            detail="this seat does not belong to this campus",
        )
    try:
        configured = require_canonical_uuid(
            raw_env, field="SPINE_TENANT_ID"
        )
        op_tenant = require_canonical_uuid(
            op_tenant_raw, field="operator.tenant_id"
        )
        op_id = require_canonical_uuid(
            op_id_raw, field="operator.operator_id"
        )
    except (KeyError, ValueError):
        raise HTTPException(
            status_code=403,
            detail="this seat does not belong to this campus",
        ) from None
    if op_tenant != configured:
        raise HTTPException(
            status_code=403,
            detail="this seat does not belong to this campus",
        )
    clean_operator = session.WitnessedOperator(
        operator_id=op_id,
        handle=op_handle,
        display_name=op_display_name,
        tenant_id=op_tenant,
        campus=op_campus,
    )
    return op_tenant, clean_operator


def _require_non_shield_roster_operator(
    operator: WitnessedOperator = Depends(require_operator),
) -> WitnessedOperator:
    """Ruling 140 pre-validation shield-seat exclusion for operational
    on-call roster and manual-fallback page routes: validates campus seat
    integrity first (zero DB calls on forged/cross-campus seats), then
    refuses `shield_officer` and `shield_backup` on the auth-layer connection
    so `_conn()` stays unopened on 422-refused payloads."""
    tenant_id, clean_operator = _require_campus_operator(operator)
    with console_api._shield_conn() as conn:
        console_api._forbid_shield_seat(conn, tenant_id, clean_operator)
    return clean_operator


def _seat_lines(seats) -> str:
    """Each seat by its place and the handle exactly as sent, a line each."""
    return "\n".join(f"{slot.capitalize()}: {ref}" for slot, ref, _ in seats)


def _require_pageable_seats(cur, tenant_id: str, seats) -> None:
    """Refuse (422) every seat no page would be texted to, by paging's own
    rule, all of them in one statement. It only reads, never locks: nobody who
    switches a seat off, gives a role, takes over an emergency or sends a page
    waits for a save."""
    cur.execute(
        "SELECT " + ", ".join(
            "(" + _operational_seat_eligible_sql(f"%({slot})s::text") + ")"
            for slot, _, _ in seats),
        {"t": tenant_id, **{slot: ref for slot, ref, _ in seats}})
    refused = [seat for seat, reached in zip(seats, cur.fetchone())
               if reached is not True]
    if refused:
        raise HTTPException(422, detail={
            "code": "ROSTER_SEAT_NOT_PAGEABLE",
            "message": ROSTER_SEAT_NOT_PAGEABLE.format(
                seats=_seat_lines(refused))})


@router.put("/roster", dependencies=[Depends(_require_non_shield_roster_operator)])
def put_roster(body: RosterIn,
               operator: WitnessedOperator = Depends(require_operator)):
    tenant_id, clean_operator = _require_campus_operator(operator)
    with _conn() as conn, conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        console_api._forbid_shield_seat_on_cursor(cur, tenant_id, clean_operator)
        cur.execute("SELECT synthetic FROM spine.tenants "
                    "WHERE tenant_id = %s", (tenant_id,))
        row = cur.fetchone()
        if row is None or row[0] is not True:
            raise HTTPException(409, detail={
                "code": "ROSTER_FICTIONAL_ONLY",
                "message": ROSTER_FICTIONAL_ONLY})
        # The fictional campus: the dialable form only, before anything is
        # written. The answer names what to write, never what was sent.
        if not all(is_dialable_fictional_number(endpoint)
                   for endpoint in (body.primary_endpoint,
                                    body.backup_endpoint)
                   if endpoint is not None):
            raise HTTPException(422, detail={
                "code": "ROSTER_ENDPOINT_NOT_DIALABLE",
                "message": ROSTER_ENDPOINT_NOT_DIALABLE})
        seats = [("primary", body.primary_ref, body.primary_endpoint)]
        if body.backup_ref is not None:
            seats.append(("backup", body.backup_ref, body.backup_endpoint))
        if body.backup_endpoint == body.primary_endpoint:
            raise HTTPException(422, detail={
                "code": "ROSTER_SAME_NUMBER",
                "message": ROSTER_SAME_NUMBER.format(
                    seats=_seat_lines(seats))})
        cur.execute("SELECT pg_advisory_xact_lock(hashtextextended("
                    "'spine.oncall_roster|' || %s, 0))", (tenant_id,))
        cur.execute("SELECT coalesce(max(r.revision), 0) + 1 "
                    "FROM spine.oncall_roster r WHERE r.tenant_id = %s",
                    (tenant_id,))
        revision = cur.fetchone()[0]
        for slot, seat_ref, endpoint in seats:
            cur.execute(
                "INSERT INTO spine.oncall_roster (tenant_id, revision, slot, "
                "seat_ref, endpoint, set_by) VALUES (%s, %s, %s, %s, %s, %s)",
                (tenant_id, revision, slot, seat_ref, endpoint,
                 clean_operator.handle))
        cur.execute(
            "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
            "VALUES (%s, %s) ON CONFLICT (tenant_id) DO UPDATE "
            "SET contact_ref = EXCLUDED.contact_ref "
            "WHERE oncall_contacts.tenant_id = %s",
            (tenant_id, body.primary_ref, tenant_id))
        saved = _current(cur, tenant_id)
        # Last, so that a change that landed while this save waited its turn
        # or wrote is seen; a refusal rolls every row above back. What lands
        # between here and COMMIT leaves the roster that the same change
        # leaves one moment after the save, and paging skips such a seat.
        console_api._forbid_shield_seat_on_cursor(cur, tenant_id, clean_operator)
        _require_pageable_seats(cur, tenant_id, seats)
        return saved


@router.get("/roster", dependencies=[Depends(_require_non_shield_roster_operator)])
def get_roster(operator: WitnessedOperator = Depends(require_operator)):
    tenant_id, clean_operator = _require_campus_operator(operator)
    with _conn() as conn, conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        console_api._forbid_shield_seat_on_cursor(cur, tenant_id, clean_operator)
        return _current(cur, tenant_id)


# ── PG-2: the manual path ─────────────────────────────────────────────────
# DRAFT (A6): operator words, unseated.
MANUAL_PATH_PROMPT = ("These pages remain unacknowledged. Use "
                      "your campus's manual path from its runbook now, then "
                      "record what happened: attempted, reached or "
                      "unreachable.")
# DRAFT (A6): operator words, unseated.
MANUAL_FALLBACK_NOT_WAITING = ("This page is not waiting for a manual-path "
                               "record: it is still with a pager, already "
                               "acknowledged, or already recorded. Nothing "
                               "was written.")


class ManualFallbackIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    outcome: Literal["attempted", "reached", "unreachable"]
    reached_ref: str | None = None

    @field_validator("reached_ref")
    @classmethod
    def _seat(cls, v):
        # The roster's own seat-ref screen, reused, never a copy.
        if v is not None:
            RosterIn._ref_reaches_no_one(RosterIn._ref(v))
        return v

    @model_validator(mode="after")
    def _reached(self):
        if (self.outcome == "reached") != (self.reached_ref is not None):
            raise ValueError("a reached_ref is given exactly when the "
                             "outcome is reached")
        return self


@pages_router.get("/manual-required", dependencies=[Depends(_require_non_shield_roster_operator)])
def manual_required(operator: WitnessedOperator = Depends(require_operator)):
    tenant_id, clean_operator = _require_campus_operator(operator)
    em = _emergency_card_uuid_sql("ap_imp")
    page_card_ids_sql = (
        "SELECT " + PAGE_CARD + " AS cid "
        "UNION "
        "SELECT ap_imp.card_id AS cid FROM spine.appeals ap_imp "
        "WHERE ap_imp.tenant_id = %(t)s "
        "  AND p.subject_kind = %(appeal_kind)s "
        "  AND ap_imp.appeal_id = p.subject_id "
        "  AND ap_imp.card_id IS NOT NULL "
        "UNION "
        f"SELECT {em} AS cid FROM spine.appeals ap_imp "
        "WHERE ap_imp.tenant_id = %(t)s "
        "  AND p.subject_kind = %(appeal_kind)s "
        "  AND ap_imp.appeal_id = p.subject_id "
        f"  AND {em} IS NOT NULL"
    )
    with _conn() as conn:
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            console_api._forbid_shield_seat_on_cursor(cur, tenant_id, clean_operator)
            # DRAFT fixed clock: a missed worker beat cannot hide an already
            # owed human path; the stored backup deadline is its due time.
            # Floor-2 W6-3: withhold elevated pages blocked for this seat in
            # the same atomic SQL statement (`paging._cards_implicate_seat_sql`).
            cur.execute(
                "SELECT d.page_id::text, p.subject_kind, d.escalated_at, "
                "       COALESCE(d.manual_required_at, d.backup_deadline), "
                "       d.sealed_cascade, p.item_count "
                "FROM spine.page_deliveries d "
                "JOIN spine.pages p ON p.tenant_id = d.tenant_id "
                "  AND p.page_id = d.page_id "
                "WHERE d.tenant_id = %(t)s AND p.tenant_id = %(t)s "
                "  AND (d.phase = 'manual_required' OR "
                "       (d.phase = 'backup' "
                "        AND d.backup_deadline <= clock_timestamp())) "
                "  AND p.acked_at IS NULL "
                "  AND NOT EXISTS (SELECT 1 FROM spine.page_manual_fallbacks f "
                "    WHERE f.tenant_id = %(t)s AND f.page_id = d.page_id) "
                "  AND NOT " + _cards_implicate_seat_sql(
                    "%(reader_seat)s", page_card_ids_sql) + " "
                "ORDER BY COALESCE(d.manual_required_at, d.backup_deadline), "
                "d.page_id",
                {"t": tenant_id, "reader_seat": clean_operator.handle,
                 "appeal_kind": APPEAL_KIND})
            rows = cur.fetchall()
        counted_fallbacks = {
            str(page_id): item_count
            for page_id, kind, _esc, _man, _cas, item_count in rows
            if kind == RECORD_KIND and item_count is not None
        }
        live_counts = (
            live_counted_page_counts(
                conn, tenant_id=tenant_id, page_fallbacks=counted_fallbacks)
            if counted_fallbacks else {}
        )
        pages = []
        for page_id, kind, escalated, manual, cascade, item_count in rows:
            effective_count = live_counts.get(str(page_id).lower(), item_count)
            if kind == RECORD_KIND and effective_count == 0:
                continue
            pages.append({
                "page_id": page_id, "subject_kind": kind,
                "escalated_at": escalated.isoformat(),
                "manual_required_at": manual.isoformat(),
                "cascade": cascade,
                "item_count": effective_count,
            })
    return {"pages": pages, "prompt": MANUAL_PATH_PROMPT}


@pages_router.post("/{page_id}/manual-fallback", dependencies=[Depends(_require_non_shield_roster_operator)])
def record_manual_fallback(
        page_id: uuid.UUID, body: ManualFallbackIn,
        operator: WitnessedOperator = Depends(require_operator)):
    tenant_id, clean_operator = _require_campus_operator(operator)
    page_id_str = str(page_id)
    with _conn() as conn:
        for _attempt in range(3):
            try:
                with conn.transaction():
                    with conn.cursor() as cur:
                        assert_session_tenant(cur, tenant_id)
                        # Ruling 140 fast-refusal before any operational query
                        # (including `SHOW transaction_isolation`), then re-check
                        # under `READ COMMITTED` + locked `operators` /
                        # `operator_roles` below to close concurrent grants.
                        console_api._forbid_shield_seat_on_cursor(
                            cur, tenant_id, clean_operator)
                        _require_read_committed(
                            cur, conn=conn, action="record_manual_fallback")
                        # Canonical global acyclic lock order BEFORE `record(...)`
                        # acquires `pages FOR UPDATE`:
                        #   operators (ORDER BY operator_id ASC FOR SHARE)
                        #   -> operator_roles (SHARE)
                        #   -> cards (sorted FOR SHARE)
                        #   -> reports (sorted FOR SHARE)
                        #   -> appeals (FOR SHARE)
                        #   -> pages (FOR UPDATE inside `record(...)`).
                        cur.execute(
                            "SELECT o.operator_id FROM spine.operators o "
                            "WHERE o.tenant_id = %s "
                            "ORDER BY o.operator_id ASC FOR SHARE",
                            (tenant_id,))
                        cur.fetchall()
                        cur.execute(
                            "LOCK TABLE spine.operator_roles IN SHARE MODE")
                        cur.execute(
                            "SELECT o.active FROM spine.operators o "
                            "WHERE o.tenant_id = %s AND o.handle = %s",
                            (tenant_id, clean_operator.handle))
                        op_row = cur.fetchone()
                        if op_row is None or op_row[0] is not True:
                            raise HTTPException(
                                status_code=403,
                                detail="this seat does not belong to this campus",
                            )
                        console_api._forbid_shield_seat_on_cursor(
                            cur, tenant_id, clean_operator)
                        cur.execute(
                            "SELECT p.subject_kind, p.subject_id, p.card_id, ap.card_id, "
                            + _emergency_card_uuid_sql("ap") + " "
                            "FROM spine.pages p "
                            "LEFT JOIN spine.appeals ap "
                            "  ON ap.tenant_id = p.tenant_id "
                            "  AND p.subject_kind = %s "
                            "  AND ap.appeal_id = p.subject_id "
                            "WHERE p.tenant_id = %s AND p.page_id = %s",
                            (APPEAL_KIND, tenant_id, page_id_str))
                        meta = cur.fetchone()
                        if meta is None:
                            raise HTTPException(404, detail=_FLAT_MISS_PAGE)
                        (meta_kind, meta_subject_id, page_card_id,
                         appeal_card_id, emergency_card_id) = meta
                        card_ids = sorted({
                            str(cid) for cid in (
                                (page_card_id, appeal_card_id, emergency_card_id)
                                if meta_kind == APPEAL_KIND
                                else (page_card_id,)
                            )
                            if cid is not None
                        })
                        unnamed = unnamed_card(
                            cur, tenant_id=tenant_id, page_id=page_id_str,
                            kind=meta_kind, card_id=page_card_id)
                        if unnamed is not None:
                            hold_card(cur, tenant_id=tenant_id,
                                      card_id=unnamed)
                        if card_ids:
                            cur.execute(
                                "SELECT 1 FROM spine.cards "
                                "WHERE tenant_id = %s AND card_id = ANY(%s::uuid[]) "
                                "ORDER BY card_id FOR SHARE",
                                (tenant_id, card_ids))
                            cur.execute(
                                "SELECT 1 FROM spine.reports "
                                "WHERE tenant_id = %s AND card_id = ANY(%s::uuid[]) "
                                "ORDER BY card_id, report_id FOR SHARE",
                                (tenant_id, card_ids))
                        if meta_kind == APPEAL_KIND:
                            cur.execute(
                                "SELECT ap.card_id, "
                                + _emergency_card_uuid_sql("ap") + " "
                                "FROM spine.appeals ap "
                                "WHERE ap.tenant_id = %s AND ap.appeal_id = %s "
                                "FOR SHARE",
                                (tenant_id, meta_subject_id))
                            locked_ap = cur.fetchone()
                            if locked_ap is not None:
                                locked_card_ids = {
                                    str(cid) for cid in (
                                        page_card_id, locked_ap[0], locked_ap[1]
                                    )
                                    if cid is not None
                                }
                                if locked_card_ids - set(card_ids):
                                    # Roll back cleanly so all locks release
                                    # before re-locking in sorted global order.
                                    raise _AppealCardSetChanged()
                        if _page_implicates_seat_cur(
                            cur,
                            tenant_id=tenant_id,
                            page_id=page_id_str,
                            seat=clean_operator.handle,
                        ):
                            raise HTTPException(404, detail=_FLAT_MISS_PAGE)
                    try:
                        with _w63_context_locked(
                            conn, tenant_id=tenant_id, page_id=page_id_str
                        ):
                            record(conn, tenant_id=tenant_id, page_id=page_id_str,
                                   actor_ref=clean_operator.handle, outcome=body.outcome,
                                   reached_ref=body.reached_ref)
                    except ManualFallbackImplicatedRefused:
                        raise HTTPException(404, detail=_FLAT_MISS_PAGE) \
                            from None
                    except ManualFallbackRefused:
                        raise HTTPException(409, detail=MANUAL_FALLBACK_NOT_WAITING) \
                            from None
                break
            except _AppealCardSetChanged:
                continue
            except CardHeld:
                raise HTTPException(
                    status_code=503,
                    detail="The page state changed concurrently. Please retry.",
                ) from None
        else:
            raise HTTPException(
                status_code=503,
                detail="The page state changed concurrently. Please retry.",
            ) from None
    out = {"page_id": page_id_str, "outcome": body.outcome,
           "recorded_by": clean_operator.handle}
    if body.reached_ref is not None:
        out["reached_ref"] = body.reached_ref
    return out
