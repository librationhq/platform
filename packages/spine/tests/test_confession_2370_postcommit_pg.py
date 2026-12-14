"""Issue #2370 live PG18 tests (non-superuser spine_app + FORCE RLS):
proves that console_authorize_confession survives a concurrent withdraw right
after commit without HTTP 500, enforces assert_session_tenant on its pre-check
cursor, excludes quarantined event_staging rows before arming, and preserves
authorize_confession_send's str return type."""
from __future__ import annotations

import json
import os
import shutil
import tempfile
import unittest
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import psycopg
from psycopg.conninfo import make_conninfo

from packages.spine import worker
from packages.spine.api import console_api
from packages.spine.notify import confession as confession_mod
from packages.spine.notify.lifecycle import withdraw_from_approved_notice
from packages.spine.tests import db_util
from packages.spine.tests import test_living_loop as loop
from packages.spine.tests.local_tsa import _generate_local_tsa

A = loop.SEAT
B = loop.OTHER_SEAT
T1 = loop.T1
T2 = "00000000-0000-4000-8000-000000000002"
APP_LOGIN = "confession_2370_app_login"
APP_PASSWORD = "confession-2370-fictional-login"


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


class Confession2370PostCommitPG(unittest.TestCase):
    _understanding = loop.LivingLoop._understanding
    _beat = loop.LivingLoop._beat
    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _sign_in = loop.LivingLoop._sign_in
    _work_orders_of = loop.LivingLoop._work_orders_of
    _tuple_of = loop.LivingLoop._tuple_of
    _to_the_gate = loop.LivingLoop._to_the_gate
    _close_the_circuit = loop.LivingLoop._close_the_circuit

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(_drop_app_login)
        loop.prepare_living_campus(cls)
        _make_app_login(cls)
        cls.tsa = tempfile.mkdtemp(prefix="libration-2370-tsa-")
        cls.addClassCleanup(shutil.rmtree, cls.tsa, True)
        _generate_local_tsa(cls.tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": cls.tsa})
        cls.sign = staticmethod(sign)
        cls.ca_path = os.path.join(cls.tsa, "ca.crt")
        with open(cls.ca_path, "rb") as f:
            cls.ca = f.read()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def setUp(self):
        self._close_the_circuit()

    def _assert_non_superuser_spine_app(self):
        with psycopg.connect(self.app_dsn, autocommit=True) as conn:
            who = conn.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = session_user"
            ).fetchone()
        self.assertEqual(who, ("spine_app", False, False))

    def _signed_beat(self):
        out = worker.beat(
            self.conn,
            tenant_id=T1,
            adapter=loop.FakeWire(),
            sign=self.sign,
            trusted_ca_pem=self.ca,
            now=loop.NOW,
        )
        self.assertEqual(out["errors"], {})

    def _sealed(self, card, literal):
        return [
            e["event_id"]
            for e in self.client.get(
                f"/api/console/cards/{card}/ledger"
            ).json()["entries"]
            if e["literal"] == literal
        ]

    def _corrected_card(self, text):
        card, notice = self._to_the_gate(text)
        self._signed_beat()
        self._sign_in(A)
        corrected = self.client.post(
            f"/api/console/cards/{card}/corrections",
            json={
                "reason": "the notice named the north stair, which was dark",
                "corrects_event_id": self._sealed(card, "notice.approved")[0],
                "corrects_notice_id": notice,
                "harmed_recipients": [loop.OKAFOR],
            },
        )
        self.assertEqual(corrected.status_code, 200, corrected.text)
        reopened = self.client.post(
            f"/api/console/cards/{card}/reopen",
            json={"reason": "the notice sent a resident to the dark stair"},
        )
        self.assertEqual(reopened.status_code, 200, reopened.text)
        self._signed_beat()
        [correction] = self._sealed(card, "correction.issued")
        return card, notice, correction

    def _future_expiry(self):
        return datetime.now(timezone(timedelta(hours=5, minutes=30))) + timedelta(days=2)

    def test_concurrent_withdraw_right_after_commit_returns_200_with_committed_record(self):
        """A concurrent withdraw right after the confession commits clears
        spine.notices.approval_id = NULL; console_authorize_confession must
        still return HTTP 200 with the committed approver and authorizer."""
        self._assert_non_superuser_spine_app()
        card, _, correction = self._corrected_card(
            "North stair lamp out in Loop Hall (post-commit withdraw race)."
        )
        self._sign_in(B)
        expiry = self._future_expiry()
        withdrawn_ids: list[str] = []

        # Hook whichever authorize function console_api invokes so the withdraw
        # fires on a separate non-superuser spine_app connection immediately
        # after the confession transaction commits.
        if hasattr(console_api, "authorize_confession_send_record"):
            attr_name = "authorize_confession_send_record"
        else:
            attr_name = "authorize_confession_send"
        real_fn = getattr(console_api, attr_name)

        def commit_then_concurrent_withdraw(*args, **kwargs):
            result = real_fn(*args, **kwargs)
            notice_id = (
                result.notice_id if hasattr(result, "notice_id") else str(result)
            )
            with psycopg.connect(self.app_dsn, autocommit=True) as wconn:
                wconn.execute(
                    "SELECT set_config('app.tenant_id', %s, false)", (T1,)
                )
                withdraw_from_approved_notice(
                    wconn,
                    tenant_id=T1,
                    notice_id=notice_id,
                    actor_ref=A,
                    reason="recalled concurrently right after authorization commit",
                )
            withdrawn_ids.append(notice_id)
            return result

        with (
            patch.dict(os.environ, {"SPINE_DATABASE_URL": self.app_dsn}),
            patch.object(console_api, attr_name, side_effect=commit_then_concurrent_withdraw),
        ):
            r = self.client.post(
                f"/api/console/cards/{card}/confessions",
                json={
                    "correction_event_id": correction,
                    "expiry": expiry.isoformat(),
                },
            )

        self.assertEqual(len(withdrawn_ids), 1)
        notice_id = withdrawn_ids[0]
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(
            r.json(),
            {
                "notice_id": notice_id,
                "state": "approved",
                "approved_by": A,
                "authorized_by": B,
            },
        )
        # Confirm the concurrent withdraw truly moved the row to withdrawn and
        # cleared approval_id = NULL on the live database.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT state, approval_id FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, notice_id),
            )
            self.assertEqual(cur.fetchone(), ("withdrawn", None))

    def test_precheck_fails_closed_on_unset_mismatched_and_malformed_session_tenant(self):
        """Under non-superuser spine_app + FORCE RLS, an unset, mismatched, or
        malformed app.tenant_id must fail closed via assert_session_tenant
        (never returning a silent-zero 404)."""
        self._assert_non_superuser_spine_app()
        card, _, correction = self._corrected_card(
            "West stair lamp out in Loop Hall (session tenant guard)."
        )
        self._sign_in(B)
        expiry = self._future_expiry()

        for label, guc_value in (
            ("unset", ""),
            ("mismatched", T2),
            ("malformed", "not-a-uuid"),
        ):
            with self.subTest(case=label):
                @contextmanager
                def bad_conn():
                    conn = psycopg.connect(self.app_dsn, autocommit=True)
                    try:
                        conn.execute(
                            "SELECT set_config('app.tenant_id', %s, false)",
                            (guc_value,),
                        )
                        yield conn
                    finally:
                        conn.close()

                with (
                    patch.dict(os.environ, {"SPINE_DATABASE_URL": self.app_dsn}),
                    patch.object(console_api, "_conn", bad_conn),
                ):
                    with self.assertRaises(ValueError) as caught:
                        self.client.post(
                            f"/api/console/cards/{card}/confessions",
                            json={
                                "correction_event_id": correction,
                                "expiry": expiry.isoformat(),
                            },
                        )
                self.assertIn("tenant", str(caught.exception).lower())

    def test_quarantined_notice_approved_staging_row_is_excluded_before_outbox_arming(self):
        """If the notice.approved staging row is quarantined before Step 6
        commits, the in-transaction read excludes it, raises RuntimeError, and
        arms zero outbox items."""
        self._assert_non_superuser_spine_app()
        card, _, correction = self._corrected_card(
            "East stair lamp out in Loop Hall (quarantined staging row)."
        )
        self._sign_in(B)
        expiry = self._future_expiry()
        real_c1b = confession_mod.compose_and_approve_confession
        created: list[str] = []

        def c1b_then_quarantine(*args, **kwargs):
            notice_id = real_c1b(*args, **kwargs)
            created.append(notice_id)
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT staging_id, card_id, literal, payload "
                    "FROM spine.event_staging "
                    "WHERE tenant_id = %s AND literal = 'notice.approved' "
                    "  AND payload->>'notice_id' = %s",
                    (T1, notice_id),
                )
                staging_id, cid, lit, payload = cur.fetchone()
                cur.execute(
                    "INSERT INTO spine.staging_quarantine "
                    "(tenant_id, staging_row, reason) VALUES (%s, %s, %s)",
                    (
                        T1,
                        json.dumps(
                            {
                                "staging_id": str(staging_id),
                                "card_id": str(cid),
                                "literal": lit,
                                "payload": payload,
                            }
                        ),
                        "fixture quarantine of notice.approved",
                    ),
                )
            return notice_id

        with (
            patch.dict(os.environ, {"SPINE_DATABASE_URL": self.app_dsn}),
            patch.object(
                confession_mod,
                "compose_and_approve_confession",
                side_effect=c1b_then_quarantine,
            ),
            self.assertRaisesRegex(RuntimeError, "no recorded authorizer"),
        ):
            self.client.post(
                f"/api/console/cards/{card}/confessions",
                json={
                    "correction_event_id": correction,
                    "expiry": expiry.isoformat(),
                },
            )

        self.assertEqual(len(created), 1)
        notice_id = created[0]
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT expiry FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                (T1, notice_id),
            )
            self.assertIsNone(cur.fetchone()[0])
            cur.execute(
                "SELECT count(*) FROM spine.outbox WHERE tenant_id = %s "
                "AND side_effect_type = 'notice.dispatch' "
                "AND payload_ref->>'notice_id' = %s",
                (T1, notice_id),
            )
            self.assertEqual(cur.fetchone()[0], 0)

    def test_later_duplicate_staging_row_cannot_hijack_authorized_by(self):
        """Earliest-wins ordering (ORDER BY s.created_at ASC, s.staging_seq ASC)
        ensures a later unquarantined duplicate notice.approved staging row
        cannot override the authentic recorded authorized_by handle."""
        self._assert_non_superuser_spine_app()
        card, _, correction = self._corrected_card(
            "North-west stair lamp out in Loop Hall (duplicate staging row)."
        )
        self._sign_in(B)
        expiry = self._future_expiry()
        real_c1b = confession_mod.compose_and_approve_confession

        def c1b_then_append_duplicate(*args, **kwargs):
            notice_id = real_c1b(*args, **kwargs)
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT card_id, payload, created_at "
                    "FROM spine.event_staging "
                    "WHERE tenant_id = %s AND literal = 'notice.approved' "
                    "  AND payload->>'notice_id' = %s "
                    "ORDER BY created_at ASC, staging_seq ASC LIMIT 1",
                    (T1, notice_id),
                )
                cid, payload, orig_created = cur.fetchone()
                spurious = dict(payload)
                spurious["authorized_by"] = {
                    **dict(payload["authorized_by"]),
                    "handle": "spurious-hijacker",
                }
                # Insert a later duplicate row (same created_at, higher staging_seq)
                # AND a strictly later duplicate row to prove both tie-break legs.
                cur.execute(
                    "INSERT INTO spine.event_staging "
                    "(tenant_id, card_id, literal, payload, created_at) "
                    "VALUES (%s, %s, 'notice.approved', %s, %s)",
                    (T1, cid, json.dumps(spurious), orig_created),
                )
                cur.execute(
                    "INSERT INTO spine.event_staging "
                    "(tenant_id, card_id, literal, payload, created_at) "
                    "VALUES (%s, %s, 'notice.approved', %s, %s)",
                    (T1, cid, json.dumps(spurious), orig_created + timedelta(seconds=1)),
                )
            return notice_id

        with (
            patch.dict(os.environ, {"SPINE_DATABASE_URL": self.app_dsn}),
            patch.object(
                confession_mod,
                "compose_and_approve_confession",
                side_effect=c1b_then_append_duplicate,
            ),
        ):
            r = self.client.post(
                f"/api/console/cards/{card}/confessions",
                json={
                    "correction_event_id": correction,
                    "expiry": expiry.isoformat(),
                },
            )

        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["approved_by"], A)
        self.assertEqual(r.json()["authorized_by"], B)

    def test_concurrent_withdraw_before_arming_returns_409_and_arms_nothing(self):
        """A concurrent withdraw between C1b commit and Step 6 expiry/arming
        causes Step 6's CAS to refuse with 409 and zero outbox rows."""
        self._assert_non_superuser_spine_app()
        card, _, correction = self._corrected_card(
            "South stair lamp out in Loop Hall (pre-arming withdraw race)."
        )
        self._sign_in(B)
        expiry = self._future_expiry()
        real_c1b = confession_mod.compose_and_approve_confession
        created: list[str] = []

        def c1b_then_withdraw(*args, **kwargs):
            notice_id = real_c1b(*args, **kwargs)
            created.append(notice_id)
            with psycopg.connect(self.app_dsn, autocommit=True) as wconn:
                wconn.execute(
                    "SELECT set_config('app.tenant_id', %s, false)", (T1,)
                )
                withdraw_from_approved_notice(
                    wconn,
                    tenant_id=T1,
                    notice_id=notice_id,
                    actor_ref=A,
                    reason="recalled before expiry and arming",
                )
            return notice_id

        with (
            patch.dict(os.environ, {"SPINE_DATABASE_URL": self.app_dsn}),
            patch.object(
                confession_mod,
                "compose_and_approve_confession",
                side_effect=c1b_then_withdraw,
            ),
        ):
            r = self.client.post(
                f"/api/console/cards/{card}/confessions",
                json={
                    "correction_event_id": correction,
                    "expiry": expiry.isoformat(),
                },
            )

        self.assertEqual(r.status_code, 409, r.text)
        self.assertEqual(len(created), 1)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.outbox WHERE tenant_id = %s "
                "AND side_effect_type = 'notice.dispatch' "
                "AND payload_ref->>'notice_id' = %s",
                (T1, created[0]),
            )
            self.assertEqual(cur.fetchone()[0], 0)

    def test_authorize_confession_send_keeps_str_return_and_record_returns_structured(self):
        """Backward compatibility: authorize_confession_send still returns str;
        authorize_confession_send_record returns AuthorizedConfession."""
        self._assert_non_superuser_spine_app()
        card1, _, corr1 = self._corrected_card(
            "Center stair lamp out in Loop Hall (str return check)."
        )
        card2, _, corr2 = self._corrected_card(
            "Annex stair lamp out in Loop Hall (record return check)."
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT operator_id::text FROM spine.operators "
                "WHERE tenant_id = %s AND handle = %s",
                (T1, B),
            )
            op_id = cur.fetchone()[0]
        auth = {"operator_id": op_id, "handle": B}
        expiry = self._future_expiry()

        with psycopg.connect(self.app_dsn, autocommit=True) as aconn:
            aconn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            notice_id = confession_mod.authorize_confession_send(
                aconn,
                tenant_id=T1,
                card_id=card1,
                correction_event_id=corr1,
                expiry=expiry,
                authorizer=auth,
            )
            self.assertIs(type(notice_id), str)

            recorded = confession_mod.authorize_confession_send_record(
                aconn,
                tenant_id=T1,
                card_id=card2,
                correction_event_id=corr2,
                expiry=expiry,
                authorizer=auth,
            )
            self.assertIsInstance(recorded, confession_mod.AuthorizedConfession)
            self.assertIs(type(recorded.notice_id), str)
            self.assertEqual(recorded.approved_by, A)
            self.assertEqual(recorded.authorized_by, B)


if __name__ == "__main__":
    unittest.main()
