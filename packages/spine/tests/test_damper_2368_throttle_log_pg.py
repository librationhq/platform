"""Issue #2368 · Live PG18 (`spine_app` + `FORCE RLS`) tests for Ruling 165
durable throttle logging in `intake/damper.py`.

Runs the product as `spine_app` (0116: `NOSUPERUSER NOBYPASSRLS`, no `DELETE`
on any `spine.*` table) against real PostgreSQL 18 with all migrations applied,
verifying:
1. Normal burst-collapse, LEP burst-collapse (`deferred=False`, `not_before IS
   NULL`), and channel-cap overflow (including emergency reports past cap) all
   stage a durable card-free `degrade.entered` row into `spine.event_staging`
   with `scope='intake.damper'` and zero reporter PII / content words.
2. `fold_staging()` seals every staged throttle event into insert-only,
   hash-chained `spine.events` with `0` quarantined rows (0127 `card_scope`
   CHECK satisfied).
3. Durable throttle logs survive `drain_overflow()` (`_FINISH_SQL` scrub to
   `{'source_channel': ...}`, Ruling 160 / PR #2366) AND maintenance purge
   (`DELETE FROM spine.intake_overflow WHERE drained_at IS NOT NULL`, Ruling
   172), while drained `report.received` events keep the exact same top-level
   payload keys as directly admitted reports (#675 ledger unlinkability).
4. Non-throttled admissions (normal under cap, emergency burst carve-out under
   cap, verified tier past cap) write 0 throttle log entries.
5. Multi-tenant isolation (`T1` vs `T2` under `spine_app` + `FORCE RLS`),
   uppercase `tenant_id` canonicalization, and `assert_session_tenant`
   fail-closed on unset or mismatched `app.tenant_id`.

Fictional campus identities and dialable fictional numbers only (`example.edu`).
"""
from __future__ import annotations

import json
import pathlib
import re
import sys
import unittest
import uuid
from datetime import datetime, timedelta
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.pii import non_fictional_pii  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000002368"
PROBE = "throttle_log_app_probe"
PROBE_PASSWORD = "throttle-log-probe"


_STRICT_UTC_ISO_TS = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"(?:\.[0-9]{1,6})?(?:Z|\+00:00)"
)
_UUID_FIELDS = ("id", "overflow_id")
_TIMESTAMP_FIELDS = ("recorded_at", "not_before", "throttled_at")
_RANDOM_OR_CLOCK_FIELDS = frozenset(_UUID_FIELDS + _TIMESTAMP_FIELDS)


def _assert_canonical_uuid(testcase: unittest.TestCase, field: str, value) -> None:
    testcase.assertIs(
        type(value),
        str,
        f"throttle log field {field!r} must be a canonical UUID str, got {value!r}",
    )
    try:
        parsed = uuid.UUID(value)
    except ValueError as exc:
        testcase.fail(
            f"throttle log field {field!r} is not a valid UUID: {value!r} ({exc})"
        )
    testcase.assertEqual(
        str(parsed),
        value,
        f"throttle log field {field!r} is not a canonical lowercase hyphenated UUID: {value!r}",
    )


def _assert_strict_utc_timestamp(
    testcase: unittest.TestCase, field: str, value
) -> None:
    testcase.assertIs(
        type(value),
        str,
        f"throttle log field {field!r} must be a strict UTC ISO-8601 str, got {value!r}",
    )
    testcase.assertIsNotNone(
        _STRICT_UTC_ISO_TS.fullmatch(value),
        f"throttle log field {field!r} is not a strict UTC ISO-8601 timestamp: {value!r}",
    )
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError as exc:
        testcase.fail(
            f"throttle log field {field!r} is not a valid ISO-8601 timestamp: "
            f"{value!r} ({exc})"
        )
    testcase.assertEqual(
        parsed.utcoffset(),
        timedelta(0),
        f"throttle log field {field!r} must use UTC offset: {value!r}",
    )


