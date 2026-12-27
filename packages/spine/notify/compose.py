"""§5.6 composition — the canonical rendering artifact, and lock 2.

§5.6 makes the approval carry *"the hash of the evidence view as
approved — which is a **canonical rendering artifact**: the exact
summary document the console displayed (content, audience count and
sample, criteria trace), stored with the approval; the console renders
byte-derivably from it and an oracle test asserts that derivation
(cures S3-10 — a rendering bug can no longer seal a lie with extra
ceremony)."*

**AND IT IS SHRED-COMPATIBLE (B-11), which is what shapes this module:**
*"it stores the audience as a count + criteria trace + a k-thresholded
sample by person-reference (refs into the shreddable content store, per
D-022's envelope law), **never inline names in one hash-bound blob**;
the hash binds the refs and structure, so shredding a person nulls
their referenced content while the commitment still verifies the
artifact's shape and the approval's integrity."*

**⚠ THE ARTIFACT THIS MODULE BUILDS IS MISSING `content`, WHICH THE
DEFINITION ABOVE NAMES FIRST.** `spine.notices` has no content column,
nothing composes the eight D-047 questions, and
`spine.assertion_ratifications` has sat unused since `0007` — so §5.6's
*"any change to CONTENT after approval invalidates it"* **can never
break this hash.** An earlier version of this header quoted the
definition in full and then listed everything missing EXCEPT content;
correcting that in the ledger while the code still read the old way put
the true version in another file, and **the code is where a reader
meets it first.** Content needs its own piece.

**⚑ THAT PARAGRAPH'S DEBT IS PAID — D-086 PIECE 2 (clause (2), his
ruling of 2026-08-17).** As of 0103 and piece 1, `spine.notices`
carries content as `(template_release, template_id, template_slots)`
— and since 0106, the operator's `instruction` beside them. This
module's artifact now BINDS it: `rendering_artifact` reads the
notice's selection and typed line and renders the body through
`render_body` (the one guarded reader) at approval time, so
`artifact_hash` covers the exact wire text before the signature and
§5.6's *"any change to CONTENT after approval invalidates it"* is
true by two guards together — 0106's row trigger refuses a
post-approval content UPDATE at rest, and `notify/send.py` recomputes
this hash against `approvals.rendering_hash` at the wire and refuses
a mismatch. The send sources its bytes FROM the signed artifact and
its old literal is gone.

**AND ONE STRUCTURAL GAP, NAMED HERE BECAUSE NOTHING ELSE NAMES IT:**
the artifact is CARD-scoped while a notice is per-`audience_idx`.
`spine.impact_snapshots` has no audience dimension, so a card with two
audiences would show both approvers the same count — the card's whole
assessed population rather than this notice's recipients. **This used
to say "latent today (nothing writes `audience_idx > 0`)", and that
stopped being true the day C1b landed:** every confession seats a FRESH
slot at `MAX(audience_idx) + 1` (`notify/confession.py`), so a corrected
card carries two audiences as a matter of course. What keeps the gap
from biting is the LINEAGE (0086), not the absence of a second slot —
the two audiences on such a card are in different lineages, and each
approval derives the newest snapshot of its own. A second ORDINARY
audience on one card would still show both approvers one count; nothing
writes one yet. It is a gap in the schema, not a slip in this module.

**ALSO NOT HERE:** the console does not exist, so S3-10's
byte-derivability oracle has nothing to assert against; and SEC-14's
`access.audience_viewed{by, card, approval_context}` seal fires at
FULL-LIST RENDER, a surface this repo does not yet have.
"""
from __future__ import annotations

import hmac
import json
import re
from collections import Counter
from collections.abc import Mapping
from datetime import datetime, timedelta, timezone

try:
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
    _PG_TX_IDLE = _PgTransactionStatus.IDLE
except ImportError:  # pragma: no cover — stdlib-only zero-DB test runs
    _PG_TX_IDLE = None

_ONE_DAY = timedelta(days=1)


def _is_non_autocommit_idle(conn) -> bool:
    """True iff `conn` is an open, IDLE connection with `autocommit=False`, so
    read/preflight blocks wrap in a read-only `conn.transaction()` and never
    leak dirty `INTRANS` (#3231, P1-5)."""
    if getattr(conn, "closed", False) is True:
        return False
    if getattr(conn, "autocommit", None) is not False:
        return False
    info = getattr(conn, "info", None)
    status = getattr(info, "transaction_status", None) if info is not None else None
    if _PG_TX_IDLE is not None:
        return type(status) is not bool and status == _PG_TX_IDLE
    return (
        (type(status) is not bool and status == 0)
        or getattr(status, "name", None) == "IDLE"
    )


def _require_aware_utc_expiry(expiry: object) -> datetime:
    """Require an exact timezone-aware `datetime` with a plain `timedelta`
    offset strictly within `(-24h, +24h)` and return a fresh plain UTC
    `datetime` without calling `astimezone()` on untrusted `tzinfo` objects
    (#3231, P1-2)."""
    if type(expiry) is not datetime or expiry.tzinfo is None:
        raise ValueError(
            "a confession's expiry must carry a timezone: a window "
            "read in whatever timezone a session holds is not a fact "
            "the chain may seal")
    try:
        offset = expiry.utcoffset()
    except (TypeError, ValueError) as exc:
        raise ValueError(
            "a confession's expiry must carry a valid UTC offset strictly "
            "within (-24h, +24h)") from exc
    if type(offset) is not timedelta or not (-_ONE_DAY < offset < _ONE_DAY):
        raise ValueError(
            "a confession's expiry must carry a valid UTC offset strictly "
            "within (-24h, +24h)")
    try:
        return (
            datetime(
                expiry.year,
                expiry.month,
                expiry.day,
                expiry.hour,
                expiry.minute,
                expiry.second,
                expiry.microsecond,
                tzinfo=timezone.utc,
            )
            - offset
        )
    except OverflowError:
        raise ValueError(
            "a confession's expiry exceeds UTC datetime bounds") from None

from packages.spine import roles
from packages.spine.notify.aggregate_cap import _UUID_REGEX
from packages.spine.notify.freeze import _refuse_under_freeze
from packages.spine.notify.locking import lock_notice_parent
# **THE ONLY READER OF THE TEMPLATE STORE**, reused rather than re-queried:
# the selection rule is one UNIQUE and one WHERE, and a second spelling of
# it here is how "which sentence serves this notice" starts to have two
# answers. Extract, don't reconstruct — `draft.py`'s own note about
# `_release_in_force`, one module over. `render_body` is the same law at
# render: the ONE guarded door from a stored selection to member-facing
# bytes — the approval binds ITS output, so what the operator signs is what
# the guarded reader renders, refusals included (a candidate, a wordless
# notice, a dirty body all refuse AT THE SIGNATURE).
from packages.spine.notify.templates import (
    as_json, render_body, select_and_fill)
from packages.spine.notify.token import commit_fields, snapshot_commitment
from packages.spine.reasons import (
    is_visible_single_line,
    normalize_db_uuid,
    require_canonical_uuid,
    require_visible_single_line,
)
from packages.spine.route.apply import (
    _an_alarm_waits,
    _intake_distress_engaged,
)
from packages.spine.statespec.model import Aud, Base, Protect, TERMINALS
from packages.spine.tenancy import assert_session_tenant
from packages.spine.waiting_alarm import watch

#: **RATIFIED, NOT INVENTED.** GROUNDWORK §7d row 21 — *"k-threshold
#: (audience samples / trace survival) | **k = 5** | §5.6/B-11"* — one
#: of the Registry seeds the founder ratified wholesale in D-048. The
#: last three review rounds were bought partly by inventing numbers that
#: were already law, so this one was looked up before it was used.
K_THRESHOLD = 5

