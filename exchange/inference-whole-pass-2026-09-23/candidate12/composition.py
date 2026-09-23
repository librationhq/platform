"""Actual synthetic-loopback captured-stage dispatch, never production authority.

One request, actual short owners, same retained attempt and health settlement.
No accepted-use association, provider identity attestation or late safety claim.
"""
from dataclasses import dataclass, field, replace
import copy
import math
import select
import time
import threading
from uuid import UUID, uuid4

import psycopg
from psycopg import pq
from psycopg.conninfo import conninfo_to_dict, make_conninfo
import qualification_candidates as values
import qualification_store as registry
import inference_attempt_store as attempts
from inference_dispatch_sources import inspect_dispatch_sources, inspect_dispatch_sources_batch
from appeal_security_fence import enter_security_admission
from packages.spine.tenancy import tenant_transaction
from packages.spine.understand.pass_basis import PassHandle, _metadata
from packages.spine.understand.prompts import CapturedInputs, prompts_from_capture
from packages.spine.understand.runs import parse_response
from packages.spine.understand.contracts import Abstained, MODEL_DECLINABLE_CAUSES
from packages.spine.understand import client, provider
from inference_stage_completion import (OwnedStageCompletion, CompletionUnavailable,
    own_stage_completion, _own_output, parse_captured_response)
from packages.spine.pii import assert_no_person_data
from inference_terminal_values import TerminalSnapshot, capture_terminal
from inference_terminal_store import settle_fictional_terminal
from inference_late_observations import LateObservation, capture_late_observation, record_fictional_observation


@dataclass(frozen=True, slots=True, repr=False)
class DispatchReceipt:
    attempt_id: UUID
    dispatch_id: UUID
    request_id: UUID
    settlement_id: UUID
    settlement_status: str
    facts: attempts.SettlementFacts | None
    phase: str
    stop_reason: str | None
    output: object = None  # protected transient validated claim, never accepted use
    observation: client.WireObservation | None = None  # untrusted echoes remain transient
    accepted_use: str = 'not_established'
    completion: OwnedStageCompletion | None = None
    terminal: TerminalSnapshot | None = None
    projection_ids: tuple[UUID,UUID,UUID] | None = None
    terminal_selected_at: float | None = None
    final_observed_at: float | None = None
    late_observation: LateObservation | None = None
    late_status: str = 'not_needed'


@dataclass(slots=True, repr=False)
class DispatchReceiptHolder:
    """Protected handoff of actual coordinator receipts, never dispatch authority."""
    receipt: DispatchReceipt | None = field(default=None, init=False)


def _remember_receipt(holder, receipt):
    if holder is not None:
        holder.receipt=receipt
    return receipt


@dataclass(frozen=True, slots=True, repr=False)
class _TerminalDecision:
    cause: str
    selected_at: float
    observed_at_ms: int
    observation: client.WireObservation | None
    call_state: tuple[bool, bool, bool]


class DispatchUncertain(RuntimeError):
    """Exact identity for historical reconciliation, never a retry instruction."""
    def __init__(self, receipt):
        self.receipt = receipt
        super().__init__('Fictional dispatch state is unconfirmed; reconcile the exact identities.')


def dispatch_attempt(*args, **kwargs):
    raise registry.ProductionQualificationUnavailable('Production verifier and flow authority are unavailable.')


def _remaining(deadline):
    value = deadline - time.monotonic()
    if value <= 0:
        raise client.DispatchStopped('database_deadline')
    return value


