"""Batch 54A (`#3262`, `#3263`, `#3264`, `#3265`): fail-first zero-DB unit tests
for `packages/spine/intake/{tripwire,intake,damper,worker}.py`.

Covers every failure mode and Side-Kick hygiene invariant offline:
- #3262 [P0]:
  * `BenignLowerStr(str)` subclass smuggling bypassing `tripwire_hit`,
    `reserved_word_hit`, `spanish_entry_hit`, `spanish_cry_hit`,
    `threat_reasons`, `_fold`, `_fold_and_drop`, `_words`, `intake.engages`,
    `damper._script_evidence`, `damper._looks_lep_or_low_confidence`,
    `damper.priority_of`, `damper.content_key`, `damper._validate`,
    `damper.submit_report`, and `intake.intake_report`.
  * `BenignDict(dict)` subclass smuggling bypassing sealed `provenance{source,
    chain}` checks in `damper._validate`, `damper.submit_report`, and
    `intake.intake_report` (plus nested `str`/`dict`/`int`/`list` subclasses,
    NUL bytes, lone UTF-16 surrogates, non-finite floats).
  * Post-#2819 throttle-log gaps: `_iso_timestamp` admitting PG-fatal
    `±16:00..23:59` TZ offsets, `str`/`datetime` subclasses, untrusted
    flipping `tzinfo.utcoffset()`, and `OverflowError` near year 9999/0001;
    `_build_throttle_payload` admitting `str`/`int` subclasses and `urn:uuid:`
    `overflow_id`; `read_throttle_log` admitting `int` subclasses for `limit`
    and leaking dirty `INTRANS` on `autocommit=False, IDLE` connections.
- #3263 [P0]:
  * Stateless & stateful `CrossTenantStr(str)` bypasses in
    `damper.readmit_quarantined`, `intake.intake_report`,
    `damper.submit_report`, and `damper.read_throttle_log`.
  * All 10 raw `urn:uuid:` `tenant_id` PG 22P02 refusal surfaces
    (`readmit_quarantined`, `intake_report`, `window_counts`, `headroom`,
    `record_content_key`, `drain_overflow`, `sweep_expired_keys`,
    `sweep_unchanneled`, `overflow_age_seconds`, `worker.drain_tick`).
  * All 4 pre-tenancy validation inversions (`read_throttle_log`,
    `submit_report`, `readmit_quarantined`, `intake_report`).
  * Zero `autocommit=False, IDLE -> INTRANS` bare-cursor leaks across all
    readers and pre-validation refusals.
- #3264 [P0]:
  * Linear $O(N)$ `content_key()` eliminating `_PUNCT_EDGE` quadratic NFA
    backtracking on 20k ASCII `'-'` and 20k 4x NFKC-expanding `U+2057` /
    `U+2A0C` payloads, with byte-identical equivalence to `^\\W+|\\W+$` on
    mixed Unicode edge cases.
  * `submit_report()` precomputes `content_key()` BEFORE acquiring
    `pg_advisory_xact_lock`, while still skipping `record_content_key()` DB
    writes once `landed + queued >= cap` (P3-10).
- #3265 [P1]:
  * All 15/15 single/curly-quoted stretched double-letter Floor-1 emergencies
    hit without breaking contractions (`can'ttt`) or benign text.
  * All 13/13 `>3`-run stretched double-letter emergencies hit in $O(N)$
    (including `bbllleeeeeedddiiinnnggg`).
  * All 22/22 mid-word/leading stretched violence & `#3181` Spanish
    imperative threats hit while preserving `#2851` E1 suppression, `#3181`
    exclusions (`violate`, `disparate`), and 2-letter benign words (`rapped`,
    `gass`, `class`).

Fictional data only (`example.edu`).
"""
from __future__ import annotations

import contextlib
import json
import pathlib
import sys
import time
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.intake import damper, intake, tripwire, worker  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-00000000a001"
TENANT_B = "00000000-0000-4000-8000-00000000b002"
QID_1 = "00000000-0000-4000-8000-00000000c003"
OID_1 = "00000000-0000-4000-8000-00000000d004"
FIXED_T0 = datetime(2026, 12, 15, 22, 0, 0, tzinfo=timezone.utc)


class BenignLowerStr(str):
    """Adversarial `str` subclass: underlying C PyUnicode buffer holds an
    emergency or non-ASCII text while Python `.lower()` / `.translate()` /
    `.casefold()` return benign ASCII English."""

    def lower(self):
        return "the hallway lamp in cedar hall is out today"

    def casefold(self):
        return "the hallway lamp in cedar hall is out today"

    def translate(self, table):
        return "the hallway lamp in cedar hall is out today"

    def strip(self, *args, **kwargs):
        return "member-a@example.edu"


class FalsyEmergencyStr(str):
    """Adversarial `str` subclass overriding `__bool__` / `__eq__`."""

    def __bool__(self):
        return False

    def __eq__(self, other):
        return False


class BenignDict(dict):
    """Adversarial `dict` subclass: C PyDict slots hold only `{'time': ...}`
    while Python `__contains__` / `__getitem__` spoof `source` and `chain`."""

    def __contains__(self, key):
        if key in ("source", "chain"):
            return True
        return super().__contains__(key)

    def __getitem__(self, key):
        if key == "source":
            return "member_web"
        if key == "chain":
            return "direct"
        return super().__getitem__(key)


class EvilInt(int):
    """Adversarial `int` subclass."""


class EvilDateTime(datetime):
    """Adversarial `datetime` subclass."""