def _assert_no_throttle_log_pii(
    testcase: unittest.TestCase,
    logs: list[dict],
    *,
    burst_ref: str,
    sms_phone: str,
) -> None:
    """Assert durable throttle log rows carry zero reporter PII or content words.

    Validates the two UUID fields (`id`, `overflow_id`) and three UTC timestamp
    fields (`recorded_at`, `throttled_at`, and non-None `not_before`) strictly
    by structure so free text cannot hide inside them, then checks the 4-digit
    SMS suffix against every key and every non-random/non-clock field so random
    microsecond or UUID hex collisions (e.g. `.010191+00:00`) cannot flake the
    test without weakening leak detection.
    """
    testcase.assertIs(type(logs), list)
    for entry in logs:
        testcase.assertIs(type(entry), dict)
        for key in entry:
            testcase.assertIs(
                type(key),
                str,
                f"throttle log key must be an exact str, got {key!r}",
            )

    blob = json.dumps(logs)
    testcase.assertEqual(non_fictional_pii(blob), [])

    phone_digits = "".join(ch for ch in sms_phone if ch.isdigit())
    testcase.assertGreaterEqual(
        len(phone_digits), 7, f"sms_phone lacks 7 digits: {sms_phone!r}"
    )
    local7 = phone_digits[-7:]
    local7_dashed = f"{local7[:3]}-{local7[3:]}"
    last4 = phone_digits[-4:]

    for forbidden in (
        "fountain",
        "laboratorio",
        "fire",
        "keypad",
        burst_ref,
        sms_phone,
        sms_phone.lstrip("+"),
        local7,
        local7_dashed,
    ):
        testcase.assertNotIn(forbidden, blob)
        testcase.assertNotIn(forbidden.lower(), blob.lower())

    for entry in logs:
        for key in entry:
            testcase.assertNotIn(last4, key)
        for field in _UUID_FIELDS:
            testcase.assertIn(field, entry)
            _assert_canonical_uuid(testcase, field, entry[field])
        for field in ("recorded_at", "throttled_at"):
            testcase.assertIn(field, entry)
            _assert_strict_utc_timestamp(testcase, field, entry[field])
        testcase.assertIn("not_before", entry)
        if entry["not_before"] is not None:
            _assert_strict_utc_timestamp(testcase, "not_before", entry["not_before"])
        non_random = {
            k: v for k, v in entry.items() if k not in _RANDOM_OR_CLOCK_FIELDS
        }
        testcase.assertNotIn(last4, json.dumps(non_random))


