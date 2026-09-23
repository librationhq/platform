"""Seven unchanged legacy method bodies; fixture adaptation only.

Explicit report-only subset, never ordinary/full discovery qualification.
New tenants replace the old global DELETE reset, which is incompatible with
retained immutable ancestry and the new guarded overflow transfer capability.
Class calls run as the existing app role so unscoped old reads see that tenant;
the old threaded drain helper still connects as fixture owner (disclosed limit).
"""
import unittest
from uuid import uuid4
import psycopg
from packages.spine.tests import db_util,test_damper as legacy

METHODS=(
 'test_under_the_limit_admits_straight_through',
 'test_drained_overflow_becomes_a_real_report',
 'test_drain_preserves_occurred_at_door_f5',
 'test_drained_row_leaves_no_plaintext_behind_door_f4',
 'test_a_FAILURE_BEFORE_THE_CLAIM_re_raises_ITSELF',
 'test_the_MOMENT_WE_RECEIVED_IT_survives_the_drain',
 'test_two_drainers_never_double_land_door_f3',
)

class MaintainedDamperSubset(legacy.DamperTest):
    def setUp(self):
        tenant=str(uuid4())
        with psycopg.connect(db_util.DSN,autocommit=True) as owner:
            owner.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,%s,true)',
                          (tenant,'compat-'+tenant,'Fictional compatibility campus'))
        legacy.T=tenant
        self.conn.execute('SET ROLE spine_app')
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(tenant,))
        self.conn.execute("SET statement_timeout='5s'")


def selected_suite():
    return unittest.TestSuite(MaintainedDamperSubset(name) for name in METHODS)
