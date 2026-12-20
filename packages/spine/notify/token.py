"""§5.6 lock 1 of 3 — the TYPE lock, and an honest account of it.

*"`dispatch()` accepts only an `ApprovalToken` constructible solely from
a persisted approval row — unreachable states over discipline."*

**WHAT THIS ACTUALLY ACHIEVES, SAID PLAINLY, because the repo's own
convention is to state what a guard does rather than let a claim read as
more than it is** (`understand/pipeline.py`: *"said plainly rather than
left to read as a live guard"*):

Python cannot make a state unreachable. `object.__new__(ApprovalToken)`
skips `__init__` entirely, and anything willing to name a module-private
can forge one. **So the honest claim is narrower than the law's phrasing
and this module makes it instead:** every ORDINARY way to produce a
token fails — from request data, from a dict, as a test shortcut, or by
a refactor that constructs one inline — so **holding a token means a row
was read**, and a forgery has to be a DELIBERATE BYPASS.

**THE BYPASSES ARE MORE NUMEROUS THAN THE TWO NAMED ABOVE, and this
list is not exhaustive either.** A door found: a subclass overriding
`__post_init__`; a `pickle` round-trip plus `object.__setattr__`;
re-invoking `__init__` on an existing token, which writes every field
BEFORE the refusal raises, so a swallowed `ValueError` leaves a re-keyed
"frozen" token; and `replace(tok, _issued=_ISSUED, ...)` — which the
interpreter's own message ("InitVar '_issued' must be specified with
replace()") tells a developer how to write. All are loud in review, so
the claim above survives them; **saying "two escapes" would let this
read as a closed set, and it is not one.**

**That is enough because the type lock was never the whole defence.**
§5.6 specifies THREE locks, and a forged token is useless against the
other two: the schema lock (`notices.approval_id` + `0004`'s
`approval_before_flight` CHECK) refuses an in-flight notice with no real
approval row, and the action-plane lock re-verifies against the database
before any provider call. Claiming this one is "unforgeable" would be
exactly the kind of careful-sounding falsehood that cost the criteria
slice five review rounds.
"""
from __future__ import annotations

import hashlib
import json
import math
import uuid
from collections.abc import Mapping
from contextlib import contextmanager
from dataclasses import InitVar, dataclass, field
from types import MappingProxyType
from unittest.mock import NonCallableMock as _NonCallableMock

try:
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
    _TX_IDLE = _PgTransactionStatus.IDLE
    _TX_INTRANS = _PgTransactionStatus.INTRANS
except ImportError:  # pragma: no cover — stdlib-only zero-DB test runs
    _PgTransactionStatus = None
    _TX_IDLE = None
    _TX_INTRANS = None

from packages.spine.reasons import normalize_db_uuid, require_canonical_uuid
from packages.spine.tenancy import assert_session_tenant

_UNSET = object()

#: Structural bounds on signed policy trees so cyclic or pathologically deep /
#: wide / huge-integer payloads fail closed with `ValueError` rather than
#: `RecursionError` or unbounded integer string conversion.
_MAX_POLICY_DEPTH = 64
_MAX_POLICY_NODES = 10_000
_MAX_INT_DIGITS = 4300
_MAX_INT_ABS = 10**_MAX_INT_DIGITS - 1
_MAX_INT_BITS = _MAX_INT_ABS.bit_length()


def _is_unittest_mock(obj: object) -> bool:
    """True only for `unittest.mock` stand-ins used by offline unit tests.

    Inspects C-level `type(obj)` rather than `isinstance(obj, _NonCallableMock)`
    so a spoofed or exploding `@property def __class__` cannot bypass health
    guards or leak arbitrary exceptions.
    """
    return issubclass(type(obj), _NonCallableMock)


def _check_conn_flag(val: object, *, label: str) -> None:
    """Fail closed when a connection or cursor health flag (`closed`, `broken`)
    is truthy (`True`, or non-zero `int` such as `closed=1`) or carries an
    unexpected non-bool/non-int type."""
    t = type(val)
    if t is bool:
        if val:
            raise RuntimeError(f"database connection is {label}")
        return
    if t is int:
        if val != 0:
            raise RuntimeError(f"database connection is {label}")
        return
    if _is_unittest_mock(val):
        return
    raise RuntimeError(
        f"database connection {label} flag has unexpected type {t.__name__!r}"
    )


def _get_closed(obj: object) -> object:
    return obj.closed


def _type_closed(cls: type) -> object:
    return getattr(cls, "closed", _UNSET)


def _get_broken(obj: object) -> object:
    return obj.broken


def _type_broken(cls: type) -> object:
    return getattr(cls, "broken", _UNSET)


def _get_info(obj: object) -> object:
    return obj.info


def _type_info(cls: type) -> object:
    return getattr(cls, "info", _UNSET)


def _get_autocommit(obj: object) -> object:
    return obj.autocommit


def _type_autocommit(cls: type) -> object:
    return getattr(cls, "autocommit", _UNSET)


def _get_connection(obj: object) -> object:
    return obj.connection


def _type_connection(cls: type) -> object:
    return getattr(cls, "connection", _UNSET)


def _type_getattr(cls: type) -> object:
    return getattr(cls, "__getattr__", _UNSET)


