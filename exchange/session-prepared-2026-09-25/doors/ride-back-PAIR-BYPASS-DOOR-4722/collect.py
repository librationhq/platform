import sys, unittest
sys.path.insert(0, sys.argv[1])
from packages.spine.tests import test_verification as tv
L = unittest.TestLoader()
for cls in (tv.RideBack, tv.RideBackWindowsEnd):
    names = L.getTestCaseNames(cls)
    print(sys.version.split()[0], cls.__name__, len(names), names if len(names) < 6 else names[:2] + ["..."])
masked = [n for n in vars(tv.RideBackWindowsEnd) if n.startswith("test_") and vars(tv.RideBackWindowsEnd)[n] is None]
print("masked in subclass:", len(masked), "RideBack test_ count:", sum(1 for n in vars(tv.RideBack) if n.startswith("test_")))
print("masked == RideBack's:", sorted(masked) == sorted(n for n in vars(tv.RideBack) if n.startswith("test_")))
suite = L.loadTestsFromModule(tv)
ids = [t.id() for s in suite for t in s]
print("module collects", len(ids), "by class", {c: sum(1 for i in ids if i.split('.')[-2] == c) for c in ("Attestation", "RideBack", "RideBackWindowsEnd")})
