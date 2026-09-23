"""§5.1's execution DAG and its fast-fail breaker.

Prospective captured lane: `_run_captured_pass` uses the durable Flight owner
for every called stage, with structural U5. Its collector selects card visibility
and drains receipts; it never selects another wire terminal or samples health.
The historical collector described below remains for explicitly supplied,
uncaptured legacy prompts only. Captured production dispatch is unavailable.

THE SHAPE (§5.1): "U1 gates everything; U2·U3·U4·U5 run in parallel
after U1; U6·U7·U8 run after those — three sequential rounds, so the
§8.1 p95 ≤ 60s budget holds at 10s-p95 steps with headroom."

**THE FIRST VERSION CLAIMED THAT PARALLELISM IN THREE PLACES AND HAD
NONE.** `_call_with_budgets` blocked on the future before returning, so
"submit then collect" was submit-and-wait, eight times over: peak
concurrency 1. A door measured both of §8.1's numbers breaking — 16.06s
to a raw card against a ≤5s promise, and 85s against a 60s ceiling once
scaled to §5.1's own 10s-p95 step. The law sizes its budget on THREE
ROUNDS; eight serial steps is a different machine.

So the ROUND is the unit: every step is SUBMITTED, then the round is
awaited against ONE SHARED deadline. That also closes an additive worst
case the door found — per step, `first_progress + hard_timeout` came to
34s against a law that says the hard timeout IS 30s.

THE FAILURE DISCIPLINE (§5.1, and X-12's finding): "every U-step call
carries a **first-progress budget (Registry seed: 4s)** — no first
token/streaming progress within it ⇒ the call aborts, the card lands raw
in `triage_review` inside the ≤5s promise, and the failure feeds the
breaker; a provider health state (rolling error + latency window) opens
the circuit *ahead of* per-step timeouts — breaker open ⇒ U-steps are
skipped immediately; **the 30s hard timeout is the per-call backstop,
never the detection mechanism**."

"IMMEDIATELY" IS PER STEP, NOT PER ROUND. The first version tested the
circuit once at the top of a round, so three more steps were called
after it had already opened — 12 of those 16 seconds. The check now sits
at the submit of every step.

THE SEAM: `call(step, prompt, on_progress)` — the client reports FIRST
PROGRESS through the callback, so the budget is on progress rather than
completion. A seam that only returned a finished response could not tell
"the provider is thinking" from "the provider is dead". It also means
every law here is witnessed today, with no credential, by a fake that
hangs, stalls, raises or refuses — the only honest way to witness a
breaker anyway.

NOTHING IS EVER LOST: every step yields a claim or an `Abstained`, every
one is sealed, and the caller receives everything gathered so far as
claims. §5.1: "the system degrades to a good inbox, never to silence."
"""
from __future__ import annotations

from inference_attempt_protocol import BREAKER, ROUNDS, STEPS_WITHOUT_AN_INPUT
from inference_stage_completion import (_own_output, _MAX_OWNED_OUTPUT_BYTES, parse_captured_response,
    _the_graph_release_must_be_the_one_in_force, _an_identifier_must_be_on_the_list)

import contextlib
import _thread
import copy
import json
import threading
import time
from dataclasses import dataclass, field, replace
from typing import Any, Callable
from uuid import UUID, uuid4
from packages.spine.understand import pass_basis
from packages.spine.understand.prompts import (
    CapturedInputs, PassInputsUnavailable, capture_pass_inputs, prompts_from_capture)

import psycopg
from psycopg import pq

from appeal_security_fence import enter_source_write, enter_security_admission
from packages.spine.tenancy import (
    TenantContextError, assert_session_tenant, tenant_transaction)

from packages.spine.understand.client import (
    ABORT_CAUSES, ERROR_CODES, CallAborted, CallResult, ProviderStreamError,
    StreamTruncated, WireObservation)
from packages.spine.understand.contracts import (
    Abstained, CLAIM_TYPES, MODEL_DECLINABLE_CAUSES, U2Classification, U3Resolution,
)
from packages.spine.pii import addresses_a_person, assert_no_person_data
from packages.spine.understand.prompts import (
    campus_list, graph_release_in_force)
from packages.spine.understand.runs import Prompt, parse_response, record_step
from packages.spine.understand.spend import spend_ceiling_reached
from packages.spine.understand.taxonomy import load_release, routes_to_a_team

#: **"NOBODY HANDED ME ONE" IS NOT "THERE ISN'T ONE".** `None` is a real
#: answer here — an unseeded campus, which `graph_release_in_force` gives
#: and which U3/U8 must be SHOWN as an empty list — so a `None` default
#: could not tell a caller who said "no release" from a caller who said
#: nothing. This sentinel can.
_READ_THE_GRAPH_RELEASE = object()


@dataclass(frozen=True, slots=True)
class FictionalPassRuntime:
    """Explicit synthetic scope and loopback destination; never production authority."""
    scope_id: UUID
    physical_port: int
    physical_tls: bool = False
    _owner: object = field(default_factory=lambda: _RecoveryOwner(),init=False,repr=False,compare=False)

    def __post_init__(self):
        if (type(self.scope_id) is not UUID or type(self.physical_port) is not int
                or not 1 <= self.physical_port <= 65535 or type(self.physical_tls) is not bool):
            raise ValueError('Fictional pass runtime is unavailable.')


@dataclass(repr=False)
class _RecoveryOwner:
    # Boot-once runtime owns these across beats. No protected value is a log or
    # return field; unresolved evidence is never evicted to admit another pass.
    receipts: dict = field(default_factory=dict)
    finalizations: dict = field(default_factory=dict)
    rounds: dict = field(default_factory=dict)
    lock: object = field(default_factory=threading.Lock)
    active: bool = False
    lease_connection: object = None
    lease_card_id: UUID | None = None
    cleanup_status: dict = field(default_factory=dict)  # fixed cleanup regions, safe classes only


@dataclass(repr=False)
class _ReceiptRecovery:
    holder: object
    card_id: UUID
    status: str = 'unconfirmed'
    error_kind: str | None = None


def _new_receipt_holder():
    from inference_dispatch_composition import DispatchReceiptHolder
    return DispatchReceiptHolder()


@dataclass(repr=False)
class _DurableSlot:
    attempt_id: UUID = field(default_factory=uuid4)
    ready: threading.Event = field(default_factory=threading.Event)
    entered: threading.Event = field(default_factory=threading.Event)
    launch_gate: threading.Event = field(default_factory=threading.Event)
    holder: object = field(default_factory=_new_receipt_holder)
    thread: object = None
    termination_lock: object = None
    cleanup_error: str | None = None
    launch_state: str = 'not_invoked'
    authorized: bool = False
    collected: bool = False
    cleanup_attempted: bool = False
    control_observed: bool = False
    error: BaseException | None = None


@dataclass(repr=False)
class _DurableRound:
    tenant_id: UUID
    card_id: UUID
    slots: dict = field(default_factory=dict)
    lock: object = field(default_factory=threading.Lock)
    cancelled: bool = False
    control: BaseException | None = None

    def cancel(self, error):
        if self.control is None or (isinstance(self.control,Exception) and not isinstance(error,Exception)):
            self.control=error
        # Record first; opening gates belongs to protected round cleanup.
        # A second control at a gate cannot leave this method unwinding instead
        # of the final propagation path for the already-recorded first object.
        self.cancelled=True


class PassReconciliationRequired(ValueError):
    """Actual durable identities remain discoverable; no transport retry is implied."""


def _run_durable_stage(slot, *, round_owner, persistence_dsn, tenant_id, state, step, run_refs, claims):
    from inference_dispatch_composition import dispatch_fictional_attempt, _DeadlineConnection
    from qualification_store import read_fictional_current_locked
    try:
        # Bound CPython 3.12 initializes this thread-state exit sentinel before target
        # entry. We retain it before any join/is_alive and never acquire/release
        # it. These private Thread objects have this one cleanup owner.
        slot.termination_lock=getattr(threading.current_thread(),'_tstate_lock',None)
        slot.entered.set()
        slot.launch_gate.wait()
        with round_owner.lock:
            if not slot.authorized or round_owner.cancelled:return
        with _DeadlineConnection.open(persistence_dsn,time.monotonic()+BUDGETS['first_progress_seconds']) as work:
            with tenant_transaction(work, tenant_id=tenant_id):
                enter_security_admission(work, tenant_id=tenant_id)
                current, = read_fictional_current_locked(work,tenant_id=UUID(tenant_id),
                    scope_id=state.runtime.scope_id,stages=(step,))
        dispatch_fictional_attempt(db_dsn=persistence_dsn,tenant_id=UUID(tenant_id),
            scope_id=state.runtime.scope_id,pass_handle=state.handle,captured=state.captured,
            manifest=current.manifest,attempt_id=slot.attempt_id,
            physical_port=state.runtime.physical_port,physical_tls=state.runtime.physical_tls,
            dependency_run_refs=run_refs,dependency_claims=claims,on_progress=lambda: None,
            receipt_holder=slot.holder)
    except BaseException as exc:
        slot.error=exc
    finally:
        slot.ready.set()


def _finish_durable_thread(slot, *, deadline):
    """Bounded interpreter thread-state exit observation, not a wire deadline.

    CPython's interrupted blocking join can mark a still-running thread stopped.
    Its captured interpreter-owned sentinel is independent of that mutable flag.
    This is the pinned CPython thread-state witness, not OS-level attestation.
    Unsupported/absent evidence stays unknown. Even join(timeout=0) can block
    in CPython's shutdown-lock bookkeeping, so no join/is_alive is called here.
    Interpreter-maintained bookkeeping remains CPython's responsibility. No
    other owner joins these private threads, and this code never acquires or
    releases their sentinel.
    """
    sentinel=slot.termination_lock
    if type(sentinel) is not _thread.LockType or not slot.ready.is_set():return False
    while sentinel.locked():
        remaining=deadline-time.monotonic()
        if remaining<=0:return False
        time.sleep(min(.025,remaining))
    slot.cleanup_error=None
    return True


def _retain_receipt(runtime, slot, card_id):
    receipt=slot.holder.receipt
    if receipt is not None and receipt.terminal is not None and (
            receipt.settlement_status!='committed' or receipt.late_status=='unconfirmed'):
        runtime._owner.receipts.setdefault(slot.attempt_id,
            _ReceiptRecovery(slot.holder,UUID(str(card_id))))


def _receipt_state(conn, receipt):
    """Read exact original IDs and compare owned content; no accepted-use grant."""
    from inference_terminal_store import read_fictional_terminal
    from inference_attempt_store import read_fictional_attempt
    from inference_late_observations import read_fictional_observation
    s=receipt.terminal
    meter=read_fictional_terminal(conn,tenant_id=s.tenant_id,attempt_id=s.attempt_id,
        settlement_id=s.settlement_id,acceptance_id=s.acceptance_id,run_id=s.run_id,staging_id=s.staging_id)
    if meter is None:return False,False
    facts=read_fictional_attempt(conn,tenant_id=s.tenant_id,attempt_id=s.attempt_id).settlement
    if (facts is None or facts.facts!=s.facts or meter.dispatch_id!=s.dispatch_id
            or meter.request_id!=s.request_id or meter.prompt_digest!=s.prompt_digest
            or meter.identity!=s.identity or meter.requested_echo!=s.requested_echo
            or meter.metering()!=s.metering()
            or meter.observer()!=json.loads(json.dumps(s.observer_wire()))
            or meter.runner_diagnostic!=s.runner_diagnostic):
        raise ValueError('Retained terminal differs from the owned receipt.')
    v=receipt.late_observation
    if v is None:return True,True
    stored=read_fictional_observation(conn,tenant_id=v.tenant_id,attempt_id=v.attempt_id,
        settlement_id=v.settlement_id,run_id=v.run_id,observation_id=v.observation_id)
    if stored is not None and stored.observation!=v:
        raise ValueError('Retained final observation differs from the owned receipt.')
    return True,stored is not None


def _reconcile_receipt(item, *, persistence_dsn):
    from inference_dispatch_composition import _DeadlineConnection
    from inference_terminal_store import settle_fictional_terminal
    from inference_late_observations import record_fictional_observation
    receipt=item.holder.receipt
    # One fresh read, at most one exact write owner, and one fresh final read.
    # Each short owner has the existing five-second cleanup budget, independent
    # of the completed transport lifetime. No loop here retries indefinitely.
    def owned(write=False):
        with _DeadlineConnection.open(persistence_dsn,time.monotonic()+5.0) as work:
            with tenant_transaction(work,tenant_id=str(receipt.terminal.tenant_id)):
                enter_security_admission(work,tenant_id=receipt.terminal.tenant_id)
                terminal,late=_receipt_state(work,receipt)
                if write:
                    if not terminal:
                        settle_fictional_terminal(work,snapshot=receipt.terminal)
                    if receipt.late_observation is not None and not late:
                        record_fictional_observation(work,observation=receipt.late_observation)
                return terminal,late
    def refused(exc):
        return isinstance(exc,ValueError) or (isinstance(exc,psycopg.Error)
            and exc.sqlstate in ('P0001','23505','23514','42501'))
    terminal=late=False
    for phase in ('read','write','final_read'):
        if terminal and late:break
        try:
            terminal,late=owned(write=phase=='write')
        except Exception as exc:
            item.status='refused' if refused(exc) else 'unconfirmed'
            item.error_kind=type(exc).__name__
            if item.status=='refused':return False
            # A failed initial read cannot justify a write. A failed write may
            # have committed, so only the final exact read follows uncertainty.
            if phase=='read':return False
            if phase=='final_read':return False
    if terminal and late:
        item.holder.receipt=replace(receipt,settlement_status='committed',
            late_status='committed' if receipt.late_observation is not None else 'not_needed')
        return True
    item.status='unconfirmed';item.error_kind=None
    return False