#: **THE NEWEST SNAPSHOT OF ONE LINEAGE — ONE HOME, BECAUSE SHOWN AND BOUND
#: MAY NOT DISAGREE.** `record_approval` below binds the row this returns;
#: `console/notice_read.py` SHOWS its `recipient_count` as §5.2's
#: consequence-in-people ("143 phones will ring"), which is the number a human
#: reads before they hold to sign. The derivation was inline in
#: `record_approval` until the console had to ask the same question — and a
#: SECOND copy of this `ORDER BY`/lineage filter is exactly the divergence the
#: paragraphs in `record_approval` spend forty lines closing (P1-1: an approver
#: shown 3 while the notice's audience was 400). It is a constant, not a second
#: statement, for the reason `URGENCY_FLOOR` is one: ONE reading, never a copy
#: to keep true. **The lineage filter is load-bearing** (0086) — dropping it
#: restores P1-1 from the read side.
#: `recipient_count` rides along for the console read and for
#: `record_approval(..., require_recipients=True)` (direct callers with
#: `require_recipients=False` tolerate a 1-tuple stub); selecting it here is
#: what lets the console read the SAME row rather than a second one.
NEWEST_SNAPSHOT = (
    "SELECT snapshot_id, recipient_count FROM spine.impact_snapshots "
    "WHERE tenant_id = %s AND card_id = %s AND harm_correction = %s "
    "ORDER BY created_at DESC, snapshot_id DESC LIMIT 1")

#: The bases a card reaches only by LEAVING `active` — the proof wait and the
#: four terminals, read off the model. `record_approval` refuses a draft on
#: any of them (U11h, door 4471 O1; its docstring names the ceiling).
OFF_SPAN = frozenset(
    b.value for b in TERMINALS | {Base.RESOLVED_PENDING_PROOF})


#: F-A45-7 FORK (a), AS THE ARTIFACT RECORDS IT: the signed body is
#: PERSON-FREE; each recipient's capability link is appended AT SEND TIME,
#: OUTSIDE the signed bytes. The artifact carries the base-URL FORM and the
#: rule — never a person's token, because the artifact is one-per-notice
#: and a token is one-per-person (the fork's own forcing fact). Since
#: ruling 116 an EMAIL also carries, after that link, its own opt-out line
#: (`send.py::EMAIL_STOP_LINES`), and the rule says so: what the wire
#: appends is what the human signed a rule for (D-086 (2)). An approval
#: sealed before this line holds the shorter rule; its emails carry the
#: opt-out line all the same.
LINK_RULE = ("{base}/n/{page_token} — the per-recipient capability link, "
             "appended at send time outside the signed body (F-A45-7 fork "
             "(a)); this artifact never carries a person's token. An email "
             "then carries ruling 116's opt-out line and its own link, "
             "{base}/stop-email/{token}")


#: Issue #493 (DD-033): plain routine refusal sentence when a notice's draft
#: words or audience changed after review, or when an approval omits the
#: reviewed digest.
STALE_REVIEW_MESSAGE = (
    "This notice changed or was not reviewed at its current version. "
    "Refresh and read the current draft before approving. Nothing was written."
)

#: Issue #636: plain routine refusal sentence when a seat without active
#: non-shield `approver` authority for this notice's campus/zone attempts to
#: approve it.
APPROVER_AUTHORITY_MESSAGE = (
    "This seat does not hold notice approval authority for this notice. "
    "Nothing was written."
)

_CANONICAL_DIGEST_HEX = re.compile(r"^[0-9a-f]{64}$")


class StaleReviewError(ValueError):
    """Raised when an approval omits a valid reviewed digest or its digest
    does not match the notice's canonical rendering artifact recomputed under
    lock (#493, DD-033)."""


class ApproverAuthorityError(PermissionError):
    """Raised when a seat does not hold active non-shield `approver` authority
    for a notice's campus or zone (#636)."""


def _parse_expected_rendering_hash(expected: str | bytes | None) -> bytes:
    """Validate and decode a caller-supplied reviewed artifact digest into its
    exact 32-byte BLAKE2b-256 form, or raise `StaleReviewError` (#493, DD-033)."""
    if type(expected) is bytes:
        if len(expected) == 32:
            return expected
        raise StaleReviewError(STALE_REVIEW_MESSAGE)
    if type(expected) is str and _CANONICAL_DIGEST_HEX.fullmatch(expected):
        return bytes.fromhex(expected)
    raise StaleReviewError(STALE_REVIEW_MESSAGE)


def _read_approver_roles(
    cur,
    *,
    tenant_id: str,
    approver_ref: str,
    lock: bool,
) -> tuple[bool, set[str]]:
    """Verify `approver_ref` is an active, non-shield seat in `spine.operators`
    holding at least one `approver` grant in `spine.operator_roles` (#636,
    Ruling 140).

    When `lock=True`, enforces `READ COMMITTED` isolation (matching
    `roles.require_active_non_shield_operator`) and canonical lock order
    (`spine.operators FOR SHARE` -> `LOCK TABLE spine.operator_roles IN SHARE MODE`)
    strictly BEFORE `lock_notice_parent` (`cards -> notices`). Returns
    `(campus_wide, zoned_grants)`.
    """
    if not roles.is_canonical_operator_handle(approver_ref):
        raise ApproverAuthorityError(APPROVER_AUTHORITY_MESSAGE)
    if lock:
        cur.execute("SHOW transaction_isolation")
        iso_row = cur.fetchone()
        isolation = iso_row[0] if iso_row is not None else None
        if isolation != "read committed":
            raise ValueError(
                "operator and shield-role enforcement requires READ COMMITTED "
                f"isolation (got {isolation!r}) so concurrent deactivations "
                "or role grants cannot hide behind a stale snapshot"
            )
    op_sql = (
        "SELECT o.active FROM spine.operators o "
        "WHERE o.tenant_id = %s AND o.handle = %s"
        + (" FOR SHARE" if lock else "")
    )
    cur.execute(op_sql, (tenant_id, approver_ref))
    op_row = cur.fetchone()
    if op_row is None or not op_row[0]:
        raise ApproverAuthorityError(APPROVER_AUTHORITY_MESSAGE)
    if lock:
        cur.execute("LOCK TABLE spine.operator_roles IN SHARE MODE")
    if roles.is_shield_seat(cur, tenant_id, approver_ref):
        raise roles.ShieldSeatRefused()
    cur.execute(
        "SELECT r.zone FROM spine.operator_roles r "
        "WHERE r.tenant_id = %s AND r.handle = %s AND r.role = 'approver'",
        (tenant_id, approver_ref),
    )
    role_rows = cur.fetchall()
    if not role_rows:
        raise ApproverAuthorityError(APPROVER_AUTHORITY_MESSAGE)
    campus_wide = any(z is None for (z,) in role_rows)
    zoned_grants = {z for (z,) in role_rows if z is not None}
    return campus_wide, zoned_grants


def _require_approver_role_locked(
    cur,
    *,
    tenant_id: str,
    approver_ref: str,
) -> tuple[bool, set[str]]:
    """Locked wrapper around `_read_approver_roles(..., lock=True)`."""
    return _read_approver_roles(
        cur, tenant_id=tenant_id, approver_ref=approver_ref, lock=True,
    )


def _approver_zones_cover_seeded_snapshot(
    cur,
    *,
    tenant_id: str,
    snapshot_id: str,
    zones: set[str],
) -> bool:
    """True iff `snapshot_id` records at least one seed entity and EVERY seed
    entity resolves (at depth 0..8 over quarantined `graph.edges`: reverse
    `contains`, forward `part_of`, forward `located_in`, cycle-safe) to at
    least one zone in `zones` (#636)."""
    if not zones:
        return False
    cur.execute(
        "WITH RECURSIVE seed_rows AS ("
        "  SELECT s.graph_release_ref AS release_id, seed_node "
        "  FROM spine.impact_snapshots s "
        "  CROSS JOIN LATERAL unnest(COALESCE(s.seeds, ARRAY[]::text[])) AS seed_node "
        "  WHERE s.tenant_id = %(t)s AND s.snapshot_id = %(sid)s"
        "), "
        "anc AS ("
        "  SELECT sr.seed_node AS origin_seed, sr.release_id, "
        "         sr.seed_node AS node_id, 0 AS depth, "
        "         ARRAY[sr.seed_node] AS path "
        "  FROM seed_rows sr "
        "  WHERE sr.seed_node IS NOT NULL "
        "  UNION ALL "
        "  SELECT anc.origin_seed, anc.release_id, "
        "         CASE WHEN e.edge_type = 'contains' THEN e.src_node ELSE e.dst_node END, "
        "         anc.depth + 1, "
        "         anc.path || CASE WHEN e.edge_type = 'contains' THEN e.src_node ELSE e.dst_node END "
        "  FROM anc "
        "  JOIN graph.edges e "
        "    ON e.tenant_id = %(t)s "
        "   AND e.release_id = anc.release_id "
        "   AND ("
        "         (e.edge_type = 'contains' AND e.dst_node = anc.node_id) "
        "      OR (e.edge_type IN ('part_of', 'located_in') AND e.src_node = anc.node_id)"
        "   ) "
        "  WHERE anc.depth < 8 "
        "    AND NOT ("
        "      (CASE WHEN e.edge_type = 'contains' THEN e.src_node ELSE e.dst_node END) = ANY(anc.path)"
        "    )"
        ") "
        "SELECT "
        "  (SELECT count(DISTINCT seed_node) FROM seed_rows WHERE seed_node IS NOT NULL) AS total_seeds, "
        "  (SELECT count(DISTINCT origin_seed) FROM anc WHERE node_id = ANY(%(zones)s::text[])) AS covered_seeds, "
        "  (SELECT count(*) FILTER (WHERE seed_node IS NULL) FROM seed_rows) AS null_seeds",
        {"t": tenant_id, "sid": snapshot_id, "zones": sorted(zones)},
    )
    row = cur.fetchone()
    if row is None:
        return False
    total_seeds, covered_seeds, null_seeds = row
    return bool(
        null_seeds == 0
        and total_seeds
        and total_seeds > 0
        and covered_seeds == total_seeds
    )


