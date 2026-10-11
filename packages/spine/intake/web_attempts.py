"""Attempt-scoped member reporting; legacy intake retains its own contract.

No default policy, duration, key or restore generation is supplied here.
A deployment binds an Authority with its qualified policy/cleanup owner.
The same service backs HTML and JSON; request facts never choose a tenant.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import re
import secrets
import threading
from contextlib import ExitStack, contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Callable
from uuid import UUID, uuid4

from packages.spine.tenancy import assert_session_tenant

PROTOCOL = 2
BINDING = 1
CHANNEL = "member_web"
TIER = "unverified"
COOKIE = "__Secure-member_attempt"
KEY_ID = re.compile(r"[A-Za-z0-9_.-]{1,64}", re.ASCII)
UTC_FORMAT = "%Y-%m-%dT%H:%M:%S.%fZ"
NO_WEB_MAPPING = "NO_WEB_MAPPING"
LINKED = "LINKED"
KNOWN_CLOSED_NO_LINK = "KNOWN_CLOSED_NO_LINK"
UNLINKED = "UNLINKED"


class Unavailable(Exception):
    """A fixed, existence-independent refusal."""


class Expired(Unavailable):
    """A measured expired/paused policy; absence and lookup faults remain errors."""


class AuthorityLost(Unavailable):
    pass


class AttemptDead(Unavailable):
    """This request's attempt cannot be honoured (gone, its cookie unproven,
    expired or of an earlier generation) and earned nothing, so the caller
    may offer a fresh one. Never raised for an attempt the request's own
    cookie proves sent: that is AttemptSent."""


class AttemptSent(Unavailable):
    """The request's own cookie proves this attempt was sent (COMMITTED, or
    CLOSED, which is set only from COMMITTED), but it cannot be honoured
    now; its words are never offered back as unsent."""


class AttemptUnsent(Unavailable):
    """A fresh read, under the row lock and the request's own cookie, found
    the attempt still ISSUED: nothing from it was sent."""


class RequestConflict(Exception):
    pass


class InvalidFields(Exception):
    def __init__(self, fields):
        self.fields = tuple(fields)
        super().__init__("Correct the indicated fields.")


class CommitUnconfirmed(Exception):
    """The producer is never retried after an uncertain transaction exit."""


def canonical_uuid(value: str) -> str:
    if not isinstance(value, str):
        raise AuthorityLost()
    try:
        parsed = UUID(value)
    except (ValueError, TypeError, AttributeError):
        raise AuthorityLost() from None
    if str(parsed) != value:
        raise AuthorityLost()
    return value


def encode(value: list) -> bytes:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def b64(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode("ascii").rstrip("=")


def unb64(value: str, size: int | None = None) -> bytes:
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise AuthorityLost()
    try:
        result = base64.b64decode(value + "=" * (-len(value) % 4),
                                 altchars=b"-_", validate=True)
    except (ValueError, TypeError):
        raise AuthorityLost() from None
    if b64(result) != value or (size is not None and len(result) != size):
        raise AuthorityLost()
    return result


def utc(value: datetime) -> str:
    if value.tzinfo is None:
        raise Unavailable()
    return value.astimezone(timezone.utc).strftime(UTC_FORMAT)


def vector(row) -> list:
    canonical_uuid(str(row["tenant_id"]))
    canonical_uuid(str(row["attempt_id"]))
    canonical_uuid(str(row["generation_id"]))
    if not KEY_ID.fullmatch(row["key_id"]):
        raise AuthorityLost()
    unb64(row["issuance_nonce"], 32)
    try:
        stamp = datetime.strptime(row["issued_at_canonical"], UTC_FORMAT).replace(tzinfo=timezone.utc)
    except (ValueError, TypeError):
        raise AuthorityLost() from None
    if utc(stamp) != row["issued_at_canonical"] or ("credential_verifier" in row and len(bytes(row["credential_verifier"])) != 32):
        raise AuthorityLost()
    return ["fd1c-credential-v2", str(row["tenant_id"]), str(row["attempt_id"]),
            "2", "1", row["key_id"], str(row["generation_id"]),
            row["issuance_nonce"], row["issued_at_canonical"]]


def verifier(secret: bytes, row) -> bytes:
    return hmac.digest(secret, encode(vector(row)), "sha256")


def challenge(row, signing_key: bytes) -> str:
    payload = ["fd1c-csrf-v2", *vector(row)[1:],
               b64(bytes(row["credential_verifier"]))]
    body = encode(payload)
    return b64(body) + "." + b64(hmac.digest(signing_key, body, "sha256"))


def authenticate_challenge(token, row, signing_key):
    if not isinstance(token, str) or len(token) > 1024 or not token.isascii():
        raise AuthorityLost()
    pieces = token.split(".")
    if len(pieces) != 2:
        raise AuthorityLost()
    body, signature = unb64(pieces[0]), unb64(pieces[1], 32)
    expected = challenge(row, signing_key)
    if not hmac.compare_digest(token, expected) or not hmac.compare_digest(
            signature, hmac.digest(signing_key, body, "sha256")):
        raise AuthorityLost()
    # Exact canonical equality above checks type, arity, domain and every field.


def commitment(secret: bytes, row, content, contact, occurred) -> bytes:
    if occurred is None:
        kind, stamp = None, None
    elif occurred.tzinfo is None:
        kind, stamp = "naive", occurred.isoformat(timespec="microseconds")
    else:
        kind, stamp = "aware-utc", utc(occurred)
    values = ["fd1c-request-v2", *vector(row)[1:], CHANNEL, TIER,
              content, contact, kind, stamp]
    return hmac.digest(secret, encode(values), "sha256")


@dataclass(frozen=True)
class PolicyProfile:
    tenant_id: str
    issued_policy_ref: str
    issued_policy_version: str
    metadata_policy_ref: str
    metadata_policy_version: str
    deletion_rule: str
    pause_semantics: str
    live_issued_limit: int
    issued_clock_id: str
    metadata_clock_id: str
    # How long an ISSUED attempt counts against the cap. Past it the attempt
    # stops counting but stays sendable until its issued clock expires.
    issued_seconds: int

    def validate(self):
        canonical_uuid(self.tenant_id)
        canonical_uuid(self.issued_clock_id)
        canonical_uuid(self.metadata_clock_id)
        if (type(self.live_issued_limit) is not int or self.live_issued_limit < 1
                or type(self.issued_seconds) is not int or self.issued_seconds < 1
                or any(not isinstance(x, str) or not x for x in (
                    self.issued_policy_ref, self.issued_policy_version,
                    self.metadata_policy_ref, self.metadata_policy_version))
                or self.deletion_rule != "physical-delete"
                or self.pause_semantics not in ("close-while-paused",)):
            raise Unavailable()


@dataclass(frozen=True)
class SourceAssociation:
    policy_ref: str
    policy_version: str
    clock_id: str


@dataclass(frozen=True)
class ReadScope:
    tenant_id: str
    attempt_id: str
    generation_id: str
    metadata_policy_ref: str
    metadata_policy_version: str
    minimum_receipt: bool
    source_resolution: bool

    def validate(self, row):
        if (self.tenant_id, self.attempt_id, self.generation_id,
            self.metadata_policy_ref, self.metadata_policy_version) != (
                str(row["tenant_id"]), str(row["attempt_id"]),
                str(row["generation_id"]), row["metadata_policy_ref"],
                row["metadata_policy_version"]):
            raise Unavailable()
        if type(self.minimum_receipt) is not bool or type(self.source_resolution) is not bool:
            raise Unavailable()


class Authority:
    """Nonrestored process owner, serialized with owned attempt/drain transactions.

    Constructed by the trusted deployment/fixture, never from a request/GUC.
    The policy owner supplies actual clock rows, source association and cleanup.
    Restore begins by quiescing this owner. Reopening creates a new generation;
    old generations can only obtain individually certified minimum reads.
    """
    def __init__(self):
        self._condition = threading.Condition(threading.RLock())
        self._active = 0
        self._serving = False
        self._admitting = False
        # Initially unbound legacy drains remain usable. Explicit quiescence
        # closes their entry too, until a qualified bind reopens this owner.
        self._drains_open = True
        self._drain_cuts = 0
        self._drain_stopped = False
        self._profile = None
        self._generation = None
        self._key_id = None
        self._keys = {}
        self._source_owner = None
        self._read_owner = None
        self._cleanup_owner = None
        self._worker_ready = None

    def bind(self, *, profile: PolicyProfile, generation: str, key_id: str,
             signing_key: bytes, source_owner: Callable, read_owner: Callable,
             cleanup_owner: Callable, worker_ready: Callable):
        profile.validate()
        canonical_uuid(generation)
        if not KEY_ID.fullmatch(key_id) or type(signing_key) is not bytes or len(signing_key) < 32:
            raise Unavailable()
        if not all(callable(x) for x in (source_owner, read_owner, cleanup_owner, worker_ready)):
            raise Unavailable()
        with self._condition:
            if self._active or self._serving or self._drain_cuts:
                raise Unavailable()
            # The caller must supply a genuinely new, outside-restored-store G.
            if generation == self._generation:
                raise Unavailable()
            if key_id in self._keys and not hmac.compare_digest(self._keys[key_id], signing_key):
                raise Unavailable()
            self._profile, self._generation = profile, generation
            self._key_id = key_id
            self._keys = {**self._keys, key_id: signing_key}
            self._source_owner, self._read_owner = source_owner, read_owner
            self._cleanup_owner, self._worker_ready = cleanup_owner, worker_ready
            self._serving = True
            self._admitting = True
            self._drain_stopped = False
            self._drains_open = True

    def rotate_key(self, *, key_id: str, signing_key: bytes):
        if not KEY_ID.fullmatch(key_id) or type(signing_key) is not bytes or len(signing_key) < 32:
            raise Unavailable()
        with self._condition:
            if self._active or not self._serving or key_id in self._keys:
                raise Unavailable()
            self._keys[key_id] = signing_key
            self._key_id = key_id

    def retire_key(self, key_id):
        with self._condition:
            if self._active or self._serving:
                raise Unavailable()
            self._keys.pop(key_id, None)

    def rollback_and_wait(self):
        """Cut new web admission and await owned work; retain legacy/recovery entry.

        Concurrent cuts share the entry closure. A stop remains closed even if
        a rollback finishes later; bind cannot replace the owner during a cut.
        """
        with self._condition:
            self._admitting = False
            self._drains_open = False
            self._drain_cuts += 1
            try:
                while self._active:
                    self._condition.wait()
            finally:
                self._drain_cuts -= 1
                if not self._active and not self._drain_cuts and not self._drain_stopped:
                    self._drains_open = True

    def stop_and_wait(self):
        """Restore boundary closes all uses, then waits this owner's transactions."""
        with self._condition:
            self._admitting = False
            self._serving = False
            self._drains_open = False
            self._drain_stopped = True
            self._drain_cuts += 1
            try:
                while self._active:
                    self._condition.wait()
            finally:
                self._drain_cuts -= 1

    @contextmanager
    def drain_operation(self):
        """Register before database work; retain the original owner until exit.

        Participation permits unbound legacy work, not a mapped web admission.
        stop/rollback entry and this increment serialize on the same condition.
        """
        with self._condition:
            if not self._drains_open:
                raise Unavailable()
            participation = (self._generation, self._profile, self._serving)
            self._active += 1
        try:
            yield participation
        finally:
            with self._condition:
                self._active -= 1
                self._condition.notify_all()

    @contextmanager
    def lease(self, tenant_id, *, admission=False):
        with self._condition:
            if (not self._serving or self._profile is None
                    or tenant_id != self._profile.tenant_id
                    or (admission and not self._admitting)):
                raise Unavailable()
            self._active += 1
        try:
            yield self
        finally:
            with self._condition:
                self._active -= 1
                self._condition.notify_all()

    def key(self, row):
        key = self._keys.get(row["key_id"])
        if key is None:
            raise AuthorityLost()
        return key

    def eligible(self, cur, row, *, admission, secret=None):
        p = self._profile
        if p is None or str(row["tenant_id"]) != p.tenant_id:
            raise Unavailable()
        if secret is not None and not hmac.compare_digest(
                verifier(secret, row), bytes(row["credential_verifier"])):
            raise AuthorityLost()
        if (row["protocol_version"], row["binding_version"]) != (PROTOCOL, BINDING):
            raise Unavailable()
        if row["state"] == "CLOSED":
            raise Unavailable()
        self._clock(cur, p.tenant_id, str(row["metadata_clock_id"]),
                    row["metadata_policy_ref"])
        if admission or row["state"] == "ISSUED":
            if admission and not self._admitting:
                raise Unavailable()
            if (row["issued_policy_ref"], row["issued_policy_version"],
                    row["metadata_policy_ref"], row["metadata_policy_version"]) != (
                    p.issued_policy_ref, p.issued_policy_version,
                    p.metadata_policy_ref, p.metadata_policy_version):
                raise Unavailable()
            if str(row["generation_id"]) != self._generation:
                raise Unavailable()
            self._clock(cur, p.tenant_id, str(row["issued_clock_id"]), p.issued_policy_ref)
            if self._worker_ready(cur, p.tenant_id) is not True:
                raise Unavailable()
        else:
            # The nonrestored owner certifies this precise historical row and
            # its still-valid policy. New-head policy/version is no substitute.
            self.read_scope(cur, row)
        key = self.key(row)
        # A row's schema membership is not issuer authority, even when the
        # caller uses an elevated fixture principal. Retain the server MAC of
        # the exact defined challenge bytes; a caller cannot manufacture it
        # by choosing a secret/verifier and inserting a plausible ISSUED row.
        expected = unb64(challenge(row, key).split(".")[1], 32)
        if not hmac.compare_digest(expected, bytes(row["issuance_signature"])):
            raise AuthorityLost()

    def read_scope(self, cur, row):
        scope = self._read_owner(cur, row, self._generation)
        if not isinstance(scope, ReadScope):
            raise Unavailable()
        scope.validate(row)
        if scope.minimum_receipt is not True:
            raise Unavailable()
        return scope

    @staticmethod
    def _clock(cur, tenant, clock, policy):
        cur.execute(
            "SELECT policy_ref,state,expires_at,clock_timestamp() "
            "FROM spine.retention_clocks WHERE tenant_id=%s AND clock_id=%s FOR SHARE",
            (tenant, clock))
        fact = cur.fetchone()
        if fact is None or fact[0] != policy:
            raise Unavailable()
        if fact[1] != "running" or fact[2] <= fact[3]:
            raise Expired()
        return fact[2]

    def cleanup(self, conn):
        """The scheduler calls this even with no member/protected traffic."""
        if self._profile is None:
            raise Unavailable()
        _outer_connection(conn)
        with self.lease(self._profile.tenant_id):
            with conn.transaction():
                with conn.cursor() as cur:
                    _tenant(cur, self._profile.tenant_id)
                    if self._cleanup_owner(cur, self._profile) is not True:
                        raise Unavailable()
                    cur.execute(
                        "DELETE FROM spine.member_web_attempts a USING spine.retention_clocks c "
                        "WHERE a.tenant_id=%s AND c.tenant_id=a.tenant_id "
                        "AND (c.clock_id=a.metadata_clock_id OR "
                        "(a.state='ISSUED' AND c.clock_id=a.issued_clock_id)) "
                        "AND c.state='running' AND c.expires_at<=clock_timestamp()",
                        (self._profile.tenant_id,))
                    # Nothing is deleted for being older than the issued
                    # window: a slow composer's attempt looks exactly like an
                    # abandoned one (door 4897's B2). The window only stops
                    # an attempt counting against the cap (issue()).
                    # ponytail: ISSUED rows live until their issued clock
                    # expires, so the ceiling is a 1000-per-hour crawler for
                    # the clock's whole life (30 days under the fictional
                    # binding, about 720,000 rows); a shorter issued clock
                    # in the approved policy is the upgrade.


