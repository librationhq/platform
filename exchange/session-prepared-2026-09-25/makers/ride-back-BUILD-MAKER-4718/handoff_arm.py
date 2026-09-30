"""Measure what the governed handoff's organ (and its SMS arm, pass 1b)
does across every beat the RideBack witnesses run (maker 4718). Read-only
over the witnesses: subclasses the class, records each beat's
`emergency_handoff` report and the campus's episode count after it.
Run from the tree's root: env -C <tree> SPINE_TEST_WORKER=4718 python3 -B
<this file>."""
import collections
import json
import os
import sys
import unittest

sys.path.insert(0, os.getcwd())
from packages.spine.tests import test_verification as tv  # noqa: E402

SEEN = []


class Probe(tv.RideBack):
    def _beat(self, *a, **k):
        out = super()._beat(*a, **k)
        episodes = self._q("SELECT count(*) FROM spine.emergency_handoffs "
                           "WHERE tenant_id = %s", tv.T)[0][0]
        SEEN.append((self._testMethodName,
                     json.dumps(out.get("emergency_handoff"), default=str,
                                sort_keys=True),
                     json.dumps(out.get("errors", {}).get("emergency_handoff"),
                                default=str),
                     episodes))
        return out


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Probe)
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    print(f"beats observed: {len(SEEN)}")
    print("emergency_handoff reports, by value:")
    for value, n in collections.Counter(s[1] for s in SEEN).most_common():
        print(f"  {n:4d} x {value}")
    print("emergency_handoff errors, by value:",
          dict(collections.Counter(s[2] for s in SEEN)))
    print("max spine.emergency_handoffs rows after any beat:",
          max((s[3] for s in SEEN), default=None))
    sys.exit(0 if result.wasSuccessful() else 1)
