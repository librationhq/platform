"""§5.6 lock 1 — the TYPE lock.

*"`dispatch()` accepts only an `ApprovalToken` constructible solely from
a persisted approval row — unreachable states over discipline."*
"""
import sys
import pathlib
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.token import (  # noqa: E402
    ApprovalToken, commit_fields, issue_token, load_token,
    snapshot_commitment)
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
                    # NOTE: only ONE graph release is seeded, so this
                    # row cannot move the release axis. Named rather
                    # than quietly dropped — the release leg of the
                    # commitment is UNWITNESSED until a second
                    # ratified release exists to move it to.
                    ("release", {**base, "r": RELEASE}),
                    ("digest", {**base, "d": b"\x08" * 32}),
                    ("thresholds", {**base, "t": '{"depth_bound": 2}'})):
                cur.execute(
                    "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
                    "criteria_version, graph_release_ref, memberships_digest, "
                    "threshold_versions, recipient_count) VALUES "
                    "(%s,%s,%s,%s,%s,%s,1) RETURNING snapshot_id",
                    (T1, card, row["v"], row["r"], row["d"], row["t"]))
                sid = str(cur.fetchone()[0])
                seen[name] = snapshot_commitment(self.conn, tenant_id=T1,
                                                 snapshot_id=sid)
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