# A missing real policy/generation/key/readiness owner leaves service closed.
AUTHORITY = Authority()


def _issued_since(profile):
    return datetime.now(timezone.utc) - timedelta(seconds=profile.issued_seconds)


def _outer_connection(conn):
    # These entries own a real outer transaction, never a caller savepoint.
    # The native driver reports IDLE as 0; a non-idle or non-autocommit
    # connection cannot earn a response from this service's inner exit.
    if conn.autocommit is not True or conn.info.transaction_status != 0:
        raise Unavailable()


def _tenant(cur, tenant):
    cur.execute("SELECT set_config('app.tenant_id',%s,true)", (tenant,))


def _row(cur, tenant, attempt):
    cur.execute("SELECT * FROM spine.member_web_attempts "
                "WHERE tenant_id=%s AND attempt_id=%s FOR UPDATE", (tenant, attempt))
    fact = cur.fetchone()
    if fact is None:
        raise AuthorityLost()
    return dict(zip((c.name for c in cur.description), fact))


def initial_outcome(row):
    if row["state"] != "COMMITTED":
        raise Unavailable()
    a = str(row["attempt_id"])
    return {"attempt_id": a, "initial_disposition": row["initial_disposition"],
            "committed_at": utc(row["committed_at"]),
            "initial_report_id": str(row["initial_report_id"]) if row["initial_report_id"] else None,
            "receipt_path": f"/report/attempts/{a}/receipt"}