def fictional_recovery_status(runtime):
    """Content-free live obligations; never serialize their protected owners."""
    owner=runtime._owner
    with owner.lock:
        # The claimant alone may mutate retained collections. Readers never
        # inspect a changing round or mistake active work for an empty owner.
        if owner.active:
            return (dict(card_id=None,attempt_id=None,observation_id=None,
                status='runtime_busy',error=None),)
        out=[]
        if owner.lease_connection is not None:
            out.append(dict(card_id=str(owner.lease_card_id),attempt_id=None,observation_id=None,
                status='lease_release_unconfirmed',error=owner.cleanup_status.get('lease_release',{}).get('error')))
        for attempt,item in owner.receipts.items():
            r=item.holder.receipt;v=r.late_observation
            out.append(dict(card_id=str(item.card_id),attempt_id=str(attempt),
                observation_id=None if v is None else str(v.observation_id),
                status=item.status,error=item.error_kind))
        from inference_captured_finalization import status as finalization_status
        for finalization in owner.finalizations.values():
            out.append(finalization_status(finalization))
        for round_owner in owner.rounds.values():
            for slot in round_owner.slots.values():
                if not slot.collected:
                    out.append(dict(card_id=str(round_owner.card_id),attempt_id=str(slot.attempt_id),
                        observation_id=None,status='launch_or_cleanup_unconfirmed',error=slot.cleanup_error))
        return tuple(out)


def fictional_cleanup_diagnostics(runtime):
    """Fixed-region diagnostic failures, distinct from pending work authority."""
    with runtime._owner.lock:
        return tuple(dict(region=region,**value)
            for region,value in sorted(runtime._owner.cleanup_status.items()))


def reconcile_fictional_runtime(runtime, *, persistence_dsn, tenant_id):
    """One bounded beat/shutdown cycle, mutually exclusive with the live pass."""
    owner=runtime._owner
    with owner.lock:
        if owner.active:
            return (dict(card_id=None,attempt_id=None,observation_id=None,
                status='runtime_busy',error=None),)
        owner.active=True
    control=None
    observed_controls=[]
    # One shared opportunity for the new finalization/visibility work only;
    # existing receipt/round scheduling is not silently redesigned here.
    finalization_deadline=None
    checkpoint_visibility=None
    try:
        finalization_deadline=time.monotonic()+5.0
        from inference_captured_finalization import checkpoint_visibility
        for item in tuple(owner.finalizations.values()):
            if item.handle.tenant_id != UUID(str(tenant_id)):continue
            try:
                checkpoint_visibility(item,dsn=persistence_dsn,deadline=finalization_deadline)
            except BaseException as exc:
                item.visibility_error=type(exc).__name__
                if not isinstance(exc,Exception) and control is None:control=exc
        # The lease's caller owns its connection. Observe a confirmed close;
        # never close someone else's connection merely to clear this status.
        with owner.lock:
            if owner.lease_connection is not None and owner.lease_connection.closed:
                owner.lease_connection=None;owner.lease_card_id=None
                if 'lease_release' in owner.cleanup_status:
                    owner.cleanup_status['lease_release']['state']='confirmed_by_connection_close'
        cleanup_deadline=time.monotonic()+5.0
        for key,round_owner in tuple(owner.rounds.items()):
            if round_owner.tenant_id!=UUID(str(tenant_id)):continue
            # An outer cleanup failure can transfer a slot before collection.
            # Cancelled ownership permits opening its existing gate; it never
            # grants dispatch or turns an ambiguous native start into absence.
            with round_owner.lock:
                if not round_owner.cancelled:
                    raise RuntimeError('Retained round cancellation is unconfirmed.')
                for slot in round_owner.slots.values():
                    if slot.collected:continue
                    if slot.launch_state=='not_invoked':
                        slot.collected=True  # No native start was invoked; no ready bit is fabricated.
                        continue
                    try:
                        slot.launch_gate.set()
                    except BaseException as exc:
                        slot.cleanup_error=type(exc).__name__
                        if not isinstance(exc,Exception) and control is None:control=exc
            for slot in round_owner.slots.values():
                if slot.collected:continue
                if not slot.ready.is_set():
                    try:
                        slot.ready.wait(max(0.0,cleanup_deadline-time.monotonic()))
                    except BaseException as exc:
                        slot.cleanup_error=type(exc).__name__
                        if not isinstance(exc,Exception) and control is None:control=exc
                        continue
                    if not slot.ready.is_set():continue
                if (not slot.control_observed and slot.error is not None
                        and not isinstance(slot.error,Exception)):
                    # A cancelled ambiguous starter may first become ready on
                    # this beat. Select its actual control once, independently
                    # of any round control already delivered to an earlier caller.
                    observed_controls.append(slot)
                    if control is None:control=slot.error
                # A completed target has no transport remaining. Failures keep
                # its evidence/cleanup owned while other slots get their turn.
                try:
                    _retain_receipt(runtime,slot,round_owner.card_id)
                    if not _finish_durable_thread(slot,deadline=cleanup_deadline):continue
                except BaseException as exc:
                    slot.cleanup_error=type(exc).__name__
                    if not isinstance(exc,Exception) and control is None:control=exc
                    continue
                slot.collected=True
            if all(s.collected for s in round_owner.slots.values()):
                del owner.rounds[key]
        for attempt,item in tuple(owner.receipts.items()):
            if item.holder.receipt.terminal.tenant_id!=UUID(str(tenant_id)):continue
            try:
                if _reconcile_receipt(item,persistence_dsn=persistence_dsn):
                    del owner.receipts[attempt]
            except BaseException as exc:
                item.error_kind=type(exc).__name__
                if not isinstance(exc,Exception) and control is None:control=exc
        from inference_captured_finalization import reconcile as reconcile_finalization, retire
        for pass_id,item in tuple(owner.finalizations.items()):
            if item.handle.tenant_id != UUID(str(tenant_id)):continue
            try:
                if reconcile_finalization(item,dsn=persistence_dsn,deadline=finalization_deadline):
                    retire(runtime,item)
            except BaseException as exc:
                item.error_kind=type(exc).__name__
                if not isinstance(exc,Exception) and control is None:control=exc
    except BaseException as exc:
        if control is None and not isinstance(exc,Exception):control=exc
        if control is None:raise
    finally:
        try:
            for item in tuple(owner.finalizations.values()) if checkpoint_visibility is not None else ():
                if item.handle.tenant_id != UUID(str(tenant_id)):continue
                try:
                    checkpoint_visibility(item,dsn=persistence_dsn,deadline=finalization_deadline)
                except BaseException as exc:
                    item.visibility_error=type(exc).__name__
                    if not isinstance(exc,Exception) and control is None:control=exc
        finally:
            try:
                with owner.lock:owner.active=False
            finally:
                if control is not None:
                    # First selected control propagates only after the bounded
                    # cleanup opportunity. Retained slots cannot replay it next beat.
                    for slot in observed_controls:slot.control_observed=True
                    raise control
    return fictional_recovery_status(runtime)


@contextlib.contextmanager
def _claim_fictional_runtime(runtime):
    if runtime is None:
        yield;return
    owner=runtime._owner
    with owner.lock:
        if owner.active or owner.receipts or owner.rounds or owner.finalizations or owner.lease_connection is not None:
            raise PassReconciliationRequired('Captured work is waiting for its live recovery owner.')
        owner.active=True
    try:yield
    finally:
        with owner.lock:owner.active=False


def _collect_durable_stage(conn, *, tenant_id, persistence_dsn, state, step, slot):
    from inference_terminal_store import discover_fictional_terminal, project_fictional_nonpositive
    from inference_stage_acceptance import record_fictional_stage_result
    _retain_receipt(state.runtime,slot,state.handle.card_id)
    item=state.runtime._owner.receipts.get(slot.attempt_id)
    if item is not None and _reconcile_receipt(item,persistence_dsn=persistence_dsn):
        del state.runtime._owner.receipts[slot.attempt_id]
    receipt=slot.holder.receipt
    if receipt is not None:
        state.receipts[step]=receipt  # protected transient ownership, never a log/return field
    with _persistence_unit(conn,persistence_dsn=persistence_dsn,tenant_id=tenant_id,admission=True) as work:
        terminal=discover_fictional_terminal(work,tenant_id=UUID(tenant_id),attempt_id=slot.attempt_id)
    if terminal is None:
        raise PassReconciliationRequired('A stage attempt identity has no confirmed terminal.')
    ids=dict(tenant_id=UUID(tenant_id),attempt_id=slot.attempt_id,settlement_id=terminal.settlement_id,
        acceptance_id=terminal.acceptance_id,run_id=terminal.run_id,staging_id=terminal.staging_id)
    completion=None if receipt is None else receipt.completion
    if completion is not None and completion.facts.outcome in ('completed_valid','model_declined_valid'):
        try:
            with _persistence_unit(conn,persistence_dsn=persistence_dsn,tenant_id=tenant_id,admission=True) as work:
                record_fictional_stage_result(work,completion=completion,acceptance_id=terminal.acceptance_id,
                    run_id=terminal.run_id,staging_id=terminal.staging_id)
            return str(terminal.run_id),parse_captured_response(step,completion.decode(),state.captured)
        except Exception:
            # The COMMIT may have succeeded. Reconcile an existing usable row
            # against this actual owned completion before considering absence.
            with _persistence_unit(conn,persistence_dsn=persistence_dsn,tenant_id=tenant_id,admission=True) as work:
                from inference_stage_acceptance import read_fictional_stage_result
                prior=read_fictional_stage_result(work,tenant_id=UUID(tenant_id),attempt_id=slot.attempt_id,
                    acceptance_id=terminal.acceptance_id,run_id=terminal.run_id,staging_id=terminal.staging_id)
                if prior is not None and prior.result_kind=='usable':
                    record_fictional_stage_result(work,completion=completion,acceptance_id=terminal.acceptance_id,
                        run_id=terminal.run_id,staging_id=terminal.staging_id)
                    return str(terminal.run_id),parse_captured_response(step,completion.decode(),state.captured)
    with _persistence_unit(conn,persistence_dsn=persistence_dsn,tenant_id=tenant_id,admission=True) as work:
        project_fictional_nonpositive(work,**ids)
        body=work.execute('SELECT output FROM spine.ai_runs WHERE tenant_id=%s AND run_id=%s',
            (tenant_id,terminal.run_id)).fetchone()[0]
    return str(terminal.run_id),Abstained(cause=body['cause'],failure_kind=body['failure_kind'])


def _launch_durable_slot(slot, *, owner, persistence_dsn, tenant_id, state, step, prior_refs, prior_claims):
    slot.thread=threading.Thread(target=_run_durable_stage,kwargs=dict(slot=slot,
        round_owner=owner,persistence_dsn=persistence_dsn,tenant_id=tenant_id,
        state=state,step=step,run_refs=prior_refs,claims=prior_claims),daemon=False)
    slot.launch_state='start_unconfirmed'
    slot.thread.start()
    with owner.lock:
        slot.launch_state='acknowledged'
        if not owner.cancelled:slot.authorized=True
        slot.launch_gate.set()


