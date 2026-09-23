# Durable attempt / owned-health regression scenarios

T0/off-cliff test preparation, prospective T2. Tests are not yet implemented or
executed. The separate maker owns schema/helper/INTERFACE; this directory owns
only fictional regression fixtures/tests and their preparation bindings. No
provider, network, target import, clock replacement or production grant.

Eight proposed methods group discriminating schedules rather than mirror every
implementation branch. Concrete names and fields follow the maker's final
interface; no caller eligibility/success boolean will stand in for actual rows.

1. **Actual admission and exact identity.** Positive scope/current configuration,
   qualification, captured pass and prior-stage IDs are created through actual
   helpers. Same attempt ID and exact immutable arguments reconcile once; a new
   ID for the same pass/step refuses. Missing/expired/withdrawn qualification,
   superseded/unavailable pass, mismatched effective manifest and forged/foreign
   dependency cannot create an attempt or change provider health. U5 remains
   structurally unavailable. Separate fresh subcases avoid reusing prior success
   as a false control for missing authority.
2. **Withdrawal and admission ordering.** Two independent connections observe
   real PostgreSQL blockers in each source-ownership order. An admission owner
   completing first leaves an honest historical row that later revalidation
   refuses after withdrawal. Withdrawal completing first prevents admission.
   An independently held global qualification/routing lock causes actual NOWAIT;
   after propagation out of the whole typed owner, another ordinary owner proves
   the source fence is released and no partial attempt/health state survived.
3. **One half-open owner.** Real attempts race to health admission against the
   same already-open provider. A real blocker controls order. Exactly one owns
   the live (tenant, attempt, nonce, acquisition-time) tuple; its exact admission
   retry cannot acquire a second nonce or extend the clock. The other records
   breaker denial without replacing ownership or receiving wire permission.
4. **Historical cleanup and replaced probe.** A valid probe remains releasable
   and its genuine outcome settleable after withdrawal, qualification expiry or
   pass supersession; positive revalidation refuses. Old expired holder A and
   replacement B are distinct actual attempts. A's release or terminal outcome
   must not clear B or extend B's acquisition time. History is retained; nothing
   asserts accepted content or restores current authority.
5. **Delayed ordinary outcome and exact settlement retry.** A previously admitted
   ordinary call resolves after a newer probe is owned. Its genuine first sample
   is appended once, without changing the newer tuple/clock. Identical terminal
   identity/facts retry yields the same stored receipt; changed identity/facts
   and already-settled late observations cannot append a second sample. Exact-ID
   read reconciles committed state, while absence is not permission to retry a
   remote call. No lost-reply transport simulation is claimed.
6. **Health classifications from closed facts.** No validated answer and only a
   local setup/cleanup/qualification outcome yields no provider-quality sample.
   A genuine coexisting refusal plus transport failure retains both facts and
   yields exactly one failure sample. A validated successful/declined answer
   supplies the positive control. Frozen facts and per-field usage/provenance
   survive actual storage without vendor prose or a caller-controlled ok flag.
7. **Atomic terminal and health changes.** Real fixture SQL errors at terminal
   INSERT and deferred COMMIT each roll back terminal/probe/health changes.
   Removing the exact fixture failure condition then permits an identical-ID
   genuine settlement. Independent reads compare prior rows and prove one
   receipt/sample. The refused commit is not described as unknown committed
   outcome; ordinary committed-state reconciliation remains a distinct check.
8. **Role, scope and malformed-reference refusal.** The actual ordinary runner
   has no issuer/epoch-reset role; a foreign runner or mismatched tenant cannot
   use another scope/attempt. Malformed closed facts/references cannot bypass
   admission or settlement. Explicit production entry points remain unavailable.
   Guard messages/SQLSTATE or unchanged-row assertions distinguish intended
   refusal from an unrelated fixture or permission failure.

## Reuse and finite boundary

Start with the passed retained-pass fixture recipe: exact original 132 SQL
inputs, pass-basis schema, capture grants and basis grants/faults (135). Add the
unchanged qualified qualification-store schema and fixture (137), then the new
attempt schema and this suite's dedicated ordinary-role/fault fixture (139).
The final manifest must verify ordering/dependencies and all original hashes.
No schema is duplicated or renumbered. The actual retained-pass/capture helper
modules and qualified store test helper definitions may be selected whole;
strict load_tests will select only the new methods, never inherited suites.
Port 9876 is proposed for one disposable local database with exact fictional
credentials. Maker/helper imports determine the final whole-module inventory.

The test data remain fictional. Privileged bootstrap only establishes synthetic
scope/roles and explicitly declared historical controls; actual admission,
revalidation, health and settlement use ordinary roles. Real source/global
blocking is observed with pg_blocking_pids, with finite statement/lock timeouts,
thread cancellation/join and parent cleanup to be supplied by the independently
reviewed launcher. Existing BREAKER parameters and product clocks are unchanged.

A 120-second lease-expiry discriminator must use either an honestly declared,
coherent historical bootstrap state admitted without disabling guards or an
actual elapsed lease under the existing clock. No shortened lease or arbitrary
clock substitution is authorized. This detail remains for ordinary fixture
composition with the maker/root; it is not a new founder policy question.

This slice establishes neither signature/evidence qualification nor real issuer
policy, provider dispatch, accepted run association, dependency acceptance,
remote call receipt, durable late safety consumer or application activation.
Production refusal and missing integration remain visible. No tests or SQL ran
while this scenario list was prepared.

## Resolved preparation choices

Root chose one real 120-second lease-expiry schedule. Two providers acquire
actual probes contemporaneously, then one old holder releases and the other
settles a genuine outcome after their respective replacements. A previously
ordinary-admitted outcome shares the first provider. No probe clock is altered.
An explicitly initialized mutable legacy breaker row starts open more than 30
seconds ago; this does not qualify the 30-second opening duration. A new reviewed
240-second child limit is proposed for this suite, never silently inherited.

The captured current pass is the admission source identity; ordinary report
edits do not automatically revoke it. A test preserves that identity while
observing the existing stale conclusion status. Current source processing,
purpose/access/retention permission before wire remains a separate owed check.
No captured tuple or synthetic scope grants future external disclosure.

The ordinary-role test design found a direct provider_health FOR UPDATE privilege
mismatch in the draft helper. The maker is replacing that operation with a
narrow fixed definer read/lock function; the fixture will grant only its exact
EXECUTE privilege while retaining direct health UPDATE denial. This is static
preparation evidence, not a claim that the corrected source or tests have run.
