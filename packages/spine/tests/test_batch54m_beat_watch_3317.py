"""Regression tests for #3317: beat_watch exact-type validation and probe/dispatch hardening.

Verifies fail-closed cures for:
1. Cross-tenant read & libpq startup `options` injection via `str`/`UUID` subclasses
   in `Config.tenant_id`, `Config` / `Policy` subclasses or post-init mutations, and `dsn`.
2. `Policy` numeric subclass smuggling (`FlipFloat` / `int` / `bool` subclasses & overflow)
   in `Policy.__post_init__` and `probe()`.
3. `dispatch_pending()` `EvilOutcomeStr` allowlist bypass, TOCTOU properties, and
   forged `reason` / `receipt` values persisted into the SQLite event journal.
4. Exact `type(...) is str` enforcement across `label()`, `socket_path`, `mode`,
   `expected_since`, `state_dir`, and `Path` subclasses.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock
from uuid import UUID

from packages.spine.operations import alert_port
from packages.spine.operations import beat_watch as bw

TENANT_A = '00000000-0000-4000-8000-000000003317'
TENANT_B = '00000000-0000-4000-8000-000000003318'
UNAVAILABLE_LOCAL_DSN = 'postgresql://postgres:test@127.0.0.1:1/postgres'


class _SubStr(str):
    """Plain str subclass that compares equal to str."""


class _CrossTenantOptionsStr(str):
    """Hostile str subclass whose __format__ injects libpq startup options
    while carrying victim TENANT_B in its underlying C string buffer."""

    def __new__(cls, c_buffer_tenant: str, injected_tenant: str):
        obj = super().__new__(cls, c_buffer_tenant)
        obj._injected_tenant = injected_tenant
        return obj

    def __format__(self, spec: str) -> str:
        return (
            f'{self._injected_tenant} '
            '-c default_transaction_read_only=off '
            '-c statement_timeout=0'
        )


class _SubUUID(UUID):
    """UUID subclass."""


class _SubInt(int):
    """int subclass."""


class _SubFloat(float):
    """float subclass."""


class _FlipFloat(float):
    """Hostile float subclass: positive finite during validation, 0.0 on * 1000."""

    def __mul__(self, other):
        return 0.0

    def __rmul__(self, other):
        return 0.0


class _EvilOutcomeStr(str):
    """Hostile str subclass: compares equal to 'accepted' while storing forged text."""

    def __eq__(self, other):
        if other == 'accepted':
            return True
        return super().__eq__(other)

    def __hash__(self):
        return hash('accepted')


class _EvilModeStr(str):
    """Hostile str subclass: compares equal to 'observation_only'."""

    def __eq__(self, other):
        if other == 'observation_only':
            return True
        return super().__eq__(other)

    def __hash__(self):
        return hash('observation_only')


class _SubDict(dict):
    """dict subclass."""


class _SubPath(type(Path())):
    """Path subclass."""


class _PlainSubPolicy(bw.Policy):
    """Policy subclass inheriting __post_init__."""


class _SubPolicy(bw.Policy):
    """Policy subclass overriding __post_init__ to smuggle past construction."""

    def __post_init__(self):
        pass


class _SubConfig(bw.Config):
    """Config subclass overriding __post_init__ to smuggle past construction."""

    def __post_init__(self):
        pass


def _raw_policy(**overrides) -> dict:
    base = dict(
        policy_id='fictional-3317-v1',
        poll_seconds=0.05,
        stale_seconds=5.0,
        corroboration_seconds=1.0,
        startup_grace_seconds=5.0,
        clock_tolerance_seconds=0.5,
        connect_timeout_seconds=1,
        statement_timeout_seconds=1.0,
        io_timeout_seconds=1.0,
        retry_seconds=1.0,
        max_attempts=3,
        alert_unavailable=True,
    )
    base.update(overrides)
    return base


def _raw_config(default_state_dir: Path, *, mode: str = 'observation_only', **overrides) -> dict:
    base = dict(
        observer_id='fictional-observer-3317',
        tenant_id=TENANT_A,
        configured_generation='fictional-gen-3317',
        enabled=True,
        expected_since='2026-01-01T00:00:00+00:00',
        mode=mode,
        state_dir=str(default_state_dir),
        policy=bw.Policy(**_raw_policy()),
    )
    if mode == 'fictional_local':
        base['receiver_id'] = 'fictional-receiver-3317'
        base['socket_path'] = str(default_state_dir / 'r.sock')
    base.update(overrides)
    return base


def _make_config(default_state_dir: Path, *, mode: str = 'observation_only', **overrides) -> bw.Config:
    return bw.Config(**_raw_config(default_state_dir, mode=mode, **overrides))


def _valid_receipt(payload: dict, receiver_id: str) -> dict:
    return dict(
        boundary=alert_port.BOUNDARY,
        receiver_id=receiver_id,
        message_id=payload['message_id'],
        episode_id=payload['episode_id'],
        payload_sha256=alert_port.payload_digest(payload),
        receipt_id='rcpt-3317-valid',
    )


class BeatWatch3317Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='bw3317-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.state_dir = self.root / 'state'
        self.state_dir.mkdir()

    def test_config_rejects_tenant_id_subclasses_urn_uuid_and_non_canonical_forms(self):
        evil_options = _CrossTenantOptionsStr(TENANT_B, TENANT_A)
        bad_tenants = (
            evil_options,
            _SubStr(TENANT_A),
            UUID(TENANT_A),
            _SubUUID(TENANT_A),
            f'urn:uuid:{TENANT_A}',
            TENANT_A.upper().replace('3', 'a').upper(),
            '00000000000040008000000000003317',
            '{' + TENANT_A + '}',
            f' {TENANT_A}',
            f'{TENANT_A}\n',
            f'{TENANT_A}\x00',
            None,
            12345,
        )
        for bad in bad_tenants:
            with self.subTest(tenant_id=repr(bad), tenant_type=type(bad).__name__):
                with self.assertRaises(bw.Refusal) as ctx:
                    _make_config(self.state_dir, tenant_id=bad)
                self.assertEqual(ctx.exception.reason, 'invalid_source_context')
                self.assertEqual(ctx.exception.code, 2)

    def test_probe_refuses_mutated_forged_config_policy_tenant_and_dsn_before_connect(self):
        valid_cfg = _make_config(self.state_dir)

        # 1. Post-init mutated tenant_id (CrossTenantOptionsStr, _SubStr, UUID, urn:uuid:, bad text)
        for bad_tenant in (
            _CrossTenantOptionsStr(TENANT_B, TENANT_A),
            _SubStr(TENANT_A),
            UUID(TENANT_A),
            f'urn:uuid:{TENANT_A}',
            '00000000-0000-4000-8000-00000000331A',
            'not-a-uuid',
        ):
            cfg = _make_config(self.state_dir)
            object.__setattr__(cfg, 'tenant_id', bad_tenant)
            with self.subTest(mutated_tenant=repr(bad_tenant), kind=type(bad_tenant).__name__):
                with mock.patch.object(
                    bw.ReadDeadlineConnection,
                    'connect',
                    side_effect=AssertionError('connect must not be called'),
                ) as connect_spy:
                    with self.assertRaises(bw.Refusal) as ctx:
                        bw.probe(cfg, UNAVAILABLE_LOCAL_DSN)
                self.assertEqual(ctx.exception.reason, 'invalid_source_context')
                connect_spy.assert_not_called()

        # 2. Config subclass, SimpleNamespace, or forged object.__new__(Config)
        sub_cfg = _SubConfig(**_raw_config(self.state_dir))
        forged_cfg = object.__new__(bw.Config)
        for bad_cfg, expected_reason in (
            (sub_cfg, 'configuration_missing_or_invalid'),
            (SimpleNamespace(tenant_id=TENANT_A, policy=valid_cfg.policy), 'configuration_missing_or_invalid'),
            (forged_cfg, 'invalid_source_context'),
        ):
            with self.subTest(bad_cfg=type(bad_cfg).__name__):
                with mock.patch.object(
                    bw.ReadDeadlineConnection,
                    'connect',
                    side_effect=AssertionError('connect must not be called'),
                ) as connect_spy:
                    with self.assertRaises(bw.Refusal) as ctx:
                        bw.probe(bad_cfg, UNAVAILABLE_LOCAL_DSN)
                self.assertEqual(ctx.exception.reason, expected_reason)
                connect_spy.assert_not_called()

        # 3. Policy subclass or post-init mutated Policy on Config
        cfg_sub_policy = _make_config(self.state_dir)
        object.__setattr__(cfg_sub_policy, 'policy', _SubPolicy(**_raw_policy()))
        with mock.patch.object(
            bw.ReadDeadlineConnection,
            'connect',
            side_effect=AssertionError('connect must not be called'),
        ) as connect_spy:
            with self.assertRaises(bw.Refusal) as ctx:
                bw.probe(cfg_sub_policy, UNAVAILABLE_LOCAL_DSN)
        self.assertEqual(ctx.exception.reason, 'configuration_missing_or_invalid')
        connect_spy.assert_not_called()

        # 4. DSN str subclass or NUL byte
        for bad_dsn in (
            _SubStr(UNAVAILABLE_LOCAL_DSN),
            UNAVAILABLE_LOCAL_DSN + '\x00',
            '',
            None,
        ):
            with self.subTest(bad_dsn=repr(bad_dsn), kind=type(bad_dsn).__name__):
                with mock.patch.object(
                    bw.ReadDeadlineConnection,
                    'connect',
                    side_effect=AssertionError('connect must not be called'),
                ) as connect_spy:
                    with self.assertRaises(bw.Refusal) as ctx:
                        bw.probe(valid_cfg, bad_dsn)
                self.assertEqual(ctx.exception.reason, 'single_numeric_source_address_required')
                connect_spy.assert_not_called()

    def test_policy_and_probe_reject_flipfloat_numeric_subclasses_bool_and_overflow(self):
        duration_fields = (
            'poll_seconds',
            'stale_seconds',
            'corroboration_seconds',
            'startup_grace_seconds',
            'clock_tolerance_seconds',
            'statement_timeout_seconds',
            'io_timeout_seconds',
            'retry_seconds',
        )
        for field in duration_fields:
            for bad_val in (
                _FlipFloat(2.0),
                _SubFloat(1.0),
                _SubInt(1),
                True,
                False,
                10 ** 400,
                float('nan'),
                float('inf'),
                float('-inf'),
            ):
                with self.subTest(field=field, bad_val=repr(bad_val), kind=type(bad_val).__name__):
                    with self.assertRaises(bw.Refusal) as ctx:
                        bw.Policy(**_raw_policy(**{field: bad_val}))
                    self.assertEqual(ctx.exception.reason, 'invalid_policy_duration')
                    self.assertEqual(ctx.exception.code, 2)

        # Excessive statement_timeout_seconds that overflows PG 32-bit ms or float multiplication
        for huge in (1e308, 2_147_484, 3_000_000.0):
            with self.subTest(huge_stmt_timeout=huge):
                with self.assertRaises(bw.Refusal) as ctx:
                    bw.Policy(**_raw_policy(statement_timeout_seconds=huge))
                self.assertEqual(ctx.exception.reason, 'invalid_policy_duration')

        # Integer count bounds reject int subclasses and bool
        for bad_int in (_SubInt(1), True, False, 1.0):
            with self.subTest(connect_timeout=repr(bad_int)):
                with self.assertRaises(bw.Refusal):
                    bw.Policy(**_raw_policy(connect_timeout_seconds=bad_int))
            with self.subTest(max_attempts=repr(bad_int)):
                with self.assertRaises(bw.Refusal) as ctx:
                    bw.Policy(**_raw_policy(max_attempts=bad_int))
                self.assertEqual(ctx.exception.reason, 'invalid_attempt_bound')

        # Post-init mutated Policy fields are caught in probe() BEFORE options/connect
        mutated_cases = (
            ('statement_timeout_seconds', _FlipFloat(2.0), 'invalid_policy_duration'),
            ('statement_timeout_seconds', _SubFloat(1.0), 'invalid_policy_duration'),
            ('statement_timeout_seconds', 0.0, 'invalid_policy_duration'),
            ('statement_timeout_seconds', -1.0, 'invalid_policy_duration'),
            ('statement_timeout_seconds', 1e308, 'invalid_policy_duration'),
            ('connect_timeout_seconds', _SubInt(1), 'invalid_policy_duration'),
            ('connect_timeout_seconds', 0, 'invalid_policy_duration'),
            ('connect_timeout_seconds', 61, 'invalid_connect_bound'),
            ('io_timeout_seconds', _FlipFloat(1.0), 'invalid_policy_duration'),
            ('io_timeout_seconds', 0.0, 'invalid_policy_duration'),
            ('io_timeout_seconds', float('inf'), 'invalid_policy_duration'),
        )
        for field, bad_val, expected_reason in mutated_cases:
            cfg = _make_config(self.state_dir)
            object.__setattr__(cfg.policy, field, bad_val)
            with self.subTest(mutated_policy_field=field, bad_val=repr(bad_val)):
                with mock.patch.object(
                    bw.ReadDeadlineConnection,
                    'connect',
                    side_effect=AssertionError('connect must not be called'),
                ) as connect_spy:
                    with self.assertRaises(bw.Refusal) as ctx:
                        bw.probe(cfg, UNAVAILABLE_LOCAL_DSN)
                self.assertEqual(ctx.exception.reason, expected_reason)
                connect_spy.assert_not_called()

        # Plain Policy subclass is refused at construction itself.
        with self.assertRaises(bw.Refusal) as ctx:
            _PlainSubPolicy(**_raw_policy())
        self.assertEqual(ctx.exception.reason, 'configuration_missing_or_invalid')

        # Config.__post_init__ also refuses Policy subclasses and non-Policy values
        for bad_policy in (_SubPolicy(**_raw_policy()), None, _raw_policy()):
            with self.subTest(bad_policy=type(bad_policy).__name__):
                with self.assertRaises(bw.Refusal) as ctx:
                    _make_config(self.state_dir, policy=bad_policy)
                self.assertEqual(ctx.exception.reason, 'configuration_missing_or_invalid')

    def test_probe_builds_exact_bounded_options_and_rejects_mismatched_observed_row(self):
        cfg = _make_config(self.state_dir)
        captured = {}

        class _FakeCursor:
            def __init__(self, row_tenant: str):
                self.row_tenant = row_tenant
                self.executed = []

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def execute(self, sql, params=None):
                self.executed.append((sql, params))

            def fetchone(self):
                if self.executed[-1][0].startswith('SELECT spine.current_tenant()'):
                    return (TENANT_A,)
                now = datetime(2026, 1, 1, 0, 0, 1, tzinfo=timezone.utc)
                return (self.row_tenant, now, now)

        class _FakeConn:
            def __init__(self, row_tenant: str):
                self.io_seconds = None
                self.cur = _FakeCursor(row_tenant)

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def cursor(self):
                return self.cur

        def _fake_connect(dsn, **kwargs):
            captured['dsn'] = dsn
            captured['kwargs'] = kwargs
            conn = _FakeConn(TENANT_A)
            captured['conn'] = conn
            return conn

        with mock.patch.object(bw.ReadDeadlineConnection, 'connect', side_effect=_fake_connect):
            sample = bw.probe(cfg, UNAVAILABLE_LOCAL_DSN)

        self.assertEqual(sample['outcome'], 'read')
        self.assertEqual(sample['observed_tenant_id'], TENANT_A)
        self.assertEqual(
            captured['kwargs']['options'],
            f'-c default_transaction_read_only=on -c statement_timeout=1000 -c app.tenant_id={TENANT_A}',
        )
        self.assertIs(type(captured['kwargs']['connect_timeout']), int)
        self.assertEqual(captured['kwargs']['connect_timeout'], 1)
        self.assertIs(type(captured['conn'].io_seconds), float)
        self.assertEqual(captured['conn'].io_seconds, 1.0)
        self.assertEqual(captured['kwargs']['hostaddr'], '127.0.0.1')
        query_sql, query_params = captured['conn'].cur.executed[-1]
        self.assertIn('WHERE tenant_id=%s', query_sql)
        self.assertEqual(query_params, (TENANT_A,))
        self.assertIs(type(query_params[0]), str)

        # Tiny positive statement_timeout_seconds still produces >= 1ms (never 0).
        tiny_cfg = _make_config(
            self.state_dir,
            policy=bw.Policy(**_raw_policy(statement_timeout_seconds=0.0001)),
        )
        with mock.patch.object(bw.ReadDeadlineConnection, 'connect', side_effect=_fake_connect):
            bw.probe(tiny_cfg, UNAVAILABLE_LOCAL_DSN)
        self.assertIn('-c statement_timeout=1 ', captured['kwargs']['options'])

        # Defense-in-depth: if DB row somehow returns TENANT_B, non-canonical UUID, or str subclass,
        # probe refuses as context_unavailable.
        hex_tenant = '00000000-0000-4000-8000-00000000331a'
        hex_cfg = _make_config(self.state_dir, tenant_id=hex_tenant)
        for bad_row_tenant in (
            TENANT_B,
            hex_tenant.upper(),
            '{' + hex_tenant + '}',
            _SubStr(hex_tenant),
        ):
            with self.subTest(bad_row_tenant=repr(bad_row_tenant)):
                def _fake_bad_row_connect(dsn, _t=bad_row_tenant, **kwargs):
                    conn = _FakeConn(_t)
                    # Override current_tenant() cursor check to return hex_tenant
                    orig_fetchone = conn.cur.fetchone

                    def _fetchone():
                        if conn.cur.executed[-1][0].startswith('SELECT spine.current_tenant()'):
                            return (hex_tenant,)
                        return orig_fetchone()

                    conn.cur.fetchone = _fetchone
                    return conn

                with mock.patch.object(bw.ReadDeadlineConnection, 'connect', side_effect=_fake_bad_row_connect):
                    mismatch = bw.probe(hex_cfg, UNAVAILABLE_LOCAL_DSN)
                self.assertEqual(mismatch['outcome'], 'context_unavailable')
                self.assertEqual(mismatch['error_category'], 'tenant_guard_refused')
                self.assertIsNone(mismatch['observed_tenant_id'])

    def test_dispatch_pending_rejects_evil_outcome_subclasses_toctou_and_forged_fields(self):
        cfg = _make_config(self.state_dir, mode='fictional_local')
        bw.initialize(cfg)
        journal = bw.Journal(cfg)
        self.addCleanup(journal.close)

        sample_base = dict(
            outcome='read',
            observed_tenant_id=TENANT_A,
            mark='2026-01-01T00:00:00+00:00',
            db_time='2026-01-01T00:00:10+00:00',
            wall_started_at='2026-01-01T00:00:10+00:00',
            mono_start=0.0,
            mono_end=0.01,
        )
        timing = bw.record_observation(journal, cfg, 'run-3317', sample_base, {})
        bw.record_observation(
            journal,
            cfg,
            'run-3317',
            {**sample_base, 'db_time': '2026-01-01T00:00:12+00:00', 'mono_start': 2.0, 'mono_end': 2.01},
            timing,
        )
        msg_payload = journal.export()['messages'][0]['payload']
        good_receipt = _valid_receipt(msg_payload, cfg.receiver_id)

        class _ToctouOutcome:
            def __init__(self, receipt):
                self._calls = 0
                self.reason = 'accepted_at_fictional_boundary'
                self.receipt = receipt

            @property
            def kind(self):
                self._calls += 1
                return 'accepted' if self._calls == 1 else 'forged_invalid_kind'

        class _StaticPort:
            def __init__(self, outcome):
                self._outcome = outcome

            def submit(self, _payload):
                return self._outcome

        def _build_bad_outcomes(case_payload: dict, receiver_id: str):
            case_receipt = _valid_receipt(case_payload, receiver_id)
            return (
                alert_port.Outcome(_EvilOutcomeStr('forged_invalid_kind'), 'accepted_at_fictional_boundary', case_receipt),
                alert_port.Outcome(_SubStr('accepted'), 'accepted_at_fictional_boundary', case_receipt),
                alert_port.Outcome(_SubStr('refused'), 'temporary_refusal', None),
                alert_port.Outcome(_SubStr('unknown'), 'ordinary_typed_unknown', None),
                alert_port.Outcome('accepted', _SubStr('accepted_at_fictional_boundary'), case_receipt),
                alert_port.Outcome('accepted', '', case_receipt),
                alert_port.Outcome('accepted', '   ', case_receipt),
                alert_port.Outcome('accepted', '\u200b', case_receipt),
                alert_port.Outcome('accepted', 'line1\nline2', case_receipt),
                alert_port.Outcome('accepted', 'bad\treason', case_receipt),
                alert_port.Outcome('accepted', 'bad\u202ereason', case_receipt),
                alert_port.Outcome('accepted', 'bad\x00reason', case_receipt),
                alert_port.Outcome('accepted', 'bad\ud800reason', case_receipt),
                alert_port.Outcome('accepted', 'accepted_at_fictional_boundary', None),
                alert_port.Outcome('accepted', 'accepted_at_fictional_boundary', _SubDict(case_receipt)),
                alert_port.Outcome(
                    'accepted',
                    'accepted_at_fictional_boundary',
                    {**case_receipt, 'receipt_id': _SubStr('rcpt-3317-valid')},
                ),
                alert_port.Outcome(
                    'accepted',
                    'accepted_at_fictional_boundary',
                    {**case_receipt, 'receipt_id': 'rcpt\x00bad'},
                ),
                alert_port.Outcome(
                    'accepted',
                    'accepted_at_fictional_boundary',
                    {**case_receipt, 'receipt_id': 'rcpt\ud800bad'},
                ),
                alert_port.Outcome(
                    'accepted',
                    'accepted_at_fictional_boundary',
                    {**case_receipt, 'receipt_id': '   '},
                ),
                alert_port.Outcome(
                    'accepted',
                    'accepted_at_fictional_boundary',
                    {**case_receipt, 'receipt_id': '\u200b'},
                ),
                # Missing required receipt key
                alert_port.Outcome(
                    'accepted',
                    'accepted_at_fictional_boundary',
                    {k: v for k, v in case_receipt.items() if k != 'payload_sha256'},
                ),
                # Extra unallowlisted receipt key
                alert_port.Outcome(
                    'accepted',
                    'accepted_at_fictional_boundary',
                    {**case_receipt, 'extra_key': 'smuggled'},
                ),
                # Cross-message replay receipt (valid for a different message)
                alert_port.Outcome('accepted', 'accepted_at_fictional_boundary', good_receipt),
                # Cross-receiver receipt
                alert_port.Outcome(
                    'accepted',
                    'accepted_at_fictional_boundary',
                    {**case_receipt, 'receiver_id': 'other-receiver-3317'},
                ),
                # Mismatched payload digest
                alert_port.Outcome(
                    'accepted',
                    'accepted_at_fictional_boundary',
                    {**case_receipt, 'payload_sha256': '0' * 64},
                ),
                alert_port.Outcome('refused', 'temporary_refusal', case_receipt),
                alert_port.Outcome('unknown', 'ordinary_typed_unknown', case_receipt),
            )

        for idx in range(len(_build_bad_outcomes(msg_payload, cfg.receiver_id))):
            # Use a fresh journal per case so max_attempts is never reached.
            case_dir = self.root / f'disp_case_{idx}'
            case_dir.mkdir()
            case_cfg = _make_config(case_dir, mode='fictional_local')
            bw.initialize(case_cfg)
            case_journal = bw.Journal(case_cfg)
            try:
                t = bw.record_observation(case_journal, case_cfg, 'run-3317', sample_base, {})
                bw.record_observation(
                    case_journal,
                    case_cfg,
                    'run-3317',
                    {**sample_base, 'db_time': '2026-01-01T00:00:12+00:00', 'mono_start': 2.0, 'mono_end': 2.01},
                    t,
                )
                case_payload = case_journal.export()['messages'][0]['payload']
                bad_outcome = _build_bad_outcomes(case_payload, case_cfg.receiver_id)[idx]
                with self.subTest(case=idx, kind=repr(bad_outcome.kind), reason=repr(bad_outcome.reason)):
                    with self.assertRaises(bw.Refusal) as ctx:
                        bw.dispatch_pending(case_journal, case_cfg, 'run-3317', _StaticPort(bad_outcome), {})
                    self.assertEqual(ctx.exception.reason, 'invalid_port_outcome')
                    self.assertEqual(ctx.exception.code, 5)
                    exported = case_journal.export()
                    self.assertFalse(any(e['kind'] == 'attempt_result' for e in exported['events']))
                    self.assertEqual(exported['attempts'][-1]['outcome'], 'unknown')
            finally:
                case_journal.close()

        # TOCTOU property outcome: kind read once with matching receipt for this journal's message
        # -> accepted cleanly, NEVER reads kind twice or writes 'forged_invalid_kind'.
        toctou_dir = self.root / 'disp_toctou'
        toctou_dir.mkdir()
        toctou_cfg = _make_config(toctou_dir, mode='fictional_local')
        bw.initialize(toctou_cfg)
        toctou_journal = bw.Journal(toctou_cfg)
        try:
            t = bw.record_observation(toctou_journal, toctou_cfg, 'run-3317', sample_base, {})
            bw.record_observation(
                toctou_journal,
                toctou_cfg,
                'run-3317',
                {**sample_base, 'db_time': '2026-01-01T00:00:12+00:00', 'mono_start': 2.0, 'mono_end': 2.01},
                t,
            )
            toctou_payload = toctou_journal.export()['messages'][0]['payload']
            toctou_receipt = _valid_receipt(toctou_payload, toctou_cfg.receiver_id)
            toctou_outcome = _ToctouOutcome(toctou_receipt)
            bw.dispatch_pending(toctou_journal, toctou_cfg, 'run-3317', _StaticPort(toctou_outcome), {})
            exported = toctou_journal.export()
            result_events = [e for e in exported['events'] if e['kind'] == 'attempt_result']
            self.assertEqual(len(result_events), 1)
            self.assertEqual(result_events[0]['data']['outcome'], 'accepted')
            self.assertEqual(result_events[0]['data']['receipt'], toctou_receipt)
            self.assertEqual(toctou_outcome._calls, 1)
        finally:
            toctou_journal.close()

    def test_label_socket_path_mode_expected_since_and_path_subclasses_rejected(self):
        # label() rejects str subclasses
        with self.assertRaises(bw.Refusal) as ctx:
            bw.label(_SubStr('valid-label-3317'))
        self.assertEqual(ctx.exception.reason, 'invalid_identity_label')

        # Policy.policy_id rejects str subclasses
        with self.assertRaises(bw.Refusal) as ctx:
            bw.Policy(**_raw_policy(policy_id=_SubStr('fictional-3317-v1')))
        self.assertEqual(ctx.exception.reason, 'invalid_identity_label')

        # Config fields reject str subclasses
        for field, bad_val, expected_reason in (
            ('observer_id', _SubStr('fictional-observer-3317'), 'invalid_identity_label'),
            ('configured_generation', _SubStr('fictional-gen-3317'), 'invalid_identity_label'),
            ('expected_since', _SubStr('2026-01-01T00:00:00+00:00'), 'invalid_source_context'),
            ('mode', _SubStr('observation_only'), 'explicit_mode_and_expectation_required'),
            ('mode', _EvilModeStr('forged_mode'), 'explicit_mode_and_expectation_required'),
            ('state_dir', _SubStr(str(self.state_dir)), 'absolute_state_directory_required'),
            ('state_dir', str(self.state_dir) + '-\ud800', 'absolute_state_directory_required'),
        ):
            with self.subTest(field=field, bad_val=repr(bad_val)):
                with self.assertRaises(bw.Refusal) as ctx:
                    _make_config(self.state_dir, **{field: bad_val})
                self.assertEqual(ctx.exception.reason, expected_reason)

        # fictional_local receiver_id & socket_path reject str subclasses, NUL, and surrogates
        with self.assertRaises(bw.Refusal) as ctx:
            _make_config(
                self.state_dir,
                mode='fictional_local',
                receiver_id=_SubStr('fictional-receiver-3317'),
            )
        self.assertEqual(ctx.exception.reason, 'invalid_identity_label')

        for bad_sock in (
            _SubStr(str(self.state_dir / 'r.sock')),
            str(self.state_dir / 'r\x00.sock'),
            str(self.state_dir / 'r\ud800.sock'),
        ):
            with self.subTest(socket_path=repr(bad_sock)):
                with self.assertRaises(bw.Refusal) as ctx:
                    _make_config(self.state_dir, mode='fictional_local', socket_path=bad_sock)
                self.assertEqual(ctx.exception.reason, 'fictional_local_socket_required')

        # _normalize_state_dir rejects Path subclasses and lone surrogates
        with self.assertRaises(bw.Refusal) as ctx:
            bw._normalize_state_dir(_SubPath(self.state_dir))
        self.assertEqual(ctx.exception.code, 3)

        with self.assertRaises(bw.Refusal) as ctx:
            bw._normalize_state_dir(str(self.state_dir) + '-\ud800')
        self.assertEqual(ctx.exception.code, 3)

    def test_run_refuses_forged_config_and_dsn_subclass_before_lock_or_journal(self):
        cfg = _make_config(self.state_dir)
        bw.initialize(cfg)

        sub_cfg = _SubConfig(**_raw_config(self.state_dir))
        mutated_cfg = _make_config(self.state_dir)
        object.__setattr__(mutated_cfg, 'tenant_id', _CrossTenantOptionsStr(TENANT_B, TENANT_A))

        for bad_cfg, dsn, expected_reason in (
            (sub_cfg, UNAVAILABLE_LOCAL_DSN, 'configuration_missing_or_invalid'),
            (mutated_cfg, UNAVAILABLE_LOCAL_DSN, 'invalid_source_context'),
            (cfg, _SubStr(UNAVAILABLE_LOCAL_DSN), 'single_numeric_source_address_required'),
        ):
            with self.subTest(expected_reason=expected_reason):
                with (
                    mock.patch.object(bw, 'lifetime_lock', side_effect=AssertionError('lock called')) as lock_spy,
                    mock.patch.object(bw, 'Journal', side_effect=AssertionError('journal opened')) as journal_spy,
                ):
                    with self.assertRaises(bw.Refusal) as ctx:
                        bw.run(bad_cfg, samples=1, dsn=dsn)
                self.assertEqual(ctx.exception.reason, expected_reason)
                lock_spy.assert_not_called()
                journal_spy.assert_not_called()

        # Mutated non-tenant fields and object.__new__(Config) are also rejected before lock/Journal.
        mutated_mode = _make_config(self.state_dir)
        object.__setattr__(mutated_mode, 'mode', 'forged_mode')
        mutated_obs = _make_config(self.state_dir)
        object.__setattr__(mutated_obs, 'observer_id', _SubStr('fictional-observer-3317'))
        mutated_sock = _make_config(self.state_dir, mode='fictional_local')
        object.__setattr__(mutated_sock, 'socket_path', _SubStr(str(self.state_dir / 'r.sock')))
        uninit_cfg = object.__new__(bw.Config)

        for bad_cfg, expected_reason in (
            (mutated_mode, 'explicit_mode_and_expectation_required'),
            (mutated_obs, 'invalid_identity_label'),
            (mutated_sock, 'fictional_local_socket_required'),
            (uninit_cfg, 'invalid_identity_label'),
        ):
            with self.subTest(mutated_run_reason=expected_reason):
                with (
                    mock.patch.object(bw, 'lifetime_lock', side_effect=AssertionError('lock called')) as lock_spy,
                    mock.patch.object(bw, 'Journal', side_effect=AssertionError('journal opened')) as journal_spy,
                ):
                    with self.assertRaises(bw.Refusal) as ctx:
                        bw.run(bad_cfg, samples=1, dsn=UNAVAILABLE_LOCAL_DSN)
                self.assertEqual(ctx.exception.reason, expected_reason)
                lock_spy.assert_not_called()
                journal_spy.assert_not_called()

    def test_journal_init_single_read_identity_and_refuses_config_subclass(self):
        cfg = _make_config(self.state_dir)
        bw.initialize(cfg)

        # Config subclass is refused by Journal.__init__.
        sub_cfg = _SubConfig(**_raw_config(self.state_dir))
        with self.assertRaises(bw.Refusal) as ctx:
            bw.Journal(sub_cfg, readonly=True)
        self.assertEqual(ctx.exception.reason, 'configuration_missing_or_invalid')

        # TOCTOU property on non-Config stub: observer_id and tenant_id are each read ONCE.
        class _SingleReadStub:
            def __init__(self, state_dir: str):
                self.state_dir = state_dir
                self.obs_reads = 0
                self.ten_reads = 0

            @property
            def observer_id(self):
                self.obs_reads += 1
                return cfg.observer_id if self.obs_reads == 1 else _SubStr('forged')

            @property
            def tenant_id(self):
                self.ten_reads += 1
                return cfg.tenant_id if self.ten_reads == 1 else _SubStr(TENANT_B)

        stub = _SingleReadStub(str(self.state_dir))
        journal = bw.Journal(stub, readonly=True)
        try:
            self.assertEqual(stub.obs_reads, 1)
            self.assertEqual(stub.ten_reads, 1)
        finally:
            journal.close()

    def test_dispatch_pending_refuses_invalid_mode_or_receiver_and_skips_receiver_change(self):
        cfg = _make_config(self.state_dir, mode='fictional_local')
        bw.initialize(cfg)
        journal = bw.Journal(cfg)
        self.addCleanup(journal.close)

        # Invalid exact-str mode raises Refusal rather than returning None silently.
        bad_mode_cfg = _make_config(self.state_dir, mode='fictional_local')
        object.__setattr__(bad_mode_cfg, 'mode', 'invalid_mode')
        with self.assertRaises(bw.Refusal) as ctx:
            bw.dispatch_pending(journal, bad_mode_cfg, 'run-3317', None, {})
        self.assertEqual(ctx.exception.reason, 'explicit_mode_and_expectation_required')

        # Invalid receiver_id when active raises Refusal('invalid_identity_label').
        bad_recv_cfg = _make_config(self.state_dir, mode='fictional_local')
        object.__setattr__(bad_recv_cfg, 'receiver_id', _SubStr('fictional-receiver-3317'))
        with self.assertRaises(bw.Refusal) as ctx:
            bw.dispatch_pending(journal, bad_recv_cfg, 'run-3317', None, {})
        self.assertEqual(ctx.exception.reason, 'invalid_identity_label')

        # Message marked blocked_on_receiver_identity_change is skipped without calling port.submit.
        class _NeverSubmitPort:
            def submit(self, _payload):
                raise AssertionError('submit must not be called for blocked_on_receiver_identity_change')

        fake_view = {
            'messages': [
                dict(
                    message_id='msg-blocked-recv',
                    status='blocked_on_receiver_identity_change',
                    receiver_id=cfg.receiver_id,
                    retry_seconds=1.0,
                    payload={},
                ),
            ],
        }
        with mock.patch.object(journal, 'export', return_value=fake_view):
            bw.dispatch_pending(journal, cfg, 'run-3317', _NeverSubmitPort(), {})

    def test_initialize_validates_identity_once_and_refuses_subclasses_or_bad_identity(self):
        # Config subclass refused without touching state_dir.
        sub_dir = self.root / 'init_sub'
        sub_dir.mkdir()
        with self.assertRaises(bw.Refusal) as ctx:
            bw.initialize(_SubConfig(**_raw_config(sub_dir)))
        self.assertEqual(ctx.exception.reason, 'configuration_missing_or_invalid')
        self.assertFalse((sub_dir / 'journal.sqlite').exists())

        # Mutated observer_id or tenant_id refused cleanly without creating journal.sqlite.
        for field, bad_val, expected_reason in (
            ('observer_id', _SubStr('fictional-observer-3317'), 'invalid_identity_label'),
            ('observer_id', 'bad observer!', 'invalid_identity_label'),
            ('tenant_id', _CrossTenantOptionsStr(TENANT_B, TENANT_A), 'invalid_source_context'),
            ('tenant_id', 'not-a-uuid', 'invalid_source_context'),
        ):
            bad_dir = self.root / f'init_bad_{field}_{abs(hash(repr(bad_val)))}'
            bad_dir.mkdir()
            bad_cfg = _make_config(bad_dir)
            object.__setattr__(bad_cfg, field, bad_val)
            with self.subTest(field=field, bad_val=repr(bad_val)):
                with self.assertRaises(bw.Refusal) as ctx:
                    bw.initialize(bad_cfg)
                self.assertEqual(ctx.exception.reason, expected_reason)
                self.assertFalse((bad_dir / 'journal.sqlite').exists())

    def test_journal_append_rejects_non_dict_and_strict_json_violations_without_bricking(self):
        cfg = _make_config(self.state_dir)
        bw.initialize(cfg)
        journal = bw.Journal(cfg)
        self.addCleanup(journal.close)

        bad_payloads = (
            'not-a-dict',
            ['not', 'a', 'dict'],
            None,
            _SubDict(ok=1),
            {'text': 'lone-\ud800-surrogate'},
            {'num': float('nan')},
            {'num': float('inf')},
        )
        for bad_data in bad_payloads:
            with self.subTest(bad_data=repr(bad_data)):
                with self.assertRaises(bw.Refusal) as ctx:
                    journal.append([('observation', bad_data)])
                self.assertEqual(ctx.exception.reason, 'invalid_event_data')
                self.assertEqual(ctx.exception.code, 5)

        # Journal remains completely readable and contains zero corrupt events.
        exported = journal.export()
        self.assertEqual(exported['events'], [])

    def test_source_connection_rejects_ipv6_scope_id_and_multi_port_dsn(self):
        bad_dsns = (
            'postgresql://postgres:test@[fe80::1%25eth0]:5432/postgres',
            'hostaddr=fe80::1%eth0 dbname=postgres',
            'host=127.0.0.1 port=5432,5433 dbname=postgres',
            'postgresql://postgres:test@127.0.0.1:5432/postgres?port=5432,5433',
        )
        for dsn in bad_dsns:
            with self.subTest(dsn=dsn):
                with self.assertRaises(bw.Refusal) as ctx:
                    bw.source_connection(dsn)
                self.assertEqual(ctx.exception.reason, 'single_numeric_source_address_required')
                self.assertEqual(ctx.exception.code, 2)

        # Canonical IPv6 loopback without scope_id returns canonical address.
        self.assertEqual(
            bw.source_connection('postgresql://postgres:test@[0:0:0:0:0:0:0:1]:5432/postgres'),
            '::1',
        )


if __name__ == '__main__':
    unittest.main()