def issue(conn, tenant_id, authority=AUTHORITY):
    _outer_connection(conn)
    canonical_uuid(tenant_id)
    with authority.lease(tenant_id, admission=True):
        # The cleanup owner runs on every issuance, so attempts whose clock
        # has expired leave before the cap is counted; a refused cleanup
        # refuses issuance. Abandoned attempts inside their clock stay and
        # are kept out of the count by the window filter below.
        authority.cleanup(conn)
        with conn.transaction():
            with conn.cursor() as cur:
                _tenant(cur, tenant_id)
                p = authority._profile
                if authority._worker_ready(cur, tenant_id) is not True:
                    raise Unavailable()
                authority._clock(cur, tenant_id, p.issued_clock_id, p.issued_policy_ref)
                authority._clock(cur, tenant_id, p.metadata_clock_id, p.metadata_policy_ref)
                # PostgreSQL's two-int key space is distinct from the damper's
                # one-bigint key space. Tenant hash collisions only serialize
                # issuance; they cannot acquire the admission lock.
                cur.execute("SELECT pg_advisory_xact_lock(1178870083,hashtext(%s))",
                            (tenant_id,))
                cur.execute("SELECT count(*) FROM spine.member_web_attempts a "
                            "JOIN spine.retention_clocks c ON c.tenant_id=a.tenant_id "
                            "AND c.clock_id=a.issued_clock_id WHERE a.tenant_id=%s "
                            "AND a.state='ISSUED' AND c.state='running' "
                            "AND c.expires_at>clock_timestamp() "
                            "AND a.issued_at_canonical::timestamptz>=%s",
                            (tenant_id, _issued_since(p)))
                if cur.fetchone()[0] >= p.live_issued_limit:
                    raise Unavailable()
                while True:
                    secret = secrets.token_bytes(32)
                    row = {"tenant_id": tenant_id, "attempt_id": str(uuid4()),
                           "key_id": authority._key_id, "generation_id": authority._generation,
                           "issuance_nonce": b64(secrets.token_bytes(32)),
                           "issued_at_canonical": utc(datetime.now(timezone.utc))}
                    row["credential_verifier"] = verifier(secret, row)
                    row["issuance_signature"] = unb64(
                        challenge(row, authority.key(row)).split(".")[1], 32)
                    cur.execute(
                        "INSERT INTO spine.member_web_attempts "
                        "(tenant_id,attempt_id,key_id,generation_id,issuance_nonce,issued_at_canonical,"
                        "credential_verifier,issuance_signature,issued_policy_ref,issued_policy_version,metadata_policy_ref,"
                        "metadata_policy_version,issued_clock_id,metadata_clock_id) "
                        "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) "
                        "ON CONFLICT (tenant_id,attempt_id) DO NOTHING RETURNING attempt_id",
                        tuple(row[k] for k in ("tenant_id","attempt_id","key_id","generation_id",
                            "issuance_nonce","issued_at_canonical","credential_verifier","issuance_signature")) +
                        (p.issued_policy_ref,p.issued_policy_version,p.metadata_policy_ref,
                         p.metadata_policy_version,p.issued_clock_id,p.metadata_clock_id))
                    if cur.fetchone() is not None:
                        break
        # No usable locator or cookie leaves before transaction exit succeeds.
        return row["attempt_id"], b64(secret)


