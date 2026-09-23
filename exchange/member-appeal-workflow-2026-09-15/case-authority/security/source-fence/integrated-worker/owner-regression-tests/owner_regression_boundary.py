"""Test-only execution guard for the two finite full-module owner suites.

Imports are selected separately by the launcher's real-file gate. This guard
allows only the supplied actual owner functions and shared context/fence/reason
helpers while tests run; it supplies no product result and replaces no organ.
"""
import sys
import threading
from types import CodeType


class ForbiddenProductEntry(BaseException):
    """Escape ordinary product Exception handlers without permitting the call."""


class OwnerBoundary:
    _support_modules = frozenset({
        'packages.spine.tenancy', 'packages.spine.reasons',
        'appeal_security_fence',
    })

    def __init__(self, case, entrypoints):
        self.case = case
        self.allowed_codes = set()
        for function in entrypoints:
            self._add_code(function.__code__)
        self.violations = []
        self.callback = self._profile
        self.old_profile = sys.getprofile()
        self.old_thread_profile = threading.getprofile()
        self.old_trace = sys.gettrace()
        self.old_thread_trace = threading.gettrace()
        case.assertIs(threading.current_thread(), threading.main_thread())
        case.assertIsNone(self.old_profile)
        case.assertIsNone(self.old_thread_profile)
        case.assertIsNone(self.old_trace)
        case.assertIsNone(self.old_thread_trace)
        # Registered before connections/jobs: unittest's LIFO cleanups keep
        # the guard installed until all owned work has been joined and closed.
        case.addCleanup(self.close)
        threading.setprofile(self.callback)
        sys.setprofile(self.callback)

    def _add_code(self, code):
        self.allowed_codes.add(code)
        for constant in code.co_consts:
            if isinstance(constant, CodeType):
                self._add_code(constant)

    def _profile(self, frame, event, arg):
        if event != 'call':
            return
        module = frame.f_globals.get('__name__', '')
        product = (module == 'packages.spine' or module.startswith('packages.spine.')
                   or module == 'appeal_security_fence')
        if (product and module not in self._support_modules
                and frame.f_code not in self.allowed_codes):
            violation = (module, frame.f_code.co_qualname)
            self.violations.append(violation)
            raise ForbiddenProductEntry('Outside finite owner regression: ' + repr(violation))

    def close(self):
        current = sys.getprofile(), threading.getprofile()
        traces = sys.gettrace(), threading.gettrace()
        sys.setprofile(self.old_profile)
        threading.setprofile(self.old_thread_profile)
        self.case.assertEqual(current, (self.callback, self.callback),
                              'Owner execution profile was removed or replaced.')
        self.case.assertEqual(traces, (self.old_trace, self.old_thread_trace),
                              'Owner suite changed tracing hooks.')
        self.case.assertEqual(self.violations, [],
                              'A forbidden product entry was attempted.')
