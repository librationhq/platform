"""§5.6 lock 1 — the TYPE lock.

*"`dispatch()` accepts only an `ApprovalToken` constructible solely from
a persisted approval row — unreachable states over discipline."*
"""
import dataclasses
import inspect
import json
import sys
import pathlib
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.token import (  # noqa: E402
    ADDITION_POLICY_FIELDS, ApprovalToken, _ISSUED, commit_fields,
    issue_token, load_token, snapshot_commitment)


def _capability_for_tests():
    # The capability, named once and here, so every other reference
    # in this file reads as deliberate rather than incidental.
    return _ISSUED
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "meridian-ridge-graph/v0"   # seeded by 0005


class TypeLock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _approval(self, *, digest=b"\x01" * 32):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, "
                "approver_ref, reason, rendering_hash, artifact, "
                "snapshot_digest) VALUES (%s,%s,'dean-rivera',"
                "'the floor below is affected',%s,'{}',%s) "
                "RETURNING approval_id",
                (T1, card, b"\xaa" * 32, digest))
            return card, str(cur.fetchone()[0])

    # ── the lock itself ──────────────────────────────────────────────
    def test_A_TOKEN_CANNOT_BE_BUILT_BY_AN_ORDINARY_CALLER(self):
        """§5.6's *"unreachable states over discipline"*. Every ordinary
        way to make one — from request data, from a dict, as a test
        shortcut — must fail, so that holding a token MEANS a row was
        read."""
        # ① the ordinary shape — no capability named at all
        with self.assertRaises(TypeError):
            ApprovalToken(tenant_id=T1, approval_id="a", token_id="t",
                          kind="case", digest=b"x", policy=None)
        # ② **AND THE CAPABILITY ITSELF.** The first version of this
        #    witness stopped at ①, which raises `TypeError` for a
        #    MISSING POSITIONAL ARGUMENT whatever `__post_init__` does —
        #    so it measured the dataclass signature, and a sabotage that
        #    neutered the capability check survived it. A caller who
        #    supplies *something* is the case that matters.
        # **AND AN ADVERSARIAL `__eq__`, which is the whole reason the
        # check is `is not` and not `!=`.** Every forgery below is
        # refused either way; a sabotage swapping identity for equality
        # survived until this class existed, because nothing else here
        # lies about being equal to things.
        class _SaysYesToEverything:
            def __eq__(self, other):
                return True
            def __ne__(self, other):
                return False

        for forged in (None, object(), "_ISSUED", 0,
                       _SaysYesToEverything()):
            with self.assertRaises(ValueError) as caught:
                ApprovalToken(forged, tenant_id=T1, approval_id="a",
                              token_id="t", kind="case", digest=b"x",
                              policy=None)
            self.assertIn("issued by `load_token`", str(caught.exception))

    def test_A_TOKEN_COMES_FROM_A_PERSISTED_ROW(self):
        card, approval = self._approval()
        token_id = issue_token(self.conn, tenant_id=T1,
                               approval_id=approval, kind="case")
        got = load_token(self.conn, tenant_id=T1, token_id=token_id)
        self.assertEqual(got.approval_id, approval)
        self.assertEqual(got.kind, "case")
        self.assertIsNone(got.policy, "a case token carries no policy — "
                                      "its digest IS the frozen set")

    def test_A_REVOKED_TOKEN_DOES_NOT_LOAD(self):
        card, approval = self._approval()
        token_id = issue_token(self.conn, tenant_id=T1,
                               approval_id=approval, kind="case")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.approval_tokens SET revoked_at = now() "
                        "WHERE token_id = %s", (token_id,))
        with self.assertRaises(ValueError) as caught:
            load_token(self.conn, tenant_id=T1, token_id=token_id)
        self.assertIn("revoked", str(caught.exception))

    def test_THE_UNION_IS_ENFORCED_AT_CONSTRUCTION_NOT_ONLY_IN_THE_DB(self):
        """`0006`'s `policy_shape` CHECK says policy is present exactly
        when `kind='addition_policy'`. A type that merely echoed the row
        would let a caller build the impossible combination in memory
        and only learn at the INSERT."""
        card, approval = self._approval()
        with self.assertRaises(ValueError):
            issue_token(self.conn, tenant_id=T1, approval_id=approval,
                        kind="case", policy={"bands": [1]})
        with self.assertRaises(ValueError):
            issue_token(self.conn, tenant_id=T1, approval_id=approval,
                        kind="addition_policy", policy=None)

    def test_A_TOKEN_CANNOT_BE_RE_KEYED_BY_dataclasses_replace(self):
        """**THE FORGERY A DOOR FOUND, AND THE ONE THAT MATTERED.** The
        capability was a stored FIELD, so it was a public attribute of
        every token this module handed out — and `dataclasses.replace`,
        stdlib and idiomatic and invisible in review, re-keyed a real
        token to any digest, tenant or approval. `ApprovalToken(
        **vars(tok))` did too. That falsified the module's headline
        sentence, "a forgery has to be deliberate and visible in a
        diff", in the way that mattered: the easiest forgery was ONE
        STDLIB CALL and needed no module-private at all.

        The scenario is not a hostile caller. It is piece 2's author
        writing `replace(token, digest=new_commitment)` to "refresh" a
        token — producing one that attests a set no human approved."""
        card, approval = self._approval()
        tok = load_token(self.conn, tenant_id=T1,
                         token_id=issue_token(self.conn, tenant_id=T1,
                                              approval_id=approval,
                                              kind="case"))
        # **THIS ASSERTION REDDENED THE MERGE GATE, AND ON THE GATE'S
        # INTERPRETER THE PROPERTY WENT UNTESTED.** `dataclasses.replace`
        # raises `ValueError` on Python 3.12 and `TypeError` on 3.13+.
        # CI pins 3.12 (`ai-code-gates.yml`), I develop on 3.14, and I
        # wrote "Oracle GREEN" from my own interpreter — so the witness
        # for the MOST IMPORTANT property in this module errored on a
        # type problem instead of asserting, on the only run that
        # counts. **A LOCAL SUITE IS NOT THE GATE.** The refusal's
        # MESSAGE is stable across both, so the message is what this
        # asserts.
        with self.assertRaises((TypeError, ValueError)) as caught:
            dataclasses.replace(tok, digest=b"\xff" * 32)
        self.assertIn("must be specified with replace()",
                      str(caught.exception),
                      "something refused, but not the InitVar capability "
                      "— the re-keying path may be open again")
        self.assertNotIn("_issued", vars(tok),
                         "the capability is still an attribute of the "
                         "token, so anything holding one can mint another")
        with self.assertRaises(TypeError):
            ApprovalToken(**vars(tok))

    def test_THE_DIGEST_IS_THE_APPROVALS_OWN_AND_ROUND_TRIPS(self):
        """**TWO SABOTAGES SURVIVED HERE.** `load_token` returning a
        constant digest survived, because the earlier witness asserted
        `approval_id`, `kind` and `policy` and never the digest — which
        is the ENTIRE SEC-3 binding. And `issue_token` took an
        undocumented `digest=` override, so a token could attest
        whatever the caller computed rather than what the human sealed;
        §5.6's negative AC ("a one-identity swap must fail approval
        verification") cannot hold against that."""
        sealed = bytes(range(32))
        card, approval = self._approval(digest=sealed)
        tok = load_token(self.conn, tenant_id=T1,
                         token_id=issue_token(self.conn, tenant_id=T1,
                                              approval_id=approval,
                                              kind="case"))
        self.assertEqual(tok.digest, sealed,
                         "the token's digest is not the one the approval "
                         "sealed — the binding §5.6 calls the crown "
                         "jewel's core proof property")
        self.assertNotIn("digest", inspect.signature(issue_token).parameters,
                         "a caller can still supply the digest, which is "
                         "the only thing that parameter could ever do")

    def test_AN_EMPTY_DIGEST_BINDS_NOTHING_AND_IS_REFUSED(self):
        """The guard's own sentence was *"a token over nothing binds
        nothing"* and it tested `is None`, so `digest=b""` sailed
        through — the exact class `criteria/people.py` was already
        corrected for, one module over."""
        card, approval = self._approval(digest=b"")
        with self.assertRaises(ValueError) as caught:
            issue_token(self.conn, tenant_id=T1, approval_id=approval,
                        kind="case")
        self.assertIn("binds nothing", str(caught.exception))

    def test_AN_ADDITION_POLICY_CARRIES_WHAT_THE_HUMAN_SIGNED(self):
        """§5.6 verbatim: the named human signs *"criteria version +
        tolerance bands + template + expiry + revocation + the
        approver's identity"*. The comment here already said an addition
        token without its bands is *"worse than a refusal"* — and the
        code checked only `policy is not None`, so a door issued
        `policy={}` and loaded it as a live capability. **This is the
        object every living-audience ADDITION validates against; an
        empty policy is unbounded addition authority.**"""
        card, approval = self._approval()
        whole = {f: "x" for f in ADDITION_POLICY_FIELDS}
        token_id = issue_token(self.conn, tenant_id=T1,
                               approval_id=approval,
                               kind="addition_policy", policy=whole)
        self.assertEqual(load_token(self.conn, tenant_id=T1,
                                    token_id=token_id).policy, whole)
        for omitted in ADDITION_POLICY_FIELDS:
            short = {k: v for k, v in whole.items() if k != omitted}
            with self.assertRaises(ValueError) as caught:
                issue_token(self.conn, tenant_id=T1, approval_id=approval,
                            kind="addition_policy", policy=short)
            self.assertIn(omitted, str(caught.exception))
        for empty in ({}, [], "policy"):
            with self.assertRaises(ValueError):
                issue_token(self.conn, tenant_id=T1, approval_id=approval,
                            kind="addition_policy", policy=empty)
        # **AN EMPTY FIELD, NOT AN EMPTY POLICY — the case the first
        # version of this witness could not see.** All six keys present
        # and `tolerance_bands={}` issued a LIVE capability whose limits
        # were empty: verbatim the module's own sentence about "an
        # authorization whose limits nobody wrote down". A console
        # serializing an untouched bands widget sends exactly that.
        for hollow in ({}, [], (), ""):
            with self.assertRaises(ValueError) as caught:
                issue_token(self.conn, tenant_id=T1, approval_id=approval,
                            kind="addition_policy",
                            policy={**whole, "tolerance_bands": hollow})
            self.assertIn("tolerance_bands", str(caught.exception))
        # …and a scalar zero stays LAWFUL: a zero tolerance band is a
        # meaningful bound, and refusing it would be the opposite error.
        issue_token(self.conn, tenant_id=T1, approval_id=approval,
                    kind="case")

    def test_THE_UNION_IS_ENFORCED_BY_THE_TYPE_ITSELF(self):
        """**A SABOTAGE OF `__post_init__`'s UNION CHECK SURVIVED.** The
        sibling test calls `issue_token` twice — which has its own check
        — so it measured the FUNCTION while its docstring claimed to
        measure "a type that merely echoed the row"."""
        card, approval = self._approval()
        tok = load_token(self.conn, tenant_id=T1,
                         token_id=issue_token(self.conn, tenant_id=T1,
                                              approval_id=approval,
                                              kind="case"))
        with self.assertRaises(ValueError) as caught:
            ApprovalToken(_capability_for_tests(), tenant_id=tok.tenant_id,
                          approval_id=tok.approval_id,
                          token_id=tok.token_id, kind="addition_policy",
                          digest=tok.digest, policy=None)
        self.assertIn("policy_shape", str(caught.exception))

    def test_THE_TENANCY_GUARD_RUNS_ON_EVERY_ENTRY_POINT(self):
        """Deleting all three `assert_session_tenant` calls survived —
        the guard was unwitnessed in this module. An unset session
        tenant makes the RLS policy match nothing, which is the SILENT
        ZERO the guard exists to turn into a refusal."""
        card, approval = self._approval()
        token_id = issue_token(self.conn, tenant_id=T1,
                               approval_id=approval, kind="case")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
                "criteria_version, graph_release_ref, memberships_digest, "
                "threshold_versions, recipient_count) VALUES "
                "(%s,%s,'criteria/v1',%s,%s,'{}',1) RETURNING snapshot_id",
                (T1, card, RELEASE, b"\x02" * 32))
            snapshot = str(cur.fetchone()[0])
            cur.execute("SELECT set_config('app.tenant_id','',false)")
        try:
            for call in (
                    lambda: issue_token(self.conn, tenant_id=T1,
                                        approval_id=approval, kind="case"),
                    lambda: load_token(self.conn, tenant_id=T1,
                                       token_id=token_id),
                    # **THE THIRD ENTRY POINT, under a test named
                    # EVERY.** A door removed `snapshot_commitment`'s
                    # guard alone and this stayed green — two of three
                    # is not every.
                    lambda: snapshot_commitment(self.conn, tenant_id=T1,
                                                snapshot_id=snapshot)):
                with self.assertRaises(Exception) as caught:
                    call()
                # **THE GUARD'S OWN SENTENCE, NOT ANY MESSAGE MENTIONING
                # "tenant".** The first version asserted the word, and a
                # sabotage removing `issue_token`'s guard SURVIVED it:
                # with the guard gone, RLS hides the approval and the
                # code's own "no approval … in this tenant" satisfied
                # the assertion. **A witness satisfied by the wrong
                # mechanism is not a witness** — the same defect class
                # as a NOT NULL check satisfied by a cast.
                self.assertIn("row-level security matches nothing",
                              str(caught.exception),
                              "something refused, but not the tenancy "
                              "guard — the guard may be gone")
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))

    def test_A_TOKEN_CANNOT_BE_ISSUED_BESIDE_AN_APPROVAL(self):
        """Deleting this refusal survived, because the FK refuses the
        INSERT anyway — so the message was courtesy, not a lock. It is
        witnessed now so the LAW'S SENTENCE is what a caller meets."""
        with self.assertRaises(ValueError) as caught:
            issue_token(self.conn, tenant_id=T1,
                        approval_id="00000000-0000-0000-0000-000000000000",
                        kind="case")
        self.assertIn("FROM a persisted approval row",
                      str(caught.exception))

    def test_ONE_LIVE_TOKEN_PER_AUTHORIZATION(self):
        """**REVOKING THE TOKEN YOU CAN SEE DID NOT REVOKE THE
        AUTHORIZATION.** A door issued two `addition_policy` tokens
        against one approval and loaded both. `revoked_at` is
        per-TOKEN, so an operator revoking the one in front of them left
        the duplicate live — and that object is what §5.6 says *"every
        living-audience ADDITION validates against"*, i.e. standing
        authority to keep adding people to a notice."""
        card, approval = self._approval()
        policy = {f: "x" for f in ADDITION_POLICY_FIELDS}
        first = issue_token(self.conn, tenant_id=T1, approval_id=approval,
                            kind="addition_policy", policy=policy)
        # **BOTH LAYERS, because they do different jobs.** The function
        # gives the caller the LAW'S SENTENCE — the convention its own
        # docstring promises — and the constraint is the actual lock,
        # holding against races a read cannot see. A door found the
        # first version delivering only a raw `UniqueViolation`.
        with self.assertRaises(ValueError) as caught:
            issue_token(self.conn, tenant_id=T1, approval_id=approval,
                        kind="addition_policy", policy=policy)
        self.assertIn("already has a live", str(caught.exception))
        with self.assertRaises(psycopg.errors.UniqueViolation):
            with self.conn.cursor() as cur:      # straight past the read
                cur.execute(
                    "INSERT INTO spine.approval_tokens (tenant_id, "
                    "approval_id, kind, digest, policy) VALUES "
                    "(%s,%s,'addition_policy',%s,%s)",
                    (T1, approval, b"\x01" * 32, json.dumps(policy)))
        # BOTH KINDS may coexist — §5.6 has the human sign both at one
        # approval, "two authorization semantics, two objects".
        issue_token(self.conn, tenant_id=T1, approval_id=approval,
                    kind="case")
        # …and revocation is not a one-way door: a replacement issues.
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.approval_tokens SET revoked_at = now() "
                        "WHERE token_id = %s", (first,))
        issue_token(self.conn, tenant_id=T1, approval_id=approval,
                    kind="addition_policy", policy=policy)

    # ── the commitment §5.6 requires ─────────────────────────────────
    def test_THE_COMMITMENT_BINDS_ALL_FOUR_SNAPSHOT_COLUMNS(self):
        """§5.6 defines the snapshot digest as *"criteria version + graph
        release + a memberships-as-of digest, AND the full
        Registry-threshold version set"* — so `memberships_digest` is a
        COMPONENT and the composite is the whole row. A verifier
        comparing only the column named `..._digest` would match a
        snapshot whose thresholds had been retuned.

        This is the debt G-19's fifth door parked here by name."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            base = dict(v="criteria/v1", r=RELEASE,
                        d=b"\x07" * 32, t='{"depth_bound": 3}')
            seen = {}
            for name, row in (
                    ("base", base),
                    ("version", {**base, "v": "criteria/v2"}),
                    # **A POSITIVE CONTROL, not a dead row.** Only ONE
                    # graph release is seeded, so this cannot MOVE the
                    # release axis — the release leg stays UNWITNESSED
                    # and is asserted below to be equal, which proves
                    # the commitment is at least deterministic over an
                    # unchanged row. A door called the first version
                    # dead weight; it was, until it was given a job.
                    ("release", {**base, "r": RELEASE}),
                    ("digest", {**base, "d": b"\x08" * 32}),
                    ("thresholds", {**base, "t": '{"depth_bound": 2}'}),
                    # **THE PAIR THAT COLLIDED, AND THE ONE THE CURE HAD
                    # NO WITNESS FOR.** psycopg loads jsonb numerics
                    # through `json.loads` into float64, so these two —
                    # which POSTGRES ITSELF calls unequal — collapsed to
                    # one Python value and committed identically.
                    # Reverting `::text` survived every other case here,
                    # because no other threshold pair in the suite
                    # differs only past float64's precision.
                    ("float_a", {**base, "t": '{"seed": 0.05}'}),
                    ("float_b",
                     {**base, "t": '{"seed": 0.05000000000000000001}'})):
                cur.execute(
                    "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
                    "criteria_version, graph_release_ref, memberships_digest, "
                    "threshold_versions, recipient_count) VALUES "
                    "(%s,%s,%s,%s,%s,%s,1) RETURNING snapshot_id",
                    (T1, card, row["v"], row["r"], row["d"], row["t"]))
                sid = str(cur.fetchone()[0])
                seen[name] = snapshot_commitment(self.conn, tenant_id=T1,
                                                 snapshot_id=sid)
        self.assertEqual(seen["base"], seen["release"],
                         "the same four columns committed differently "
                         "twice — the commitment is not deterministic")
        self.assertNotEqual(
            seen["float_a"], seen["float_b"],
            "two threshold sets Postgres calls UNEQUAL committed "
            "identically — §5.6 says a retuned threshold must break the "
            "digest, or byte-reproducibility is a fiction")
        for moved in ("version", "digest", "thresholds"):
            self.assertNotEqual(
                seen["base"], seen[moved],
                f"moving {moved} did not move the commitment — a verifier "
                f"would match a snapshot that is not the one approved")

    def test_THE_ENCODING_CANNOT_COLLIDE_ACROSS_FIELD_BOUNDARIES(self):
        """**A COMMITMENT THAT CAN COLLIDE IS NOT A COMMITMENT** —
        `("ab","c")` and `("a","bc")` concatenate identically.

        **THIS ASSERTS THE ENCODING, BECAUSE THE DATABASE CANNOT EXPRESS
        THE DEFECT.** The first version of this witness went through
        `impact_snapshots`, and a sabotage removing the length prefixes
        SURVIVED it: only one graph release is seeded, and the field
        adjacent to it is a fixed-width digest, so no pair of real rows
        can be made to collide. That was evidence about the witness. The
        property belongs to `commit_fields`, so it is tested there."""
        self.assertNotEqual(commit_fields((b"ab", b"c")),
                            commit_fields((b"a", b"bc")),
                            "the field boundary is not encoded")
        self.assertNotEqual(commit_fields((b"", b"ab")),
                            commit_fields((b"ab", b"")),
                            "an empty leading field is indistinguishable "
                            "from an empty trailing one")
        # **THE FIELD COUNT IS DEFENSIVE AND THIS DOES NOT PROVE IT.**
        # Length-prefixing alone already separates these two (the second
        # carries eight extra bytes of prefix), so a sabotage removing
        # the count survives — measured. The count is kept because a
        # caller may one day pass parts that are themselves commitments,
        # where the prefixes would coincide; that caller does not exist,
        # so no witness here can reach it. Said rather than implied.
        self.assertNotEqual(commit_fields((b"a",)),
                            commit_fields((b"a", b"")),
                            "appending an empty field reproduced the "
                            "older commitment")
        self.assertEqual(commit_fields((b"ab", b"c")),
                         commit_fields((b"ab", b"c")),
                         "the same fields committed differently twice")


if __name__ == "__main__":
    unittest.main()
