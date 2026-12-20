"""Q-19, RULED — the SECOND assessment ("it depends on what changed").

`reassess_notice` is the lawful second look at a card whose notice a named
human already APPROVED. It re-runs §5.5 (the SAME `_assess` core the first
look used — never a second copy), seals a fresh snapshot, stages the
ratified `impact.reassessed` literal so the second look is IN the record
whatever it concluded, and then does what the founder ruled:

  (a) a CRITERIA change → **INVALIDATES**: the notice returns to
      `pending_approval` under a compare-and-swap (the `route/apply`
      lesson: on an autocommit connection a read-then-write races), the
      stale `approval_id` is cleared, and the dispatch fence
      (`current_epoch`: `state != 'approved'` → EpochStale) refuses the
      old authorization from that moment. A domain event the approver
      must re-see — never a silent rewrite. (The ruling's CONTENT half is
      NOT discharged here or anywhere: the snapshot digest binds
      MEMBERSHIP evidence only — `compose.py`'s own header names content
      as the missing piece its hash can never break. It stays named,
      not claimed.)
  (b) a WITHIN-BAND, growth-only membership delta under UNCHANGED
      criteria → **RIDES** the standing approval (§5.6/B-5, §7d row 7:
      within +10% OR +20 members): recorded as an UNRATIFIED
      `impact_deltas` row — `kind='reassessed'`, `direction='addition'` —
      per 0007's own constraint law: *only rule-computed additions ride
      the standing approval unratified* (`kind='expanded'` is an
      operator-RATIFIED beyond-the-rules claim, not this).
  (c) OUT-OF-BAND growth — or ANY shrink, which 0007 forbids riding
      unratified — → **RE-TOUCHES** the approver: the same CAS back to
      `pending_approval`, a fresh gate.

**THE DELTA IS COUNT-BASED (ceiling, named — and NOT conservative under
churn, Q-19 door F4):** classification compares sealed recipient COUNTS,
so replacements netting within band ride as "addition" — 3-for-3 churn
records `+0 within band` while three removals really happened; only a NET
shrink re-touches. The truth stays recoverable from the sealed snapshots,
and today's fence refuses every post-reassess send anyway (F1), so nobody
unseen is reachable — but any future band-aware fence MUST NOT trust
these rows without the set-diff upgrade (over the sealed people lists);
that trust would be a P0.

**2026-09-28 — PR-66, correction to the historical count ceiling above.**
For unchanged criteria this function now recovers the exact approved people
from the immutable approval's bound snapshot references, including superseded
memberships and revoked declarations. Missing, ambiguous or inconsistent
identity evidence refuses; it is never guessed from a count. ANY approved
person absent from the actual fresh assessment re-touches, including equal-count
and net-positive swaps. Only additions-only changes reach the unchanged band.
Criteria changes still invalidate before identity interpretation. The fresh
assessment seals independently before a later identity refusal; this is not a
whole-call rollback. Existing send fences and the rides branch's separate
concurrency ceiling are unchanged; no band-aware sending or full B-5 is claimed.

**PR-67 — recording-order correction to the PR-66 limit above.**
Every branch now holds the existing parent-first notice lock and revalidates
its exact original approval through recording. Replacement/withdrawal before
that lock refuses a stale rides claim; a later ending waits for the earlier
record. Assessment stays outside this short lock. This does not add parent
base/protect predicates, deduplicate repeated rides, alter the send fence or
claim arbitrary isolation/lock-order guarantees. Caller-owned transactions
still control the durability of nested assessment and recording work.

**NOT BUILT (named, G-21-gated):** the `notice_active` → `corrected`
REVISION branch. Nothing can reach `notice_active` until delivery exists,
so building it now would be dead code no witness can reach through real
producers; this function REFUSES that state by name and the branch lands
with G-21.

**AND A CONFESSION IS NOT REASSESSABLE AT ALL (0086's lineage; the C1b
cure-3 door's F1) — APPENDED, because this file's law grew one lineage
after it was written.** `notify/confession.py` has said in words since
C1b that *"a confession notice must never be fed to `reassess.py`"* and
said in the same bullet that *"no caller does it and no guard stops it"*.
A door then drove the whole path: an approved confession fed here
re-runs the §5.5 GRAPH WALK over CURRENT memberships and diffs that
answer against a HUMAN's NAMING of who was harmed — two different acts'
audiences, so the delta is meaningless in either direction. On `retouch`
or `invalidated` the CAS below moves the notice out of `approved` and
clears `approval_id` under the MACHINE actor this module stages
(`system_job` / `notify.reassess`) — an edge NO statespec Action carries
— and the re-approval that follows binds the newest of the CONFESSION
lineage, which is a SIBLING confession's snapshot. The record then says
a named human confessed to a set of people they never named. So the
FIRST thing this function does is refuse that class by name; the law was
already written, and this is where it became a guard.
"""
from __future__ import annotations

