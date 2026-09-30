"""Door 4720: does a class-body `locals().update(dict.fromkeys(...))` silence
inherited tests on this interpreter? (the RideBackWindowsEnd construction)"""
import sys
import unittest


class A(unittest.TestCase):
    def test_a(self): pass
    def test_b(self): pass


class B(A):
    locals().update(dict.fromkeys(
        name for name in vars(A) if name.startswith("test_")))

    def test_c(self): pass


names = unittest.TestLoader().getTestCaseNames(B)
print(sys.version.split()[0], "B collects:", list(names))