def _read_optional_attr(
    obj: object,
    reader,
    on_type,
    attr_name: str,
    default: object,
    *,
    label: str,
) -> object:
    """Read an attribute fail-closed so exploding getters (raising either a
    non-`AttributeError` exception OR `AttributeError` on a declared property,
    descriptor, slot, or custom `__getattr__`) raise `RuntimeError` instead of
    escaping or silently falling back to `default`."""
    try:
        return reader(obj)
    except AttributeError as exc:
        cls = type(obj)
        try:
            declared = (
                on_type(cls) is not _UNSET
                or attr_name in dir(cls)
                or (not _is_unittest_mock(obj) and _type_getattr(cls) is not _UNSET)
            )
        except Exception as type_exc:
            raise RuntimeError(
                f"database {label} could not be read; "
                "refusing to operate on an unreadable connection state"
            ) from type_exc
        if declared:
            raise RuntimeError(
                f"database {label} could not be read; "
                "refusing to operate on an unreadable connection state"
            ) from exc
        return default
    except Exception as exc:
        raise RuntimeError(
            f"database {label} could not be read; "
            "refusing to operate on an unreadable connection state"
        ) from exc


def _inspect_conn_status(conn: object):
    """Validate connection health (`closed`, `broken`, `info`,
    `transaction_status`) fail-closed and return exact `_PgTransactionStatus`
    (`IDLE` or `INTRANS`) when present, or `None` only for lightweight offline
    test stubs lacking `.info` (or unconfigured `unittest.mock` doubles).

    Uses strict pointer identity (`type(tx_status) is _PgTransactionStatus` and
    `is _TX_IDLE` / `is _TX_INTRANS`), never `IntEnum` `==`, so `0`/`False`,
    `int` subclasses, and metaclass `__eq__` spoofers cannot fail open.
    """
    if conn is None:
        raise RuntimeError("database connection is required")
    _check_conn_flag(
        _read_optional_attr(
            conn, _get_closed, _type_closed, "closed", False,
            label="connection closed flag",
        ),
        label="closed",
    )
    _check_conn_flag(
        _read_optional_attr(
            conn, _get_broken, _type_broken, "broken", False,
            label="connection broken flag",
        ),
        label="broken",
    )
    info = _read_optional_attr(
        conn, _get_info, _type_info, "info", _UNSET,
        label="connection info",
    )
    if info is _UNSET:
        autocommit = _read_optional_attr(
            conn, _get_autocommit, _type_autocommit, "autocommit", _UNSET,
            label="connection autocommit flag",
        )
        if autocommit is not _UNSET and not _is_unittest_mock(autocommit):
            raise RuntimeError(
                "database connection carries autocommit without info; "
                "refusing to operate on an unreadable connection state"
            )
        return None
    if info is None:
        raise RuntimeError(
            "database connection info is None; refusing to operate on an "
            "unreadable connection state"
        )
    try:
        tx_status = info.transaction_status
    except Exception as exc:
        raise RuntimeError(
            "database connection info transaction_status could not be read; "
            "refusing to operate on an unreadable connection state"
        ) from exc
    if _PgTransactionStatus is not None and type(tx_status) is _PgTransactionStatus:
        if tx_status is _TX_IDLE:
            return _TX_IDLE
        if tx_status is _TX_INTRANS:
            return _TX_INTRANS
        raise RuntimeError(
            f"database connection transaction_status is {tx_status.name!r} "
            "(expected IDLE or INTRANS)"
        )
    if _is_unittest_mock(tx_status):
        return None
    raise RuntimeError(
        "database connection transaction_status has unexpected type "
        f"{type(tx_status).__name__!r}"
    )


def _inspect_cursor_health(cur: object) -> None:
    """Fail closed when a caller-supplied cursor or its underlying connection
    is missing, closed, broken, or in an invalid transaction state."""
    if cur is None:
        raise RuntimeError("database cursor is required")
    _check_conn_flag(
        _read_optional_attr(
            cur, _get_closed, _type_closed, "closed", False,
            label="cursor closed flag",
        ),
        label="cursor closed",
    )
    conn = _read_optional_attr(
        cur, _get_connection, _type_connection, "connection", _UNSET,
        label="cursor connection",
    )
    if conn is _UNSET:
        return
    if conn is None:
        raise RuntimeError(
            "database cursor connection is None; refusing to operate on an "
            "unreadable connection state"
        )
    _inspect_conn_status(conn)


def _require_canonical_uuid_safe(value: object, *, field: str) -> str:
    """Require an exact `str` or exact `uuid.UUID` and return canonical
    lowercase hyphenated RFC-4122 text without ever calling `__repr__`/`__str__`
    on untrusted subclasses or arbitrary objects, and rejecting forged
    `object.__new__(uuid.UUID)` instances with missing/non-int/out-of-range
    `int` attributes."""
    t = type(value)
    if t is uuid.UUID:
        raw_int = getattr(value, "int", _UNSET)
        if type(raw_int) is not int or not (0 <= raw_int < (1 << 128)):
            raise ValueError(
                f"{field} must be a valid initialized uuid.UUID "
                "(128-bit integer required)"
            )
        return str(uuid.UUID(int=raw_int))
    if t is not str:
        raise ValueError(
            f"{field} must be a valid UUID (exact str or uuid.UUID), "
            f"got {t.__name__!r}"
        )
    return require_canonical_uuid(value, field=field)


