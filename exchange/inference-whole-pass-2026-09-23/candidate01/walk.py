"""The walk orchestrators — the seams that carry a real card across the
layer boundaries §5 draws. Seam 1b (here) is the FRONT: understand →
route. Seam 1a (`notify/draft.py::assess_and_draft`) is the back. The
prospective combined entry owns their deterministic tail after model work.

**1b lives ABOVE the layers, never inside one.** `run_pipeline`
(understand) and `route_card` (route) do not know about each other; an
orchestrator that depends on both — and that neither depends on — is
where the wire belongs, so the layers stay independently true.
"""
from __future__ import annotations

import psycopg
from uuid import UUID
from packages.spine.understand import pass_basis
from packages.spine.understand.pipeline import PassBasisUnavailable, _assert_legacy_unclaimed, _card_lease, _require_persistence_entry

from appeal_security_fence import enter_security_admission

from packages.spine.notify.draft import assess_and_draft
from packages.spine.route.apply import route_card
from packages.spine.route.resolve import Assignment
from packages.spine.tenancy import (
    TenantContextError, assert_session_tenant, tenant_transaction)
from packages.spine.statespec.model import Base, CardState, actions
from packages.spine.understand.pipeline import (
    _READ_THE_GRAPH_RELEASE, run_pipeline)


def understand_route_and_draft(conn, *, tenant_id: str, card_id: str, call, prompts: dict, input_refs: list, model_for, taxonomy_release: str, calendar_window: str, now, health, persistence_dsn: str, provider: str | None=None, graph_release=_READ_THE_GRAPH_RELEASE, capture_inputs: bool=False, fictional_runtime=None) -> dict:
    _require_persistence_entry(conn, persistence_dsn=persistence_dsn, tenant_id=tenant_id)
    # Same-session lease acquisition inside run_pipeline is reentrant. Keep
    # this outer claim until routing/drafting has committed or failed.
    with _card_lease(conn, tenant_id, card_id):
        result = run_pipeline(conn, tenant_id=tenant_id, card_id=card_id, call=call, prompts=prompts, input_refs=input_refs, model_for=model_for, taxonomy_release=taxonomy_release, health=health, provider=provider, graph_release=graph_release, persistence_dsn=persistence_dsn, capture_inputs=capture_inputs,fictional_runtime=fictional_runtime)
        metadata = {key: result[key] for key in ('pass_handle', 'conclusion_id', 'current', 'source_status')}
        metadata['recovery_attempt_ids']=result.get('recovery_attempt_ids',())
        if not result['current']:
            raise PassBasisUnavailable("A successor attempt owns the card.")
        claims, route = (result['claims'], result['route'])
        run_refs = result['run_refs']
        landed = bool(result.get('landed'))
        if route == 'continue' and landed:
            return {**metadata, 'route': 'continue', 'landed': True, 'outcome': None, 'claims': claims, 'run_refs': run_refs, 'draft': None}
        if route != 'continue':
            return {**metadata, 'route': route, 'landed': landed, 'outcome': None, 'claims': claims, 'run_refs': run_refs, 'draft': None}
        tail = _finish_machine_tail_owned(conn, tenant_id=tenant_id, card_id=card_id, claims=claims, u2_run_id=run_refs['u2'], persistence_dsn=persistence_dsn, calendar_window=calendar_window, now=now, pass_handle=result['pass_handle'], conclusion_id=result['conclusion_id'], run_refs=run_refs,fictional_runtime=fictional_runtime)
        return {**metadata, **tail, 'claims': claims, 'run_refs': run_refs}


def _finish_machine_tail_owned(conn, *, tenant_id: str, card_id: str, claims: dict, u2_run_id: str, persistence_dsn: str, calendar_window: str, now, pass_handle=None, conclusion_id=None, run_refs=None, fictional_runtime=None) -> dict:
    if not isinstance(persistence_dsn, str) or not persistence_dsn.strip():
        raise ValueError('Machine tail requires an explicit database DSN.')
    if conn.closed or not conn.autocommit or conn.info.transaction_status != psycopg.pq.TransactionStatus.IDLE:
        raise TenantContextError('Machine tail requires an idle autocommit worker connection.')
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
    with psycopg.connect(persistence_dsn, autocommit=True) as work:
        with tenant_transaction(work, tenant_id=tenant_id):
            enter_security_admission(work, tenant_id=tenant_id)
            if pass_handle is None:
                _assert_legacy_unclaimed(work, tenant_id, card_id)
            else:
                if fictional_runtime is not None:
                    from inference_stage_acceptance import require_current_fictional_results
                    require_current_fictional_results(work,pass_handle=pass_handle,
                        run_refs={k:UUID(v) for k,v in run_refs.items()},scope_id=fictional_runtime.scope_id,
                        next_step='effect',claims=claims,conclusion_id=conclusion_id)
                basis = pass_basis.read_current_pass_basis(work, tenant_id=UUID(tenant_id), card_id=UUID(card_id))
                exact = tuple(sorted((step, UUID(identity)) for step, identity in run_refs.items()))
                if (basis.status != "current" or basis.handle != pass_handle
                        or basis.staging_id != conclusion_id or basis.run_refs != exact
                        or basis.route != "continue" or basis.receipt_status not in ("pending", "sealed")):
                    raise PassBasisUnavailable("The exact current conclusion cannot authorize routing.")
            _advance_to_triaged(work, tenant_id=tenant_id, card_id=card_id)
            u2, u3, u4 = (claims['u2'], claims['u3'], claims['u4'])
            ranked = sorted(u3.candidates, key=lambda c: c.rank)
            entities = [ranked[0].entity_ref]
            outcome = route_card(work, tenant_id=tenant_id, card_id=card_id, issue_class=u2.leaf, entities=entities, urgency=u4.urgency, calendar_window=calendar_window, now=now, u2_run_id=u2_run_id)
            draft = None
            if isinstance(outcome, Assignment):
                draft = assess_and_draft(work, tenant_id=tenant_id, card_id=card_id, entities=entities, owner_ref=outcome.owner_ref, now=now, urgency=u4.urgency, safety_adjacent=u4.safety_adjacent)
            result = {'route': 'continue', 'landed': False, 'issue_class': u2.leaf, 'entities': entities, 'urgency': u4.urgency, 'safety_adjacent': u4.safety_adjacent, 'outcome': outcome, 'draft': draft}
    return result