class FlipTz(timezone.__base__):
    """Untrusted `tzinfo` whose `utcoffset()` flips from valid UTC on call 1
    to PG-fatal +22:00 on call 2 (testing single-evaluation normalization)."""

    def __init__(self):
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        if self.calls == 1:
            return timedelta(hours=2)
        return timedelta(hours=22)

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP"


class StatelessCrossTenantStr(str):
    """Underlying C buffer is `TENANT_B`, while `str(x)` returns `TENANT_A`."""

    def __new__(cls, wire_value: str, spoofed_value: str):
        obj = super().__new__(cls, wire_value)
        obj._spoofed = spoofed_value
        return obj

    def __str__(self):
        return self._spoofed


class StatefulCrossTenantStr(str):
    """First `str(x)` call returns `TENANT_A` (passing `assert_session_tenant`);
    subsequent `str(x)` calls return `TENANT_B`."""

    def __new__(cls, first: str, second: str):
        obj = super().__new__(cls, second)
        obj._first = first
        obj._second = second
        obj._calls = 0
        return obj

    def __str__(self):
        self._calls += 1
        return self._first if self._calls == 1 else self._second


class _ConnInfo:
    def __init__(self, status: TransactionStatus):
        self.transaction_status = status


class _TrackingCursor:
    def __init__(self, conn: "_TrackingConn"):
        self.conn = conn
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=()):
        q = " ".join(sql.split())
        ql = q.lower()
        # Simulate psycopg3 autocommit=False IDLE -> INTRANS transition when
        # a bare cursor executes SQL outside an explicit `conn.transaction()`.
        if (
            not self.conn.autocommit
            and self.conn.info.transaction_status == TransactionStatus.IDLE
            and not ql.startswith("set transaction")
        ):
            self.conn.info.transaction_status = TransactionStatus.INTRANS

        self.conn.executed.append((q, tuple(params) if isinstance(params, (list, tuple)) else params))
        self._rows = []
        self.rowcount = 0

        if ql.startswith("set transaction"):
            self.conn.read_only_tx_count += 1
            return

        if ql == "select spine.current_tenant()":
            val = uuid.UUID(self.conn.session_tenant) if self.conn.session_tenant else None
            self._rows = [(val,)]
            return

        if "pg_advisory_xact_lock" in ql or "pg_try_advisory_xact_lock" in ql:
            self.conn.lock_acquired = True
            self.conn.lock_events.append("lock")
            self._rows = [(True,)]
            return

        if ql.startswith("select count(*) from spine.reports"):
            self._rows = [(self.conn.landed_count,)]
            return

        if ql.startswith("select count(*) from spine.appeals"):
            self._rows = [(0,)]
            return

        if ql.startswith("select count(*) from (select 1 from spine.intake_overflow"):
            self._rows = [(self.conn.queued_count,)]
            return

        if ql.startswith("select overflow_id, payload, priority, enqueued_at from spine.intake_overflow"):
            self._rows = []
            return

        if ql.startswith("select overflow_id, payload from spine.intake_overflow"):
            self._rows = []
            return

        if ql.startswith("select distinct source_channel from spine.intake_overflow"):
            self._rows = []
            return

        if ql.startswith("select extract(epoch from now() - min(enqueued_at))"):
            self._rows = [(None,)]
            return

        if ql.startswith("delete from intake_meta.content_keys"):
            self.rowcount = 0
            return

        if ql.startswith("insert into intake_meta.content_keys"):
            self._rows = [(1,)]
            return

        if ql.startswith("insert into spine.cards"):
            self._rows = [(uuid.uuid4(),)]
            return

        if ql.startswith("insert into spine.reports"):
            rid = params[0] if params and params[0] is not None else uuid.uuid4()
            self._rows = [(rid, FIXED_T0)]
            return

        if ql.startswith("insert into spine.event_staging"):
            self.rowcount = 1
            return

        if ql.startswith("insert into spine.intake_overflow"):
            oid = params[0] if params and params[0] is not None else uuid.uuid4()
            self._rows = [(oid, FIXED_T0, None)]
            return

        if ql.startswith("update spine.staging_quarantine set reconciled_at"):
            self._rows = []
            return

        if ql.startswith("select reconciled_at, reconciled_by from spine.staging_quarantine"):
            self._rows = []
            return

        if "from spine.events e" in ql and "union all" in ql:
            self._rows = []
            return

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _TrackingConn:
    """Offline psycopg3-like connection tracking `transaction_status` and SQL."""

    def __init__(
        self,
        *,
        session_tenant: str | None = TENANT_A,
        autocommit: bool = False,
        initial_status: TransactionStatus = TransactionStatus.IDLE,
        landed_count: int = 0,
        queued_count: int = 0,
    ):
        self.session_tenant = session_tenant
        self.autocommit = autocommit
        self.info = _ConnInfo(initial_status)
        self.landed_count = landed_count
        self.queued_count = queued_count
        self.executed: list[tuple[str, object]] = []
        self.read_only_tx_count = 0
        self.tx_depth = 0
        self.lock_acquired = False
        self.lock_events: list[str] = []

    def cursor(self):
        return _TrackingCursor(self)

    @contextlib.contextmanager
    def transaction(self):
        started_outer = (
            not self.autocommit
            and self.tx_depth == 0
            and self.info.transaction_status == TransactionStatus.IDLE
        )
        if started_outer:
            self.info.transaction_status = TransactionStatus.INTRANS
        self.tx_depth += 1
        try:
            yield self
        finally:
            self.tx_depth -= 1
            if started_outer:
                self.info.transaction_status = TransactionStatus.IDLE


