"""Independent boundary regressions, prepared only; no full worker import.

The future instrument supplies exact selected logger AST nodes as
beat_log_privacy. Inputs below are boundary fixtures, not simulated database,
delivery, restore-reach or provider execution.
"""
import json
import logging
import unittest

import beat_log_privacy as subject


PRIVATE = 'fictional-private-member-555-0107@example.edu'
DETAIL = 'fictional private suppression detail 555-0113'
MAXIMUM = (1 << 63) - 1


class Capture(logging.Handler):
    def __init__(self):
        super().__init__()
        self.records = []
        self.messages = []

    def emit(self, record):
        self.records.append(record)
        self.messages.append(self.format(record))


class Hostile:
    def __init__(self, touches):
        self.touches = touches

    def fail(self, *args, **kwargs):
        self.touches.append('hostile operation')
        raise AssertionError('An opaque value was inspected or coerced.')

    __str__ = __repr__ = __bool__ = __int__ = __float__ = __index__ = fail
    __iter__ = __len__ = __getitem__ = __eq__ = fail


class CollisionKey(Hostile):
    def __hash__(self):
        # Constructing the single-key dict is lawful. Looking up the safe
        # string "errors" would invoke this object's hostile equality.
        return hash('errors')


class HostileDict(dict):
    def fail(self, *args, **kwargs):
        self.touches.append('dict subclass operation')
        raise AssertionError('A mapping subclass was inspected.')

    __str__ = __repr__ = __iter__ = __len__ = __getitem__ = __contains__ = fail
    get = keys = values = items = fail


class HostileList(list):
    def fail(self, *args, **kwargs):
        self.touches.append('list subclass operation')
        raise AssertionError('A list subclass was inspected.')

    __str__ = __repr__ = __iter__ = __len__ = __getitem__ = __bool__ = fail


class HostileInt(int):
    def fail(self, *args, **kwargs):
        self.touches.append('integer subclass operation')
        raise AssertionError('An integer subclass was coerced or compared.')

    __str__ = __repr__ = __int__ = __float__ = __index__ = __bool__ = fail
    __eq__ = __lt__ = __le__ = __gt__ = __ge__ = fail


class HostileString(str):
    def fail(self, *args, **kwargs):
        self.touches.append('string subclass operation')
        raise AssertionError('A string subclass was used as a status or key.')

    __str__ = __repr__ = __eq__ = fail
    __hash__ = str.__hash__


