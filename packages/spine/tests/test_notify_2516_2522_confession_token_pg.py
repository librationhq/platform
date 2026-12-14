"""Issues #2516 and #2522 live PG18 witnesses under non-superuser spine_app + FORCE RLS.

Proves against real PostgreSQL 18:
- #2516: TENANT_B targeting TENANT_A (as well as unset/malformed app.tenant_id)
  refuses via assert_session_tenant BEFORE acquiring _ONE_CONFESSION_AT_A_TIME
  and BEFORE acquiring pg_advisory_lock; a non-autocommit connection refuses
  without leaking an open idle transaction; and uppercase/braced/32-hex UUID
  spellings contend on the exact same canonical confession advisory lock key.
- #2522: load_token under spine_app + FORCE RLS returns canonical tenant_id and
  token_id across lowercase/uppercase/braced/32-hex lookups so all variants
  compare equal and hash identically for both kind='case' and
  kind='addition_policy' (with nested dicts/lists), and cross-tenant load_token
  refuses via assert_session_tenant.
"""
from __future__ import annotations

import threading
import unittest
from datetime import datetime, timedelta, timezone

import psycopg
from psycopg import pq
from psycopg.conninfo import make_conninfo

from packages.spine.notify import confession as confession_mod
from packages.spine.notify.token import (
    ADDITION_POLICY_FIELDS,
    issue_token,
    load_token,
)
from packages.spine.tests import db_util

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000002"
CARD_ID = "00000000-0000-4000-8000-0000000000c1"
CORR_ID = "00000000-0000-4000-8000-0000000000e1"
APPROVER = "dean-rivera"
SELECTOR = {
    "operator_id": "00000000-0000-4000-8000-0000000000b1",
    "handle": "ops-lead",
}
APP_LOGIN = "notify_2516_2522_app_login"
APP_PASSWORD = "notify-2516-2522-fictional-login"


def _make_app_login(cls):
    with psycopg.connect(db_util.DSN, autocommit=True) as owner:
        owner.execute("DROP ROLE IF EXISTS " + APP_LOGIN)
        owner.execute(
            "CREATE ROLE " + APP_LOGIN + " LOGIN PASSWORD '" + APP_PASSWORD
            + "' NOSUPERUSER NOBYPASSRLS NOINHERIT NOCREATEDB NOCREATEROLE NOREPLICATION"
        )
        owner.execute("GRANT spine_app TO " + APP_LOGIN)
    cls.app_dsn = make_conninfo(
        db_util.DSN,
        user=APP_LOGIN,
        password=APP_PASSWORD,
        options="-c role=spine_app",
    )


def _drop_app_login():
    db_util.stop_db()
    admin = db_util.DSN.rsplit("/", 1)[0] + "/template1"
    with psycopg.connect(admin, autocommit=True) as conn:
        conn.execute("DROP ROLE IF EXISTS " + APP_LOGIN)