class Batch54AIssue3262SubclassAndThrottleTest(unittest.TestCase):
    """#3262 [P0]: exact str/dict/datetime/int checks + throttle-log & INTRANS hygiene."""

    def test_3262_benign_lower_str_refused_across_tripwire_intake_and_damper(self):
        evil_911 = BenignLowerStr("active shooter in cedar hall")
        evil_sms = BenignLowerStr("911")
        evil_es = BenignLowerStr("fuego en el pasillo")
        evil_cry = BenignLowerStr("AYUDA")
        evil_threat = BenignLowerStr("he killed me")
        evil_lep = BenignLowerStr("日本語の緊急報告です")
        falsy_911 = FalsyEmergencyStr("active shooter in cedar hall")
        evil_chan = BenignLowerStr("member_sms")

        for fn, arg in (
            (tripwire._fold, evil_911),
            (tripwire._fold_and_drop, evil_911),
            (tripwire._drop_format, evil_911),
            (tripwire._words, evil_sms),
            (tripwire.tripwire_hit, evil_911),
            (tripwire.spanish_entry_hit, evil_es),
            (tripwire.reserved_word_hit, evil_sms),
            (tripwire.spanish_cry_hit, evil_cry),
            (tripwire.threat_reasons, evil_threat),
            (damper._script_evidence, evil_lep),
            (damper._looks_lep_or_low_confidence, evil_lep),
            (damper.priority_of, evil_911),
            (damper.content_key, evil_911),
        ):
            with self.subTest(fn=fn.__name__):
                with self.assertRaises(ValueError):
                    fn(arg)

        with self.assertRaises(ValueError):
            intake.engages(evil_911, "member_web")
        with self.assertRaises(ValueError):
            intake.engages(falsy_911, "member_web")
        with self.assertRaises(ValueError):
            intake.engages("911", evil_chan)
        with self.assertRaises(ValueError):
            damper.priority_of("911", source_channel=evil_chan)

        # `_validate`, `submit_report`, and `intake_report` must all refuse str subclasses.
        with self.assertRaises(ValueError):
            damper._validate(
                source_channel="member_web",
                verification_tier="unverified",
                content_text=evil_911,
                provenance={"source": "member_web", "chain": "direct"},
            )
        conn = _TrackingConn(session_tenant=TENANT_A, autocommit=False)
        with self.assertRaises(ValueError):
            damper.submit_report(
                conn,
                tenant_id=TENANT_A,
                source_channel="member_web",
                reporter_ref="member-a@example.edu",
                verification_tier="unverified",
                content_text=evil_911,
                provenance={"source": "member_web", "chain": "direct"},
            )
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        with self.assertRaises(ValueError):
            intake.intake_report(
                conn,
                tenant_id=TENANT_A,
                source_channel="member_web",
                reporter_ref="member-a@example.edu",
                verification_tier="unverified",
                content_text=evil_911,
                provenance={"source": "member_web", "chain": "direct"},
                intake_priority="normal",
            )
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_3262_benign_dict_and_json_nul_surrogate_refused_in_provenance(self):
        evil_prov = BenignDict({"time": "2026-12-15T22:00:00+00:00"})
        bad_provs = (
            ("benign_dict_subclass", evil_prov),
            ("nested_str_subclass", {"source": BenignLowerStr("member_web"), "chain": "direct"}),
            ("nested_dict_subclass", {"source": "member_web", "chain": BenignDict({})}),
            ("nested_int_subclass", {"source": "member_web", "chain": "direct", "hops": EvilInt(1)}),
            ("nul_in_value", {"source": "member_web", "chain": "direct\x00"}),
            ("nul_in_key", {"source": "member_web", "chain": "direct", "bad\x00": "v"}),
            ("lone_surrogate", {"source": "member_web", "chain": "direct\ud800"}),
            ("nan_float", {"source": "member_web", "chain": "direct", "score": float("nan")}),
        )
        conn = _TrackingConn(session_tenant=TENANT_A, autocommit=False)
        for label, prov in bad_provs:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    damper._validate(
                        source_channel="member_web",
                        verification_tier="unverified",
                        content_text="Routine fictional report.",
                        provenance=prov,
                    )
                with self.assertRaises(ValueError):
                    intake.intake_report(
                        conn,
                        tenant_id=TENANT_A,
                        source_channel="member_web",
                        reporter_ref="member-a@example.edu",
                        verification_tier="unverified",
                        content_text="Routine fictional report.",
                        provenance=prov,
                        intake_priority="normal",
                    )
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # NUL and lone surrogates in content_text / reporter_ref refused cleanly.
        for bad_text in ("hello\x00world", "hello\ud800world"):
            with self.subTest(bad_text=repr(bad_text)):
                with self.assertRaises(ValueError):
                    damper._validate(
                        source_channel="member_web",
                        verification_tier="unverified",
                        content_text=bad_text,
                        provenance={"source": "member_web", "chain": "direct"},
                    )
                with self.assertRaises(ValueError):
                    intake.intake_report(
                        conn,
                        tenant_id=TENANT_A,
                        source_channel="member_web",
                        reporter_ref=bad_text,
                        verification_tier="unverified",
                        content_text="Routine fictional report.",
                        provenance={"source": "member_web", "chain": "direct"},
                        intake_priority="normal",
                    )
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_3262_p1_oversized_int_and_shared_dag_refused_in_provenance(self):
        conn = _TrackingConn(session_tenant=TENANT_A, autocommit=False)
        # P1-1: oversized integers (>4300 decimal digits) refused before SQL/lock.
        for label, big_int in (
            ("pos_5000_digits", 10**5000),
            ("neg_5000_digits", -(10**5000)),
            ("pos_4301_digits", 10**4300),
            ("neg_4301_digits", -(10**4300)),
        ):
            prov = {"source": "member_web", "chain": "direct", "big": big_int}
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    damper._validate(
                        source_channel="member_web",
                        verification_tier="unverified",
                        content_text="Routine fictional report.",
                        provenance=prov,
                    )
                with self.assertRaises(ValueError):
                    damper.submit_report(
                        conn,
                        tenant_id=TENANT_A,
                        source_channel="member_web",
                        reporter_ref="member-a@example.edu",
                        verification_tier="unverified",
                        content_text="Routine fictional report.",
                        provenance=prov,
                    )
                self.assertFalse(conn.lock_acquired)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
                with self.assertRaises(ValueError):
                    intake.intake_report(
                        conn,
                        tenant_id=TENANT_A,
                        source_channel="member_web",
                        reporter_ref="member-a@example.edu",
                        verification_tier="unverified",
                        content_text="Routine fictional report.",
                        provenance=prov,
                        intake_priority="normal",
                    )
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # Boundary: exact 4300-digit int (10**4300 - 1) is permitted.
        max_ok = 10**4300 - 1
        damper._validate(
            source_channel="member_web",
            verification_tier="unverified",
            content_text="Routine fictional report.",
            provenance={"source": "member_web", "chain": "direct", "ok": max_ok, "neg_ok": -max_ok},
        )

        # P1-2: 20-deep shared binary DAG (2**20 = 1,048,576 nodes at depth 20 <= 32)
        # must fail fast with ValueError via the materialized node budget.
        dag: list = ["leaf"]
        for _ in range(20):
            dag = [dag, dag]
        dag_prov = {"source": "member_web", "chain": dag}
        # This thread's CPU time: the call only computes, and a busy machine does not spend it.
        t0 = time.thread_time()
        with self.assertRaises(ValueError):
            damper._validate(
                source_channel="member_web",
                verification_tier="unverified",
                content_text="Routine fictional report.",
                provenance=dag_prov,
            )
        elapsed = time.thread_time() - t0
        self.assertLess(elapsed, 0.5, f"shared DAG validation took {elapsed:.3f}s")
        with self.assertRaises(ValueError):
            intake.intake_report(
                conn,
                tenant_id=TENANT_A,
                source_channel="member_web",
                reporter_ref="member-a@example.edu",
                verification_tier="unverified",
                content_text="Routine fictional report.",
                provenance=dag_prov,
                intake_priority="normal",
            )
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # R1 P2-1: cumulative serialized char/digit budget must reject
        # `[10**4300 - 1] * 9990` (43 MB) fast BEFORE json.dumps().
        huge_int_list = [10**4300 - 1] * 9990
        huge_prov = {"source": "member_web", "chain": huge_int_list}
        t0 = time.thread_time()
        with self.assertRaises(ValueError):
            damper._validate(
                source_channel="member_web",
                verification_tier="unverified",
                content_text="Routine fictional report.",
                provenance=huge_prov,
            )
        elapsed_huge = time.thread_time() - t0
        self.assertLess(
            elapsed_huge,
            0.05,
            f"cumulative int payload validation took {elapsed_huge:.3f}s",
        )
        with self.assertRaises(ValueError):
            damper.submit_report(
                conn,
                tenant_id=TENANT_A,
                source_channel="member_web",
                reporter_ref="member-a@example.edu",
                verification_tier="unverified",
                content_text="Routine fictional report.",
                provenance=huge_prov,
            )
        self.assertFalse(conn.lock_acquired)
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # Shared large string amplification (`["x" * 20_000] * 100` = 2 MiB) also refused fast.
        huge_str_prov = {"source": "member_web", "chain": ["x" * 20_000] * 100}
        with self.assertRaises(ValueError):
            damper._validate(
                source_channel="member_web",
                verification_tier="unverified",
                content_text="Routine fictional report.",
                provenance=huge_str_prov,
            )

    def test_3262_r1_p2_readmit_quarantined_refuses_c0_bidi_and_line_sep_in_reason_and_operator(self):
        # R1 P2-2: C0 controls (\n, \r, \t, \x1b), line/paragraph separators
        # (U+2028, U+2029), and 0109 bidi controls (U+202E, U+2066) must raise
        # deterministic ValueError before SQL CAS (never SQL CheckViolation or
        # LookupError leak).
        forbidden_samples = (
            ("newline", "fictional\nreason"),
            ("cr", "fictional\rreason"),
            ("tab", "fictional\treason"),
            ("ansi_esc", "fictional\x1breason"),
            ("line_sep", "fictional\u2028reason"),
            ("para_sep", "fictional\u2029reason"),
            ("bidi_rlo", "fictional\u202ereason"),
            ("bidi_lri", "fictional\u2066reason"),
        )
        for label, bad_line in forbidden_samples:
            with self.subTest(field="reason", case=label):
                conn = _TrackingConn(session_tenant=TENANT_A, autocommit=True)
                with self.assertRaises(ValueError):
                    damper.readmit_quarantined(
                        conn,
                        tenant_id=TENANT_A,
                        quarantine_id=QID_1,
                        operator_ref="op-a@example.edu",
                        reason=bad_line,
                    )
                # Only `SELECT spine.current_tenant()` should have run (never CAS UPDATE).
                self.assertEqual(len(conn.executed), 1)
            with self.subTest(field="operator_ref", case=label):
                conn = _TrackingConn(session_tenant=TENANT_A, autocommit=True)
                with self.assertRaises(ValueError):
                    damper.readmit_quarantined(
                        conn,
                        tenant_id=TENANT_A,
                        quarantine_id=QID_1,
                        operator_ref=bad_line,
                        reason="fictional valid reason",
                    )
                self.assertEqual(len(conn.executed), 1)

    def test_3262_p2_nul_and_surrogates_refused_in_channels_and_content_key(self):
        conn = _TrackingConn(session_tenant=TENANT_A, autocommit=False)
        for bad_ch in ("member_web\x00", "member_web\ud800", "\udfff"):
            with self.subTest(bad_channel=repr(bad_ch)):
                for fn_name, call in (
                    ("window_counts", lambda: damper.window_counts(
                        conn, tenant_id=TENANT_A, source_channel=bad_ch)),
                    ("headroom", lambda: damper.headroom(
                        conn, tenant_id=TENANT_A, source_channel=bad_ch)),
                    ("record_content_key", lambda: damper.record_content_key(
                        conn, tenant_id=TENANT_A, source_channel=bad_ch, key=b"\x01" * 32)),
                    ("drain_overflow", lambda: damper.drain_overflow(
                        conn, tenant_id=TENANT_A, source_channel=bad_ch, limit=1)),
                    ("worker._still_queued", lambda: worker._still_queued(
                        conn, tenant_id=TENANT_A, channel=bad_ch)),
                ):
                    with self.subTest(fn=fn_name):
                        with self.assertRaises(ValueError):
                            call()
                        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # content_key() must raise typed ValueError (never raw UnicodeEncodeError) on surrogates.
        for bad_surr in ("hello\ud800world", "\udfff", "a\udc00b"):
            with self.subTest(surrogate=repr(bad_surr)):
                with self.assertRaises(ValueError) as caught:
                    damper.content_key(bad_surr)
                self.assertNotIsInstance(caught.exception, UnicodeEncodeError)

    def test_3262_throttle_payload_iso_timestamp_offsets_subclasses_and_urn_uuid(self):
        # PG-fatal TZ offsets +-16:00..23:59 must be rejected for both str & datetime.
        bad_ts = (
            "2026-12-15T12:00:00+16:00",
            "2026-12-15T12:00:00-16:00",
            "2026-12-15T12:00:00+23:59",
            "2026-12-15T12:00:00-23:59",
            datetime(2026, 12, 15, 12, 0, tzinfo=timezone(timedelta(hours=16))),
            datetime(2026, 12, 15, 12, 0, tzinfo=timezone(timedelta(hours=-23, minutes=-59))),
            datetime(9999, 12, 31, 23, 0, tzinfo=timezone(timedelta(hours=-2))),
            datetime(1, 1, 1, 0, 30, tzinfo=timezone(timedelta(hours=2))),
            BenignLowerStr("2026-12-15T12:00:00+00:00"),
            EvilDateTime(2026, 12, 15, 12, 0, tzinfo=timezone.utc),
        )
        for bad in bad_ts:
            with self.subTest(bad_ts=repr(bad)):
                with self.assertRaises(ValueError):
                    damper._iso_timestamp(bad, field="throttled_at")

        # Exact PG boundaries +15:59 and -15:59 are accepted and normalized to plain UTC.
        self.assertEqual(
            damper._iso_timestamp("2026-12-15T12:00:00+15:59", field="throttled_at"),
            "2026-12-14T20:01:00+00:00",
        )
        self.assertEqual(
            damper._iso_timestamp("2026-12-15T12:00:00-15:59", field="throttled_at"),
            "2026-12-16T03:59:00+00:00",
        )

        # Untrusted flipping tzinfo is evaluated ONCE and never re-invoked by .isoformat().
        flip_tz = FlipTz()
        dt_flip = datetime(2026, 12, 15, 12, 0, tzinfo=flip_tz)
        out_iso = damper._iso_timestamp(dt_flip, field="throttled_at")
        self.assertEqual(out_iso, "2026-12-15T10:00:00+00:00")
        self.assertEqual(flip_tz.calls, 1)

        # Single-evaluation UTC normalization through submit_report -> intake_report too.
        flip_tz2 = FlipTz()
        dt_flip2 = datetime(2026, 12, 15, 12, 0, tzinfo=flip_tz2)
        conn_ts = _TrackingConn(session_tenant=TENANT_A, autocommit=False)
        with mock.patch("packages.spine.intake.intake.ensure_envelope", return_value=("dek-1", b"\x00" * 32)):
            with mock.patch("packages.spine.retention.attach_report_clock"):
                out_ts = damper.submit_report(
                    conn_ts,
                    tenant_id=TENANT_A,
                    source_channel="member_web",
                    reporter_ref="member@example.edu",
                    verification_tier="authenticated_member",
                    content_text="Routine fictional lamp report.",
                    provenance={"source": "member_web", "chain": "direct"},
                    occurred_at=dt_flip2,
                )
        self.assertEqual(out_ts["disposition"], "admitted")
        self.assertEqual(flip_tz2.calls, 1)
        self.assertEqual(conn_ts.info.transaction_status, TransactionStatus.IDLE)

        # `_build_throttle_payload` rejects str/int subclasses & urn:uuid overflow_id.
        base = dict(
            cause="channel_cap",
            channel="member_web",
            priority_lane="normal",
            deferred=False,
            deferral_seconds=0,
            window_seconds=60,
            overflow_id=OID_1,
            not_before=None,
            throttled_at=FIXED_T0,
        )
        for label, override in (
            ("cause_subclass", {"cause": BenignLowerStr("channel_cap")}),
            ("channel_subclass", {"channel": BenignLowerStr("member_web")}),
            ("priority_subclass", {"priority_lane": BenignLowerStr("normal")}),
            ("deferral_int_subclass", {"deferral_seconds": EvilInt(0)}),
            ("window_int_subclass", {"window_seconds": EvilInt(60)}),
            ("urn_uuid_overflow_id", {"overflow_id": f"urn:uuid:{OID_1}"}),
            ("str_subclass_overflow_id", {"overflow_id": BenignLowerStr(OID_1)}),
        ):
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    damper._build_throttle_payload(**{**base, **override})

    def test_3262_read_throttle_log_rejects_int_subclass_and_keeps_idle_clean(self):
        conn = _TrackingConn(session_tenant=TENANT_A, autocommit=False)
        with self.assertRaises(ValueError):
            damper.read_throttle_log(conn, tenant_id=TENANT_A, limit=EvilInt(10))
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        res = damper.read_throttle_log(conn, tenant_id=TENANT_A, limit=10)
        self.assertEqual(res, [])
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        self.assertGreaterEqual(conn.read_only_tx_count, 1)


