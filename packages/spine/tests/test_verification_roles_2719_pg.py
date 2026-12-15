"""Live PG18 `spine_app` + `FORCE ROW LEVEL SECURITY` regression witnesses for
#2719 (Wave L-2b): verification.attest_verification &
roles.require_active_non_shield_operator.

Uses `db_util.start_db()` and non-superuser `spine_app` connections under
`FORCE ROW LEVEL SECURITY` to prove end-to-end against PostgreSQL 18:
  1. 0107/0109 clause-(2) controls, line/paragraph separators, Unicode bidi
     overrides/isolates, lone UTF-16 surrogates, and `str` subclasses in
     `evidence` or `override_reason` are refused with `ValueError` and zero
     writes; lawful single-line evidence/override attests and folds clean.
  2. Ruling-140 ordering: `shield-officer` and `shield-backup` submitting
     invisible, control-char, bidi, surrogate, or subclass `evidence` or
     `override_reason` receive `ShieldSeatRefused` (NEVER `ValueError`) with
     zero writes.
  3. Canonical lowercase RFC-4122 `card_id` is returned across UPPERCASE,
     32-hex, `{braced}`, and `uuid.UUID` inputs and folds cleanly; malformed
     and subclass `card_id` values raise `ValueError` without raw reflection.
  4. `roles.require_active_non_shield_operator(..., lock_row=True,
     lock_roles=False)` refuses `REPEATABLE READ` and `SERIALIZABLE`
     transactions and serializes against concurrent operator deactivation
     under `READ COMMITTED`.

All fixtures use fictional data only.
"""
from __future__ import annotations

import json
import pathlib
import sys
import threading
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.roles import (  # noqa: E402
    ShieldSeatRefused,
    require_active_non_shield_operator,
)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.verification import attest_verification  # noqa: E402

T1 = db_util.TENANT
PW = "meridian-sandbox"
VALID_CODE = "effect_requires_instrumented_or_regulated_test"
UNREACHABLE_CODE = "affected_people_unreachable"
EVIDENCE = "Fictional regulated check passed at aspen west door (record FS-2719)."
WEAKENING = "Fictional: affected residents away this term; day seat verified by hand."


class _StrSub(str):
    """Exact-`str` bypass probe."""


class _UuidSub(uuid.UUID):
    """Exact-`UUID` bypass probe."""

    def __str__(self) -> str:
        return "SPOOFED-PG-UUID-SUBCLASS"


def _app_conn(tenant_id: str | None = T1):
    dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
    conn = psycopg.connect(dsn, autocommit=True)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
    return conn


