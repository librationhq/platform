# Independent Quarantine server review two — 2026-09-15

**Bounded technical verdict: NOT APPROVED for the frozen five-target delta.** One reproducible P2 violates the adopted redacted-projection boundary. The other five independent methods pass. This is a review of the new Quarantine delta, not fresh approval of its 31-target ancestry, full R6 qualification, formal door identity, schema/guard enactment or a complete-platform verdict. I authored none of this Quarantine runtime. Served model/effort is not independently established by this review's tool output.

## P2 — Validation reflects a non-string claim that the permitted read hides

The new `console/quarantine_review.py:54` calls `damper._validate` on the private payload before constructing the redacted target at lines 107–108. `_validate` at `intake/damper.py:440–443` interpolates unknown channel/tier values with `repr`; the API catches its `ValueError` and returns the message as 409 detail. Hashable non-string JSON claims therefore bypass `_row`'s existing type filter.

Actual authenticated PG/API witness:

| Stored fictional malformed claim | Existing GET projection | New prepare response |
|---|---|---|
| `payload.source_channel = 5550101` | `claimed_channel: null`; numeric marker absent from the response | 409 `{"detail":"unknown source_channel 5550101"}` |
| `payload.verification_tier = 5550199` | `claimed_tier: null`; numeric marker absent from the response | 409 `{"detail":"unknown verification_tier 5550199"}` |

`probes.py:test_non_string_private_claims_do_not_escape_validation_details` checks the permitted GET, makes the actual preparation POST, and verifies unchanged database state before asserting that the hidden marker must remain absent. Both marker assertions fail in `pg.txt`. The root-adopted protocol keeps the existing eight-field redacted projection and forbids a new underlying-payload access path; README's claim that preparation uses only safe existing validation diagnostics does not hold for these values.

This is specifically reflected non-string scalar metadata. The witness does not establish arbitrary report-text/contact disclosure, cross-campus access or unauthenticated access. The underlying `_validate` interpolation is inherited, so the predecessor's final route also had this exposure by source inspection; the new preparation route imports it into the newly qualified review protocol. Inherited behavior is not a basis for claiming that the new endpoint respects the narrower projection.

Recommended bounded cure: validate the types of claimed channel and tier before calling the reflective validator; refuse malformed/non-string claims through an existing safe generic application detail, without reflecting the stored value. Keep legitimate string diagnostics only within the already permitted string projection, preserve current post-wait authentication, raw reason and zero-effect refusal, and add these malformed scalar controls to the maintained suite. Inspect the matching final preparation path too, since both use this helper. No new payload viewer, role, event, schema or broader intake-policy change is needed. I made no candidate edit.

## Exact subject and mechanical checks

| Artifact | Independently measured SHA-256 |
|---|---|
| Adopted `PROTOCOL-PROPOSAL.md` | `c5381b256158fe0b3913611e2201084700341293c9f665ec3defddecccde7539` |
| Server `README.md` | `d32b74f4ea2ffc708516f215e438dfb8475a3d8d9c99bd927b8c0e9cb277110e` |
| Server `source-manifest.json` | `b9f91e501fe8857ebaff52de5eaf50f85c402805181e6b28edfbb6e349f39dfd` |
| Cumulative 35-target patch | `fa55a7606ae27fbd0d703cbab4f864a61c5fe8b1dfe3ae61a50fa4b449f94c01` |
| Own 5-target patch | `c29eee3cf2d3937785ae6d4bb44ccf6caec66281481b60a7373b72a5ad1b42ba` |
| API candidate | `72b43ed46bdebdef676c8a03b0dade97fae05896b63a863d3a38c1f57ab15301` |
| Review helper candidate | `4f75757708fa4b3328101f095e67d53ea0b0da17109fb18524bbe814525e6d93` |
| Damper candidate | `cf2f76e937548cada9267d86a95efddb243d5f38509105a0c546968c4d712638` |

`bootstrap.py` verifies every manifest candidate and actual-original digest, plus the recorded narrow originals. `verify.py` applied both patches to separate finite reviewer-owned reconstructions using `patch -p1 --fuzz=0 --batch --forward`. All 35 cumulative and 5 delta outputs match exactly, with no offset/fuzz. All 34 Python target bodies compile without execution. These results and exact patch output are retained in reviewer `verification.json`; no product/Git files were modified.

I read the adopted protocol, full server README, own delta, helper/route/performer and relevant actual projection, intake normalization, session/actor lock, schema handle constraint, Q6 design/control labels and selected D10 boundary. I did not inherit another reviewer's conclusion or read a peer report as instructions. Maker 37/21/3 runs are not one 48-test invocation; their reported distinct inventory is 23 new and 25 legacy. This review does not claim to have repeated those suites.

## Actual independent tests

**Six methods, 18.933 seconds: five methods pass; one method has two failing subtests.** No test error. Ordinary module loading selects exactly these six without importing/inheriting complete fixture TestCase suites. Helpers and lifecycle methods are explicitly reused from the finite maker fixture module.

