"""Disabled one-method CPython 3.12 observer adapter; no product imports.

Exact registered Python code only for entry/return; global exception events
are immediately filtered by actual code identity. This is not a control-test
trace adapter, a profiler API substitute, or permission to invoke product work.
"""
from contextlib import contextmanager
import inspect
import sys
import threading
import types


class SelectiveMonitor:
    TOOL_NAMES = {3: 'libration-fictional-boundary', 4: 'libration-fictional-observer'}

    def __init__(self, *, record, outer_codes, outer_guard, diagnostic_codes,
                 diagnostic, fixture_codes, fixture_forbidden, fault_code):
        if sys.version_info[:3] != (3, 12, 14):
            raise RuntimeError('Only the bound CPython 3.12.14 observer is prepared.')
        self.record = record
        self.monitor = sys.monitoring
        self.events = self.monitor.events
        self.outer_guard = outer_guard
        self.diagnostic = diagnostic
        self.instrument_callback_codes = (outer_guard.__code__, diagnostic.__code__)
        self.outer = self._index(outer_codes)
        self.diagnostics = self._index(diagnostic_codes)
        self.fixture_codes = self._index(fixture_codes)
        self.local_forbidden = self._index(fixture_forbidden)
        self.fault_code = fault_code
        self.fixture = None
        self.fault_observer = None
        self.owned = []
        self.local_masks = {}
        self.callbacks = {}
        self.callback_codes = {}
        self.lock = threading.Lock()
        self.closed = False
        self.record['monitoring'] = {'errors': [], 'events': {}, 'fixture_sessions': 0,
            'fixture_sessions_closed': 0,
            'exception_events_are_global': True, 'product_control_equivalence': False,
            'guard_union_count': len({**self.outer, **self.local_forbidden}),
            'observation_union_count': len({**self.diagnostics, **self.fixture_codes}),
            'tool_names': dict(self.TOOL_NAMES)}
        codes = {**self.outer, **self.diagnostics, **self.fixture_codes,
                 **self.local_forbidden, id(fault_code): (fault_code, 'SQL-fault-code')}
        for code, _ in codes.values():
            if code.co_flags & (inspect.CO_GENERATOR | inspect.CO_COROUTINE | inspect.CO_ASYNC_GENERATOR):
                raise RuntimeError('Generator/coroutine observation is outside this prepared adapter.')
        self._no_legacy_observers()
        if any(self.monitor.get_tool(i) is not None or self.monitor.get_events(i) for i in range(6)):
            raise RuntimeError('Ambient monitoring ownership or global events are present.')
        if any(self.monitor.get_local_events(i, code) for i in range(6) for code, _ in codes.values()):
            raise RuntimeError('Ambient local monitoring events are present on selected code.')
        try:
            for tool, name in self.TOOL_NAMES.items():
                self.monitor.use_tool_id(tool, name)
                self.owned.append(tool)
            self._register(3, self.events.PY_START, self._guard_start)
            self._register(4, self.events.PY_START, self._start)
            self._register(4, self.events.PY_RETURN, self._return)
            self._register(4, self.events.PY_UNWIND, self._unwind)
            self._register(4, self.events.RAISE, self._raise)
            for code, _ in {**self.outer, **self.local_forbidden}.values():
                self._local(3, code, self.events.PY_START)
            for code, _ in {**self.diagnostics, **self.fixture_codes}.values():
                self._local(4, code, self.events.PY_START | self.events.PY_RETURN)
            self.monitor.set_events(4, self.events.RAISE | self.events.PY_UNWIND)
            self.assert_intact()
        except BaseException:
            self.close()
            raise

    @staticmethod
    def _index(values):
        result = {}
        for code, name in values.items():
            if type(code) is not types.CodeType or type(name) is not str:
                raise TypeError('Actual code objects and declared names are required.')
            result[id(code)] = (code, name)
        return result

    @staticmethod
    def _match(index, code):
        found = index.get(id(code))
        return found is not None and found[0] is code

    @staticmethod
    def _no_legacy_observers():
        if any(value is not None for value in
               (sys.getprofile(), threading.getprofile(), sys.gettrace(), threading.gettrace())):
            raise RuntimeError('Legacy profile/trace would obscure selective observation.')

    def _register(self, tool, event, callback):
        old = self.monitor.register_callback(tool, event, callback)
        self.callbacks[tool, event] = callback
        self.callback_codes[tool, event] = callback.__func__.__code__
        if old is not None:
            raise RuntimeError('Ambient callback occupied an owned monitoring event.')

    def _local(self, tool, code, mask):
        self.local_masks[tool, id(code)] = (code, mask)
        self.monitor.set_local_events(tool, code, mask)

    def _error(self, exc):
        with self.lock:
            errors = self.record['monitoring']['errors']
            if len(errors) < 8:
                errors.append(type(exc).__name__)

    def _frame(self, frame, code):
        if frame.f_code is not code:
            raise RuntimeError('Monitoring callback does not have its exact observed frame.')

    def _count(self, event):
        with self.lock:
            counts = self.record['monitoring']['events']
            counts[event] = counts.get(event, 0) + 1

    def _guard_start(self, code, offset):
        try:
            frame = sys._getframe(1)
            self._frame(frame, code)
            self._count('guard_start')
            self.outer_guard(frame, 'call', None)
            fixture = self.fixture
            if fixture is not None and self._match(self.local_forbidden, code):
                # The existing fixture owns its local refusal and records it.
                fixture(frame, 'call', None)
        except BaseException as exc:
            self._error(exc)
            raise

    def _emit(self, frame, code, event, value, kind):
        self._frame(frame, code)
        self._count(kind)
        # Also apply the exact outer guard before either observer. The separate
        # guard tool remains active while this tool executes a fixture hook.
        self.outer_guard(frame, event, value)
        if self._match(self.diagnostics, code):
            self.diagnostic(frame, event, value)
        fixture = self.fixture
        if fixture is not None and self._match(self.fixture_codes, code):
            fixture(frame, event, value)

    def _start(self, code, offset):
        try:
            self._emit(sys._getframe(1), code, 'call', None, 'start')
        except BaseException as exc:
            self._error(exc)
            raise

    def _return(self, code, offset, value):
        try:
            self._emit(sys._getframe(1), code, 'return', value, 'return')
        except BaseException as exc:
            self._error(exc)
            raise

    def _unwind(self, code, offset, exception):
        if not (self._match(self.diagnostics, code) or self._match(self.fixture_codes, code)):
            return
        try:
            # Legacy profile observes exceptional exits as return/None. Keep
            # that actual receipt-holder observation, and count it distinctly.
            self._emit(sys._getframe(1), code, 'return', None, 'unwind')
        except BaseException as exc:
            self._error(exc)
            raise

    def _raise(self, code, offset, exception):
        if code is not self.fault_code or self.fault_observer is None:
            return
        try:
            frame = sys._getframe(1)
            self._frame(frame, code)
            self._count('fault_exception')
            self.fault_observer(frame, 'exception',
                                (type(exception), exception, exception.__traceback__))
        except BaseException as exc:
            self._error(exc)
            raise

    def assert_intact(self):
        if self.closed or set(self.owned) != set(self.TOOL_NAMES):
            raise RuntimeError('Owned monitoring lifecycle is unavailable.')
        self._no_legacy_observers()
        if any(actual is not expected for actual, expected in zip(
                (self.outer_guard.__code__, self.diagnostic.__code__), self.instrument_callback_codes)):
            raise RuntimeError('The bound instrument callback code changed.')
        for tool in range(6):
            if self.monitor.get_tool(tool) != self.TOOL_NAMES.get(tool):
                raise RuntimeError('Monitoring tool ownership changed.')
            expected = self.events.RAISE | self.events.PY_UNWIND if tool == 4 else 0
            if self.monitor.get_events(tool) != expected:
                raise RuntimeError('Monitoring global mask changed.')
        for (tool, _), (code, mask) in self.local_masks.items():
            if self.monitor.get_local_events(tool, code) != mask:
                raise RuntimeError('Monitoring local code mask changed.')
        for key, callback in self.callbacks.items():
            if callback.__func__.__code__ is not self.callback_codes[key]:
                raise RuntimeError('Monitoring callback code changed.')
            if self.monitor.register_callback(*key, callback) is not callback:
                raise RuntimeError('Monitoring callback identity changed.')
        if self.record['monitoring']['errors']:
            raise RuntimeError('A prior observer failure makes this run unqualified.')
        return True

    @contextmanager
    def observe(self, callback, fault_observer):
        self.assert_intact()
        if self.fixture is not None or not callable(callback) or not callable(fault_observer):
            raise RuntimeError('One exact fixture observation scope is required.')
        self.fixture, self.fault_observer = callback, fault_observer
        self.record['monitoring']['fixture_sessions'] += 1
        try:
            yield
        finally:
            original = sys.exception()
            self.fixture, self.fault_observer = None, None
            self.record['monitoring']['fixture_sessions_closed'] += 1
            try:
                self.assert_intact()
            except BaseException as exc:
                self._error(exc)
                if original is None:
                    raise

    def close(self):
        # Keep callbacks until the caller has drained its actual threads. Clear
        # each owned mask/callback explicitly; free_tool_id alone is insufficient.
        if self.closed:
            return not self.record['monitoring']['errors']
        intact = False
        try:
            intact = self.assert_intact() and self.fixture is None and self.fault_observer is None
        except BaseException as exc:
            self._error(exc)
        for tool in self.owned:
            try:
                self.monitor.set_events(tool, 0)
            except BaseException as exc:
                self._error(exc)
        for (tool, _), (code, mask) in self.local_masks.items():
            try:
                self.monitor.set_local_events(tool, code, 0)
            except BaseException as exc:
                self._error(exc)
        for key, callback in self.callbacks.items():
            try:
                if self.monitor.register_callback(*key, None) is not callback:
                    raise RuntimeError('Monitoring teardown callback differs.')
            except BaseException as exc:
                self._error(exc)
        for tool in self.owned:
            try:
                self.monitor.free_tool_id(tool)
            except BaseException as exc:
                self._error(exc)
        self.closed = True
        cleanup = {'intact_through_cleanup': intact,
            'owned_tools_free': all(self.monitor.get_tool(t) is None for t in self.owned),
            'global_masks_zero': all(self.monitor.get_events(t) == 0 for t in self.owned),
            'local_masks_zero': all(self.monitor.get_local_events(t, code) == 0
                                   for (t, _), (code, _) in self.local_masks.items()),
            'fixture_inactive': self.fixture is None and self.fault_observer is None}
        self.record['monitoring']['cleanup'] = cleanup
        return all(cleanup.values()) and not self.record['monitoring']['errors']