def _run_captured_round(conn, *, tenant_id, card_id, persistence_dsn, state, steps,
                        prior_refs, prior_claims, claims, degraded, observed_causes,
                        deadline, deadline_handled, landed):
    owner=_DurableRound(UUID(tenant_id),UUID(card_id))
    identity=uuid4()
    state.runtime._owner.rounds[identity]=owner  # before any child can exist
    unresolved=[]
    cleanup_deadline=None
    try:
        for step in steps:
            if step in STEPS_WITHOUT_AN_INPUT:continue
            slot=_DurableSlot();owner.slots[step]=slot
            _launch_durable_slot(slot,owner=owner,persistence_dsn=persistence_dsn,
                tenant_id=tenant_id,state=state,step=step,prior_refs=prior_refs,prior_claims=prior_claims)
        while any(s.authorized and not s.ready.is_set() for s in owner.slots.values()):
            if not deadline_handled and time.monotonic()>=deadline:
                deadline_handled=True
                landed=_land_the_card(conn,tenant_id,card_id,BUDGETS['card_landing_seconds'],
                    persistence_dsn=persistence_dsn,state=state)
            for slot in owner.slots.values():
                if slot.error is not None and not isinstance(slot.error,Exception):
                    raise slot.error
            waiting=next((s for s in owner.slots.values() if s.authorized and not s.ready.is_set()),None)
            if waiting is not None:waiting.ready.wait(.025)
    except BaseException as exc:
        owner.cancel(exc)
    finally:
        # A process control between checkpoints resumes cleanup, preserving its
        # original object. Ordinary fallible operations below advance once or
        # transfer their exact slot; they never drive this continuation loop.
        while True:
            try:
                # Cancel unconsumed launch permission. Only the child's finally marks
                # completion; an interrupted native start remains an owned uncertainty.
                with owner.lock:
                    owner.cancelled=True
                    for slot in owner.slots.values():slot.launch_gate.set()
                for slot in owner.slots.values():
                    if not slot.authorized:continue
                    wait_failed=False
                    while not slot.ready.is_set():
                        try:
                            if wait_failed:time.sleep(.025)
                            else:slot.ready.wait(.025)
                        except BaseException as exc:
                            owner.cancel(exc)
                            # Do not repeatedly call a failed waiter. Real admitted
                            # children still drain to their existing bounded lifetime.
                            if isinstance(exc,Exception):wait_failed=True
                if cleanup_deadline is None:cleanup_deadline=time.monotonic()+5.0
                for step,slot in owner.slots.items():
                    if slot.collected:continue
                    if slot.launch_state=='not_invoked':
                        # The launch function was never entered or construction failed
                        # before native start was invoked. No child needs a ready bit.
                        slot.collected=True;unresolved.append(slot.attempt_id);continue
                    if not slot.ready.is_set():
                        unresolved.append(slot.attempt_id);continue
                    if (not slot.control_observed and slot.error is not None
                            and not isinstance(slot.error,Exception)):
                        owner.cancel(slot.error)
                        slot.control_observed=True
                    if slot.cleanup_attempted:continue
                    slot.cleanup_attempted=True
                    try:
                        _retain_receipt(state.runtime,slot,state.handle.card_id)
                        if not _finish_durable_thread(slot,deadline=cleanup_deadline):
                            unresolved.append(slot.attempt_id);continue
                    except BaseException as exc:
                        slot.cleanup_error=type(exc).__name__
                        # Retain this exact completed slot for the next bounded cycle;
                        # never retry ordinary join/transfer failures in a tight loop.
                        unresolved.append(slot.attempt_id);owner.cancel(exc);continue
                    if not slot.authorized:
                        slot.collected=True;continue
                    try:
                        state.run_refs[step],claims[step]=_collect_durable_stage(conn,
                            tenant_id=tenant_id,persistence_dsn=persistence_dsn,state=state,
                            step=step,slot=slot)
                        if isinstance(claims[step],Abstained) and not _structurally_skipped(claims[step]):
                            degraded.append(step)
                        receipt=slot.holder.receipt
                        if receipt is not None and receipt.facts is not None and receipt.facts.refusal_signals:
                            observed_causes.add('refusal')
                    except BaseException as exc:
                        unresolved.append(slot.attempt_id)
                        if not isinstance(exc,Exception):owner.cancel(exc)
                    slot.collected=True  # its actual receipt is already owned/transferred
                if not deadline_handled and time.monotonic()>=deadline:
                    deadline_handled=True
                    try:
                        landed=_land_the_card(conn,tenant_id,card_id,BUDGETS['card_landing_seconds'],
                            persistence_dsn=persistence_dsn,state=state)
                    except BaseException as exc:
                        owner.cancel(exc)  # one attempt; never a persistence retry loop
                if all(s.collected for s in owner.slots.values()):
                    state.runtime._owner.rounds.pop(identity,None)
                break
            except BaseException as exc:
                if isinstance(exc,Exception):
                    if owner.control is not None and not isinstance(owner.control,Exception):raise owner.control
                    raise
                owner.cancel(exc)
    if owner.control is not None:raise owner.control
    unresolved.extend(i for i in state.runtime._owner.receipts if i in {s.attempt_id for s in owner.slots.values()})
    return tuple(dict.fromkeys(unresolved)),deadline_handled,landed


def _run_captured_pass(conn, *, tenant_id, card_id, model_for, taxonomy_release,
                       persistence_dsn, state, provider):
    _start_pass(conn,tenant_id=tenant_id,card_id=card_id,taxonomy_release=taxonomy_release,
        persistence_dsn=persistence_dsn,state=state)
    captured=state.captured
    if captured is None:
        raise PassReconciliationRequired('Captured inputs are unavailable.')
    claims={};degraded=[];observed_causes=set();unresolved=[]
    leaves=dict(captured.taxonomy_leaves)
    deadline=state.started_at+BUDGETS['card_landing_seconds']
    landed=deadline_handled=False
    from inference_captured_finalization import Request
    from inference_budget_disposition import PendingBudgetStop
    budget_owner=_finalize_captured(conn,tenant_id=tenant_id,card_id=card_id,
        persistence_dsn=persistence_dsn,state=state,request=Request('budget'))
    if type(budget_owner.budget_result) is PendingBudgetStop:
        return dict(claims={},run_refs={},route='triage_review',
            landed=budget_owner.effect_applied,degraded=list(budget_owner.basis.steps_degraded),
            causes=list(budget_owner.basis.causes),recovery_attempt_ids=())
    # The no-stop read owner completed and closed. No inference used its reserved
    # conclusion identity; ordinary finalization receives a fresh one below.
    state.conclusion_id=uuid4()
    state.conclusion_intent=None
    state.finalization=None
    if time.monotonic()>=deadline:
        deadline_handled=True
        landed=_land_the_card(conn,tenant_id,card_id,BUDGETS['card_landing_seconds'],
            persistence_dsn=persistence_dsn,state=state)
    for round_ in ROUNDS:
        prior_refs={k:UUID(v) for k,v in state.run_refs.items()}
        prior_claims=copy.deepcopy(claims)
        for step in round_:
            if step in STEPS_WITHOUT_AN_INPUT:
                with _persistence_unit(conn,persistence_dsn=persistence_dsn,tenant_id=tenant_id,admission=True) as work:
                    existing=work.execute('SELECT run_id FROM spine.ai_runs WHERE tenant_id=%s AND card_id=%s '
                        'AND understanding_pass_id=%s AND step=%s',(tenant_id,card_id,state.handle.pass_id,step)).fetchall()
                if existing:
                    raise PassReconciliationRequired('Structural U5 already exists before this live pass stage.')
                built=_round_prompts(lambda s,prior:prompts_from_capture(captured,s,prior),[step],prior_claims)
                state.run_refs[step],claims[step]=_seal(conn,tenant_id,card_id,step,
                    Abstained(cause='not_dispatched',failure_kind=NO_INPUT_KIND,detail=NO_INPUT_DETAIL),
                    built,list(captured.source_refs),model_for,None,leaves,taxonomy_release,
                    provider=provider,persistence_dsn=persistence_dsn,state=state)
        pending_ids,deadline_handled,landed=_run_captured_round(conn,tenant_id=tenant_id,
            card_id=card_id,persistence_dsn=persistence_dsn,state=state,steps=round_,
            prior_refs=prior_refs,prior_claims=prior_claims,claims=claims,degraded=degraded,
            observed_causes=observed_causes,deadline=deadline,deadline_handled=deadline_handled,landed=landed)
        unresolved.extend(pending_ids)
        if unresolved or (round_ is ROUNDS[0] and _gated(claims)):
            break
    causes=sorted({c.cause for c in claims.values() if isinstance(c,Abstained)
        and not _structurally_skipped(c)}|observed_causes)
    route='triage_review' if unresolved or _needs_an_operator(claims,leaves) or _gated(claims) else 'continue'
    literal='understand.pipeline_degraded' if degraded or unresolved else 'understand.pipeline_completed'
    _seal_pipeline(conn,tenant_id,card_id,literal,degraded,causes,gated=_gated(claims),route=route,
        build_failed='PassReconciliationRequired' if unresolved else None,
        clarify_responder_only=_no_question_when_they_may_be_in_danger(claims),
        persistence_dsn=persistence_dsn,state=state)
    degraded=list(state.finalization.basis.steps_degraded)
    causes=list(state.finalization.basis.causes)
    route=state.finalization.intent[2]
    return dict(claims=claims,run_refs=state.run_refs,route=route,landed=landed,degraded=degraded,causes=causes,
        recovery_attempt_ids=tuple(str(v) for v in unresolved))

#: §5.1: "every threshold is a Registry value proposed at eval-set
#: birth". **TWO KINDS LIVE HERE AND A DOOR WAS RIGHT THAT CALLING THEM
#: ALL "Registry seeds" WAS FLATTERY.** `hard_timeout_seconds` is
#: QUOTED FROM THE LAW — §5.1 names 30s in its own text.
#: `first_progress_seconds` was law-quoted 4.0 until 2026-08-26, when
#: the founder RAISED IT TO 6.0 at the D-135 sitting on the measured
#: DAG-shaped distribution (probe record
#: `evals/records/dag-probe-2026-08-26-023438.json`: p50 759 ms · p90
#: 1,640 ms · max 4,371 ms, the max in the parallel round; the three
#: tranche stops starved at 4.0 at a worse hour) — **the §5.1 sentence
#: still says 4s and its alignment is OWED BY HIS HAND; this comment is
#: the disclosed drift window, and the fix_plan D-135 banner carries
#: it.** Everything marked INVENTED below is a number I
#: chose to make the code runnable; it is a placeholder wearing a seed's
#: clothes until the Registry exists, and it is labelled so nobody reads
#: a ratified threshold where none was ever proposed.
BUDGETS = {
    "first_progress_seconds": 6.0,  # FOUNDER-RATIFIED 2026-08-26 (D-135);
                                    # §5.1 alignment owed by his hand
    #: DERIVED FROM RATIFIED AC-5 (D-135, the D-082 docket's per-card
    #: deadline, founder-ruled 2026-08-26): the floor is "raw report
    #: reaches the operator ≤ 5 s with the model down"; this is that
    #: floor minus margin for landing overhead and CI jitter (measured
    #: overhead ~0.06 s locally; shard machines are slower). The CARD's
    #: budget, not a step's: at its expiry the card LANDS
    #: `triage_review` (operator-visible, AC-5 kept) and — since D-137
    #: ruling 1 — the pass RUNS ON to its own budgets; the mind's
    #: verdict seals on arrival as enrichment on the landed card.
    "card_landing_seconds": 4.5,
    #: LAW-QUOTED (§5.1). THE BACKSTOP, and the ROUND's bound — not an
    #: extra 30s stacked on top of the first-progress wait, which is how
    #: it reached 34s against a law that says 30.
    "hard_timeout_seconds": 30.0,
    #: INVENTED. §5.1's table says "`unknown` or LOW CONFIDENCE →
    #: triage_review" and names no number. Routing to a person is the
    #: fail-safe direction, so an over-tight value costs an operator's
    #: attention rather than a reporter's safety.
    "min_confidence": 0.4,
    #: INVENTED. §5.1's U3 gate is "ambiguity above threshold → operator
    #: disambiguation; **never a guessed entity**" — a function of the
    #: top-1/top-2 gap, which `contracts.py` says in its own docstring
    #: "cannot be computed from the claim's single confidence".
    "min_candidate_gap": 0.15,
}

#: Four INVENTED, one FOUNDER-RATIFIED — §5.1 mandates a "rolling
#: error + latency window" and names no numbers for it; the latency
#: threshold below carries his word since the window-hour sitting.

#: §5.1's DAG, as data.

#: **THE STEPS THE SYSTEM CANNOT ASK — so it does not pay to ask them.**
#: Founder ruling C5-5 (`A40-PROMPT-RAT 2026-08-14`), on U5: *"There is no
#: pgvector search, no episodic store, no rule keys — so the step abstains
#: structurally with an honest seal ('no candidate list was available') and
#: costs NOTHING, rather than paying for a model call on a question the
#: system cannot ask. It turns on when recall lands."*
#:
#: MEASURED at this tip, not assumed: §5.1 gives U5 *"pgvector recall over
#: episodic store + rule keys (asset+type+window)"*, and `db/migrations/`
#: contains no vector column, no extension, no episodic store and no
#: rule-key path — nothing anywhere in the repo can hand U5 a candidate to
#: compare against. The step was still dispatched, and the only lawful
#: answer it could ever return was an empty list it had not been given the
#: means to fill.
#:
#: **A SET OF STEPS, NOT A BOOLEAN, AND THAT IS THE POINT.** A
#: `RECALL_EXISTS = False` flag can be flipped by a hand that has not built
#: anything; membership here is removed only by naming the step, and the
#: day recall lands the change is deleting `"u5"` — one edit, no half
#: state. A `recall=` seam on `run_pipeline` was measured and REFUSED: it
#: has zero producers, its shape would be invented rather than ruled, and
#: it would put a SECOND source of truth beside the prompt builder, which
#: is the only thing that can actually paste candidates in front of a
#: model. **What makes this un-rottable is not the constant but the pin**:
#: `test_pipeline` scans `db/` for a recall producer and REDS the day one
#: appears, naming this line. The switch cannot silently stay dark.

