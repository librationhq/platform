"""#2946 — Live PG18 + `spine_app` (FORCE RLS) witnesses for Ruling #504 strict timestamp dominance.

Runs `member_sign_in.request()` and `member_sign_in.lane()` end-to-end as non-superuser
`spine_app` with `FORCE ROW LEVEL SECURITY` active on `spine.member_sign_ins` and
`spine.member_contacts`, driving the real two-phase `TwilioShapedSms` adapter against
`FakeProvider`:

  * Defect 1 (same-`as_of` `mirrored_at` skew bypass): departed live Bob or superseded
    campus Bob at `(as_of=T1, mirrored_at=T1)` + current Alice at `(as_of=T1, mirrored_at=T1 + 1s)`
    MUST settle `done/not_on_file` with zero SMS sent.
  * Defect 2 (later-mirrored earlier-`as_of` reassignment): current Alice at `(T2, T2)` +
    live departed Bob or superseded campus Bob at `(as_of=T1, mirrored_at=T3)` (`T1 < T2 < T3`)
    MUST settle `done/not_on_file` with zero SMS sent.
  * Positive control (same nightly batch valid reassignment): departed live Bob or superseded
    campus Bob at `(as_of=T1, mirrored_at=T2)` + current Alice at `(as_of=T2, mirrored_at=T2)`
    satisfies `as_of > comp.as_of and mirrored_at >= comp.mirrored_at` and settles `done/sent`.
  * Sole-member history: Alice's older superseded campus/`member_sms_stop` rows + newer live
    campus row dominating Bob's superseded row sends; Alice with only a live `member_sms_start`
    row (even alongside an older superseded campus row) settles `done/not_on_file`.
  * Two-phase TOCTOU re-check: a later-mirrored earlier-`as_of` reassignment arriving while the
    wire opens causes T1 re-check to close the wire unwritten and settle `done/not_on_file`.

Fictional data only (`555 01xx` numbers constructed at run time; virtual clock for `SendBudget`).
"""
from __future__ import annotations

from datetime import timedelta
import hashlib
import itertools
import os
import pathlib
import secrets
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import member_sign_in as ms  # noqa: E402
from packages.spine.notify.budget import SendBudget  # noqa: E402
from packages.spine.notify.twilio_shape import TwilioShapedSms  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402
from packages.spine.tests.sms_provider_fake import FakeProvider  # noqa: E402

T1_TENANT = db_util.TENANT
SECRET = "test-session-secret-member-sign-in-r504-dominance-pg"
FAST = {"connect_seconds": 0.5, "total_seconds": 1.5}
_AREAS = ("212", "213", "303", "312", "512")
_numbers = itertools.count(20)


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


class _BeforeOpenSeam:
    """Two-phase wrapper around `TwilioShapedSms` running a hook before opening the wire."""

    wire = "fake"

    def __init__(self, inner, *, before_open) -> None:
        self._inner = inner
        self._before_open = before_open

    def open_send(self, *, endpoint: str, body: str, client_ref: str):
        self._before_open(endpoint)
        return self._inner.open_send(endpoint=endpoint, body=body, client_ref=client_ref)

    def send(self, **kw):
        raise AssertionError("one-phase send must not be called on a two-phase seam")