@contextmanager
def _read_only_tx_if_idle(conn):
    """Validate connection health (`closed`/`broken`/`info`/`transaction_status`)
    and, on a default psycopg3 `autocommit=False, IDLE` connection, wrap reads
    in `conn.transaction()` + `SET TRANSACTION READ ONLY` so neither success
    nor `ValueError` leaks an uncommitted `INTRANS` transaction."""
    tx_status = _inspect_conn_status(conn)
    if _TX_IDLE is not None and tx_status is _TX_IDLE:
        try:
            autocommit = conn.autocommit
        except Exception as exc:
            raise RuntimeError(
                "database connection autocommit flag could not be read; "
                "refusing to assume autocommit mode"
            ) from exc
        t_ac = type(autocommit)
        if autocommit is False or (t_ac is int and autocommit == 0):
            with conn.transaction():
                with conn.cursor() as cur:
                    cur.execute("SET TRANSACTION READ ONLY")
                yield
            return
        if (
            autocommit is True
            or (t_ac is int and autocommit != 0)
            or _is_unittest_mock(autocommit)
        ):
            yield
            return
        raise RuntimeError(
            "database connection autocommit flag has unexpected type "
            f"{t_ac.__name__!r}"
        )
    yield


def _check_json_string(value: str, *, path: str = "") -> str:
    """Validate an exact `str` against PostgreSQL JSONB / UTF-8 rules:
    no NUL bytes (`\\x00`) and no lone UTF-16 surrogates (matches
    `route/apply.py::_check_json_string`)."""
    if type(value) is not str:
        raise ValueError(
            f"addition policy field {path!r} must be an exact str, got "
            f"{type(value).__name__!r}")
    if "\x00" in value:
        raise ValueError(
            f"addition policy field {path!r} must not contain NUL characters")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError(
            f"addition policy field {path!r} must be valid UTF-8 "
            "(lone surrogates are refused)") from exc
    return value


def _check_json_int(value: int, *, path: str = "") -> int:
    """Reject oversized integers fast via `bit_length()` before any
    decimal/JSON conversion."""
    bits = value.bit_length()
    if bits > _MAX_INT_BITS or (
            bits == _MAX_INT_BITS and abs(value) > _MAX_INT_ABS):
        raise ValueError(
            f"addition policy field {path!r} integer exceeds "
            f"{_MAX_INT_DIGITS} decimal digits")
    return value

#: The capability `ApprovalToken.__init__` demands. Module-private, held
#: only by `load_token`. Its identity is the whole mechanism.
_ISSUED = object()

#: `0006`: `kind IN ('case','addition_policy')` — the tagged union
#: curing X-3, read from the ratified CHECK rather than restated as a
#: preference. `policy_shape` there says policy is present exactly when
#: `kind='addition_policy'`; *"the case token carries none — its digest
#: IS the frozen set."*
KINDS = ("case", "addition_policy")


@dataclass(frozen=True)
class ApprovalToken:
    """A capability that exists only because a persisted row was read.

    `_issued` is first and has no default, so every construction that
    does not name it raises `TypeError` before any field is even
    considered — which is what makes the ordinary paths fail rather
    than merely validate.
    """
    #: **AN `InitVar`, NOT A FIELD — and a door proved why.** Stored as
    #: a field, the module-private capability became a PUBLIC ATTRIBUTE
    #: of every token this module hands out, and `dataclasses.replace`
    #: — stdlib, idiomatic, and indistinguishable from maintenance in a
    #: diff — re-keyed a real token to any digest, tenant or approval:
    #:
    #:     replace(tok, digest=b"\xff"*32)   → a VALID token, measured
    #:     ApprovalToken(**vars(tok) | {...}) → a VALID token, measured
    #:
    #: That falsified this module's own headline sentence ("a forgery
    #: has to be deliberate and visible in a diff") in the way that
    #: mattered: the easiest forgery was ONE STDLIB CALL and needed no
    #: module-private at all. **A NARROWER CLAIM THAT IS STILL WIDER
    #: THAN THE CODE IS THE FAILURE MODE THIS MODULE SAID IT WAS
    #: AVOIDING, ONE RUNG DOWN.**
    #:
    #: As an `InitVar` the capability is passed to `__post_init__` and
    #: never stored: `vars(token)` does not contain it, and
    #: `dataclasses.replace` REFUSES ("InitVar '_issued' must be
    #: specified with replace()") — both measured.
    _issued: InitVar[object]
    tenant_id: str
    approval_id: str
    token_id: str
    kind: str
    digest: bytes
    #: **`frozen=True` DID NOT FREEZE THIS, and a door rewrote a named
    #: human's signed terms with plain item assignment** — no
    #: module-private, no `object.__setattr__`, no `dataclasses` call:
    #:
    #:     tok.policy["tolerance_bands"] = {"members": 100000}
    #:     tok.policy["expiry"] = "2099-01-01"
    #:
    #: `_assert_union` never runs again and the digest never covered it.
    #: **That is F1's scenario one field over, on the field carrying the
    #: authorization's LIMITS, and easier than the `replace()` route F1
    #: was cured for.** Frozen dataclasses freeze BINDINGS, not the
    #: objects bound — and `frozen=True` beside a confident docstring is
    #: exactly what makes a reviewer wave it through.
    #:
    #: `repr=False` because a traceback in a send worker would otherwise
    #: print an authorization's contents.
    policy: Mapping | None = field(default=None, repr=False)

    def __post_init__(self, _issued):
        if _issued is not _ISSUED:
            raise ValueError(
                "an ApprovalToken is issued by `load_token`, from a "
                "persisted approval row — §5.6's first lock")
        _assert_digest(self.digest)
        if type(self.digest) is not bytes:
            object.__setattr__(self, "digest", bytes(self.digest))
        _assert_union(self.kind, self.policy)
        if self.policy is not None:
            # Deep-frozen at construction: nested mappings too, since a
            # door reached the LIMITS through `policy["tolerance_bands"]`
            # and not through `policy` itself.
            object.__setattr__(self, "policy", _deep_freeze(self.policy))

    def __hash__(self) -> int:
        return hash((
            self.tenant_id,
            self.approval_id,
            self.token_id,
            self.kind,
            bytes(self.digest),
            _freeze_for_hash(self.policy),
        ))


