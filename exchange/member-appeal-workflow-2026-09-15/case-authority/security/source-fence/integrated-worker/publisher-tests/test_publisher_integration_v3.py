"""Real receipt publisher plus current human producer/consumer, fictional PG only.

The frozen v3 human module supplies unchanged fixture helpers. Its nine methods
are not selected. No product callable or SQL result is replaced. Prepared only.
"""
from contextlib import contextmanager
from datetime import timedelta
import hashlib
import json
import sys
from types import CodeType
import unittest
from urllib.parse import parse_qsl, urlparse

import psycopg
from psycopg.pq import TransactionStatus
from psycopg.types.json import Jsonb
import ratification_fixture_v3 as fixture
from packages.spine import tenancy, worker
from packages.spine.reasons import has_visible_character
from packages.spine.store import fold, fold_receipts

_CONFIG = None
FIRST = '00000000-0000-4000-8000-000000009581'
POISON = '00000000-0000-4000-8000-000000009582'
LAST = '00000000-0000-4000-8000-000000009583'
CANCEL_IDS = tuple('00000000-0000-4000-8000-' + str(n).zfill(12) for n in (9681, 9682, 9683))
LATE_NOTICE = 'FICTIONAL-PUBLISHER-LATE-FAULT-PRECONDITIONS'
METHODS = (
    'test_actual_producer_seal_chain_and_human_tail_once',
    'test_publisher_tenant_and_permission_boundaries_preserve_pending_work',
    'test_real_poison_and_explicit_machine_actor_do_not_authorize_old_claims',
    'test_late_real_association_error_and_cancellation_roll_back_whole_batch',
    'test_outer_rollback_and_other_connection_visibility_remain_honest',
    'test_actual_pending_share_and_publisher_orders_commit_or_rollback',
    'test_opposing_two_row_orders_serialize_without_database_deadlock',
    'test_waited_source_values_determine_publication_order',
)


def configure(*, admin_dsn, app_dsn):
    global _CONFIG
    for dsn, user, password in ((admin_dsn, 'postgres', 'test'),
            (app_dsn, 'spine_app', 'fictional-integrated-ratification')):
        value = urlparse(dsn)
        if (value.scheme != 'postgresql' or value.hostname != '127.0.0.1'
                or value.port != 9855 or value.path != '/postgres' or value.fragment
                or value.username != user or value.password != password
                or parse_qsl(value.query, keep_blank_values=True) != [('connect_timeout', '3')]):
            raise ValueError('Only exact fictional loopback 9855 credentials are admitted.')
    _CONFIG = admin_dsn, app_dsn
    # Explicit fixture-only configuration reuse. The inherited 9851 configure
    # and all original nine methods are unchanged and are not invoked here.
    fixture._CONFIG = _CONFIG


class ForbiddenPublisherExecution(BaseException):
    pass


