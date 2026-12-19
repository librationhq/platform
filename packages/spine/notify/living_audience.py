"""THE LIVING AUDIENCE, COMPARED (RA-1; ledger row G-A14-a). A standing
(`notice_active`) notice's audience as the mirror now reaches it is compared,
BY IDENTITY, with the audience its approval bound; a change beyond GROUNDWORK
§7d row 6 parks for a named human. **NOTHING IS APPLIED AND NOTHING IS SENT.**

The hand's plan RA-1 under its Errata 1 (§1.3) and its plan door (4774). The
founder's rulings it rests on are on `main`, as rulings 164, 175 and 178
of `exchange/RULINGS_2026-09-30.md`: 2026-09-30, this comparison is designed
afresh, and an addition that stays inside the guard is logged while nothing
goes out to it until canon can carry additions; 2026-10-01, each direction
is held to the guard alone against |B|; at |B| = 0 every newcomer parks.

  * **B**, the approved audience STILL OWED: `send._signed_audience`'s
    members — the people the approval's snapshot bound, less any member whose
    own revocation withdrew them (the send's own definition). `approved_count`
    is |B|, so after a revocation it is below the count the approval bound.
    B is read inside C's own repeatable-read, read-only transaction
    (`_read_approved_baseline`, the candidate's `approved_baseline_reader`),
    so a withdrawal committed between the two reads cannot fabricate a
    departure (RA1-F1); a withdrawal committed after that snapshot is seen
    on the next beat.
  * **C**, the audience observed now: `living_candidate.acquire_candidate`
    under the snapshot's recorded seeds (0139), the signed graph, the same
    criteria and the first look's window rule (`draft.IMPACT_WINDOW`) at the
    beat's `now`. It seals nothing.
  * `added = C − B`, `dropped = B − C`. Either direction beyond row 6 against
    n = |B| parks: a task of `PARK_KIND` on the card, opened in the same
    transaction as the seal if none is open, answered through the existing
    stale-task route; while it is open the card reaches no terminal (0115). The seal
    (`impact.reassessed`) records an UNAPPLIED OBSERVATION — counts, never a
    person — so canon's `ratified_by` (mandatory on a removal) is not reached:
    no one is removed.

**WHAT IT NEVER DOES.** It never sends, removes, seals an assessment (so the
card's newest snapshot never moves), moves the notice, calls
`reassess_notice`, or closes a task. It never observes with guessed seeds, a
changed criteria version, an unresolvable baseline or an inactive card — each
is counted by notice id under `unobservable`. It never reads person membership
on a campus that is not fictional (THE ENCLOSURE, until §10's access logging
is ON — the hand's choice under the plan's F-1, reversible by his word). It
never puts a person where they could travel: the seal and the return carry
counts and notice ids; the digest column is never sealed, exported or logged.

THE HANDLED BIT (RA1-F2): `living_delta_parked`, written with the digest,
says the last recorded identity has already required a park. The same
identity upgrades to a park once when a shrinking |B| carries it over the
guard, and never reopens after that, a human's answer included. A digest
with no bit is refused as `legacy_digest_state_unavailable`, never guessed;
a bit with no digest as `living_delta_state_invalid`. The rechecks before the
record establish coherence, not currentness at return or at commit.

THE CEILINGS, NAMED: only the LAST delta per notice is remembered (D, then D′,
then D again re-parks D); the yield to a human rests on PostgreSQL's
`deadlock_timeout` (default 1 s, set nowhere in this repo) exceeding
`RECORD_LOCK_TIMEOUT` plus the record step's own milliseconds; C is
certain-edge only, so the day the first look expands its doubt margin (§5.5
step 2) `acquire_candidate` must move with it or every new notice reads
`candidate:computation-unavailable`.
2026-10-26 (RA-1), a dated line; the words above are kept: by reading, this
pass would not refuse on that day by itself. `acquire_candidate` asks the
expansion for `doubt=False` and checks only that the expansion and the
audience carry that same setting, and neither module reads the snapshot's
doubt setting, so `acquire_candidate` must move first. The pass does refuse
a changed criteria version, as `criteria_changed`, before reading members.
"""
from __future__ import annotations

import hashlib
import json
from functools import partial

try:
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
    _PG_TX_IDLE = _PgTransactionStatus.IDLE