#: The machine token the structural skip seals. **`failure_kind` AND NOT A
#: NEW `cause` — AND THAT PAIR IS NOW RULED SUFFICIENT, NOT RESIDUE.**
#:
#: Founder ruling **P-4**, `A40-PROMPT-RAT 2026-08-15`: the structural-skip
#: pair (`not_dispatched` + `no_recall_producer`) is RULED SUFFICIENT and is
#: pinned here as a RULING rather than as an owed word. No tenth `cause` is
#: minted. The sheet framed both shapes and he took this one, so what stood
#: here as *"flagged, not invented"* is now settled.
#:
#: The reasoning that earned it, kept because it is what the ruling ratified:
#: none of the ten causes means "we chose not to ask". `not_dispatched` is
#: the nearest — it says the step never left this process, it never feeds the
#: breaker, and it is honest that the failure is OURS and not the wire's —
#: but its own docstring says the only way to reach it is the OS refusing a
#: thread, so it carries the smell of a failure. `failure_kind` is by
#: construction "a word this repo chose", a model may never write one
#: (`parse_response` refuses that), and it SURVIVES the seal — so the
#: unerasable row is unambiguous today about which of the two
#: `not_dispatched` means.
#:
#: **WHAT THE RULING KEEPS, STATED SO IT IS NOT DISCOVERED LATER:** the
#: readers carry the discrimination. `_structurally_skipped` is consulted at
#: three call sites in this file, and `card_triage_signals` matches
#: `not_dispatched` inside §5.1a(iv)'s outage set — the exclusion the pair
#: needs. A minted word would have collapsed those into the vocabulary; his
#: ruling is that the exclusions are the acceptable price of not minting one.
NO_INPUT_KIND = "no_recall_producer"
#: His own sentence for the seal, from the ruling.
NO_INPUT_DETAIL = "no candidate list was available"

#: ONE DAEMON THREAD PER STEP. **NO POOL — and the pool is what two
#: doors kept finding harm in.**
#:
#: It was a shared process-wide executor of 8: rounds of four meant two
#: concurrent cards saturated it, and four cards against a provider
#: answering in 50ms got ZERO of eight calls through while the shared
#: circuit opened against a provider that was fine. Cured to one
#: executor per card — and a door then measured the cure's own claim
#: false at the exact numbers the commit cited: `shutdown(wait=False,
#: cancel_futures=True)` cancels QUEUED futures only, and
#: `ThreadPoolExecutor`'s workers are non-daemon, so
#: `threading._register_atexit` joins them at interpreter shutdown. A
#: card freed in 0.53s still held the PROCESS for 20.27s — a restart
#: that hangs during exactly the outage the breaker exists to survive.
#:
#: A pool was never the right primitive here. Its queue is what
#: manufactures head-of-line blocking, and its non-daemon threads are
#: what own the exit. A daemon thread per step has neither: nothing is
#: ever queued behind anything, and the interpreter never waits. This is
#: also less code than the pool it replaces.
#:
#: WHAT IT COSTS, named rather than hidden: a hung call leaks its thread
#: for the life of the process. The 30s backstop bounds OUR WAIT, never
#: the thread — only a socket deadline inside the client can do that,
#: and that belongs to the client seam. Docketed.


@dataclass(frozen=True, slots=True, repr=False)
class _Completion:
    """One owned, transient completion; not a durable attempt receipt.

    JSON bytes prevent a returned dict/list or exception from changing after
    publication. Wire identities remain untrusted and transient. Current
    qualification, protected persistence and late-event handling are separate.
    """
    done_at: float
    output_bytes: bytes | None
    output_kind: str
    error: str | None
    abort_cause: str | None
    error_code: str | None
    tokens_in: int | None
    tokens_out: int | None
    model_served: str | None
    prompt_chars: int
    answer_chars: int
    frame_count: int
    observation: Any = None


@dataclass(frozen=True, slots=True, repr=False)
class _Settled:
    completion: _Completion | None
    cause: str | None
    latency_ms: int
    prompt_chars: int
    dispatched: bool


@dataclass(repr=False)
class _Slot:
    """Mutable communication state; completed and settled values never mutate."""
    started: float
    dispatched: threading.Event = field(default_factory=threading.Event)
    done: threading.Event = field(default_factory=threading.Event)
    progress_at: float | None = None
    last_progress_at: float | None = None
    prompt_chars: int = 0
    completion: _Completion | None = None
    settled: _Settled | None = None
    lock: Any = field(default_factory=threading.Lock, repr=False)




def _prompt_char_count(prompt) -> int:
    if isinstance(prompt, Prompt):
        return len(prompt.system) + len(prompt.user)
    return len(prompt) if isinstance(prompt, str) else 0




def _observed_tokens(value) -> int | None:
    return value if type(value) is int and 0 <= value <= 2**63 - 1 else None


def _spawn(call, step: str, prompt: str, slot: _Slot) -> None:
    threading.Thread(target=_run_step, args=(call, step, prompt, slot),
                     name=f"u-step-{step}", daemon=True).start()


def _run_step(call, step: str, prompt: str, slot: _Slot) -> None:
    prompt_chars = _prompt_char_count(prompt)
    with slot.lock:
        slot.prompt_chars = prompt_chars
        slot.dispatched.set()

    def on_progress() -> None:
        now = time.monotonic()
        with slot.lock:
            if slot.progress_at is None:
                slot.progress_at = now
            slot.last_progress_at = now

    kind, encoded = "invalid", None
    error = abort_cause = error_code = None
    tokens_in = tokens_out = model_served = None
    observation = None
    answer_chars = frame_count = 0
    try:
        result = call(step, prompt, on_progress)
        if isinstance(result, CallResult):
            kind, encoded = _own_output(step, result.output)
            tokens_in = _observed_tokens(result.tokens_in)
            tokens_out = _observed_tokens(result.tokens_out)
            model_served = result.model_served if type(result.model_served) is str else None
            observation = getattr(result, "observation", None)
        else:
            kind, encoded = _own_output(step, result)
    except BaseException as exc:  # Snapshot facts; retain no exception or traceback.
        observation = getattr(exc, "observation", None)
        if isinstance(exc, CallAborted):
            error = "aborted"
            abort_cause = exc.cause if type(exc.cause) is str and exc.cause in ABORT_CAUSES else None
        elif isinstance(exc, ProviderStreamError):
            error = "provider_error"
            error_code = exc.kind if type(exc.kind) is str and exc.kind in ERROR_CODES else "other_provider_error"
        elif isinstance(exc, StreamTruncated):
            error = "truncated"
        else:
            error = "transport_error"
    finally:
        # Only the real adapter's immutable type is admitted. A bare legacy
        # fixture never gets observation authority from an arbitrary attribute.
        if type(observation) is WireObservation:
            facts = observation.facts
            tokens_in, tokens_out = facts.tokens_in, facts.tokens_out
            answer_chars, frame_count = facts.answer_chars, facts.frame_count
        else:
            observation = None
        completed = _Completion(time.monotonic(), encoded, kind, error,
            abort_cause, error_code, tokens_in, tokens_out, model_served,
            prompt_chars, answer_chars, frame_count, observation)
        with slot.lock:
            slot.completion = completed
            slot.done.set()


def _settle_slot(slot: _Slot, expired: str | None) -> _Settled:
    with slot.lock:
        if slot.settled is not None:
            raise RuntimeError("This in-memory outcome was already collected.")
        completed = slot.completion
        # A completion visible only after timeout selection belongs to a later
        # observation. It cannot lend usage/identity to that selected outcome.
        if expired is not None:
            completed = None
        ended = time.monotonic() if completed is None else completed.done_at
        settled = _Settled(completed, expired,
            max(0, int((ended - slot.started) * 1000)), slot.prompt_chars,
            slot.dispatched.is_set())
        slot.settled = settled
        return settled


