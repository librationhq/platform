"""One collected normal case executes the complete original native56 programme.

The separately qualified fifteen comparisons retain their own explicit dispatch.
Import and unittest collection create no fixture, subprocess, or private capture.
"""
import unittest
from .notification_activation_store_support import run_installed56, validate_native56_result, StoreNormalFailure


class NotificationActivationStoreNormal(unittest.TestCase):
    def test_installed_native56(self):
        try:
            result = run_installed56()
            self.assertEqual(validate_native56_result(result)["internal_cases"], 56)
        except StoreNormalFailure as failure:
            raise AssertionError(str(failure)) from None
        except BaseException:
            raise AssertionError("notification activation store: APPARATUS") from None
