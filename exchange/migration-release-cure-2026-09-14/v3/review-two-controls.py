"""Independent v3 rerun selection: exact identifier and quoted E-string controls.

The imported test methods are unchanged. One owned bounded real-PG container is
used by the original fixture harness; no product changes or SQL simulation.
"""
import importlib.util
from pathlib import Path
import unittest

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('v3_identifier_controls', here / 'test_identifier_contract.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class ReviewControls(m.IdentifierContract):
    test_quoted_boundaries = m.m.ReleaseTests.test_quoted_boundaries


if __name__ == '__main__':
    names = [name for name in m.IdentifierContract.__dict__ if name.startswith('test_')]
    names.append('test_quoted_boundaries')
    result = unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(
        ReviewControls(name) for name in names))
    raise SystemExit(0 if result.wasSuccessful() else 1)
