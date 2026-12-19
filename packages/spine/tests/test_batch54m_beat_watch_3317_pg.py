"""Live PG18 regression witness for #3317: beat_watch.probe() tenant isolation and bounded options."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest
from urllib.parse import quote

import psycopg

from packages.spine.operations import beat_watch as bw
from packages.spine.tests import db_util
from packages.spine.tests.test_batch54m_beat_watch_3317 import (
    TENANT_A,
    TENANT_B,
    _CrossTenantOptionsStr,
    _FlipFloat,
    _make_config,
)


class BeatWatch3317LivePgTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.beat_a = datetime(2026, 6, 1, 12, 0, 0, tzinfo=timezone.utc)
        cls.beat_b = datetime(2026, 6, 2, 12, 0, 0, tzinfo=timezone.utc)
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute(
                'INSERT INTO spine.tenants(tenant_id, slug, display_name, synthetic, last_beat_at) '
                'VALUES (%s, %s, %s, true, %s) '
                'ON CONFLICT (tenant_id) DO UPDATE SET last_beat_at = EXCLUDED.last_beat_at',
                (TENANT_A, 'fictional-bw3317-a', 'Fictional BW3317 A', cls.beat_a),
            )
            conn.execute(
                'INSERT INTO spine.tenants(tenant_id, slug, display_name, synthetic, last_beat_at) '
                'VALUES (%s, %s, %s, true, %s) '
                'ON CONFLICT (tenant_id) DO UPDATE SET last_beat_at = EXCLUDED.last_beat_at',
                (TENANT_B, 'fictional-bw3317-b', 'Fictional BW3317 B', cls.beat_b),
            )

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='bw3317pg-')
        self.addCleanup(self.temp.cleanup)
        self.state_dir = Path(self.temp.name) / 'state'
        self.state_dir.mkdir()

    def test_live_pg18_probe_reads_only_configured_tenant_and_overrides_dsn_options(self):
        cfg = _make_config(self.state_dir, tenant_id=TENANT_A)
        sample = bw.probe(cfg, db_util.DSN)
        self.assertEqual(sample['outcome'], 'read')
        self.assertEqual(sample['observed_tenant_id'], TENANT_A)
        self.assertEqual(bw.timestamp(sample['mark']), self.beat_a.timestamp())

        # Hostile DSN options attempting to hijack tenant/read-only/timeout are overridden by probe().
        hostile_opts = quote(
            f'-c default_transaction_read_only=off -c statement_timeout=0 -c app.tenant_id={TENANT_B}'
        )
        sep = '&' if '?' in db_util.DSN else '?'
        hostile_dsn = f'{db_util.DSN}{sep}options={hostile_opts}'
        sample_hostile = bw.probe(cfg, hostile_dsn)
        self.assertEqual(sample_hostile['outcome'], 'read')
        self.assertEqual(sample_hostile['observed_tenant_id'], TENANT_A)
        self.assertEqual(bw.timestamp(sample_hostile['mark']), self.beat_a.timestamp())

    def test_live_pg18_probe_refuses_cross_tenant_options_str_and_flipfloat(self):
        cfg_tenant = _make_config(self.state_dir, tenant_id=TENANT_A)
        object.__setattr__(cfg_tenant, 'tenant_id', _CrossTenantOptionsStr(TENANT_B, TENANT_A))
        with self.assertRaises(bw.Refusal) as ctx:
            bw.probe(cfg_tenant, db_util.DSN)
        self.assertEqual(ctx.exception.reason, 'invalid_source_context')

        cfg_flip = _make_config(self.state_dir, tenant_id=TENANT_A)
        object.__setattr__(cfg_flip.policy, 'statement_timeout_seconds', _FlipFloat(2.0))
        with self.assertRaises(bw.Refusal) as ctx:
            bw.probe(cfg_flip, db_util.DSN)
        self.assertEqual(ctx.exception.reason, 'invalid_policy_duration')


if __name__ == '__main__':
    unittest.main()
