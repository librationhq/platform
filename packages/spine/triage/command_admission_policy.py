"""Proposed closed source pins; STATIC/UNRUN, not runtime admission.

The records named in INITIAL-INTERFACE.json are independently reviewable source
policy, not a founder grant. No caller can register another digest/provider.
This helper creates no owner, key, profile, capability, ready row or permission.
Generation-zero legacy profiles continue their existing exact dispatch outside
this positive-generation helper. No existing journal/consumer is changed here.
"""

PROVIDER_IDENTITY_DIGEST = "b370775707aa981280c8486702ee4dd51d96a905e8b7f44cf560372e7907bf0c"
ADMISSION_POLICY_DIGEST = "5a84fbee3e4f259da535f23f7dcbfa5cb6751343aad6fd00ac69eb69e3fa3e7d"
PROVIDER_POLICY = "test-only-journal/v1"
ADMISSION_POLICY = "holds-operator/v1"

_FIELDS = frozenset(("format", "generation", "provider_kind",
                     "provider_identity_digest", "admission_policy_digest",
                     "classes", "storage_purposes", "request_purposes",
                     "reservation_protocol"))
_CLASSES = frozenset(("fictional-j6/v1", "holds-operator/v1"))
_PURPOSES = frozenset(("triage-command-binding/v1", "holds-command-binding/v1",
                       "holds-reservation-token/v1"))
_REQUIRED_REQUESTS = frozenset(("holds-command-binding/v1",
                               "holds-reservation-token/v1"))


class PolicySourceUnavailable(Exception):
    """Internal fixed refusal, not a public error envelope or cause channel."""
    def __init__(self):
        super().__init__("Command policy source unavailable.")


def _refuse():
    raise PolicySourceUnavailable()


def validate_proposed_profile_pins(profile):
    """Check the exact selected positive-generation software source binding.

    Input is the unchanged nine-field canonical profile from 5850. Fields keep
    that contract; supported class reductions and storage-only legacy triage
    obligations remain representable. Return None deliberately: a successful
    comparison is neither current-state verification nor an admitted profile.

    The trusted owner must still prove source adoption, exact immutable original
    declaration, installed catalog, actual provider/lease ownership, current
    P/K/R readiness, transaction/fence/budget and per-request/domain authority.
    Do not call this helper as a replacement for any of those checks.
    """
    if (type(profile) is not dict
            or any(type(key) is not str for key in profile)
            or set(profile) != _FIELDS):
        _refuse()
    for name, expected in (("format", "holds-admission-declaration/v1"),
                           ("provider_kind", "test-only-owned/v1"),
                           ("reservation_protocol", "holds-reservation/v1")):
        if type(profile[name]) is not str or profile[name] != expected:
            _refuse()
    if type(profile["generation"]) is not int or profile["generation"] < 1:
        _refuse()
    for name, expected in (("provider_identity_digest", PROVIDER_IDENTITY_DIGEST),
                           ("admission_policy_digest", ADMISSION_POLICY_DIGEST)):
        if type(profile[name]) is not str or profile[name] != expected:
            _refuse()
    for name in ("classes", "storage_purposes", "request_purposes"):
        value = profile[name]
        if (type(value) is not list or not value
                or any(type(item) is not str for item in value)
                or value != sorted(set(value))):
            _refuse()
    if not set(profile["classes"]) <= _CLASSES:
        _refuse()
    if not (set(profile["request_purposes"]) <= set(profile["storage_purposes"])
            <= _PURPOSES):
        _refuse()
    if not _REQUIRED_REQUESTS <= set(profile["request_purposes"]):
        _refuse()
    return None