class DamperThrottleLogPiiAssertionUnitTest(unittest.TestCase):
    """Zero-DB unit tests for `_assert_no_throttle_log_pii`."""

    BURST_REF = "member-fountain@example.edu"
    SMS_PHONE = "+12015550191"

    @staticmethod
    def _clean_entry(**overrides) -> dict:
        entry = {
            "id": "11111111-1111-4111-8111-111111111111",
            "seq": 7,
            "sealed": True,
            "recorded_at": "2026-12-16T09:55:54.123456+00:00",
            "scope": "intake.damper",
            "window": 60,
            "cause": "burst_collapse",
            "channel": "member_sms",
            "priority_lane": "normal",
            "deferred": True,
            "deferral_seconds": 60,
            "overflow_id": "22222222-2222-4222-8222-222222222222",
            "not_before": "2026-12-16T09:56:53.123456+00:00",
            "throttled_at": "2026-12-16T09:55:53.123456+00:00",
        }
        entry.update(overrides)
        return entry

    def _check(self, logs: list[dict]) -> None:
        _assert_no_throttle_log_pii(
            self,
            logs,
            burst_ref=self.BURST_REF,
            sms_phone=self.SMS_PHONE,
        )

    def test_timestamp_microsecond_and_uuid_0191_collision_passes(self):
        self._check([
            self._clean_entry(
                id="00000191-0000-4000-8000-000000000191",
                recorded_at="2026-12-16T09:55:54.010191+00:00",
                overflow_id="01910000-0000-4000-8000-000000000191",
                not_before="2026-12-16T09:56:53.010191+00:00",
                throttled_at="2026-12-16T09:55:53.010191+00:00",
            ),
            self._clean_entry(
                deferred=False,
                deferral_seconds=0,
                not_before=None,
                recorded_at="2026-12-16T09:55:54Z",
                throttled_at="2026-12-16T09:55:53+00:00",
            ),
        ])

    def test_0191_leak_in_non_random_fields_or_keys_fails(self):
        for field in ("cause", "scope", "channel", "priority_lane", "extra"):
            with self.subTest(field=field):
                with self.assertRaises(AssertionError):
                    self._check([self._clean_entry(**{field: "0191"})])
        with self.subTest(field="dict_key"):
            with self.assertRaises(AssertionError):
                self._check([self._clean_entry(**{"extra_0191": "ok"})])
        for label, nested_val in (
            ("nested_dict_val", {"nested": "0191"}),
            ("nested_dict_key", {"k0191": "ok"}),
            ("nested_list", ["0191"]),
        ):
            with self.subTest(nested=label):
                with self.assertRaises(AssertionError):
                    self._check([self._clean_entry(extra=nested_val)])

    def test_smuggled_text_in_timestamp_or_uuid_fields_fails(self):
        class _StrSubclass(str):
            pass

        bad_cases = [
            ("throttled_at", "2026-12-16T09:55:53.010191+00:00 leak"),
            ("throttled_at", "2026-12-16T09:55:53.010191+00:00\n"),
            ("throttled_at", "2026-02-30T09:55:53.010191+00:00"),
            ("throttled_at", "2026-12-16T09:55:53+05:30"),
            ("throttled_at", "2026-12-16 09:55:53+00:00"),
            ("throttled_at", "2026-12-16T09:55:53-00:00"),
            ("throttled_at", _StrSubclass("2026-12-16T09:55:53.123456+00:00")),
            ("throttled_at", self.SMS_PHONE),
            ("throttled_at", None),
            ("recorded_at", "2026-12-16T09:55:54.123456+00:00 extra"),
            ("recorded_at", "2026-12-16 09:55:54+00:00"),
            ("recorded_at", "2026-12-16T09:55:54-00:00"),
            ("recorded_at", _StrSubclass("2026-12-16T09:55:54.123456+00:00")),
            ("not_before", "2026-12-16T09:56:53.123456+00:00 extra"),
            ("not_before", "2026-12-16 09:56:53+00:00"),
            ("not_before", "2026-12-16T09:56:53-00:00"),
            ("not_before", _StrSubclass("2026-12-16T09:56:53.123456+00:00")),
            ("not_before", 12345),
            ("overflow_id", self.SMS_PHONE),
            ("overflow_id", "01910000-0000-4000-8000-000000000191 leak"),
            ("overflow_id", "01910000000040008000000000000191"),
            ("overflow_id", "BBBBBBBB-BBBB-4BBB-8BBB-BBBBBBBBBBBB"),
            ("overflow_id", "22222222-2222-4222-8222-22222222222B"),
            ("overflow_id", _StrSubclass("22222222-2222-4222-8222-222222222222")),
            ("overflow_id", None),
            ("id", "not-a-uuid"),
            ("id", "AAAAAAAA-AAAA-4AAA-8AAA-AAAAAAAAAAAA"),
            ("id", "11111111-1111-4111-8111-11111111111A"),
            ("id", _StrSubclass("11111111-1111-4111-8111-111111111111")),
        ]
        for field, bad_value in bad_cases:
            with self.subTest(field=field, bad_value=bad_value):
                with self.assertRaises(AssertionError):
                    self._check([self._clean_entry(**{field: bad_value})])
        for missing_field in _RANDOM_OR_CLOCK_FIELDS:
            with self.subTest(missing=missing_field):
                entry = self._clean_entry()
                del entry[missing_field]
                with self.assertRaises(AssertionError):
                    self._check([entry])

    def test_container_and_key_subclasses_are_rejected(self):
        class _TwoFaceList(list):
            def __iter__(self):
                return iter([])

        class _DictSubclass(dict):
            pass

        class _EvilKey(str):
            def __hash__(self) -> int:
                return hash("id")

            def __eq__(self, other: object) -> bool:
                return other == "id" or super().__eq__(other)

            def __str__(self) -> str:
                return "id"

        with self.subTest(case="non_dict_entry"):
            with self.assertRaises(AssertionError):
                self._check(["not-a-dict"])  # type: ignore[list-item]
        with self.subTest(case="list_subclass"):
            with self.assertRaises(AssertionError):
                self._check(_TwoFaceList([self._clean_entry(extra="0191")]))
        with self.subTest(case="tuple_logs"):
            with self.assertRaises(AssertionError):
                self._check((self._clean_entry(),))  # type: ignore[arg-type]
        with self.subTest(case="dict_subclass"):
            with self.assertRaises(AssertionError):
                self._check([_DictSubclass(self._clean_entry())])
        with self.subTest(case="evil_key_aliasing_id"):
            entry = self._clean_entry()
            real_id = entry.pop("id")
            entry[_EvilKey("0191")] = real_id
            with self.assertRaises(AssertionError):
                self._check([entry])

    def test_unambiguous_forbidden_tokens_fail_anywhere(self):
        local7 = self.SMS_PHONE[-7:]
        tokens = (
            self.SMS_PHONE,
            self.SMS_PHONE.lstrip("+"),
            local7,
            f"{local7[:3]}-{local7[3:]}",
            self.BURST_REF,
            self.BURST_REF.upper(),
            "fountain",
            "FOUNTAIN",
            "laboratorio",
            "fire",
            "Fire",
            "keypad",
        )
        for token in tokens:
            with self.subTest(token=token):
                with self.assertRaises(AssertionError):
                    self._check([self._clean_entry(extra=token)])

    def test_non_fictional_pii_hit_fails(self):
        with mock.patch.object(
            sys.modules[__name__], "non_fictional_pii", return_value=["phone"]
        ):
            with self.assertRaises(AssertionError):
                self._check([self._clean_entry()])


class DamperThrottleLogPgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        with cls.owner.cursor() as cur:
            cur.execute("DROP ROLE IF EXISTS " + PROBE)
            cur.execute(
                "CREATE ROLE " + PROBE + " LOGIN PASSWORD '" + PROBE_PASSWORD
                + "' NOSUPERUSER NOBYPASSRLS NOINHERIT NOCREATEDB "
                "NOCREATEROLE NOREPLICATION"
            )
            cur.execute("GRANT spine_app TO " + PROBE)
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'throttle-neighbour', "
                "'Throttle Neighbour College (synthetic)', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T2,),
            )
        cls.addClassCleanup(cls._drop_probe)
        cls.app_dsn = make_conninfo(
            db_util.DSN,
            user=PROBE,
            password=PROBE_PASSWORD,
            options="-c role=spine_app",
        )
        cls.app = cls._app_conn(T1)
        cls.addClassCleanup(cls.app.close)
        cls.app_t2 = cls._app_conn(T2)
        cls.addClassCleanup(cls.app_t2.close)

    @classmethod
    def _drop_probe(cls):
        db_util.stop_db()
        admin = db_util.DSN.rsplit("/", 1)[0] + "/template1"
        with psycopg.connect(admin, autocommit=True) as conn:
            conn.execute("DROP ROLE IF EXISTS " + PROBE)

    @classmethod
    def _app_conn(cls, tenant_id: str):
        conn = psycopg.connect(cls.app_dsn, autocommit=True)
        conn.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
        )
        return conn

    def setUp(self):
        with self.owner.cursor() as cur:
            cur.execute("DELETE FROM intake_meta.content_keys")
            cur.execute("DELETE FROM spine.intake_overflow")
            cur.execute("DELETE FROM spine.staging_quarantine")
            cur.execute("DELETE FROM spine.reports")
            cur.execute("DELETE FROM spine.dek_registry")
            tenants = cur.execute(
                "SELECT DISTINCT tenant_id FROM spine.cards"
            ).fetchall()
            for (tenant,) in tenants:
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, false)",
                    (str(tenant),),
                )
                cur.execute(
                    "DELETE FROM spine.cards WHERE tenant_id = %s", (tenant,)
                )
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (T1,)
            )
        self.app.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        self.app_t2.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
        self._seen_oids = {
            row["overflow_id"]
            for row in damper.read_throttle_log(self.app, tenant_id=T1, limit=500)
        }

    def _new_throttle_logs(self, conn=None, tenant_id: str = T1) -> list[dict]:
        rows = damper.read_throttle_log(
            conn or self.app, tenant_id=tenant_id, limit=500
        )
        return [r for r in rows if r["overflow_id"] not in self._seen_oids]

    def _submit(self, text: str, *, conn=None, tenant_id: str = T1,
                channel: str = "member_web",
                ref: str = "member-pg-test@example.edu",
                tier: str = "unverified"):
        return damper.submit_report(
            conn or self.app,
            tenant_id=tenant_id,
            source_channel=channel,
            reporter_ref=ref,
            verification_tier=tier,
            content_text=text,
            provenance={"source": channel, "chain": "direct"},
        )

    def test_burst_lep_and_cap_throttles_seal_to_events_and_survive_drain_and_purge(self):
        # Verify runtime connection is genuinely restricted spine_app.
        who = self.app.execute(
            "SELECT current_user, r.rolsuper, r.rolbypassrls "
            "FROM pg_roles r WHERE r.rolname = current_user"
        ).fetchone()
        self.assertEqual(who, ("spine_app", False, False))

        # 1. Normal burst-collapse (tolerance=2 -> 3rd overflows with deferral).
        burst_words = "The north hall drinking fountain is dripping slowly."
        burst_ref = "member-fountain@example.edu"
        admitted1 = self._submit(burst_words, ref=burst_ref)
        self.assertEqual(admitted1["disposition"], "admitted")
        self.assertEqual(self._submit(burst_words, ref=burst_ref)["disposition"], "admitted")
        self.assertEqual(self._new_throttle_logs(), [])
        burst_out = self._submit(burst_words, ref=burst_ref)
        self.assertEqual(burst_out["disposition"], "overflowed")

        # 2. LEP burst-collapse (deferred=False, not_before=NULL, cause='burst_collapse').
        lep_words = "La puerta del laboratorio norte no abre bien esta tarde."
        self.assertEqual(self._submit(lep_words)["disposition"], "admitted")
        self.assertEqual(self._submit(lep_words)["disposition"], "admitted")
        lep_out = self._submit(lep_words)
        self.assertEqual(lep_out["disposition"], "overflowed")

        # 3. Channel-cap overflow (including emergency past cap + SMS with dialable number).
        sms_phone = "+12015550191"
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 4}):
            cap_normal = self._submit("A distinct ordinary report past the cap.")
            cap_emergency = self._submit("There is a fire by the west exit door.")
            self.assertEqual(cap_normal["disposition"], "overflowed")
            self.assertEqual(cap_emergency["disposition"], "overflowed")
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            cap_sms = self._submit(
                "The south gate keypad stopped responding.",
                channel="member_sms",
                ref=sms_phone,
            )
            self.assertEqual(cap_sms["disposition"], "overflowed")

        # Fold all staged events as spine_app — card_scope CHECK must pass with 0 quarantined.
        folded = fold_staging(self.app, tenant_id=T1)
        self.assertEqual(folded["quarantined"], 0, f"throttle events quarantined: {folded}")

        logs = self._new_throttle_logs()
        by_oid = {r["overflow_id"]: r for r in logs}
        self.assertEqual(
            set(by_oid),
            {
                burst_out["overflow_id"],
                lep_out["overflow_id"],
                cap_normal["overflow_id"],
                cap_emergency["overflow_id"],
                cap_sms["overflow_id"],
            },
        )
        self.assertEqual(by_oid[burst_out["overflow_id"]]["cause"], "burst_collapse")
        self.assertTrue(by_oid[burst_out["overflow_id"]]["deferred"])
        self.assertEqual(
            by_oid[burst_out["overflow_id"]]["deferral_seconds"],
            damper.BURST["window_seconds"],
        )
        self.assertTrue(by_oid[burst_out["overflow_id"]]["sealed"])

        self.assertEqual(by_oid[lep_out["overflow_id"]]["cause"], "burst_collapse")
        self.assertEqual(by_oid[lep_out["overflow_id"]]["priority_lane"], "lep_low_confidence")
        self.assertFalse(by_oid[lep_out["overflow_id"]]["deferred"])
        self.assertEqual(by_oid[lep_out["overflow_id"]]["deferral_seconds"], 0)
        self.assertIsNone(by_oid[lep_out["overflow_id"]]["not_before"])

        self.assertEqual(by_oid[cap_normal["overflow_id"]]["cause"], "channel_cap")
        self.assertFalse(by_oid[cap_normal["overflow_id"]]["deferred"])
        self.assertEqual(by_oid[cap_emergency["overflow_id"]]["cause"], "channel_cap")
        self.assertEqual(by_oid[cap_emergency["overflow_id"]]["priority_lane"], "tripwire_lexicon")
        self.assertEqual(by_oid[cap_sms["overflow_id"]]["cause"], "channel_cap")
        self.assertEqual(by_oid[cap_sms["overflow_id"]]["channel"], "member_sms")

        # Zero reporter PII or content words in any throttle record.
        _assert_no_throttle_log_pii(
            self, logs, burst_ref=burst_ref, sms_phone=sms_phone
        )

        # Release burst deferral via owner clock move, drain as spine_app, verify scrub + purge.
        self.owner.execute(
            "UPDATE spine.intake_overflow SET not_before = now() - interval '1 second' "
            "WHERE tenant_id = %s AND not_before IS NOT NULL",
            (T1,),
        )
        drained = damper.drain_overflow(
            self.app, tenant_id=T1, source_channel="member_web", limit=10
        )
        self.assertEqual(len(drained), 4)
        drained_sms = damper.drain_overflow(
            self.app, tenant_id=T1, source_channel="member_sms", limit=10
        )
        self.assertEqual(len(drained_sms), 1)

        # Ruling 160 / PR #2366: drained overflow payload scrubbed strictly to {'source_channel': ...}.
        bad_scrub = self.owner.execute(
            "SELECT count(*) FROM spine.intake_overflow "
            "WHERE tenant_id = %s AND drained_at IS NOT NULL "
            "AND payload <> jsonb_build_object('source_channel', source_channel)",
            (T1,),
        ).fetchone()[0]
        self.assertEqual(bad_scrub, 0)

        # Ruling 172 maintenance purge removes finished overflow rows.
        self.owner.execute(
            "DELETE FROM spine.intake_overflow WHERE tenant_id = %s AND drained_at IS NOT NULL",
            (T1,),
        )
        remaining = self.owner.execute(
            "SELECT count(*) FROM spine.intake_overflow WHERE tenant_id = %s",
            (T1,),
        ).fetchone()[0]
        self.assertEqual(remaining, 0)

        # Fold drained report.received events and verify throttle log survived
        # while report.received payload keys remain identical to admitted reports (#675).
        folded2 = fold_staging(self.app, tenant_id=T1)
        self.assertEqual(folded2["quarantined"], 0)

        survived = {r["overflow_id"]: r for r in self._new_throttle_logs()}
        self.assertEqual(set(survived), set(by_oid))

        admitted_row = self.app.execute(
            "SELECT payload FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'report.received'",
            (T1, admitted1["card_id"]),
        ).fetchone()
        self.assertIsNotNone(admitted_row)
        expected_web_keys = sorted(admitted_row[0])
        self.assertNotIn("throttle", expected_web_keys)

        drained_by_oid = {d["overflow_id"]: d["card_id"] for d in drained}
        for oid in (
            burst_out["overflow_id"],
            lep_out["overflow_id"],
            cap_normal["overflow_id"],
            cap_emergency["overflow_id"],
        ):
            row = self.app.execute(
                "SELECT payload FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'report.received'",
                (T1, drained_by_oid[oid]),
            ).fetchone()
            self.assertIsNotNone(row)
            self.assertNotIn("throttle", row[0])
            self.assertEqual(sorted(row[0]), expected_web_keys)

        # Uppercase tenant_id reads the exact same throttle log entries.
        upper_oids = {
            r["overflow_id"]
            for r in damper.read_throttle_log(self.app, tenant_id=T1.upper(), limit=500)
            if r["overflow_id"] not in self._seen_oids
        }
        self.assertEqual(upper_oids, set(by_oid))

    def test_non_throttled_admissions_write_zero_throttle_logs(self):
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 4}):
            for _ in range(3):
                out = self._submit("There is a fire in the east stairwell.")
                self.assertEqual(out["disposition"], "admitted")
            out_auth = self._submit(
                "Routine building lighting check.",
                tier="authenticated_member",
            )
            self.assertEqual(out_auth["disposition"], "admitted")
        self.assertEqual(self._new_throttle_logs(), [])

    def test_multi_tenant_rls_isolation_and_assert_session_tenant_fail_closed(self):
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            out = self._submit("Queued on campus one.", conn=self.app, tenant_id=T1)
            self.assertEqual(out["disposition"], "overflowed")
        fold_staging(self.app, tenant_id=T1)

        # T2 under spine_app + FORCE RLS sees 0 throttle logs from T1.
        t2_logs = damper.read_throttle_log(self.app_t2, tenant_id=T2, limit=100)
        self.assertNotIn(out["overflow_id"], {r["overflow_id"] for r in t2_logs})

        # Mismatched tenant_id vs session GUC fails closed on both read and write.
        with self.assertRaises(ValueError):
            damper.read_throttle_log(self.app_t2, tenant_id=T1)
        with self.assertRaises(ValueError):
            self._submit("Cross-tenant submit attempt.", conn=self.app_t2, tenant_id=T1)

        # Unset app.tenant_id fails closed naming app.tenant_id.
        self.app_t2.execute("SELECT set_config('app.tenant_id', '', false)")
        try:
            with self.assertRaises(ValueError) as read_err:
                damper.read_throttle_log(self.app_t2, tenant_id=T2)
            self.assertIn("app.tenant_id", str(read_err.exception))
            with self.assertRaises(ValueError) as write_err:
                self._submit("Unset GUC submit attempt.", conn=self.app_t2, tenant_id=T2)
            self.assertIn("app.tenant_id", str(write_err.exception))
        finally:
            self.app_t2.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (T2,)
            )


if __name__ == "__main__":
    unittest.main()
