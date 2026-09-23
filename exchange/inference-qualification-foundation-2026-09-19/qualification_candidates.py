"""Untrusted qualification candidates: exact values, never runtime authority.

No key, issuer, evaluator, clock, database, environment or provider is read.
All provenance here is application-recorded. A signature is preserved but NOT
verified; neither a hash nor successful parsing grants dispatch or reuse.
The current-generation/withdrawal transaction and authorized verifier are
separate required consumers. These candidates contain no prompt/report text.
"""
from __future__ import annotations

import base64
import binascii
from dataclasses import dataclass, fields
import hashlib
import json
import math
import re
from uuid import UUID


# Parser/storage-resource limits, not evaluation floors, validity duration,
# provider capability policy or key-strength requirements.
MAX_DOCUMENT_BYTES = 65536
MAX_SIGNATURE_BYTES = 16384
MAX_IDENTIFIER_CHARS = 256
_IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/@+~-]{0,255}\Z")
_SHA256 = re.compile(r"[0-9a-f]{64}\Z")
_HOST = re.compile(r"[a-z0-9][a-z0-9.-]{0,252}\Z")
_PATH = re.compile(r"/[A-Za-z0-9_./~-]{0,255}\Z")
_MAX_INT = (1 << 63) - 1
_FORMATS = {
    "manifest": "inference-backend-candidate/v1",
    "qualification": "backend-qualification-candidate/v1",
    "envelope": "unverified-backend-qualification/v1",
}


class CandidateRefused(ValueError):
    """Flat internal validation error; no potentially sensitive value echo."""


def _refuse():
    raise CandidateRefused("Qualification candidate refused.") from None


def _identifier(value):
    if type(value) is not str or not _IDENTIFIER.fullmatch(value):
        _refuse()


def _digest(value):
    if type(value) is not str or not _SHA256.fullmatch(value):
        _refuse()


def _integer(value, minimum=0):
    if type(value) is not int or not minimum <= value <= _MAX_INT:
        _refuse()


def _uuid(value):
    if type(value) is not UUID:
        _refuse()


def _member(value, choices):
    if type(value) is not str or value not in choices:
        _refuse()


def _record(value, cls):
    if type(value) is not cls:
        _refuse()
    value.__post_init__()


@dataclass(frozen=True, slots=True, repr=False)
class ArtifactRef:
    name: str
    version: str
    sha256: str

    def __post_init__(self):
        _identifier(self.name)
        _identifier(self.version)
        _digest(self.sha256)


@dataclass(frozen=True, slots=True, repr=False)
class RequestSettings:
    """Current adapter parameters only; no headers, messages or free JSON.

    Field spelling distinguishes the two actual token-cap wire parameters.
    No omission is filled from an environment/default. These values do not
    authorize an endpoint or change the code egress allowlist/budgets.
    """
    wire: str
    host: str
    port: int
    path: str
    tls: bool
    token_limit_field: str
    token_limit: int
    stream: bool
    include_usage: bool | None
    reasoning_effort: str | None
    first_progress_seconds: int | float
    hard_timeout_seconds: int | float

    def __post_init__(self):
        _member(self.wire, ("anthropic", "openai_compat"))
        if (type(self.host) is not str or not _HOST.fullmatch(self.host)
                or type(self.path) is not str or not _PATH.fullmatch(self.path)):
            _refuse()
        _integer(self.port, 1)
        if self.port > 65535 or type(self.tls) is not bool or self.stream is not True:
            _refuse()
        _integer(self.token_limit, 1)
        _member(self.token_limit_field, ("max_tokens", "max_completion_tokens"))
        for duration in (self.first_progress_seconds, self.hard_timeout_seconds):
            if (type(duration) not in (int, float) or duration <= 0
                    or duration > _MAX_INT or not math.isfinite(duration)):
                _refuse()
        if self.wire == "anthropic":
            if (self.token_limit_field != "max_tokens" or self.include_usage is not None
                    or self.reasoning_effort is not None):
                _refuse()
        else:
            if self.token_limit_field != "max_completion_tokens" or self.include_usage is not True:
                _refuse()
            if self.reasoning_effort is not None:
                _identifier(self.reasoning_effort)


@dataclass(frozen=True, slots=True, repr=False)
class StageScope:
    stage: str
    prompt: ArtifactRef
    schema: ArtifactRef
    settings: RequestSettings
    execution_policy: ArtifactRef
    plan: str = "single"

    def __post_init__(self):
        _member(self.stage, tuple(f"u{i}" for i in range(1, 9)))
        _record(self.prompt, ArtifactRef)
        _record(self.schema, ArtifactRef)
        _record(self.settings, RequestSettings)
        _record(self.execution_policy, ArtifactRef)
        _member(self.plan, ("single",))