def _settled_metering(slot: _Slot) -> tuple[str | None, int | None, int | None, bool]:
    """Legacy row projection from one settled snapshot; no late field rereads.

    Each missing token count is estimated separately. The legacy row has only
    one aggregate estimated flag; detailed per-field provenance still requires
    the durable attempt receipt. Wire identity is not qualification evidence.
    """
    with slot.lock:
        settled = slot.settled
    if settled is None:
        raise RuntimeError("Metering requires the collected outcome.")
    completed = settled.completion
    served = completed.model_served if completed is not None else None
    tin = completed.tokens_in if completed is not None else None
    tout = completed.tokens_out if completed is not None else None
    estimated = False
    if settled.dispatched:
        if tin is None:
            tin, estimated = max(1, settled.prompt_chars // 4), True
        if tout is None:
            tout = (completed.answer_chars if completed is not None else 0) // 4
            estimated = True
    return served, tin, tout, estimated


@dataclass
class ProviderHealth:
    """The circuit. Opens AHEAD of per-step timeouts, never because of them.

    **THE WINDOW IS EVALUATED ON EVERY RECORD, WHATEVER THAT RECORD
    SAYS** — and the previous version of this docstring claimed the
    opposite in bold ("A SUCCESS MAY NEVER OPEN IT"), which was false.
    There is no such guard and there should not be: three errors then
    one success is a window that is 75% bad, and a breaker that stayed
    shut because the most recent call happened to succeed would be
    reading noise instead of a rate. A door caught the claim, and it had
    also reached the commit message. **What actually protects a healthy
    provider is the SAMPLE FLOOR**, and only that: at the old floor of
    two, a single error was already 50% and the next call opened the
    circuit whatever it said.

    **RECOVERY CLOSES IT** — that part was true and is witnessed.

    Two readers, two methods, and the split is the P0 a door found. The
    first version made `is_open` a MUTATING property that took the
    half-open probe token, so any caller who read it without recording
    an outcome latched `probing` True forever — after which every step
    skipped, so `record` was never called again, so nothing could ever
    clear it. §5.1a(iv) *names* such a reader: the intake surface that
    "elevates the 911 line to a prominent interstitial" under an open
    breaker. That reader would have got the wrong answer AND killed
    Understand permanently. `is_open` is now a pure read; `admit` is the
    verb that spends the token.

    Latency is part of the law's window ("rolling error + latency") and
    is recorded here rather than quoted and dropped.
    """

    outcomes: list[tuple[bool, int | None]] = field(default_factory=list)
    opened_at: float | None = None
    probing: bool = False
    clock: Callable[[], float] = time.monotonic
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def record(self, ok: bool, latency_ms: int | None = None) -> None:
        with self._lock:
            self.outcomes.append((ok, latency_ms))
            # A floor ABOVE the window can never be reached, because the
            # trim caps the list at the window — 11 against 10 measured
            # 500 consecutive failures with the circuit still shut. Both
            # are ratifiable seeds, so the pair has to be safe for any
            # values the Registry hands down — INCLUDING zero. `window =
            # 0` used to skip the trim AND the clamp, so `outcomes` grew
            # without bound in a long-lived process and the "rolling"
            # rate quietly became an all-time one, which a provider that
            # started badly could never recover from. A window of zero
            # is not a rolling window; it is a missing one, so it reads
            # as one sample.
            window = max(1, BREAKER["window"])
            del self.outcomes[:-window]
            self.probing = False
            if len(self.outcomes) < min(BREAKER["min_samples"], window):
                return
            # §5.1's OWN WORDS: "rolling error + LATENCY window" — a call
            # slower than the threshold counts toward opening exactly as
            # an error does. The latencies were recorded on every outcome
            # and read by NOTHING until Movement 4 (the reckoning's
            # economist: a glacial-but-successful provider never opened
            # the circuit and burned 3-4x spend with no signal).
            slow_ms = BREAKER["latency_to_open_ms"]
            rate = (sum(1 for o, lat in self.outcomes
                        if not o or (lat is not None and lat >= slow_ms))
                    / len(self.outcomes))
            if rate >= BREAKER["error_rate_to_open"]:
                # RE-STAMPED, NOT SET-ONCE. Guarding this with `if
                # opened_at is None` meant the open window elapsed
                # exactly once per outage: after that every card paid a
                # full first-progress budget against a provider already
                # known dead, and ten probes went through in 10ms.
                # §5.1's "skipped immediately" died 30s into any outage.
                self.opened_at = self.clock()
            else:
                # RECOVERY CLOSES IT. A circuit only the wall clock can
                # close is an outage the system inflicts on itself.
                self.opened_at = None

    @property
    def is_open(self) -> bool:
        """PURE. The answer §5.1a(iv)'s intake surface reads."""
        with self._lock:
            return self.opened_at is not None

    def admit(self) -> tuple[bool, bool]:
        """`(may this step go, did it spend the half-open probe)`.

        **MUTATES** — which is why it is a verb, not a property, and why
        it reports whether it spent the token: only the step that TOOK a
        probe may give it back. A door showed an unowned
        `release_probe()` handing a second card's token away, so two
        probes crossed a circuit that admits exactly one.
        """
        with self._lock:
            if self.opened_at is None:
                return True, False
            if self.clock() - self.opened_at < BREAKER["open_seconds"]:
                return False, False
            # HALF-OPEN: exactly ONE probe goes through. Letting a whole
            # round through would stampede a provider that is probably
            # still dead.
            if self.probing:
                return False, False
            self.probing = True
            return True, True

    def release_probe(self) -> None:
        """Give back a token that was never spent ON THE WIRE.

        A `not_dispatched` step must not feed the breaker, so it never
        calls `record` — and `record` is what clears `probing`. Call it
        ONLY from the step whose `admit()` reported spending the probe.
        """
        with self._lock:
            self.probing = False


def _ms(started: float) -> int:
    return int((time.monotonic() - started) * 1000)


def _wait_alive(slot: _Slot, round_started: float,
                hard_deadline: float,
                wait_until: float | None = None) -> str | None:
    """Wait for one step, RE-ARMING the window each time the provider
    proves it is still alive. Returns the budget that expired, or None
    if the call completed.

    **A FIRST-PROGRESS BUDGET CANNOT BOUND A PROVIDER THAT MAKES FIRST
    PROGRESS.** This tested progress ONCE, against a deadline armed at
    the round's start; a provider that emitted a single token at 0.3s
    satisfied it and was then carried to the 30s backstop. An arbiter
    measured 30.06s end to end with the sealed cause reading
    `hard_timeout` — §5.1 says that backstop is "the per-call backstop,
    **never the detection mechanism**", and here it had become the only
    one, at the layer AC-5 is timed against.

    `client.py`'s `_deadline` already carried the right law — a
    resetting liveness window, `last_progress + first_progress`, capped
    by hard — with its own witness. **The hole was in the runner's belt,
    unreachable through the real streaming client and reachable through
    every other `call` implementation that exists.** This is that
    semantic, ported to the layer that was missing it.

    **ANY progress since the last anchor re-arms; the HARD CAP is what
    bounds total time.** The first version also required the progress to
    have landed at-or-before the deadline it had armed — which read
    correctly and RACED: progress posted in the gap between the wait
    expiring and this line reading the timestamp was judged late, the
    anchor froze, and a provider that was visibly still alive ended as
    `first_progress`. A dribbling witness caught it on its first run.

    **The door's property survives the relaxation, which is the only
    reason it is safe to make.** A first token at 20s against a 4s
    budget is still late: at the 4s deadline `last_progress_at` is
    None, so nothing re-arms and the call ends `first_progress`. What
    the `<= deadline` clause actually policed was not lateness but the
    scheduler's jitter.
    """
    anchor = round_started
    while True:
        live = anchor + BUDGETS["first_progress_seconds"]
        deadline = min(live, hard_deadline)
        if wait_until is not None:
            deadline = min(deadline, wait_until)
        if slot.done.wait(max(0.0, deadline - time.monotonic())):
            with slot.lock:
                completed = slot.completion
            if completed is None:
                raise RuntimeError("Completion notification has no snapshot.")
            # A sibling can be collected after another step's wait/health I/O.
            # Its ready flag cannot retroactively waive the actual hard cap.
            if completed.done_at > hard_deadline:
                return "hard_timeout"
            return None
        # **THE CARD'S PROMISE OUTRANKS A LIVE PROVIDER** (D-135, the
        # D-082 per-card deadline). Checked BEFORE the re-arm: a
        # provider dribbling progress at 4.4s is alive, and AC-5's
        # operator still must see the card at 5 — the pass abandons the
        # wait and the row says whose law ended it.
        if wait_until is not None and time.monotonic() >= wait_until:
            return "card_deadline"
        with slot.lock:
            seen = slot.last_progress_at
        if seen is not None and seen > anchor:
            anchor = seen                    # it proved it is alive; re-arm
            continue
        # The TOTAL cap always wins; within it, silence is the failure.
        return "hard_timeout" if live >= hard_deadline else "first_progress"


def _await_round(pending: dict, health: ProviderHealth,
                 round_started: float, leaves: dict[str, bool],
                 wait_until: float | None = None) -> tuple[dict, dict]:
    """Await a whole round against ONE shared deadline. Never per-step.

    **THE BUDGET IS JUDGED ON A TIMESTAMP, NOT ON A FLAG.** This asked
    `progressed.wait(deadline - now)`, and an `Event` already set
    returns True instantly — so lateness was never measured, only
    "is it set by the time the collect loop reaches this step". An
    earlier step holding the loop granted its siblings unlimited slack:
    a door measured five of eight steps whose first token arrived at 20s
    against a 4s budget all ACCEPTED, the card taking 75.1s against
    §8.1's 60s ceiling, and the sealed record showing a clean eight-step
    completion with no degradation and no cause. §5.1 says the 30s
    backstop is "never the detection mechanism"; it had become the only
    one.

    **AND A CALL THAT ANSWERED IS AN ANSWER.** Waiting only on progress
    sealed `first_progress` with a fabricated ~4000ms latency for a
    client that raised `ConnectionRefusedError` at 0ms — the exception
    destroyed unread — and for a non-streaming client that returned a
    lawful claim in 10ms. Every ordinary provider failure (refused, 401,
    429, 500, DNS) took that path, so `refusal` was reachable only if
    the provider emitted a token and THEN failed. Completion inside the
    budget counts as progress, which is what makes the row true.
    """
    hard_deadline = round_started + BUDGETS["hard_timeout_seconds"]
    out: dict[str, tuple[Any, int | None]] = {}
    #: Steps still on the wire when the CARD deadline arrived (D-135;
    #: re-scoped by D-137's two-phase landing): they are NOT abandoned —
    #: the caller lands the card and RE-AWAITS them under their own
    #: budgets, so each records to the breaker exactly ONCE, at its own
    #: resolution. (D-135's sentinel-time silence-record is retired with
    #: the abandonment: it double-sampled a hung slot — once at the
    #: sentinel, once at its own expiry — a witness caught the pair. The
    #: probe-holder latch its door feared cannot form either: the holder
    #: resolves in the re-await and records normally.)
    abandoned: dict[str, Any] = {}
    for step, slot in pending.items():
        expired = _wait_alive(slot, round_started, hard_deadline,
                              wait_until=wait_until)
        if expired == "card_deadline":
            abandoned[step] = slot
            continue
        settled = _settle_slot(slot, expired)
        completed, latency = settled.completion, settled.latency_ms
        if settled.cause is not None:
            parsed = Abstained(cause=settled.cause)
        elif completed is None:
            raise RuntimeError("A completed step has no owned snapshot.")
        elif completed.error == "aborted":
            parsed = Abstained(cause=completed.abort_cause or "transport_error")
        elif completed.error == "provider_error":
            parsed = Abstained(cause="transport_error", failure_kind=completed.error_code)
        elif completed.error == "truncated":
            parsed = Abstained(cause="transport_error", failure_kind="truncated",
                detail=f"truncated after {completed.frame_count} frame(s)")
        elif completed.error is not None:
            parsed = Abstained(cause="transport_error")
        elif (completed.observation is not None
              and completed.observation.facts.refusal_signals):
            parsed = Abstained(cause="refusal")
        elif completed.output_kind == "invalid":
            parsed = Abstained(cause="invalid_output")
        else:
            owned = json.loads(completed.output_bytes)
            if completed.output_kind == "abstained":
                owned = Abstained.model_validate(owned)
            parsed = parse_response(step, owned, leaves)
        answered = (not isinstance(parsed, Abstained)
                    or parsed.cause in MODEL_DECLINABLE_CAUSES)
        health.record(answered, latency)
        out[step] = (parsed, latency)
    return out, abandoned


def _structurally_skipped(claim) -> bool:
    """A step that was never asked because the system cannot ask it —
    told apart from a step that was asked and failed.

    **THE PAIR, NEVER THE CAUSE ALONE.** A real `not_dispatched` (the OS
    refused the thread) is an outage-class failure: it belongs in
    `degraded`, in the pipeline's `cause` list, and it must pull a human
    onto the card. A structural skip is none of those, and reading the
    cause alone would have swallowed the real one with it.
    """
    return (isinstance(claim, Abstained)
            and claim.cause == "not_dispatched"
            and claim.failure_kind == NO_INPUT_KIND)


def _needs_an_operator(claims: dict, leaves: dict[str, bool]) -> bool:
    """§5.1's routing rules, beyond abstention.

    The first version routed only on abstention, so a card whose U2 said
    `unknown`, whose U3 said `no_match`, or whose every step was 1%
    confident came back `continue` — reaching no operator at all.

    **THEN IT APPLIED A RULE THE LAW DOES NOT HAVE AND SKIPPED THE ONE
    IT DOES.** §5.1 gives the low-confidence gate to U2 alone; the sweep
    over every claim meant a hedged U5 duplicate guess or a cautious U8
    radius hypothesis pulled an operator onto a card nothing was wrong
    with — and an inbox that cries wolf is how the real card gets
    missed. Meanwhile §5.1's one NAMED U3 gate — "ambiguity above
    threshold → operator disambiguation task; **never a guessed
    entity**" — was not implemented at all: two candidates at 0.51 and
    0.50 sailed through as `continue`. `contracts.py` says in its own
    docstring that this gate "cannot be computed from the claim's single
    confidence", which is exactly what this function was doing.
    """
    for c in claims.values():
        if isinstance(c, Abstained):
            # **A STEP NOBODY ASKED IS NOT A STEP THAT FAILED** (C5-5).
            # Without this line U5's structural skip would route EVERY
            # card in the system to `triage_review` forever — the model
            # answering perfectly, the queue filling with cards nothing
            # is wrong with, and the §5.1a floor's inbox crying wolf on
            # every report. A REAL abstention still returns True on the
            # very next line; only the never-asked one is passed over.
            if _structurally_skipped(c):
                continue
            return True
        if isinstance(c, U2Classification):
            # ASKED OF THE RELEASE, not quoted from it. This read
            # `c.leaf == "unknown"` — a vocabulary hardcoded one file
            # after `contracts.py` had explicitly refused to hardcode it,
            # and deciding whether a card reaches a person. Taxonomy law
            # 3 says why `routing` is the column to ask: "owner is
            # downstream — the graph routes the class". A class the
            # graph cannot route has to reach somebody.
            if (not routes_to_a_team(leaves, c.leaf)
                    or c.confidence < BUDGETS["min_confidence"]):
                return True
        if isinstance(c, U3Resolution) and _ambiguous(c):
            return True
    return False


def _ambiguous(u3: U3Resolution) -> bool:
    """§5.1's U3 gate, computed from the RANKED candidates.

    `no_match` is the honest declination and routes. So does an EMPTY
    candidate list without `no_match`: a step that resolved nothing and
    would not say so is the "guessed entity" case read from the other
    side. Otherwise the gate is the top-1/top-2 gap.
    """
    if u3.no_match or not u3.candidates:
        return True
    ranked = sorted(u3.candidates, key=lambda c: c.rank)
    if len(ranked) == 1:
        return False
    return (ranked[0].score - ranked[1].score) < BUDGETS["min_candidate_gap"]


def _may_be_in_danger(claims: dict) -> bool:
    """C5-6's *"the person may be in danger"*, resolved from the claims
    U6's round ACTUALLY has — three ratified contract fields, no fourth
    predicate invented.

    **WHAT IT DECIDES CHANGED ON 2026-08-20; WHAT IT MEANS DID NOT**
    (council 6 ruling 1 + `A46-RAT 2026-08-20`). It used to decide
    whether U6's whole step was refused. It now decides whether the
    pass seals `clarify_responder_only` — the record's statement that
    the drafted question is the RESPONDER's and may never go back to the
    reporter. Every word below about WHERE THE LINE IS still governs,
    which is why the predicate is untouched: the danger set is the same
    set, and the argument for its edges is the same argument. Read the
    paragraphs about "silencing the clarify question" as the history
    they are — nothing is silenced now.

    U6 runs in round 3, so by the time it answers the card carries U1
    (round 1, or the pass would have gated) and U2·U3·U4·U5 (round 2).
    Exactly three of those fields are about danger, and each is quoted
    from the contract that defines it:

    * **`U1.emergency_like`** — `contracts.U1Relevance`: *"recall-biased
      toward 911 by §5.1a's floor"*. This IS the "someone is in danger
      now" determination; nothing else in the DAG is.
    * **`U4.urgency in {urgent, critical}`** — the ratified enum's top
      two bands. `critical` is someone in danger or cut off from where
      they must be, now; `urgent` is someone being harmed today —
      cannot get in, **cannot get out**. A stairwell is `urgent` before
      it is anything else.

    `urgency == "elevated"` is deliberately OUT: the enum's own meaning
    is "degrading someone's day and will get worse if it waits", which
    is not danger, and taking it would silence the clarify question on
    the ordinary majority of cards.

    **`U4.safety_adjacent` WAS IN THIS PREDICATE AND THE GOLDEN CASE
    THREW IT OUT.** It reads *"a person's safety is anywhere NEAR
    this"*, its own ratified instruction is *"lean toward true … when
    you cannot tell, mark it true"*, and it exists to answer a
    DIFFERENT question — Q-38's carve-out, whether a notice may override
    a member's routine opt-out. Taking it as danger looked defensible
    on the words ("may" is a doubt word) and was measured false in one
    run: `golden/aspen_elevator.json` is a stopped lift with a person
    in a wheelchair waiting, `safety_adjacent: true`, `urgency:
    elevated` — and it refused *"How long has the elevator been out?"*,
    which is a kind and useful question to a person who is not in a
    stairwell at all. The committed case routed `triage_review` against
    an expected `continue`. A predicate that silences the ratified
    clarify voice on most of the board is not the ruling; it is the
    ruling over-read. The line is danger, not proximity to safety.

    **AN ABSTAINED U4 READS AS "NOT DANGER", AND THAT IS A RULING NOW —
    NOT A RESIDUE.** Founder ruling **P-3**, `A40-PROMPT-RAT 2026-08-15`:
    the reading stays NARROW. `getattr` yields False for a step that
    never answered, so a pass whose U4 failed still permits a drafted
    question, and that is the settled behaviour rather than an unclosed
    fork.

    **WHY THE WIDE READING WAS REFUSED, in his own terms.** It would
    silence the clarify question on EVERY degraded pass — a behaviour
    nobody ruled, costing the reporter a useful question on exactly the
    cards where the machine is already weakest. The exposure of the
    narrow reading is bounded and measured: U1 abstaining gates the pass
    before U6 runs at all, so the only reachable case is U4 abstaining,
    which already marks the pass degraded and routes the card to a named
    human who sees the drafted question before it is ever approved.

    **AND THE `person_implicating` PRECEDENT IS NOT THE SAME SHAPE**,
    which is why it does not govern here. There, `None` decides a SHIELD
    with no human in the loop, so it must fail safe on its own; here a
    named human approves every clarify send, and the fail-safe is the
    person, not the predicate.
    """
    u1, u4 = claims.get("u1"), claims.get("u4")
    return bool(getattr(u1, "emergency_like", False)
                or getattr(u4, "urgency", None) in ("urgent", "critical"))


def _no_question_when_they_may_be_in_danger(claims: dict) -> bool:
    """**THE SUCCESSION, AND THE OLD RULING IS KEPT WHOLE AS HISTORY.**

    *THE RULING THIS SEAM WAS BUILT FOR (C5-6, `A40-PROMPT-RAT
    2026-08-14`), verbatim:* **"one question or none; and `null` — ask
    nothing — when the person may be in danger. A clarifying question is
    the wrong act for someone in a stairwell."** Under it this function
    ABSTAINED THE WHOLE U6 STEP — `invalid_output`,
    `failure_kind="clarify_under_danger"` — whenever a `drafted_question`
    came back on a card carrying a danger signal.

    **SUPERSEDED by THE SIXTH COUNCIL's ruling 1 + `A46-RAT 2026-08-20`**
    (vault records `1_Truth/decisions/2026-08-20-council-6-the-stop-
    resolved.md` and `.../2026-08-20-A46-two-sentences.md`). His ratified
    sentence, now seated in U6's prompt text: *"Always draft the single
    most useful clarifying question for the responder's packet — even
    when danger means it must never be sent to the reporter. The question
    travels with the card to the human who is coming; it never goes back
    to the person who may be in danger."*

    **SO THE REFUSAL INVERTS.** A drafted question on a danger-carrying
    card is now LAWFUL AND REQUIRED: the human walking toward a stairwell
    should arrive knowing what to ask. Refusing the step would throw away
    the very thing the ruling exists to produce — and it threw the
    `missing` list away with it. What danger forbids is one specific act,
    and it is not this layer's: **the SEND back to the reporter.**

    **WHAT THIS FUNCTION DOES NOW, AND WHY IT IS A FACT AND NOT A
    REFUSAL.** It answers one question about a finished pass — *does this
    card carry a question that may never go back to the person who
    reported it?* — and `_seal_pipeline` writes the answer into the
    pass's own unerasable event as `clarify_responder_only`. The claim is
    untouched: the machine never rewrites the mind's answer, which was
    always this seam's own law (nulling the field would have the operator
    reading a U6 claim that looks like the model had nothing to ask — a
    different and false statement).

    **THE NAME IS KEPT ON PURPOSE.** Four corpus cases and the
    ratification sheet cite this function BY NAME, and under the new law
    it still reads true — no question goes to them when they may be in
    danger. Only the layer that enforces it moved.

    **AND THE BOUNDARY IS WITNESSED WHERE IT CAN ACTUALLY BE CROSSED.**
    No send, notify or compose path consumes `drafted_question` today —
    measured, not assumed — and
    `test_pipeline.test_NO_SEND_PATH_MAY_CONSUME_the_drafted_question`
    holds that true. The day a clarify send is built, that witness reds
    and its builder meets this law before the wire does.
    """
    u6 = claims.get("u6")
    return bool(getattr(u6, "drafted_question", None)
                and _may_be_in_danger(claims))






def _gated(claims: dict) -> bool:
    u1 = claims.get("u1")
    return not (u1 is not None and not isinstance(u1, Abstained)
                and u1.campus_relevant)


class PassInProgress(ValueError):
    """Another session owns this card; defer without starting a second pass."""


@contextlib.contextmanager
def _card_lease(conn, tenant_id: str, card_id: str, *, runtime=None):
    """§5.3's create LEASE, applied to the understand pass: **one writer
    per card, ACROSS CONNECTIONS.**

    **THE SCOPE IS SAID EXACTLY, BECAUSE "EVER" WAS TOO STRONG.** A door
    measured it: `pg_try_advisory_lock` is SESSION-scoped and
    **re-entrant**, so two threads sharing ONE connection are both
    granted, and a nested lease's inner release frees nothing. The
    witness uses two connections, so that shape is unwitnessed here — it
    is named instead of implied. Two passes on one connection would in
    any case interleave their statements on a psycopg connection that
    serialises them, which is a larger problem than this lock: the lease
    excludes CALLERS, and a caller that hands one connection to two
    passes has already lost the ordering this exists to protect.

    A door measured what its absence costs: two `run_pipeline` calls on
    one card, separate connections, both ran to completion — **sixteen
    provider calls and TWO sealed outcomes for one card**, in a store
    that forbids repair. The CAS in `enter_understanding` is atomic for
    the TRANSITION and provides no mutual exclusion; the `FOR UPDATE` it
    replaced at least serialised a transactional caller, and the cure
    removed the lock without replacing what it was doing.

    **SESSION-SCOPED, NOT TRANSACTION-SCOPED.** `pg_advisory_xact_lock`
    would hold a transaction open across all eight model calls — the
    exact cost a door measured against the old `FOR UPDATE`, and the
    reason it went. This lock lives on the connection and is released in
    a `finally`.

    **TRY, NEVER WAIT** — `worker.py`'s rule, and it binds harder here.
    A pass may legitimately run 30s+ per step, so a waiter has no bound;
    a client that died mid-pass would freeze every later attempt on that
    card behind an untimed lock. Refusing loudly is the honest failure.

    **`hashtextextended`, NOT `hashtext`, and the difference matters.**
    `damper.py` uses `hashtext` (int4) and says collisions are "harmless
    to correctness" — true THERE, because it WAITS, so a collision costs
    two unrelated keys a serialisation. Here the semantics are TRY, so a
    collision would REFUSE a pass on an unrelated card. Sixty-four bits
    make that vanishing rather than merely unlikely. Copying the
    neighbouring idiom without its precondition would have imported a
    spurious-refusal bug on the safety path.

    Sequential re-runs are unaffected: the lease excludes CONCURRENT
    passes only, so a degraded run followed by a re-run still works.
    """
    # **AUTOCOMMIT IS A PRECONDITION, ENFORCED AT THE DOOR.** A door
    # measured what happens without it, on psycopg3's DEFAULT
    # (non-autocommit) connection: the acquire opens an implicit
    # transaction, any SQL error inside the pass poisons it, and the
    # `finally`'s unlock then raises — the lock LEAKS and **every later
    # lawful pass on that card from any other connection is refused
    # forever**, which is the exact freeze TRY-not-WAIT was chosen to
    # avoid. Only closing the connection recovers; a pooled connection
    # carries it.
    #
    # The obvious cure — roll back before unlocking — DOES NOT WORK, and
    # I measured that too: psycopg raises `Explicit rollback() forbidden
    # within a Transaction context` as the exception unwinds through
    # `_seal_pipeline`'s own `conn.transaction()`, so the unlock still
    # never runs. Rather than fight that bookkeeping with a raw
    # `ROLLBACK` — which desynchronises psycopg's own state on a
    # connection the caller keeps — the precondition is stated and
    # enforced, the way `read_queue` refuses a non-IDLE connection.
    #
    # This costs a caller nothing real: the pass manages its own
    # transactions explicitly (§5.7's atomic seal is a `conn.
    # transaction()` block), which is the autocommit pattern, and every
    # caller in this repo already connects that way.
    # **BOTH LEGS, AND THE SECOND ONE ALMOST REPLACED THE FIRST.** The
    # original check tested `conn.autocommit` alone, and a door measured
    # that this is not the WHOLE hazard: an AUTOCOMMIT connection whose
    # caller has opened a transaction passes it, poisons on the first
    # error, leaks the lock (1 held), and then refuses every later lawful
    # pass on that card from any connection until it is closed — verbatim
    # the freeze this comment says the precondition prevents. The comment
    # even named the right model — "the way `read_queue` refuses a
    # non-IDLE connection" — and `_refuse_a_busy_connection` was factored
    # out in the SAME COMMIT, one file over. The lease had copied the
    # intent and not the check.
    #
    # **MY FIRST CURE THEN SWAPPED ONE FOR THE OTHER, WHICH IS THE SAME
    # DEFECT WEARING THE CURE'S CLOTHES.** `transaction_status != IDLE`
    # alone lets a NON-autocommit connection through while it is still
    # idle — and the paragraph above records, from measurement, exactly
    # what that connection then does: the acquire opens the implicit
    # transaction, the first error poisons it, the `finally`'s unlock
    # raises, the lock leaks. The existing witness for that caught me;
    # under v1.20 taking it green by deleting it would have been a
    # campaign P0. **Neither leg implies the other**, so both are asserted
    # and each is named in the message it raises.
    busy = conn.info.transaction_status != pq.TransactionStatus.IDLE
    if not conn.autocommit or busy:
        raise ValueError(
            "the understand pass needs an AUTOCOMMIT, IDLE connection "
            f"(autocommit={conn.autocommit}, idle={not busy}): it manages "
            "its own transactions (§5.7), and EITHER an implicit "
            "transaction opened by a non-autocommit connection OR one the "
            "caller opened makes the card LEASE unreleasable on error — "
            "the lock would survive and refuse every later pass on this "
            "card until the connection is closed")
    key = f"understand:{tenant_id}:{card_id}"
    with conn.cursor() as cur:
        cur.execute("SELECT pg_try_advisory_lock(hashtextextended(%s, 0))",
                    (key,))
        if not cur.fetchone()[0]:
            raise PassInProgress(
                f"an understand pass is already running on card {card_id!r} "
                "— §5.3's create LEASE is one writer per card, ever; a "
                "second concurrent pass would seal a second outcome into a "
                "store that cannot repair it")
    original=None
    try:
        yield
    except BaseException as exc:
        original=exc
        raise
    finally:
        # Autocommit avoids a poisoned transaction, not a failed connection.
        # The caller retains connection ownership; unknown unlock is recorded
        # separately and can clear only on confirmed release/that exact close.
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT pg_advisory_unlock(hashtextextended(%s, 0))", (key,))
        except BaseException as exc:
            try:
                if runtime is not None:
                    with runtime._owner.lock:
                        runtime._owner.lease_connection=conn
                        runtime._owner.lease_card_id=UUID(str(card_id))
                        runtime._owner.cleanup_status['lease_release']={
                            'state':'unconfirmed','error':type(exc).__name__}
            finally:
                if original is not None and not isinstance(original,Exception):raise original
            raise


def _round_prompts(prompts, steps, claims: dict) -> dict[str, str]:
    """The prompts for ONE round, PII-checked before any of them moves.

    **§5.1'S INPUT COLUMN NAMES THE CARD, NOT THE REPORT.** U6 takes
    *"Card so far"*, U7 *"Card + graph slice"*, U8 *"Card + dependency
    edges"* — and the seam could not deliver the first of those. All
    eight prompts were built before U1 ran (the missing-prompt check and
    the PII precondition both wanted the whole dict up front), so round
    3 was STRUCTURALLY BLIND: a model drafting the work-order packet
    could not see what the classification found, and one asked to
    hypothesise impact could not see which entity was resolved. No
    prompt text can cure that; the seam has to carry it.

    So a prompt source may be a CALLABLE `(step, card_so_far) -> str`,
    asked at the top of each round with every claim the PRIOR ROUNDS
    committed. **Prior ROUNDS, never siblings** — §5.1's DAG runs
    U2·U3·U4·U5 in parallel, so no step in a round can see another's
    answer, and a seam that implied otherwise would be describing a
    different machine. A plain `{step: prompt}` dict is the older shape
    and stays lawful: it is read, never asked.

    **THE PII PRECONDITION MOVES WITH THE BUILD AND LOSES NOTHING.**
    `assert_no_person_data` exists so no prompt reaches `call` carrying
    real person-data, and a prompt built FROM A PRIOR STEP'S OUTPUT can
    carry it forward — a model's paraphrase of a report is new bytes
    (W5-1), and no up-front check could ever have seen them. So the
    check fires HERE, on every prompt of the round, immediately before
    that round is submitted. A dict source is checked here too, on top
    of its own up-front precondition: one line is the wall, rather than
    two call sites that have to keep agreeing.

    **THE RESIDUE'S HISTORY, TOLD STRAIGHT (the R-1 door's B1).** For a
    dict source the precondition still raises before
    `enter_understanding` and the card never leaves `received`
    (`test_pii`'s load-bearing witness). For a CALLABLE source, a dirty
    prompt built in round 2 or 3 raises mid-pass — which STRANDED the
    card when this paragraph was first written (the third door's P2-1),
    was CURED 2026-08-15 by F-11 (`run_pipeline`'s except-BaseException
    lands every in-pass raise in `triage_review`, witnessed by
    test_pii's later-round leg), and a first R-1 cut then re-told the
    stale version as if this arc had cured it. What R-1 actually covers
    is the CRASH-strand — process death where no except runs, a failed
    best-effort landing, the seal/advance gap (recovered narrowly per
    walk.py's own ruling) — retried or recovered by the beat and timed
    by the waiting clock. What is NOT traded away is the thing the
    guard is for — no prompt reaches the model unchecked.
    """
    if callable(prompts):
        built = {}
        for step in steps:
            # **A DEEP COPY, NOT `dict(claims)` (the re-door's c9f0232 F6,
            # 2026-08-21).** `dict()` is a SHALLOW copy: the builder got the
            # very objects the seal was taken from and the route is computed
            # from afterwards, so a buggy or hostile builder could make the
            # ROUTE disagree with the unerasable RECORD — mutate `u1`'s
            # `campus_relevant` and the card walks to `continue` while the
            # sealed row says a human was owed it. The models are `frozen`
            # now, which refuses the rebinding; this refuses the reach
            # itself, including into a claim's LIST fields (`u3.candidates`,
            # which `_ambiguous` ranks). A builder may read the round's
            # claims; it may not hold them.
            text = prompts(step, copy.deepcopy(claims))
            if not isinstance(text, (str, Prompt)) or not text:
                raise ValueError(f"no prompt for step(s) {[step]!r}")
            built[step] = text
    else:
        missing = [s for s in steps if s not in prompts]
        if missing:
            raise ValueError(f"no prompt for step(s) {missing!r}")
        built = {s: prompts[s] for s in steps}
    assert_no_person_data(_pii_view(built), [])
    return built


def _pii_view(prompts) -> dict[str, str]:
    """Every STRING a prompt source would put on the wire, labelled.

    **THE SYSTEM TURN IS COVERED TOO, AND THAT IS NOT AUTOMATIC.**
    `assert_no_person_data` walks a `{label: str}` map; a `Prompt` is a
    two-string tuple, so the split would have handed it an object with
    no `.encode` — and the shape that raises loudly at least fails
    honestly, while a `str()` of it would have "checked" a repr and
    passed anything. Both halves are checked, under labels that name
    WHICH half, so the exception still says where without ever echoing
    the value.

    ONE flattening, read by both checks — `_run_pass`'s up-front
    precondition on a dict source and this per-round one — rather than
    two that have to keep agreeing about what a prompt is.
    """
    flat: dict[str, str] = {}
    for step, text in prompts.items():
        if isinstance(text, Prompt):
            flat[f"{step}.system"] = text.system
            flat[f"{step}.user"] = text.user
        else:
            flat[step] = text
    return flat


def _require_persistence_entry(conn, *, persistence_dsn: str, tenant_id: str) -> None:
    if not isinstance(persistence_dsn, str) or not persistence_dsn.strip():
        raise ValueError("Pipeline persistence requires an explicit database DSN.")
    if (conn.closed or not conn.autocommit
            or conn.info.transaction_status != pq.TransactionStatus.IDLE):
        raise TenantContextError("Pipeline persistence requires an idle autocommit lease connection.")
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)