class _DeadlineConnection(psycopg.Connection):
    """Real libpq/psycopg connection, bounded polling; no thread or callable patch."""
    @classmethod
    def open(cls, dsn, deadline):
        params = conninfo_to_dict(dsn)
        allowed = {'host', 'hostaddr', 'port', 'dbname', 'user', 'password', 'connect_timeout'}
        if (set(params) - allowed or params.get('host') != '127.0.0.1'
                or params.get('hostaddr', '127.0.0.1') != '127.0.0.1'
                or not params.get('port', '').isdigit() or not 1 <= int(params['port']) <= 65535
                or not all(params.get(k) for k in ('dbname', 'user', 'password'))):
            raise client.DispatchStopped('current_binding')
        ms = max(1, min(2147483647, int(_remaining(deadline) * 1000)))
        params.update(hostaddr='127.0.0.1', sslmode='disable', gssencmode='disable',
            options=f'-c statement_timeout={ms} -c lock_timeout={ms} -c transaction_timeout={ms}')
        # No ambient host, DNS, SSL default or alternate connection attempts.
        pgconn = pq.PGconn.connect_start(make_conninfo(**params).encode())
        try:
            while True:
                remaining = _remaining(deadline)
                status = pgconn.connect_poll()
                if status == pq.PollingStatus.OK:
                    break
                if status not in (pq.PollingStatus.READING, pq.PollingStatus.WRITING):
                    raise client.DispatchStopped('database_uncertain')
                fd = pgconn.socket
                select.select([fd] if status == pq.PollingStatus.READING else [],
                              [fd] if status == pq.PollingStatus.WRITING else [], [], remaining)
            pgconn.nonblocking = 1
            conn = cls(pgconn)
            conn.deadline = deadline
            conn.autocommit = True
            conn.prepare_threshold = None
            _remaining(deadline)
            return conn
        except BaseException:
            try:
                pgconn.finish()
            except Exception:
                pass  # preserve the original failure/control unwind
            raise

    def wait(self, gen, interval=0.1):
        # Consume the actual psycopg query/COMMIT generator. Closing the owned
        # socket on timeout leaves commit unknown, not a fabricated rollback.
        try:
            _remaining(self.deadline)
            wanted = next(gen)
            while True:
                remaining = _remaining(self.deadline)
                fd = self.pgconn.socket
                read, write, _ = select.select([fd] if int(wanted) & 1 else [],
                    [fd] if int(wanted) & 2 else [], [], min(remaining, interval))
                _remaining(self.deadline)
                wanted = gen.send((1 if read else 0) | (2 if write else 0))
        except StopIteration as finished:
            return finished.value
        except BaseException:
            try:
                self.close()
            except Exception:
                pass  # the connection failure/unknown COMMIT stays primary
            raise
        finally:
            gen.close()


def require_fictional_source_observation(conn, *, tenant_id, attempt_id, pass_handle, capture_id, dependency_run_ids=()):
    """Fresh same-owner captured-source check, not a provider-purpose grant.

    Factored from the exact dispatch guard for acceptance reuse. The existing
    inspector enters actual source admission and checks the retained attempt.
    """
    observed = inspect_dispatch_sources(conn, tenant_id=tenant_id, attempt_id=attempt_id)
    return _require_source_observation(observed, pass_handle=pass_handle,
        capture_id=capture_id, dependency_run_ids=dependency_run_ids)


def require_fictional_source_observations(conn, *, tenant_id, pass_handle, capture_id, dependencies):
    """Fresh same-owner batch with exact dependencies for each actual attempt."""
    if (type(dependencies) is not dict or not dependencies or len(dependencies)>8
            or not all(type(k) is UUID and type(v) is tuple
                       and all(type(item) is UUID for item in v)
                       for k,v in dependencies.items())):
        raise client.DispatchStopped('current_binding')
    observed=inspect_dispatch_sources_batch(conn,tenant_id=tenant_id,
        attempt_ids=tuple(dependencies))
    return tuple(_require_source_observation(item,pass_handle=pass_handle,
        capture_id=capture_id,dependency_run_ids=dependencies[item.attempt_id])
        for item in observed)


def _require_source_observation(observed, *, pass_handle, capture_id, dependency_run_ids):
    if (observed.pass_handle != pass_handle or observed.capture_id != capture_id
            or observed.dependency_run_ids != dependency_run_ids or observed.pass_head_status != 'current'):
        raise client.DispatchStopped('current_binding')
    if observed.source_status == 'unavailable':
        raise client.DispatchStopped('source_unavailable')
    if observed.source_status != 'observed':
        raise client.DispatchStopped('protection_unknown')
    # This is the bounded unchanged-DEK case, not a universal history claim.
    # Ordinary report/receipt/card revisions and comparison availability are
    # deliberately not equated with purpose withdrawal.
    deks = [v for v in observed.versions if v.kind == 'dek']
    if (not deks or any(v.captured_revision is None or v.captured_revision != v.observed_revision
                       or v.live is not True for v in deks)):
        raise client.DispatchStopped('protection_unknown')
    return observed


