"""#504 slice 1.1: the member's code door, witnessed through its public entries.

A member who has lost her receipt asks for a code at `/m/code`; the worker's beat texts it to her number after every
notice and page it owes; typed in the same browser within its ten minutes, the code opens a stored session only when
exactly one current member holds that number, the campus's own records last gave it to her, and her membership is
live (the founder's decision of 26 November 2026 on #504). Anyone else is sent to a named person at `/ask`.

Each witness names a failure of the brief's table (F1 to F22) and was red before the code that greens it. The acts
are public entries only: the `/m` routes on an in-process `TestClient` (http and https), `worker.beat` with the
product's `TwilioShapedSms` against the provider fake in its own process, the fake's ledger read afterwards, and
`POST /webhooks/sms/inbound` for STOP and START. The record itself is reached as `spine_app` and as the owner.

**CLOCKS ARE THE DATABASE'S, AND NONE IS WAITED FOR.** Expiry, staleness and the cap's windows are reached by moving
`requested_at`, `sent_at` and `expires_at` EARLIER through the owner connection (the guard admits only that
direction). The lane's budget runs on a virtual clock. A race is held by a row lock the test holds; the one poll
below waits on a named database condition, bounded, never on time passing.

Fictional data only: `555 01xx` numbers under area codes the fictional register admits, built at run time.
"""
import hashlib
import itertools
import os
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
GUARD = "a_member_sign_in_is_kept"
#: Area codes the register admits and the wired campus does not use, so a number here is never a resident's there.
_AREAS = ("212", "213", "303", "312", "512")
_numbers = itertools.count(0)


def number() -> str:
    """The next door number: an admitted area code, `555`, a line `01xx`."""
    n = next(_numbers)
    if n >= 100 * len(_AREAS):
        raise AssertionError("the door ran out of fictional numbers")
    return f"+1{_AREAS[n // 100]}55501{n % 100:02d}"


def _sha(seed: str) -> bytes:
    return hashlib.sha256(seed.encode()).digest()


