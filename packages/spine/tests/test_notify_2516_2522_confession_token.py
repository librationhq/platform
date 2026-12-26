"""Issues #2516 and #2522 zero-DB offline witnesses.

#2516: authorize_confession_send / authorize_confession_send_record must check
conn.autocommit (without opening an implicit transaction) and enforce
assert_session_tenant BEFORE acquiring _ONE_CONFESSION_AT_A_TIME and BEFORE
acquiring pg_advisory_lock, and must canonicalize UUIDs in the advisory lock
key so uppercase/braced/32-hex spellings cannot bypass the lease.

#2522: ApprovalToken must support deterministic hashing consistent with ==
for both kind='case' and kind='addition_policy' (including nested mappings,
lists, and sets in policy), and load_token must select canonical t.tenant_id
and t.token_id from the database row so uppercase/braced/32-hex lookups
produce equal and equally-hashed ApprovalToken objects.
"""
from __future__ import annotations

import threading
import unittest
from datetime import datetime
from unittest.mock import MagicMock, patch
from uuid import UUID

from psycopg import pq

from packages.spine.notify import confession
from packages.spine.notify.token import (
    ADDITION_POLICY_FIELDS,
    ApprovalToken,
    _ISSUED,
    load_token,
)

TENANT_A = "00000000-0000-4000-8000-00000000000a"
TENANT_B = "00000000-0000-4000-8000-00000000000b"
CARD_ID = "00000000-0000-4000-8000-00000000001c"
CORRECTION_ID = "00000000-0000-4000-8000-00000000002d"
NOTICE_ID = "00000000-0000-4000-8000-00000000003e"
APPROVAL_ID = "00000000-0000-4000-8000-00000000004f"
TOKEN_ID = "00000000-0000-4000-8000-00000000005a"
APPROVER = "dean-rivera"
SELECTOR = {
    "operator_id": "00000000-0000-4000-8000-00000000006b",
    "handle": "ops-lead",
}
WINDOW = "2099-02-05T12:00:00.000123+05:30"
DIGEST = b"\x11" * 32


class _RecordingLock:
    """Drop-in lock wrapper that records every acquire attempt."""

    def __init__(self, timeline: list[str] | None = None) -> None:
        self._lock = threading.Lock()
        self.events: list[str] = []
        self._timeline = timeline

    def __enter__(self):
        self.events.append("enter")
        if self._timeline is not None:
            self._timeline.append("module_lock_enter")
        self._lock.acquire()
        return self

    def __exit__(self, exc_type, exc, tb):
        self.events.append("exit")
        self._lock.release()
        return False


def _sample_policy(*, reverse_keys: bool = False, members: int | float = 20) -> dict:
    if reverse_keys:
        bands = {
            "tiers": [
                {"limit": 5, "name": "tier-1"},
                {"limit": 10, "name": "tier-2"},
            ],
            "percent": 10,
            "members": members,
        }
        return {
            "approver_ref": APPROVER,
            "revocation": "rev-1",
            "expiry": "2099-03-01T00:00:00+00:00",
            "template": "tpl/v1",
            "tolerance_bands": bands,
            "criteria_version": "criteria/v1",
        }
    bands = {
        "members": members,
        "percent": 10,
        "tiers": [
            {"name": "tier-1", "limit": 5},
            {"name": "tier-2", "limit": 10},
        ],
    }
    return {
        "criteria_version": "criteria/v1",
        "tolerance_bands": bands,
        "template": "tpl/v1",
        "expiry": "2099-03-01T00:00:00+00:00",
        "revocation": "rev-1",
        "approver_ref": APPROVER,
    }