class VerificationRoles2719PgTest(unittest.TestCase):
    """Live PG18 `spine_app` + `FORCE RLS` witnesses for #2719 defects 1-4."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash, active) VALUES (%s, 'fictional-retired-2719', "
                "'Fictional Retired Seat', crypt(%s, gen_salt('bf')), false) "
                "ON CONFLICT (tenant_id, handle) DO UPDATE SET active = false",
                (T1, PW),
            )

    @classmethod
    def tearDownClass(cls):
        cls.su_conn.close()
        db_util.stop_db()

    def _seed_card(self, conn, *, leaf: str = "condition.security_hardware") -> str:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve) "
                "VALUES (%s, 'active', 'work_done') RETURNING card_id::text",
                (T1,),
            )
            card_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'claim.ratified', %s)",
                (
                    T1,
                    card_id,
                    json.dumps(
                        {
                            "issue_class": leaf,
                            "entities": ["asset-opener-aspen-w"],
                            "urgency": "routine",
                            "safety_adjacent": False,
                            "ratification_reason": "fictional 2719 witness fixture",
                            "_actor": {"type": "human", "ref": "dean-rivera"},
                        }
                    ),
                ),
            )
        return card_id

    def _assert_unmodified(self, conn, card_id: str) -> None:
        row = conn.execute(
            "SELECT base, resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            (T1, card_id),
        ).fetchone()
        self.assertEqual(tuple(row), ("active", "work_done"))
        staged = conn.execute(
            "SELECT count(*) FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal LIKE 'verification.%%'",
            (T1, card_id),
        ).fetchone()[0]
        self.assertEqual(staged, 0)

    def _wait_until_waiting(self, pid: int, timeout: float = 5.0) -> bool:
        import time

        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            row = self.su_conn.execute(
                "SELECT wait_event_type FROM pg_stat_activity WHERE pid = %s",
                (pid,),
            ).fetchone()
            if row is not None and row[0] == "Lock":
                return True
            time.sleep(0.02)
        return False

    def test_defect_1_controls_bidi_surrogates_and_subclasses_refused_zero_writes(self):
        conn = _app_conn(T1)
        try:
            floor_card = self._seed_card(conn, leaf="condition.security_hardware")
            weaken_card = self._seed_card(conn, leaf="utility.thermal")

            bad_lines = (
                "ok\nline",
                "ok\rline",
                "ok\x1b[31mred",
                "ok\u2028sep",
                "ok\u2029sep",
                "ok\u202ereversed",
                "ok\u2066isolated",
                "ok\ud800surrogate",
                _StrSub(EVIDENCE),
            )
            for bad in bad_lines:
                with self.subTest(field="evidence", value=repr(bad)):
                    with self.assertRaises(ValueError):
                        attest_verification(
                            conn,
                            tenant_id=T1,
                            card_id=floor_card,
                            actor_ref="dean-rivera",
                            reason_code=VALID_CODE,
                            evidence=bad,
                        )
            self._assert_unmodified(conn, floor_card)

            for bad in bad_lines:
                with self.subTest(field="override_reason", value=repr(bad)):
                    with self.assertRaises(ValueError):
                        attest_verification(
                            conn,
                            tenant_id=T1,
                            card_id=weaken_card,
                            actor_ref="dean-rivera",
                            reason_code=UNREACHABLE_CODE,
                            evidence=EVIDENCE,
                            override_reason=bad,
                        )
            self._assert_unmodified(conn, weaken_card)

            # Positive control: lawful single-line weakening succeeds and folds cleanly
            out = attest_verification(
                conn,
                tenant_id=T1,
                card_id=weaken_card,
                actor_ref="dean-rivera",
                reason_code=UNREACHABLE_CODE,
                evidence=EVIDENCE,
                override_reason=WEAKENING,
            )
            self.assertEqual(out["card_id"], weaken_card)
            self.assertEqual(out["resolve"], "verified_resolved")
            fold_staging(self.su_conn, tenant_id=T1)
            quarantined = self.su_conn.execute(
                "SELECT count(*) FROM spine.staging_quarantine "
                "WHERE tenant_id = %s AND reconciled_at IS NULL",
                (T1,),
            ).fetchone()[0]
            self.assertEqual(quarantined, 0)
        finally:
            conn.close()

    def test_defect_2_ruling_140_shield_seats_refused_before_body_validation(self):
        conn = _app_conn(T1)
        try:
            card_id = self._seed_card(conn, leaf="utility.thermal")
            probes = (
                ("", None),
                ("\u200b", None),
                ("ok\nline", None),
                ("ok\u202eline", None),
                ("ok\ud800line", None),
                (_StrSub(EVIDENCE), None),
                (EVIDENCE, ""),
                (EVIDENCE, "ok\r\nline"),
                (EVIDENCE, "ok\u2066line"),
                (EVIDENCE, _StrSub(WEAKENING)),
            )
            for seat in ("shield-officer", "shield-backup"):
                for ev, ov in probes:
                    with self.subTest(seat=seat, evidence=repr(ev), override_reason=repr(ov)):
                        with self.assertRaises(ShieldSeatRefused):
                            attest_verification(
                                conn,
                                tenant_id=T1,
                                card_id=card_id,
                                actor_ref=seat,
                                reason_code="not_a_real_code",
                                evidence=ev,
                                override_reason=ov,
                            )
            self._assert_unmodified(conn, card_id)
        finally:
            conn.close()

    def test_defect_3_canonical_card_id_return_and_no_raw_reflection(self):
        conn = _app_conn(T1)
        try:
            forms = (
                ("uppercase", lambda cid: cid.upper()),
                ("hex32", lambda cid: cid.replace("-", "")),
                ("braced", lambda cid: "{" + cid.upper() + "}"),
                ("uuid_obj", lambda cid: uuid.UUID(cid)),
            )
            for label, transform in forms:
                with self.subTest(form=label):
                    card_id = self._seed_card(conn, leaf="condition.security_hardware")
                    out = attest_verification(
                        conn,
                        tenant_id=T1,
                        card_id=transform(card_id),
                        actor_ref="dean-rivera",
                        reason_code=VALID_CODE,
                        evidence=EVIDENCE,
                    )
                    self.assertIs(type(out["card_id"]), str)
                    self.assertEqual(out["card_id"], card_id)
                    row = conn.execute(
                        "SELECT base, resolve FROM spine.cards "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (T1, card_id),
                    ).fetchone()
                    self.assertEqual(tuple(row), ("active", "verified_resolved"))

            fold_staging(self.su_conn, tenant_id=T1)
            quarantined = self.su_conn.execute(
                "SELECT count(*) FROM spine.staging_quarantine "
                "WHERE tenant_id = %s AND reconciled_at IS NULL",
                (T1,),
            ).fetchone()[0]
            self.assertEqual(quarantined, 0)

            sample_id = self._seed_card(conn)
            for bad in ("RAW-SENTINEL-2719", _StrSub(sample_id), _UuidSub(sample_id)):
                with self.subTest(bad_card_id=repr(bad)):
                    with self.assertRaises(ValueError) as caught:
                        attest_verification(
                            conn,
                            tenant_id=T1,
                            card_id=bad,
                            actor_ref="dean-rivera",
                            reason_code=VALID_CODE,
                            evidence=EVIDENCE,
                        )
                    self.assertNotIn("RAW-SENTINEL-2719", str(caught.exception))
                    self.assertNotIn("SPOOFED-PG-UUID-SUBCLASS", str(caught.exception))
        finally:
            conn.close()

    def test_defect_4_lock_row_without_lock_roles_refuses_non_read_committed_and_serializes(self):
        iso_conn = _app_conn(T1)
        try:
            for level in ("REPEATABLE READ", "SERIALIZABLE"):
                with self.subTest(isolation=level):
                    with iso_conn.transaction(), iso_conn.cursor() as cur:
                        cur.execute(f"SET TRANSACTION ISOLATION LEVEL {level}")
                        with self.assertRaises(ValueError) as caught:
                            require_active_non_shield_operator(
                                cur, T1, "dean-rivera", lock_row=True, lock_roles=False
                            )
                    self.assertIn("READ COMMITTED", str(caught.exception))

            # Positive control under READ COMMITTED
            with iso_conn.transaction(), iso_conn.cursor() as cur:
                require_active_non_shield_operator(
                    cur, T1, "dean-rivera", lock_row=True, lock_roles=False
                )
            with iso_conn.transaction(), iso_conn.cursor() as cur:
                with self.assertRaises(ShieldSeatRefused):
                    require_active_non_shield_operator(
                        cur, T1, "shield-officer", lock_row=True, lock_roles=False
                    )
            with iso_conn.transaction(), iso_conn.cursor() as cur:
                with self.assertRaises(ValueError):
                    require_active_non_shield_operator(
                        cur, T1, "fictional-retired-2719", lock_row=True, lock_roles=False
                    )
        finally:
            iso_conn.close()

        # Real 2-connection concurrency witness: lock_row=True, lock_roles=False
        # serializes against concurrent deactivation under READ COMMITTED.
        race_handle = f"fictional-race-2719-{uuid.uuid4().hex[:8]}"
        self.su_conn.execute(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash, active) "
            "VALUES (%s, %s, 'Fictional Race Seat 2719', crypt(%s, gen_salt('bf')), true)",
            (T1, race_handle, PW),
        )
        deactivator = _app_conn(T1)
        checker = _app_conn(T1)
        try:
            checker_pid = int(checker.execute("SELECT pg_backend_pid()").fetchone()[0])
            locked_evt = threading.Event()
            done_evt = threading.Event()
            caught_err: list[BaseException] = []

            def run_check():
                try:
                    locked_evt.wait(timeout=5.0)
                    with checker.transaction(), checker.cursor() as cur:
                        require_active_non_shield_operator(
                            cur, T1, race_handle, lock_row=True, lock_roles=False
                        )
                except BaseException as exc:
                    caught_err.append(exc)
                finally:
                    done_evt.set()

            thread = threading.Thread(target=run_check, daemon=True)
            thread.start()
            with deactivator.transaction():
                deactivator.execute(
                    "UPDATE spine.operators SET active = false "
                    "WHERE tenant_id = %s AND handle = %s",
                    (T1, race_handle),
                )
                locked_evt.set()
                self.assertTrue(
                    self._wait_until_waiting(checker_pid),
                    "lock_row=True, lock_roles=False did not block on spine.operators lock",
                )
            done_evt.wait(timeout=5.0)
            thread.join(timeout=5.0)
            self.assertEqual(len(caught_err), 1, f"expected ValueError after deactivation, got {caught_err!r}")
            self.assertIsInstance(caught_err[0], ValueError)
        finally:
            deactivator.close()
            checker.close()


if __name__ == "__main__":
    unittest.main()