import hmac
import json
from datetime import datetime
from unittest.mock import Base as _MockBase
from uuid import UUID

try:
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
except ImportError:  # pragma: no cover — stdlib-only zero-DB test runs
    _PgTransactionStatus = None

from packages.spine.criteria.people import assert_active_card

from packages.spine.notify.draft import CRITERIA_VERSION, _assess
from packages.spine.notify.lifecycle import complete_protect
from packages.spine.notify.locking import lock_notice_parent
from packages.spine.notify.token import snapshot_commitment
from packages.spine.reasons import has_visible_character, require_canonical_uuid
from packages.spine.tenancy import assert_session_tenant


_UNSET = object()
_TYPE_DIR = type.__dir__
_EXC_TB_GET = BaseException.__traceback__.__get__


def _safe_type_name(t: type) -> str:
    """Return a bounded ASCII-identifier type name, failing safe to `'<type>'`
    on metaclass `@property __name__` exceptions, non-str/oversized names,
    ANSI/control/whitespace characters, or PII-shaped names."""
    try:
        name = t.__name__
    except Exception:
        return "<type>"
    if (
        type(name) is str
        and 0 < len(name) <= 64
        and name.isascii()
        and name.isidentifier()
    ):
        return name
    return "<type>"


def _is_mock(value) -> bool:
    return issubclass(type(value), _MockBase)


def _flag_is_bad(value, *, allow_mock: bool = False) -> bool:
    """Fail-closed check for psycopg `closed`/`broken` flags."""
    t = type(value)
    if allow_mock and issubclass(t, _MockBase):
        return False
    if t is bool:
        return value
    if t is int:
        return value != 0
    return True


def _read_closed(obj, *, message: str):
    try:
        return obj.closed
    except AttributeError as exc:
        tb = _EXC_TB_GET(exc)
        type_dir = _TYPE_DIR(type(obj))
        if (
            tb is None
            or tb.tb_next is not None
            or "closed" in type_dir
            or "__getattr__" in type_dir
        ):
            raise RuntimeError(message) from None
        return _UNSET
    except Exception:
        raise RuntimeError(message) from None


def _read_broken(conn, *, message: str):
    try:
        return conn.broken
    except AttributeError as exc:
        tb = _EXC_TB_GET(exc)
        type_dir = _TYPE_DIR(type(conn))
        if (
            tb is None
            or tb.tb_next is not None
            or "broken" in type_dir
            or "__getattr__" in type_dir
        ):
            raise RuntimeError(message) from None
        return _UNSET
    except Exception:
        raise RuntimeError(message) from None


def _read_connection(cur, *, message: str):
    try:
        return cur.connection
    except AttributeError as exc:
        tb = _EXC_TB_GET(exc)
        type_dir = _TYPE_DIR(type(cur))
        if (
            tb is None
            or tb.tb_next is not None
            or "connection" in type_dir
            or "__getattr__" in type_dir
        ):
            raise RuntimeError(message) from None
        return _UNSET
    except Exception:
        raise RuntimeError(message) from None