def form_state(conn, tenant_id, attempt, secret, authority=AUTHORITY):
    _outer_connection(conn)
    canonical_uuid(attempt)
    raw_secret = unb64(secret, 32)
    with authority.lease(tenant_id):
        with conn.transaction():
            with conn.cursor() as cur:
                _tenant(cur, tenant_id)
                row = _row(cur, tenant_id, attempt)
                authority.eligible(cur, row, admission=False, secret=raw_secret)
                return {"state": row["state"], "challenge": challenge(row, authority.key(row)),
                        "initial_outcome": initial_outcome(row) if row["state"] == "COMMITTED" else None}


def submit(conn, *, tenant_id, attempt, secret, csrf, fields, validate, producer,
           authority=AUTHORITY):
    _outer_connection(conn)
    canonical_uuid(attempt)
    raw_secret = unb64(secret, 32)
    result = None
    producer_entered = committing = False
    try:
        # Rollback may close new admissions while lawful committed retries
        # remain reads. The locked ISSUED path separately checks _admitting.
        with authority.lease(tenant_id):
            with ordinary_receipt_transaction(conn), conn.transaction():
                with conn.cursor() as cur:
                    _tenant(cur, tenant_id)
                    row = None
                    try:
                        row = _row(cur, tenant_id, attempt)
                        authority.eligible(cur, row, admission=row["state"] == "ISSUED",
                                           secret=raw_secret)
                    except Unavailable as error:
                        # Door 4897's B2, option 2. A wrong cookie gets the
                        # same answer whatever the row, so it learns nothing.
                        # ponytail: a row deleted with its clock cannot say it
                        # was sent, so a resend after that clock gets a fresh
                        # form (its lead says a receipt means it was received);
                        # keeping the attempt id and state past it is the
                        # upgrade, and a retention decision.
                        if row is not None and row["state"] in ("COMMITTED", "CLOSED") and \
                                hmac.compare_digest(verifier(raw_secret, row),
                                                    bytes(row["credential_verifier"])):
                            raise AttemptSent() from error
                        raise AttemptDead() from error
                    authenticate_challenge(csrf, row, authority.key(row))
                    try:
                        content, contact, occurred = validate(fields)
                    except InvalidFields:
                        if row["state"] == "COMMITTED":
                            # This authenticated attempt already earned an outcome.
                            # Invalid changed input cannot reopen an editable draft.
                            raise RequestConflict() from None
                        raise
                    digest = commitment(raw_secret, row, content, contact, occurred)
                    if row["state"] == "COMMITTED":
                        if not hmac.compare_digest(digest, bytes(row["request_commitment"])):
                            raise RequestConflict()
                        result = initial_outcome(row)
                    else:
                        producer_entered = True
                        actual = producer(conn, tenant_id=tenant_id, content_text=content,
                                          reporter_ref=contact, occurred_at=occurred)
                        disposition = actual.get("disposition")
                        report = actual.get("report_id")
                        overflow = actual.get("overflow_id")
                        if disposition == "admitted" and report and not overflow:
                            initial, origin = report, None
                        elif disposition == "overflowed" and overflow and not report:
                            initial, origin = None, overflow
                        else:
                            raise Unavailable()
                        association = authority._source_owner(cur, tenant_id, initial, origin)
                        if not isinstance(association, SourceAssociation):
                            raise Unavailable()
                        canonical_uuid(association.clock_id)
                        authority._clock(cur, tenant_id, association.clock_id, association.policy_ref)
                        cur.execute(
                            "UPDATE spine.member_web_attempts SET state='COMMITTED',"
                            "request_commitment=%s,initial_disposition=%s,committed_at=clock_timestamp(),"
                            "initial_report_id=%s,origin_overflow_id=%s,current_report_id=%s,"
                            "source_policy_ref=%s,source_policy_version=%s,source_clock_id=%s "
                            "WHERE tenant_id=%s AND attempt_id=%s AND state='ISSUED' RETURNING *",
                            (digest,"admitted" if initial else "queued",initial,origin,initial,
                             association.policy_ref,association.policy_version,association.clock_id,
                             tenant_id,attempt))
                        fact = cur.fetchone()
                        if cur.rowcount != 1 or fact is None:
                            raise Unavailable()
                        committed = dict(zip((c.name for c in cur.description), fact))
                        result = initial_outcome(committed)
                    # Only the transaction's exit, its COMMIT, follows. An error
                    # there of any sqlstate leaves the outcome unknown (door
                    # 4942 r2 A1): the row may exist, so never "unsent".
                    committing = True
        return result
    except (InvalidFields, RequestConflict, Unavailable):
        raise
    except Exception as error:
        # A lost COMMIT acknowledgement cannot earn nonreceipt or a replay.
        # The caller resolves by protected fresh read, never calls producer again.
        if committing or (producer_entered and (getattr(error, "sqlstate", None) is None or
                                  str(getattr(error, "sqlstate", "")).startswith("08"))):
            raise CommitUnconfirmed() from error
        raise