class BeatLogPrivacyContracts(unittest.TestCase):
    def setUp(self):
        self.assertIs(subject.json, json)
        self.original_log = subject.log
        self.log = logging.Logger('fictional-beat-privacy-test', logging.INFO)
        self.log.propagate = False
        self.capture = Capture()
        self.log.addHandler(self.capture)
        subject.log = self.log
        self.addCleanup(setattr, subject, 'log', self.original_log)
        self.addCleanup(self.log.removeHandler, self.capture)
        self.addCleanup(self.capture.close)

    def emit(self, raw, expected):
        self.capture.records.clear()
        self.capture.messages.clear()
        subject._log_beat(raw)
        if expected is None:
            self.assertEqual(self.capture.records, [])
            self.assertEqual(self.capture.messages, [])
            return
        self.assertEqual(len(self.capture.records), 1)
        self.assertEqual(len(self.capture.messages), 1)
        record = self.capture.records[0]
        self.assertIsInstance(record, logging.LogRecord)
        self.assertEqual(record.levelno, logging.INFO)
        self.assertEqual(record.msg, 'beat: %s')
        self.assertEqual(type(record.args), tuple)
        self.assertEqual(len(record.args), 1)
        self.assertEqual(type(record.args[0]), str)
        message = self.capture.messages[0]
        self.assertTrue(message.startswith('beat: '))
        self.assertEqual(json.loads(message[len('beat: '):]), expected)
        self.assertNotIn(PRIVATE, message)
        self.assertNotIn(DETAIL, message)

    def test_exact_allowlisted_counters_use_return_semantics_and_signed64_bounds(self):
        raw = {'errors': {},
            'understanding': {'understood': 2, 'recovered': 3, 'drafted': 4,
                             'to_a_human': 5, 'failures': [PRIVATE, DETAIL]},
            'lifecycle': {'expired': MAXIMUM},
            'dispatch': {'armed': 0, 'dispatched': [PRIVATE, DETAIL, None],
                         'refused': [PRIVATE]},
            'last_inch': {'opened': 6, 'standing': 7, 'refused': 8},
            'chain': {'anchored': 9, 'tenant_anchored': 10},
            'ratified': {'routed': 11, 'drafted': 12, 'unclaimed': 13,
                        'deferred_at_queue': 14, 'deferred_during_route': 15,
                        'failures': [DETAIL]},
            'stale': {'unreviewed_external_payload': PRIVATE},
            'page': {'unreviewed_external_payload': DETAIL}}
        self.emit(raw, {'schema': 'beat-log/v1', 'organs': {
            'understanding': {'status': 'returned', 'counters': {
                'understood': 2, 'recovered': 3, 'drafted': 4, 'to_a_human': 5,
                'failures': 2}},
            'lifecycle': {'status': 'returned', 'counters': {'expired': MAXIMUM}},
            'dispatch': {'status': 'returned', 'counters': {
                'armed': 0, 'dispatch_returns': 3, 'refused_items': 1}},
            'last_inch': {'status': 'returned', 'counters': {
                'opened': 6, 'standing': 7, 'refused': 8}},
            'chain': {'status': 'returned', 'counters': {
                'anchored': 9, 'tenant_anchored': 10}},
            'ratified': {'status': 'returned', 'counters': {
                'routed': 11, 'drafted': 12, 'unclaimed': 13,
                'deferred_at_queue': 14, 'deferred_during_route': 15, 'failures': 1}},
            'stale': {'status': 'returned'}, 'page': {'status': 'returned'}}})
        # A returned zero is visible, not treated as a quiet unconfigured seam.
        self.emit({'errors': {}, 'lifecycle': {'expired': 0}},
                  {'schema': 'beat-log/v1', 'organs': {
                      'lifecycle': {'status': 'returned', 'counters': {'expired': 0}}}})

    def test_known_refusal_shapes_and_nested_private_values_never_enter_logs(self):
        messages = [
            f"ValueError: {PRIVATE} has a delivery on ['push'], which has no ratified channel-timeout",
            f"ValueError: {PRIVATE} carries an endpoint_suppressed row whose reason is {DETAIL!r}",
            {'member_ref': PRIVATE, 'nested': [DETAIL]},
        ]
        for index, error in enumerate(messages):
            with self.subTest(refusal_shape=index):
                self.emit({'errors': {'last_inch': error}},
                          {'schema': 'beat-log/v1', 'organs': {
                              'last_inch': {'status': 'failed'}}})
        opaque = {'private': PRIVATE, 'detail': DETAIL}
        opaque['cycle'] = opaque
        self.emit({'errors': {}, 'chain': {'anchored': 1, 'tenant_anchored': 0,
                   'config': PRIVATE, 'folded': opaque}, 'page': opaque},
                  {'schema': 'beat-log/v1', 'organs': {
                      'chain': {'status': 'returned', 'counters': {
                          'anchored': 1, 'tenant_anchored': 0}},
                      'page': {'status': 'returned'}}})

    def test_hostile_opaque_values_and_list_elements_are_not_touched(self):
        touches = []
        hostile = Hostile(touches)
        self.emit({'errors': {'last_inch': hostile},
                   'dispatch': {'armed': 1, 'dispatched': [hostile],
                                'refused': [hostile, hostile], 'extra': hostile},
                   'stale': hostile, 'page': {'private': hostile}},
                  {'schema': 'beat-log/v1', 'organs': {
                      'dispatch': {'status': 'returned', 'counters': {
                          'armed': 1, 'dispatch_returns': 1, 'refused_items': 2}},
                      'last_inch': {'status': 'failed'},
                      'stale': {'status': 'returned'}, 'page': {'status': 'returned'}}})
        self.assertEqual(touches, [])

    def test_malformed_envelopes_and_hostile_mapping_keys_refuse_without_coercion(self):
        touches = []
        key = CollisionKey(touches)
        mapping = HostileDict({'errors': {}})
        mapping.touches = touches
        string_key = HostileString('errors')
        string_key.touches = touches
        cases = [Hostile(touches), mapping, {key: PRIVATE}, {string_key: PRIVATE},
                 {}, {'errors': mapping}, {'errors': {key: PRIVATE}},
                 {'errors': {PRIVATE: DETAIL}}, {'errors': {}, PRIVATE: DETAIL}]
        expected = {'schema': 'beat-log/v1', 'organs': {}, 'invalid_output': True}
        for index, raw in enumerate(cases):
            with self.subTest(envelope=index):
                self.emit(raw, expected)
        self.emit({'errors': {}, 'page': {key: PRIVATE}},
                  {'schema': 'beat-log/v1', 'organs': {
                      'page': {'status': 'returned', 'invalid_output': True}}})
        self.assertEqual(touches, [])

    def test_bad_counter_types_missing_values_and_lists_are_not_silently_zeroed(self):
        touches = []
        integer = HostileInt(1)
        integer.touches = touches
        bad_counts = [True, False, -1, MAXIMUM + 1, 1.0, float('nan'),
                      float('inf'), '1', None, integer, Hostile(touches)]
        expected = {'schema': 'beat-log/v1', 'organs': {
            'lifecycle': {'status': 'returned', 'invalid_output': True}}}
        for index, value in enumerate(bad_counts):
            with self.subTest(counter=index):
                self.emit({'errors': {}, 'lifecycle': {'expired': value}}, expected)
        self.emit({'errors': {}, 'lifecycle': {}}, expected)
        self.emit({'errors': {}, 'lifecycle': Hostile(touches)}, expected)
        rows = HostileList([PRIVATE])
        rows.touches = touches
        for index, value in enumerate([rows, (PRIVATE,), {PRIVATE: DETAIL}, None]):
            with self.subTest(list_counter=index):
                self.emit({'errors': {}, 'dispatch': {
                    'armed': 2, 'dispatched': value, 'refused': []}},
                    {'schema': 'beat-log/v1', 'organs': {'dispatch': {
                        'status': 'returned', 'counters': {'armed': 2, 'refused_items': 0},
                        'invalid_output': True}}})
        self.assertEqual(touches, [])

    def test_unconfigured_quiet_stop_and_error_conflicts_have_fixed_statuses(self):
        self.emit({'errors': {}}, None)
        self.emit({'errors': {}, 'stopped_before': []}, None)
        self.emit({'errors': {}, 'understanding': {'unconfigured': PRIVATE},
                   'dispatch': {'unconfigured': DETAIL},
                   'ratified': {'unconfigured': PRIVATE},
                   'page': {'unconfigured': DETAIL}}, None)
        self.emit({'errors': {}, 'stopped_before': ['dispatch'],
                   'page': {'unconfigured': PRIVATE}},
                  {'schema': 'beat-log/v1', 'organs': {
                      'dispatch': {'status': 'stopped'}, 'page': {'status': 'unconfigured'}}})
        self.emit({'errors': {'lifecycle': PRIVATE, 'last_beat': DETAIL},
                   'lifecycle': {'expired': 7}, 'page': {'private': PRIVATE},
                   'stopped_before': ['lifecycle', 'page']},
                  {'schema': 'beat-log/v1', 'organs': {
                      'lifecycle': {'status': 'failed', 'invalid_output': True},
                      'page': {'status': 'stopped', 'invalid_output': True},
                      'last_beat': {'status': 'failed'}}})
        # Only the four actual seam organs have the quiet wrapper contract.
        self.emit({'errors': {}, 'lifecycle': {'unconfigured': PRIVATE}},
                  {'schema': 'beat-log/v1', 'organs': {
                      'lifecycle': {'status': 'returned', 'invalid_output': True}}})
        self.emit({'errors': {}, 'stale': {'unconfigured': PRIVATE}},
                  {'schema': 'beat-log/v1', 'organs': {'stale': {'status': 'returned'}}})
        self.emit({'errors': {}, 'understanding': {'unconfigured': PRIVATE, 'extra': DETAIL}},
                  {'schema': 'beat-log/v1', 'organs': {
                      'understanding': {'status': 'returned', 'invalid_output': True}}})

    def test_stopped_lists_and_wrappers_reject_hostile_values_without_echo(self):
        touches = []
        hostile = Hostile(touches)
        names = HostileList(['page'])
        names.touches = touches
        string = HostileString('page')
        string.touches = touches
        for index, raw in enumerate([names, ('page',), [hostile], [string], [PRIVATE]]):
            with self.subTest(stopped=index):
                self.emit({'errors': {}, 'stopped_before': raw},
                          {'schema': 'beat-log/v1', 'organs': {}, 'invalid_output': True})
        self.emit({'errors': {}, 'stopped_before': ['page', 'page', PRIVATE]},
                  {'schema': 'beat-log/v1', 'organs': {'page': {'status': 'stopped'}},
                   'invalid_output': True})
        self.emit({'errors': {}, 'page': {'unconfigured': hostile}},
                  {'schema': 'beat-log/v1', 'organs': {'page': {'status': 'returned'}}})
        self.emit({'errors': {}, 'understanding': {'unconfigured': string}},
                  {'schema': 'beat-log/v1', 'organs': {
                      'understanding': {'status': 'returned', 'invalid_output': True}}})
        self.assertEqual(touches, [])

    def test_raw_return_objects_and_private_details_are_not_mutated(self):
        touches = []
        hostile = Hostile(touches)
        failed_rows = [hostile, PRIVATE]
        error_value = {'private': DETAIL, 'object': hostile}
        errors = {'last_inch': error_value}
        result = {'understood': 1, 'recovered': 0, 'drafted': 0,
                  'to_a_human': 0, 'failures': failed_rows, 'private': hostile}
        result['cycle'] = result
        raw = {'errors': errors, 'understanding': result}
        top_keys, result_keys, error_keys = tuple(raw), tuple(result), tuple(errors)
        self.emit(raw, {'schema': 'beat-log/v1', 'organs': {
            'understanding': {'status': 'returned', 'counters': {
                'understood': 1, 'recovered': 0, 'drafted': 0, 'to_a_human': 0, 'failures': 2}},
            'last_inch': {'status': 'failed'}}})
        self.assertEqual(tuple(raw), top_keys)
        self.assertEqual(tuple(result), result_keys)
        self.assertEqual(tuple(errors), error_keys)
        self.assertIs(raw['errors'], errors)
        self.assertIs(raw['understanding'], result)
        self.assertIs(errors['last_inch'], error_value)
        self.assertIs(result['cycle'], result)
        self.assertIs(result['private'], hostile)
        self.assertIs(result['failures'], failed_rows)
        self.assertEqual(len(failed_rows), 2)
        self.assertIs(failed_rows[0], hostile)
        self.assertEqual(failed_rows[1], PRIVATE)
        self.assertEqual(error_value['private'], DETAIL)
        self.assertIs(error_value['object'], hostile)
        self.assertEqual((result['understood'], result['recovered'], result['drafted'],
                          result['to_a_human']), (1, 0, 0, 0))
        self.assertEqual(touches, [])
