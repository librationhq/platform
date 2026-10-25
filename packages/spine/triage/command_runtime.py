"""Explicit fictional process ownership; no genesis, restore or real custody.

A profile names existing independent stores. Opening is not PG admission.
Requests use CommandService's shared-fence admission; worker visits retain the
existing debt-first lifecycle boundary. No configuration is read at import.
"""
from contextlib import asynccontextmanager, contextmanager
from dataclasses import dataclass, field
import json
import os
from pathlib import Path
import threading

from packages.spine.triage import commands as tc
from packages.spine.triage.command_installation_fixture import (
    FictionalCommandInstallation, InstallationDeclaration)
from packages.spine.triage.command_retained_fixture import acquisition_cleanup_complete

PROFILE_ENV = 'SPINE_FICTIONAL_COMMAND_PROFILE'
PROFILE_FORMAT = 'fictional-triage-command/v1'
PROFILE_HOLDS_FORMAT='fictional-triage-holds-command/v2'
HOLDS_PROFILE_FIELDS=frozenset({'holds_initial_key_id','holds_synthetic_material_hex','holds_policy_sha256'})
PROFILE_FIELDS = frozenset({'format', 'tenant_id', 'installation_id',
    'retained_store_id', 'owner_operator_id', 'genesis_epoch', 'purpose',
    'settings_sha256', 'initial_key_id', 'synthetic_material_hex',
    'key_path', 'retained_path'})


class ConfigurationUnavailable(RuntimeError):
    def __init__(self):
        super().__init__('Fictional command installation unavailable.')


class ShutdownPending(RuntimeError):
    def __init__(self):
        super().__init__('Fictional command shutdown pending; in-flight outcome remains unknown.')


class ShutdownUnavailable(RuntimeError):
    def __init__(self):
        super().__init__('Fictional command shutdown unavailable.')


@dataclass(frozen=True, repr=False)
class FictionalProfile:
    declaration: InstallationDeclaration
    key_path: Path
    retained_path: Path


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result: raise ValueError('duplicate field')
        result[key] = value
    return result


def _constant(_value):
    raise ValueError('non-JSON constant')


def _absolute(value):
    if type(value) is not str: raise ConfigurationUnavailable()
    path = Path(value)
    if not path.is_absolute() or str(path) != value or '..' in path.parts:
        raise ConfigurationUnavailable()
    return path


@dataclass(eq=False, repr=False)
class _StartupOwnership:
    """Private, invocation-local resource accounting; never a public receipt."""
    profile_handle: object = None
    profile_complete: bool = True
    store_owner: object = None
    store_complete: bool = True
    store_error: BaseException | None = None
    original: BaseException | None = None
    failures: list = field(default_factory=list)
    failure: BaseException | None = None
    diagnostic_failure: BaseException | None = None
    finished: bool = False

    def discharged_failure(self, error):
        return (self.finished and self.failure is error
                and self.profile_complete is True and self.profile_handle is None
                and self.store_complete is True and self.store_owner is None
                and not self.failures)

    def __repr__(self):
        return '<StartupOwnership private>'


def _raise_startup_failure(error, ownership):
    # The app already holds this exact record. Exception attachment is private
    # diagnostics only; missing/copied/stale attributes never grant app release.
    ownership.original = error
    outgoing = error
    if isinstance(error, Exception):
        outgoing = ShutdownUnavailable() if ownership.failures else ConfigurationUnavailable()
    ownership.failure = outgoing
    ownership.finished = True
    try:
        BaseException.__setattr__(outgoing, '_startup_ownership', ownership)
    except BaseException as secondary:
        ownership.diagnostic_failure = secondary
        # This raising frame and the owning app claim still retain the record.
    raise outgoing from None