class Notify2516And2522PG(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(_drop_app_login)
        _make_app_login(cls)

    def _assert_non_superuser_spine_app(self):
        with psycopg.connect(self.app_dsn, autocommit=True) as conn:
            who = conn.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = session_user"
            ).fetchone()
        self.assertEqual(who, ("spine_app", False, False))

    def _future_expiry(self) -> datetime:
        return datetime.now(timezone.utc) + timedelta(days=2)

    def test_cross_tenant_and_bad_session_refuse_before_locks_under_spine_app(self):
        """With BOTH _ONE_CONFESSION_AT_A_TIME held AND pg_advisory_lock held
        on (T1, CORR_ID), a spine_app connection scoped to T2 (or unset/malformed)
        targeting T1 must refuse via assert_session_tenant immediately without
        blocking on either lock."""
        self._assert_non_superuser_spine_app()
        key = f"confession:{T1}:{CORR_ID}"
        expiry = self._future_expiry()

        with psycopg.connect(self.app_dsn, autocommit=True) as holder:
            with holder.cursor() as hcur:
                hcur.execute(
                    "SELECT pg_advisory_lock(hashtextextended(%s, 0))", (key,)
                )
            try:
                for fn_name, fn in (
                    ("authorize_confession_send", confession_mod.authorize_confession_send),
                    (
                        "authorize_confession_send_record",
                        confession_mod.authorize_confession_send_record,
                    ),
                ):
                    for label, guc_value in (
                        ("mismatched", T2),
                        ("unset", ""),
                        ("malformed", "not-a-uuid"),
                    ):
                        with self.subTest(entrypoint=fn_name, session=label):
                            outcome: list[tuple[str, object]] = []

                            def invoke():
                                with psycopg.connect(self.app_dsn, autocommit=True) as conn:
                                    conn.execute(
                                        "SELECT set_config('app.tenant_id', %s, false)",
                                        (guc_value,),
                                    )
                                    conn.execute("SET lock_timeout = '100ms'")
                                    try:
                                        fn(
                                            conn,
                                            tenant_id=T1,
                                            card_id=CARD_ID,
                                            correction_event_id=CORR_ID,
                                            expiry=expiry,
                                            authorizer=SELECTOR,
                                        )
                                        outcome.append(("ok", None))
                                    except Exception as exc:
                                        outcome.append(
                                            ("err", (exc, conn.info.transaction_status))
                                        )

                            # Hold the process-global mutex in this thread while
                            # the worker attempts the unauthorized call. If the
                            # worker tries to acquire _ONE_CONFESSION_AT_A_TIME
                            # before assert_session_tenant, join() times out.
                            with confession_mod._ONE_CONFESSION_AT_A_TIME:
                                worker = threading.Thread(target=invoke, daemon=True)
                                worker.start()
                                worker.join(timeout=3.0)
                                alive_while_locked = worker.is_alive()

                            if alive_while_locked:
                                worker.join(timeout=3.0)
                            self.assertFalse(
                                alive_while_locked,
                                f"{fn_name} ({label}) blocked on _ONE_CONFESSION_AT_A_TIME "
                                "before enforcing assert_session_tenant",
                            )
                            self.assertEqual(len(outcome), 1)
                            kind, payload = outcome[0]
                            self.assertEqual(kind, "err", f"unexpected success: {payload!r}")
                            exc, tx_status = payload
                            self.assertIsInstance(
                                exc,
                                ValueError,
                                f"expected ValueError from assert_session_tenant (not "
                                f"LockNotAvailable), got {exc!r}",
                            )
                            self.assertIn("tenant", str(exc).lower())
                            self.assertEqual(tx_status, pq.TransactionStatus.IDLE)
            finally:
                with holder.cursor() as hcur:
                    hcur.execute(
                        "SELECT pg_advisory_unlock(hashtextextended(%s, 0))", (key,)
                    )

    def test_non_autocommit_connection_refuses_without_leaking_idle_transaction(self):
        """A non-autocommit spine_app connection must be refused at the door
        leaving transaction_status == IDLE (no leaked implicit transaction) and
        holding zero advisory locks."""
        self._assert_non_superuser_spine_app()
        expiry = self._future_expiry()

        with psycopg.connect(self.app_dsn) as plain:  # autocommit=False
            with plain.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            plain.commit()
            self.assertEqual(plain.info.transaction_status, pq.TransactionStatus.IDLE)

            for fn in (
                confession_mod.authorize_confession_send,
                confession_mod.authorize_confession_send_record,
            ):
                with self.assertRaises(ValueError) as caught:
                    fn(
                        plain,
                        tenant_id=T1,
                        card_id=CARD_ID,
                        correction_event_id=CORR_ID,
                        expiry=expiry,
                        authorizer=SELECTOR,
                    )
                self.assertIn("autocommit=False", str(caught.exception))
                self.assertIn("idle=True", str(caught.exception))
                self.assertEqual(
                    plain.info.transaction_status,
                    pq.TransactionStatus.IDLE,
                    "refusal leaked an open implicit transaction on a non-autocommit connection",
                )

    def test_non_canonical_uuid_spellings_contend_on_canonical_confession_lease(self):
        """Uppercase, braced, and 32-hex UUIDs for tenant_id and
        correction_event_id must contend on the exact same pg_advisory_lock key
        as lowercase hyphenated UUIDs."""
        self._assert_non_superuser_spine_app()
        canonical_key = f"confession:{T1}:{CORR_ID}"
        expiry = self._future_expiry()
        variants = (
            ("upper", T1.upper(), CORR_ID.upper()),
            ("braced", f"{{{T1.upper()}}}", f"{{{CORR_ID.upper()}}}"),
            ("hex32", T1.replace("-", "").upper(), CORR_ID.replace("-", "").upper()),
        )

        with (
            psycopg.connect(self.app_dsn, autocommit=True) as holder,
            psycopg.connect(self.app_dsn, autocommit=True) as caller,
        ):
            with holder.cursor() as hcur:
                hcur.execute(
                    "SELECT pg_advisory_lock(hashtextextended(%s, 0))",
                    (canonical_key,),
                )
            try:
                caller.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                caller.execute("SET lock_timeout = '100ms'")
                for label, tid, cid in variants:
                    with self.subTest(variant=label):
                        with self.assertRaises(psycopg.errors.LockNotAvailable):
                            confession_mod.authorize_confession_send(
                                caller,
                                tenant_id=tid,
                                card_id=CARD_ID,
                                correction_event_id=cid,
                                expiry=expiry,
                                authorizer=SELECTOR,
                            )
            finally:
                with holder.cursor() as hcur:
                    hcur.execute(
                        "SELECT pg_advisory_unlock(hashtextextended(%s, 0))",
                        (canonical_key,),
                    )

    def test_load_token_canonical_ids_and_hashability_under_spine_app_rls(self):
        """Under spine_app + FORCE RLS, load_token returns canonical tenant_id
        and token_id across lowercase/uppercase/braced/32-hex spellings, and
        ApprovalToken is deterministically hashable for both kind='case' and
        kind='addition_policy' (with nested policy objects)."""
        self._assert_non_superuser_spine_app()
        with psycopg.connect(self.app_dsn, autocommit=True) as conn:
            conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                    "RETURNING card_id",
                    (T1,),
                )
                card_id = str(cur.fetchone()[0])
                cur.execute(
                    "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                    "reason, rendering_hash, artifact, snapshot_digest) "
                    "VALUES (%s, %s, %s, 'fictional corridor check', %s, '{}', %s) "
                    "RETURNING approval_id",
                    (T1, card_id, APPROVER, b"\xaa" * 32, b"\x01" * 32),
                )
                approval_id = str(cur.fetchone()[0])

            policy = {f: "x" for f in ADDITION_POLICY_FIELDS}
            policy["approver_ref"] = APPROVER
            policy["tolerance_bands"] = {
                "members": 20,
                "tiers": [{"name": "west", "limit": 5}, {"name": "east", "limit": 10}],
            }

            case_tid = issue_token(
                conn, tenant_id=T1, approval_id=approval_id, kind="case"
            )
            add_tid = issue_token(
                conn,
                tenant_id=T1,
                approval_id=approval_id,
                kind="addition_policy",
                policy=policy,
            )

            for kind, tid in (("case", case_tid), ("addition_policy", add_tid)):
                with self.subTest(kind=kind):
                    variants = (
                        (T1, tid),
                        (T1.upper(), tid.upper()),
                        (f"{{{T1.upper()}}}", f"{{{tid.upper()}}}"),
                        (T1.replace("-", "").upper(), tid.replace("-", "").upper()),
                    )
                    loaded = [
                        load_token(conn, tenant_id=q_tid, token_id=q_tok)
                        for q_tid, q_tok in variants
                    ]
                    base = loaded[0]
                    self.assertEqual(base.tenant_id, T1)
                    self.assertEqual(base.token_id, tid)
                    self.assertEqual(base.approval_id, approval_id)
                    for other in loaded[1:]:
                        self.assertEqual(base, other)
                        self.assertEqual(hash(base), hash(other))
                        self.assertEqual(other.tenant_id, T1)
                        self.assertEqual(other.token_id, tid)
                    self.assertEqual(len(set(loaded)), 1)
                    token_map = {base: kind}
                    self.assertEqual(token_map[loaded[1]], kind)
                    if kind == "addition_policy":
                        with self.assertRaises(TypeError):
                            base.policy["tolerance_bands"]["members"] = 999

            # Cross-tenant session must refuse via assert_session_tenant.
            conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            with self.assertRaises(ValueError) as caught:
                load_token(conn, tenant_id=T1, token_id=add_tid)
            self.assertIn("tenant", str(caught.exception).lower())


if __name__ == "__main__":
    unittest.main()