def _materialize_json_policy(policy, *, allow_frozen: bool = False) -> dict:
    """Materialize an addition policy ONCE into exact built-in plain JSON
    types (`dict`/`list`/`str`/`int`/`float`/`bool`/`None`).

    Rejects every subclass (`dict`/`list`/`str`/`int`/`float`/`bool`),
    non-`str` mapping keys, NaN/Inf floats, cyclic containers, and excessive
    depth/node counts with `ValueError` (never `RecursionError`) so
    `_assert_union`, `commit_policy`, `approver_ref` verification, and
    `json.dumps` all read one immutable private snapshot (#3234)."""
    if not (type(policy) is dict or (allow_frozen and type(policy) is MappingProxyType)):
        raise ValueError(
            f"an addition policy is a plain dict of the terms §5.6 says the "
            f"named human signs, not a {type(policy).__name__}")
    ancestors: set[int] = set()
    visited = 0

    def _walk(value, path: str, depth: int):
        nonlocal visited
        visited += 1
        if visited > _MAX_POLICY_NODES:
            raise ValueError(
                f"addition policy field {path!r} exceeds maximum node budget "
                f"({_MAX_POLICY_NODES})")
        if depth > _MAX_POLICY_DEPTH:
            raise ValueError(
                f"addition policy field {path!r} exceeds maximum nesting "
                f"depth ({_MAX_POLICY_DEPTH})")
        t = type(value)
        if value is None or t is bool:
            return value
        if t is int:
            return _check_json_int(value, path=path)
        if t is str:
            return _check_json_string(value, path=path)
        if t is float:
            if not math.isfinite(value):
                raise ValueError(
                    f"addition policy field {path!r} carries a non-finite "
                    f"float ({value!r})")
            return value
        if t is dict or (allow_frozen and t is MappingProxyType):
            oid = id(value)
            if oid in ancestors:
                raise ValueError(
                    f"addition policy field {path!r} contains a cyclic "
                    "reference")
            ancestors.add(oid)
            try:
                out: dict[str, object] = {}
                for k, v in value.items():
                    if type(k) is not str:
                        raise ValueError(
                            f"addition policy field {path!r} carries a "
                            f"non-string key ({type(k).__name__})")
                    _check_json_string(k, path=path or "<root>")
                    child_path = f"{path}.{k}" if path else k
                    out[k] = _walk(v, child_path, depth + 1)
                return out
            finally:
                ancestors.remove(oid)
        if t is list or (allow_frozen and t is tuple):
            oid = id(value)
            if oid in ancestors:
                raise ValueError(
                    f"addition policy field {path!r} contains a cyclic "
                    "reference")
            ancestors.add(oid)
            try:
                return [
                    _walk(v, f"{path}[{idx}]", depth + 1)
                    for idx, v in enumerate(value)
                ]
            finally:
                ancestors.remove(oid)
        raise ValueError(
            f"addition policy field {path!r} carries unsupported type "
            f"{t.__name__!r}: signed policy terms must be exact built-in "
            "JSON values")

    return _walk(policy, "", 0)


def _deep_freeze(value):
    """Make a signed policy unwritable, at every depth, rejecting subclasses,
    non-`str` mapping keys, non-finite floats, cycles, and excessive depth.

    A shallow `MappingProxyType` would still expose a mutable
    `tolerance_bands` — which is the exact level a door reached."""
    ancestors: set[int] = set()
    visited = 0

    def _walk(node, path: str, depth: int):
        nonlocal visited
        visited += 1
        if visited > _MAX_POLICY_NODES:
            raise ValueError(
                f"addition policy field {path!r} exceeds maximum node budget "
                f"({_MAX_POLICY_NODES})")
        if depth > _MAX_POLICY_DEPTH:
            raise ValueError(
                f"addition policy field {path!r} exceeds maximum nesting "
                f"depth ({_MAX_POLICY_DEPTH})")
        t = type(node)
        if node is None or t is bool or t is bytes:
            return node
        if t is int:
            return _check_json_int(node, path=path)
        if t is str:
            return _check_json_string(node, path=path)
        if t is float:
            if not math.isfinite(node):
                raise ValueError(
                    f"addition policy field {path!r} carries a non-finite "
                    f"float ({node!r})")
            return node
        if t is bytearray:
            return bytes(node)
        if t is dict or t is MappingProxyType:
            oid = id(node)
            if oid in ancestors:
                raise ValueError(
                    f"addition policy field {path!r} contains a cyclic "
                    "reference")
            ancestors.add(oid)
            try:
                frozen: dict[str, object] = {}
                for k, v in node.items():
                    if type(k) is not str:
                        raise ValueError(
                            f"addition policy field {path!r} carries a "
                            f"non-string key ({type(k).__name__})")
                    _check_json_string(k, path=path or "<root>")
                    child_path = f"{path}.{k}" if path else k
                    frozen[k] = _walk(v, child_path, depth + 1)
                return MappingProxyType(frozen)
            finally:
                ancestors.remove(oid)
        if t is list or t is tuple:
            oid = id(node)
            if oid in ancestors:
                raise ValueError(
                    f"addition policy field {path!r} contains a cyclic "
                    "reference")
            ancestors.add(oid)
            try:
                return tuple(
                    _walk(v, f"{path}[{idx}]", depth + 1)
                    for idx, v in enumerate(node)
                )
            finally:
                ancestors.remove(oid)
        if t is set or t is frozenset:
            oid = id(node)
            if oid in ancestors:
                raise ValueError(
                    f"addition policy field {path!r} contains a cyclic "
                    "reference")
            ancestors.add(oid)
            try:
                return frozenset(
                    _walk(v, f"{path}{{}}", depth + 1) for v in node
                )
            finally:
                ancestors.remove(oid)
        raise ValueError(
            f"addition policy field {path!r} carries unsupported type "
            f"{t.__name__!r}")

    return _walk(value, "", 0)