except ImportError:  # pragma: no cover — stdlib-only zero-DB test runs
    _PgTransactionStatus = None
    _PG_TX_IDLE = None

from packages.spine.criteria.people import assert_active_card
from packages.spine.escalation import open_task
from packages.spine.notify.audience_delta import _SEEDS
from packages.spine.notify.draft import (CRITERIA_VERSION, DEPTH_BOUND,
                                         FRESHNESS_THRESHOLD, IMPACT_WINDOW)
from packages.spine.notify.living_candidate import (CandidateUnavailable,
                                                    acquire_candidate)
from packages.spine.notify.locking import lock_notice_parent
from packages.spine.notify.send import _signed_audience
from packages.spine.reasons import require_canonical_uuid
from packages.spine.tenancy import assert_session_tenant

PARK_KIND = "living_audience_parked"
ACTOR = {"type": "system_job", "ref": "notify.living_audience"}
#: How long the record step waits on a lock before it yields and retries next
#: beat — so a named human answering a park is never refused by a deadlock
#: behind the machine. A provisional engineering number, not a ratified one:
#: `triage/handoff.py::_start`'s value.
RECORD_LOCK_TIMEOUT = "250ms"
#: §7d row 6 from its one copy (the evaluator's seed table): more than P/Q of
#: the approved audience, or more than ABSOLUTE members, in either direction.
_P, _Q, _ABSOLUTE = _SEEDS["D048-row6"]


class _Unobservable(Exception):
    """A notice this beat cannot lawfully compare; `code` names why."""

    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


def exceeds_guard(*, changed: int, baseline: int) -> bool:
    """Row 6 in integers, strict: equality never parks. With nobody
    approved (baseline 0), any change parks."""
    if (type(changed) is not int or type(baseline) is not int
            or changed < 0 or baseline < 0):
        raise ValueError(
            "changed and baseline must be non-negative integers"
        )
    return changed * _Q > baseline * _P or changed > _ABSOLUTE


def _digest(approval_id: str, added: list, dropped: list) -> bytes:
    return hashlib.sha256(json.dumps([approval_id, added, dropped],
                                     separators=(",", ":")).encode()).digest()


def _read_approved_baseline(cur, *, context, approval_id: str, snapshot_id: str,
                            seeds: list, criteria: str) -> dict:
    """B, on the candidate's own cursor and snapshot: the context-pinned
    snapshot re-read, its bindings compared with the preflight's, the
    signed-count belt kept. `_signed_audience` is looked up at call time.
    Any refusal here reaches the observer only as
    `candidate:approved-baseline-unavailable`."""
    if (context["approval_id"], context["signed_snapshot_id"]) != (
            approval_id, snapshot_id):
        raise ValueError("binding moved")
    cur.execute(
        "SELECT seeds, criteria_version, inclusion_traces "
        "FROM spine.impact_snapshots WHERE tenant_id = %s AND card_id = %s "
        "AND snapshot_id = %s AND NOT harm_correction",
        (context["tenant_id"], context["card_id"], snapshot_id))
    row = cur.fetchone()
    if row is None or row[0] != seeds or row[1] != criteria:
        raise ValueError("binding moved")
    traces = row[2]
    signed, members, withdrawn = _signed_audience(
        cur, tenant_id=context["tenant_id"], traces=traces)
    if len(signed) != len(traces):
        raise ValueError("signed-count belt")
    return {"approval_id": approval_id, "signed_snapshot_id": snapshot_id,
            "signed": tuple(sorted(signed)), "members": tuple(sorted(members)),
            "withdrawn": tuple(sorted(withdrawn))}


def _is_non_autocommit_idle(conn) -> bool:
    """True iff `conn` is an open, non-broken, strictly IDLE connection with
    `autocommit=False`, so bare read/preflight blocks wrap in a read-only
    `conn.transaction()` and never leak dirty `INTRANS` (#3231, P1-5, #3509)."""
    closed = getattr(conn, "closed", False)
    broken = getattr(conn, "broken", False)
    if (type(closed) is not bool and type(closed) is not int) or bool(closed):
        return False
    if (type(broken) is not bool and type(broken) is not int) or bool(broken):
        return False
    if getattr(conn, "autocommit", None) is not False:
        return False
    info = getattr(conn, "info", None)
    if info is None:
        return False
    status = getattr(info, "transaction_status", None)
    if _PgTransactionStatus is not None and _PG_TX_IDLE is not None:
        return type(status) is _PgTransactionStatus and status is _PG_TX_IDLE
    return type(status) is int and status == 0


