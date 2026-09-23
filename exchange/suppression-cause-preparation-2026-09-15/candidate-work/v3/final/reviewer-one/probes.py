"""Independent query semantics; fictional local PostgreSQL only."""
import collections
import json
from pathlib import Path
import threading
import unittest
import uuid

import psycopg
from packages.spine.console import notice_read
from packages.spine.notify.lifecycle import resolve_notice
from packages.spine.store.fold import fold_staging
from packages.spine.tests import db_util
from packages.spine.tests import test_suppression_causes as maintained

HERE = Path(__file__).resolve().parent
TENANT, CROSS = maintained.TENANT, maintained.CROSS
KNOWN = {'no_endpoint': 'no_endpoint', 'opted_out': 'opted_out',
         'declaration_revoked': 'audience_withdrawal', 'notice_resolved': 'notice_resolved',
         'notice_expired': 'notice_expired', 'sibling_delivered': 'sibling_delivered'}


def reference(deliveries, records, tenant, card):
    """Intentionally row-oriented Python specification, independent of SQL plan."""
    groups = {}
    for notice, member, channel, state in deliveries:
        key = (notice, channel, state)
        total, causes = groups.setdefault(key, [0, collections.Counter()])
        groups[key][0] = total + 1
        if state != 'endpoint_suppressed':
            continue
        matches = []
        for rt, rc, literal, payload, folded in records:
            if folded or rt != tenant or rc != card or literal != 'delivery.endpoint_suppressed':
                continue
            if not isinstance(payload, dict):
                continue
            if not all(type(payload.get(k)) is str for k in ('notice_id', 'member_ref', 'channel')):
                continue
            if (payload['notice_id'].lower(), payload['member_ref'], payload['channel']) != (notice, member, channel):
                continue
            matches.append(payload.get('why'))
        why = matches[0] if len(matches) == 1 else None
        causes[KNOWN.get(why, 'unavailable') if type(why) is str else 'unavailable'] += 1
    return {key: (total, dict(causes)) for key, (total, causes) in groups.items()}