def _freeze_for_hash(value):
    """Turn a deep-frozen policy value into a deterministic hashable structure
    consistent with `==` (order-independent for mappings and sets, preserving
    Python's numeric equality)."""
    t = type(value)
    if t is MappingProxyType or t is dict:
        return (
            "mapping",
            frozenset((_freeze_for_hash(k), _freeze_for_hash(v))
                      for k, v in value.items()),
        )
    if t is tuple or t is list:
        return ("seq", tuple(_freeze_for_hash(v) for v in value))
    if t is frozenset or t is set:
        return ("set", frozenset(_freeze_for_hash(v) for v in value))
    if t is bytearray:
        return bytes(value)
    return value


def _assert_digest(digest) -> None:
    """**NOT `is None` — the exact class this repo already corrected.**
    `criteria/people.py` carries the ruling: a referee testing `is None`
    accepted an EMPTY value that says nothing about itself. Here
    `digest=b""` sailed past a guard whose own sentence was *"a token
    over nothing binds nothing"* — measured by a door, and the same
    defect one module over.
    """
    t = type(digest)
    if (t is not bytes and t is not bytearray) or len(digest) == 0:
        raise ValueError(
            "a token's digest is the recipient SET it attests; an empty "
            "or non-binary digest binds nothing, and §5.6 makes this "
            "commitment the crown jewel's proof property")


#: §5.6, VERBATIM, on what the named human signs when they sign an
#: addition policy: *"an explicit **AdditionPolicyToken** — criteria
#: version + tolerance bands + template + expiry + revocation + the
#: approver's identity"*. **A literal list is lawful here because it is
#: a QUOTATION of the law**, not a hand-made roster.
ADDITION_POLICY_FIELDS = ("criteria_version", "tolerance_bands",
                          "template", "expiry", "revocation",
                          "approver_ref")


def _is_empty_policy_value(value: object) -> bool:
    """True when a signed policy field is absent or an empty container/string,
    without ever invoking `__eq__` on untrusted values. Scalar `0` and `False`
    remain lawful."""
    if value is None:
        return True
    t = type(value)
    if (
        t is str
        or t is tuple
        or t is list
        or t is dict
        or t is MappingProxyType
        or t is set
        or t is frozenset
        or t is bytes
        or t is bytearray
    ):
        return len(value) == 0
    return False


def _assert_union(kind: str, policy) -> None:
    """`0006`'s `policy_shape`, enforced where the value is BUILT.

    **A TYPE'S CLAIM MUST BE ENFORCED AT CONSTRUCTION.** The CHECK
    constraint alone would let a caller hold the impossible combination
    in memory and learn only at the INSERT — and an addition token
    without its bands is an authorization whose limits nobody wrote
    down, which is worse than a refusal.
    """
    if type(kind) is not str:
        raise ValueError(
            f"token kind must be an exact str in {KINDS} (0006's CHECK), "
            f"got {type(kind).__name__!r}")
    if kind not in KINDS:
        raise ValueError(f"{kind!r} is not one of {KINDS} (0006's CHECK)")
    if (kind == "addition_policy") != (policy is not None):
        raise ValueError(
            f"kind={kind!r} with policy="
            f"{'a policy' if policy is not None else 'none'}: "
            f"0006's policy_shape CHECK says a policy is present exactly "
            f"when kind='addition_policy' — the case token's digest IS "
            f"the frozen set and carries none")
    if kind != "addition_policy":
        return
    # **THE COMMENT ABOVE SPECIFIED A GUARD THE CODE DID NOT IMPLEMENT.**
    # It said an addition token without its bands is *"an authorization
    # whose limits nobody wrote down, which is worse than a refusal"* —
    # and then checked only `policy is not None`, so a door issued
    # `policy={}` and loaded it as a live capability, and issued one
    # whose expiry was already past. **In this repo a comment is a
    # specification.** §5.6 names what the human signs; every one of
    # those is required, because this is the object *"every
    # living-audience ADDITION validates against"* and an empty policy
    # is unbounded addition authority.
    if type(policy) is not dict:
        raise ValueError(
            f"an addition policy is a mapping of the terms §5.6 says the "
            f"named human signs, not a {type(policy).__name__}")
    # **THE FIRST CURE FOR THIS RE-CREATED THE DEFECT ONE RUNG DOWN,
    # TWELVE LINES BELOW A COMMENT SAYING NOT TO.** `_assert_digest`
    # says "NOT `is None` — the exact class this repo already
    # corrected", and that ruling in `criteria/people.py` is about `{}`
    # SPECIFICALLY. This referee then tested `is None or == ""` and a
    # door issued a live addition policy with `tolerance_bands={}` —
    # verbatim the sentence this module failed to implement the first
    # time: *"an authorization whose limits nobody wrote down, which is
    # worse than a refusal."* The scenario is not hostile: a console
    # serializing an untouched bands widget sends `{}`.
    #
    # Scalar `0`/`False` stay lawful — a zero tolerance band is a
    # meaningful bound, and refusing it would be the other error.
    missing = [f for f in ADDITION_POLICY_FIELDS
               if _is_empty_policy_value(policy.get(f))]
    if missing:
        raise ValueError(
            f"this addition policy omits {missing}; §5.6 says the named "
            f"human signs criteria version + tolerance bands + template "
            f"+ expiry + revocation + the approver's identity, and a "
            f"policy missing any of them is an authorization whose "
            f"limits nobody wrote down")