class PublisherIntegrationContracts(fixture.RatificationIntegrationContracts):
    def setUp(self):
        if _CONFIG is None or fixture._CONFIG != _CONFIG:
            raise RuntimeError('Use the separately reviewed publisher launcher.')
        super().setUp()
        self.assertIs(worker.fold_staging, fold.fold_staging)
        self.assertIs(fold.FoldOutcomeWriteFailed, fold_receipts.FoldOutcomeWriteFailed)
        self.assertEqual(self.app.execute("SELECT count(*) FROM pg_roles WHERE "
            "(rolsuper OR rolbypassrls OR rolname='ratification_source_writer') "
            "AND pg_has_role(current_user,oid,'MEMBER')").fetchone(), (0,))
        rows = self.app.execute("SELECT relname,relrowsecurity,relforcerowsecurity,"
            "pg_has_role(current_user,relowner,'MEMBER') FROM pg_class WHERE oid IN "
            "('spine.events'::regclass,'spine.event_staging'::regclass,"
            "'spine.event_staging_outcomes'::regclass,'spine.chain_state'::regclass) ORDER BY relname").fetchall()
        self.assertEqual(rows, [(n, True, True, False) for n in
            ('chain_state', 'event_staging', 'event_staging_outcomes', 'events')])

    @contextmanager
    def publisher_calls(self, *, seal=False):
        functions = [fold.fold_staging, fold._canonical, has_visible_character,
                     tenancy.assert_session_tenant, tenancy._canonical,
                     fold_receipts.resolve_fold_receipt]
        if seal:
            functions.append(worker._seal)
        allowed = set()
        def admit(code):
            allowed.add(code)
            for value in code.co_consts:
                if isinstance(value, CodeType): admit(value)
        for function in functions: admit(function.__code__)
        previous, trace = sys.getprofile(), sys.gettrace()
        self.assertIsNone(previous); self.assertIsNone(trace)
        forbidden, calls = [], []
        def profile(frame, event, arg):
            if event != 'call': return
            module = frame.f_globals.get('__name__', '')
            if module.startswith('packages.spine.') or module == 'appeal_security_fence':
                if frame.f_code not in allowed:
                    forbidden.append(module + '.' + frame.f_code.co_name)
                    raise ForbiddenPublisherExecution(forbidden[-1])
                calls.append(frame.f_code.co_name)
        sys.setprofile(profile)
        try:
            yield calls
            self.assertIs(sys.getprofile(), profile)
            self.assertIs(sys.gettrace(), trace)
        finally:
            sys.setprofile(previous)
            self.assertEqual(forbidden, [])

    def actual_fold(self, conn=None):
        with self.publisher_calls() as calls:
            result = fold.fold_staging(conn or self.legacy, tenant_id=self.tenant)
        self.assertEqual(calls.count('fold_staging'), 1)
        return result

    def binding(self, identity, *, card=None, literal=None, actor=None):
        row = self.owned(self.app, lambda c: c.execute(
            'SELECT card_id::text,literal,payload FROM spine.event_staging '
            'WHERE tenant_id=%s AND staging_id=%s', (self.tenant, identity)).fetchone())
        self.assertIsNotNone(row)
        return fold_receipts.FoldBinding(identity, card or row[0], literal or row[1],
                                        row[2].get('_actor') if actor is None else actor)

    def receipt(self, binding, conn=None):
        with self.publisher_calls():
            return fold_receipts.resolve_fold_receipt(conn or self.legacy,
                tenant_id=self.tenant, binding=binding)

    def store_snapshot(self):
        tables = ('events', 'event_staging', 'staging_quarantine',
                  'event_staging_outcomes', 'chain_state')
        def read(c):
            return {table: c.execute('SELECT to_jsonb(t) FROM spine.' + table +
                ' t WHERE tenant_id=%s ORDER BY to_jsonb(t)::text', (self.tenant,)).fetchall()
                for table in tables}
        return self.owned(self.observer, read)

    def assert_chain(self):
        def read(c):
            rows = c.execute('SELECT event_id::text,seq,card_id::text,literal,actor_type,actor_ref,'
                'payload,canonical_bytes,prev_hash,row_hash,fold_staging_id::text FROM spine.events '
                'WHERE tenant_id=%s ORDER BY seq', (self.tenant,)).fetchall()
            head = c.execute('SELECT head_seq,head_hash FROM spine.chain_state WHERE tenant_id=%s',
                             (self.tenant,)).fetchone()
            outcomes = c.execute('SELECT staging_id::text,event_id::text FROM spine.event_staging_outcomes '
                'WHERE tenant_id=%s AND event_id IS NOT NULL', (self.tenant,)).fetchall()
            return rows, head, dict(outcomes)
        rows, head, outcomes = self.owned(self.observer, read)
        previous = b''
        for number, row in enumerate(rows, 1):
            event, seq, card, literal, kind, actor, body, canonical, old, digest, origin = row
            self.assertEqual(seq, number)
            expected = json.dumps(dict(tenant_id=self.tenant, seq=seq, card_id=card,
                literal=literal, actor={'type':kind, 'ref':actor}, payload=body),
                sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()
            self.assertEqual(bytes(canonical), expected)
            self.assertEqual(bytes(old) if old is not None else b'', previous)
            self.assertEqual(bytes(digest), hashlib.sha256(previous + expected).digest())
            self.assertIsNotNone(origin); self.assertEqual(outcomes[origin], event)
            previous = bytes(digest)
        self.assertIsNotNone(head)
        self.assertEqual(head[0], len(rows))
        self.assertEqual(bytes(head[1]) if head[1] is not None else b'', previous)
        return rows

    def test_actual_producer_seal_chain_and_human_tail_once(self):
        card = self.card()
        first = self.stage_actual(card, actor='  fictional-publisher-keeper  ')
        second = self.stage_actual(card)
        self.assertEqual(second[2]['supersedes_seq'], None)
        binding = self.binding(first[0])
        self.assertEqual(self.receipt(binding), {'status':'pending'})
        with self.observed(): pending = self.queue()
        self.assertEqual((pending['routed'], pending['drafted']), (0, 0))
        with self.publisher_calls(seal=True) as calls:
            sealed = worker._seal(self.legacy, tenant_id=self.tenant, sign=None)
        self.assertEqual(calls.count('fold_staging'), 1)
        self.assertEqual(sealed, {'sealed':2, 'quarantined':0, 'anchored':0,
            'anchoring':'unconfigured', 'card_verification':'unconfigured',
            'tenant_anchored':0, 'tenant_anchoring':'unconfigured'})
        rows = self.assert_chain()
        self.assertEqual([r[10] for r in rows], [first[0], second[0]])
        self.assertEqual(rows[0][4:6], ('human', '  fictional-publisher-keeper  '))
        self.assertEqual(self.receipt(binding), {'status':'sealed', 'event_id':rows[0][0]})
        third = self.stage_actual(card)
        self.assertEqual(third[2]['supersedes_seq'], rows[-1][1])
        with self.observed(): self.assertTrue(self.selected(card)['deferred'])
        self.assertEqual(self.actual_fold(), {'sealed':1, 'quarantined':0})
        newest = self.assert_chain()[-1]
        with self.observed(): routed = self.queue()
        self.assertEqual((routed['routed'], routed['drafted'], routed['failures']), (1, 1, []))
        self.assertEqual(routed['ratifications'], [dict(card_id=card, event_id=newest[0], seq=newest[1], literal=newest[3])])
        after = self.state(card); self.assertEqual(after[4], (1, 1, 1))
        with self.observed(): again = self.queue()
        self.assertEqual((again['routed'], again['drafted']), (0, 0))
        self.assertEqual(self.state(card), after); self.assert_idle()

    def test_publisher_tenant_and_permission_boundaries_preserve_pending_work(self):
        card = self.card(); identity, _, _ = self.stage_actual(card)
        binding = self.binding(identity); before = self.store_snapshot()
        self.assertFalse(self.metadata.execute("SELECT has_table_privilege(current_user,"
            "'spine.chain_state','INSERT')").fetchone()[0])
        with self.held(self.metadata, self.tenant):
            with self.assertRaises(psycopg.errors.InsufficientPrivilege) as denied:
                self.actual_fold(self.metadata)
            self.assertEqual(denied.exception.sqlstate, '42501')
        self.assertEqual(self.store_snapshot(), before)
        foreign = self.new_tenant(covered=True)
        self.legacy.execute("SELECT set_config('app.tenant_id',%s,false)", (foreign,))
        try:
            with self.assertRaises(psycopg.errors.InsufficientPrivilege): self.actual_fold()
            with self.assertRaises(ValueError): self.receipt(binding)
        finally:
            self.legacy.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
        self.assertEqual(self.store_snapshot(), before)
        self.assertEqual(self.receipt(binding), {'status':'pending'})
        self.assertEqual(self.actual_fold(), {'sealed':1, 'quarantined':0})
        self.assert_chain(); self.assertEqual(self.receipt(binding)['status'], 'sealed')

    def test_real_poison_and_explicit_machine_actor_do_not_authorize_old_claims(self):
        card = self.card(); self.stage_actual(card); self.actual_fold()
        poisoned = self.raw(card, actor=None, literal='claim.reratified')
        binding = self.binding(poisoned)
        self.assertEqual(self.actual_fold(), {'sealed':0, 'quarantined':1})
        self.assertEqual(self.receipt(binding)['status'], 'quarantined')
        with self.observed(): selected = self.selected(card)
        self.assertEqual(selected['defer_reason'], 'unpublished_ratification')
        self.assertEqual(self.state(card)[4], (0, 0, 0))
        with self.assertRaisesRegex(ValueError, 'cannot be classified'): self.stage_actual(card)
        other = self.card(base='triaged')
        identity = self.raw(other, actor={'type':'system_job', 'ref':'fictional-explicit-machine'})
        self.assertEqual(self.actual_fold(), {'sealed':1, 'quarantined':0})
        machine = self.assert_chain()[-1]
        self.assertEqual((machine[10], machine[4], machine[5]), (identity, 'system_job', 'fictional-explicit-machine'))
        with self.observed(): selected = self.selected(other, metadata=True)
        self.assertEqual(selected['defer_reason'], 'ratification_actor_unestablished')
        with self.observed(): answer = self.queue()
        self.assertEqual((answer['routed'], answer['drafted']), (0, 0))

    def test_late_real_association_error_and_cancellation_roll_back_whole_batch(self):
        for mode in ('error', 'cancel'):
            with self.subTest(mode=mode):
                # Separate tenants and globally unique staging IDs isolate both modes.
                self.tenant = self.new_tenant(covered=True)
                self.legacy.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
                card = self.card()
                first, poison, last = (FIRST, POISON, LAST) if mode == 'error' else CANCEL_IDS
                with self.held(self.app, self.tenant):
                    for identity, literal, actor in ((first, 'notice.drafted', {'type':'system_job','ref':'fictional-publisher'}),
                            (poison, 'notice.approved', None), (last, 'notice.drafted', {'type':'system_job','ref':'fictional-publisher'})):
                        body = {'fixture':'fictional publisher batch'}
                        if actor is not None: body['_actor'] = actor
                        self.app.execute('INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload) '
                            'VALUES(%s,%s,%s,%s,%s)', (identity, self.tenant, card, literal, Jsonb(body)))
                before = self.store_snapshot(); notices = []
                handler = lambda d: notices.append(d.message_primary)
                self.legacy.add_notice_handler(handler)
                self.legacy.execute("SELECT set_config('application_name',%s,false)", ('publisher-late-' + mode,))
                try:
                    with self.assertRaises(fold_receipts.FoldOutcomeWriteFailed) as raised: self.actual_fold()
                    self.assertEqual(raised.exception.__cause__.sqlstate, 'P0F01')
                    self.assertEqual(notices, [LATE_NOTICE])
                finally:
                    self.legacy.remove_notice_handler(handler)
                    self.legacy.execute("SELECT set_config('application_name','publisher-retry',false)")
                self.assertEqual(self.store_snapshot(), before)
                self.assertEqual(self.legacy.info.transaction_status, TransactionStatus.IDLE)
                self.assertEqual(self.actual_fold(), {'sealed':2, 'quarantined':1})
                self.assertEqual(len(self.assert_chain()), 2)
                self.record('publisher_batch_rollback', mode=mode, exact_late_preconditions=True,
                            sqlstate='P0F01', rollback_exact=True, retry_sealed=2, retry_quarantined=1)

    def test_outer_rollback_and_other_connection_visibility_remain_honest(self):
        card = self.card(); identity, _, _ = self.stage_actual(card)
        binding = self.binding(identity); before = self.store_snapshot()
        with self.held(self.app, self.tenant, commit=False):
            self.assertEqual(self.actual_fold(self.app), {'sealed':1, 'quarantined':0})
            self.assertEqual(self.receipt(binding, self.app)['status'], 'sealed')
            self.assertEqual(self.receipt(binding), {'status':'pending'})
        self.assertEqual(self.store_snapshot(), before)
        with self.observed(): self.assertTrue(self.selected(card)['deferred'])
        self.assertEqual(self.actual_fold(), {'sealed':1, 'quarantined':0})
        self.assertEqual(self.receipt(binding)['status'], 'sealed'); self.assert_chain()

    def permitted_producer_result(self, job, card, before_sources):
        self.assertTrue(job.done.wait(5)); job.thread.join(1)
        self.assertFalse(job.thread.is_alive())
        if job.error is not None:
            # A waited-for publisher can invalidate the producer's statement
            # snapshot. Conservative ValueError is lawful; a DB error is not.
            self.assertIs(type(job.error), ValueError)
            self.assertIn('cannot be classified', str(job.error))
            self.assertEqual(len(self.state(card)[3]), before_sources)
            self.stage_actual(card)  # Fresh read after a proven no-act refusal.
            disposition = 'refused_then_fresh_act'
        else:
            self.assertEqual(job.result, 'committed')
            disposition = 'committed'
        self.assertEqual(len(self.state(card)[3]), before_sources + 1)
        return disposition

    def test_actual_pending_share_and_publisher_orders_commit_or_rollback(self):
        for first in ('producer', 'publisher'):
            for commit in (True, False):
                with self.subTest(first=first, commit=commit):
                    # Each schedule gets a clean tenant and only its one card.
                    self.tenant = self.new_tenant(covered=True)
                    self.legacy.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
                    card = self.card(); identity, _, _ = self.stage_actual(card)
                    def publish_job(c, job):
                        with tenancy.tenant_transaction(c, tenant_id=self.tenant): return self.actual_fold(c)
                    def ratify_job(c, job):
                        with tenancy.tenant_transaction(c, tenant_id=self.tenant): self.ratify(c, card)
                        return 'committed'
                    with self.held(self.app, self.tenant, commit=commit):
                        if first == 'producer': self.ratify(self.app, card)
                        else: self.actual_fold(self.app)
                        waiting = self.start(publish_job if first == 'producer' else ratify_job)
                        self.blocked(waiting, self.app.info.backend_pid,
                                     schedule={'first':first, 'commit':commit, 'real_publisher':True})
                    if first == 'producer':
                        self.assertEqual(self.finish(waiting), {'sealed':1, 'quarantined':0})
                        self.assertEqual(len(self.state(card)[3]), 2 if commit else 1)
                    else:
                        self.permitted_producer_result(waiting, card, 1)
                    remaining = self.actual_fold()
                    self.assertEqual(remaining['quarantined'], 0)
                    self.assertEqual(len(self.assert_chain()), len(self.state(card)[3]))
                    with self.observed(): self.assertFalse(self.selected(card)['deferred'])
                    self.record('publisher_share_schedule', first=first, commit=commit,
                                source_count=len(self.state(card)[3]), all_published=True)

    def blocked_by_one_of(self, job, owners, *, schedule, query_prefix=None):
        # PostgreSQL may report the row holder or a preceding tuple-lock waiter.
        # Either real edge in this exact chain is valid; B is proved separately.
        deadline, throttle = fixture.time.monotonic() + 3, fixture.threading.Event()
        while fixture.time.monotonic() < deadline:
            row = self.observer.execute('SELECT pg_blocking_pids(pid),wait_event_type,wait_event,query '
                'FROM pg_stat_activity WHERE pid=%s', (job.pid,)).fetchone()
            if row and set(row[0]) & set(owners):
                self.assertEqual(row[1], 'Lock')
                # pg_stat_activity defaults to 1024 captured bytes. The actual
                # FOR SHARE lies beyond that; identify its bound leading CTE.
                prefix = query_prefix or ("WITH pending AS MATERIALIZED ( SELECT s.staging_id, "
                          "CASE WHEN jsonb_typeof(s.payload->'_actor') = 'object'")
                self.assertTrue(' '.join(row[3].split()).startswith(prefix))
                self.record('blocked', schedule=schedule, waiting_pid=job.pid,
                            permitted_owners=list(owners), blockers=row[0], wait_event=row[2])
                return
            self.assertFalse(job.done.is_set(), 'Required wait chain absent: ' + repr(job.error))
            throttle.wait(.02)
        self.fail('PostgreSQL did not establish the required row/queue wait chain.')

    def test_opposing_two_row_orders_serialize_without_database_deadlock(self):
        card = self.card(); one = self.stage_actual(card); two = self.stage_actual(card)
        a, b = sorted((one[0], two[0]), reverse=True)
        # Fixture-only clocks require publication A→B while ratifier locks B→A.
        self.owned(self.app, lambda c: c.execute('UPDATE spine.event_staging SET created_at=CASE '
            'WHEN staging_id=%s THEN %s ELSE %s END WHERE staging_id=ANY(%s::uuid[])',
            (a, fixture.NOW, fixture.NOW + timedelta(seconds=1), [a, b])))
        def publisher(c, job):
            with tenancy.tenant_transaction(c, tenant_id=self.tenant): return self.actual_fold(c)
        def ratifier(c, job):
            with tenancy.tenant_transaction(c, tenant_id=self.tenant): self.ratify(c, card)
            return 'committed'
        def probe_b(c, job):
            with tenancy.tenant_transaction(c, tenant_id=self.tenant):
                c.execute('SELECT staging_id FROM spine.event_staging WHERE tenant_id=%s '
                    'AND staging_id=%s FOR UPDATE', (self.tenant, b)).fetchone()
            return 'acquired'
        with self.held(self.app, self.tenant):
            self.app.execute('SELECT staging_id FROM spine.event_staging WHERE tenant_id=%s '
                'AND staging_id=%s FOR UPDATE', (self.tenant, a)).fetchone()
            publishing = self.start(publisher)
            self.blocked(publishing, self.app.info.backend_pid, schedule={'phase':'fold_waits_A'})
            ratifying = self.start(ratifier)
            self.blocked_by_one_of(ratifying, (self.app.info.backend_pid, publishing.pid),
                                   schedule={'phase':'ratifier_pending_wait'})
            probe = self.start(probe_b)
            # Observe either implementation's actual B-wait blocker. The outcome
            # obligations below are identical for the failed baseline and cure.
            self.blocked_by_one_of(probe, (publishing.pid, ratifying.pid),
                schedule={'phase':'actual_B_blocker'},
                query_prefix='SELECT staging_id FROM spine.event_staging WHERE tenant_id=')
            self.assertTrue(self.observer.execute('SELECT pg_cancel_backend(%s)', (probe.pid,)).fetchone()[0])
            self.finish(probe, error=psycopg.errors.QueryCanceled)
        # Never accept or xfail a 40P01/lock timeout. A source-visibility refusal
        # may be truthful, but must make no new act and allow a fresh read.
        result = self.finish(publishing)
        self.assertEqual(result, {'sealed':2, 'quarantined':0})
        disposition = self.permitted_producer_result(ratifying, card, 2)
        self.assertEqual(self.actual_fold(), {'sealed':1, 'quarantined':0})
        rows = self.assert_chain()
        self.assertEqual(len(rows), 3)
        self.assertEqual([row[10] for row in rows[:2]], [a, b])
        with self.observed(): self.assertFalse(self.selected(card)['deferred'])
        self.record('opposing_order_serialization', publisher='committed', producer=disposition,
                    no_database_deadlock=True, source_count=3)


    def test_waited_source_values_determine_publication_order(self):
        card = self.card(); one = self.stage_actual(card); two = self.stage_actual(card)
        a, b = sorted((one[0], two[0]))
        self.owned(self.app, lambda c: c.execute('UPDATE spine.event_staging SET created_at=CASE '
            'WHEN staging_id=%s THEN %s ELSE %s END WHERE staging_id=ANY(%s::uuid[])',
            (a, fixture.NOW, fixture.NOW + timedelta(seconds=1), [a, b])))
        def publisher(c, job):
            with tenancy.tenant_transaction(c, tenant_id=self.tenant): return self.actual_fold(c)
        with self.held(self.app, self.tenant):
            # Both implementations sort A first in their initial snapshot. The
            # real locking read must return its changed clock and actor on wake.
            self.app.execute("UPDATE spine.event_staging SET created_at=%s, "
                "payload=jsonb_set(payload,'{_actor,ref}',to_jsonb(%s::text)) "
                "WHERE tenant_id=%s AND staging_id=%s",
                (fixture.NOW + timedelta(seconds=2), 'fictional-refreshed-keeper', self.tenant, a))
            publishing = self.start(publisher)
            self.blocked(publishing, self.app.info.backend_pid,
                         schedule={'phase':'publisher_waits_for_actual_source_edit'})
        self.assertEqual(self.finish(publishing), {'sealed':2, 'quarantined':0})
        rows = self.assert_chain()
        self.assertEqual([row[10] for row in rows], [b, a])
        self.assertEqual((rows[-1][4], rows[-1][5]), ('human', 'fictional-refreshed-keeper'))
        self.assertEqual(self.actual_fold(), {'sealed':0, 'quarantined':0})
        self.record('waited_source_publication', current_actor=True,
                    current_clock_order=True, sealed_once=True)


def load_tests(loader, standard_tests, pattern):
    # Intentionally select only this exact successor inventory. The inherited nine
    # structural tests retain their own frozen suite and historical evidence.
    return unittest.TestSuite(PublisherIntegrationContracts(name) for name in METHODS)