def _read_profile(path, *, tenant_id, budget, ownership):
    source = _absolute(path)
    if not source.is_file(): raise ConfigurationUnavailable()
    budget.remaining_ms()
    # An open that fails before returning a handle is conservatively unknown.
    # Native acquisition/return/assignment gaps are not certified by this code.
    ownership.profile_complete = False
    ownership.profile_handle = source.open('rb')
    error = None
    try:
        encoded = ownership.profile_handle.read(tc.SETTINGS['TC-BODY'][1]+1)
    except BaseException as caught:
        error = caught
    try:
        ownership.profile_handle.close()
    except BaseException as caught:
        ownership.failures.append(('profile_close', caught))
        if error is None: error = caught
    else:
        ownership.profile_handle = None
        ownership.profile_complete = True
    if error is not None: raise error
    budget.remaining_ms()
    if len(encoded) > tc.SETTINGS['TC-BODY'][1]: raise ConfigurationUnavailable()
    value = json.loads(encoded.decode('utf-8'), object_pairs_hook=_pairs,
                       parse_constant=_constant)
    if (type(value) is not dict or set(value) not in (PROFILE_FIELDS,PROFILE_FIELDS|HOLDS_PROFILE_FIELDS)
            or any(type(v) is not str for v in value.values())
            or value.get('format') != (PROFILE_HOLDS_FORMAT if set(value)==PROFILE_FIELDS|HOLDS_PROFILE_FIELDS else PROFILE_FORMAT)
            or tc.canonical_uuid(tenant_id) != tenant_id
            or value['tenant_id'] != tenant_id):
        raise ConfigurationUnavailable()
    material = bytes.fromhex(value['synthetic_material_hex'])
    if material.hex() != value['synthetic_material_hex']:
        raise ConfigurationUnavailable()
    declaration = InstallationDeclaration(
        **{name: value[name] for name in ('tenant_id', 'installation_id',
            'retained_store_id', 'owner_operator_id', 'genesis_epoch',
            'purpose', 'settings_sha256', 'initial_key_id')},
        synthetic_bytes=material,
        **({'holds_initial_key_id':value['holds_initial_key_id'],
            'holds_synthetic_bytes':bytes.fromhex(value['holds_synthetic_material_hex']),
            'holds_policy_sha256':value['holds_policy_sha256']} if value['format']==PROFILE_HOLDS_FORMAT else {}))
    if value['format']==PROFILE_HOLDS_FORMAT and declaration.holds_synthetic_bytes.hex()!=value['holds_synthetic_material_hex']:raise ConfigurationUnavailable()
    key_path = _absolute(value['key_path']); retained_path = _absolute(value['retained_path'])
    if source in (key_path, retained_path): raise ConfigurationUnavailable()
    declaration.encoded(key_path, retained_path)
    budget.remaining_ms()
    return FictionalProfile(declaration, key_path, retained_path)


def load_profile(path, *, tenant_id, budget=None):
    """Parse a bounded fictional declaration, with explicit file ownership."""
    ownership = _StartupOwnership()
    try:
        return _read_profile(path, tenant_id=tenant_id,
                             budget=budget or tc.Budget.start(), ownership=ownership)
    except BaseException as error:
        _raise_startup_failure(error, ownership)


class _OwnedService(tc.CommandService):
    def __init__(self, runtime):
        self.runtime = runtime
        super().__init__(runtime.installation, retained=runtime.installation.retained)

    def handle(self, conn, **kwargs):
        # Acquired IN the sync worker, never released by a cancelled ASGI task.
        # A queued worker beginning after shutdown refuses before any handle use.
        with self.runtime.operation():
            return super().handle(conn, **kwargs)


class _OwnedMaintenance(tc.CommandMaintenance):
    def __init__(self, runtime):
        self.runtime = runtime
        self._serial = threading.Lock()
        super().__init__(runtime.installation.retained, keyring=runtime.installation,
            retention_owner_operator_id=runtime.installation.declaration.owner_operator_id)

    def visit(self, conn, *, tenant_id, budget, progress):
        with self.runtime.operation():
            if not self._serial.acquire(timeout=budget.remaining_ms()/1000):
                raise tc.ServiceUnavailable()
            try:
                budget.remaining_ms()
                return super().visit(conn, tenant_id=tenant_id, budget=budget, progress=progress)
            finally:
                self._serial.release()