@dataclass
class _PassState:
    capture_requested: bool
    handle: pass_basis.PassHandle | None = None
    captured: CapturedInputs | None = None
    run_refs: dict[str, str] = field(default_factory=dict)
    conclusion_id: UUID = field(default_factory=uuid4)
    final: pass_basis.PendingConclusion | None = None
    conclusion_intent: tuple | None = None
    finalization: object = None
    started_at: float = field(default_factory=time.monotonic)
    runtime: object = None
    receipts: dict = field(default_factory=dict)


class PassBasisUnavailable(ValueError):
    """The actual observations remain history but cannot authorize progression."""


def _assert_legacy_unclaimed(conn, tenant_id, card_id):
    # Establish actual admission even for direct internal legacy callers.
    enter_security_admission(conn, tenant_id=tenant_id)
    row = conn.execute("SELECT pass_id FROM spine.understanding_pass_heads "
        "WHERE tenant_id=%s AND card_id=%s", (tenant_id,card_id)).fetchone()
    if row is not None:
        raise PassBasisUnavailable("A retained attempt owns this card.")


def _effect_is_current(conn, tenant_id, card_id, state):
    if state is not None and state.handle is not None:
        current=pass_basis.assert_current_effect(conn, pass_handle=state.handle)
        if state.runtime is not None:
            row=conn.execute('SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s',
                (tenant_id,card_id)).fetchone()
            return current and row is not None and row[0] in ('understanding','triage_review')
        return current
    _assert_legacy_unclaimed(conn, tenant_id, card_id)
    return True


