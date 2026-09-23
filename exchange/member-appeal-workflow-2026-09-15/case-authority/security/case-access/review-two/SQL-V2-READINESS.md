# SQL v2 correction and rerun readiness

T0/off-cliff independent finite review, no execution. **Approve the narrow successor for one root-owned SQL rehearsal.** Scope and limitations in SQL-FINAL-READINESS remain unchanged.

Read the complete actual sqltest01 parent/stdout/stderr. All 133 SQL inputs match the original ordered manifest. The contracts exited 3 with zero PASS markers: PostgreSQL returned the intended `42501` denial, but CREATE TRIGGER spelled its function as `spine.case_access_source_version` while the test expected the unqualified name. Eight newline bytes precede the failure; no whole group completed. This is an assertion-message mismatch, not an observed privilege bypass. The parent records complete empty drift and the owned worker absent after 15.755391750019044 seconds. This reviewer inspected records, not Docker state independently.

The complete v2 contract diff changes exactly that expected primary-message string. Direct SELECT's expectation, SQLSTATE, assertion control flow, fixture, schema, statements and eight markers are unchanged. Exact denial checking has not been weakened. The original failure and contracts remain preserved.

Verified all 147 unique successor bindings. Every original binding remains identical; the seven additions bind the corrected contracts/patch, three failed-run outputs, correction record and old manifest. The ordered 133 SQL inputs and eight markers equal the original manifest. The final runner differs only by the bound digest and manifest filename at its two reads; owned worker 4343, no-network/no-port posture, time bounds, cleanup and finalization are unchanged. Actual rerun remains necessary.

| Subject | SHA-256 |
|---|---|
| SQL-BOUND-FILES-v2.json | `5c8d53f0d30a1fb187f1a764a0ba583a3dcbea0a3a834e401ee727944f21111a` |
| run_sql02.py | `46969ee66f5312bc9d29564ad09117b023f3468bf5814ff98e93781d1eac38dd` |
| sql-contracts-v2.sql | `3ac52a4c3b92cb413f5bf4fd4dd111c57a99d9b606ead19ca8547dd8afc0fd67` |
| sql-contracts-v2.patch | `f66a2373d45644880cfaa8cbfa346042c792ca7dd3ef520a6f36274aae09e0ce` |
| SQL-V2-BINDING.json | `730d98b08a170bdcce261e2bc96f8b08c6567a4146da0dd38ed30888215f63f3` |
| sqltest01/results.json | `8430a5f9f78b53c1abfe9454f96b9d9e8fc96b1a29cff5089c0fe7b478c8ca09` |
| sqltest01/tests.stdout.txt | `79488488398f5f5aed236dd6e9f914599370d04dfe70fda61b8c83bf739b1088` |
| sqltest01/tests.stderr.txt | `d004cdcf67ae91f405abfa073dd7f18fb7276291a9984122c87f27e7fa367227` |

No Python application, source-fence 18-method suite, owner registry, real producer, protected reference, case read/route API, production authorization, proof or landing qualification follows from this SQL-only readiness.