class IndependentSemantics(unittest.TestCase):
    setUpClass = classmethod(maintained.CauseProjection.setUpClass.__func__)
    tearDownClass = classmethod(maintained.CauseProjection.tearDownClass.__func__)
    _card = maintained.CauseProjection._card
    _drafted = maintained.CauseProjection._drafted
    _approved = maintained.CauseProjection._approved
    _row = maintained.CauseProjection._row
    _stage = maintained.CauseProjection._stage
    _read = maintained.CauseProjection._read
    _causes = maintained.CauseProjection._causes

    def raw(self, card, tenant=TENANT):
        rows = self.conn.execute(notice_read._DELIVERIES, {'t': tenant, 'c': card}).fetchall()
        return {(str(n), channel, state): (total, {c['cause']: c['count'] for c in causes})
                for n, channel, state, total, causes in rows}

    def test_differential_240_deliveries_13_record_patterns_before_and_after_real_fold(self):
        card, notice = self._approved()
        other_card, other_notice = self._approved()
        deliveries, records = [], []
        channels = ['sms', 'email', 'push', 'voice', 'in_app']
        states = ['endpoint_suppressed'] * 5 + ['queued', 'sending', 'gateway_accepted', 'failed']
        causes = list(KNOWN)
        def add(payload, *, tenant=TENANT, target=card, folded=False, literal='delivery.endpoint_suppressed'):
            self.conn.execute('INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload,folded) VALUES(%s,%s,%s,%s,%s)',
                              (tenant, target, literal, json.dumps(payload), folded))
            records.append((tenant, target, literal, payload, folded))
        for i in range(240):
            member, channel, state = f'fictional-differential-{i}', channels[i % 5], states[i % 9]
            self._row(notice, member=member, channel=channel, state=state)
            deliveries.append((notice, member, channel, state))
            payload = {'notice_id': notice, 'member_ref': member, 'channel': channel,
                       'why': causes[i % len(causes)], '_actor': {'type': 'system_job', 'ref': 'fictional-differential'}}
            branch = i % 13
            if branch == 0:
                continue
            if branch == 1:
                add({**payload, 'notice_id': notice.upper()})
            elif branch == 2:
                add({**payload, 'why': 'OPTED_OUT'})
            elif branch == 3:
                add({**payload, 'why': ['opted_out']})
            elif branch == 4:
                add(payload); add(payload)
            elif branch == 5:
                add(payload); add({**payload, 'why': None})
            elif branch == 6:
                add({**payload, 'member_ref': member.upper()})
            elif branch == 7:
                add({**payload, 'notice_id': [notice]})
            elif branch == 8:
                add({**payload, 'channel': [channel]})
            elif branch == 9:
                add(payload, folded=True)
            elif branch == 10:
                add({**payload, 'channel': channel.upper()})
            elif branch == 11:
                add(payload, tenant=CROSS); add(payload, target=other_card)
                add({**payload, 'notice_id': other_notice})
            else:
                add(payload, literal='notice.resolved')
        want = reference(deliveries, records, TENANT, card)
        self.assertEqual(self.raw(card), want)
        public = self._read(card).model_dump_json()
        self.assertNotIn('fictional-differential-', public)
        self.assertEqual(sum(total for total, _ in want.values()), 240)
        folded = fold_staging(self.conn, tenant_id=TENANT)
        self.assertGreater(folded['sealed'], 100)
        # Moving records from unfolded staging into events changes no grain.
        self.assertEqual(self.raw(card), want)
        self.assertEqual(self.raw(other_card), {})

    def test_json_member_string_impostors_do_not_match_or_poison_real_string_record(self):
        card, notice = self._approved()
        values = [True, False, 7, 7.25, {}, [], ['x'], None]
        for value in values:
            member = json.dumps(value, separators=(',', ':'))
            self._row(notice, member=member)
            self._stage(card, notice, member, patch={'member_ref': value})
        self.assertEqual(self._causes(card), {'unavailable': len(values)})
        for value in values:
            self._stage(card, notice, json.dumps(value, separators=(',', ':')), 'no_endpoint')
        self.assertEqual(self._causes(card), {'no_endpoint': len(values)})

    def test_case_and_unicode_near_misses_remain_distinct(self):
        card, notice = self._approved()
        member = 'fictional-Caf\u00e9'
        self._row(notice, member=member)
        for spelling in ['{' + notice + '}', notice.replace('-', ''), ' ' + notice, notice + '\n']:
            self._stage(card, spelling, member, 'opted_out')
        for spelling in [member.lower(), 'fictional-Cafe\u0301', member + ' ']:
            self._stage(card, notice, spelling, 'opted_out')
        self._stage(card, notice, member, channel='SMS')
        self._stage(card, notice, member, patch={'channel': {'channel': 'sms'}})
        self.assertEqual(self._causes(card), {'unavailable': 1})
        self._stage(card, notice.upper(), member, 'sibling_delivered')
        self.assertEqual(self._causes(card), {'sibling_delivered': 1})

    def test_sealed_plus_unfolded_malformed_why_is_ambiguous_not_minimum_known_cause(self):
        card, notice = self._approved()
        _, member = self._row(notice)
        self._stage(card, notice, member, 'opted_out')
        self.assertGreater(fold_staging(self.conn, tenant_id=TENANT)['sealed'], 0)
        self.assertEqual(self._causes(card), {'opted_out': 1})
        self._stage(card, notice.upper(), member, why={'not': 'a string'})
        self.assertEqual(self._causes(card), {'unavailable': 1})
        fold_staging(self.conn, tenant_id=TENANT)
        self.assertEqual(self._causes(card), {'unavailable': 1})

    def test_jsonb_duplicate_keys_are_stored_value_semantics_not_wire_history(self):
        card, notice = self._approved()
        _, member = self._row(notice)
        # PostgreSQL jsonb discards earlier duplicate keys. The reader is not a
        # parser/verifier of original submitted JSON bytes and cannot detect them.
        payload = '{"notice_id":' + json.dumps(notice) + ',"member_ref":' + json.dumps(member) + ',"channel":"sms","why":"opted_out","why":"future-cause"}'
        self.conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(%s,%s,'delivery.endpoint_suppressed',%s)", (TENANT, card, payload))
        self.assertEqual(self._causes(card), {'unavailable': 1})
        self.assertEqual(self.conn.execute("SELECT payload->>'why' FROM spine.event_staging WHERE card_id=%s AND literal='delivery.endpoint_suppressed'", (card,)).fetchone()[0], 'future-cause')

    def _paused_ending(self, *, rollback):
        card, notice = self._approved()
        self.conn.execute("UPDATE spine.notices SET state='notice_active',expiry=now()+interval '1 day' WHERE notice_id=%s", (notice,))
        self._row(notice, state='queued')
        entered, release = threading.Event(), threading.Event()
        errors, results = [], []
        class Cursor:
            def __init__(self, cur): self.cur = cur
            def __enter__(self): self.cur.__enter__(); return self
            def __exit__(self, *args): return self.cur.__exit__(*args)
            def __getattr__(self, name): return getattr(self.cur, name)
            def execute(self, query, params=None):
                query_text = str(query)
                if "'delivery.endpoint_suppressed',%s)" in query_text:
                    self.cur.execute(query, params)
                    # Both row transition and matching cause now exist only in
                    # this writer's open transaction; no query text is replaced.
                    entered.set()
                    if not release.wait(10): raise RuntimeError('bounded writer pause expired')
                    if rollback: raise RuntimeError('fictional rollback after cause insert')
                    return self.cur
                return self.cur.execute(query, params)
        class Connection:
            def __init__(self, conn): self.conn = conn
            def __getattr__(self, name): return getattr(self.conn, name)
            def cursor(self, *args, **kwargs): return Cursor(self.conn.cursor(*args, **kwargs))
        def run():
            try:
                with psycopg.connect(db_util.DSN, autocommit=True) as conn:
                    conn.execute("SET statement_timeout='8s'")
                    conn.execute("SELECT set_config('app.tenant_id',%s,false)", (TENANT,))
                    results.append(resolve_notice(Connection(conn), tenant_id=TENANT, notice_id=notice,
                                   actor_ref='fictional-operator', reason='fictional review cancellation'))
            except BaseException as exc: errors.append(exc)
        worker = threading.Thread(target=run)
        worker.start()
        try:
            self.assertTrue(entered.wait(10), 'actual cancellation did not reach its inserted cause')
            for _ in range(3):
                self.assertEqual(self.raw(card), {(notice, 'sms', 'queued'): (1, {})})
        finally:
            release.set(); worker.join(10)
        self.assertFalse(worker.is_alive())
        if rollback:
            self.assertEqual(len(errors), 1)
            self.assertIn('fictional rollback', str(errors[0]))
            self.assertEqual(results, [])
            self.assertEqual(self.raw(card), {(notice, 'sms', 'queued'): (1, {})})
            self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE card_id=%s AND literal='delivery.endpoint_suppressed'", (card,)).fetchone()[0], 0)
        else:
            self.assertEqual(errors, [])
            self.assertEqual(results[0]['held_rows_withdrawn'], 1)
            self.assertEqual(self.raw(card), {(notice, 'sms', 'endpoint_suppressed'): (1, {'notice_resolved': 1})})

    def test_actual_cancellation_visibility_has_no_half_transition(self):
        self._paused_ending(rollback=False)

    def test_actual_cancellation_rollback_does_not_leak_cause(self):
        self._paused_ending(rollback=True)

    def test_empty_needed_skips_history_and_64kb_work_mem_keeps_results(self):
        with self.conn.transaction(force_rollback=True):
            self.conn.execute("SET LOCAL work_mem='64kB'")
            self.conn.execute('SET LOCAL jit=off')
            self.conn.execute("SET LOCAL statement_timeout='8s'")
            card, notice = self._approved()
            self.conn.execute("INSERT INTO spine.delivery_projections(tenant_id,notice_id,recipient_ref,channel,state) SELECT %s,%s,'fictional-plan-'||i,'sms','queued' FROM generate_series(1,256) i", (TENANT, notice))
            self.conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) SELECT %s,%s,'delivery.endpoint_suppressed',jsonb_build_object('notice_id',%s::text,'member_ref','fictional-plan-'||i,'channel','sms','why','opted_out') FROM generate_series(1,8192) i", (TENANT, card, notice))
            for table in ['events', 'event_staging', 'delivery_projections', 'notices']:
                self.conn.execute('ANALYZE spine.' + table)
            def plan(label):
                out = self.conn.execute('EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON, TIMING FALSE) ' + notice_read._DELIVERIES, {'t': TENANT, 'c': card}).fetchone()[0][0]
                dest = HERE / ('plan-' + label + '.json')
                self.assertFalse(dest.exists())
                dest.write_text(json.dumps(out, indent=2) + '\n')
                return out
            empty = plan('empty-needed-64kb')
            def walk(node):
                yield node
                for child in node.get('Plans', []): yield from walk(child)
            history = [n for n in walk(empty['Plan']) if n.get('Relation Name') in ('events', 'event_staging')]
            self.assertTrue(history)
            self.assertTrue(all(n['Actual Loops'] == 0 for n in history))
            self.assertEqual(self.raw(card), {(notice, 'sms', 'queued'): (256, {})})
            self.conn.execute("UPDATE spine.delivery_projections SET state='endpoint_suppressed' WHERE notice_id=%s", (notice,))
            nonempty = plan('256-needed-8192-history-64kb')
            self.assertEqual(self.raw(card), {(notice, 'sms', 'endpoint_suppressed'): (256, {'opted_out': 256})})
            evidence = [n for n in walk(nonempty['Plan']) if n.get('Subplan Name') == 'CTE evidence']
            self.assertEqual(len(evidence), 1)
            self.assertEqual(evidence[0]['Actual Rows'], 256)