def _start_card(write_conn, tenant_id, card_id, *, allow_review=True):
    with write_conn.cursor() as cur:
        cur.execute("UPDATE spine.cards SET base = 'understanding' WHERE tenant_id = %s AND card_id = %s AND base = 'received'", (tenant_id, card_id))
        if cur.rowcount == 1:
            return
        cur.execute('SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s', (tenant_id, card_id))
        row = cur.fetchone()
        if row is None:
            raise ValueError(f'no card {card_id!r} in this tenant')
        if row[0] not in _MAY_START or (row[0] == "triage_review" and not allow_review):
            raise ValueError(f'the pipeline will not start on a card in {row[0]!r}: §5.9 runs u_pipeline_start from `received`, and a card further along belongs to whatever moved it')


def _start_pass(conn, *, tenant_id, card_id, taxonomy_release, persistence_dsn, state):
    captured = handle = unavailable = None
    with _persistence_unit(conn, persistence_dsn=persistence_dsn,
                           tenant_id=tenant_id, admission=True) as work:
        if state.capture_requested:
            if state.runtime is not None and work.execute(
                    'SELECT 1 FROM spine.understanding_pass_heads WHERE tenant_id=%s '
                    'AND card_id=%s AND pass_id IS NOT NULL',(tenant_id,card_id)).fetchone() is not None:
                raise PassReconciliationRequired('An existing retained head must be reconciled before any fresh pass.')
            try:
                captured = capture_pass_inputs(work, tenant_id=UUID(tenant_id),
                    card_id=UUID(card_id), taxonomy_release=taxonomy_release)
            except PassInputsUnavailable as exc:
                unavailable = exc
            handle = pass_basis.begin_pass(work, tenant_id=UUID(tenant_id),
                card_id=UUID(card_id), captured=captured)
        else:
            _assert_legacy_unclaimed(work, tenant_id, card_id)
        _start_card(work, tenant_id, card_id, allow_review=not state.capture_requested)
    # A pending handle is not externally usable until the actual owner commits.
    state.handle, state.captured = handle, captured
    if unavailable is not None:
        raise unavailable


@contextlib.contextmanager
def _persistence_unit(conn, *, persistence_dsn: str, tenant_id: str, admission: bool = False):
    """Own a short transaction; no provider call may run inside this unit."""
    _require_persistence_entry(conn, persistence_dsn=persistence_dsn, tenant_id=tenant_id)
    with psycopg.connect(persistence_dsn, autocommit=True) as write_conn:
        with tenant_transaction(write_conn, tenant_id=tenant_id):
            if admission:
                enter_security_admission(write_conn, tenant_id=tenant_id)
            else:
                enter_source_write(write_conn, tenant_id=tenant_id)
            yield write_conn


def run_pipeline(conn, *, tenant_id: str, card_id: str, call,
                 prompts: dict[str, str] | Callable[[str, dict], str], input_refs: list[str],
                 model_for: Callable[[str], tuple[str, str]], taxonomy_release: str,
                 persistence_dsn: str, health: ProviderHealth | None = None,
                 provider: str | None = None, graph_release=_READ_THE_GRAPH_RELEASE,
                 capture_inputs: bool = False, fictional_runtime=None) -> dict:
    """Run one leased attempt; captured production inputs have a retained head.

    Legacy supplied prompts remain usable only while the card has no retained
    pass. They never acquire captured provenance by implication.
    """
    started_at=time.monotonic()
    if type(capture_inputs) is not bool:
        raise TypeError("capture_inputs must be a boolean.")
    _require_persistence_entry(conn, persistence_dsn=persistence_dsn, tenant_id=tenant_id)
    if capture_inputs and type(fictional_runtime) is not FictionalPassRuntime:
        from qualification_store import ProductionQualificationUnavailable
        raise ProductionQualificationUnavailable('Captured production pass authority is unavailable.')
    if fictional_runtime is not None and not capture_inputs:
        raise ValueError('Fictional durable runtime requires captured inputs.')
    state = _PassState(capture_requested=capture_inputs,runtime=fictional_runtime,started_at=started_at)
    with _claim_fictional_runtime(fictional_runtime), _card_lease(conn, tenant_id, card_id,runtime=fictional_runtime):
        try:
            result = _run_pass(conn, tenant_id=tenant_id, card_id=card_id, call=call,
                prompts=prompts, input_refs=input_refs, model_for=model_for,
                taxonomy_release=taxonomy_release, health=health, provider=provider,
                graph_release=graph_release, persistence_dsn=persistence_dsn, state=state)
            result.update(pass_handle=state.handle,
                conclusion_id=state.conclusion_id if state.handle is not None else None,
                current=state.final.current if state.final is not None else True,
                source_status=state.final.source_status if state.final is not None else None)
            return result
        except BaseException as exc:
            try:
                _land_for_a_human(conn, tenant_id, card_id, type(exc).__name__,
                    persistence_dsn=persistence_dsn, state=state)
            except BaseException:
                if not isinstance(exc,Exception):raise exc
                raise
            raise


def _land_for_a_human(conn, tenant_id, card_id, why: str, *,
                      persistence_dsn: str, state=None) -> None:
    """Best-effort current-attempt landing; preserve the original exception."""
    if state is not None:
        if state.capture_requested and state.handle is None:
            return  # An uncommitted start cannot authorize a card effect.
        if state.finalization is not None or state.conclusion_intent is not None:
            return  # Retained finalization owns this identity/outcome, even before COMMIT.
    with contextlib.suppress(Exception):
        _seal_pipeline(conn, tenant_id, card_id, "understand.pipeline_degraded", [], [],
            gated=False, route="triage_review", build_failed=why,
            persistence_dsn=persistence_dsn, state=state)


def _land_the_card_owned(write_conn, tenant_id, card_id, deadline_s: float, *, state=None) -> bool:
    """One exact current-head state/event transition under the actual owner."""
    if not _effect_is_current(write_conn, tenant_id, card_id, state):
        return False
    with write_conn.cursor() as cur:
        cur.execute('SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s FOR UPDATE',
            (tenant_id,card_id))
        row=cur.fetchone()
        if row is None or row[0] not in ('understanding','triage_review'):
            return False
        if state is None or state.handle is None:
            _assert_legacy_unclaimed(write_conn,tenant_id,card_id)
        if row[0]=='triage_review':
            return True  # actual same-owner check: never emit a repeat landing event
        cur.execute("UPDATE spine.cards SET base='triage_review' WHERE tenant_id=%s "
            "AND card_id=%s AND base='understanding' RETURNING card_id",(tenant_id,card_id))
        changed=cur.fetchone()
        if changed is None or str(changed[0])!=str(card_id):
            raise ValueError('The raw-card transition did not retain its locked card.')
        payload={'cause':'card_deadline','card_landing_seconds':deadline_s,
            '_actor':{'type':'system_job','ref':'understand.pipeline'}}
        cur.execute('INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) '
            'VALUES(%s,%s,%s,%s)',(tenant_id,card_id,'understand.card_landed',json.dumps(payload)))
    return True


def _land_the_card(conn, tenant_id, card_id, deadline_s: float, *, persistence_dsn: str, state=None) -> bool:
    with _persistence_unit(conn,persistence_dsn=persistence_dsn,tenant_id=tenant_id,admission=True) as write_conn:
        return _land_the_card_owned(write_conn,tenant_id,card_id,deadline_s,state=state)