def _read_autocommit(conn, *, message: str):
    try:
        return conn.autocommit
    except AttributeError as exc:
        tb = _EXC_TB_GET(exc)
        type_dir = _TYPE_DIR(type(conn))
        if (
            tb is None
            or tb.tb_next is not None
            or "autocommit" in type_dir
            or "__getattr__" in type_dir
        ):
            raise RuntimeError(message) from None
        return _UNSET
    except Exception:
        raise RuntimeError(message) from None


def _read_info(conn, *, message: str):
    try:
        return conn.info
    except AttributeError as exc:
        tb = _EXC_TB_GET(exc)
        type_dir = _TYPE_DIR(type(conn))
        if (
            tb is None
            or tb.tb_next is not None
            or "info" in type_dir
            or "__getattr__" in type_dir
        ):
            raise RuntimeError(message) from None
        return _UNSET
    except Exception:
        raise RuntimeError(message) from None


def _read_tx_status(info, *, message: str):
    try:
        return info.transaction_status
    except AttributeError as exc:
        tb = _EXC_TB_GET(exc)
        type_dir = _TYPE_DIR(type(info))
        if (
            tb is None
            or tb.tb_next is not None
            or "transaction_status" in type_dir
            or "__getattr__" in type_dir
        ):
            raise RuntimeError(message) from None
        return _UNSET
    except Exception:
        raise RuntimeError(message) from None


def _exact_tx_status(value):
    """Return the matching `TransactionStatus` member by identity, or `None`."""
    if _PgTransactionStatus is None:
        return None
    for member in _PgTransactionStatus:
        if value is member:
            return member
    return None


def _require_conn_healthy(conn, *, op: str) -> None:
    """Fail closed with `RuntimeError` when `conn` is closed, broken, detached,
    or in a failed/active/unknown transaction state (#3634, #3637, #3708)."""
    if conn is None:
        raise RuntimeError(f"{op} refused: connection is closed or broken")
    conn_is_mock = _is_mock(conn)
    conn_closed = _read_closed(
        conn, message=f"{op} refused: connection is closed or broken"
    )
    conn_broken = _read_broken(
        conn, message=f"{op} refused: connection is closed or broken"
    )
    if (
        conn_closed is not _UNSET
        and _flag_is_bad(conn_closed, allow_mock=conn_is_mock)
    ) or (
        conn_broken is not _UNSET
        and _flag_is_bad(conn_broken, allow_mock=conn_is_mock)
    ):
        raise RuntimeError(f"{op} refused: connection is closed or broken")
    autocommit = _read_autocommit(
        conn, message=f"{op} refused: connection autocommit state is invalid"
    )
    if (
        autocommit is not _UNSET
        and not (conn_is_mock and _is_mock(autocommit))
        and type(autocommit) is not bool
    ):
        raise RuntimeError(
            f"{op} refused: connection autocommit state is invalid"
        )
    info = _read_info(conn, message=f"{op} refused: connection info is unavailable")
    if info is _UNSET and autocommit is _UNSET:
        return
    if info is _UNSET or info is None:
        raise RuntimeError(f"{op} refused: connection info is unavailable")
    tx_status = _read_tx_status(
        info, message=f"{op} refused: connection transaction_status is invalid"
    )
    if conn_is_mock and _is_mock(info) and _is_mock(tx_status):
        return
    if _PgTransactionStatus is None:
        return
    if tx_status is _UNSET:
        raise RuntimeError(
            f"{op} refused: connection transaction_status is invalid"
        )
    status = _exact_tx_status(tx_status)
    if status is None:
        raise RuntimeError(
            f"{op} refused: connection transaction_status is invalid "
            f"({_safe_type_name(type(tx_status))})"
        )
    if (
        status is not _PgTransactionStatus.IDLE
        and status is not _PgTransactionStatus.INTRANS
    ):
        raise RuntimeError(
            f"{op} refused: connection transaction_status is "
            f"{status.name} (expected IDLE or INTRANS)"
        )