class ConfessionLeaseTenantGuard2516Tests(unittest.TestCase):
    def _autocommit_conn(self):
        conn = MagicMock(autocommit=True)
        conn.info.transaction_status = pq.TransactionStatus.IDLE
        cur = conn.cursor.return_value.__enter__.return_value
        return conn, cur

    def test_cross_tenant_and_bad_session_refuse_before_module_lock_and_advisory_lock(self):
        """Both authorize_confession_send and authorize_confession_send_record
        must refuse mismatched, unset, or malformed app.tenant_id BEFORE
        acquiring _ONE_CONFESSION_AT_A_TIME or executing pg_advisory_lock."""
        cases = (
            ("mismatched", lambda cur: setattr(cur.fetchone, "side_effect", [(TENANT_B,)])),
            ("unset", lambda cur: setattr(cur.fetchone, "side_effect", [(None,)])),
            (
                "malformed",
                lambda cur: setattr(
                    cur.execute,
                    "side_effect",
                    ValueError("invalid input syntax for type uuid"),
                ),
            ),
        )
        for fn_name, fn in (
            ("authorize_confession_send", confession.authorize_confession_send),
            ("authorize_confession_send_record", confession.authorize_confession_send_record),
        ):
            for label, configure in cases:
                with self.subTest(entrypoint=fn_name, session_case=label):
                    conn, cur = self._autocommit_conn()
                    configure(cur)
                    rec_lock = _RecordingLock()
                    with (
                        patch.object(confession, "_ONE_CONFESSION_AT_A_TIME", rec_lock),
                        patch.object(
                            confession,
                            "_authorize_under_the_lease_record",
                            side_effect=AssertionError("runner must not be entered"),
                        ),
                    ):
                        with self.assertRaises(ValueError) as caught:
                            fn(
                                conn,
                                tenant_id=TENANT_A,
                                card_id=CARD_ID,
                                correction_event_id=CORRECTION_ID,
                                expiry=datetime.fromisoformat(WINDOW),
                                authorizer=SELECTOR,
                            )
                    self.assertIn("tenant", str(caught.exception).lower())
                    self.assertEqual(
                        rec_lock.events,
                        [],
                        f"{fn_name} ({label}) acquired _ONE_CONFESSION_AT_A_TIME before tenant check",
                    )
                    executed = [c.args[0] for c in cur.execute.call_args_list]
                    self.assertTrue(
                        any("spine.current_tenant()" in sql for sql in executed),
                        f"expected spine.current_tenant() query, got {executed}",
                    )
                    self.assertFalse(
                        any("pg_advisory_lock" in sql or "pg_advisory_unlock" in sql for sql in executed),
                        f"{fn_name} ({label}) touched pg_advisory_lock before tenant check: {executed}",
                    )

    def test_non_autocommit_connection_refuses_before_cursor_or_locks(self):
        """A non-autocommit connection must be refused BEFORE opening any cursor
        (so psycopg3 never starts an implicit idle transaction) and BEFORE
        acquiring _ONE_CONFESSION_AT_A_TIME or pg_advisory_lock."""
        for fn_name, fn in (
            ("authorize_confession_send", confession.authorize_confession_send),
            ("authorize_confession_send_record", confession.authorize_confession_send_record),
        ):
            with self.subTest(entrypoint=fn_name):
                conn = MagicMock(autocommit=False)
                conn.info.transaction_status = pq.TransactionStatus.IDLE
                rec_lock = _RecordingLock()
                with patch.object(confession, "_ONE_CONFESSION_AT_A_TIME", rec_lock):
                    with self.assertRaises(ValueError) as caught:
                        fn(
                            conn,
                            tenant_id=TENANT_A,
                            card_id=CARD_ID,
                            correction_event_id=CORRECTION_ID,
                            expiry=datetime.fromisoformat(WINDOW),
                            authorizer=SELECTOR,
                        )
                self.assertIn("autocommit=False", str(caught.exception))
                self.assertIn("idle=True", str(caught.exception))
                conn.cursor.assert_not_called()
                self.assertEqual(rec_lock.events, [])

    def test_advisory_lock_key_canonicalizes_uuid_spellings(self):
        """Uppercase, braced, and 32-hex spellings of tenant_id and
        correction_event_id must hash to the exact same canonical advisory lock
        key as lowercase hyphenated UUIDs."""
        expected_key = f"confession:{TENANT_A}:{CORRECTION_ID}"
        variants = (
            ("lower", TENANT_A, CORRECTION_ID),
            ("upper", TENANT_A.upper(), CORRECTION_ID.upper()),
            ("braced", f"{{{TENANT_A.upper()}}}", f"{{{CORRECTION_ID.upper()}}}"),
            ("hex32", TENANT_A.replace("-", "").upper(), CORRECTION_ID.replace("-", "").upper()),
        )
        for label, tid, cid in variants:
            with self.subTest(variant=label):
                conn, cur = self._autocommit_conn()
                cur.fetchone.side_effect = [(UUID(TENANT_A),), (True,)]
                with patch.object(
                    confession, "_authorize_under_the_lease", return_value=NOTICE_ID
                ):
                    got = confession.authorize_confession_send(
                        conn,
                        tenant_id=tid,
                        card_id=CARD_ID,
                        correction_event_id=cid,
                        expiry=datetime.fromisoformat(WINDOW),
                        authorizer=SELECTOR,
                    )
                self.assertEqual(got, NOTICE_ID)
                lock_calls = [
                    c.args for c in cur.execute.call_args_list
                    if "pg_advisory_lock" in c.args[0] or "pg_advisory_unlock" in c.args[0]
                ]
                self.assertEqual(len(lock_calls), 2)
                self.assertEqual(lock_calls[0][1], (expected_key,))
                self.assertEqual(lock_calls[1][1], (expected_key,))

    def test_lawful_call_checks_tenant_strictly_before_module_lock_and_advisory_lock(self):
        """On a lawful call, assert_session_tenant must run strictly before
        _ONE_CONFESSION_AT_A_TIME is entered and strictly before pg_advisory_lock."""
        conn, cur = self._autocommit_conn()
        timeline: list[str] = []
        rec_lock = _RecordingLock(timeline=timeline)

        def tracked_execute(sql, params=None):
            if "spine.current_tenant()" in sql:
                timeline.append("current_tenant")
            elif "pg_advisory_lock" in sql:
                timeline.append("pg_advisory_lock")
            elif "pg_advisory_unlock" in sql:
                timeline.append("pg_advisory_unlock")

        cur.execute.side_effect = tracked_execute
        cur.fetchone.side_effect = [(UUID(TENANT_A),), (True,)]
        expected = confession.AuthorizedConfession(
            notice_id=NOTICE_ID, approved_by=APPROVER, authorized_by="ops-lead"
        )
        with (
            patch.object(confession, "_ONE_CONFESSION_AT_A_TIME", rec_lock),
            patch.object(
                confession, "_authorize_under_the_lease_record", return_value=expected
            ),
        ):
            got = confession.authorize_confession_send_record(
                conn,
                tenant_id=TENANT_A,
                card_id=CARD_ID,
                correction_event_id=CORRECTION_ID,
                expiry=datetime.fromisoformat(WINDOW),
                authorizer=SELECTOR,
            )
        self.assertEqual(got, expected)
        self.assertEqual(
            timeline,
            [
                "current_tenant",
                "module_lock_enter",
                "pg_advisory_lock",
                "pg_advisory_unlock",
            ],
        )