class CommandRuntime:
    """One process's owner. Public operations are the owned role-specific seam.

    Shutdown stops admission, waits only within the supplied budget, and leaves
    a running operation's handles alone. Its last sync operation closes them
    on exit even if the HTTP task has already disappeared. A pending shutdown
    is neither completed cleanup nor proof that its command rolled back.
    """
    def __init__(self, installation, role):
        if role not in ('api', 'worker'): raise ConfigurationUnavailable()
        if os.environ.get('SPINE_COMMAND_ADMISSION_PROFILE') is not None:
            raise ConfigurationUnavailable()  # No silent unpropagated API/worker selection.
        self.installation = installation
        self._condition = threading.Condition()
        self._state = 'open'; self._active = 0; self._close_started = False
        self.service = _OwnedService(self) if role == 'api' else None
        self.maintenance = _OwnedMaintenance(self) if role == 'worker' else None
        self.holds_service=None
        if role=='api' and installation.declaration.holds_initial_key_id is not None:
            from packages.spine.triage.holds_commands import OwnedHoldsService
            self.holds_service=OwnedHoldsService(self)

    @property
    def state(self):
        with self._condition: return self._state

    @contextmanager
    def operation(self):
        with self._condition:
            if self._state != 'open': raise tc.ServiceUnavailable()
            self._active += 1
        try:
            yield
        finally:
            with self._condition:
                self._active -= 1
                closing = self._claim_close()
                self._condition.notify_all()
            if closing: self._close_owner()

    def _claim_close(self):
        # The short condition section contains no I/O or lifecycle operation.
        if self._state == 'closing' and self._active == 0 and not self._close_started:
            self._close_started = True
            return True
        return False

    def _close_owner(self):
        error = None
        try:
            self.installation.close()
        except BaseException as caught:
            error = caught
        finally:
            with self._condition:
                self._state = 'close_failed' if error is not None else 'closed'
                self._condition.notify_all()
        if isinstance(error, Exception): raise ShutdownUnavailable() from None
        if error is not None: raise error

    def close(self, *, budget=None):
        budget = budget or tc.Budget.start()
        with self._condition:
            if self._state == 'open': self._state = 'closing'
            closing = self._claim_close()
        if closing: self._close_owner()
        with self._condition:
            while self._state == 'closing':
                try: remaining = budget.remaining_ms()/1000
                except tc.ServiceUnavailable: return False
                self._condition.wait(timeout=remaining)
            if self._state == 'close_failed': raise ShutdownUnavailable()
            return self._state == 'closed'


def open_configured(path, *, tenant_id, role, _ownership=None):
    # A caller-supplied record is private and fresh for one app invocation only.
    # Other callers receive diagnostics on the error, not a reusable capability.
    ownership = _StartupOwnership() if _ownership is None else _ownership
    try:
        if role not in ('api', 'worker'): raise ConfigurationUnavailable()
        if os.environ.get('SPINE_COMMAND_ADMISSION_PROFILE') is not None:
            raise ConfigurationUnavailable()  # No silent unpropagated API/worker selection.
        if path is None: return None
        budget = tc.Budget.start()
        profile = _read_profile(path, tenant_id=tenant_id, budget=budget, ownership=ownership)
        ownership.store_complete = False
        try:
            ownership.store_owner = FictionalCommandInstallation.open_existing(
                declaration=profile.declaration, key_path=profile.key_path,
                retained_path=profile.retained_path, budget=budget)
        except BaseException as error:
            # Inspect ONLY this direct trusted acquisition error, before wrapping.
            # This predicate certifies store cleanup, never rollback or PG state.
            ownership.store_error = error
            try:
                ownership.store_complete = acquisition_cleanup_complete(error) is True
            except BaseException as secondary:
                ownership.failures.append(('store_cleanup_evidence', secondary))
            raise
        result = CommandRuntime(ownership.store_owner, role)
        budget.remaining_ms()
        # The runtime owns successful use. Keep the raw owner reference until
        # return so a caught interruption at this boundary can still close it;
        # the app's private record also retains it across an uncertain return.
        return result
    except BaseException as error:
        if ownership.store_owner is not None:
            try:
                ownership.store_owner.close()
            except BaseException as secondary:
                ownership.failures.append(('returned_owner_close', secondary))
            else:
                ownership.store_owner = None
                ownership.store_complete = True
        _raise_startup_failure(error, ownership)