def receipt(conn, tenant_id, attempt, secret, authority=AUTHORITY):
    _outer_connection(conn)
    canonical_uuid(attempt)
    raw_secret = unb64(secret, 32)
    with authority.lease(tenant_id):
        with conn.transaction():
            with conn.cursor() as cur:
                _tenant(cur, tenant_id)
                row = _row(cur, tenant_id, attempt)
                authority.eligible(cur, row, admission=False, secret=raw_secret)
                if row["state"] == "ISSUED":
                    raise AttemptUnsent()
                original = initial_outcome(row)
                report = row["current_report_id"]
                source_live = True
                try:
                    authority._clock(cur, tenant_id, str(row["source_clock_id"]),
                                     row["source_policy_ref"])
                except Expired:
                    source_live = False
                if report:
                    visible = authority.read_scope(cur, row).source_resolution
                    cur.execute("SELECT report_id FROM spine.reports WHERE tenant_id=%s AND report_id=%s",
                                (tenant_id, report))
                    available = cur.fetchone() is not None and visible and source_live
                    current, report_id = ("admitted", str(report)) if available else ("unconfirmed", None)
                elif row["origin_overflow_id"]:
                    visible = authority.read_scope(cur, row).source_resolution
                    cur.execute("SELECT 1 FROM spine.intake_overflow WHERE tenant_id=%s AND overflow_id=%s",
                                (tenant_id, row["origin_overflow_id"]))
                    current, report_id = ("queued", None) if cur.fetchone() and visible and source_live else ("unconfirmed", None)
                else:
                    current, report_id = "unconfirmed", None
                return {"initial_outcome": original, "current_resolution": current,
                        "report_id": report_id}