class Batch54AIssue3263TenancyAndCanonicalUuidTest(unittest.TestCase):
    """#3263 [P0]: CrossTenantStr bypasses, 10 urn:uuid: crashes, 4 pre-tenancy inversions."""

    def test_3263_cross_tenant_str_rejected_before_any_sql(self):
        stateless = StatelessCrossTenantStr(TENANT_B, TENANT_A)
        stateful = StatefulCrossTenantStr(TENANT_A, TENANT_B)

        for label, bad_tid in (("stateless", stateless), ("stateful", stateful)):
            for fn_name, call in (
                ("readmit_quarantined", lambda c, t: damper.readmit_quarantined(
                    c, tenant_id=t, quarantine_id=QID_1,
                    operator_ref="op@example.edu", reason="fictional audit")),
                ("intake_report", lambda c, t: intake.intake_report(
                    c, tenant_id=t, source_channel="member_web",
                    reporter_ref="member@example.edu", verification_tier="unverified",
                    content_text="Fictional report.", provenance={"source": "member_web", "chain": "direct"},
                    intake_priority="normal")),
                ("submit_report", lambda c, t: damper.submit_report(
                    c, tenant_id=t, source_channel="member_web",
                    reporter_ref="member@example.edu", verification_tier="unverified",
                    content_text="Fictional report.", provenance={"source": "member_web", "chain": "direct"})),
                ("read_throttle_log", lambda c, t: damper.read_throttle_log(
                    c, tenant_id=t, limit=10)),
            ):
                with self.subTest(kind=label, fn=fn_name):
                    conn = _TrackingConn(session_tenant=TENANT_A, autocommit=True)
                    with self.assertRaises(ValueError):
                        call(conn, bad_tid)
                    self.assertEqual(conn.executed, [], f"{fn_name} executed SQL on {label} CrossTenantStr")

    def test_3263_all_10_urn_uuid_tenant_id_surfaces_refuse_before_sql(self):
        urn_tid = f"urn:uuid:{TENANT_A}"
        calls = (
            ("readmit_quarantined", lambda c: damper.readmit_quarantined(
                c, tenant_id=urn_tid, quarantine_id=QID_1,
                operator_ref="op@example.edu", reason="fictional audit")),
            ("intake_report", lambda c: intake.intake_report(
                c, tenant_id=urn_tid, source_channel="member_web",
                reporter_ref="member@example.edu", verification_tier="unverified",
                content_text="Fictional report.", provenance={"source": "member_web", "chain": "direct"},
                intake_priority="normal")),
            ("window_counts", lambda c: damper.window_counts(
                c, tenant_id=urn_tid, source_channel="member_web")),
            ("headroom", lambda c: damper.headroom(
                c, tenant_id=urn_tid, source_channel="member_web")),
            ("record_content_key", lambda c: damper.record_content_key(
                c, tenant_id=urn_tid, source_channel="member_web", key=b"\x01" * 32)),
            ("drain_overflow", lambda c: damper.drain_overflow(
                c, tenant_id=urn_tid, source_channel="member_web", limit=1)),
            ("sweep_expired_keys", lambda c: damper.sweep_expired_keys(
                c, tenant_id=urn_tid)),
            ("sweep_unchanneled", lambda c: damper.sweep_unchanneled(
                c, tenant_id=urn_tid, limit=1)),
            ("overflow_age_seconds", lambda c: damper.overflow_age_seconds(
                c, tenant_id=urn_tid)),
            ("worker.drain_tick", lambda c: worker.drain_tick(
                c, tenant_id=urn_tid)),
        )
        for name, call in calls:
            with self.subTest(fn=name):
                conn = _TrackingConn(session_tenant=TENANT_A, autocommit=True)
                with self.assertRaises(ValueError):
                    call(conn)
                self.assertEqual(conn.executed, [], f"{name} reached SQL with urn:uuid:")

    def test_3263_all_4_pre_tenancy_validation_inversions_cured_without_intrans_leak(self):
        # With app.tenant_id unset (None) or mismatched (TENANT_B), tenancy MUST
        # fail BEFORE secondary input validation errors, leaving IDLE clean.
        for bad_session, expected_phrase in (
            (None, "app.tenant_id"),
            (TENANT_B, "session's tenant"),
        ):
            # 1. read_throttle_log with invalid limit=0
            conn = _TrackingConn(session_tenant=bad_session, autocommit=False)
            with self.assertRaises(ValueError) as err:
                damper.read_throttle_log(conn, tenant_id=TENANT_A, limit=0)
            self.assertIn(expected_phrase, str(err.exception))
            self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

            # 2. submit_report with invalid source_channel
            conn = _TrackingConn(session_tenant=bad_session, autocommit=False)
            with self.assertRaises(ValueError) as err:
                damper.submit_report(
                    conn,
                    tenant_id=TENANT_A,
                    source_channel="not_a_channel",
                    reporter_ref="member@example.edu",
                    verification_tier="unverified",
                    content_text="",
                    provenance={},
                )
            self.assertIn(expected_phrase, str(err.exception))
            self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

            # 3. readmit_quarantined with invalid operator_ref/reason (autocommit=True)
            conn = _TrackingConn(session_tenant=bad_session, autocommit=True)
            with self.assertRaises(ValueError) as err:
                damper.readmit_quarantined(
                    conn,
                    tenant_id=TENANT_A,
                    quarantine_id="not-a-uuid",
                    operator_ref="",
                    reason="",
                )
            self.assertIn(expected_phrase, str(err.exception))

            # 4. intake_report with invalid intake_priority
            conn = _TrackingConn(session_tenant=bad_session, autocommit=False)
            with self.assertRaises(ValueError) as err:
                intake.intake_report(
                    conn,
                    tenant_id=TENANT_A,
                    source_channel="not_a_channel",
                    reporter_ref="member@example.edu",
                    verification_tier="not_a_tier",
                    content_text="Fictional report.",
                    provenance={},
                    intake_priority="not_a_priority",
                )
            self.assertIn(expected_phrase, str(err.exception))
            self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_3263_all_readers_and_writers_leave_autocommit_false_idle_clean(self):
        calls = (
            ("window_counts", lambda c: damper.window_counts(c, tenant_id=TENANT_A, source_channel="member_web")),
            ("headroom", lambda c: damper.headroom(c, tenant_id=TENANT_A, source_channel="member_web")),
            ("overflow_age_seconds", lambda c: damper.overflow_age_seconds(c, tenant_id=TENANT_A)),
            ("read_throttle_log", lambda c: damper.read_throttle_log(c, tenant_id=TENANT_A, limit=10)),
            ("record_content_key", lambda c: damper.record_content_key(c, tenant_id=TENANT_A, source_channel="member_web", key=b"\x02" * 32)),
            ("drain_overflow", lambda c: damper.drain_overflow(c, tenant_id=TENANT_A, source_channel="member_web", limit=1)),
            ("sweep_expired_keys", lambda c: damper.sweep_expired_keys(c, tenant_id=TENANT_A)),
            ("sweep_unchanneled", lambda c: damper.sweep_unchanneled(c, tenant_id=TENANT_A, limit=1)),
            ("worker.drain_tick", lambda c: worker.drain_tick(c, tenant_id=TENANT_A)),
        )
        for name, call in calls:
            with self.subTest(fn=name, mode="ok"):
                conn = _TrackingConn(session_tenant=TENANT_A, autocommit=False)
                call(conn)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
            with self.subTest(fn=name, mode="mismatch"):
                conn = _TrackingConn(session_tenant=TENANT_B, autocommit=False)
                with self.assertRaises(ValueError):
                    call(conn)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)


