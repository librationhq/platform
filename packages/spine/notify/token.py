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
was read**, and a forgery has to be deliberate and visible in a diff.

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
from dataclasses import dataclass, field

from packages.spine.tenancy import assert_session_tenant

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
    _issued: object
    tenant_id: str
    approval_id: str
    token_id: str
    kind: str
    digest: bytes
    policy: dict | None = None

    def __post_init__(self):
        if self._issued is not _ISSUED:
            raise ValueError(
                "an ApprovalToken is issued by `load_token`, from a "
                "persisted approval row — §5.6's first lock")
        _assert_union(self.kind, self.policy)


def _assert_union(kind: str, policy) -> None:
    """`0006`'s `policy_shape`, enforced where the value is BUILT.

    **A TYPE'S CLAIM MUST BE ENFORCED AT CONSTRUCTION.** The CHECK
    constraint alone would let a caller hold the impossible combination
    in memory and learn only at the INSERT — and an addition token
    without its bands is an authorization whose limits nobody wrote
    down, which is worse than a refusal.
    """
    if kind not in KINDS:
        raise ValueError(f"{kind!r} is not one of {KINDS} (0006's CHECK)")
    if (kind == "addition_policy") != (policy is not None):
        raise ValueError(
            f"kind={kind!r} with policy={'a policy' if policy else 'none'}: "
            f"0006's policy_shape CHECK says a policy is present exactly "
            f"when kind='addition_policy' — the case token's digest IS "
            f"the frozen set and carries none")


def issue_token(conn, *, tenant_id: str, approval_id: str, kind: str,
                policy: dict | None = None, digest: bytes | None = None
                ) -> str:
    """Persist a token against an existing approval; return its id.

    The union is checked HERE, before the INSERT, so the caller gets the
    law's sentence rather than a constraint-violation traceback.
    """
    _assert_union(kind, policy)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT snapshot_digest FROM spine.approvals WHERE tenant_id = %s "
            "AND approval_id = %s", (tenant_id, approval_id))
        row = cur.fetchone()
        if row is None:
            raise ValueError(
                f"no approval {approval_id!r} in this tenant: a token is "
                f"issued FROM a persisted approval row, never beside one")
        if digest is None:
            digest = row[0]
        if digest is None:
            raise ValueError(
                f"approval {approval_id!r} carries no snapshot digest and "
                f"none was supplied; §5.6 binds the approval to the "
                f"recipient SET, and a token over nothing binds nothing")
        cur.execute(
            "INSERT INTO spine.approval_tokens (tenant_id, approval_id, "
            "kind, digest, policy) VALUES (%s,%s,%s,%s,%s) "
            "RETURNING token_id",
            (tenant_id, approval_id, kind, bytes(digest),
             json.dumps(policy) if policy is not None else None))
        return str(cur.fetchone()[0])


def load_token(conn, *, tenant_id: str, token_id: str) -> ApprovalToken:
    """**THE ONLY LAWFUL PRODUCER OF AN `ApprovalToken`.**"""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT approval_id, kind, digest, policy, revoked_at FROM "
            "spine.approval_tokens WHERE tenant_id = %s AND token_id = %s",
            (tenant_id, token_id))
        row = cur.fetchone()
    if row is None:
        raise ValueError(f"no approval token {token_id!r} in this tenant")
    approval_id, kind, digest, policy, revoked_at = row
    if revoked_at is not None:
        # A revocation must not merely be *recorded*. §5.6's epoch law
        # exists because "checks without a fence are a race, not a
        # lock" — and the first fence is that a revoked token never
        # becomes a capability at all.
        raise ValueError(
            f"approval token {token_id!r} was revoked at {revoked_at}")
    return ApprovalToken(
        _ISSUED, tenant_id=tenant_id, approval_id=str(approval_id),
        token_id=str(token_id), kind=kind, digest=bytes(digest),
        policy=policy)