# Synchronous nested producers share only this connection's owned transaction.
# Entry participation releases after commit/rollback, never at helper return.
_RECEIPT_TRANSACTION = ContextVar("member_web_receipt_transaction", default=None)


def _join_drain_operation(scope, authority):
    if authority not in scope[3]:
        try:
            scope[3][authority] = scope[1].enter_context(authority.drain_operation())
        except Unavailable:
            # Closed for a restore or a rollback. This transaction links no
            # web attempt, and the ordinary report it carries still commits:
            # a legacy submission never had an attempt to link.
            scope[3][authority] = None


@contextmanager
def ordinary_receipt_transaction(conn, *, drain=False, authority=AUTHORITY):
    """Enclose the actual transaction; reuse its scope through nested savepoints.

    Drain entry registers before transaction work, independently of whether a
    later lookup finds a mapping. An arbitrary caller-owned transaction needs
    this scope established before its outer transaction to permit mapped work.
    """
    existing = _RECEIPT_TRANSACTION.get()
    if existing is not None and existing[0] is conn:
        if drain:
            _join_drain_operation(existing, authority)
        yield
        return
    # Never promote an unknown enclosing transaction's savepoint into a commit.
    owns_exit = conn.info.transaction_status.name == "IDLE"
    with ExitStack() as leases:
        scope = (conn, leases, owns_exit, {})
        token = _RECEIPT_TRANSACTION.set(scope)
        try:
            if drain:
                _join_drain_operation(scope, authority)
            yield
        finally:
            _RECEIPT_TRANSACTION.reset(token)


