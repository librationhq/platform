# Independent attempt-store test and fixture review

2026-09-19. Reviewer `/root/qualification_store_source_review`. T0/off-cliff,
report-only review of prospective T2 fictional database mechanics. I authored
none of this attempt schema, helper, fixture or test. No target import/execution,
SQL, Docker, provider/network, Git or parked-package action occurred.

**Approved for a separately reviewed finite rehearsal of the exact eight-method
selection below. No concrete blocking test/fixture defect was found.** This
source verdict is not a runtime pass, launcher approval or production authority.

| Artifact | SHA-256 |
| --- | --- |
| `tests/test_attempt_store.py` | `4efd756614533a71cb9f46b420420255d75fa4ce425cdb0f768ee0e23faea205` |
| `tests/fixture.sql` | `e66da03c7c92cce2046d036732038653708a5f7dbb5420b5516e01c78e895ed8` |
| `tests/PREPARATION.json` | `1587afea1c24e276c2bd86f14158479aad78c25b86e6137d2a403c1ef483c801` |
| `tests/BINDINGS.json` | `a1b2922a8770e0b84e7962341968752ec6783383fcfb163b83449034278fd951` |
| `schema-v2.sql` | `63d13e25c8ff499bb74d2575e271c0b82e121be61d985fecc0a9290b07a998e7` |
| `helper.py` | `4592314eb402338bd1b9f6211f815b060e25a1671de01b727acf2fda0952a599` |
| `INTERFACE.md` | `bb125f314c0bfb725eef3c97eb925c0c1494918fdaba21e59d87fef74aa21723` |
| `tests/README.md` | `350a37adb9a659c940b8c41a57782eccd1ce5dba8ca9154ca6013de64f57bf3e` |
| `tests/SCENARIOS.md` | `615c2452abab4fe19b846f10862002de58dc96fbbcd715f2e9f685833bc755ee` |

Read the whole new test, fixture, helper, schema-v2, interface, both source
READMEs, test README/scenarios and structured bindings. Rechecked the actual
inherited capture/pass setup, owned transactions, connection bounds and blocker
observer, plus the qualification fixture grants. Previously reviewed typed
tenancy, source-fence, registry and completion modules remain exact bound inputs;
their prior evidence is not a fresh pass for this composition.

Independently rehashed 203 structured references in preparation and bindings,
representing 186 paths, with zero mismatch. AST inspection confirms eight named
methods and matching explicit test IDs; `load_tests` selects those alone, not the
inherited capture or pass suites. There are 26 whole modules and four actual
empty packages, with inventory digest
`6b1743906408a09240d8f8b0b8eba3998ecd1fc22800dec58d14e81f5f954493`.
No product AST or constants are extracted. The schema sequence reconstructs the
exact previously passed 135-input retained-basis recipe, then the unchanged
qualification schema/fixture and the new attempt schema/fixture: 139 inputs,
digest `57b3831df14717e9480a15983fe9947ea78876b8ab52509b288b0dbacf36de8e`.
The test configuration admits only the exact fictional loopback 9876 database.

## Fixture authority and meaningful controls

The runner and excluded peer are actual ordinary SQL roles. Both inherit the
same application/source and read-only qualification capabilities, and receive
the same attempt INSERT/SELECT and fixed-function EXECUTE privileges. The actual
immutable scope's `session_user` binding distinguishes them. Tests check no
superuser/bypass/create/replication capabilities or membership, exercise the
foreign identity and tenant boundary, and require direct health/attempt/head/scope
mutation to fail with `InsufficientPrivilege`. The peer's refusal therefore is
not merely a missing basic table grant. The runner is explicitly not described
as a metadata-only or production role.

Privileged setup creates synthetic scopes and initial mutable legacy health
state. It does not rewrite immutable admissions, acquired probe timestamps,
release history or terminal rows. Prior-stage dependencies are real `ai_runs`
records bound to the same retained pass, and an extra unknown ID must be rejected
even when the required known stage is also supplied. Their intentionally
abstained contents establish association only, not accepted qualified answers.
The actual registry envelopes remain `fictional_unverified`.