@dataclass(frozen=True, slots=True, repr=False)
class BackendManifestCandidate:
    manifest_id: UUID
    version: int
    scope: StageScope
    requested_provider: str
    requested_model_id: str
    requested_model_version: str
    evaluated_model_id: str | None
    evaluated_model_version: str | None
    runtime_id: str | None
    runtime_version: str | None
    identity_evidence: ArtifactRef | None
    execution_boundary: str
    egress_region: str
    provider_retention: ArtifactRef
    capability_profile: ArtifactRef
    policy: ArtifactRef
    inputs_leave_controlled_boundary: bool

    def __post_init__(self):
        _uuid(self.manifest_id)
        _integer(self.version, 1)
        _record(self.scope, StageScope)
        for value in (self.requested_provider, self.requested_model_id,
                      self.requested_model_version, self.egress_region):
            _identifier(value)
        # Unknown is explicit; do not substitute a requested alias/version.
        for value in (self.evaluated_model_id, self.evaluated_model_version,
                      self.runtime_id, self.runtime_version):
            if value is not None:
                _identifier(value)
        if self.identity_evidence is not None:
            _record(self.identity_evidence, ArtifactRef)
        _member(self.execution_boundary, ("on_device", "campus_controlled", "cloud"))
        for value in (self.provider_retention, self.capability_profile, self.policy):
            _record(value, ArtifactRef)
        if type(self.inputs_leave_controlled_boundary) is not bool:
            _refuse()


@dataclass(frozen=True, slots=True, repr=False)
class EvaluationEvidence:
    """References to exact evidence, not an assertion its floors were achieved."""
    corpus: ArtifactRef
    cohort: ArtifactRef
    grading: ArtifactRef
    required_floors: ArtifactRef
    achieved_results: ArtifactRef

    def __post_init__(self):
        for value in (self.corpus, self.cohort, self.grading,
                      self.required_floors, self.achieved_results):
            _record(value, ArtifactRef)


@dataclass(frozen=True, slots=True, repr=False)
class RollbackRef:
    qualification_id: UUID
    generation: int
    manifest_commitment: str

    def __post_init__(self):
        _uuid(self.qualification_id)
        _integer(self.generation, 1)
        _digest(self.manifest_commitment)


@dataclass(frozen=True, slots=True, repr=False)
class QualificationCandidate:
    qualification_id: UUID
    generation: int
    manifest_commitment: str
    evidence: EvaluationEvidence
    issued_at_ms: int
    not_before_ms: int
    expires_at_ms: int
    rollback: RollbackRef | None

    def __post_init__(self):
        _uuid(self.qualification_id)
        _integer(self.generation, 1)
        _digest(self.manifest_commitment)
        _record(self.evidence, EvaluationEvidence)
        for value in (self.issued_at_ms, self.not_before_ms, self.expires_at_ms):
            _integer(value)
        # No lifetime maximum or clock/leeway policy is selected here. Issuance
        # time is retained independently; it is not a current-eligibility test.
        if not self.not_before_ms < self.expires_at_ms:
            _refuse()
        if self.rollback is not None:
            _record(self.rollback, RollbackRef)
            if (self.rollback.qualification_id == self.qualification_id
                    and self.rollback.generation == self.generation):
                _refuse()


@dataclass(frozen=True, slots=True, repr=False)
class UnverifiedSignature:
    """Opaque signature declaration; format/key ref select no trusted issuer."""
    format: str
    key_ref: str
    signature: bytes

    def __post_init__(self):
        _identifier(self.format)
        _identifier(self.key_ref)
        if type(self.signature) is not bytes or not 1 <= len(self.signature) <= MAX_SIGNATURE_BYTES:
            _refuse()


_RECORDS = (ArtifactRef, RequestSettings, StageScope, BackendManifestCandidate,
            EvaluationEvidence, RollbackRef, QualificationCandidate, UnverifiedSignature)


def _wire(value):
    if type(value) in _RECORDS:
        value.__post_init__()
        return {field.name: _wire(getattr(value, field.name)) for field in fields(value)}
    if type(value) is UUID:
        return str(value)
    if type(value) is bytes:
        return base64.b64encode(value).decode("ascii")
    if value is None or type(value) in (str, int, float, bool):
        return value
    _refuse()


def _canonical(value):
    try:
        raw = json.dumps(value, sort_keys=True, separators=(",", ":"),
                         ensure_ascii=True, allow_nan=False).encode("ascii")
    except (ValueError, TypeError, OverflowError, RecursionError, UnicodeError):
        _refuse()
    if len(raw) > MAX_DOCUMENT_BYTES:
        _refuse()
    return raw


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            _refuse()
        result[key] = value
    return result