@contextmanager
def configured_runtime(path, *, tenant_id, role):
    owner = open_configured(path, tenant_id=tenant_id, role=role)
    try:
        yield owner
    finally:
        if owner is not None and not owner.close(): raise ShutdownPending()


@asynccontextmanager
async def api_lifespan(app):
    """Own the actual global API app; never clone its route/OpenAPI closure."""
    claim = _claim_api_lifespan(app)
    # No await while opening/publishing: cancellation cannot orphan the result
    # of a detached startup thread. The claim, not the GIL, excludes overlap.
    try:
        owner = open_configured(os.environ.get(PROFILE_ENV),
            tenant_id=os.environ.get('SPINE_TENANT_ID'), role='api',
            _ownership=claim.startup)
    except BaseException as error:
        with _API_LIFESPAN_LOCK:
            if getattr(app.state, '_triage_command_lifespan_claim', None) is claim:
                claim.phase = 'startup_failed'; claim.finalizer_done = True
                app.state.triage_command_status = 'unavailable'
                # No other claim or exception attribute can release this owner.
                # This permits a later explicit invocation, never automatic retry.
                if claim.startup.discharged_failure(error):
                    app.state._triage_command_lifespan_claim = None
        raise
    try:
        with _API_LIFESPAN_LOCK:
            if getattr(app.state, '_triage_command_lifespan_claim', None) is not claim:
                raise ConfigurationUnavailable()
            claim.runtime = owner
            claim.phase = 'unconfigured' if owner is None else 'opened'
            app.state.triage_command_runtime = owner
            app.state.triage_command_service = None if owner is None else owner.service
            app.state.holds_command_service = None if owner is None else owner.holds_service
            app.state.triage_command_status = claim.phase
        yield
    finally:
        with _API_LIFESPAN_LOCK:
            if getattr(app.state, '_triage_command_lifespan_claim', None) is claim:
                claim.phase = 'closing'
                app.state.triage_command_service = None
                app.state.holds_command_service = None
                app.state.triage_command_status = 'stopped'
        try:
            # This synchronous finalizer cannot be cancelled away from its
            # close request. Never hold the transition lock across store I/O.
            if owner is not None and not owner.close(): raise ShutdownPending()
        finally:
            with _API_LIFESPAN_LOCK:
                if getattr(app.state, '_triage_command_lifespan_claim', None) is claim:
                    claim.finalizer_done = True
                    if owner is None or owner.state == 'closed':
                        app.state.triage_command_status = 'unconfigured' if owner is None else 'stopped'
                        app.state._triage_command_lifespan_claim = None
                    else:
                        claim.phase = 'close_failed' if owner.state == 'close_failed' else 'closing'
                        app.state.triage_command_status = 'unavailable' if claim.phase == 'close_failed' else 'stopped'


# One short transition mutex protects claims belonging to individual apps.
# Store opening/closing, operation draining and the lifespan body run outside it.
_API_LIFESPAN_LOCK = threading.Lock()


@dataclass(eq=False, repr=False)
class _ApiLifespanClaim:
    runtime: CommandRuntime | None = None
    phase: str = 'opening'
    finalizer_done: bool = False
    startup: _StartupOwnership = field(default_factory=_StartupOwnership)


