"""Her own record (unit MD-4; `ARCHITECTURE.md:1136-1142`, E10.6): what a
member session's level opens of the record of the member it names, with
every view sealed.

* `GET /m/record` answers `member_door.refused()` without a member
  session, or with one for another campus; with hers it re-reads her
  `lifecycle` on every request.
* `POST /m/logout` clears the member session's cookie in this browser
  and answers one signed-out page, the same for every caller.

L-20: one level exists at this head, `code`, minted only on a fresh pass
(`member_code.py`). A `code` session whose member is `current` gets the
record page: her items `is_sensitive` passes, and the one withheld
placeholder. Any other lifecycle gets the second-step page, which reads
no record item and seals nothing.
L-23: each record page is sealed as one `access.member_view` row, staged
card-free in the transaction that reads the items; a failed insert or
commit answers the refusal, so there is no page without its seal. The
actor is `system_job`: at level `code` the door knows only that someone
holding this member's contact passed a code, so the seal records the
machine's act, and its `member_ref` names whose record it was.
L-24: her items at this head are one per `spine.delivery_projections` row
whose `recipient_ref` is her `member_ref` (0070 dropped `spine.deliveries`
for it) and one per live `spine.declared_dependencies` row. An item
carries its kind and date (a delivery also its channel and state, never
rendered); a shown item renders its DRAFT kind label and its ISO date.
The page shows no count and no empty state, which would tell withheld
from absent. Report dispositions are deferred: `reporter_ref` is
self-asserted on the web and forgeable on SMS at this head.

THE PRECONDITION (L-20 (c)): nothing produces `AUDIENCE_READS_DECLARED`,
so `is_sensitive` passes no item and a `code` session is shown only the
placeholder. A producer must wait for the inbound wire gate's signature
validation, because `fresh` can be made true by anyone who reaches the
inbound route, and it must weigh the guessing budget: `member_door.
ATTEMPTS` (5) judged codes per live code, one live code per contact per
`member_code.CODE_LIFETIME` (10 minutes), so 144 codes and 720 judged
codes a day against one contact, each a one-in-10 ** `CODE_DIGITS` (6)
chance.

RESIDUALS, named and not cured: the page tells a fresh code holder
whether the member is current (record page) or not (second-step page),
which follows from the level table, so through a forged text and a
guessed code a stranger can learn that one bit. The seal's attribution
stops at the machine's act: on a recycled number the seal names the
member on file, not the new holder.

Next: MD-5's `sso` level (simulated sign-on, with its own simulator mark),
MD-6's proofing level, and MD-7's door for a departed member.

Nothing here logs.
"""
from __future__ import annotations

import html
import json

from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse

from packages.spine.api import member_code, member_door, member_session
from packages.spine.member.identity import is_sensitive, lifecycle
from packages.spine.tenancy import assert_session_tenant

# ── THE PAGES (W-09, W-10, W-18; DRAFT) ─────────────────────────────────────
#: DRAFT member words: placeholders until the founder seats them.
RECORD_TITLE = "Your record"
WITHHELD = "Anything that needs a further check is not shown here."
KIND_LABELS = {"delivery": "A notice sent to you",
               "declared_dependency": "A need you told us about"}
SIGNED_OUT_TITLE = "Signed out"
SIGNED_OUT_MESSAGE = "This browser is now signed out."

_SIGN_OUT = member_code._form("/m/logout", member_code.SIGN_OUT)
_SECOND_STEP_PAGE = member_code._built(
    member_code.STALE_TITLE, member_code.STALE_MESSAGE, _SIGN_OUT)
_SIGNED_OUT_PAGE = member_code._built(SIGNED_OUT_TITLE, SIGNED_OUT_MESSAGE)

# ── THE STATEMENTS ──────────────────────────────────────────────────────────
_DELIVERIES = ("SELECT created_at, channel, state "
               "FROM spine.delivery_projections "
               "WHERE tenant_id = %s AND recipient_ref = %s "
               "ORDER BY created_at, delivery_id")
_DEPENDENCIES = ("SELECT placed_at FROM spine.declared_dependencies "
                 "WHERE tenant_id = %s AND member_ref = %s "
                 "AND revoked_at IS NULL ORDER BY placed_at, dep_id")
_SEAL = ("INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
         "payload) VALUES (%s, NULL, 'access.member_view', %s)")


def items(cur, tenant_id, member_ref) -> list:
    """Her record's items at this head (L-24)."""
    assert_session_tenant(cur, tenant_id)
    cur.execute(_DELIVERIES, (tenant_id, member_ref))
    found = [{"kind": "delivery", "date": at.date().isoformat(),
              "channel": channel, "state": state}
             for at, channel, state in cur.fetchall()]
    cur.execute(_DEPENDENCIES, (tenant_id, member_ref))
    found += [{"kind": "declared_dependency", "date": at.date().isoformat()}
              for (at,) in cur.fetchall()]
    return found


def seal(cur, tenant_id, member, shown) -> None:
    """One staged `access.member_view` row (L-23), `appeal._stage`'s form."""
    assert_session_tenant(cur, tenant_id)
    cur.execute(_SEAL, (tenant_id, json.dumps({
        "scope": "member_record", "member_ref": member["m"],
        "level": member["lvl"], "via": list(member["via"]),
        "simulator": member["sim"],
        "shown": sorted(i["kind"] for i in shown), "withheld": True,
        "_actor": {"type": "system_job", "ref": "member_record"}})))


def _record_page(shown) -> str:
    """ponytail: reachable with an item only once a producer of the
    audience marker lands (L-20 (c)); F08 has this renderer to refuse."""
    rows = "".join(
        f"<li>{member_code._seat(KIND_LABELS[i['kind']])} "
        f"{html.escape(i['date'])}</li>" for i in shown)
    return member_code._built(RECORD_TITLE, WITHHELD,
                              (f"<ul>{rows}</ul>" if rows else "")
                              + _SIGN_OUT)


# ── THE ROUTES ──────────────────────────────────────────────────────────────
router = APIRouter()


@router.get("/m/record", response_class=HTMLResponse, include_in_schema=False)
def member_record(
    member: dict | None = Depends(member_session.require_member),
) -> HTMLResponse:
    def act(conn, tenant_id):
        if member is None or member["tid"] != member_code._canon(tenant_id):
            return member_door.refused()
        with conn.transaction():
            with conn.cursor() as cur:
                assert_session_tenant(cur, tenant_id)
                if lifecycle(cur, tenant_id, member["m"]) != "current":
                    return member_code._page(_SECOND_STEP_PAGE)
                shown = [i for i in items(cur, tenant_id, member["m"])
                         if not is_sensitive(i)]
                seal(cur, tenant_id, member, shown)
        return member_code._page(_record_page(shown))
    return member_code._door(act)


@router.post("/m/logout", response_class=HTMLResponse,
             include_in_schema=False)
def member_logout() -> HTMLResponse:
    def act(conn, tenant_id):
        page = member_code._page(_SIGNED_OUT_PAGE)
        member_session.clear_cookie(page)
        return page
    return member_code._door(act)