class _Flight:
    """Private coordinator state; no arbitrary authority callback is accepted."""
    __slots__ = ('dsn', 'tenant', 'scope', 'handle', 'captured', 'manifest', 'attempt',
        'port', 'tls', 'started', 'cleanup_seconds', 'deadline', 'dispatch_id', 'request_id',
        'settlement_id', 'acceptance_id', 'run_id', 'staging_id', 'request', 'phase', 'admission', 'control_observation',
        'call_started', 'transport_started', 'request_write_attempted',
        '_terminal_lock', '_prefix', '_decision', '_completion_selected',
        '_final_observation', '_final_observed_at', '_final_observed_at_ms', 'run_refs', 'claims', 'prompt')

    def __init__(self, *, dsn, tenant, scope, handle, captured, manifest, attempt,
                 port, tls, started, cleanup_seconds, run_refs, claims):
        self.run_refs, self.claims = dict(run_refs), copy.deepcopy(claims)
        self.prompt = None
        self.dsn, self.tenant, self.scope = dsn, tenant, scope
        self.handle, self.captured, self.manifest = handle, captured, manifest
        self.attempt, self.port, self.tls = attempt, port, tls
        self.started, self.cleanup_seconds = started, cleanup_seconds
        settings = manifest.scope.settings
        self.deadline = started + min(settings.first_progress_seconds, settings.hard_timeout_seconds)
        self.dispatch_id, self.request_id, self.settlement_id = uuid4(), uuid4(), uuid4()
        self.acceptance_id, self.run_id, self.staging_id = uuid4(), uuid4(), uuid4()
        self.request = None
        self.phase = 'unclaimed'
        self.admission = None
        self.control_observation = None
        self.call_started = self.transport_started = self.request_write_attempted = False
        self._terminal_lock = threading.Lock()
        self._prefix = self._decision = None
        self._completion_selected = False
        self._final_observation = self._final_observed_at = self._final_observed_at_ms = None

    def observe_prefix(self, observation):
        """Actual client publication after a whole frame, without any DB owner."""
        if type(observation) is not client.WireObservation:
            raise client.DispatchStopped('request_mismatch')
        observation.__post_init__()
        cursor = observation.cursor
        if (cursor is None or cursor.request_id != self.request_id
                or observation.facts.exit_code != 'in_progress'):
            raise client.DispatchStopped('request_mismatch')
        with self._terminal_lock:
            if self._completion_selected:
                raise client.DispatchStopped('already_claimed')
            previous = self._prefix
            if previous is not None:
                if cursor.frame_count < previous.cursor.frame_count:
                    raise client.DispatchStopped('request_mismatch')
                for name in ('tokens_in', 'tokens_out'):
                    prior = getattr(previous.cursor, name + '_frame')
                    current = getattr(cursor, name + '_frame')
                    if prior is not None and (current is None or current < prior):
                        raise client.DispatchStopped('request_mismatch')
                    if current == prior:
                        if getattr(observation.facts, name) != getattr(previous.facts, name):
                            raise client.DispatchStopped('request_mismatch')
                    elif current is not None and current <= previous.cursor.frame_count:
                        # Accepted fields cannot appear inside an already published whole frame.
                        raise client.DispatchStopped('request_mismatch')
            self._prefix = observation

    def observe_final(self, observation):
        """Actual client publication after cleanup, before assembly and parsing."""
        if type(observation) is not client.WireObservation:
            raise client.DispatchStopped('request_mismatch')
        observation.__post_init__()
        if (observation.cursor is None or observation.cursor.request_id != self.request_id
                or observation.facts.exit_code == 'in_progress'):
            raise client.DispatchStopped('request_mismatch')
        with self._terminal_lock:
            if self._final_observation is not None or self._completion_selected:
                raise client.DispatchStopped('already_claimed')
            self._final_observation = observation
            self._final_observed_at = time.monotonic()
            self._final_observed_at_ms = int(time.time() * 1000)

    def observed_deadline(self, cause):
        """Called by this call's actual synchronized watchdog before shutdown.

        The prefix and decision stay immutable while ordinary client cleanup
        may reveal additional facts. This never persists or authorizes a call.
        """
        if cause not in ('first_progress', 'hard_timeout'):
            raise ValueError('Terminal decision cause is unavailable.')
        with self._terminal_lock:
            if self._decision is not None or self._completion_selected:
                return
            selected_at = time.monotonic()  # actual prefix selection under this lock
            observed = self._prefix
            if observed is not None:
                observed = replace(observed, facts=replace(observed.facts, exit_code=cause))
            self._decision = _TerminalDecision(cause, selected_at, int(time.time() * 1000), observed,
                (self.call_started, self.transport_started, self.request_write_attempted))

    def _owned(self, operation, *, cleanup=False):
        deadline = time.monotonic() + self.cleanup_seconds if cleanup else self.deadline
        conn = None
        try:
            conn = _DeadlineConnection.open(self.dsn, deadline)
            control_unwind = False
            try:
                with tenant_transaction(conn, tenant_id=str(self.tenant)):
                    result = operation(conn)
                _remaining(deadline)  # acknowledged COMMIT before any network effect
                return result
            except BaseException as exc:
                control_unwind = not isinstance(exc, Exception)
                raise
            finally:
                try:
                    conn.close()
                except Exception:
                    if not control_unwind:
                        raise  # outer conversion treats failed close as uncertain
        except client.DispatchStopped:
            raise
        except (registry.QualificationUnavailable, attempts.AttemptUnavailable, CompletionUnavailable):
            raise client.DispatchStopped('current_binding') from None
        except Exception:
            # Never copy driver/provider text into an immutable receipt or error.
            raise client.DispatchStopped('database_uncertain') from None

    def _capture_matches(self, conn):
        row = conn.execute('SELECT generation,capture_id,basis FROM spine.understanding_passes '
            'WHERE tenant_id=%s AND card_id=%s AND pass_id=%s',
            (self.tenant, self.handle.card_id, self.handle.pass_id)).fetchone()
        if row != (self.handle.generation, self.captured.capture_id, _metadata(self.captured)):
            raise client.DispatchStopped('capture_mismatch')

    def _source(self, conn):
        return require_fictional_source_observation(conn, tenant_id=self.tenant,
            attempt_id=self.attempt, pass_handle=self.handle, capture_id=self.captured.capture_id,
            dependency_run_ids=tuple(sorted(self.run_refs.values(),key=str)))

    def _current(self, conn):
        enter_security_admission(conn, tenant_id=self.tenant)
        from inference_stage_acceptance import require_current_fictional_results
        require_current_fictional_results(conn,pass_handle=self.handle,run_refs=self.run_refs,
            scope_id=self.scope,next_step=self.manifest.scope.stage,claims=self.claims)
        current, = registry.read_fictional_current_locked(conn, tenant_id=self.tenant,
                            scope_id=self.scope, stages=(self.manifest.scope.stage,))
        if current.manifest != self.manifest:
            raise client.DispatchStopped('current_binding')
        return current

    def admit(self):
        def unit(conn):
            self._current(conn)
            self._capture_matches(conn)
            admission = attempts.admit_fictional_attempt(conn, tenant_id=self.tenant,
                scope_id=self.scope, card_id=self.handle.card_id, pass_id=self.handle.pass_id,
                step=self.manifest.scope.stage, attempt_id=self.attempt,
                expected_manifest_commitment=values.manifest_commitment(self.manifest),
                dependency_run_ids=tuple(sorted(self.run_refs.values(),key=str)))
            if conn.execute('SELECT 1 FROM spine.inference_attempt_dispatches WHERE tenant_id=%s AND attempt_id=%s',
                            (self.tenant, self.attempt)).fetchone() is not None:
                raise client.DispatchStopped('already_claimed')
            self._source(conn)
            self.prompt=prompts_from_capture(self.captured,self.manifest.scope.stage,copy.deepcopy(self.claims))
            assert_no_person_data({self.manifest.scope.stage:self.prompt.system+'\n'+self.prompt.user},[])
            self._record_phase(conn, 'prepared')
            return admission
        self.admission = self._owned(unit)
        self.phase = 'prepared'

    def match_request(self, request, host, port, path, headers, body, first, hard, adapter, tls):
        settings = self.manifest.scope.settings
        expected_adapter = client.ANTHROPIC if settings.wire == 'anthropic' else client.OPENAI_COMPAT
        if (type(request) is not provider.PreparedRequest or request is not self.request
                or request.request_id != self.request_id or request.attempt_id != self.attempt
                or request.capture_id != self.captured.capture_id
                or request.manifest != self.manifest or host != '127.0.0.1' or port != self.port
                or tls is not self.tls or request.physical_port != port or request.physical_tls is not tls
                or path != settings.path or headers != dict(request.headers) or body is not None
                or first != settings.first_progress_seconds or hard != settings.hard_timeout_seconds
                or adapter is not expected_adapter):
            raise client.DispatchStopped('request_mismatch')

    def _record_phase(self, conn, name):
        conn.execute('SELECT spine.record_fictional_dispatch_phase(%s,%s,%s,%s,%s,%s,%s,%s,%s)',
            (self.tenant, self.attempt, self.dispatch_id, self.request_id, self.captured.capture_id,
             '127.0.0.1', self.port, self.tls, name))

    def _phase(self, request, name):
        if request is not self.request:
            raise client.DispatchStopped('request_mismatch')
        if self.phase != ('prepared' if name == 'before_connect' else 'before_connect'):
            raise client.DispatchStopped('already_claimed')
        def unit(conn):
            # One canonical discovery in this actual owner. The public attempt
            # entry points remain independently self-validating; no permission
            # value or fence marker is accepted in place of their SQL guards.
            current = self._current(conn)
            attempts._uuid(self.tenant, self.attempt)
            attempts._protocol(conn)
            actual = attempts._read(conn, self.tenant, self.attempt)
            # Do not let an unrelated attempt discover additional global heads
            # after this flight's complete sorted set and card locks are held.
            if (actual.tenant_id, actual.attempt_id, actual.scope_id, actual.card_id,
                    actual.pass_id, actual.pass_generation, actual.step, actual.dependency_run_ids) != (
                    self.tenant, self.attempt, self.scope, self.handle.card_id,
                    self.handle.pass_id, self.handle.generation, self.manifest.scope.stage,
                    tuple(sorted(self.run_refs.values(), key=str))):
                raise client.DispatchStopped('current_binding')
            # In particular, retain the typed authorization-epoch ABA refusal
            # before the independent SQL guard can reject that same change.
            attempts._same_current(actual, current)
            if actual != self.admission:
                raise client.DispatchStopped('current_binding')
            locked = attempts._admission(conn.execute(
                'SELECT a.* FROM spine.lock_fictional_attempt(%s,%s,true) a',
                (self.tenant, self.attempt)).fetchone())
            attempts._require(locked == actual)
            attempts._require(conn.execute(
                'SELECT 1 FROM spine.inference_attempt_settlements WHERE tenant_id=%s AND attempt_id=%s '
                'UNION ALL SELECT 1 FROM spine.inference_attempt_probe_releases WHERE tenant_id=%s AND attempt_id=%s',
                (self.tenant, self.attempt, self.tenant, self.attempt)).fetchone() is None)
            conn.execute('SELECT spine.revalidate_fictional_attempt_health(%s,%s)',
                (self.tenant, self.attempt))
            self._capture_matches(conn)
            self._source(conn)
            if name == 'before_connect':
                # Source permission precedes this effect. The actual definer
                # rechecks currentness, probe ownership and time after its wait.
                health = attempts.HealthAdmission(*conn.execute(
                    'SELECT h.* FROM spine.admit_fictional_attempt_health(%s,%s) h',
                    (self.tenant, self.attempt)).fetchone())
                if health.decision == 'breaker_open':
                    return False  # preserve the actual denied admission on commit
            self._record_phase(conn, name)
            return True
        if not self._owned(unit):
            raise client.DispatchStopped('breaker_open')
        self.phase = name

    def before_connect(self, request):
        self._phase(request, 'before_connect')
        self.call_started = True

    def transport_entry(self):
        if self.phase != 'before_connect' or self.transport_started:
            raise client.DispatchStopped('already_claimed')
        self.transport_started = True  # actual connect is the next client operation

    def before_request(self, request):
        if not self.transport_started:
            raise client.DispatchStopped('current_binding')
        self._phase(request, 'before_request')

    def request_entry(self):
        with self._terminal_lock:
            if self._decision is not None:
                raise client.CallAborted(self._decision.cause, observation=self._decision.observation)
            if self.phase != 'before_request' or self.request_write_attempted:
                raise client.DispatchStopped('already_claimed')
            self.request_write_attempted = True  # attempted entry, not byte-delivery proof

    def settle(self, snapshot):
        def unit(conn):
            enter_security_admission(conn, tenant_id=self.tenant)
            owner = conn.execute('SELECT dispatch_id,request_id FROM spine.inference_attempt_dispatches '
                'WHERE tenant_id=%s AND attempt_id=%s', (self.tenant, self.attempt)).fetchone()
            if owner != (self.dispatch_id, self.request_id):
                raise client.DispatchStopped('already_claimed')
            return settle_fictional_terminal(conn, snapshot=snapshot)
        return self._owned(unit, cleanup=True)

    def persist_observation(self, observation):
        def unit(conn):
            enter_security_admission(conn, tenant_id=self.tenant)
            return record_fictional_observation(conn, observation=observation)
        return self._owned(unit, cleanup=True)