def _advance_to_triaged(conn, *, tenant_id: str, card_id: str) -> None:
    """§5.9 `pipeline_complete`: understanding → triaged, for a confident
    card — the move `run_pipeline` DELIBERATELY defers to the orchestrator
    (its own comment: it builds only the `triage_review` transition, and
    "the rest of the machine is the orchestrator's").

    **IT RIDES THE PIPELINE'S ALREADY-SEALED EVENT; IT DOES NOT
    RE-SEAL.** `pipeline_complete`'s literal IS
    `understand.pipeline_completed` (statespec `REFINEMENT`), and the
    pipeline already stages exactly that — for the console, regardless of
    route, so it can tell "understood" from "declined." Sealing it again
    would be a SECOND `pipeline_completed` for one card, which the
    console reads. So this applies the statespec EFFECT (base + resolve +
    protect, computed from the model rather than hand-copied — the same
    source `route/apply.py` reads) via a compare-and-swap, and seals
    nothing.

    **RESIDUAL, STATED (fix_plan 1b; cost measured by the piece-3 door):**
    the pipeline's seal and this move are in different transactions. A
    crash between leaves the card in `understanding` with the event
    already staged. **THE NARROW RECOVERY IS THIS FUNCTION ALONE — never
    a re-run of the whole orchestrator:** the door measured the full
    re-run minting a SECOND `understand.pipeline_completed` (the exact
    duplicate this docstring forbids, into the INSERT-only chain the
    console reads) plus eight re-spent provider calls in immutable
    `ai_runs`. ~~"No automated recovery exists yet"~~ — RETIRED
    2026-08-28 (R-1): the recovery EXISTS and obeys this sentence —
    `worker._recover_sealed_strand` finds the staged completed event and
    calls `_advance_to_triaged` only, before any re-run can be
    considered (the degraded/triage_review routes move atomically with
    their seal, so a completed event beside an `understanding` card can
    only be this gap). The recovered card lands in the UNCLAIMED
    `triaged` backlog — counted by organ 6, worked by nothing,
    ~~"timed by no clock; the onward member is founder-lane and docketed
    in the R-1 banner"~~ — RETIRED 2026-08-29 (the 4AM council's R-1
    ruling, "(a) the waiting-clock arm"): `triaged` joined
    `escalation.py`'s `_CARD_WAITING_BASES`, so W14-4's birth-age clock
    now reaches these cards, and the onward member is no longer docketed
    but ruled. His ruling; this hand only corrects the sentence, which
    went false the hour the arm landed — and corrects it by STRIKING,
    the form its own neighbour six lines above uses, because the old
    words are kept for the reason they were right (the helper says
    this plainly at the call). A stricter design would fold seal and move into
    one transaction, which would require the pipeline to defer the seal
    too.
    """
    # Computed from the statespec, never hand-copied: a second copy of a
    # state machine is a second thing to keep true, and the one that
    # moves real cards wins when they disagree (route/apply.py's lesson).
    act = next(a for a in actions() if a.name == "pipeline_complete")
    before = CardState(base=Base("understanding"))
    if not act.guard(before):
        raise ValueError(
            "the statespec forbids pipeline_complete from 'understanding'")
    after = act.effect(before)
    with conn.cursor() as cur:
        # **COMPARE-AND-SWAP on `understanding`** — the lesson `commit_action`
        # and `enter_understanding` each earned from a door: on an
        # autocommit connection a SELECT-then-UPDATE lets a concurrent
        # writer slip between the read and the write. If the card is not
        # in `understanding`, something else moved it and 1b must not
        # write over whatever that was.
        cur.execute(
            "UPDATE spine.cards SET base = %s, resolve = %s, protect = %s "
            "WHERE tenant_id = %s AND card_id = %s AND base = 'understanding'",
            (after.base.value, after.resolve.value, after.protect.value,
             tenant_id, card_id))
        if cur.rowcount != 1:
            cur.execute("SELECT base FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s", (tenant_id, card_id))
            row = cur.fetchone()
            found = row[0] if row else None
            raise ValueError(
                f"pipeline_complete expected the card in 'understanding' and "
                f"found {found!r}: something else moved it, and 1b must not "
                "write over whatever that was")