def snapshot_commitment(conn, *, tenant_id: str, snapshot_id: str) -> bytes:
    """The composite §5.6 calls *"the impact.assessed snapshot digest"*.

    **THE DEBT G-19's FIFTH DOOR PARKED HERE BY NAME.** §5.6 defines it
    as *"criteria version + graph release + a memberships-as-of digest,
    AND the full Registry-threshold version set the computation
    consumed"* — so `memberships_digest` is a COMPONENT and the
    composite is the whole row. A verifier comparing only the column
    NAMED `..._digest` would match a snapshot whose thresholds had been
    retuned between approval and replay, which §5.6 calls the fiction
    that makes byte-reproducibility meaningless.

    **CANONICALIZED HERE, NOT INHERITED.** `threshold_versions` is
    `jsonb`, and Postgres normalizes its key order LENGTH-first then
    bytewise — neither insertion nor lexicographic. So this defines its
    own canonical form rather than trusting the column's.

    **AND EVERY FIELD IS LENGTH-PREFIXED**, because concatenation alone
    lets two different rows produce identical bytes: `("ab","c")` and
    `("a","bc")` collide, and a commitment that can collide is not one.
    """
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT criteria_version, graph_release_ref, memberships_digest, "
            "threshold_versions FROM spine.impact_snapshots WHERE "
            "tenant_id = %s AND snapshot_id = %s", (tenant_id, snapshot_id))
        row = cur.fetchone()
    if row is None:
        raise ValueError(f"no impact snapshot {snapshot_id!r} in this tenant")
    version, release, memberships, thresholds = row
    return commit_fields((
        version.encode(),
        release.encode(),
        bytes(memberships),
        # **`sort_keys` IS DEFENSIVE HERE, AND ITS DEFECT IS NOT
        # REACHABLE THROUGH THIS PATH — said rather than implied.** A
        # `jsonb` value arrives from psycopg as a dict whose order
        # Postgres already fixed (LENGTH-first, then bytewise), so
        # removing `sort_keys` changes nothing a database round-trip can
        # show, and a sabotage of it survives. It is kept because this
        # function's contract is "the same evidence commits the same
        # way" and a future caller may hand it a dict that never met
        # `jsonb`. The criteria slice shipped exactly this construct
        # while CLAIMING it made the digest canonical; it did not, and
        # the claim is not repeated here.
        json.dumps(thresholds, sort_keys=True,
                   separators=(",", ":")).encode(),
    ))


def commit_fields(parts: tuple[bytes, ...]) -> bytes:
    """Commit to an ORDERED TUPLE of fields, not to their concatenation.

    **A COMMITMENT THAT CAN COLLIDE IS NOT A COMMITMENT.** Concatenating
    without delimiters makes `("ab","c")` and `("a","bc")` produce
    identical bytes, so two different snapshots would verify against one
    approval. Each field is length-prefixed and the FIELD COUNT rides
    too, so a future field cannot be appended in a way that reproduces
    an older commitment.

    Extracted from `snapshot_commitment` because the property is about
    the ENCODING and the database cannot express it: only one graph
    release is seeded and the other adjacent field is a fixed-width
    digest, so no pair of real rows can be made to collide. A sabotage
    of the length prefixes survived a witness that went through the
    database — evidence about the witness, not about the code.
    """
    h = hashlib.blake2b(digest_size=32)
    # **THE FIELD COUNT IS BELT AND BRACES, and a sabotage removing it
    # SURVIVES — measured, and said rather than left to read as a live
    # guard.** Length-prefixing alone already separates every pair this
    # module can produce. The count earns its place only if a caller
    # passes parts that are themselves commitments, where the prefixes
    # would coincide; no such caller exists, so nothing witnesses it.
    h.update(len(parts).to_bytes(2, "big"))
    for part in parts:
        h.update(len(part).to_bytes(8, "big"))
        h.update(part)
    return h.digest()