def _require_cursor_healthy(cur, *, op: str) -> None:
    """Fail closed with `RuntimeError` when `cur` is closed or attached to an
    unhealthy connection (#3634, #3637, #3708)."""
    if cur is None:
        raise RuntimeError(f"{op} refused: cursor is closed")
    cur_is_mock = _is_mock(cur)
    cur_closed = _read_closed(cur, message=f"{op} refused: cursor is closed")
    if cur_closed is not _UNSET and _flag_is_bad(
        cur_closed, allow_mock=cur_is_mock
    ):
        raise RuntimeError(f"{op} refused: cursor is closed")
    conn = _read_connection(
        cur, message=f"{op} refused: cursor connection is unavailable"
    )
    if conn is _UNSET:
        return
    if not cur_is_mock and _is_mock(conn):
        raise RuntimeError(f"{op} refused: cursor connection is invalid")
    _require_conn_healthy(conn, op=op)


def _approved_people(cur, *, tenant_id: str, traces, count) -> set[str]:
    """Recover complete historical identities inside the caller's card context.

    Every trace is one person, every reason must resolve exactly once across
    both source tables. Source-row cardinality survives even a same-person UUID
    collision. Supersession/revocation changes today's set, not whom an earlier
    approval named. Failure text intentionally contains no person or reason ID.
    """
    _require_cursor_healthy(cur, op="_approved_people")
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    assert_session_tenant(cur, tenant_id)
    refusal = "approved audience identity evidence is unavailable or inconsistent"
    if (type(count) is not int or count < 0 or type(traces) is not list
            or len(traces) != count):
        raise ValueError(refusal)
    reasons = []
    for trace in traces:
        if type(trace) is not dict:
            raise ValueError(refusal)
        refs, size = trace.get("reason_refs"), trace.get("reason_count")
        if (type(refs) is not list or not refs or type(size) is not int
                or size != len(refs)):
            raise ValueError(refusal)
        normalized = []
        for ref in refs:
            if type(ref) is not str:
                raise ValueError(refusal)
            try:
                normalized.append(require_canonical_uuid(ref, field="reason_ref"))
            except ValueError:
                raise ValueError(refusal) from None
        reasons.append(normalized)
    if not reasons:  # Only the explicitly known-empty count/trace pair.
        return set()
    refs = sorted({ref for trace in reasons for ref in trace})
    cur.execute(
        "SELECT membership_id::text, member_ref FROM spine.memberships "
        "WHERE tenant_id = %s AND membership_id = ANY(%s::uuid[]) UNION ALL "
        "SELECT dep_id::text, member_ref FROM spine.declared_dependencies "
        "WHERE tenant_id = %s AND dep_id = ANY(%s::uuid[])",
        (tenant_id, refs, tenant_id, refs))
    resolved = {ref: [] for ref in refs}
    for ref, member in cur.fetchall():
        if ref not in resolved or type(member) is not str or not has_visible_character(member):
            raise ValueError(refusal)
        resolved[ref].append(member)
    if any(len(members) != 1 for members in resolved.values()):
        raise ValueError(refusal)
    people = set()
    for trace in reasons:
        members = {resolved[ref][0] for ref in trace}
        if len(members) != 1:
            raise ValueError(refusal)
        people.update(members)
    if len(people) != count:
        raise ValueError(refusal)
    return people


def _candidate_people(assessed) -> set[str]:
    """Use only the actual independently sealed assessment's deduped people."""
    refusal = "candidate audience identity evidence is unavailable or inconsistent"
    if type(assessed) is not dict:
        raise ValueError(refusal)
    count = assessed.get("recipient_count")
    people = getattr(assessed.get("audience"), "people", None)
    if (type(count) is not int or count < 0
            or (type(people) is not tuple and type(people) is not list)
            or len(people) != count):
        raise ValueError(refusal)
    members = [getattr(person, "member_ref", None) for person in people]
    if any(type(member) is not str or not has_visible_character(member) for member in members):
        raise ValueError(refusal)
    identities = set(members)
    if len(identities) != count:
        raise ValueError(refusal)
    return identities