class Batch54AIssue3264ReDoSAndPreLockContentKeyTest(unittest.TestCase):
    """#3264 [P0]: O(N) content_key() + pre-lock computation in submit_report()."""

    def test_3264_content_key_is_linear_on_20k_ascii_and_u2057_u2a0c_payloads(self):
        # 20,000 ASCII hyphens AND 20,000 4x NFKC-expanding U+2057 / U+2A0C
        # (expands to 80,000 non-word chars between word chars): previously ~21.3s!
        payloads = (
            ("20k_ascii_hyphen", "a" + "-" * 19_998 + "a"),
            ("20k_u2057_quad_prime", "a" + "\u2057" * 19_998 + "a"),
            ("20k_u2a0c_quad_integral", "a" + "\u2a0c" * 19_998 + "a"),
            ("20k_leading_trailing_u2057", "\u2057" * 9_999 + "fire" + "\u2057" * 9_999),
        )
        for label, body in payloads:
            with self.subTest(case=label):
                t0 = time.thread_time()
                digest = damper.content_key(body)
                elapsed = time.thread_time() - t0
                self.assertEqual(len(digest), 32)
                self.assertLess(
                    elapsed,
                    0.5,
                    f"content_key({label}) took {elapsed:.3f}s — quadratic ReDoS still present!",
                )

    def test_3264_trim_matches_punct_edge_semantics_on_unicode_boundaries(self):
        # All-punctuation falls back to non-empty normalized/raw text; leading/
        # trailing punctuation trims while internal punctuation and `_` survive.
        self.assertEqual(damper.content_key("!!!hello-world!!!"), damper.content_key("hello-world"))
        self.assertEqual(damper.content_key("___hello___"), damper.content_key("___hello___"))
        self.assertNotEqual(damper.content_key("___hello___"), damper.content_key("hello"))
        self.assertNotEqual(damper.content_key("!!!"), damper.content_key("???"))

    def test_3264_submit_report_precomputes_content_key_before_advisory_lock(self):
        conn = _TrackingConn(session_tenant=TENANT_A, autocommit=False)
        order: list[str] = []
        real_content_key = damper.content_key

        def spy_content_key(text: str) -> bytes:
            order.append("content_key_before_lock" if not conn.lock_acquired else "content_key_after_lock")
            return real_content_key(text)

        with mock.patch.object(damper, "content_key", side_effect=spy_content_key):
            with mock.patch("packages.spine.intake.intake.ensure_envelope", return_value=("dek-1", b"\x00" * 32)):
                with mock.patch("packages.spine.retention.attach_report_clock"):
                    out = damper.submit_report(
                        conn,
                        tenant_id=TENANT_A,
                        source_channel="member_web",
                        reporter_ref="member@example.edu",
                        verification_tier="unverified",
                        content_text="Routine fictional hallway lamp report.",
                        provenance={"source": "member_web", "chain": "direct"},
                    )
        self.assertEqual(out["disposition"], "admitted")
        self.assertEqual(order, ["content_key_before_lock"])
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)


