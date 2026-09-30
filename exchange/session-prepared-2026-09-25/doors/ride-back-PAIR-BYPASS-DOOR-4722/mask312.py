import sys, unittest
class A(unittest.TestCase):
    def test_a(self): pass
    def test_b(self): pass
class B(A):
    locals().update(dict.fromkeys(
        name for name in vars(A) if name.startswith("test_")))
    def test_c(self): pass
L = unittest.TestLoader()
print(sys.version.split()[0], "A:", L.getTestCaseNames(A), "B:", L.getTestCaseNames(B))