def observe_standing_notices(conn, *, tenant_id: str, now) -> dict:
    """One pass over every standing notice, each isolated from the others.
    Returns counts and notice ids, never people — `{observed, recorded,
    parked, unobservable: [{notice_id, code}], errors: [{notice_id,
    error}]}` — or `{"enclosed": "not_fictional"}` on a campus that is not
    fictional, where nothing further is read."""
    def _list_standing():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            canon_tid = require_canonical_uuid(tenant_id, field="tenant_id")
            cur.execute("SELECT synthetic FROM spine.tenants WHERE tenant_id = %s",
                        (canon_tid,))
            row = cur.fetchone()
            if row is None or row[0] is not True:
                return canon_tid, None
            # ponytail: every standing notice, every beat; a per-beat bound with a
            # reported backlog when a campus carries hundreds (the plan's D-8).
            cur.execute(
                "SELECT notice_id FROM spine.notices WHERE tenant_id = %s "
                "AND state = 'notice_active' AND NOT harm_correction "
                "ORDER BY created_at, notice_id", (canon_tid,))
            return canon_tid, [str(n) for (n,) in cur.fetchall()]

    if _is_non_autocommit_idle(conn):
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute("SET TRANSACTION READ ONLY")
            tenant_id, notices = _list_standing()
    else:
        tenant_id, notices = _list_standing()
    if notices is None:
        return {"enclosed": "not_fictional"}
    out = {"observed": len(notices), "recorded": 0, "parked": 0,
           "unobservable": [], "errors": []}
    for notice_id in notices:
        try:
            result = _observe(conn, tenant_id=tenant_id, notice_id=notice_id,
                              now=now)
        except _Unobservable as refused:
            out["unobservable"].append({"notice_id": notice_id,
                                        "code": refused.code})
        except Exception as exc:  # noqa: BLE001 — one notice, never the pass
            # A lock timeout or a deadlock rolled the record step back whole;
            # the next beat retries. The TYPE only: no sentence can carry a
            # person out of here.
            out["errors"].append({"notice_id": notice_id,
                                  "error": type(exc).__name__})
        else:
            out["recorded"] += result != "unchanged"
            out["parked"] += result == "parked"
    return out


