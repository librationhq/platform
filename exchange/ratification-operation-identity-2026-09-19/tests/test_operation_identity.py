"""Finite real PostgreSQL identity seam; no HTTP, worker, fold or provider.

Actual complete apply/ratify/tenancy/fence modules, no extracted definitions or
replaced product functions. Ordinary roles perform all subject operations.
"""
from __future__ import annotations

import hashlib
import json
import unittest
from urllib.parse import parse_qsl, urlparse
from uuid import UUID, uuid4

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.pq import TransactionStatus
from psycopg.types.json import Jsonb
import appeal_security_fence as fence
from packages.spine import tenancy
from packages.spine.route import apply
from packages.spine.triage import ratify as producer

_CONFIG = None
ACTOR = '  fictional-operation-keeper  '
REASON = '  Fictional reason\nkept exactly as typed.  '
METHODS = (
    'test_generated_and_explicit_ids_return_the_actual_verbatim_pending_rows',
    'test_invalid_identity_and_internal_identity_refuse_before_owner_entry',
    'test_outer_commit_failure_rolls_back_returned_identity_and_same_id_can_retry',
    'test_raw_identity_conflict_rolls_back_card_change_without_deduplication',
    'test_erased_claim_identity_cannot_be_reused_for_another_card_or_literal',
    'test_sequential_new_operations_preserve_pending_and_published_supersession',
    'test_generic_cas_and_internal_none_return_preserve_existing_statespec_rules',
)


def configure(*, admin_dsn, app_dsn):
    global _CONFIG
    for dsn, user, password in ((admin_dsn, 'postgres', 'test'),
            (app_dsn, 'spine_app', 'fictional-operation-identity')):
        value = urlparse(dsn)
        if (value.scheme != 'postgresql' or value.hostname != '127.0.0.1'
                or value.port != 9861 or value.path != '/postgres' or value.fragment
                or value.username != user or value.password != password
                or parse_qsl(value.query, keep_blank_values=True) != [('connect_timeout', '3')]):
            raise ValueError('Use only the exact fictional loopback 9861 fixture.')
    _CONFIG = admin_dsn, app_dsn