def commit_policy(policy: Mapping) -> bytes:
    """A commitment to the terms the named human signed.

    §5.6 makes the AdditionPolicyToken's HASH the thing every
    living-audience addition validates against — *"never the case
    token's frozen digest"*. So it needs a hash OF ITS OWN TERMS, and
    the first version had none: it reused the approval's frozen-set
    digest for both kinds, which is the one value the law names as
    forbidden here.

    Committed over §5.6's OWN six terms in the law's order, each
    length-prefixed by `commit_fields`, so a retuned band or a moved
    expiry breaks the hash exactly as a retuned threshold breaks the
    snapshot's.
    """
    clean = _materialize_json_policy(policy, allow_frozen=True)
    missing = [f for f in ADDITION_POLICY_FIELDS if f not in clean]
    if missing:
        raise ValueError(
            f"this addition policy omits {missing}; §5.6 says the named "
            f"human signs criteria version + tolerance bands + template "
            f"+ expiry + revocation + the approver's identity")
    return commit_fields(tuple(
        json.dumps(
            clean[f], sort_keys=True, separators=(",", ":"), allow_nan=False,
        ).encode()
        for f in ADDITION_POLICY_FIELDS))


def issue_token(conn, *, tenant_id: str, approval_id: str, kind: str,
                policy: dict | None = None) -> str:
    """Persist a token against an existing approval; return its id.

    The union is checked HERE, before the INSERT, so the caller gets the
    law's sentence rather than a constraint-violation traceback.
    """
    tenant_id = _require_canonical_uuid_safe(tenant_id, field="tenant_id")
    _inspect_conn_status(conn)
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        canonical_approval_id = _require_canonical_uuid_safe(
            approval_id, field="approval_id")
        if type(kind) is not str:
            raise ValueError(
                f"token kind must be an exact str in {KINDS} (0006's CHECK), "
                f"got {type(kind).__name__!r}")
        if kind not in KINDS:
            raise ValueError(f"{kind!r} is not one of {KINDS} (0006's CHECK)")
        if (kind == "addition_policy") != (policy is not None):
            _assert_union(kind, policy)
        clean_policy = (
            _materialize_json_policy(policy)
            if kind == "addition_policy" else None
        )
        _assert_union(kind, clean_policy)
        cur.execute(
            "SELECT snapshot_digest, approver_ref FROM spine.approvals "
            "WHERE tenant_id = %s AND approval_id = %s",
            (tenant_id, canonical_approval_id))
        row = cur.fetchone()
        if row is None:
            raise ValueError(
                f"no approval {canonical_approval_id!r} in this tenant: a token is "
                f"issued FROM a persisted approval row, never beside one")
        # **THE DIGEST COMES FROM THE APPROVAL ROW. FULL STOP.** The
        # first version took a `digest=` override that its own docstring
        # never mentioned, and a door persisted a token whose digest was
        # not the one the human sealed — which defeats §5.6's negative
        # AC by construction: *"a one-identity swap under constant count
        # and sample must fail approval verification"* cannot hold if
        # the token attests whatever the caller computed. A parameter
        # that can only be used to break the proof is not a parameter.
        approver = row[1]
        if kind == "addition_policy":
            # **§5.6, VERBATIM: "every living-audience ADDITION validates
            # against the POLICY token's hash (NEVER the case token's
            # frozen digest)."** The first version gave BOTH kinds the
            # approval's `snapshot_digest`, so a door measured them
            # byte-identical — the addition token carried a commitment
            # to the exact thing the law forbids it to validate against,
            # and NOTHING committed to the terms the human actually
            # signed. X-3's P0 was cured in shape (two rows, a `kind`
            # CHECK) and re-created in substance.
            #
            # The policy token's digest is a commitment to the POLICY.
            digest = commit_policy(clean_policy)
        else:
            digest = row[0]
        if digest is None:
            raise ValueError(
                f"approval {canonical_approval_id!r} carries no snapshot digest; "
                f"§5.6 binds the approval to the recipient SET, and a "
                f"token over nothing binds nothing")
        _assert_digest(bytes(digest))
        if kind == "addition_policy" and (
                type(clean_policy["approver_ref"]) is not str
                or clean_policy["approver_ref"] != approver):
            # **§5.6 says the policy carries "the approver's identity" —
            # meaning the named human who signed THIS approval.** The
            # first version checked only that the field was non-empty,
            # and the module's own fixture proved the gap: it built
            # `{f: "x"}` and issued it against `dean-rivera`'s approval.
            # **A live authorization attributing itself to the wrong
            # human is a false record of who was in the loop** — the
            # named-human-in-the-loop principle is one of the five.
            named_approver = (
                repr(clean_policy["approver_ref"])
                if type(clean_policy["approver_ref"]) is str
                else repr(type(clean_policy["approver_ref"]).__name__)
            )
            raise ValueError(
                f"this addition policy names approver "
                f"{named_approver}, but approval "
                f"{canonical_approval_id!r} was signed by {approver!r}; §5.6 has "
                f"the policy carry the identity of the human who signed "
                f"IT, and the row is the record of who was in the loop")
        cur.execute(
            "SELECT token_id FROM spine.approval_tokens WHERE "
            "tenant_id = %s AND approval_id = %s AND kind = %s AND "
            "revoked_at IS NULL",
            (tenant_id, canonical_approval_id, kind))
        live = cur.fetchone()
        if live is not None:
            # **THE DOCSTRING PROMISED THE LAW'S SENTENCE; `0064`
            # DELIVERED A RAW `UniqueViolation`.** The constraint stays
            # — it holds against races this read cannot — but a caller
            # met a constraint name where the convention above promised
            # a reason. Both now.
            raise ValueError(
                f"approval {canonical_approval_id!r} already has a live {kind!r} "
                f"token ({normalize_db_uuid(live[0])}): revoking the token an operator can "
                f"see must revoke the authorization, so one live token "
                f"per kind is the rule (0064). Revoke it to issue a "
                f"replacement.")
        cur.execute(
            "INSERT INTO spine.approval_tokens (tenant_id, approval_id, "
            "kind, digest, policy) VALUES (%s,%s,%s,%s,%s) "
            "RETURNING token_id",
            (tenant_id, canonical_approval_id, kind, bytes(digest),
             json.dumps(clean_policy, allow_nan=False)
             if clean_policy is not None else None))
        return normalize_db_uuid(cur.fetchone()[0])