1. **Private malformed scalar claims — fails** in the two cases above. Both cases prove no database mutation and an existing GET response that does not carry the reflected marker.
2. **Report-verification wait — passes.** A fault-injected performer returns the ID of a real prior report; another connection holds that row `FOR UPDATE`. The actual verification SELECT waits. Without expiry, the mismatch gives 500 and rollback. With real signed-token time expiry after the observed wait, the response is 401. Before either failure the act and one unrelated overflow have both admitted: three reports including the pre-existing control are visible inside the transaction. The final complete business snapshot equals its pre-request state, including restoration of that unrelated overflow.
3. **Real unrelated receipt — passes.** A fault-injected producer supplies the actual committed `quarantine.readmitted` tuple from another quarantine, held by another connection. Verification waits on that staging row, then rejects the unrelated receipt. The nonexpired control yields 500; expired control yields 401; both restore the whole snapshot including opportunistic drain. A returned tuple with a real UUID is insufficient without the exact target/destination/payload relation.
4. **Commitment wire typing — passes.** NULL, boolean, number, list, object, short/long, trailing newline and uppercase commitment strings all give 422 with unchanged state. The original correctly scoped commitment still succeeds afterward.
5. **Handle normalization boundary — passes.** Each of Python 3.12's 29 strip characters at either end of a handle is rejected by the existing PostgreSQL handle constraint: 58 subcases. This supports the route's raw-full-actor versus stored-strip equality without changing handle policy.
6. **Post-verification domain refusal and expiry — passes.** After genuine result verification, an injected ValueError is accompanied by real token expiry at the last reauthorization. The route returns 401, hides the private diagnostic, and rolls back its act plus unrelated drain. This last method controls the exception path; the two preceding lock methods supply the actual two-connection wait evidence.

The report/receipt substitutions are deliberate malformed internal-output probes, not claims that a supported performer ordinarily returns another act's ID. They exercise the verification and final-authorization boundary with real rows/locks. They are stronger than an absent/random-ID failure and do not imply an unrestricted proof against a malicious producer able to fabricate every trustworthy return value.

Runtime: existing Python **3.12.14**, pinned PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`. Assigned worker4313/container `spine-intake-test-pg-4313`, port `127.0.0.1:9814`, label `quarantine-independent-server-two-20260915-4313`, 1GiB/2CPU/256PID limits and `--pull=never`. The runner checked initial absence, free loopback port and exact local image; final label-checked container/volume removal and actual absence passed. `pg-inputs.json` binds all 35 source targets and 125 explicit migration inputs. No service remains; no install, provider, protected scanner or full oracle was used.

## Binding, status and evidence assessment

Apart from the redaction failure, source inspection and these probes support the intended transaction structure: target row lock precedes locked operator/tenant rows and exact-cookie authentication; private staging/policy/current full actor/raw-plus-recorded reason participate in a keyed domain-separated HMAC; preparation never calls intake. The mandatory HTTP commitment has no reason-only bypass. The inner performer and verification savepoint is nested inside the outer commit, so exceptional verification remains subject to final authentication and whole rollback. Result reads/locks precede the last check. The current actor's constrained ASCII handle is not silently rewritten in WhoAmI or in the HMAC.

Admitted output is tied to actual report/card values and the exact staging INSERT RETURNING receipt. Overflow remains a separate actual-row result with no reversal receipt. Neither public result exports staging identity, private payload or unkeyed content hash. Application 404/409/422 refusal is distinct from a malformed producer/verification 500 and from an expired-session 401. A server-side rollback does not itself prove a lost HTTP response safe for automatic client retry.

The maker's admitted staging, overflow-without-reversal, non-autocommit restriction and durability limitations remain accurately scoped. This review does not establish a folded/sealed reversal, current future overflow state, durable result lookup, historical proof of the full outer review, person-facing restoration, native client behavior, whole terminal/correction correctness or all supported concurrency schedules. Ordinary READ COMMITTED and the existing transaction/constraint modes remain the qualified scope. Reviewers cannot enact the reserved safeguard or D10 authority by reporting a result.

## Exact server wording classification

Under the **selected D10 boundary, whose initial enactment remains reserved**, I independently classify these three candidate sentences as ordinary factual status/internal technical language. This classification does not approve the failing feature or the unbounded dynamic error path above, and does not ratify sibling client wording.

- **“This review cannot be used for this re-admission. This attempt did not re-admit the report. Review it again before confirming.”** Routine refusal/recovery. The new helper uses it before effect or with outer rollback; it attributes the negative result to this attempt and does not assert that another actor did nothing, that a reporter was contacted, or that anything was sealed. The transaction source and rollback probes support its stated limit. The exact new review requirement remains a reserved mechanism, not authority created by this sentence.
- **“The recorded re-admission could not be verified.”** Internal verification diagnostic. The route's RuntimeError becomes generic 500 in actual controls; it is not an established retryable application refusal and grants no permission to expose private values.
- **“readmit_quarantined requires an AUTOCOMMIT connection; caller-owned non-autocommit connections are not supported”** Internal factual precondition. `conn.autocommit` is still required, while nested transaction semantics correctly leave final route ownership intact. This changes the explanation, not direct caller authority.

The adopted D10 text expressly leaves runtime error privacy subject to review; an existing `ValueError` sentence is not automatically safe merely because server-detail rendering exists. The P2 must be cured and its changed bytes independently rechecked before approval of this Quarantine server delta.

## Evidence digests and stop

- Reviewer `verification.json`: `92faca6397313299e8b0cd766a44a2342c16504a542d9769bc9dd3063b26ea41`.
- `probes.py`: `90bb954fd0a32c00ecb36ce88ae63d02eb319e4a0b585c5c19a0e0f99ee50c98`.
- `pg.txt`: `65a4dd047cd4c95b2f526c9701615f137660c7d6d94b0027dd98a5e7803429b6`.
- `pg-inputs.json`: `faf4858541674b95164da9f4340b1562f3eb84a63d954755e53fac7f8ae536ee`.
- `pg-result.json`: `b495dbcc6ed91ec198d8efb44cc8a19baa93a22e116ab2e74a5f6afc27041217`.

The failing witness and all original candidate bytes are preserved. Work stops at this independent report for root-owned cure/review sequencing. No product/canon/Git/gate or other candidate was edited.