The two failure triggers are limited to the registered runner session, a
synthetic capture campus and exact local application names. INSERT failure
`PX991` must occur before a receipt returns; deferred COMMIT failure `PX992`
must allow a provisional receipt to return and then roll it back. Each case
requires no terminal row, an unchanged entire provider-health snapshot, a still
valid probe, and a subsequent successful settlement using the identical terminal
ID and facts. This is an actual refused commit test, not a simulation of a
successful commit whose reply was lost.

## Ordering, currentness and probe behavior

Both withdrawal schedules use independent connections and inherited
`pg_blocking_pids`/Lock observations. Admission first leaves an actual historical
row which later refuses current revalidation; withdrawal first leaves no attempt.
The global NOWAIT case lets `LockNotAvailable` propagate outside the complete
typed owner, then proves a fresh ordinary source writer finishes while the
unrelated global lock is still held. It checks no partial attempt/sample and
subsequent lawful admission. Another observed provider-row wait extends past
actual qualification expiry and must refuse without a health receipt or mutation.
This discriminates a clock sampled only before waiting from the required later
time check.

The competing half-open test uses different tenants and source fences against
one real provider row. Both waits are observed, and after release exactly one
receipt is `probe` while the other is `breaker_open`. The exact winner's retry
must reproduce its nonce/acquisition time and the full health snapshot, while
the loser cannot revalidate. Same-tenant source serialization therefore cannot
masquerade as successful global provider arbitration.

The long schedule obtains two actual probe clocks from the helper, then polls
the database outside every owner until the later clock has truly aged 120
seconds. No clock or lease constant is replaced. Both old holders must refuse
positive revalidation. New attempts obtain different nonces and actual new
clocks. One old holder releases historically without clearing its replacement;
the other records a genuine first failure sample without changing its replacement
tuple or acquisition time.

An earlier ordinary-admitted attempt then supplies one delayed success and exact
terminal retry. The snapshot and sample count remain identical on retry and on
refused changed facts. Three further genuine delayed successes make four positive
samples and legitimately clear `opened_at`. The decisive schema-v2 regression
then tries a fresh attempt: its health admission must still be denied while the
replacement probe is live, and the current holder must remain valid. This would
fail the earlier branch ordering that treated `opened_at IS NULL` as sufficient
ordinary admission before checking a live probe.

Historical cleanup is separately tested after withdrawal, elapsed qualification
expiry and actual pass supersession, using distinct probes for no-call release
versus genuine terminal observation. Current-positive operations must refuse;
historical release and one real failed sample still complete and clear only their
own tuples. Ordinary report editing deliberately preserves captured-head identity
while the real conclusion reports stale source. This is not evidence of current
permission to disclose cached text.

## Classification and evidence limits

Closed `SettlementFacts` are explicit trusted-runner fixtures. No eligibility or
health-success boolean substitutes for the actual registry/attempt rows or SQL
classification. Actual stored results distinguish local setup/cleanup and
qualification-only no-sample outcomes, validated positive/model-decline samples,
and coexisting refusal plus transport failure as one negative sample. Exact facts
and per-field usage provenance survive the readback. The four-sample/50-percent
opening floor is exercised by actual terminal settlements, followed by denial.
Constructor type/code rejection and a malformed direct SQL call provide distinct
shape controls; changed terminal ID/facts cannot add a second sample.

The initial legacy `opened_at` is explicitly bootstrapped more than thirty seconds
in the past; the suite does not measure the thirty-second opening duration. Its
latencies and outcome facts are declared fixtures, not measured provider quality.
It does not test every threshold/vector, every malformed fact, a production
issuer, actual accepted dependency qualification, permission before wire, remote
request state or uncertain successful-commit recovery. Existing exact-ID read
and retry behavior must not be presented as permission to send another request.

The schema deliberately removes legacy ordinary health writes; it cannot be
applied alone to the old worker. This test scope does not invoke that worker or
pipeline health integration, and no pass here would cure the missing coherent
deployment. Production admission/current-use entry points explicitly refuse.
Accepted-run association, wire authorization, current source/purpose/privacy
checks, durable late-safety processing, queue/proof integration, activation and
landing remain owed outside this slice.

The real lease requires the explicitly reviewed longer launcher budget: proposed
240-second child within the unchanged 360-second parent, with ordinary statement,
lock, thread and owned-container cleanup bounds. That launcher needs its own exact
readiness report before execution. No launcher verdict or runtime pass is granted
by this test review. Test review closed; continue only with the separately
assigned instrument review.