def load_token(conn, *, tenant_id: str, token_id: str) -> ApprovalToken:
    """**THE ONLY LAWFUL PRODUCER OF AN `ApprovalToken`.**"""
    tenant_id = _require_canonical_uuid_safe(tenant_id, field="tenant_id")
    with _read_only_tx_if_idle(conn), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        canonical_token_id = _require_canonical_uuid_safe(
            token_id, field="token_id")
        cur.execute(
            # **THE JOIN IS THE POINT — a door re-keyed a token with one
            # UPDATE.** `spine.approvals` is INSERT-only under an
            # `ENABLE ALWAYS` trigger; `spine.approval_tokens` is in
            # NEITHER `0006`'s immutable class nor its
            # "decided-mutable, columns named" class, and `0064` did not
            # add it. So `approval_tokens.digest` is a DENORMALIZED COPY
            # of an immutable value, and updating the copy re-keyed
            # every future load while the sealed original sat unread.
            # **"THE DIGEST COMES FROM THE APPROVAL ROW. FULL STOP." was
            # true at issue time and false at load time** — F2's defect
            # closed on the Python path and left open on the storage
            # path. The case token's digest is now read from the
            # IMMUTABLE row, and the copy is checked against it.
            "SELECT t.tenant_id, t.approval_id, t.token_id, t.kind, "
            "t.digest, t.policy, t.revoked_at, a.snapshot_digest "
            "FROM spine.approval_tokens t "
            "JOIN spine.approvals a ON a.tenant_id = t.tenant_id AND "
            "a.approval_id = t.approval_id "
            "WHERE t.tenant_id = %s AND t.token_id = %s",
            (tenant_id, canonical_token_id))
        row = cur.fetchone()
    if row is None:
        raise ValueError(
            f"no approval token {canonical_token_id!r} in this tenant")
    (returned_tenant_id, approval_id, returned_token_id, kind, digest,
     policy, revoked_at, sealed) = row
    norm_token_id = normalize_db_uuid(returned_token_id)
    norm_approval_id = normalize_db_uuid(approval_id)
    if kind == "case" and (
            digest is None or bytes(digest) != bytes(sealed or b"")):
        raise ValueError(
            f"approval token {norm_token_id!r} carries a digest that is not "
            f"the one approval {norm_approval_id} sealed: the token table is "
            f"a mutable copy of an immutable value, and this token no "
            f"longer attests the set the named human approved")
    if revoked_at is not None:
        # **THIS IS A CHECK, NOT A FENCE, AND THE LAW IT INVOKES IS
        # §5.7 — a door corrected both.** The sentence "checks without a
        # fence are a race, not a lock" belongs to §5.7's AUTHORIZATION
        # EPOCH (FX-4), not §5.6, and it condemns exactly this shape: a
        # token loaded BEFORE revocation is entirely unaffected by it.
        # Calling this "the first fence" claimed more than the code
        # does, in the module whose thesis is not doing that. **The
        # fence is the epoch, it lives in lock 3, and it is unbuilt.**
        # This refusal only stops a revoked token from becoming a
        # capability in the first place.
        raise ValueError(
            f"approval token {norm_token_id!r} was revoked at {revoked_at}")
    if digest is None:
        raise ValueError(
            f"approval token {norm_token_id!r} carries no digest; "
            "a token over nothing binds nothing")
    return ApprovalToken(
        _ISSUED, tenant_id=normalize_db_uuid(returned_tenant_id),
        approval_id=norm_approval_id,
        token_id=norm_token_id,
        kind=kind, digest=bytes(digest), policy=policy)


