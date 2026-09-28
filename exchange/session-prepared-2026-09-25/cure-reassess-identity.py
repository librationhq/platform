*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import hashlib,subprocess,json
w=Path('~/.codex/worktrees/records-part14/Libration AI Platform');p=w/'packages/spine/notify/reassess.py'
a=p.read_text();assert hashlib.sha256(p.read_bytes()).hexdigest()=='d8eba844439a0f892d25b521e782ac5bf188fbc2a2ae78233c6e7c6d6e0e533d'
assert subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip().startswith('18917ea8')
day=datetime.now(ZoneInfo('Asia/Kolkata')).date().isoformat()
note=f'''**{day} — PR-66, correction to the historical count ceiling above.**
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

'''
a=a.replace('**NOT BUILT (named, G-21-gated):**',note+'**NOT BUILT (named, G-21-gated):**',1)
a=a.replace('from datetime import datetime','from datetime import datetime\nfrom uuid import UUID\n\nfrom packages.spine.criteria.people import assert_active_card',1)
helpers='''
def _approved_people(cur, *, tenant_id: str, traces, count) -> set[str]:
    """Recover complete historical identities inside the caller's card context.

    Every trace is one person, every reason must resolve exactly once across
    both source tables. Source-row cardinality survives even a same-person UUID
    collision. Supersession/revocation changes today's set, not whom an earlier
    approval named. Failure text intentionally contains no person or reason ID.
    """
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
                normalized.append(str(UUID(ref)))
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
        if ref not in resolved or type(member) is not str or not member.strip():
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
    count = assessed.get("recipient_count")
    people = getattr(assessed.get("audience"), "people", None)
    if (type(count) is not int or count < 0 or type(people) not in (tuple, list)
            or len(people) != count):
        raise ValueError(refusal)
    members = [getattr(person, "member_ref", None) for person in people]
    if any(type(member) is not str or not member.strip() for member in members):
        raise ValueError(refusal)
    identities = set(members)
    if len(identities) != count:
        raise ValueError(refusal)
    return identities

'''
a=a.replace('\ndef reassess_notice(', '\n'+helpers+'\ndef reassess_notice(',1)
start=a.index('        cur.execute(\n            "SELECT n.state, n.approval_id, s.criteria_version, "')
end=a.index('    if state == "notice_active":',start)
a=a[:start]+'''        cur.execute(
            "SELECT n.state, n.approval_id, a.card_id, a.artifact "
            "FROM spine.notices n LEFT JOIN spine.approvals a "
            "ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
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
        state, baseline_approval, approval_card, artifact = row
        refusal = "approved baseline binding is unavailable or inconsistent"
        if (str(approval_card) != str(card_id) or type(artifact) is not dict
                or type(artifact.get("snapshot_id")) is not str):
            raise ValueError(refusal)
        try:
            snapshot_id = str(UUID(artifact["snapshot_id"]))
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
''' +a[end:]
start=a.index('    delta = new_count - previous_count')
end=a.index('\n    with conn.transaction():',start)
a=a[:start]+'''
    if criteria_version != approved_criteria:
        # Binding is required; identity evidence and delta arithmetic are not.
        classification = "invalidated"
        cause = (f"criteria changed {approved_criteria!r} → "
                 f"{criteria_version!r}")
    else:
        with conn.cursor() as cur:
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
''' +a[end:]
compile(a,str(p),'exec');p.write_text(a)
print(json.dumps({'at':datetime.now(ZoneInfo('Asia/Kolkata')).isoformat(),'source_bytes':p.stat().st_size,'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest()}))