def _run_pass(conn, *, tenant_id: str, card_id: str, call, prompts: dict[str, str] | Callable[[str, dict], str], input_refs: list[str], model_for: Callable[[str], tuple[str, str]], taxonomy_release: str, persistence_dsn: str, health: ProviderHealth | None=None, provider: str | None=None, graph_release: str | None=_READ_THE_GRAPH_RELEASE, state=None) -> dict:
    if state.runtime is not None:
        return _run_captured_pass(conn,tenant_id=tenant_id,card_id=card_id,model_for=model_for,
            taxonomy_release=taxonomy_release,persistence_dsn=persistence_dsn,state=state,provider=provider)
    health = health or ProviderHealth()
    claims: dict[str, Any] = {}
    run_refs = state.run_refs
    degraded: list[str] = []
    served_mismatch: list[str] = []
    observed_causes: set[str] = set()
    built: dict[str, str] = {}
    if not state.capture_requested:
        if not callable(prompts):
            missing = [s for r in ROUNDS for s in r if s not in prompts]
            if missing:
                raise ValueError(f"no prompt for step(s) {missing!r}")
        assert_no_person_data({} if callable(prompts) else _pii_view(prompts), input_refs)
    _start_pass(conn, tenant_id=tenant_id, card_id=card_id, taxonomy_release=taxonomy_release,
                persistence_dsn=persistence_dsn, state=state)
    if state.captured is not None:
        captured = state.captured
        prompts = lambda step, prior: prompts_from_capture(captured, step, prior)
        input_refs = list(captured.source_refs)
        leaves = dict(captured.taxonomy_leaves)
        graph_release = captured.graph_release
        on_the_list = {node for node, _ in captured.graph_nodes}
        assert_no_person_data({}, input_refs)
    else:
        leaves = load_release(conn, taxonomy_release)
        if graph_release is _READ_THE_GRAPH_RELEASE:
            graph_release = graph_release_in_force(conn)
        on_the_list = {node for node, _ in campus_list(conn, graph_release)}
    if spend_ceiling_reached(conn, tenant_id=tenant_id):
        built = _round_prompts(prompts, [s for r in ROUNDS for s in r], {})
        for step in (s for r in ROUNDS for s in r):
            run_refs[step], claims[step] = _seal(conn, tenant_id, card_id, step, Abstained(cause='spend_ceiling'), built, input_refs, model_for, None, leaves, taxonomy_release, provider=provider, persistence_dsn=persistence_dsn, state=state)
            degraded.append(step)
        _seal_pipeline(conn, tenant_id, card_id, 'understand.pipeline_degraded', degraded, ['spend_ceiling'], gated=False, route='triage_review', persistence_dsn=persistence_dsn, state=state)
        return {'claims': claims, 'run_refs': run_refs, 'route': 'triage_review', 'degraded': degraded, 'causes': ['spend_ceiling']}
    card_deadline_at = state.started_at + BUDGETS['card_landing_seconds']
    landed = False
    deadline_handled = False
    for round_ in ROUNDS:
        built.update(_round_prompts(prompts, round_, claims))
        round_started = time.monotonic()
        pending: dict[str, _Slot] = {}
        skipped: dict[str, Abstained] = {}
        probe_holder = None
        for step in round_:
            if step in STEPS_WITHOUT_AN_INPUT:
                skipped[step] = Abstained(cause='not_dispatched', failure_kind=NO_INPUT_KIND, detail=NO_INPUT_DETAIL)
                continue
            allowed, probe = health.admit()
            if not allowed:
                skipped[step] = Abstained(cause='breaker_open')
                continue
            if probe:
                probe_holder = step
            slot = _Slot(started=time.monotonic())
            try:
                _spawn(call, step, built[step], slot)
            except RuntimeError:
                if probe_holder == step:
                    health.release_probe()
                    probe_holder = None
                skipped[step] = Abstained(cause='not_dispatched')
                continue
            pending[step] = slot
        results, at_deadline = _await_round(pending, health, round_started, leaves, wait_until=None if deadline_handled else card_deadline_at) if pending else ({}, {})
        if at_deadline:
            landed = _land_the_card(conn, tenant_id, card_id, BUDGETS['card_landing_seconds'], persistence_dsn=persistence_dsn, state=state)
            deadline_handled = True
            late, none_left = _await_round(at_deadline, health, round_started, leaves)
            assert not none_left
            results.update(late)
        for step in round_:
            output, latency = results.get(step) or (skipped[step], None)
            output = _the_graph_release_must_be_the_one_in_force(step, output, graph_release)
            output = _an_identifier_must_be_on_the_list(step, output, on_the_list)
            slot = pending.get(step)
            served, tin, tout, testim = (_settled_metering(slot)
                if slot is not None else (None, None, None, False))
            if slot is not None:
                completed = slot.settled.completion
                if (completed is not None and completed.observation is not None
                        and completed.observation.facts.refusal_signals):
                    observed_causes.add("refusal")
            run_refs[step], claims[step] = _seal(conn, tenant_id, card_id, step, output, built, input_refs, model_for, latency, leaves, taxonomy_release, tokens_in=tin, tokens_out=tout, tokens_estimated=testim, provider=provider, model_served=served, persistence_dsn=persistence_dsn, state=state)
            if served is not None and served != model_for(step)[0]:
                served_mismatch.append(step)
            if isinstance(claims[step], Abstained) and (not _structurally_skipped(claims[step])):
                degraded.append(step)
        if round_ is ROUNDS[0] and _gated(claims):
            break
    causes = sorted({c.cause for c in claims.values() if isinstance(c, Abstained) and (not _structurally_skipped(c))} | observed_causes)
    literal = 'understand.pipeline_degraded' if degraded else 'understand.pipeline_completed'
    route = 'triage_review' if _needs_an_operator(claims, leaves) or _gated(claims) else 'continue'
    _seal_pipeline(conn, tenant_id, card_id, literal, degraded, causes, gated=_gated(claims), route=route, clarify_responder_only=_no_question_when_they_may_be_in_danger(claims), served_mismatch=served_mismatch, persistence_dsn=persistence_dsn, state=state)
    return {'claims': claims, 'run_refs': run_refs, 'route': route, 'landed': landed, 'degraded': degraded, 'causes': causes}


def _seal(conn, tenant_id, card_id, step, response, built, input_refs, model_for, latency, leaves, taxonomy_release, tokens_in=None, tokens_out=None, tokens_estimated=False, provider=None, model_served=None, *, persistence_dsn: str, state=None):
    model_id, model_version = model_for(step)
    step_inputs = input_refs + [f'taxonomy:{taxonomy_release}'] if step == 'u2' else input_refs
    with _persistence_unit(conn, persistence_dsn=persistence_dsn, tenant_id=tenant_id) as write_conn:
        run_id, out = record_step(write_conn, tenant_id=tenant_id, card_id=card_id, step=step, model_id=model_id, model_version=model_version, prompt=built[step], input_refs=step_inputs, source_refs=input_refs, response=response, latency_ms=latency, tokens_in=tokens_in, tokens_out=tokens_out, tokens_estimated=tokens_estimated, leaves=leaves, provider=provider, model_served=model_served, pass_handle=state.handle if state is not None else None)
    return (run_id, out)


#: §5.9's `u_pipeline_start` — received → understanding. The model lists
#: it among the actions that seal NOTHING of their own ("intake already
#: sealed report.received"), so this move rides no event and needs none.
#: A re-run finds the card already moved and leaves it; any OTHER state
#: means something else has taken the card and the pipeline must not
#: quietly write over it.
_MAY_START = ("received", "understanding", "triage_review")


def enter_understanding(conn, *, tenant_id: str, card_id: str, persistence_dsn: str) -> None:
    """Legacy entry cannot mutate a card after retained attempts have begun."""
    with _persistence_unit(conn, persistence_dsn=persistence_dsn,
                           tenant_id=tenant_id, admission=True) as work:
        _assert_legacy_unclaimed(work, tenant_id, card_id)
        _start_card(work, tenant_id, card_id)


def _finalize_captured(conn, *, tenant_id, card_id, persistence_dsn, state, request):
    from inference_captured_finalization import begin, execute, retire
    _require_persistence_entry(conn,persistence_dsn=persistence_dsn,tenant_id=tenant_id)
    if state.handle is None or str(state.handle.card_id)!=str(card_id):
        raise PassBasisUnavailable('Captured finalization requires its original pass.')
    owner=begin(state.runtime,handle=state.handle,conclusion_id=state.conclusion_id,request=request,
        landing_deadline=state.started_at+BUDGETS['card_landing_seconds'],
        landing_seconds=BUDGETS['card_landing_seconds'])
    state.finalization=owner
    state.conclusion_intent=('captured_finalization',str(owner.conclusion_id),request.kind)
    execute(owner,dsn=persistence_dsn)
    state.conclusion_id=owner.conclusion_id
    state.final=owner.pending
    if owner.basis is not None:
        state.run_refs={step:str(run) for step,run in owner.basis.runs}
    retire(state.runtime,owner)
    return owner


def _seal_pipeline(conn, tenant_id, card_id, literal, degraded, causes, gated, route, build_failed: str | None=None, clarify_responder_only: bool=False, served_mismatch: list[str] | None=None, *, persistence_dsn: str, state=None):
    if state is not None and state.runtime is not None and state.handle is not None:
        from inference_captured_finalization import Request
        owner=_finalize_captured(conn,tenant_id=tenant_id,card_id=card_id,
            persistence_dsn=persistence_dsn,state=state,request=Request('ordinary',
                route=route,gated=gated,run_refs=tuple(sorted((k,UUID(v)) for k,v in state.run_refs.items())),
                build_failed=build_failed,clarify_responder_only=clarify_responder_only,
                served_mismatch=tuple(sorted(set(served_mismatch or ())))))
        return owner.pending
    payload = {'steps_degraded': sorted(set(degraded)), 'gated_at_u1': gated, 'needs_operator': route == 'triage_review', '_actor': {'type': 'system_job', 'ref': 'understand.pipeline'}}
    if causes:
        payload['cause'] = causes
    if clarify_responder_only:
        payload['clarify_responder_only'] = True
    if served_mismatch:
        payload['model_served_mismatch'] = sorted(set(served_mismatch))
    if build_failed:
        payload['build_failed'] = build_failed
    intent = (literal, json.dumps(payload, sort_keys=True, separators=(",", ":")), route,
              tuple(sorted(state.run_refs.items())) if state is not None else ())
    if state is not None:
        if state.conclusion_intent is not None and state.conclusion_intent != intent:
            raise PassBasisUnavailable("The conclusion intention cannot change.")
        state.conclusion_intent = intent
    pending = None
    # A contended global vocabulary parent requires a wholly fresh owner. No
    # retry here repeats prompts, model calls or already committed observations.
    for attempt in range(2):
        source_stale_before_commit = False
        try:
            with _persistence_unit(conn, persistence_dsn=persistence_dsn,
                                   tenant_id=tenant_id, admission=True) as write_conn:
                if state is not None and state.handle is not None:
                    if state.runtime is not None and route=='continue':
                        from inference_stage_acceptance import require_current_fictional_results
                        require_current_fictional_results(write_conn,pass_handle=state.handle,
                            run_refs={k:UUID(v) for k,v in state.run_refs.items()},
                            scope_id=state.runtime.scope_id,next_step='effect')
                    pending = pass_basis.finish_pass(write_conn, pass_handle=state.handle,
                        run_refs={step: UUID(identity) for step, identity in state.run_refs.items()},
                        literal=literal, payload=payload, route=route,
                        conclusion_id=state.conclusion_id)
                    if pending.current and pending.source_status != "current" and route == "continue":
                        source_stale_before_commit = True
                        raise PassBasisUnavailable("Captured input basis is no longer current.")
                else:
                    _assert_legacy_unclaimed(write_conn, tenant_id, card_id)
                    write_conn.execute("INSERT INTO spine.event_staging "
                        "(tenant_id,card_id,literal,payload) VALUES (%s,%s,%s,%s)",
                        (tenant_id,card_id,literal,json.dumps(payload)))
                if _effect_is_current(write_conn, tenant_id, card_id, state):
                    with write_conn.cursor() as cur:
                        if route == 'triage_review':
                            cur.execute("UPDATE spine.cards SET base = 'triage_review' WHERE tenant_id = %s AND card_id = %s AND base = 'understanding'", (tenant_id, card_id))
                            if cur.rowcount == 0:
                                cur.execute('SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s', (tenant_id, card_id))
                                now = cur.fetchone()[0]
                                if now != 'triage_review':
                                    raise ValueError(f'the degraded landing found the card in {now!r}, not `understanding` — the card did NOT reach triage_review')
            if state is not None:
                state.final = pending
            return pending
        except PassBasisUnavailable:
            # This exact local refusal happened inside the owner. Its normal
            # exit has rolled back; no final identity was committed here.
            if source_stale_before_commit and state is not None:
                state.conclusion_intent = None
            raise
        except psycopg.errors.LockNotAvailable:
            if attempt:
                if state is not None:
                    state.conclusion_intent = None
                raise