def _claim_api_lifespan(app):
    with _API_LIFESPAN_LOCK:
        previous = getattr(app.state, '_triage_command_lifespan_claim', None)
        if previous is not None:
            # A timed-out finalizer may leave a real operation owning closure.
            # Both that closure AND the old finalizer must have ended.
            if (not isinstance(previous, _ApiLifespanClaim)
                    or previous.phase != 'closing' or not previous.finalizer_done
                    or previous.runtime is None or previous.runtime.state != 'closed'):
                raise ConfigurationUnavailable()
        else:
            runtime = getattr(app.state, 'triage_command_runtime', None)
            if runtime is not None and (not isinstance(runtime, CommandRuntime) or runtime.state != 'closed'):
                raise ConfigurationUnavailable()
        claim = _ApiLifespanClaim()
        app.state._triage_command_lifespan_claim = claim
        app.state.triage_command_service = None
        app.state.holds_command_service = None
        app.state.triage_command_runtime = None
        app.state.triage_command_status = 'unavailable'
        return claim


OWNED_PROFILE_ENV='SPINE_COMMAND_ADMISSION_PROFILE'
OWNED_PROFILE_FORMAT='test-only-command-admission/v3'
OWNED_PROFILE_FIELDS=frozenset({'format','tenant_id','installation_id','retained_store_id',
    'owner_operator_id','genesis_epoch','settings_sha256','provider_policy','admission_policy',
    'admission_policy_sha256','profile_generation','predecessor_profile_sha256',
    'storage_purposes','initial_keys','key_path','retained_path'})


