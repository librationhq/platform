# Independent-operator expectation correction — 2026-09-18

The first actual run, `../dbtest01/`, executed all 13 methods: 12 passed and
one failed, with no errors or skips. Its final independent-operator assertion
asked the helper to authenticate the second fixture but omitted that fixture
from `assert_identity`'s expected-identity argument. The assertion consequently
compared the correctly returned second identity with the disabled first one.
Earlier in the same method, the second fixture was passed explicitly.

Root changed that one assertion to require the exact independent identity.
No implementation, fixture, test count, schedule or other assertion changed.
`expectation.patch` records the complete difference. The original test module,
manifest, runner and failed results remain intact. This correction needs the
independent readiness review and a fresh run before any pass claim.

The first run reproduced the predecessor's non-ASCII encoding exception and
acceptance of correctly fixture-signed NaN/+Infinity expiry claims separately
from candidate tests. These observations do not establish an attacker-forged
signature or a witnessed active seat. All owned resources were cleaned up.
The child terminal contains a Starlette/httpx deprecation warning; no package
installation or environment change follows from this test correction.