def _read(raw, kind):
    if type(raw) is not bytes or not 1 <= len(raw) <= MAX_DOCUMENT_BYTES:
        _refuse()
    try:
        value = json.loads(raw, object_pairs_hook=_pairs,
                           parse_constant=lambda _: _refuse())
        if (type(value) is not dict or set(value) != {"format", "provenance", "body"}
                or value["format"] != _FORMATS[kind]
                or value["provenance"] != "application-recorded" or _canonical(value) != raw):
            _refuse()
        return value["body"]
    except (ValueError, TypeError, OverflowError, RecursionError, UnicodeError):
        _refuse()


def _construct(cls, value, conversions=None):
    if type(value) is not dict or set(value) != {field.name for field in fields(cls)}:
        _refuse()
    converted = dict(value)
    for key, convert in (conversions or {}).items():
        converted[key] = convert(converted[key])
    return cls(**converted)


def _uuid_from_wire(value):
    if type(value) is not str:
        _refuse()
    try:
        parsed = UUID(value)
    except ValueError:
        _refuse()
    if str(parsed) != value:
        _refuse()
    return parsed


def _artifact(value):
    return _construct(ArtifactRef, value)


def _scope(value):
    return _construct(StageScope, value, dict(prompt=_artifact, schema=_artifact,
        settings=lambda item: _construct(RequestSettings, item), execution_policy=_artifact))


def _qualification(value):
    return _construct(QualificationCandidate, value, dict(
        qualification_id=_uuid_from_wire,
        evidence=lambda item: _construct(EvaluationEvidence, item, {
            field.name: _artifact for field in fields(EvaluationEvidence)}),
        rollback=lambda item: None if item is None else _construct(RollbackRef, item,
            dict(qualification_id=_uuid_from_wire))))


def manifest_bytes(candidate):
    _record(candidate, BackendManifestCandidate)
    return _canonical(dict(format=_FORMATS["manifest"], provenance="application-recorded",
                           body=_wire(candidate)))


def parse_manifest(raw):
    return _construct(BackendManifestCandidate, _read(raw, "manifest"), dict(
        manifest_id=_uuid_from_wire, scope=_scope,
        identity_evidence=lambda item: None if item is None else _artifact(item),
        provider_retention=_artifact, capability_profile=_artifact, policy=_artifact))


def qualification_signing_bytes(candidate):
    """Exact unsigned payload. Never includes or manufactures a signature."""
    _record(candidate, QualificationCandidate)
    return _canonical(dict(format=_FORMATS["qualification"], provenance="application-recorded",
                           body=_wire(candidate)))


def parse_qualification(raw):
    return _qualification(_read(raw, "qualification"))


def envelope_bytes(candidate, signature):
    _record(candidate, QualificationCandidate)
    _record(signature, UnverifiedSignature)
    return _canonical(dict(format=_FORMATS["envelope"], provenance="application-recorded", body=dict(
        payload=_wire(candidate), signature=_wire(signature))))


def parse_envelope(raw):
    body = _read(raw, "envelope")
    if type(body) is not dict or set(body) != {"payload", "signature"}:
        _refuse()
    value = body["signature"]
    if type(value) is not dict or set(value) != {"format", "key_ref", "signature"}:
        _refuse()
    encoded = value["signature"]
    if type(encoded) is not str or len(encoded) > 4 * ((MAX_SIGNATURE_BYTES + 2) // 3):
        _refuse()
    try:
        decoded = base64.b64decode(encoded, validate=True)
    except (ValueError, binascii.Error):
        _refuse()
    if base64.b64encode(decoded).decode("ascii") != encoded:
        _refuse()
    signature = UnverifiedSignature(value["format"], value["key_ref"], decoded)
    return _qualification(body["payload"]), signature


def _commit(kind, raw):
    return hashlib.sha256(f"libration/{_FORMATS[kind]}\0".encode("ascii") + raw).hexdigest()


def manifest_commitment(candidate):
    return _commit("manifest", manifest_bytes(candidate))


def qualification_commitment(candidate):
    return _commit("qualification", qualification_signing_bytes(candidate))


def envelope_commitment(candidate, signature):
    return _commit("envelope", envelope_bytes(candidate, signature))


def require_manifest_binding(candidate, manifest):
    """Check exact structural linkage only. Returns no eligible/qualified value."""
    _record(candidate, QualificationCandidate)
    if candidate.manifest_commitment != manifest_commitment(manifest):
        _refuse()