def load_owned_profile(path,*,conn,tenant_id,budget,ownership):
    """Explicit existing owned-v3 control factory; never startup reconciliation.

    conn is this acquisition's actual borrowed connection, not a reusable request
    certificate. Each later transaction takes its own caller conn/fence/budget.
    The API/worker service propagation is deliberately not silently substituted.
    """
    from packages.spine.triage.command_admission_installation import OwnedAdmissionInstallation
    from packages.spine.triage.command_admission_policy import (
        PROVIDER_IDENTITY_DIGEST,ADMISSION_POLICY_DIGEST,PROVIDER_POLICY,ADMISSION_POLICY)
    from packages.spine.triage.command_admission_journal import _purpose
    from packages.spine.triage.holds_commands import POLICY_SHA256 as OLD_POLICY_SHA256
    if (type(ownership) is not _StartupOwnership or type(budget) is not tc.Budget
            or ownership.finished or ownership.profile_handle is not None
            or ownership.store_owner is not None or ownership.failures):raise ConfigurationUnavailable()
    source=_absolute(str(path));budget.remaining_ms()
    try:
        ownership.profile_complete=False;ownership.profile_handle=source.open('rb')
        error=None
        try:encoded=ownership.profile_handle.read(tc.SETTINGS['TC-BODY'][1]+1)
        except BaseException as failure:error=failure
        try:ownership.profile_handle.close()
        except BaseException as failure:
            ownership.failures.append(('owned_profile_close',failure))
            if error is None:error=failure
        else:ownership.profile_handle=None;ownership.profile_complete=True
        if error is not None:raise error
        budget.remaining_ms()
        if len(encoded)>tc.SETTINGS['TC-BODY'][1]:raise ConfigurationUnavailable()
        value=json.loads(encoded.decode('utf-8'),object_pairs_hook=_pairs,parse_constant=_constant)
        if (type(value) is not dict or set(value)!=OWNED_PROFILE_FIELDS
                or value['format']!=OWNED_PROFILE_FORMAT or tc.canonical_uuid(tenant_id)!=tenant_id
                or value['tenant_id']!=tenant_id or value['provider_policy']!=PROVIDER_POLICY
                or value['admission_policy']!=ADMISSION_POLICY or value['admission_policy_sha256']!=ADMISSION_POLICY_DIGEST
                or type(value['profile_generation']) is not int or value['profile_generation']<1):raise ConfigurationUnavailable()
        initial=value['initial_keys']
        if type(initial) is not list or not initial:raise ConfigurationUnavailable()
        records={};order=[]
        for row in initial:
            if type(row) is not dict or set(row)!={'purpose','key_id','synthetic_material_hex'}:raise ConfigurationUnavailable()
            if any(type(v) is not str for v in row.values()):raise ConfigurationUnavailable()
            purpose=_purpose(row['key_id'])
            if row['purpose']!=purpose or purpose not in (tc.PURPOSE,'holds-command-binding/v1') or purpose in records:raise ConfigurationUnavailable()
            material=bytes.fromhex(row['synthetic_material_hex'])
            if len(material)!=32 or material.hex()!=row['synthetic_material_hex']:raise ConfigurationUnavailable()
            records[purpose]=(row['key_id'],material);order.append((purpose,row['key_id']))
        if order!=sorted(order) or tc.PURPOSE not in records:raise ConfigurationUnavailable()
        legacy=records[tc.PURPOSE];holds=records.get('holds-command-binding/v1')
        declaration=InstallationDeclaration(**{n:value[n] for n in ('tenant_id','installation_id','retained_store_id',
            'owner_operator_id','genesis_epoch','settings_sha256')},purpose=tc.PURPOSE,
            initial_key_id=legacy[0],synthetic_bytes=legacy[1],
            **({} if holds is None else {'holds_initial_key_id':holds[0],
                'holds_synthetic_bytes':holds[1],'holds_policy_sha256':OLD_POLICY_SHA256}))
        key=_absolute(value['key_path']);retained=_absolute(value['retained_path'])
        if source in (key,retained):raise ConfigurationUnavailable()
        declaration.encoded(key,retained)
        profile={'format':'holds-admission-declaration/v1','generation':value['profile_generation'],
            'provider_kind':'test-only-owned/v1','provider_identity_digest':PROVIDER_IDENTITY_DIGEST,
            'admission_policy_digest':ADMISSION_POLICY_DIGEST,
            'classes':['fictional-j6/v1','holds-operator/v1'],'storage_purposes':value['storage_purposes'],
            'request_purposes':['holds-command-binding/v1','holds-reservation-token/v1'],
            'reservation_protocol':'holds-reservation/v1'}
        ownership.store_complete=False
        try:
            ownership.store_owner=OwnedAdmissionInstallation.open_existing(conn,declaration=declaration,
                profile=profile,key_path=key,retained_path=retained,budget=budget)
        except BaseException as failure:
            ownership.store_error=failure
            ownership.store_complete=acquisition_cleanup_complete(failure) is True
            raise
        current=ownership.store_owner._joint.keys.current_head(budget=budget)
        with ownership.store_owner._joint._owner._transaction(budget,read_only=True):
            intention=ownership.store_owner._joint.keys._lookup(current['anchor_basis']['transition_id'])[0]
        if value['predecessor_profile_sha256']!=intention.value()['old_profile_digest']:raise ConfigurationUnavailable()
        budget.remaining_ms();return ownership.store_owner
    except BaseException as error:
        if ownership.store_owner is not None:
            try:done=ownership.store_owner.close(budget=budget)
            except BaseException as secondary:ownership.failures.append(('close_owned_profile',secondary))
            else:
                if done:ownership.store_owner=None;ownership.store_complete=True
        _raise_startup_failure(error,ownership)


def open_owned_configured(conn,*,tenant_id,budget,ownership,environment=None):
    environment=os.environ if environment is None else environment
    old=environment.get(PROFILE_ENV);new=environment.get(OWNED_PROFILE_ENV)
    if old is not None and new is not None:raise ConfigurationUnavailable()
    if old is not None:raise ConfigurationUnavailable()  # Exact legacy branch uses open_configured.
    if new is None:return None
    return load_owned_profile(new,conn=conn,tenant_id=tenant_id,budget=budget,ownership=ownership)