def _approver_zones_cover_corrected_notice(
    cur,
    *,
    tenant_id: str,
    card_id: str,
    corrected_notice_id: str,
    zones: set[str],
) -> bool:
    """Resolve zone coverage for a notice being corrected (walking chained
    `harm_correction` notices via `correction.issued.corrects_notice_id`,
    cycle-safe, max depth 8) until a seeded approved snapshot is reached.
    Fails closed on missing/unapproved notices, pre-0139 seedless ordinary
    snapshots, cycles, malformed UUIDs, or depth overflow (#636)."""
    if not zones:
        return False
    try:
        curr_nid = require_canonical_uuid(
            corrected_notice_id, field="corrected_notice_id",
        )
    except ValueError:
        return False
    seen: set[str] = set()
    for _ in range(8):
        if curr_nid in seen:
            return False
        seen.add(curr_nid)
        cur.execute(
            "SELECT s.snapshot_id::text, s.harm_correction, s.seeds, "
            "       n.correction_event_id::text "
            "FROM spine.notices n "
            "JOIN spine.approvals a "
            "  ON a.tenant_id = n.tenant_id "
            " AND a.approval_id = n.approval_id "
            " AND a.card_id = n.card_id "
            "JOIN spine.impact_snapshots s "
            "  ON s.tenant_id = n.tenant_id "
            " AND s.card_id = n.card_id "
            " AND s.snapshot_id = ("
            "   CASE WHEN btrim(a.artifact->>'snapshot_id', E' \\t\\r\\n') "
            f"   ~* '{_UUID_REGEX}' "
            "   THEN btrim(a.artifact->>'snapshot_id', E' \\t\\r\\n')::uuid END"
            " ) "
            "WHERE n.tenant_id = %s AND n.card_id = %s AND n.notice_id = %s",
            (tenant_id, card_id, curr_nid),
        )
        row = cur.fetchone()
        if row is None:
            return False
        src_sid, src_harm_corr, src_seeds, next_corr_event_id = row
        if src_seeds is not None:
            return _approver_zones_cover_seeded_snapshot(
                cur,
                tenant_id=tenant_id,
                snapshot_id=normalize_db_uuid(src_sid),
                zones=zones,
            )
        if src_harm_corr and next_corr_event_id is not None:
            cur.execute(
                "SELECT payload->>'corrects_notice_id' "
                "FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s "
                "  AND event_id = %s AND literal = 'correction.issued'",
                (tenant_id, card_id, normalize_db_uuid(next_corr_event_id)),
            )
            ev_row = cur.fetchone()
            raw_next = ev_row[0] if ev_row is not None else None
            if type(raw_next) is not str:
                return False
            try:
                curr_nid = require_canonical_uuid(
                    raw_next, field="corrects_notice_id",
                )
            except ValueError:
                return False
            continue
        return False
    return False


def _approver_zones_cover_snapshot(
    cur,
    *,
    tenant_id: str,
    snapshot_id: str,
    zones: set[str],
    notice_id: str | None = None,
    correction_event_id: str | None = None,
    corrected_notice_id: str | None = None,
) -> bool:
    """True iff `zones` cover `snapshot_id`.

    For seeded snapshots (`seeds IS NOT NULL`), delegates directly to
    `_approver_zones_cover_seeded_snapshot`. Ordinary pre-0139 seedless
    snapshots (`harm_correction=False, seeds IS NULL`) fail closed.
    Seedless confession snapshots (`harm_correction=True, seeds IS NULL`,
    preserving #1107's invariant) resolve zone coverage through their
    corrected notice chain (`corrected_notice_id` -> `correction_event_id` ->
    `notice_id.correction_event_id`), or — for direct store calls without a
    correction tie — require every approved non-confession snapshot on the
    same card to be seeded and covered by `zones` (#636)."""
    if not zones:
        return False
    cur.execute(
        "SELECT card_id::text, harm_correction, seeds "
        "FROM spine.impact_snapshots "
        "WHERE tenant_id = %s AND snapshot_id = %s",
        (tenant_id, snapshot_id),
    )
    row = cur.fetchone()
    if row is None:
        return False
    snap_card_id = normalize_db_uuid(row[0])
    is_harm_corr = bool(row[1])
    snap_seeds = row[2]
    if snap_seeds is not None:
        return _approver_zones_cover_seeded_snapshot(
            cur, tenant_id=tenant_id, snapshot_id=snapshot_id, zones=zones,
        )
    if not is_harm_corr:
        return False
    if corrected_notice_id is not None:
        return _approver_zones_cover_corrected_notice(
            cur,
            tenant_id=tenant_id,
            card_id=snap_card_id,
            corrected_notice_id=corrected_notice_id,
            zones=zones,
        )
    corr_eid = correction_event_id
    if corr_eid is None and notice_id is not None:
        cur.execute(
            "SELECT correction_event_id::text FROM spine.notices "
            "WHERE tenant_id = %s AND card_id = %s AND notice_id = %s",
            (tenant_id, snap_card_id, notice_id),
        )
        nrow = cur.fetchone()
        if nrow is not None and nrow[0] is not None:
            corr_eid = normalize_db_uuid(nrow[0])
    if corr_eid is not None:
        cur.execute(
            "SELECT payload->>'corrects_notice_id' "
            "FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s "
            "  AND event_id = %s AND literal = 'correction.issued'",
            (tenant_id, snap_card_id, corr_eid),
        )
        ev_row = cur.fetchone()
        raw_target = ev_row[0] if ev_row is not None else None
        if type(raw_target) is not str:
            return False
        try:
            target_nid = require_canonical_uuid(
                raw_target, field="corrects_notice_id",
            )
        except ValueError:
            return False
        return _approver_zones_cover_corrected_notice(
            cur,
            tenant_id=tenant_id,
            card_id=snap_card_id,
            corrected_notice_id=target_nid,
            zones=zones,
        )
    cur.execute(
        "SELECT DISTINCT s.snapshot_id::text, s.seeds "
        "FROM spine.notices n "
        "JOIN spine.approvals a "
        "  ON a.tenant_id = n.tenant_id "
        " AND a.approval_id = n.approval_id "
        " AND a.card_id = n.card_id "
        "JOIN spine.impact_snapshots s "
        "  ON s.tenant_id = n.tenant_id "
        " AND s.card_id = n.card_id "
        " AND s.snapshot_id = ("
        "   CASE WHEN btrim(a.artifact->>'snapshot_id', E' \\t\\r\\n') "
        f"   ~* '{_UUID_REGEX}' "
        "   THEN btrim(a.artifact->>'snapshot_id', E' \\t\\r\\n')::uuid END"
        " ) "
        "WHERE n.tenant_id = %s AND n.card_id = %s "
        "  AND NOT n.harm_correction",
        (tenant_id, snap_card_id),
    )
    source_rows = cur.fetchall()
    if not source_rows or any(seeds is None for _sid, seeds in source_rows):
        return False
    return all(
        _approver_zones_cover_seeded_snapshot(
            cur,
            tenant_id=tenant_id,
            snapshot_id=normalize_db_uuid(sid),
            zones=zones,
        )
        for sid, _seeds in source_rows
    )