# ── F22 · the record keeps itself (part a) ────────────────────────────────────────────────────────────────────────
class TheRecordKeepsItself(unittest.TestCase):
    """The guard, reached as the application's role and as the owner. A refusal is told by the guard's own name in
    the error's context, never by a message's words."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _q(self, sql, *params, conn=None):
        cur = (conn or self.conn).execute(sql, params)
        return cur.fetchall() if cur.description else []

    def _code(self, seed):
        return self._q("INSERT INTO spine.member_sign_ins (tenant_id, kind, channel, challenge_hash, handle_mac, "
                       "contact_ids, requested_at, state, tries) VALUES (%s, 'code', 'sms', %s, %s, '{}', now(), "
                       "'queued', 0) RETURNING sign_in_id::text", T1, _sha(f"c{seed}"), _sha(f"h{seed}"))[0][0]

    def _sent(self, seed):
        sid = self._code(seed)
        self._q("UPDATE spine.member_sign_ins SET state = 'sending', code_mac = %s, sent_at = now(), "
                "expires_at = now() + interval '10 minutes' WHERE tenant_id = %s AND sign_in_id = %s",
                _sha(f"m{seed}"), T1, sid)
        return sid

    def _session(self, seed):
        return self._q("INSERT INTO spine.member_sign_ins (tenant_id, kind, channel, token_hash, member_ref, "
                       "contact_id, proof, started_at, ends_at) VALUES (%s, 'session', 'sms', %s, %s, "
                       "gen_random_uuid(), 'code_sms', now(), now() + interval '24 hours') "
                       "RETURNING sign_in_id::text", T1, _sha(f"t{seed}"), f"guard-member-{seed}")[0][0]

    def _app(self):
        app = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(app.close)
        app.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        app.execute("SET ROLE spine_app")
        return app

    def _refused_by_the_guard(self, conn, sql, *params):
        with self.assertRaises(psycopg.Error) as caught:
            conn.execute(sql, params)
        self.assertIn(GUARD, caught.exception.diag.context or "", caught.exception)
        return caught.exception

    def test_F22_each_rewrite_is_refused_by_the_guards_name_as_spine_app(self):
        """F22. As `spine_app`: an UPDATE of `member_ref`, `challenge_hash`, `handle_mac`, `token_hash` or `kind`;
        `state` moved backwards; `tries` lowered; `consumed_at` set twice; `expires_at` moved later. Each is refused
        by the guard, by name."""
        app = self._app()
        code, sent, session = self._code("a1"), self._sent("a2"), self._session("a3")
        done = self._code("a4")
        self._q("UPDATE spine.member_sign_ins SET state = 'done', outcome = 'stale', contact_ids = NULL "
                "WHERE tenant_id = %s AND sign_in_id = %s", T1, done)
        self._q("UPDATE spine.member_sign_ins SET tries = 3 WHERE tenant_id = %s AND sign_in_id = %s", T1, sent)
        self._q("UPDATE spine.member_sign_ins SET consumed_at = now(), consumed_as = 'fresh' "
                "WHERE tenant_id = %s AND sign_in_id = %s", T1, sent)
        where = "WHERE tenant_id = %s AND sign_in_id = %s"
        for name, sql, row in (
                ("member_ref", f"UPDATE spine.member_sign_ins SET member_ref = 'someone-else' {where}", session),
                ("challenge_hash", f"UPDATE spine.member_sign_ins SET challenge_hash = sha256('x') {where}", code),
                ("handle_mac", f"UPDATE spine.member_sign_ins SET handle_mac = sha256('y') {where}", code),
                ("token_hash", f"UPDATE spine.member_sign_ins SET token_hash = sha256('z') {where}", session),
                ("kind", f"UPDATE spine.member_sign_ins SET kind = 'session' {where}", code),
                ("state backwards", f"UPDATE spine.member_sign_ins SET state = 'queued', outcome = NULL {where}",
                 done),
                ("tries lowered", f"UPDATE spine.member_sign_ins SET tries = 1 {where}", sent),
                ("consumed twice", f"UPDATE spine.member_sign_ins SET consumed_at = now() + interval '1 second' "
                                   f"{where}", sent),
                ("expiry later", f"UPDATE spine.member_sign_ins SET expires_at = expires_at + interval '1 minute' "
                                 f"{where}", sent)):
            with self.subTest(name=name):
                self._refused_by_the_guard(app, sql, T1, row)

    def test_F22_DELETE_and_TRUNCATE_are_refused_by_the_guards_name(self):
        """F22. Even the owner, whose role may delete: the row guard refuses a DELETE and the statement guard a
        TRUNCATE, and the row is still there."""
        row = self._code("b1")
        self._refused_by_the_guard(self.conn, "DELETE FROM spine.member_sign_ins WHERE tenant_id = %s "
                                   "AND sign_in_id = %s", T1, row)
        self._refused_by_the_guard(self.conn, "TRUNCATE spine.member_sign_ins")
        self.assertEqual(self._q("SELECT count(*) FROM spine.member_sign_ins WHERE tenant_id = %s "
                                 "AND sign_in_id = %s", T1, row), [(1,)])

    def test_F22_the_owner_moves_each_clock_EARLIER_and_is_admitted(self):
        """The four instants that set a clock move earlier through the owner connection: this is how every
        witness below reaches expiry, staleness and the cap's windows."""
        sent, session = self._sent("c1"), self._session("c2")
        where = "WHERE tenant_id = %s AND sign_in_id = %s"
        self._q("UPDATE spine.member_sign_ins SET requested_at = requested_at - interval '1 hour', "
                f"sent_at = sent_at - interval '1 hour', expires_at = expires_at - interval '1 hour' {where}",
                T1, sent)
        self._q(f"UPDATE spine.member_sign_ins SET ends_at = ends_at - interval '1 hour' {where}", T1, session)
        [(late,)] = self._q(f"SELECT expires_at < now() FROM spine.member_sign_ins {where}", T1, sent)
        self.assertTrue(late)

    def test_the_table_is_forced_RLS_its_guards_ALWAYS_and_no_column_holds_a_secret(self):
        """F21's structural half: no column is named for a code, a handle or a token in clear; the one foreign key
        is the campus's; the policy is forced and both guards fire in replica mode too."""
        cols = [c for (c,) in self._q("SELECT attname FROM pg_attribute WHERE attrelid = "
                                      "'spine.member_sign_ins'::regclass AND attnum > 0 AND NOT attisdropped")]
        for word in ("code", "handle", "token", "endpoint", "phone"):
            self.assertNotIn(word, cols)
        self.assertEqual(self._q("SELECT confrelid::regclass::text FROM pg_constraint WHERE contype = 'f' "
                                 "AND conrelid = 'spine.member_sign_ins'::regclass"), [("spine.tenants",)])
        self.assertEqual(self._q("SELECT relrowsecurity, relforcerowsecurity FROM pg_class WHERE "
                                 "oid = 'spine.member_sign_ins'::regclass"), [(True, True)])
        self.assertEqual(self._q("SELECT tgname, tgenabled FROM pg_trigger WHERE tgrelid = "
                                 "'spine.member_sign_ins'::regclass AND NOT tgisinternal ORDER BY tgname"),
                         [(GUARD, "A"), (f"{GUARD}_by_truncate", "A")])


if __name__ == "__main__":
    unittest.main()