def _facts(flight, outcome, observation, *, done_at, error=None,
           call_state=None, observed_at_ms=None):
    wire = None if observation is None else observation.facts
    incoming = None if wire is None else wire.tokens_in
    outgoing = None if wire is None else wire.tokens_out
    state = call_state or (flight.call_started, flight.transport_started, flight.request_write_attempted)
    return attempts.SettlementFacts(outcome=outcome, call_started=state[0],
        transport_started=state[1], request_write_attempted=state[2],
        terminal_seen=False if wire is None else wire.terminal_seen,
        refusal_signals=() if wire is None else wire.refusal_signals, error_code=error,
        cleanup_error_code=None if wire is None else wire.cleanup_error_code,
        tokens_in=incoming, tokens_in_source='unknown' if incoming is None else 'reported',
        tokens_out=outgoing, tokens_out_source='unknown' if outgoing is None else 'reported',
        latency_ms=max(0, int((done_at-flight.started)*1000)) if state[0] else None,
        observed_at_ms=int(time.time()*1000) if observed_at_ms is None else observed_at_ms)


def dispatch_fictional_attempt(*, db_dsn, tenant_id, scope_id, pass_handle, captured, manifest,
        attempt_id, physical_port, physical_tls=False, on_progress, cleanup_timeout_seconds=5.0, dependency_run_refs=None, dependency_claims=None, receipt_holder=None):
    started = time.monotonic()  # includes admission, rendering and JSON encoding
    if receipt_holder is not None and (type(receipt_holder) is not DispatchReceiptHolder
                                      or receipt_holder.receipt is not None):
        raise ValueError('An empty typed receipt holder is required.')
    if (not all(type(v) is UUID for v in (tenant_id, scope_id, attempt_id))
            or type(pass_handle) is not PassHandle or type(captured) is not CapturedInputs
            or type(manifest) is not values.BackendManifestCandidate
            or type(physical_port) is not int or not 1 <= physical_port <= 65535
            or type(physical_tls) is not bool or not callable(on_progress)
            or type(cleanup_timeout_seconds) not in (int, float)
            or not math.isfinite(cleanup_timeout_seconds) or not 0 < cleanup_timeout_seconds <= 30):
        raise client.DispatchStopped('current_binding')
    captured.__post_init__(); pass_handle.__post_init__(); manifest.__post_init__()
    if (captured.tenant_id, captured.card_id) != (tenant_id, pass_handle.card_id) or pass_handle.tenant_id != tenant_id:
        raise client.DispatchStopped('capture_mismatch')
    if manifest.scope.stage not in ('u1','u2','u3','u4','u6','u7','u8'):
        raise client.DispatchStopped('dependency_unavailable')
    run_refs={} if dependency_run_refs is None else dependency_run_refs
    claims={} if dependency_claims is None else dependency_claims
    wanted=(set() if manifest.scope.stage=='u1' else {'u1'}
        if manifest.scope.stage in ('u2','u3','u4') else {'u1','u2','u3','u4','u5'})
    if (type(run_refs) is not dict or type(claims) is not dict
            or set(run_refs)!=wanted or set(claims)!=wanted
            or not all(type(k) is str and type(v) is UUID for k,v in run_refs.items())
            or len(set(run_refs.values()))!=len(run_refs)):
        raise client.DispatchStopped('dependency_unavailable')
    flight = _Flight(dsn=db_dsn, tenant=tenant_id, scope=scope_id, handle=pass_handle,
        captured=captured, manifest=manifest, attempt=attempt_id, port=physical_port, tls=physical_tls,
        started=started, cleanup_seconds=cleanup_timeout_seconds, run_refs=run_refs, claims=claims)
    # A lost claim COMMIT acknowledgement may leave the immutable claim stored.
    # Preserve all generated IDs, make no call, and never retry the claim/send.
    try:
        flight.admit()
    except client.DispatchStopped as exc:
        if exc.reason in ('database_uncertain', 'database_deadline'):
            raise DispatchUncertain(_remember_receipt(receipt_holder,DispatchReceipt(attempt_id, flight.dispatch_id,
                flight.request_id, flight.settlement_id, 'claim_unconfirmed', None,
                flight.phase, exc.reason,projection_ids=(flight.acceptance_id,flight.run_id,flight.staging_id)))) from None
        raise
    output = observation = stop = prompt = None
    outcome, error = 'local_failure', None
    control = None
    try:
        prompt = flight.prompt
        flight.request = provider.prepare_fictional_request(request_id=flight.request_id, attempt_id=attempt_id,
            capture_id=captured.capture_id, manifest=manifest, prompt=prompt,
            physical_port=physical_port, physical_tls=physical_tls)
        result = provider.call_prepared_fictional(flight.request, flight=flight, on_progress=on_progress)
        observation = result.observation
        if observation.facts.refusal_signals:
            # Valid-looking JSON cannot cancel an actual provider refusal.
            outcome = 'refusal'
        else:
            output = parse_captured_response(manifest.scope.stage, result.output, captured)
            if type(output) is Abstained:
                outcome = 'model_declined_valid' if output.cause in MODEL_DECLINABLE_CAUSES else 'invalid_output'
            else:
                outcome = 'completed_valid'
        if time.monotonic() >= started + manifest.scope.settings.hard_timeout_seconds:
            output, outcome = None, 'hard_timeout'
    except client.DispatchStopped as exc:
        observation, stop = exc.observation, exc.reason
        if exc.reason=='breaker_open' and not flight.call_started:
            outcome='not_dispatched'
        elif flight.call_started and exc.reason == 'database_deadline':
            settings = manifest.scope.settings
            outcome = 'first_progress' if settings.first_progress_seconds < settings.hard_timeout_seconds else 'hard_timeout'
        else:
            outcome = 'local_failure'
    except client.CallAborted as exc:
        observation = exc.observation
        outcome = exc.cause
    except client.StreamTruncated as exc:
        observation, outcome = exc.observation, 'truncated'
    except client.ProviderHTTPError as exc:
        observation, outcome = exc.observation, 'transport_error'
    except client.ProviderStreamError as exc:
        observation = exc.observation
        error = exc.kind
        if error in client.CLEANUP_ERROR_CODES | {'request_encoding','callback_error'}:
            outcome = 'local_failure'
        elif error == 'assembly_error':
            outcome = 'invalid_output'
        else:
            outcome = 'transport_error'
    except Exception:
        stop = 'current_binding'  # local parser/renderer fault, never provider blame
    except BaseException as exc:
        control = exc  # actual process-control unwind, preserved after bounded settlement
        # The client may already have returned before assembly/parser control
        # unwind. Preserve its exact published object, never a reconstruction.
        observation = flight._final_observation or flight.control_observation
        if observation is not None and observation.facts.exit_code in ('first_progress', 'hard_timeout'):
            outcome = observation.facts.exit_code
    owned = terminal = late = None
    try:
        # Preserve the exact existing output ownership before completion time.
        # No settlement or DB acknowledgment can move this measured instant.
        try:
            kind, encoded = _own_output(manifest.scope.stage, output)
        except BaseException as exc:
            if isinstance(exc, Exception):
                raise
            control = control or exc
            output, kind, encoded = None, 'invalid', None
            if outcome in ('completed_valid', 'model_declined_valid'):
                outcome = 'local_failure'
        with flight._terminal_lock:
            done_at = time.monotonic()
            final_observed_at_ms = flight._final_observed_at_ms
            if observation is not flight._final_observation:
                raise client.DispatchStopped('request_mismatch')
            decision = flight._decision
            flight._completion_selected = True
            if decision is None:
                if outcome in ('completed_valid', 'model_declined_valid'):
                    if done_at >= started + manifest.scope.settings.hard_timeout_seconds:
                        output, outcome, kind, encoded = None, 'hard_timeout', 'invalid', None
                    elif encoded is None:
                        output, outcome = None, 'invalid_output'
                selected_at = done_at
                selected_observation = observation
                facts = _facts(flight, outcome, observation, done_at=done_at,
                               error=error, observed_at_ms=final_observed_at_ms)
                if prompt is not None:
                    owned = own_stage_completion(tenant_id=tenant_id, scope_id=scope_id,
                        attempt_id=attempt_id, dispatch_id=flight.dispatch_id,
                        request_id=flight.request_id, settlement_id=flight.settlement_id,
                        pass_handle=pass_handle, captured=captured, manifest=manifest, prompt=prompt,
                        started_at=started, done_at=done_at, output_kind=kind, output_bytes=encoded,
                        facts=facts, observation=observation,
                        dependency_run_ids=tuple(sorted(run_refs.values(),key=str)))
            else:
                # A genuine earlier expiry is never repurposed into a success.
                # Final wire/parse publication and terminal selection are distinct.
                output = None
                selected_at = decision.selected_at
                selected_observation = decision.observation
                facts = _facts(flight, decision.cause, selected_observation,
                    done_at=selected_at, call_state=decision.call_state,
                    observed_at_ms=decision.observed_at_ms)
            terminal = capture_terminal(tenant_id=tenant_id, attempt_id=attempt_id,
                settlement_id=flight.settlement_id, dispatch_id=flight.dispatch_id,
                request_id=flight.request_id, acceptance_id=flight.acceptance_id,
                run_id=flight.run_id, staging_id=flight.staging_id, facts=facts, prompt=prompt,
                observation=selected_observation, requested_model_id=manifest.requested_model_id,
                runner_diagnostic=(output.failure_kind if facts.outcome=='invalid_output'
                    and type(output) is Abstained else None))
            if (decision is not None and observation is not None and
                    (selected_observation is None or observation.facts != selected_observation.facts)):
                # The same actual observer's final snapshot, not a second read.
                # It may predate terminal COMMIT; preserve its real observed time.
                late = capture_late_observation(tenant_id=tenant_id, attempt_id=attempt_id,
                    settlement_id=flight.settlement_id, run_id=flight.run_id,
                    observation_id=uuid4(), observed_at_ms=final_observed_at_ms,
                    observation=observation)
    except Exception:
        if control is not None:
            raise control
        raise DispatchUncertain(_remember_receipt(receipt_holder,DispatchReceipt(attempt_id, flight.dispatch_id,
            flight.request_id, flight.settlement_id, 'facts_unavailable', None,
            flight.phase, 'current_binding', None, observation,
            projection_ids=(flight.acceptance_id, flight.run_id, flight.staging_id)))) from None
    receipt = _remember_receipt(receipt_holder,DispatchReceipt(attempt_id, flight.dispatch_id, flight.request_id,
        flight.settlement_id, 'unconfirmed', facts, flight.phase, stop, output,
        selected_observation, completion=owned, terminal=terminal,
        projection_ids=(flight.acceptance_id, flight.run_id, flight.staging_id),
        terminal_selected_at=selected_at, final_observed_at=flight._final_observed_at,
        late_observation=late, late_status='not_needed' if late is None else 'unconfirmed'))
    try:
        flight.settle(terminal)
    except Exception:
        if control is not None:
            raise control
        raise DispatchUncertain(receipt) from None
    receipt = _remember_receipt(receipt_holder,replace(receipt, settlement_status='committed'))
    if late is not None:
        try:
            flight.persist_observation(late)
        except Exception:
            if control is not None:
                raise control
            # Original terminal is confirmed; only this SAME observation ID is
            # uncertain. No retry, fresh UUID, POST or health operation occurs.
            raise DispatchUncertain(receipt) from None
        receipt = _remember_receipt(receipt_holder,replace(receipt, late_status='committed'))
    if control is not None:
        raise control
    return receipt