def rendering_artifact(conn, *, tenant_id: str, snapshot_id: str,
                       notice_id: str, _render_fn=None) -> dict:
    """The restrained view §5.6 lets exist outside a live approval — and,
    since D-086 clause (2), THE CONTENT: the selection, the operator's
    typed line, and the rendered body, so `artifact_hash` covers the exact
    wire text by construction. `notice_id` is required for that reason: an
    artifact is evidence FOR a signature over words, and there are no words
    without a notice.

    §5.6's audience-view restraint: *"aggregate counts + k-thresholded
    samples outside an active approval context; full recipient lists
    render only inside a live approval and are never exportable."* This
    builds the restrained form, because it is the form that gets STORED
    and HASHED — a stored full list would be an export by another name.

    **THE SAMPLE IS DETERMINISTIC** (sorted, first k). `rendering_hash`
    binds it, so a random sample would make the artifact unreproducible
    — the same property §5.6 demands of the snapshot digest, and the
    reason `0065` exists at all.

    **AND IT IS SUPPRESSED ENTIRELY BELOW k — AN INTERPRETIVE CHOICE,
    SAID OUT LOUD.** §5.6 says *"a k-thresholded sample"* without saying
    whether k is the sample's SIZE or a floor beneath which it is
    withheld. This implements both, because a sample of 3 drawn from an
    audience of 3 **is** the audience, and the restraint would be
    ceremony. If the founder reads k as size-only, this is the line to
    change — it is not a law I am claiming, it is a reading I am
    declaring.
    """
    def _run() -> dict:
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            canonical_tenant_id = require_canonical_uuid(
                tenant_id, field="tenant_id")
            canonical_snapshot_id = require_canonical_uuid(
                snapshot_id, field="snapshot_id")
            canonical_notice_id = require_canonical_uuid(
                notice_id, field="notice_id")
            cur.execute(
                "SELECT recipient_count, inclusion_traces, criteria_version "
                "FROM spine.impact_snapshots WHERE tenant_id = %s AND "
                "snapshot_id = %s", (canonical_tenant_id, canonical_snapshot_id))
            row = cur.fetchone()
        if row is None:
            raise ValueError(f"no impact snapshot {snapshot_id!r} in this tenant")
        count, traces, criteria_version = row

        grouped = Counter(
            (t.get("declared", False), t.get("high_need", False),
             t.get("under_doubt", False), t.get("stale", False),
             tuple(t.get("edge_types") or ()))
            for t in traces)
        criteria_trace = [
            {"declared": d, "high_need": h, "under_doubt": u, "stale": s,
             "edge_types": list(e), "people": n}
            for (d, h, u, s, e), n in sorted(grouped.items())]

        refs = sorted(t["reason_refs"][0] for t in traces if t.get("reason_refs"))
        if count <= K_THRESHOLD:
            sample, suppressed = [], "below_k"
        else:
            sample, suppressed = refs[:K_THRESHOLD], None

        with conn.cursor() as cur:
            cur.execute(
                "SELECT template_release, template_id, template_slots, "
                "instruction FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s",
                (canonical_tenant_id, canonical_notice_id))
            nrow = cur.fetchone()
        if nrow is None:
            raise ValueError(f"no notice {notice_id!r} in this tenant")
        template_release, template_id, template_slots, instruction = nrow
        render = render_body if _render_fn is None else _render_fn
        rendered = render(conn, tenant_id=canonical_tenant_id,
                          notice_id=canonical_notice_id)

        return {
            "snapshot_id": canonical_snapshot_id,
            "recipient_count": count,
            "criteria_version": criteria_version,
            "criteria_trace": criteria_trace,
            "sample": sample,
            "sample_suppressed": suppressed,
            "k_threshold": K_THRESHOLD,
            "template_release": template_release,
            "template_id": template_id,
            "template_slots": template_slots,
            "instruction": instruction,
            "rendered_body": rendered,
            "link_rule": LINK_RULE,
        }

    if _is_non_autocommit_idle(conn):
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute("SET TRANSACTION READ ONLY")
            return _run()
    return _run()


def artifact_hash(artifact: dict) -> bytes:
    """`rendering_hash` — the hash of the evidence view AS APPROVED.

    Binds *"the refs and structure"* (B-11) so that shredding a person
    nulls their referenced content while the commitment still verifies
    the artifact's shape. Built on `commit_fields` so the field-boundary
    property is the one already witnessed by a golden vector rather than
    a second encoding nobody pinned.

    **AND, SINCE D-086 CLAUSE (2), THE CONTENT** — selection, typed line,
    rendered body, link rule — so *"any change to CONTENT after approval
    invalidates it"* is a property of this hash rather than a sentence in
    canon. Encodings chosen for round-trip stability, because the SEND
    recomputes this over the jsonb-stored artifact: dict-valued fields go
    through sorted-key JSON (jsonb does not keep key order), `instruction`
    through JSON so NULL and a typed line can never collide with each
    other or with the empty string, and the body/rule as raw bytes. A
    PRE-piece-2 artifact (no content keys) refuses here with a KeyError by
    design — the send refuses it by name before ever hashing it.
    """
    return commit_fields((
        str(artifact["recipient_count"]).encode(),
        artifact["criteria_version"].encode(),
        artifact["snapshot_id"].encode(),
        json.dumps(artifact["criteria_trace"], sort_keys=True,
                   separators=(",", ":")).encode(),
        json.dumps(artifact["sample"], separators=(",", ":")).encode(),
        str(artifact["sample_suppressed"]).encode(),
        str(artifact["k_threshold"]).encode(),
        str(artifact["template_release"]).encode(),
        str(artifact["template_id"]).encode(),
        json.dumps(artifact["template_slots"], sort_keys=True,
                   separators=(",", ":")).encode(),
        json.dumps(artifact["instruction"]).encode(),
        artifact["rendered_body"].encode(),
        artifact["link_rule"].encode(),
    ))


#: Canon U4's RATIFIED urgency enum (`understand/contracts.py`,
#: ARCHITECTURE.md:261). Restated here as a GUARD, not as a second source:
#: a value outside it must never reach the column, because 0075's CHECK
#: would refuse it at the one moment a notice is being drafted.
URGENCY_CLASSES = ("routine", "elevated", "urgent", "critical")

#: The urgency FLOOR a confession may be classed at — **and this is a
#: READING of canon, declared as one, not a law I am claiming.**
#: ARCHITECTURE.md:636-641 says a harm_correction *"is urgency-classed at
#: issuance with a safety floor, overriding the window regardless of the
#: original notice's class"*. It names a FLOOR and never names the class
#: that sits on it. Canon's own pairing three lines up is *"an
#: urgent/safety notice overrides it"*, so `urgent` is read as the safety
#: class and therefore as the floor; `critical` sits strictly above it in
#: U4's ordered enum and passes; `routine` and `elevated` sit below and are
#: refused. If the founder reads the floor elsewhere, this tuple is the one
#: line to change.
#: **A FLOOR IS NOT A CEILING, WHICH IS THE HALF THAT WAS MISSING.** The
#: first version of this piece hard-coded `urgent` and its docstring called
#: it "THE CLASS" — so a confession about something WORSE than urgent could
#: not be recorded as what it was, and canon's word "floor" was quoted in
#: the same paragraph that contradicted it.
#: **IT LIVES HERE SINCE THE C1b CURE-3 DOOR, AND THE MOVE IS THE POINT.**
#: It was born in `notify/confession.py`, one function deep, so the floor
#: was a property of `compose_and_approve_confession` rather than of the
#: LINEAGE: a direct `compose_notice(harm_correction=True)` drafted a
#: confession classed `routine` and the fence flew it. The reading is
#: seated beside the ratified enum it reads a floor WITHIN, and enforced in
#: the constructor every path goes through. `confession.py` imports it from
#: here — ONE reading, never a second copy to keep true.
URGENCY_FLOOR = ("urgent", "critical")


def _require_idle_for_compose(conn) -> None:
    """Enforce an IDLE connection before opening `compose_notice`'s transaction
    on ordinary notices so `pg_try_advisory_xact_lock_shared('{tenant}:member_web')`
    can never be acquired inside a nested savepoint that leaks on
    `ROLLBACK TO SAVEPOINT` (#3231)."""
    if getattr(conn, "closed", False) is True:
        raise ValueError("compose_notice requires an open connection")
    info = getattr(conn, "info", None)
    status = getattr(info, "transaction_status", None) if info is not None else None
    if status is None:
        return
    if _PG_TX_IDLE is not None:
        is_idle = type(status) is not bool and status == _PG_TX_IDLE
    else:
        is_idle = (
            (type(status) is not bool and status == 0)
            or getattr(status, "name", None) == "IDLE"
        )
    if not is_idle:
        raise ValueError(
            "compose_notice requires an IDLE connection (no active outer "
            "transaction / savepoint) so pg_try_advisory_xact_lock_shared "
            "cannot leak across ROLLBACK TO SAVEPOINT"
        )


