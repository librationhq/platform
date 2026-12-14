"""#2355 — Live PG18 + `spine_app` (FORCE RLS) witnesses for `member_sign_in._one()` wire-close settlement.

Runs `member_sign_in.request()` and `member_sign_in.lane()` as non-superuser `spine_app`
with `FORCE ROW LEVEL SECURITY` active on `spine.member_sign_ins`, driving the real
two-phase `TwilioShapedSms` adapter against `FakeProvider` wrapped in a seam whose
`close()` raises `OSError(EBADF)`:

  * After `send()` succeeds and non-idempotent second `close()` raises `OSError(EBADF)`:
    row settles to `state='done'`, `outcome='sent'`, `contact_ids IS NULL`, `code_mac IS NOT NULL`;
    `lane()` reports `{"sent": 1}` with no `"errors"`; teardown warning log carries only
    `"OSError"` and never leaks the phone number or OTP code.
  * After `send()` is refused (`4xx` -> `SendRefused`) and `close()` raises `OSError(EBADF)`:
    row settles to `state='done'`, `outcome='refused'`, `contact_ids IS NULL` and does NOT
    strand at `'sending'` or burn `CAP_SHORT` quota (3 subsequent sends all succeed, 4th throttles).
  * When a campus send freeze lands while the wire opens and `close()` raises `OSError(EBADF)`
    on the first close call: `send()` never runs, row settles to `state='done'`, `outcome='frozen'`,
    `contact_ids IS NULL`, and `lane()` reports `{"frozen": 1}` with no `"errors"`.

Fictional data only (`555 01xx` numbers constructed at run time; virtual clock for `SendBudget`).
"""
from __future__ import annotations

import errno
import hashlib
import itertools
import logging
import os
import pathlib
import re
import secrets
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import member_sign_in as ms  # noqa: E402
from packages.spine.notify.budget import SendBudget  # noqa: E402
from packages.spine.notify.freeze import set_freeze  # noqa: E402
from packages.spine.notify.twilio_shape import TwilioShapedSms  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402
from packages.spine.tests.sms_provider_fake import FakeProvider  # noqa: E402

T1 = db_util.TENANT
SECRET = "test-session-secret-member-sign-in-close-db"
FAST = {"connect_seconds": 0.5, "total_seconds": 1.5}
_AREAS = ("212", "213", "303", "312", "512")
_numbers = itertools.count(50)


def _number() -> str:
    """A fictional NANP `555 01xx` number constructed at run time."""
    n = next(_numbers)
    if n >= 100 * len(_AREAS):
        raise AssertionError("ran out of fictional numbers")
    return f"+1{_AREAS[n // 100]}55501{n % 100:02d}"


class _VirtualClock:
    def __init__(self) -> None:
        self.t = 1000.0

    def __call__(self) -> float:
        return self.t


class _FailingCloseSeam:
    """Two-phase wrapper around `TwilioShapedSms` whose `close()` raises on `fail_on_call`."""

    wire = "fake"

    def __init__(self, inner, *, fail_on_call: int = 2, before_open=None, exc_factory=None) -> None:
        self._inner = inner
        self._fail_on_call = fail_on_call
        self._before_open = before_open
        self._exc_factory = exc_factory or (
            lambda _ep, _body: OSError(errno.EBADF, "Bad file descriptor")
        )
        self.close_calls = 0

    def open_send(self, *, endpoint: str, body: str, client_ref: str):
        if self._before_open is not None:
            self._before_open(endpoint)
        opened_inner = self._inner.open_send(endpoint=endpoint, body=body, client_ref=client_ref)
        outer = self
        per_open_calls = [0]

        class _Open:
            def send(self) -> str:
                return opened_inner.send()

            def close(self) -> None:
                outer.close_calls += 1
                per_open_calls[0] += 1
                opened_inner.close()
                if per_open_calls[0] >= outer._fail_on_call:
                    raise outer._exc_factory(endpoint, body)

        return _Open()

    def send(self, **kw):
        raise AssertionError("one-phase send must not be called on a two-phase seam")


class MemberSignInCloseDatabaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        cls.owner.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def setUp(self) -> None:
        env = patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET})
        env.start()
        self.addCleanup(env.stop)
        self.owner.execute(
            "UPDATE spine.member_sign_ins SET requested_at = requested_at - interval '1 day' "
            "WHERE tenant_id = %s AND state = 'queued'",
            (T1,),
        )

    def _app_conn(self):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        conn.execute("SET ROLE spine_app")
        role_info = conn.execute(
            "SELECT current_user, rolsuper, rolbypassrls FROM pg_roles WHERE rolname = current_user"
        ).fetchone()
        self.assertEqual(role_info, ("spine_app", False, False))
        rls = conn.execute(
            "SELECT relrowsecurity, relforcerowsecurity FROM pg_class "
            "WHERE oid = 'spine.member_sign_ins'::regclass"
        ).fetchone()
        self.assertEqual(rls, (True, True))
        return conn

    def _seed_member(self, endpoint: str) -> str:
        ref = f"close-{wc.letters()}"
        self.owner.execute(
            "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, valid_from, source, as_of) "
            "VALUES (%s, %s, 'space-close', 'residence', now() - interval '30 days', 'sis.housing', "
            "now() - interval '1 hour')",
            (T1, ref),
        )
        self.owner.execute(
            "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, source, as_of, "
            "mirrored_at, opted_out) VALUES (%s, %s, 'sms', %s, 'sis.contacts', now(), now(), false)",
            (T1, ref, endpoint),
        )
        return ref

    def _fake(self, fates=None) -> FakeProvider:
        fake = FakeProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER, fates=fates)
        self.addCleanup(fake.stop)
        return fake

    def _adapter(self, port: int) -> TwilioShapedSms:
        return TwilioShapedSms(port=port, account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER, **FAST)

    def _ask(self, conn, endpoint: str) -> bytes:
        challenge = secrets.token_bytes(32)
        ms.request(conn, tenant_id=T1, challenge_hash=hashlib.sha256(challenge).digest(), endpoint=endpoint)
        return challenge

    def _rows(self, conn, endpoint: str) -> list[tuple]:
        return conn.execute(
            "SELECT state, outcome, contact_ids IS NULL, code_mac IS NOT NULL "
            "FROM spine.member_sign_ins "
            "WHERE tenant_id = %s AND kind = 'code' AND handle_mac = %s "
            "ORDER BY requested_at, sign_in_id",
            (T1, ms.handle_mac(SECRET.encode(), T1, endpoint)),
        ).fetchall()

    @staticmethod
    def _texts(fake: FakeProvider, endpoint: str) -> list[str]:
        return [
            r["body"].decode() if isinstance(r["body"], bytes) else r["body"]
            for r in fake.rows()
            if r["to_number"] == endpoint
        ]

    def _run_lane(self, conn, adapter) -> dict:
        budget = SendBudget(ms.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock())
        return ms.lane(conn, tenant_id=T1, adapter=adapter, budget=budget)

    def test_close_oserror_after_send_settles_done_scrubs_contacts_and_reports_sent_under_spine_app(self):
        """#2355 live PG18 + spine_app + FORCE RLS: post-send `wire_open.close()` raising `OSError(EBADF)`
        never skips T2 `_done()`, scrubs `contact_ids`, reports `sent=1` with no errors, and leaks no PII."""
        ep = _number()
        self._seed_member(ep)
        app = self._app_conn()
        self._ask(app, ep)
        fake = self._fake()
        seam = _FailingCloseSeam(
            self._adapter(fake.port),
            fail_on_call=2,
            exc_factory=lambda endpoint, body: OSError(errno.EBADF, f"EBADF {endpoint} {body}"),
        )

        with self.assertLogs(ms.__name__, level=logging.WARNING) as logs:
            report = self._run_lane(app, seam)

        self.assertEqual(report, {"sent": 1})
        self.assertNotIn("errors", report)
        self.assertEqual(seam.close_calls, 2)
        [body] = self._texts(fake, ep)
        code = re.search(r"code is ([0-9]{8})\.", body).group(1)
        self.assertEqual(self._rows(app, ep), [("done", "sent", True, True)])

        joined = "\n".join(logs.output)
        self.assertIn("OSError", joined)
        self.assertNotIn(code, joined)
        self.assertNotIn(ep, joined)
        self.assertNotIn(ep.lstrip("+"), joined)

        # A follow-up lane run finds nothing queued and never re-sends.
        self.assertEqual(self._run_lane(app, self._adapter(fake.port)), {})
        self.assertEqual(len(self._texts(fake, ep)), 1)

    def test_close_oserror_after_refused_does_not_leak_quota_under_spine_app(self):
        """#2355 live PG18 + spine_app: `SendRefused` + `close()` raising `OSError(EBADF)` settles to
        `done/refused` with `contact_ids IS NULL`, so `CAP_SHORT` quota is never burned by a stranded
        `'sending'` row."""
        ep = _number()
        self._seed_member(ep)
        app = self._app_conn()
        self._ask(app, ep)

        refuse_fake = self._fake({ep: {"fate": "refuse"}})
        refuse_seam = _FailingCloseSeam(self._adapter(refuse_fake.port), fail_on_call=2)
        with self.assertLogs(ms.__name__, level=logging.WARNING):
            first = self._run_lane(app, refuse_seam)

        self.assertEqual(first, {"refused": 1})
        self.assertEqual(self._rows(app, ep), [("done", "refused", True, True)])

        # All 3 CAP_SHORT slots remain available; the 4th request is throttled.
        ok_fake = self._fake()
        ok_seam = _FailingCloseSeam(self._adapter(ok_fake.port), fail_on_call=2)
        for _ in range(ms.CAP_SHORT[0] + 1):
            self._ask(app, ep)
        with self.assertLogs(ms.__name__, level=logging.WARNING):
            second = self._run_lane(app, ok_seam)

        self.assertEqual(second, {"sent": ms.CAP_SHORT[0], "throttled": 1})
        self.assertEqual(len(self._texts(ok_fake, ep)), ms.CAP_SHORT[0])
        self.assertEqual(
            self._rows(app, ep),
            [("done", "refused", True, True)]
            + [("done", "sent", True, True)] * ms.CAP_SHORT[0]
            + [("done", "throttled", True, False)],
        )

    def test_close_oserror_on_early_exit_freeze_preserves_outcome_under_spine_app(self):
        """#2355 live PG18 + spine_app: when a send freeze lands while the wire opens and `close()` raises
        `OSError(EBADF)` on the first close call, the row settles `done/frozen` with `contact_ids IS NULL`
        and `lane()` reports `{"frozen": 1}` with no errors."""
        ep = _number()
        self._seed_member(ep)
        app = self._app_conn()
        self._ask(app, ep)
        fake = self._fake()

        def throw_freeze(endpoint: str) -> None:
            if endpoint == ep:
                set_freeze(
                    self.owner,
                    actor_ref="close-witness",
                    reason="freeze thrown while wire opens",
                    frozen=True,
                    tenant_id=T1,
                )

        seam = _FailingCloseSeam(self._adapter(fake.port), fail_on_call=1, before_open=throw_freeze)
        try:
            with self.assertLogs(ms.__name__, level=logging.WARNING):
                report = self._run_lane(app, seam)
        finally:
            set_freeze(
                self.owner,
                actor_ref="close-witness",
                reason="witness ends",
                frozen=False,
                tenant_id=T1,
            )

        self.assertEqual(report, {"frozen": 1})
        self.assertEqual(seam.close_calls, 1)
        self.assertEqual(self._texts(fake, ep), [])
        self.assertEqual(self._rows(app, ep), [("done", "frozen", True, False)])


if __name__ == "__main__":
    unittest.main()