def _observe(conn, *, tenant_id: str, notice_id: str, now) -> str:
    """Compare one standing notice; record what changed. Returns
    `unchanged`, `within_guard` or `parked`; raises `_Unobservable`."""
    def _preflight():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            canon_tid = require_canonical_uuid(tenant_id, field="tenant_id")
            canon_nid = require_canonical_uuid(notice_id, field="notice_id")
            cur.execute(
                "SELECT n.card_id, n.approval_id, s.snapshot_id, s.seeds, "
                "s.criteria_version FROM spine.notices n "
                "JOIN spine.approvals a ON a.tenant_id = n.tenant_id "
                "AND a.approval_id = n.approval_id AND a.card_id = n.card_id "
                "JOIN spine.impact_snapshots s ON s.tenant_id = n.tenant_id "
                "AND s.card_id = n.card_id "
                "AND s.snapshot_id = (a.artifact->>'snapshot_id')::uuid "
                "AND NOT s.harm_correction "
                "WHERE n.tenant_id = %s AND n.notice_id = %s "
                "AND n.state = 'notice_active' AND NOT n.harm_correction",
                (canon_tid, canon_nid))
            row = cur.fetchone()
            if row is None:
                raise _Unobservable("no_row")
            cid, appr_id, snap_id, s_seeds, crit = row
            cid, appr_id = str(cid), str(appr_id)
            if s_seeds is None:
                raise _Unobservable("seeds_unrecorded")
            if crit != CRITERIA_VERSION:
                raise _Unobservable("criteria_changed")
            # §5.5's anti-locating guard BEFORE any membership read, for B as for C.
            try:
                assert_active_card(cur, canon_tid, cid)
            except ValueError:
                raise _Unobservable("inactive_card") from None
            return canon_tid, canon_nid, cid, appr_id, snap_id, s_seeds, crit

    if _is_non_autocommit_idle(conn):
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute("SET TRANSACTION READ ONLY")
            (
                tenant_id, notice_id, card_id, approval_id,
                snapshot_id, seeds, criteria,
            ) = _preflight()
    else:
        (
            tenant_id, notice_id, card_id, approval_id,
            snapshot_id, seeds, criteria,
        ) = _preflight()
    reader = partial(_read_approved_baseline, approval_id=approval_id,
                     snapshot_id=str(snapshot_id), seeds=list(seeds),
                     criteria=criteria)
    try:
        candidate = acquire_candidate(
            conn, tenant_id=tenant_id, card_id=card_id, notice_id=notice_id,
            seeds=list(seeds), window_start=now - IMPACT_WINDOW[0],
            window_end=now + IMPACT_WINDOW[1], evaluation_at=now,
            depth_bound=DEPTH_BOUND, freshness_threshold=FRESHNESS_THRESHOLD,
            approved_baseline_reader=reader)
    except CandidateUnavailable as exc:
        raise _Unobservable(f"candidate:{exc.code}") from None
    context = candidate["context"]
    if (context["approval_id"], context["signed_snapshot_id"]) != (
            approval_id, str(snapshot_id)):
        raise _Unobservable("moved")
    # B and C from ONE snapshot (RA1-F1): no separate pre-candidate B read.
    approved = set(candidate["approved_baseline"]["members"])
    observed = {person["member_ref"] for person in candidate["people"]}
    added, dropped = sorted(observed - approved), sorted(approved - observed)
    owed = len(approved)
    parked = (exceeds_guard(changed=len(added), baseline=owed)
              or exceeds_guard(changed=len(dropped), baseline=owed))
    digest = _digest(approval_id, added, dropped)

    # THE RECORD: one short transaction, card then notice (the parent-first
    # order of every notice writer), then the task, the digest and the seal.
    with conn.transaction(), conn.cursor() as cur:
        # It YIELDS rather than holds a named human: the human's resolve takes
        # the task row then the card, this takes the card then the task, and
        # PostgreSQL's deadlock check would refuse whichever it picked.
        cur.execute("SELECT set_config('lock_timeout', %s, true)",
                    (RECORD_LOCK_TIMEOUT,))
        try:
            locked = lock_notice_parent(cur, tenant_id=tenant_id,
                                        notice_id=notice_id)
        except LookupError:
            raise _Unobservable("moved") from None
        if (locked.state != "notice_active" or locked.harm_correction
                or locked.card_id != card_id
                or str(locked.approval_id) != approval_id):
            raise _Unobservable("moved")
        cur.execute("SELECT living_delta_digest, living_delta_parked "
                    "FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                    (tenant_id, notice_id))
        stored, handled = cur.fetchone()
        # THE TRANSITION TABLE (RA1-F2; the cure plan's seven rows).
        if stored is None and handled is not None:
            raise _Unobservable("living_delta_state_invalid")
        if stored is None:
            if not added and not dropped:
                return "unchanged"
        elif bytes(stored) == digest:
            if handled is None:
                raise _Unobservable("legacy_digest_state_unavailable")
            if handled or not parked:
                return "unchanged"
            # same identity, not yet parked, now over the guard: one upgrade
        cur.execute(
            "UPDATE spine.notices SET living_delta_digest = %s, "
            "living_delta_parked = %s "
            "WHERE tenant_id = %s AND notice_id = %s "
            "AND state = 'notice_active' AND approval_id = %s",
            (digest, parked, tenant_id, notice_id, approval_id))
        if cur.rowcount != 1:
            raise _Unobservable("moved")
        classification = "parked" if parked else "within_guard"
        task_id = (open_task(cur, tenant_id=tenant_id, card_id=card_id,
                             kind=PARK_KIND) if parked else None)
        cur.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s,%s,'impact.reassessed',%s)",
            (tenant_id, card_id, json.dumps({
                "notice_id": notice_id, "approval_id": approval_id,
                "classification": classification,
                "delta": {"added": len(added), "dropped": len(dropped)},
                "approved_count": owed, "observed_count": len(observed),
                "cause": (f"observed, not applied: added {len(added)}, "
                          f"dropped {len(dropped)}, against {owed} approved "
                          f"and still owed; guard: more than {_P}/{_Q} or "
                          f"more than {_ABSOLUTE} in either direction "
                          "(GROUNDWORK §7d row 6)"),
                "task_id": task_id, "_actor": ACTOR})))
    return classification