def compose_notice(conn, *, tenant_id: str, card_id: str, audience_idx: int,
                   owner_ref: str, entities: list[str],
                   urgency: str | None = None,
                   safety_adjacent: bool = False,
                   harm_correction: bool = False) -> str:
    """Draft a notice against a §5.5 audience. **DRAFT, and no further.**

    **THE NOTICE GETS ITS WORDS HERE, AND THAT IS WHY `entities` IS A
    REQUIRED PARAMETER WITH NO DEFAULT (D-086 piece 1).** Until 0103 a
    notice carried no text at all: a critical evacuation and a routine
    notice were byte-identical on the wire, and so were a confession and
    the notice it corrected. `select_and_fill` picks the founder's
    sentence for this notice's `(urgency, harm_correction)` shape and
    resolves its slots from the record. It is done HERE and not in
    `assess_and_draft` for the reason the `owner_ref` check moved here:
    **this is where a notice becomes a persisted row, so every caller
    inherits the guard.** A default would have made the guard a property
    of the callers that remembered it.

    `entities` is the card's resolved seed — the SAME single entity
    routing resolved against, so the place a member reads is the place
    the card is about. A confession passes `[]` and needs nothing else:
    its template declares `{campus}` alone, because
    `notify/confession.py` mints it from a human naming the harmed and
    holds no entity at all.

    **`harm_correction` DECLARES WHICH LINEAGE THIS NOTICE LIVES IN
    (0086), AND IT RIDES THE DRAFT FOR THE SAME REASON `urgency` DOES:**
    it is a fact about the notice, decided when it is drafted, not
    re-derived at approval or send time where nobody is looking. It
    selects the snapshot lineage `record_approval` binds and the dispatch
    fence re-derives, and `send.py` reads it OFF THIS ROW to give piece A
    its never-held/never-staggered law — so the confession outranks the
    comfort feature because the notice says what it is, not because a
    caller remembered to say so.

    `0004`'s `approval_before_flight` CHECK is lock 2 and it is already
    in the schema: `state NOT IN ('approved','dispatching',
    'notice_active') OR approval_id IS NOT NULL`. This writes a `draft`
    with a NULL approval, which is the only state a machine may put a
    notice in by itself.

    **THE URGENCY CLASS RIDES THE DRAFT (§5.6a, 0075).** Canon says "each
    notice carries an urgency class", and until 0075 none did — U4
    produced one, `route/resolve.py` used it for the SLA clocks, and it
    died with the call. It is written HERE because a notice's class is a
    fact about the notice, decided when it is drafted, not re-derived at
    send time where the audience is already sealed and no one is looking.

    `None` is legal and means UNCLASSIFIED, which `notify/cascade.py`
    treats as "send, do not hold, and say why" — the comfort feature loses
    to the possibility that this was urgent. That is a real default, not a
    silent one.
    """
    if not harm_correction:
        _require_idle_for_compose(conn)
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
        cur.execute("SHOW transaction_isolation")
        iso_row = cur.fetchone()
        if iso_row is not None and iso_row[0] != "read committed":
            raise ValueError(
                "compose_notice requires READ COMMITTED isolation "
                f"(got {iso_row[0]!r}) so concurrent distress overlays, "
                "tripwire_lexicon reports, and waiting alarms cannot hide "
                "behind a stale snapshot"
            )
        if type(harm_correction) is not bool:
            raise ValueError(
                f"harm_correction must be a strict bool, got "
                f"{type(harm_correction).__name__}"
            )
        if type(safety_adjacent) is not bool:
            raise ValueError(
                f"safety_adjacent must be a strict bool, got "
                f"{type(safety_adjacent).__name__}"
            )
        if type(audience_idx) is not int or audience_idx < 0:
            raise ValueError(
                f"audience_idx must be a non-negative exact int, got "
                f"{type(audience_idx).__name__}: {audience_idx!r}"
            )
        if urgency is not None and (
                type(urgency) is not str or urgency not in URGENCY_CLASSES):
            # Refuse HERE rather than let 0075's CHECK refuse at the INSERT: a
            # caller passing 'high' or 'p1' deserves the enum in the error,
            # and a constraint violation mid-draft says less than this does.
            raise ValueError(
                f"urgency {urgency!r} is not one of canon U4's classes "
                f"{URGENCY_CLASSES} — a notice's class is a ratified "
                "vocabulary, not free text")
        if harm_correction and urgency not in URGENCY_FLOOR:
            # **THE SAFETY FLOOR RIDES THE CONSTRUCTOR (the C1b cure-3 door's
            # F2), for the same reason the class itself does: it is a fact
            # about the notice, decided where the notice is drafted.**
            raise ValueError(
                f"urgency {urgency!r} is below the harm_correction safety "
                f"FLOOR {URGENCY_FLOOR}: canon (ARCHITECTURE.md:636-641) has a "
                f"correction of guidance that harmed a person urgency-classed "
                f"at issuance WITH A SAFETY FLOOR, and this constructor is "
                f"where that class becomes the notice's permanent record. "
                f"Drafting a confession below the safety line would be a false "
                f"record of how grave a named human said this was. "
                f"`URGENCY_FLOOR` states the READING — canon names a floor and "
                f"never names the class that sits on it — and a floor is not a "
                f"ceiling: `critical` passes")
        # §5.6's triad is *owner · approval · expiry*. `record_approval`
        # refuses a blank approver and a blank reason; the OWNER leg is the
        # accountable name the notice hangs on, and a blank or control/bidi-
        # carrying one is the same false record one leg over.
        require_visible_single_line(
            owner_ref,
            empty_message=(
                "§5.6's notice carries an accountable OWNER: a draft owned by "
                "nobody is a notice with no one answerable for the reach"),
            field="owner_ref",
        )
        canonical_card_id = require_canonical_uuid(card_id, field="card_id")
        if harm_correction:
            # Serialize with `retention.sweep_retention()`'s `spine.cards
            # FOR SHARE SKIP LOCKED` so a due non-reopened card cannot be
            # shredded while a harm_correction notice is in flight uncommitted
            # (#854 R2-1).
            cur.execute(
                "SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                "AND card_id = %s FOR NO KEY UPDATE",
                (tenant_id, canonical_card_id))
        # **THE `snapshot_id` PARAMETER IS GONE, AND ITS COMMENT HAD
        # OUTLIVED ITS OWN CAUSE.** It said the check existed because
        # "a notice composed against another card's audience would seal
        # an approval over people this card never assessed" — but once
        # `record_approval` derived the snapshot itself, sealing stopped
        # depending on what the draft was composed against, and a door
        # measured the compose-time value having NO effect on anything.
        # A caller reading `compose_notice(..., snapshot_id=X)` would
        # reasonably conclude the draft was bound to X. Nothing bound it.
        # **A parameter that can no longer affect the proof is not a
        # parameter** — the same ruling, one function over.
        #
        # What the guard still buys is real and smaller: a card with NO
        # assessment cannot be drafted against, so no draft exists that
        # could never lawfully be approved.
        # **AND THE GUARD IS LINEAGE-SCOPED SINCE 0086, BECAUSE "COULD
        # NEVER LAWFULLY BE APPROVED" IS NOW A PER-LINEAGE FACT.**
        # `record_approval` binds the newest snapshot OF THIS NOTICE'S
        # KIND, so a harm_correction draft on a card carrying only
        # ordinary assessments is exactly the unapprovable draft this
        # check exists to refuse — and a card-wide `LIMIT 1` would have
        # said it was fine.
        cur.execute("SELECT 1 FROM spine.impact_snapshots WHERE "
                    "tenant_id = %s AND card_id = %s "
                    "AND harm_correction = %s LIMIT 1",
                    (tenant_id, canonical_card_id, harm_correction))
        if cur.fetchone() is None:
            raise ValueError(
                f"card {card_id!r} has no sealed assessment in the "
                f"{'harm_correction' if harm_correction else 'ordinary'} "
                f"lineage: a notice drafted now could never lawfully be "
                f"approved, because §5.6 binds the approval to a recipient "
                f"SET and there is none of this notice's kind")
        # §5.1a deterministic intake distress floor (#2581, #842, #3231): for
        # ordinary notices, lock `spine.cards FOR SHARE` and check card/report
        # distress first, then run read-only `select_and_fill()` BEFORE locking
        # `spine.reports FOR SHARE` (canonical lock order: cards -> reports) and
        # probing the shared `member_web` door lock via `_an_alarm_waits()`
        # immediately before `INSERT INTO spine.notices`. Re-checking
        # `spine.reports` both under `FOR SHARE` (before `member_web`) and
        # non-blocking under `READ COMMITTED` (after `member_web`) closes the
        # race where a concurrent `tripwire_lexicon` report UPDATE or INSERT
        # commits during `select_and_fill()`. Lawful `harm_correction=True`
        # confessions remain governed by `URGENCY_FLOOR`.
        intake_distress = False
        if not harm_correction:
            intake_distress = _intake_distress_engaged(
                cur, tenant_id, canonical_card_id,
                lock=True, lock_mode="FOR SHARE", check_door=False)
            if intake_distress:
                urgency = "critical"
                safety_adjacent = True
        # **THE WORDS ARE CHOSEN BEFORE THE ROW EXISTS, INSIDE THE SAME
        # TRANSACTION, so a notice the machine cannot lawfully word is a
        # notice that never persisted.** A `NoLawfulTemplate` here rolls
        # the draft back whole; there is no half-drafted notice for a
        # later pass to find and dress in a generic line.
        # **AND IT RIDES THE DRAFT FOR THE REASON `urgency` DOES**, stated
        # four paragraphs up in this same function: it is a fact about the
        # notice, decided when it is drafted, not re-derived at approval or
        # send time where the audience is already sealed and no one is
        # looking. The BODY is deliberately NOT stored — (release,
        # template, slots) renders to one string deterministically and the
        # release is immutable, so a stored body would be a second copy of
        # the text to keep true.
        selection = select_and_fill(
            conn, tenant_id=tenant_id, entities=entities, urgency=urgency,
            harm_correction=harm_correction)
        if not harm_correction and not intake_distress:
            cur.execute(
                "SELECT intake_priority FROM spine.reports "
                "WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY report_id FOR SHARE",
                (tenant_id, canonical_card_id))
            if any(r[0] == "tripwire_lexicon" for r in cur.fetchall()):
                intake_distress = True
            else:
                waits = _an_alarm_waits(cur, tenant_id, canonical_card_id)
                if waits is None or waits:
                    intake_distress = True
                else:
                    cur.execute(
                        "SELECT 1 FROM spine.reports "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "AND intake_priority = 'tripwire_lexicon' LIMIT 1",
                        (tenant_id, canonical_card_id))
                    if cur.fetchone() is not None:
                        intake_distress = True
            if intake_distress:
                if urgency != "critical":
                    urgency = "critical"
                    selection = select_and_fill(
                        conn, tenant_id=tenant_id, entities=entities,
                        urgency=urgency, harm_correction=False)
                safety_adjacent = True
        cur.execute(
            "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
            "state, owner_ref, urgency, safety_adjacent, harm_correction, "
            "template_release, template_id, template_slots) "
            "VALUES (%s,%s,%s,'draft',%s,%s,%s,%s,%s,%s,%s) "
            "RETURNING notice_id",
            (tenant_id, canonical_card_id, audience_idx, owner_ref, urgency,
             safety_adjacent, harm_correction,
             selection.release_id, selection.template_id,
             as_json(selection.slots)))
        notice_id = normalize_db_uuid(cur.fetchone()[0])
        # **§5.7 ATOMICITY: the draft and its proof event stage in ONE
        # transaction** (the `conn.transaction()` above). A notice that
        # moved with no event is an unexplained state change in an
        # append-only system; an event for a draft that did not persist
        # is a record of something that is not so. The ACTOR is the
        # MACHINE — `assess_and_draft` drafts; a named human enters only
        # at `record_approval`, where `notice.approved` records THEM.
        cur.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s,%s,'notice.drafted',%s)",
            (tenant_id, canonical_card_id, json.dumps({
                "notice_id": notice_id, "audience_idx": audience_idx,
                "_actor": {"type": "system_job", "ref": "notify.compose"}})))
        return notice_id