class ApprovalTokenHashAndCanonicalLoad2522Tests(unittest.TestCase):
    def test_case_and_addition_policy_tokens_are_hashable_in_sets_and_dicts(self):
        """hash(tok) must work for BOTH kind='case' and kind='addition_policy'
        (including nested dicts, lists, and sets in policy) without losing
        deep immutability."""
        case_tok = ApprovalToken(
            _ISSUED,
            tenant_id=TENANT_A,
            approval_id=APPROVAL_ID,
            token_id=TOKEN_ID,
            kind="case",
            digest=DIGEST,
            policy=None,
        )
        policy = _sample_policy()
        policy["tolerance_bands"]["tags"] = {"urgent", "stair"}
        add_tok = ApprovalToken(
            _ISSUED,
            tenant_id=TENANT_A,
            approval_id=APPROVAL_ID,
            token_id=TOKEN_ID,
            kind="addition_policy",
            digest=DIGEST,
            policy=policy,
        )
        self.assertIsInstance(hash(case_tok), int)
        self.assertIsInstance(hash(add_tok), int)
        lookup = {case_tok: "case-val", add_tok: "add-val"}
        self.assertEqual(lookup[case_tok], "case-val")
        self.assertEqual(lookup[add_tok], "add-val")
        self.assertEqual(len({case_tok, add_tok}), 2)
        # Nested mappings and sets remain unwritable.
        with self.assertRaises(TypeError):
            add_tok.policy["tolerance_bands"]["members"] = 9999
        self.assertIsInstance(add_tok.policy["tolerance_bands"]["tags"], frozenset)

    def test_token_hash_matches_equality_across_key_orders_numeric_and_bytes_forms(self):
        """tok1 == tok2 must always imply hash(tok1) == hash(tok2), including
        when nested policy dicts have different key insertion orders or
        numerically equal values (20 vs 20.0), or sets vs frozensets."""
        pol_a = _sample_policy(reverse_keys=False, members=20)
        pol_a["tolerance_bands"]["tags"] = {"alpha", "beta"}
        pol_b = _sample_policy(reverse_keys=True, members=20.0)
        pol_b["tolerance_bands"]["tags"] = frozenset({"beta", "alpha"})

        tok_a = ApprovalToken(
            _ISSUED,
            tenant_id=TENANT_A,
            approval_id=APPROVAL_ID,
            token_id=TOKEN_ID,
            kind="addition_policy",
            digest=DIGEST,
            policy=pol_a,
        )
        tok_b = ApprovalToken(
            _ISSUED,
            tenant_id=TENANT_A,
            approval_id=APPROVAL_ID,
            token_id=TOKEN_ID,
            kind="addition_policy",
            digest=DIGEST,
            policy=pol_b,
        )
        tok_diff = ApprovalToken(
            _ISSUED,
            tenant_id=TENANT_A,
            approval_id=APPROVAL_ID,
            token_id=TOKEN_ID,
            kind="addition_policy",
            digest=DIGEST,
            policy=_sample_policy(reverse_keys=False, members=21),
        )
        self.assertEqual(tok_a, tok_b)
        self.assertEqual(hash(tok_a), hash(tok_b))
        self.assertEqual(len({tok_a, tok_b}), 1)
        self.assertNotEqual(tok_a, tok_diff)

        # Case token with bytearray digest vs bytes digest; mutating the caller's
        # bytearray afterwards must not mutate the frozen token or drift its hash.
        buf = bytearray(DIGEST)
        case_bytes = ApprovalToken(
            _ISSUED,
            tenant_id=TENANT_A,
            approval_id=APPROVAL_ID,
            token_id=TOKEN_ID,
            kind="case",
            digest=DIGEST,
            policy=None,
        )
        case_bytearray = ApprovalToken(
            _ISSUED,
            tenant_id=TENANT_A,
            approval_id=APPROVAL_ID,
            token_id=TOKEN_ID,
            kind="case",
            digest=buf,
            policy=None,
        )
        h_before = hash(case_bytearray)
        buf[0] ^= 0xFF
        self.assertEqual(case_bytes, case_bytearray)
        self.assertEqual(hash(case_bytes), hash(case_bytearray))
        self.assertEqual(hash(case_bytearray), h_before)

    def test_load_token_selects_and_uses_canonical_tenant_id_and_token_id(self):
        """load_token must select t.tenant_id and t.token_id from the DB row
        so uppercase, braced, and 32-hex lookups return equal and equally-hashed
        ApprovalToken objects for both 'case' and 'addition_policy'."""
        variants = (
            ("lower", TENANT_A, TOKEN_ID),
            ("upper", TENANT_A.upper(), TOKEN_ID.upper()),
            ("braced", f"{{{TENANT_A.upper()}}}", f"{{{TOKEN_ID.upper()}}}"),
            ("hex32", TENANT_A.replace("-", "").upper(), TOKEN_ID.replace("-", "").upper()),
        )
        for kind, policy in (
            ("case", None),
            ("addition_policy", _sample_policy()),
        ):
            with self.subTest(kind=kind):
                loaded: list[ApprovalToken] = []
                for _label, tid, tok_id in variants:
                    conn = MagicMock()
                    cur = conn.cursor.return_value.__enter__.return_value
                    # Canonical UUID objects returned by PostgreSQL.
                    row = (
                        UUID(TENANT_A),
                        UUID(APPROVAL_ID),
                        UUID(TOKEN_ID),
                        kind,
                        DIGEST,
                        policy,
                        None,
                        DIGEST,
                    )
                    cur.fetchone.side_effect = [(UUID(TENANT_A),), row]
                    tok = load_token(conn, tenant_id=tid, token_id=tok_id)
                    select_sql = [
                        c.args[0] for c in cur.execute.call_args_list
                        if "FROM spine.approval_tokens" in c.args[0]
                    ]
                    self.assertEqual(len(select_sql), 1)
                    self.assertIn("t.tenant_id", select_sql[0])
                    self.assertIn("t.token_id", select_sql[0])
                    self.assertEqual(tok.tenant_id, TENANT_A)
                    self.assertEqual(tok.token_id, TOKEN_ID)
                    self.assertEqual(tok.approval_id, APPROVAL_ID)
                    loaded.append(tok)

                base = loaded[0]
                for other in loaded[1:]:
                    self.assertEqual(base, other)
                    self.assertEqual(hash(base), hash(other))
                self.assertEqual(len(set(loaded)), 1)


if __name__ == "__main__":
    unittest.main()