def reassess_notice(conn, *, tenant_id: str, card_id: str, notice_id: str,
                    entities: list[str], now: datetime,
                    criteria_version: str = CRITERIA_VERSION) -> dict:
    """The ruled second assessment. Returns `{classification, snapshot_id,
    recipient_count, previous_count}` where classification ∈
    `rides | retouch | invalidated`."""
    _require_conn_healthy(conn, op="reassess_notice")
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with conn.cursor() as cur:
        _require_cursor_healthy(cur, op="reassess_notice")
        assert_session_tenant(cur, tenant_id)
        card_id = require_canonical_uuid(card_id, field="card_id")
        notice_id = require_canonical_uuid(notice_id, field="notice_id")
        if type(criteria_version) is not str:
            raise ValueError(
                "criteria_version must be an exact plain-text string")
        # the notice↔card BINDING is verified, not trusted (door F5: a
        # caller pairing card X with card Y's notice CAS'd Y's notice and
        # recorded the event on X).
        cur.execute("SELECT card_id, harm_correction, audience_idx FROM spine.notices "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (tenant_id, notice_id))
        bound = cur.fetchone()
        if bound is None:
            raise ValueError(f"no notice {notice_id!r} in this tenant")
        if str(bound[0]) != str(card_id):
            raise ValueError(
                f"notice {notice_id!r} belongs to card {bound[0]!r}, not "
                f"{card_id!r} — refusing a cross-card reassessment")
        if bound[1]:
            # THE LINEAGE REFUSAL (see the header's own chapter). It reads
            # off the SAME row the binding check just read — one statement,
            # both facts — and it lands BEFORE `_assess` runs, so a
            # confession's "second look" computes nothing, seals nothing
            # and stages nothing. A refusal after the graph walk would
            # leave a sealed ordinary snapshot on the card as the record of
            # a computation that should never have been made.
            raise ValueError(
                f"notice {notice_id!r} is a CONFESSION (harm_correction), "
                "and a confession is not reassessable: its audience is the "
                "people a named human NAMED as harmed, sealed at mint "
                "against the guidance that harmed them. Re-running the "
                "§5.5 graph walk against today's memberships answers a "
                "DIFFERENT question — 'who is affected now?' — so the "
                "delta would diff a graph answer against a human's naming, "
                "and a re-touch would strip the confession's approval "
                "under a machine actor and re-bind it to whichever "
                "confession sealed last. `notify/confession.py` states "
                "this law in its own docstring; this is where it is "
                "enforced. A confession that needs a different audience is "
                "a NEW confession through C1a + C1b. A wrong APPROVED "
                "confession currently has NO exit at all short of "
                "dispatch: this refusal closes the machine exit by law, "
                "and no human act moves any notice out of 'approved' "
                "today (withdraw/reject/resolve/expire all refuse that "
                "state) — whether a named human may withdraw one is the "
                "founder's open fork, recorded in fix_plan, not a remedy "
                "this guard may promise")
        cur.execute(
            "SELECT n.state, n.approval_id, a.card_id, a.artifact, a.snapshot_digest "
            "FROM spine.notices n LEFT JOIN spine.approvals a "
            "ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
            "AND a.snapshot_digest IS NOT NULL "
            "AND NOT (COALESCE(a.artifact, '{}'::jsonb) ? 'ride_back') "
            "WHERE n.tenant_id = %s AND n.notice_id = %s",
            (tenant_id, notice_id))
        row = cur.fetchone()
        if row is None or row[1] is None:
            # No current ceremony: do not substitute a newest snapshot.
            state = row[0] if row is not None else "unavailable"
            raise ValueError(
                f"notice {notice_id!r} is {state!r} with no approved baseline — "
                "reassessment diffs against an APPROVAL; run assess_and_draft "
                "for a first look")
        state, baseline_approval, approval_card, artifact, approval_digest = row
        refusal = "approved baseline binding is unavailable or inconsistent"
        if (approval_card is None
                or str(approval_card) != str(card_id)
                or type(artifact) is not dict
                or "ride_back" in artifact
                or type(artifact.get("snapshot_id")) is not str
                or (type(approval_digest) is not bytes
                    and type(approval_digest) is not memoryview)):
            raise ValueError(refusal)
        expected_digest = bytes(approval_digest)
        if not expected_digest:
            raise ValueError(refusal)
        try:
            snapshot_id = require_canonical_uuid(
                artifact["snapshot_id"], field="snapshot_id")
        except ValueError:
            raise ValueError(refusal) from None
        # Snapshot ID is validated before SQL casts, and both bindings are
        # explicit. The current approval's immutable artifact is the basis.
        cur.execute(
            "SELECT criteria_version, recipient_count, inclusion_traces, "
            "card_id, harm_correction FROM spine.impact_snapshots "
            "WHERE tenant_id = %s AND snapshot_id = %s",
            (tenant_id, snapshot_id))
        snapshot = cur.fetchone()
        if snapshot is None or str(snapshot[3]) != str(card_id) or snapshot[4]:
            raise ValueError(refusal)
        approved_criteria, previous_count, approved_traces = snapshot[:3]
        if (type(approved_criteria) is not str
                or type(previous_count) is not int
                or previous_count < 0):
            raise ValueError(refusal)
    try:
        actual_digest = snapshot_commitment(
            conn, tenant_id=tenant_id, snapshot_id=snapshot_id)
    except ValueError:
        raise ValueError(refusal) from None
    if (type(actual_digest) is not bytes
            or not hmac.compare_digest(actual_digest, expected_digest)):
        raise ValueError(refusal)
    if state == "notice_active":
        raise ValueError(
            "the notice is ACTIVE: its second look is the corrected-REVISION "
            "branch (a new revision with a fresh gate, never a silent "
            "rewrite), which lands with delivery (G-21) — nothing can reach "
            "notice_active until then")
    if state != "approved":
        raise ValueError(
            f"notice {notice_id!r} is {state!r} — only a standing APPROVED "
            "notice is reassessed; a terminal or in-dispatch notice is not "
            "this function's to move")

    # §5.5 again, the same core as the first look; the fresh snapshot and
    # its `impact.assessed` seal are the record of the second computation.
    assessed = _assess(conn, tenant_id=tenant_id, card_id=card_id,
                       entities=entities, now=now,
                       criteria_version=criteria_version)
    _require_conn_healthy(conn, op="reassess_notice")
    candidate_refusal = (
        "candidate audience identity evidence is unavailable or inconsistent"
    )
    if type(assessed) is not dict:
        raise ValueError(candidate_refusal)
    new_count = assessed.get("recipient_count")
    raw_new_snapshot_id = assessed.get("snapshot_id")
    if (type(new_count) is not int or new_count < 0
            or type(raw_new_snapshot_id) is not str):
        raise ValueError(candidate_refusal)
    try:
        new_snapshot_id = require_canonical_uuid(
            raw_new_snapshot_id, field="snapshot_id")
    except ValueError:
        raise ValueError(candidate_refusal) from None

    if criteria_version != approved_criteria:
        # Binding is required; identity evidence and delta arithmetic are not.
        classification = "invalidated"
        cause = (f"criteria changed {approved_criteria!r} → "
                 f"{criteria_version!r}")
    else:
        with conn.cursor() as cur:
            _require_cursor_healthy(cur, op="reassess_notice")
            assert_session_tenant(cur, tenant_id)
            assert_active_card(cur, tenant_id, card_id)
            approved = _approved_people(cur, tenant_id=tenant_id,
                                        traces=approved_traces, count=previous_count)
        candidate = _candidate_people(assessed)
        removed = approved - candidate
        delta = new_count - previous_count
        if removed:
            # 0007: ANY removal re-touches, including net-positive churn.
            classification = "retouch"
            cause = f"audience removed {len(removed)} (removals never ride)"
        elif delta <= max(int(previous_count * 0.10), 20):
            # Existing literal band, including its known-zero behavior.
            classification = "rides"
            cause = f"+{delta} within band (max(10%, 20) of {previous_count})"
        else:
            classification = "retouch"
            cause = f"+{delta} beyond band (max(10%, 20) of {previous_count})"

    _require_conn_healthy(conn, op="reassess_notice")
    with conn.transaction():
        with conn.cursor() as cur:
            # PR-67: every recorded result must still name its standing ceremony.
            # PR-38: assessment remains outside the parent lock. Its
            # baseline must still be this notice's current ceremony.
            try:
                locked = lock_notice_parent(cur, tenant_id=tenant_id,
                                            notice_id=notice_id)
            except LookupError as exc:
                raise ValueError(str(exc)) from exc
            if (locked.card_id != str(card_id) or locked.harm_correction
                    or locked.audience_idx != bound[2]
                    or locked.state != "approved"
                    or str(locked.approval_id) != str(baseline_approval)):
                raise ValueError(f"notice {notice_id!r} changed under this reassessment")
            if classification in ("invalidated", "retouch"):
                # THE CAS — the approval is re-seen, never silently kept.
                # the CAS pins the APPROVAL, not just the state (door
                # P3, live since F3 opened re-approval): a classification
                # diffed against approval A must not move a notice that
                # has since been re-approved as B — refuse and let the
                # caller re-diff against the approval that now stands.
                cur.execute(
                    "UPDATE spine.notices SET state = 'pending_approval', "
                    "approval_id = NULL WHERE tenant_id = %s AND "
                    "notice_id = %s AND state = 'approved' "
                    "AND approval_id = %s",
                    (tenant_id, notice_id, baseline_approval))
                if cur.rowcount != 1:
                    raise ValueError(
                        f"notice {notice_id!r} moved out of 'approved' "
                        "under this reassessment — refusing to write over "
                        "whatever moved it")
                # AND THE LAW (U11g, door 4463 A6): the notice just left
                # flight, and every act that ends a flight evaluates the
                # protect track (`_end_notice`'s law) — if it was the last
                # in flight over ended obligations, the track completes.
                # Historical order was notice then card; PR-38 holds the
                # parent before the CAS and through this nested evaluation.
                complete_protect(cur, tenant_id=tenant_id, card_id=card_id)
            else:
                # RIDES: the rule-computed addition, recorded UNRATIFIED —
                # exactly the one shape 0007 admits without a human.
                cur.execute(
                    "INSERT INTO spine.impact_deltas (tenant_id, card_id, "
                    "kind, direction, delta, cause) VALUES "
                    "(%s,%s,'reassessed','addition',%s,%s)",
                    (tenant_id, card_id,
                     json.dumps({"previous": previous_count,
                                 "current": new_count,
                                 "snapshot_id": new_snapshot_id}),
                     cause))
            # the second look is IN the record whatever it concluded.
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s,%s,'impact.reassessed',%s)",
                (tenant_id, card_id, json.dumps({
                    "notice_id": notice_id,
                    "classification": classification, "cause": cause,
                    "previous_count": previous_count,
                    "recipient_count": new_count,
                    "snapshot_id": new_snapshot_id,
                    "_actor": {"type": "system_job",
                               "ref": "notify.reassess"}})))

    return {"classification": classification,
            "snapshot_id": new_snapshot_id,
            "recipient_count": new_count, "previous_count": previous_count}