def record_approval(conn, *, tenant_id: str, notice_id: str,
                    approver_ref: str, reason: str,
                    authorized_by: Mapping[str, str] | None = None,
                    expiry: datetime | None = None,
                    require_recipients: bool = False,
                    expected_rendering_hash: str | bytes | None = None,
                    require_expected_rendering_hash: bool = False) -> str:
    """A named human's approval, and the notice's only lawful way to fly.

    §5.6's schema lock: the approval row carries *"the approver's
    identity ref (a named human in the tenant registry), the recorded
    reason, the timestamp, and the hash of the evidence view as
    approved"* — and `notices.approval_id` plus `0004`'s CHECK is what
    makes a notice unable to reach `approved` without one.

    **`snapshot_digest` IS BOUND HERE, AND THAT IS THIS PIECE'S POINT.**
    `snapshot_commitment` computed the four-column composite and had NO
    CALLER; `approvals.snapshot_digest` was written by NOTHING. A door
    called that out, the claim "the debt is paid" was struck, and this
    is where it is actually discharged.

    **A DRAFT ON A CARD THAT HAS LEFT THE LIVE SPAN IS REFUSED (U11h, door
    4471 O1).** The statespec runs the notice machinery only on `active |
    reopened_for_correction` (`_has`); the store refused only `(active,
    protect_complete)` (U11f). A draft resting on a card that U11e's organ
    moves on — `resolve_pending_proof` does not wait on a draft, which is
    not in flight — was approved here in the door's drive and armed by
    `worker._arm_approved` (which read no card until R-1, door 4482 A5) for
    an audience a named
    human had discharged; on `resolved` it broke I5. Refused now by name on
    `OFF_SPAN`, under the same two locks.
    ponytail: `OFF_SPAN` is the ceiling, not the model's full set — the
    literal "unless base ∈ {active, reopened_for_correction}" turns 83 tests
    red (door 4471 W1: their fixtures approve on `triaged` cards, where
    production never drafts). Adopt the full set once those fixtures route
    their cards.

    **ON A REOPENED CARD ONLY THE CORRECTION'S NOTICE APPROVES, AND NO DRAFT
    APPROVES OVER A DISCHARGED SLOT (U11j, door 4482 A1, A2).** §5.9's reopen
    opens a fresh correction lifecycle on the frozen audience-of-record; an
    ordinary draft that rested through the terminal is not one (reject or
    withdraw end it). The slot is read under the card lock
    `protect.py::discharge_audience` now takes before its CAS, so the two acts
    serialize; the reopened card's correction rides its frozen slot whatever
    its status (`notice_draft_aud{i}`).

    A confession's `notice.approved` also records the witnessed selector
    (`authorized_by`, with operator id and handle) and selected `expiry` in
    UTC with six fractional digits. The approver remains `_actor`.
    Ordinary approvals retain their existing payload.
    """
    # Session tenant check & canonicalization BEFORE secondary validation
    # (#3231): prevents bad-tenant oracles, eliminates raw 22P02 crashes on
    # `"urn:uuid:<session-tenant>"`, and wraps preflight in a read-only
    # transaction on `autocommit=False, IDLE` connections so a refusal never
    # leaks dirty `INTRANS` and the committing `with conn.transaction():` below
    # never degrades to a savepoint (P1-5).
    def _preflight():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            canon_tid = require_canonical_uuid(tenant_id, field="tenant_id")
            # §5.6 names *"the approver's identity ref (a named human in the
            # tenant registry)"* FIRST.
            require_visible_single_line(
                approver_ref,
                empty_message=(
                    "§5.6 has the approval carry the approver's IDENTITY: an "
                    "approval signed by nobody is a false record of who was in "
                    "the loop"),
                field="approver_ref",
            )
            require_visible_single_line(
                reason,
                empty_message=(
                    "§5.6 has the approval carry a RECORDED REASON; an approval "
                    "with no reason is a signature with nothing above it"),
                field="reason",
            )
            if (authorized_by is None) != (expiry is None):
                raise ValueError(
                    "a confession's authority is the seat that authorized it "
                    "together with the window that seat chose: authorized_by and "
                    "expiry are given together or not at all")
            canon_op_id = None
            auth_handle = None
            exp_utc = None
            if authorized_by is not None:
                if type(authorized_by) is not dict:
                    raise ValueError(
                        "authorized_by names the seat that authorized a confession "
                        "by a plain dict with exactly two non-blank fields, "
                        "operator_id and handle (each one line of plain text "
                        "without control or bidi-override characters), and nothing else")
                items = tuple(authorized_by.items())
                if len(items) != 2 or {k for k, _v in items} != {"operator_id", "handle"}:
                    raise ValueError(
                        "authorized_by names the seat that authorized a confession "
                        "by exactly two non-blank fields, operator_id and handle "
                        "(each one line of plain text without control or "
                        "bidi-override characters), and nothing else")
                snap_auth = dict(items)
                raw_op_id = snap_auth["operator_id"]
                raw_handle = snap_auth["handle"]
                if (type(raw_op_id) is not str
                        or type(raw_handle) is not str
                        or not is_visible_single_line(raw_op_id)
                        or not is_visible_single_line(raw_handle)):
                    raise ValueError(
                        "authorized_by names the seat that authorized a confession "
                        "by exactly two non-blank fields, operator_id and handle "
                        "(each one line of plain text without control or "
                        "bidi-override characters), and nothing else")
                try:
                    canon_op_id = require_canonical_uuid(
                        raw_op_id,
                        field="authorized_by.operator_id",
                    )
                except ValueError:
                    raise ValueError(
                        "authorized_by names the seat that authorized a confession "
                        "with a valid UUID operator_id and a non-blank handle") from None
                auth_handle = raw_handle
                exp_utc = _require_aware_utc_expiry(expiry)
            canon_nid = require_canonical_uuid(notice_id, field="notice_id")
            pre_campus_wide, pre_zones = _read_approver_roles(
                cur,
                tenant_id=canon_tid,
                approver_ref=approver_ref,
                lock=False,
            )
            cur.execute("SELECT card_id, audience_idx, state, harm_correction, approval_id "
                        "FROM spine.notices "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (canon_tid, canon_nid))
            row = cur.fetchone()
            if row is None:
                raise ValueError(f"no notice {notice_id!r} in this tenant")
            cid, aud_idx, st, hc = (
                normalize_db_uuid(row[0]), row[1], row[2], row[3])
            prior_appr_id = row[4]
            if hc:
                _refuse_under_freeze(
                    cur, canon_tid, composed=False,
                    leaves="no approval is recorded — this refusal signs "
                           "nothing; the draft follows its composing act "
                           "(kept where an earlier completed act composed "
                           "it; rolled back whole where a single confession "
                           "act composed it)")
            cur.execute(NEWEST_SNAPSHOT, (canon_tid, cid, hc))
            snap = cur.fetchone()
            if snap is None:
                raise ValueError(
                    f"card {cid!r} has no sealed assessment in the "
                    f"{'harm_correction' if hc else 'ordinary'} "
                    f"lineage: §5.6 binds the approval to the recipient SET, "
                    f"and there is no set of this notice's kind")
            sid = normalize_db_uuid(snap[0])
            rcount = snap[1] if len(snap) > 1 else None
            if not pre_campus_wide:
                if not _approver_zones_cover_snapshot(
                    cur,
                    tenant_id=canon_tid,
                    snapshot_id=sid,
                    zones=pre_zones,
                    notice_id=canon_nid,
                ):
                    raise ApproverAuthorityError(APPROVER_AUTHORITY_MESSAGE)
            if st not in ("draft", "pending_approval"):
                raise ValueError(
                    f"notice {notice_id!r} is {st!r}: an approval MOVES a "
                    f"draft or a re-touched pending_approval, and re-signing "
                    f"something already in flight would record a ceremony "
                    f"that did not happen")
            if prior_appr_id is not None:
                raise ValueError(
                    f"notice {notice_id!r} still carries prior approval "
                    f"{prior_appr_id!r} while in {st!r}: §5.6 / D-086 "
                    f"requires a prior approval to be cleared before a fresh "
                    f"signature can seal new words — reject or withdraw it, or "
                    f"clear the prior approval first; no approval is recorded")
            if require_recipients and (rcount is None or rcount <= 0):
                raise ValueError(
                    f"card {cid!r}'s newest assessment in the "
                    f"{'harm_correction' if hc else 'ordinary'} "
                    f"lineage has {rcount or 0} recipients: §5.2 has "
                    f"a console signature bind an audience of people, never a "
                    f"zero-recipient assessment — reject or withdraw notice "
                    f"{notice_id!r} instead")
        art = rendering_artifact(conn, tenant_id=canon_tid,
                                 snapshot_id=sid,
                                 notice_id=canon_nid)
        return (
            canon_tid, canon_nid, canon_op_id, auth_handle, exp_utc,
            cid, aud_idx, st, hc, sid, art,
        )

    if _is_non_autocommit_idle(conn):
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute("SET TRANSACTION READ ONLY")
            (
                tenant_id, canonical_notice_id, canonical_operator_id,
                authorized_handle, expiry_utc, card_id, audience_idx,
                state, harm_correction, snapshot_id, artifact,
            ) = _preflight()
    else:
        (
            tenant_id, canonical_notice_id, canonical_operator_id,
            authorized_handle, expiry_utc, card_id, audience_idx,
            state, harm_correction, snapshot_id, artifact,
        ) = _preflight()
    # **MY CONCESSION WAS SMALLER THAN THE TRUTH, AND A DOOR MEASURED
    # THE DIFFERENCE.** I wrote that the CAS was defensive and its
    # sabotage survived — naming the WITNESS gap and concealing the
    # PROPERTY gap. Under a real two-worker interleaving the INSERT
    # precedes the CAS and these connections are autocommit, so the
    # LOSING worker's approval COMMITS: a sealed, permanent,
    # token-issuable record of a ceremony that did not happen — the
    # exact thing the refusal below names as what it prevents. And
    # `0006`'s trigger means it can never be deleted.
    #
    # One transaction makes the refusal and the row atomic.
    with conn.transaction(), conn.cursor() as cur:
        # #636 + Ruling 140: unconditionally verify active non-shield
        # `approver` authority in canonical lock order (`READ COMMITTED` ->
        # `operators FOR SHARE` -> `operator_roles SHARE`) BEFORE locking the
        # card and notice (`cards FOR NO KEY UPDATE` -> `notices FOR NO KEY UPDATE`).
        campus_wide, zoned_grants = _require_approver_role_locked(
            cur, tenant_id=tenant_id, approver_ref=approver_ref,
        )
        # **A COMPLETED TRACK ADVANCES NO DRAFT (U11f, door 4450 A2)** — the
        # statespec's `_prog`: once protect completes in ACTIVE, a resting
        # draft may be disposed of, never advanced toward dispatch (I6).
        # The card is read under the lock `complete_protect` takes, so an
        # evaluation racing this approval either commits first (and this
        # refuses) or waits and then sees this notice in flight. The
        # notice's own row is locked FIRST, keeping `_end_notice`'s order
        # (notice, then card): a reject racing this approval on the same
        # draft waits instead of deadlocking.
        # PR-38 corrects that historical notice-first order: these writers
        # takes the parent before the notice. Derivation stays outside this
        # short transaction; its identity and ceremony are rechecked here.
        try:
            locked = lock_notice_parent(cur, tenant_id=tenant_id,
                                        notice_id=canonical_notice_id)
        except LookupError as exc:
            raise ValueError(str(exc)) from exc
        if (normalize_db_uuid(locked.card_id), locked.audience_idx,
                locked.harm_correction) != (
                card_id, audience_idx, harm_correction):
            raise ValueError(f"notice {notice_id!r} changed identity under this approval")
        if locked.state != state:
            # Preserve the existing ceremony-race refusal at this earlier
            # locked check; no approval has been inserted yet.
            raise ValueError(f"notice {notice_id!r} moved out of draft while this "
                             "approval was being recorded")
        if locked.approval_id is not None:
            raise ValueError(
                f"notice {notice_id!r} carries prior approval "
                f"{locked.approval_id!r} under this ceremony: no approval is "
                f"recorded")
        base, protect = locked.base, locked.protect
        if base in OFF_SPAN:
            # U11h (door 4471 O1): its own cause, so its own sentence — the
            # track is not what refuses here, the card's place is.
            raise ValueError(
                f"card {card_id!r} is {base!r}: it has left the live span, "
                f"and nothing approves or dispatches a notice there (§5.9/"
                f"§5.6: the notice machinery runs only while a card is "
                f"active or reopened for correction), so notice "
                f"{notice_id!r} rests as it is and is never approved toward "
                f"dispatch")
        reopened = base == Base.REOPENED_FOR_CORRECTION.value
        if reopened and not harm_correction:
            # U11j (door 4482 A1), canon's reopen row read literally: the
            # reopen opens a CORRECTION lifecycle, and a pre-terminal ordinary
            # draft is not one. The door drove it approved here and armed
            # toward an audience a named human had discharged.
            raise ValueError(
                f"card {card_id!r} is {base!r}: §5.9's reopen opens a fresh "
                f"correction lifecycle on the frozen audience-of-record, so "
                f"only the correction's own notice is approved here — "
                f"ordinary notice {notice_id!r} is not one, and its only "
                f"lawful ends are reject or withdraw")
        if (base, protect) == (Base.ACTIVE.value,
                               Protect.PROTECT_COMPLETE.value):
            raise ValueError(
                f"card {card_id!r} has completed its protect track — every "
                f"audience it owes was served or discharged and nothing is "
                f"in flight — so notice {notice_id!r} may be withdrawn or "
                f"rejected, never approved toward dispatch (§5.9: once "
                f"protect completes a resting draft is disposed of, never "
                f"advanced; only a newly owed audience — a confession's — "
                f"reopens the track)")
        # U11j (door 4482 A2): THE SLOT, read under the card lock
        # `discharge_audience` takes before its CAS — whichever act locks the
        # card first, the other sees its write. A discharge seals that these
        # people are never told; an approval over it arms exactly that. The
        # reopened card's correction rides its frozen slot whatever its status
        # (§5.9; the model's `notice_draft_aud{i}`).
        cur.execute("SELECT status FROM spine.audiences WHERE "
                    "tenant_id = %s AND card_id = %s AND audience_idx = %s",
                    (tenant_id, card_id, audience_idx))
        if cur.fetchone()[0] == Aud.DISCHARGED.value and not reopened:
            raise ValueError(
                f"audience {audience_idx} of card {card_id!r} was discharged "
                f"by a named human — the sealed record that this campus "
                f"never told these people and never will — so notice "
                f"{notice_id!r} may be withdrawn or rejected, never approved "
                f"toward them (§5.9: a discharge is permanent)")
        # Preserve the existing lineage, freeze, state and slot refusals.
        # Check authorization against the locked notice before writing.
        if harm_correction and authorized_by is None:
            raise ValueError(
                f"notice {notice_id!r} is a harm_correction: its approval "
                f"must seal the seat that authorized it (authorized_by) and "
                f"the window that seat chose (expiry) — no approval is "
                f"recorded")
        if not harm_correction and authorized_by is not None:
            raise ValueError(
                f"notice {notice_id!r} is not a harm_correction: "
                f"authorized_by and expiry seal a confession's authorizer "
                f"and are refused on an ordinary approval — no approval is "
                f"recorded")
        # #493 (DD-033) + #636: re-derive the newest lineage snapshot and
        # recompute the canonical rendering artifact UNDER the card+notice
        # locks so concurrent instruction edits or reassessments cannot slip
        # between review and seal, and enforce zoned approver coverage against
        # the locked snapshot before any write.
        check_digest = (
            require_expected_rendering_hash
            or expected_rendering_hash is not None
        )
        preflight_snapshot_id = snapshot_id
        if check_digest or not campus_wide:
            cur.execute(NEWEST_SNAPSHOT, (tenant_id, card_id, harm_correction))
            locked_snap = cur.fetchone()
            if locked_snap is None:
                raise ValueError(
                    f"card {card_id!r} has no sealed assessment in the "
                    f"{'harm_correction' if harm_correction else 'ordinary'} "
                    f"lineage: §5.6 binds the approval to the recipient SET, "
                    f"and there is no set of this notice's kind")
            snapshot_id = normalize_db_uuid(locked_snap[0])
            locked_rcount = locked_snap[1] if len(locked_snap) > 1 else None
            if require_recipients and (locked_rcount is None or locked_rcount <= 0):
                raise ValueError(
                    f"card {card_id!r}'s newest assessment in the "
                    f"{'harm_correction' if harm_correction else 'ordinary'} "
                    f"lineage has {locked_rcount or 0} recipients: §5.2 has "
                    f"a console signature bind an audience of people, never a "
                    f"zero-recipient assessment — reject or withdraw notice "
                    f"{notice_id!r} instead")
        if not campus_wide:
            if not _approver_zones_cover_snapshot(
                cur,
                tenant_id=tenant_id,
                snapshot_id=snapshot_id,
                zones=zoned_grants,
                notice_id=canonical_notice_id,
            ):
                raise ApproverAuthorityError(APPROVER_AUTHORITY_MESSAGE)
        if check_digest:
            expected_bytes = _parse_expected_rendering_hash(
                expected_rendering_hash,
            )
            artifact = rendering_artifact(
                conn,
                tenant_id=tenant_id,
                snapshot_id=snapshot_id,
                notice_id=canonical_notice_id,
            )
            digest = artifact_hash(artifact)
            if not hmac.compare_digest(digest, expected_bytes):
                raise StaleReviewError(STALE_REVIEW_MESSAGE)
        else:
            if snapshot_id != preflight_snapshot_id:
                artifact = rendering_artifact(
                    conn,
                    tenant_id=tenant_id,
                    snapshot_id=snapshot_id,
                    notice_id=canonical_notice_id,
                )
            digest = artifact_hash(artifact)
        cur.execute(
            "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
            "reason, rendering_hash, artifact, snapshot_digest) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING approval_id",
            (tenant_id, card_id, approver_ref, reason,
             digest, json.dumps(artifact),
             snapshot_commitment(conn, tenant_id=tenant_id,
                                 snapshot_id=snapshot_id)))
        approval_id = normalize_db_uuid(cur.fetchone()[0])
        cur.execute(
            "UPDATE spine.notices SET state = 'approved', approval_id = %s "
            # 'pending_approval' too (Q-19 door F3): after a reassess
            # re-touch/invalidation the approval was CLEARED and
            # the ruled "fresh gate" needs a DOOR —
            # approve is the statespec's own lawful exit from
            # pending_approval, and without this the state was a tombstone.
            "WHERE tenant_id = %s AND notice_id = %s "
            "AND state IN ('draft','pending_approval') "
            "AND approval_id IS NULL "
            "RETURNING notice_id",
            (approval_id, tenant_id, canonical_notice_id))
        if cur.rowcount != 1:
            # **THE CAS IS DEFENSIVE AND ITS SABOTAGE SURVIVES —
            # measured, and said rather than left to read as a live
            # guard.** The `state != "draft"` check above already
            # refuses a notice in flight, so dropping `AND state =
            # 'draft'` here changes nothing a single-threaded test can
            # observe. It earns its place only against the interleaving
            # the check cannot see: another writer moving the notice
            # between the read and this UPDATE. **Witnessing that needs
            # a concurrency harness this piece does not have, and the
            # gap is docketed rather than implied away** — G-17 paid for
            # a FALSE PROOF about exactly this kind of race, recorded as
            # "proved EQUIVALENT" about something never run.
            raise ValueError(
                f"notice {notice_id!r} moved out of draft while this "
                f"approval was being recorded")
        updated = cur.fetchone()
        if updated is not None:
            canonical_notice_id = normalize_db_uuid(updated[0])
        # **§5.7 ATOMICITY + THE COVENANT IN THE CHAIN.** The approval and
        # its proof event stage in the SAME transaction that writes the
        # approval row. The ACTOR is the NAMED HUMAN — `actor_type='human'`
        # and the approver's ref — so when this event folds into the hash
        # chain, a verifier sees a PERSON, not the machine, authorized the
        # reach. §5.6's "a named human decides who a machine may reach",
        # made provable rather than asserted.
        payload = {"notice_id": canonical_notice_id,
                   "approval_id": approval_id,
                   "_actor": {"type": "human", "ref": approver_ref}}
        if harm_correction:
            # NA-1: the seat that authorized the confession and the window
            # it chose, sealed beside the approver, never as `_actor`.
            payload["authorized_by"] = {
                "operator_id": canonical_operator_id,
                "handle": authorized_handle}
            payload["expiry"] = expiry_utc.isoformat(
                timespec="microseconds")
        cur.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s,%s,'notice.approved',%s)",
            (tenant_id, card_id, json.dumps(payload)))
        # Signed, and not yet on its way: its clock starts with the signature.
        watch(cur, tenant_id=tenant_id, notice_ids=[canonical_notice_id])
    return approval_id
