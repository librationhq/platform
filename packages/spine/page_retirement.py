"""A PAGE RETIRES WHEN A NAMED HUMAN CLOSES ITS WORK (#1066; DD-011, DD-020).
A leaf (nothing from the page lane): the one open-page predicate every reader
takes, and the retirement. The schema guards the rest."""
from __future__ import annotations

from packages.spine.reasons import has_visible_character
from packages.spine.tenancy import assert_session_tenant

#: Each page subject kind and the one act that closes it (the pairing CHECK).
ACTS = {
    "restore_reach_high_need": "restore_reach.resolved",
    "escalation_task": "escalation.stale_resolved",
    "appeal_unanswered": "appeal.answered",
    "record_request_unanswered": "record_request.answered",
    "record_request_flood": "record_request.flood_closed",
    "fold_quarantine": "quarantine.readmitted",
    "emergency_handoff": "emergency_handoff.human_confirmed",
}


def open_page(alias: str = "p") -> str:
    """The open-page predicate, for a `spine.pages` row named `alias`."""
    return f"{alias}.acked_at IS NULL AND {alias}.retired_at IS NULL"


def retire_for_subject(cur, *, tenant_id: str, subject_kind: str,
                       subject_ids: list[str], act: str,
                       by: str) -> list[str]:
    """Retire every OPEN page of `subject_kind` on these subjects in `by`'s
    name, in the caller's transaction (under the subject's lock). Returns the
    retired page ids. The guard stamps `retired_at` and checks the grounds."""
    if ACTS.get(subject_kind) != act:
        raise ValueError(f"{act!r} does not close a {subject_kind!r} page")
    if not has_visible_character(by):
        raise ValueError("a page is retired in a named human's name")
    assert_session_tenant(cur, tenant_id)
    cur.execute(
        "UPDATE spine.pages p SET retired_by = %s, retired_act = %s "
        "WHERE p.tenant_id = %s AND p.subject_kind = %s "
        "  AND p.subject_id = ANY(%s::uuid[]) AND " + open_page("p") + " "
        "RETURNING p.page_id",
        (by, act, tenant_id, subject_kind, list(subject_ids)))
    return [str(page_id) for (page_id,) in cur.fetchall()]