class MemberSignInRuling504DominanceDatabaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        cls.owner.execute("SELECT set_config('app.tenant_id', %s, false)", (T1_TENANT,))
        # Anchor all test timestamps 1 day in the past so every row satisfies
        # `member_contacts_born_present` (`as_of <= now()` and `superseded_at <= now()`).
        cls.t0 = cls.owner.execute("SELECT now() - interval '1 day'").fetchone()[0]
        cls.t1 = cls.t0 + timedelta(hours=1)
        cls.t1_plus_1s = cls.t1 + timedelta(seconds=1)
        cls.t2 = cls.t0 + timedelta(hours=2)
        cls.t3 = cls.t0 + timedelta(hours=3)

    def setUp(self) -> None:
        env = patch.dict(os.environ, {"SPINE_SESSION_SECRET": SECRET})
        env.start()
        self.addCleanup(env.stop)
        self.owner.execute(
            "UPDATE spine.member_sign_ins SET requested_at = requested_at - interval '1 day' "
            "WHERE tenant_id = %s AND state = 'queued'",
            (T1_TENANT,),
        )

    def _app_conn(self):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1_TENANT,))
        conn.execute("SET ROLE spine_app")
        role_info = conn.execute(
            "SELECT current_user, rolsuper, rolbypassrls FROM pg_roles WHERE rolname = current_user"
        ).fetchone()
        self.assertEqual(role_info, ("spine_app", False, False))
        for table in ("spine.member_sign_ins", "spine.member_contacts"):
            rls = conn.execute(
                "SELECT relrowsecurity, relforcerowsecurity FROM pg_class WHERE oid = %s::regclass",
                (table,),
            ).fetchone()
            self.assertEqual(rls, (True, True), table)
        return conn

    def _seed_membership(self, member_ref: str, *, membership: str = "current") -> None:
        if membership == "current":
            self.owner.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
                "valid_from, source, as_of) "
                "VALUES (%s, %s, 'space-r504', 'residence', now() - interval '30 days', "
                "'sis.housing', now() - interval '1 hour')",
                (T1_TENANT, member_ref),
            )
        elif membership == "lapsed":
            self.owner.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
                "valid_from, valid_to, source, as_of) "
                "VALUES (%s, %s, 'space-r504', 'residence', now() - interval '60 days', "
                "now() - interval '1 day', 'sis.housing', now() - interval '1 hour')",
                (T1_TENANT, member_ref),
            )
        elif membership != "none":
            raise ValueError(f"unknown membership: {membership}")

    def _seed_contact(
        self,
        member_ref: str,
        endpoint: str,
        *,
        source: str = "sis.contacts",
        as_of,
        mirrored_at,
        opted_out: bool = False,
        superseded_at=None,
    ) -> None:
        self.owner.execute(
            "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, source, "
            "as_of, mirrored_at, opted_out, superseded_at) "
            "VALUES (%s, %s, 'sms', %s, %s, %s, %s, %s, %s)",
            (T1_TENANT, member_ref, endpoint, source, as_of, mirrored_at, opted_out, superseded_at),
        )

    def _fake(self) -> FakeProvider:
        fake = FakeProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER)
        self.addCleanup(fake.stop)
        return fake

    def _adapter(self, port: int) -> TwilioShapedSms:
        return TwilioShapedSms(port=port, account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER, **FAST)

    def _ask(self, conn, endpoint: str) -> bytes:
        challenge = secrets.token_bytes(32)
        ms.request(conn, tenant_id=T1_TENANT, challenge_hash=hashlib.sha256(challenge).digest(), endpoint=endpoint)
        return challenge

    def _rows(self, conn, endpoint: str) -> list[tuple]:
        return conn.execute(
            "SELECT state, outcome, contact_ids IS NULL, code_mac IS NOT NULL "
            "FROM spine.member_sign_ins "
            "WHERE tenant_id = %s AND kind = 'code' AND handle_mac = %s "
            "ORDER BY requested_at, sign_in_id",
            (T1_TENANT, ms.handle_mac(SECRET.encode(), T1_TENANT, endpoint)),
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
        return ms.lane(conn, tenant_id=T1_TENANT, adapter=adapter, budget=budget)

    def test_same_as_of_mirrored_at_skew_fails_closed_for_departed_and_superseded_under_spine_app(self):
        """#2946 Defect 1 (live PG18 + spine_app): identical `as_of=T1` with Alice re-mirrored 1s later
        (`mirrored_at=T1+1s`) MUST NOT break the tie against either a live departed or superseded Bob."""
        ep_live_dep, ep_superseded = _number(), _number()

        # Case A: live departed Bob (T1, T1) + live current Alice (T1, T1+1s)
        bob_a, alice_a = f"r504-bob-{wc.letters()}", f"r504-alice-{wc.letters()}"
        self._seed_membership(bob_a, membership="lapsed")
        self._seed_membership(alice_a, membership="current")
        self._seed_contact(bob_a, ep_live_dep, as_of=self.t1, mirrored_at=self.t1)
        self._seed_contact(alice_a, ep_live_dep, as_of=self.t1, mirrored_at=self.t1_plus_1s)

        # Case B: superseded campus Bob (T1, T1) + live current Alice (T1, T1+1s)
        bob_b, alice_b = f"r504-bob-{wc.letters()}", f"r504-alice-{wc.letters()}"
        self._seed_membership(bob_b, membership="current")
        self._seed_membership(alice_b, membership="current")
        self._seed_contact(bob_b, ep_superseded, as_of=self.t1, mirrored_at=self.t1, superseded_at=self.t2)
        self._seed_contact(alice_b, ep_superseded, as_of=self.t1, mirrored_at=self.t1_plus_1s)

        app = self._app_conn()
        self._ask(app, ep_live_dep)
        self._ask(app, ep_superseded)
        fake = self._fake()
        report = self._run_lane(app, self._adapter(fake.port))

        self.assertEqual(report, {"not_on_file": 2})
        self.assertEqual(self._texts(fake, ep_live_dep), [])
        self.assertEqual(self._texts(fake, ep_superseded), [])
        self.assertEqual(self._rows(app, ep_live_dep), [("done", "not_on_file", True, False)])
        self.assertEqual(self._rows(app, ep_superseded), [("done", "not_on_file", True, False)])

    def test_later_mirrored_earlier_as_of_reassignment_fails_closed_for_live_and_superseded_under_spine_app(self):
        """#2946 Defect 2 (live PG18 + spine_app): Bob mirrored later (`mirrored_at=T3 > T2`) with an
        earlier effective date (`as_of=T1 < T2`) MUST block Alice `(T2, T2)` whether Bob is live or superseded."""
        ep_live_dep, ep_superseded = _number(), _number()

        # Case A: live current Alice (T2, T2) + live departed Bob (as_of=T1, mirrored_at=T3)
        alice_a, bob_a = f"r504-alice-{wc.letters()}", f"r504-bob-{wc.letters()}"
        self._seed_membership(alice_a, membership="current")
        self._seed_membership(bob_a, membership="lapsed")
        self._seed_contact(alice_a, ep_live_dep, as_of=self.t2, mirrored_at=self.t2)
        self._seed_contact(bob_a, ep_live_dep, as_of=self.t1, mirrored_at=self.t3)

        # Case B: live current Alice (T2, T2) + superseded campus Bob (as_of=T1, mirrored_at=T3)
        alice_b, bob_b = f"r504-alice-{wc.letters()}", f"r504-bob-{wc.letters()}"
        self._seed_membership(alice_b, membership="current")
        self._seed_membership(bob_b, membership="current")
        self._seed_contact(alice_b, ep_superseded, as_of=self.t2, mirrored_at=self.t2)
        self._seed_contact(bob_b, ep_superseded, as_of=self.t1, mirrored_at=self.t3, superseded_at=self.t3)

        app = self._app_conn()
        self._ask(app, ep_live_dep)
        self._ask(app, ep_superseded)
        fake = self._fake()
        report = self._run_lane(app, self._adapter(fake.port))

        self.assertEqual(report, {"not_on_file": 2})
        self.assertEqual(self._texts(fake, ep_live_dep), [])
        self.assertEqual(self._texts(fake, ep_superseded), [])
        self.assertEqual(self._rows(app, ep_live_dep), [("done", "not_on_file", True, False)])
        self.assertEqual(self._rows(app, ep_superseded), [("done", "not_on_file", True, False)])

    def test_same_batch_valid_reassignment_sends_for_departed_and_superseded_under_spine_app(self):
        """#2946 positive control (live PG18 + spine_app): same nightly batch `mirrored_at=T2` where
        Alice has strictly newer `as_of=T2 > T1` dominates Bob and dispatches Alice's OTP."""
        ep_live_dep, ep_superseded = _number(), _number()

        # Case A: live departed Bob (as_of=T1, mirrored_at=T2) + live current Alice (as_of=T2, mirrored_at=T2)
        bob_a, alice_a = f"r504-bob-{wc.letters()}", f"r504-alice-{wc.letters()}"
        self._seed_membership(bob_a, membership="lapsed")
        self._seed_membership(alice_a, membership="current")
        self._seed_contact(bob_a, ep_live_dep, as_of=self.t1, mirrored_at=self.t2)
        self._seed_contact(alice_a, ep_live_dep, as_of=self.t2, mirrored_at=self.t2)

        # Case B: superseded campus Bob (as_of=T1, mirrored_at=T2) + live current Alice (as_of=T2, mirrored_at=T2)
        bob_b, alice_b = f"r504-bob-{wc.letters()}", f"r504-alice-{wc.letters()}"
        self._seed_membership(bob_b, membership="current")
        self._seed_membership(alice_b, membership="current")
        self._seed_contact(bob_b, ep_superseded, as_of=self.t1, mirrored_at=self.t2, superseded_at=self.t2)
        self._seed_contact(alice_b, ep_superseded, as_of=self.t2, mirrored_at=self.t2)

        app = self._app_conn()
        self._ask(app, ep_live_dep)
        self._ask(app, ep_superseded)
        fake = self._fake()
        report = self._run_lane(app, self._adapter(fake.port))

        self.assertEqual(report, {"sent": 2})
        self.assertEqual(len(self._texts(fake, ep_live_dep)), 1)
        self.assertEqual(len(self._texts(fake, ep_superseded)), 1)
        self.assertEqual(self._rows(app, ep_live_dep), [("done", "sent", True, True)])
        self.assertEqual(self._rows(app, ep_superseded), [("done", "sent", True, True)])

    def test_sole_member_superseded_history_and_non_campus_live_row_under_spine_app(self):
        """#2946 history check (live PG18 + spine_app):
        - Alice with superseded older campus + superseded `member_sms_stop` + newer live campus row
          dominating superseded Bob -> `sent`.
        - Alice with superseded campus row + live `member_sms_start` (no live campus row) -> `not_on_file`.
        """
        ep_ok, ep_non_campus = _number(), _number()

        alice_ok, bob_ok = f"r504-alice-{wc.letters()}", f"r504-bob-{wc.letters()}"
        self._seed_membership(alice_ok, membership="current")
        self._seed_membership(bob_ok, membership="lapsed")
        self._seed_contact(
            alice_ok, ep_ok, source="sis.contacts", as_of=self.t0, mirrored_at=self.t0, superseded_at=self.t1
        )
        self._seed_contact(
            alice_ok,
            ep_ok,
            source="member_sms_stop",
            as_of=self.t0,
            mirrored_at=self.t0,
            opted_out=True,
            superseded_at=self.t1,
        )
        self._seed_contact(
            bob_ok, ep_ok, source="sis.contacts", as_of=self.t1, mirrored_at=self.t1, superseded_at=self.t2
        )
        self._seed_contact(alice_ok, ep_ok, source="sis.directory", as_of=self.t2, mirrored_at=self.t2)

        alice_nc = f"r504-alice-{wc.letters()}"
        self._seed_membership(alice_nc, membership="current")
        self._seed_contact(
            alice_nc, ep_non_campus, source="sis.contacts", as_of=self.t0, mirrored_at=self.t0, superseded_at=self.t1
        )
        self._seed_contact(alice_nc, ep_non_campus, source="member_sms_start", as_of=self.t2, mirrored_at=self.t2)

        app = self._app_conn()
        self._ask(app, ep_ok)
        self._ask(app, ep_non_campus)
        fake = self._fake()
        report = self._run_lane(app, self._adapter(fake.port))

        self.assertEqual(report, {"sent": 1, "not_on_file": 1})
        self.assertEqual(len(self._texts(fake, ep_ok)), 1)
        self.assertEqual(self._texts(fake, ep_non_campus), [])
        self.assertEqual(self._rows(app, ep_ok), [("done", "sent", True, True)])
        self.assertEqual(self._rows(app, ep_non_campus), [("done", "not_on_file", True, False)])

    def test_dominance_rechecked_when_later_mirrored_reassignment_arrives_while_wire_opens_under_spine_app(self):
        """#2946 TOCTOU witness (live PG18 + spine_app): while the wire opens for Alice `(T2, T2)`,
        campus mirrors a superseded reassignment to Bob `(as_of=T1, mirrored_at=T3)`; T1 re-check
        MUST catch the dominance loss, close the wire unwritten, and settle `done/not_on_file`."""
        ep = _number()
        alice, bob = f"r504-alice-{wc.letters()}", f"r504-bob-{wc.letters()}"
        self._seed_membership(alice, membership="current")
        self._seed_membership(bob, membership="current")
        self._seed_contact(alice, ep, as_of=self.t2, mirrored_at=self.t2)

        app = self._app_conn()
        self._ask(app, ep)
        fake = self._fake()
        injected = []

        def reassign_while_opening(endpoint: str) -> None:
            if endpoint == ep and not injected:
                injected.append(True)
                self._seed_contact(bob, ep, as_of=self.t1, mirrored_at=self.t3, superseded_at=self.t3)

        seam = _BeforeOpenSeam(self._adapter(fake.port), before_open=reassign_while_opening)
        report = self._run_lane(app, seam)

        self.assertEqual(injected, [True])
        self.assertEqual(report, {"not_on_file": 1})
        self.assertEqual(self._texts(fake, ep), [])
        self.assertEqual(self._rows(app, ep), [("done", "not_on_file", True, False)])


if __name__ == "__main__":
    unittest.main()
