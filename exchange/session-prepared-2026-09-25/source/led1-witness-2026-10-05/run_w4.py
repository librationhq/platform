"""Proposed one-method first-red entry. No invocation authorized by this file."""
import importlib.util
import pathlib
import sys
import unittest

home = pathlib.Path(__file__).resolve().parent
# Exact owned witness source directory only. No normal product module import.
sys.path.insert(0, str(home))
spec = importlib.util.spec_from_file_location("led1_independent_witness",
                                            home / "test_led1_disposition.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
suite = unittest.TestSuite([module.IncumbentPrefix("test_W4_paired_append_loss")])
result = unittest.TextTestRunner(verbosity=2).run(suite)
raise SystemExit(0 if result.wasSuccessful() else 1)
