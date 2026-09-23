# Root independent source review: owner regressions

T0/off-cliff. Root made none of these test, boundary or fixture bytes. Full original
suites and fixtures, exact successor patches, execution boundary, and actual
selected owner functions were read. Static checks below parse sources only;
no target import, database, test execution or runtime acceptance occurred.

The fourteen original test method bodies and their assertions are byte-identical.
Both saved patches exactly reproduce the changes: complete-module imports, fixed
loopback ports, the worker/escalation identity assertion and a test-only execution
guard. Original source/fixture files are preserved. Fixtures still impose real
late/deferred failures; no product guard, role or expected result is weakened.

The guard runs on the main thread and newly created test threads; only the
specific owner/helper code and tenancy/fence/reason support can execute. It returns
no product values. Violations escape ordinary Exception handlers and are checked
again on cleanup. LIFO cleanup retains the guard until owned jobs and connections
are closed. This is instrumentation, not a sandbox. Existing connect wrappers call
the real driver and remain disclosed observers.

The actual _expire and lifecycle calls fit the expiration allowlist; the actual
sweep_stale/_open/_clock_minutes fit the stale allowlist. No beat, human route,
publisher, provider or send entry is admitted. Original fictional structural
approval/assignment seeds do not establish authenticated end-to-end journeys.

Source adaptation accepted for finite qualification. The exact composition,
stdlib/native closure, launcher and readiness still require their own checks;
no execution has been approved by this source review alone.

Static evidence:

```json
{
  "suites": {
    "expiration": {
      "methods": 8,
      "test_sha256": "35ea19c536c0e50f13bc6833a5e3887edfba71dce4f2d3c7c6c6d3a861448b50",
      "fixture_sha256": "a6d3f805feaaf553e400e40a504ef0286188086cd23c9f261f43be9f45ec74f1",
      "method_bodies_identical": true,
      "patch_exact": true
    },
    "stale": {
      "methods": 6,
      "test_sha256": "0d126858477a7b0feb053de231deed95d04f3f41a5836939209909f7f91b5ba8",
      "fixture_sha256": "20319b902e6ae97629411efbfe30d775805b9d3915b972cee58a1d6b27ab3f35",
      "method_bodies_identical": true,
      "patch_exact": true
    }
  },
  "boundary_sha256": "c5fa956a8bcd09cb279d0c3b7fec17b3773fbefaf9335362ea59f4fae40a2160"
}
```