class Batch54AIssue3265StretchedTripwireRecallTest(unittest.TestCase):
    """#3265 [P1]: single/curly-quoted doubles, >3-run doubles, mid/leading threats."""

    def test_3265_all_15_single_and_curly_quoted_stretched_doubles_hit(self):
        cases = (
            "'killll myself'",
            "'shooooting in the hall'",
            "'bleeeding'",
            "'trappped'",
            "'colllapsed'",
            "'druggged'",
            "'pinnned me down'",
            "'asssaulted me'",
            "'cuttting myself'",
            "'roooofie'",
            "'draggging her away'",
            "'killlling myself'",
            "\u2019bleeeding\u2019",
            "\u2019killll myself\u2019",
            "\u2019trappped\u2019",
            # Quoted contraction with inner apostrophe
            "'I can'ttt breathe'",
            # R1 P1-1: unspaced-quote stretched double-letter emergencies (7/7)
            "he said'bleeeding'",
            "she yelled'killll myself'",
            "it's'colllapsed'",
            "he's'druggged'",
            "a'shooooting in the hall'",
            "student's'trappped'",
            "don't'roooofie'",
        )
        for body in cases:
            with self.subTest(body=body):
                self.assertTrue(tripwire.tripwire_hit(body), f"dropped {body!r}")
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "tripwire_lexicon",
                )

    def test_3265_all_13_gt3_run_stretched_double_emergencies_hit(self):
        cases = (
            ("active shhhhoooootttteeeerrrr", False),
            ("heeeaaarrrttt aaattttttaaaccckkk", False),
            ("kkkiiilllllliiinnnggg myself", False),
            ("bbllleeeeeedddiiinnnggg", False),
            ("bbbllleeeeeedddiiinnnggg", False),
            ("no rrreeeaaacccccciiiooonnnaaa", True),
            ("tttrrraaappppppeeeddd in the stairwell", False),
            ("cccooollllllaaapppssseeeeddd on the floor", False),
            ("dddrrruuuggggggeeeddd at the party", False),
            ("aaassssssaaauuulllttteeeddd me in cedar hall", False),
            ("cccuuuttttttiinnnggg myself", False),
            ("rrroooooofffiiieeesss in the drink", False),
            ("dddrraaggggggiiinnnggg her away", False),
            ("pppiiinnnnnneeddd me down", False),
        )
        for body, is_es in cases:
            with self.subTest(body=body):
                self.assertTrue(tripwire.tripwire_hit(body), f"dropped >3-run {body!r}")
                self.assertIs(tripwire.spanish_entry_hit(body), is_es)
                self.assertEqual(
                    damper.priority_of(body, source_channel="member_web"),
                    "tripwire_lexicon",
                )

    def test_3265_all_22_mid_and_leading_stretched_threat_and_es_imperatives_hit(self):
        cases = (
            ("he kiiilled me", False),
            ("he kkkiiillllled me", False),
            ("he staaabbed me", False),
            ("he stabbbed me", False),
            ("he shoooot me", False),
            ("he choookkked me", False),
            ("he strannngled me", False),
            ("he atttacked me", False),
            ("he asssaulted me", False),
            ("he punccched me", False),
            ("he slappped me", False),
            ("he draggged me", False),
            ("i was staaabbed in cedar hall", False),
            ("i was kiiilled? no he hiittt me", False),
            ("me va a maaatar", True),
            ("me va amaaatar", True),
            ("maaatame", True),
            ("maaatate", True),
            ("ahooorcame", True),
            ("ahooorcate", True),
            ("haaazme dano", True),
            ("daaame una paliza", True),
            ("agarrandoooseme del cuello", True),
            ("agaaarrrandoooseme del cuello", True),
            ("golpeeeame", True),
            ("maaatennnme", True),
            ("fuiii golpeada", True),
        )
        for body, is_es in cases:
            with self.subTest(body=body):
                self.assertTrue(tripwire.tripwire_hit(body), f"dropped threat {body!r}")
                self.assertTrue(bool(tripwire.threat_reasons(body)), f"no threat_reasons for {body!r}")
                self.assertIs(tripwire.spanish_entry_hit(body), is_es)

    def test_3265_benign_precision_and_e1_and_exclusions_preserved(self):
        benign = (
            "This printer in the cedar lab is killing me",
            "This printer in the cedar lab is kiiilling me",
            "He rapped for us at the student union",
            "I was rapped on the shoulder by my friend",
            "Please do not viiiolate the parking rule",
            "The disppparate schedules are confusing",
            "I smell gass in the lab",
            "My classs starts at nine in Cedar Hall",
            "I was going to threatennn a formal complaint",
        )
        for body in benign:
            with self.subTest(body=body):
                self.assertFalse(tripwire.tripwire_hit(body), f"false positive on {body!r}")

    def test_3265_threat_double_indexes_immutable_and_route_census_clean_after_warm(self):
        """Precomputed double-letter tables are immutable MappingProxyType
        globals (zero lru_cache wrapper), so warming tripwire never triggers
        test_accessibility_route_census false positives on intake routes."""
        from types import MappingProxyType
        self.assertIs(type(tripwire._THREAT_DOUBLE_BY_SKELETON), MappingProxyType)
        self.assertIs(type(tripwire._THREAT_DOUBLE_ES_PREFIX_BY_P2), MappingProxyType)
        with self.assertRaises(TypeError):
            tripwire._THREAT_DOUBLE_BY_SKELETON["x"] = "y"
        with self.assertRaises(TypeError):
            tripwire._THREAT_DOUBLE_ES_PREFIX_BY_P2["xx"] = ()
        self.assertIn("killed", tripwire._stretched("kkkiiillllled"))


if __name__ == "__main__":
    unittest.main()
