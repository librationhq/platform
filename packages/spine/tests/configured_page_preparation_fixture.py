"""6063 prospective qualification fixture. UNRUN; no database bootstrap.

External qualification must install exact composed source and provide separate
ordinary-runtime and existing trusted installer connections. No privilege fake,
owner fallback, trigger disable or caller clock authority is supplied here.
"""
import os
import uuid
import psycopg
from packages.spine import paging_delivery as delivery
from packages.spine.paging import sweep_pages
from packages.spine.tests.test_prepared_page_ack import AtomicPreparedAck
from packages.spine.tests import test_source_capture_journeys as journeys
from packages.spine.tests import test_command_runtime as rt
from packages.spine.tests import paging_preparation_fixture_support as preparation


class ConfiguredPreparationFixture(rt._RuntimeFixtureCustody):
    @classmethod
    def setUpClass(cls):
        AtomicPreparedAck.setUpClass.__func__(cls)
        if os.environ.get('CONFIGURED_PAGING_6063_AUTHORIZED') != 'isolated-qualification':
            raise RuntimeError('6063 remains UNRUN without separate qualification')
        cls.installer_dsn = os.environ['CONFIGURED_PAGING_6063_INSTALLER_DSN']

    setUp = AtomicPreparedAck.setUp
    connection = AtomicPreparedAck.connection
    add_operator = AtomicPreparedAck.add_operator
    _ordinary = AtomicPreparedAck._ordinary
    _quarantine = AtomicPreparedAck._quarantine
    _high_need = AtomicPreparedAck._high_need
    _web = AtomicPreparedAck._web
    _discover = AtomicPreparedAck._discover
    _handoff_sweep = AtomicPreparedAck._handoff_sweep
    _fold = AtomicPreparedAck._fold
    _ratify = AtomicPreparedAck._ratify
    _copy_seed_graph = AtomicPreparedAck._copy_seed_graph
    intent = AtomicPreparedAck.intent
    post_holds = AtomicPreparedAck.post_holds
    new_client = AtomicPreparedAck.new_client
    login = AtomicPreparedAck.login
    snapshot = AtomicPreparedAck.snapshot

    def install_settings(self, *, revision=1, backup=None, enabled=True):
        # Locally owned installer and its exact existing DSN/closure boundary.
        with psycopg.connect(self.installer_dsn, autocommit=True) as c:
            preparation.installer_resources(self.conn, c, tenant=self.tenant)
            preparation.install_settings(c, tenant=self.tenant, revision=revision,
                backup=backup or self.backup, enabled=enabled)

    def make_page(self, kind='escalation_task', *, settings=True, prepare=False):
        if settings:
            self.install_settings()  # Explicit each call; duplicate revision still fails.
        preparation.produce_page(self, kind)
        self.configured_preparation_observation = None
        if prepare:
            return self.prepare()

    def prepare(self):
        result, observed = preparation.first_preparation(self)
        self.configured_preparation_observation = observed
        self.original_sent_at = observed['sent_at']
        self.clock = str(observed['clock_id'])
        self.at = observed['last_observed_at']
        return result