class OperationIdentityContracts(unittest.TestCase):
    def setUp(self):
        if _CONFIG is None:
            raise RuntimeError('Use the separately reviewed finite database launcher.')
        admin_dsn, app_dsn = _CONFIG
        for name, dsn in (
                ('admin', admin_dsn), ('app', app_dsn), ('reader', app_dsn),
                ('eraser', make_conninfo(app_dsn, user='operation_identity_eraser',
                                        password='fictional-operation-eraser'))):
            conn = psycopg.connect(make_conninfo(dsn, connect_timeout=3,
                options='-c statement_timeout=8000 -c lock_timeout=5000'), autocommit=True)
            setattr(self, name, conn)
            self.addCleanup(conn.close)
        self.tenant = str(uuid4())
        with tenancy.tenant_transaction(self.admin, tenant_id=self.tenant):
            self.admin.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
                "VALUES(%s,%s,'Fictional operation identity campus',true)",
                (self.tenant, 'operation-identity-'+self.tenant))
            self.admin.execute('INSERT INTO spine.case_security_fences '
                '(tenant_id,ratification_capture_complete) VALUES(%s,true)', (self.tenant,))
        for conn, role in ((self.app, 'spine_app'), (self.eraser, 'operation_identity_eraser')):
            self.assertEqual(conn.execute('SELECT current_user,rolsuper,rolbypassrls,rolcreatedb,'
                'rolcreaterole,rolreplication FROM pg_roles WHERE rolname=current_user').fetchone(),
                (role, False, False, False, False, False))
            self.assertEqual(conn.execute("SELECT count(*) FROM pg_roles WHERE "
                "(rolsuper OR rolbypassrls OR rolname='ratification_source_writer') "
                "AND pg_has_role(current_user,oid,'MEMBER')").fetchone(), (0,))
            self.assertEqual(conn.execute("SELECT relrowsecurity,relforcerowsecurity,"
                "pg_has_role(current_user,relowner,'MEMBER') FROM pg_class "
                "WHERE oid='spine.event_staging'::regclass").fetchone(), (True, True, False))
            self.assertEqual(conn.execute("SELECT current_setting('row_security')").fetchone(), ('on',))
        self.assertEqual(self.app.execute("SELECT has_table_privilege(current_user,"
            "'spine.event_staging','DELETE')").fetchone(), (False,))
        self.assertEqual(self.eraser.execute("SELECT has_table_privilege(current_user,"
            "'spine.event_staging','DELETE'),has_column_privilege(current_user,"
            "'spine.event_staging','payload','SELECT'),has_table_privilege(current_user,"
            "'spine.event_staging','INSERT')").fetchone(), (True, False, False))
        self.assertIs(producer.commit_action, apply.commit_action)
        self.assertIs(producer.enter_security_admission, fence.enter_security_admission)
        self.assertIs(apply.enter_source_write, fence.enter_source_write)

    def owned(self, conn, operation):
        with tenancy.tenant_transaction(conn, tenant_id=self.tenant):
            return operation(conn)

    def card(self, *, base='triage_review', resolve='none'):
        identity = uuid4()
        with tenancy.tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_source_write(self.admin, tenant_id=self.tenant)
            self.admin.execute('INSERT INTO spine.cards(tenant_id,card_id,base,resolve) '
                'VALUES(%s,%s,%s,%s)', (self.tenant, identity, base, resolve))
        return identity

    def act(self, conn, card, **changes):
        arguments = dict(tenant_id=self.tenant, card_id=str(card), issue_class='access.entrance',
            entity_ref='fictional-operation-space', urgency='routine', safety_adjacent=True,
            actor_ref=ACTOR, reason=REASON)
        arguments.update(changes)
        return producer.ratify(conn, **arguments)

    @staticmethod
    def payload():
        return dict(issue_class='access.entrance', entities=['fictional-operation-space'],
            urgency='routine', safety_adjacent=True, ratification_reason=REASON,
            _actor={'type': 'human', 'ref': ACTOR})

    def state(self, card, *, conn=None):
        def read(c):
            state = c.execute('SELECT base,resolve,protect FROM spine.cards '
                'WHERE tenant_id=%s AND card_id=%s', (self.tenant, card)).fetchone()
            raw = c.execute('SELECT staging_id,literal,payload,folded FROM spine.event_staging '
                'WHERE tenant_id=%s AND card_id=%s ORDER BY staging_seq', (self.tenant, card)).fetchall()
            witnesses = c.execute('SELECT staging_id,literal FROM spine.ratification_staging_sources '
                'WHERE tenant_id=%s AND card_id=%s ORDER BY staging_id', (self.tenant, card)).fetchall()
            outcomes = c.execute('SELECT count(*) FROM spine.event_staging_outcomes o '
                'JOIN spine.ratification_staging_sources w USING(tenant_id,staging_id) '
                'WHERE w.tenant_id=%s AND w.card_id=%s', (self.tenant, card)).fetchone()[0]
            return state, raw, witnesses, outcomes
        return read(conn) if conn is not None else self.owned(self.reader, read)

    def structurally_publish(self, identity):
        """Exact-source SQL fixture, not fold, chain-head or cryptographic proof."""
        with tenancy.tenant_transaction(self.app, tenant_id=self.tenant):
            fence.enter_security_admission(self.app, tenant_id=self.tenant)
            card, literal, raw = self.app.execute('SELECT card_id,literal,payload FROM '
                'spine.event_staging WHERE tenant_id=%s AND staging_id=%s FOR UPDATE',
                (self.tenant, identity)).fetchone()
            actor = raw['_actor']
            body = {key: value for key, value in raw.items() if key != '_actor'}
            blob = b'Fictional structural source association; not a verified chain'
            event, seq = self.app.execute('INSERT INTO spine.events(tenant_id,seq,card_id,literal,'
                'actor_type,actor_ref,payload,canonical_bytes,row_hash,fold_staging_id) '
                'VALUES(%s,(SELECT coalesce(max(seq),0)+1 FROM spine.events WHERE tenant_id=%s),'
                '%s,%s,%s,%s,%s,%s,%s,%s) RETURNING event_id,seq',
                (self.tenant, self.tenant, card, literal, actor['type'], actor['ref'],
                 Jsonb(body), blob, hashlib.sha256(blob).digest(), identity)).fetchone()
            self.assertEqual(self.app.execute('UPDATE spine.event_staging SET folded=true '
                'WHERE tenant_id=%s AND staging_id=%s', (self.tenant, identity)).rowcount, 1)
        return event, seq

    def test_generated_and_explicit_ids_return_the_actual_verbatim_pending_rows(self):
        for explicit in (None, uuid4()):
            with self.subTest(explicit=explicit is not None):
                card = self.card()
                options = {} if explicit is None else {'staging_id': explicit}
                returned = self.owned(self.app, lambda c: self.act(c, card, **options))
                self.assertIsInstance(returned, UUID)
                if explicit is not None:
                    self.assertEqual(returned, explicit)
                self.assertEqual(self.state(card), (
                    ('triaged', 'none', 'none'),
                    [(returned, 'claim.ratified', self.payload(), False)],
                    [(returned, 'claim.ratified')], 0))

    def test_invalid_identity_and_internal_identity_refuse_before_owner_entry(self):
        card = self.card()
        before = self.state(card)
        # Real connection deliberately has no typed owner. If either product
        # reaches its fence first, that different owner error fails this test.
        for invalid in (str(uuid4()), '', b'uuid', 1, True, object()):
            with self.subTest(type=type(invalid).__name__):
                for action in (
                        lambda: self.act(self.app, card, staging_id=invalid),
                        lambda: apply.commit_action(self.app, self.tenant, card, 'operator_ratify',
                            self.payload(), 'triage_review', literal='claim.ratified', staging_id=invalid)):
                    with self.assertRaisesRegex(TypeError, '^staging_id must be a UUID or None\\.$'):
                        action()
                    self.assertEqual(self.app.info.transaction_status, TransactionStatus.IDLE)
        with self.assertRaisesRegex(ValueError, '^An INTERNAL action has no staging identity\\.$'):
            apply.commit_action(self.app, self.tenant, card, 'resolve_ack', None,
                'active', expect_resolve='owner_assigned', staging_id=uuid4())
        self.assertEqual(self.state(card), before)

    def test_outer_commit_failure_rolls_back_returned_identity_and_same_id_can_retry(self):
        card, identity = self.card(), uuid4()
        before = self.state(card)
        returned = None
        with self.assertRaises(psycopg.Error) as failure:
            with tenancy.tenant_transaction(self.app, tenant_id=self.tenant):
                self.app.execute("SELECT set_config('application_name',"
                    "'ratification-operation-commit-refusal',true)")
                returned = self.act(self.app, card, staging_id=identity)
                self.assertEqual(returned, identity)
                self.assertEqual(self.state(card, conn=self.app)[1],
                    [(identity, 'claim.ratified', self.payload(), False)])
                self.assertEqual(self.state(card), before, 'A pending return must not leak a committed row.')
        self.assertEqual(failure.exception.sqlstate, 'PX961')
        self.assertEqual(failure.exception.diag.message_primary, 'Fictional operation outer commit refusal')
        self.assertEqual(returned, identity, 'The producer must actually return before this commit failure.')
        self.assertEqual(self.app.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(self.state(card), before)
        retry = self.owned(self.app, lambda c: self.act(c, card, staging_id=identity))
        self.assertEqual(retry, identity)
        self.assertEqual(len(self.state(card)[1]), 1)
        print('OPERATION_IDENTITY_OBSERVATION '+json.dumps({
            'kind': 'outer_commit_rollback_then_retry', 'sqlstate': failure.exception.sqlstate,
            'returned_before_commit_failure': True, 'same_identity_committed_once': True}), flush=True)

    def test_raw_identity_conflict_rolls_back_card_change_without_deduplication(self):
        first, other = self.card(), self.card()
        identity = self.owned(self.app, lambda c: self.act(c, first))
        first_before, other_before = self.state(first), self.state(other)
        for card in (first, other):
            with self.subTest(same_card=card == first):
                with self.assertRaises(psycopg.errors.UniqueViolation) as conflict:
                    self.owned(self.app, lambda c: self.act(c, card, staging_id=identity))
                self.assertEqual(conflict.exception.sqlstate, '23505')
                self.assertEqual(conflict.exception.diag.constraint_name, 'event_staging_pkey')
                self.assertEqual(self.state(first), first_before)
                self.assertEqual(self.state(other), other_before)
        self.assertEqual(self.app.info.transaction_status, TransactionStatus.IDLE)

    def test_erased_claim_identity_cannot_be_reused_for_another_card_or_literal(self):
        first, other, nonclaim = self.card(), self.card(), self.card()
        identity = self.owned(self.app, lambda c: self.act(c, first))
        before_other, before_nonclaim = self.state(other), self.state(nonclaim)
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            self.owned(self.app, lambda c: c.execute('DELETE FROM spine.event_staging '
                'WHERE staging_id=%s', (identity,)))
        count = self.owned(self.eraser, lambda c: c.execute('DELETE FROM spine.event_staging '
            'WHERE tenant_id=%s AND staging_id=%s', (self.tenant, identity)).rowcount)
        self.assertEqual(count, 1)
        erased = self.state(first)
        self.assertEqual(erased[1], [])
        self.assertEqual(erased[2], [(identity, 'claim.ratified')])
        for operation in (
                lambda c: self.act(c, other, staging_id=identity),
                lambda c: apply.commit_action(c, self.tenant, nonclaim, 'early_not_campus',
                    {'disposition': 'not_campus', 'disposition_reason': REASON,
                     '_actor': {'type': 'human', 'ref': ACTOR}}, 'triage_review', staging_id=identity)):
            with self.assertRaises(psycopg.errors.RaiseException) as conflict:
                self.owned(self.app, operation)
            self.assertEqual(conflict.exception.diag.message_primary,
                             'A captured staging identity cannot be reused')
            self.assertEqual(self.state(other), before_other)
            self.assertEqual(self.state(nonclaim), before_nonclaim)
            self.assertEqual(self.state(first), erased)
        # The ordinary old-card path also refuses unresolved erased history;
        # a fresh UUID does not discharge its debt or infer its former actor.
        with self.assertRaisesRegex(ValueError, 'cannot be classified'):
            self.owned(self.app, lambda c: self.act(c, first, staging_id=uuid4()))
        self.assertEqual(self.state(first), erased)

    def test_sequential_new_operations_preserve_pending_and_published_supersession(self):
        card = self.card()
        first = self.owned(self.app, lambda c: self.act(c, card))
        second = self.owned(self.app, lambda c: self.act(c, card, staging_id=uuid4()))
        self.assertNotEqual(first, second)
        repeated = dict(self.payload(), supersedes_seq=None)
        self.assertEqual(self.state(card)[1], [
            (first, 'claim.ratified', self.payload(), False),
            (second, 'claim.reratified', repeated, False)])
        first_event, first_seq = self.structurally_publish(first)
        second_event, second_seq = self.structurally_publish(second)
        self.assertNotEqual(first_event, second_event)
        self.assertGreater(second_seq, first_seq)
        third = self.owned(self.app, lambda c: self.act(c, card))
        self.assertEqual(len({first, second, third}), 3)
        self.assertEqual(self.state(card)[1], [
            (first, 'claim.ratified', self.payload(), True),
            (second, 'claim.reratified', repeated, True),
            (third, 'claim.reratified', dict(self.payload(), supersedes_seq=second_seq), False)])
        self.assertEqual(self.state(card)[3], 2)

    def test_generic_cas_and_internal_none_return_preserve_existing_statespec_rules(self):
        card, identity = self.card(), uuid4()
        before = self.state(card)
        with self.assertRaisesRegex(ValueError, 'expected the card'):
            self.owned(self.app, lambda c: apply.commit_action(c, self.tenant, card,
                'operator_ratify', self.payload(), 'triaged', literal='claim.ratified', staging_id=identity))
        self.assertEqual(self.state(card), before)
        with self.assertRaisesRegex(ValueError, 'is not one of them'):
            self.owned(self.app, lambda c: apply.commit_action(c, self.tenant, card,
                'operator_ratify', self.payload(), 'triage_review', literal='route.resolved', staging_id=identity))
        self.assertEqual(self.state(card), before)
        returned = self.owned(self.app, lambda c: apply.commit_action(c, self.tenant, card,
            'operator_ratify', self.payload(), 'triage_review', literal='claim.ratified', staging_id=identity))
        self.assertEqual(returned, identity)
        self.assertEqual(self.state(card)[1], [(identity, 'claim.ratified', self.payload(), False)])
        internal = self.card(base='active', resolve='owner_assigned')
        returned = self.owned(self.app, lambda c: apply.commit_action(c, self.tenant, internal,
            'resolve_ack', None, 'active', expect_resolve='owner_assigned'))
        self.assertIsNone(returned)
        self.assertEqual(self.state(internal), (('active', 'acknowledged', 'none'), [], [], 0))


def load_tests(loader, tests, pattern):
    return unittest.TestSuite(OperationIdentityContracts(name) for name in METHODS)