def _holds_drain_lease(cur, tenant_id, authority):
    # The lease was retained before database work. Never acquire a reopened
    # generation here, including on the CLOSED no-link path. Without it the
    # drain links nothing; it never fails the report it is landing.
    scope = _RECEIPT_TRANSACTION.get()
    if scope is None or scope[0] is not cur.connection or not scope[2]:
        return False
    participation = scope[3].get(authority)
    with authority._condition:
        return not (participation is None or not participation[2]
                    or participation[1] is None
                    or participation[0] != authority._generation
                    or participation[1] is not authority._profile
                    or str(tenant_id) != participation[1].tenant_id)


def link_ordinary_receipt(cur, tenant_id, claimed_overflow_id, actual_report_id,
                          authority=AUTHORITY):
    """Called before the queue DELETE, in the actual ordinary-drain transaction."""
    cur.execute("SELECT * FROM spine.member_web_attempts "
                "WHERE tenant_id=%s AND origin_overflow_id=%s FOR UPDATE",
                (tenant_id, claimed_overflow_id))
    fact = cur.fetchone()
    if fact is None:
        return NO_WEB_MAPPING
    row = dict(zip((c.name for c in cur.description), fact))
    if not _holds_drain_lease(cur, tenant_id, authority):
        return UNLINKED
    if (row["state"] == "CLOSED"):
        return KNOWN_CLOSED_NO_LINK
    if row["state"] != "COMMITTED" or row["initial_disposition"] != "queued":
        raise RuntimeError("FD1C_LINEAGE_STATE")
    try:
        authority.eligible(cur, row, admission=False)
        authority._clock(cur, str(tenant_id), str(row["source_clock_id"]),
                         row["source_policy_ref"])
    except Expired:
        return KNOWN_CLOSED_NO_LINK
    except Unavailable:
        # The current owner cannot certify this attempt (an earlier
        # generation, a retired key): no link, and the report still lands.
        return UNLINKED
    if row["current_report_id"] is not None:
        if str(row["current_report_id"]) == str(actual_report_id):
            return LINKED
        raise RuntimeError("FD1C_LINEAGE_CONFLICT")
    association = authority._source_owner(cur, str(tenant_id), str(actual_report_id), claimed_overflow_id)
    if not isinstance(association, SourceAssociation):
        raise RuntimeError("FD1C_LINEAGE_POLICY")
    authority._clock(cur, str(tenant_id), association.clock_id, association.policy_ref)
    cur.execute("UPDATE spine.member_web_attempts SET current_report_id=%s,"
                "source_policy_ref=%s,source_policy_version=%s,source_clock_id=%s "
                "WHERE tenant_id=%s AND attempt_id=%s AND current_report_id IS NULL",
                (actual_report_id,association.policy_ref,association.policy_version,
                 association.clock_id,tenant_id,row["attempt_id"]))
    if cur.rowcount != 1:
        raise RuntimeError("FD1C_LINEAGE_COUNT")
    return LINKED