def snapshot_commitment(conn, *, tenant_id: str, snapshot_id: str) -> bytes:
    """The composite §5.6 calls *"the impact.assessed snapshot digest"*.

    **THE DEBT G-19's FIFTH DOOR PARKED HERE BY NAME.** §5.6 defines it
    as *"criteria version + graph release + a memberships-as-of digest,
    AND the full Registry-threshold version set the computation
    consumed"* — so `memberships_digest` is a COMPONENT and the
    composite is THESE FOUR COLUMNS — not "the whole row", which is
    what this sentence said until a door measured it, and which the
    paragraph below then contradicted twenty lines later. **Correcting a
    claim by APPENDING a correction leaves the false version where a
    reader meets it first.** A verifier comparing only the column
    NAMED `..._digest` would match a snapshot whose thresholds had been
    retuned between approval and replay, which §5.6 calls the fiction
    that makes byte-reproducibility meaningless.

    **CANONICALIZATION IS INHERITED FROM POSTGRES, DELIBERATELY — and
    this paragraph asserted the OPPOSITE until a door caught it.** The
    earlier version defined its own form by re-encoding the PARSED
    value, and that re-encoding WAS the collision: psycopg loads `jsonb`
    numerics through `json.loads` into float64, so two values Postgres
    calls unequal collapsed into one. Asking for `::text` keeps the
    canonical form Postgres already computed. **The cure inverted the
    mechanism and left this sentence asserting the old one**, so a
    specification contradicted the comment ten lines below it.

    **FOUR COLUMNS, NOT THE WHOLE ROW — and the earlier wording said
    otherwise.** §5.6's enumeration of the snapshot digest names exactly
    these four, so committing to them is right; but `recipient_count`
    and `inclusion_traces` are NOT bound, and a door measured two
    snapshots differing only in a count of 5 versus 5000 committing
    identically. **That matters because the count is what the operator
    is shown and what the blast-radius band is measured against**
    (§5.6: the worker checks cumulative audience "against the approved
    count + a tolerance band"). The count is bound by the APPROVAL's own
    artifact, not by this commitment, and lock 3 is where that check
    belongs — named here where its reader will be rather than left to
    read as coverage.

    **AND EVERY FIELD IS LENGTH-PREFIXED**, because concatenation alone
    lets two different rows produce identical bytes: `("ab","c")` and
    `("a","bc")` collide, and a commitment that can collide is not one.
    """
    tenant_id = _require_canonical_uuid_safe(tenant_id, field="tenant_id")
    with _read_only_tx_if_idle(conn), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        canonical_snapshot_id = _require_canonical_uuid_safe(
            snapshot_id, field="snapshot_id")
        cur.execute(
            # **`::text`, NOT THE PARSED VALUE — a door demonstrated a
            # COLLISION.** psycopg loads `jsonb` numerics through
            # `json.loads` into float64, so `{"magnitude_seed": 0.05}`
            # and `{"magnitude_seed": 0.05000000000000000001}` — which
            # Postgres itself calls UNEQUAL — collapsed to the same
            # Python value and committed identically, measured. §5.6
            # says a retuned threshold "must break the digest, or
            # byte-reproducibility is a fiction". Postgres has already
            # canonicalized this column; re-encoding a lossy parse of it
            # threw that away. Asking for the text keeps the
            # canonicalization that exists — and deletes the `sort_keys`
            # question entirely, along with the sabotage that survived it.
            "SELECT criteria_version, graph_release_ref, memberships_digest, "
            "threshold_versions::text FROM spine.impact_snapshots WHERE "
            "tenant_id = %s AND snapshot_id = %s",
            (tenant_id, canonical_snapshot_id))
        row = cur.fetchone()
    if row is None:
        raise ValueError(
            f"no impact snapshot {canonical_snapshot_id!r} in this tenant")
    version, release, memberships, thresholds = row
    return commit_fields((
        version.encode(),
        release.encode(),
        bytes(memberships),
        thresholds.encode(),
    ))


def commit_fields(parts: tuple[bytes, ...]) -> bytes:
    """Commit to an ORDERED TUPLE of fields, not to their concatenation.

    **A COMMITMENT THAT CAN COLLIDE IS NOT A COMMITMENT.** Concatenating
    without delimiters makes `("ab","c")` and `("a","bc")` produce
    identical bytes, so two different snapshots would verify against one
    approval. Each field is length-prefixed, which is what does that
    work; the FIELD COUNT rides too as belt and braces — **and the note
    at its `update` below says so, because a door found this docstring
    crediting the count for a property the prefixes provide.** A
    specification and its comment must not contradict each other.

    Extracted from `snapshot_commitment` because the property is about
    the ENCODING and the database cannot express it: only one graph
    release is seeded and the other adjacent field is a fixed-width
    digest, so no pair of real rows can be made to collide. A sabotage
    of the length prefixes survived a witness that went through the
    database — evidence about the witness, not about the code.
    """
    t_parts = type(parts)
    if t_parts is not tuple and t_parts is not list:
        raise TypeError(
            "commit_fields requires an exact tuple or list of exact bytes, "
            f"got {t_parts.__name__!r}")
    snapshot = parts if t_parts is tuple else tuple(parts)
    if len(snapshot) > 0xFFFF:
        raise ValueError(
            f"commit_fields accepts at most 65535 parts, got {len(snapshot)}")
    h = hashlib.blake2b(digest_size=32)
    # **THE FIELD COUNT IS BELT AND BRACES, and a sabotage removing it
    # SURVIVES — measured, and said rather than left to read as a live
    # guard.** Length-prefixing alone already separates every pair this
    # module can produce. The count earns its place only if a caller
    # passes parts that are themselves commitments, where the prefixes
    # would coincide; no such caller exists, so nothing witnesses it.
    h.update(len(snapshot).to_bytes(2, "big"))
    for idx, part in enumerate(snapshot):
        t_part = type(part)
        if t_part is not bytes:
            raise TypeError(
                f"commit_fields part[{idx}] must be exact bytes, got "
                f"{t_part.__name__!r}")
        h.update(len(part).to_bytes(8, "big"))
        h.update(part)
    return h.digest()