def erase_attempt(conn, tenant_id, attempt):
    """Qualified lifecycle owner and POST serialize on the same existing row."""
    _outer_connection(conn)
    with conn.transaction():
        with conn.cursor() as cur:
            _tenant(cur, tenant_id)
            _row(cur, tenant_id, attempt)
            cur.execute("DELETE FROM spine.member_web_attempts WHERE tenant_id=%s AND attempt_id=%s",
                        (tenant_id, attempt))
            if cur.rowcount != 1:
                raise RuntimeError("FD1C_ERASURE_COUNT")


def close_source_mapping(cur, *, tenant_id, report_id=None, overflow_id=None):
    """Qualified lifecycle owner; lock before closing to serialize with submit/drain.

    This closes the receipt linkage only. It does not delete queue content,
    replace source-clock authority, or mint an expiry/tombstone.
    """
    if (report_id is None) == (overflow_id is None):
        raise ValueError("FD1C_ERASURE_SOURCE")
    source_column = "current_report_id" if report_id is not None else "origin_overflow_id"
    source_id = report_id if report_id is not None else overflow_id
    # A zero here reads as "nothing to close"; the one guard refuses a
    # session that cannot see this tenant instead (tenancy.py).
    assert_session_tenant(cur, tenant_id)
    cur.execute(
        "SELECT attempt_id FROM spine.member_web_attempts WHERE tenant_id=%s AND "
        + source_column + "=%s FOR UPDATE", (tenant_id, source_id))
    rows = cur.fetchall()
    for (attempt_id,) in rows:
        cur.execute(
            "UPDATE spine.member_web_attempts SET state='CLOSED' WHERE tenant_id=%s "
            "AND attempt_id=%s AND state='COMMITTED'", (tenant_id, attempt_id))
        if cur.rowcount not in (0, 1):
            raise RuntimeError("FD1C_ERASURE_COUNT")
    return len(rows)
